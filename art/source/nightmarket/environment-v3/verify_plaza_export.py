"""Check the exported plaza buffers, materials, textures, and camera contract."""

import argparse
import json
import math
from pathlib import Path
import struct


def dot(first, second):
    return sum(a * b for a, b in zip(first, second, strict=True))


def subtract(first, second):
    return tuple(a - b for a, b in zip(first, second, strict=True))


def cross(first, second):
    return (
        first[1] * second[2] - first[2] * second[1],
        first[2] * second[0] - first[0] * second[2],
        first[0] * second[1] - first[1] * second[0],
    )


def rotate(quaternion, vector):
    length = math.sqrt(dot(quaternion, quaternion))
    assert abs(length - 1.0) < 1e-5
    quaternion = tuple(value / length for value in quaternion)
    tangent = tuple(2.0 * value for value in cross(quaternion[:3], vector))
    turn = cross(quaternion[:3], tangent)
    return tuple(
        vector[index] + quaternion[3] * tangent[index] + turn[index]
        for index in range(3)
    )


def read_glb(path):
    data = path.read_bytes()
    magic, version, declared_size = struct.unpack_from("<4sII", data)
    assert (magic, version, declared_size) == (b"glTF", 2, len(data))
    json_size, json_type = struct.unpack_from("<I4s", data, 12)
    assert json_type == b"JSON"
    document = json.loads(data[20 : 20 + json_size])
    offset = 20 + json_size
    binary_size, binary_type = struct.unpack_from("<I4s", data, offset)
    assert binary_type == b"BIN\x00"
    binary = data[offset + 8 : offset + 8 + binary_size]
    assert len(document["buffers"]) == 1
    assert 0 <= len(binary) - document["buffers"][0]["byteLength"] <= 3
    return document, binary, len(data)


def decode_accessor(document, binary, index):
    accessor = document["accessors"][index]
    assert not accessor.get("sparse") and not accessor.get("normalized", False)
    view = document["bufferViews"][accessor["bufferView"]]
    assert view["buffer"] == 0
    components = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[accessor["type"]]
    format_code = {5123: "H", 5125: "I", 5126: "f"}[accessor["componentType"]]
    value = struct.Struct("<" + format_code * components)
    stride = view.get("byteStride", value.size)
    local_offset = accessor.get("byteOffset", 0)
    start = view.get("byteOffset", 0) + local_offset
    assert (
        local_offset + stride * (accessor["count"] - 1) + value.size
        <= view["byteLength"]
    )
    return [
        value.unpack_from(binary, start + position * stride)
        for position in range(accessor["count"])
    ]


def verify_mesh(document, binary, mesh, mesh_index, material_contracts):
    node_index, node = next(
        (index, node)
        for index, node in enumerate(document["nodes"])
        if node.get("mesh") == mesh_index
    )
    assert node_index in document["scenes"][document.get("scene", 0)]["nodes"]
    assert "matrix" not in node
    assert node.get("rotation", [0.0, 0.0, 0.0, 1.0]) == [0.0, 0.0, 0.0, 1.0]
    assert node.get("scale", [1.0, 1.0, 1.0]) == [1.0, 1.0, 1.0]
    translation = node.get("translation", [0.0, 0.0, 0.0])
    counts = {
        "nonfinite_values": 0,
        "invalid_indices": 0,
        "nonunit_normals": 0,
        "degenerate_geometry_triangles": 0,
        "degenerate_uv_triangles": 0,
        "reversed_corner_normals": 0,
        "invalid_vertex_colors": 0,
    }
    triangles = 0
    vertices = 0
    height_min, height_max = math.inf, -math.inf
    for primitive in mesh["primitives"]:
        assert primitive.get("mode", 4) == 4
        material_name = document["materials"][primitive["material"]]["name"]
        color_attribute = material_contracts[material_name]["vertex_color_attribute"]
        positions = decode_accessor(
            document, binary, primitive["attributes"]["POSITION"]
        )
        normals = decode_accessor(document, binary, primitive["attributes"]["NORMAL"])
        uvs = decode_accessor(document, binary, primitive["attributes"]["TEXCOORD_0"])
        indices = [
            item[0] for item in decode_accessor(document, binary, primitive["indices"])
        ]
        assert len(indices) % 3 == 0 and len(positions) == len(normals) == len(uvs)
        if color_attribute is not None:
            accessor = document["accessors"][primitive["attributes"]["COLOR_0"]]
            assert accessor["type"] == "VEC3" and accessor["componentType"] == 5126
            colors = decode_accessor(
                document, binary, primitive["attributes"]["COLOR_0"]
            )
            assert len(colors) == len(positions)
            counts["invalid_vertex_colors"] += sum(
                not math.isfinite(value) or not 0.0 <= value <= 1.0
                for color in colors
                for value in color
            )
        else:
            assert "COLOR_0" not in primitive["attributes"]
        counts["invalid_indices"] += sum(
            index < 0 or index >= len(positions) for index in indices
        )
        assert counts["invalid_indices"] == 0
        counts["nonfinite_values"] += sum(
            not math.isfinite(value)
            for attribute in (positions, normals, uvs)
            for point in attribute
            for value in point
        )
        counts["nonunit_normals"] += sum(
            abs(math.sqrt(dot(normal, normal)) - 1.0) > 1e-4 for normal in normals
        )
        for offset in range(0, len(indices), 3):
            corners = indices[offset : offset + 3]
            first, second, third = [positions[index] for index in corners]
            winding = cross(subtract(second, first), subtract(third, first))
            counts["degenerate_geometry_triangles"] += dot(winding, winding) < 1e-16
            a, b, c = [uvs[index] for index in corners]
            uv_cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            counts["degenerate_uv_triangles"] += abs(uv_cross) < 1e-10
            counts["reversed_corner_normals"] += any(
                dot(winding, normals[index]) < -1e-10 for index in corners
            )
        triangles += len(indices) // 3
        vertices += len(positions)
        height_min = min(
            height_min, min(position[1] for position in positions) + translation[1]
        )
        height_max = max(
            height_max, max(position[1] for position in positions) + translation[1]
        )
    assert all(value == 0 for value in counts.values()), (mesh["name"], counts)
    return {
        "name": mesh["name"],
        "node": node["name"],
        "vertices": vertices,
        "triangles": triangles,
        "primitives": len(mesh["primitives"]),
        "godot_height_range_metres": [height_min, height_max],
        "issues": counts,
    }


def verify_texture(document, texture_info, expected_image):
    assert texture_info.get("texCoord", 0) == 0
    image_index = document["textures"][texture_info["index"]]["source"]
    assert document["images"][image_index]["name"] == expected_image
    return expected_image


def verify_materials(document, source):
    contracts = {item["name"]: item for item in source["material_contracts"]}
    assert {item["name"] for item in document["materials"]} == set(contracts)
    texture_prefixes = {
        "BlueGrayWeatheredFlagstone": "flagstone",
        "ForestGreenJointMoss": "moss",
    }
    reports = []
    for material in document["materials"]:
        pbr = material["pbrMetallicRoughness"]
        factor = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
        assert len(factor) == 4 and all(0.0 <= value <= 1.0 for value in factor)
        assert factor[3] == 1.0 and material.get("alphaMode", "OPAQUE") == "OPAQUE"
        assert pbr["metallicFactor"] == 0.0
        assert material.get("emissiveFactor", [0.0, 0.0, 0.0]) == [0.0, 0.0, 0.0]
        name = material["name"]
        contract = contracts[name]
        assert (
            max(
                abs(a - b)
                for a, b in zip(factor, contract["base_color_factor"], strict=True)
            )
            < 1e-6
        )
        roughness_factor = pbr.get("roughnessFactor", 1.0)
        assert abs(roughness_factor - contract["roughness_factor"]) < 1e-6
        textures = {}
        if name in texture_prefixes:
            prefix = texture_prefixes[name]
            expected_images = {
                role: next(
                    image["name"]
                    for image in source["image_contracts"]
                    if image["name"].startswith(f"{prefix}-{role}-")
                )
                for role in ("basecolor", "normal", "roughness")
            }
            textures["base_color"] = verify_texture(
                document, pbr["baseColorTexture"], expected_images["basecolor"]
            )
            assert (
                abs(
                    material["normalTexture"].get("scale", 1.0)
                    - contract["normal_strength"]
                )
                < 1e-6
            )
            textures["normal"] = verify_texture(
                document, material["normalTexture"], expected_images["normal"]
            )
            assert contract["roughness_texture"] is True
            textures["roughness_green_channel"] = verify_texture(
                document,
                pbr["metallicRoughnessTexture"],
                expected_images["roughness"],
            )
        else:
            assert contract["normal_strength"] is None
            assert contract["roughness_texture"] is False
            assert "baseColorTexture" not in pbr and "normalTexture" not in material
            assert "metallicRoughnessTexture" not in pbr
        reports.append(
            {
                "name": name,
                "base_color_factor": factor,
                "roughness_factor": roughness_factor,
                "vertex_color_attribute": contract["vertex_color_attribute"],
                "textures": textures,
                "metallic": 0.0,
                "alpha_mode": "OPAQUE",
                "emission": [0.0, 0.0, 0.0],
            }
        )
    assert len(reports) == len(contracts)
    return reports


def verify_images(document, binary, source):
    contracts = {item["name"]: item for item in source["image_contracts"]}
    assert len(contracts) == len(source["image_contracts"])
    assert len(document["images"]) == len(contracts)
    assert {image["name"] for image in document["images"]} == set(contracts)
    reports = []
    for image in document["images"]:
        view = document["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        data = binary[start : start + view["byteLength"]]
        assert image["mimeType"] == "image/png" and data[:8] == b"\x89PNG\r\n\x1a\n"
        assert data[12:16] == b"IHDR"
        width, height, depth, color_type = struct.unpack_from(">IIBB", data, 16)
        assert depth == 8 and color_type == 2
        assert [width, height] == contracts[image["name"]]["resolution"]
        reports.append(
            {
                "name": image["name"],
                "resolution": [width, height],
                "bit_depth": depth,
                "channels": "RGB",
                "bytes": len(data),
            }
        )
    assert all(
        0 <= texture["source"] < len(reports) for texture in document["textures"]
    )
    return reports


def verify_camera(document, source):
    node_index, node = next(
        (index, node)
        for index, node in enumerate(document["nodes"])
        if node["name"] == "BattleCamera"
    )
    root_indices = document["scenes"][document.get("scene", 0)]["nodes"]
    assert node_index in root_indices
    camera = document["cameras"][node["camera"]]["orthographic"]
    right = rotate(node["rotation"], (1.0, 0.0, 0.0))
    up = rotate(node["rotation"], (0.0, 1.0, 0.0))
    forward = rotate(node["rotation"], (0.0, 0.0, -1.0))
    elevation = math.degrees(
        math.atan2(-forward[1], math.hypot(forward[0], forward[2]))
    )
    assert abs(elevation - 55.0) < 1e-4
    assert abs(2.0 * camera["ymag"] - source["godot_keep_height_size"]) < 1e-6
    actor_height = (
        dot((0.0, source["actor_height_metres"], 0.0), up)
        * 900
        / (2.0 * camera["ymag"])
    )
    assert abs(actor_height - 82.0) < 0.001
    anchors = []
    for index, anchor in enumerate(document["nodes"]):
        if not anchor["name"].startswith("Anchor_"):
            continue
        assert index in root_indices
        delta = subtract(anchor["translation"], node["translation"])
        position = [
            800.0 + dot(delta, right) * 800.0 / camera["xmag"],
            450.0 - dot(delta, up) * 450.0 / camera["ymag"],
        ]
        expected = anchor["extras"]["canvas_position"]
        error = math.dist(position, expected)
        assert error < 0.001 and camera["znear"] < dot(delta, forward) < camera["zfar"]
        anchors.append(
            {
                "name": anchor["name"],
                "projected_pixels": position,
                "error_pixels": error,
            }
        )
    assert len(anchors) == 6
    return {
        "elevation_degrees": elevation,
        "godot_keep_height_size": 2.0 * camera["ymag"],
        "actor_projected_height_pixels": actor_height,
        "anchors": anchors,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("glb", type=Path)
    parser.add_argument("--source-qa", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    document, binary, file_size = read_glb(args.glb)
    source = json.loads(args.source_qa.read_text(encoding="utf-8"))
    material_contracts = {item["name"]: item for item in source["material_contracts"]}
    meshes = [
        verify_mesh(document, binary, mesh, index, material_contracts)
        for index, mesh in enumerate(document["meshes"])
    ]
    assert sum(mesh["triangles"] for mesh in meshes) == sum(
        mesh["triangles"] for mesh in source["meshes"]
    )
    moss = next(mesh for mesh in meshes if mesh["name"] == "RecessedJointMossMesh")
    assert (
        abs(
            moss["godot_height_range_metres"][0]
            - source["moss"]["bottom_height_metres"]
        )
        < 1e-6
    )
    assert (
        abs(moss["godot_height_range_metres"][1] - source["moss"]["top_height_metres"])
        < 1e-6
    )
    report = {
        "glb": str(args.glb.resolve()),
        "bytes": file_size,
        "runtime_integrated": False,
        "meshes": meshes,
        "materials": verify_materials(document, source),
        "images": verify_images(document, binary, source),
        "camera": verify_camera(document, source),
    }
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PLAZA_EXPORT_VERIFICATION " + json.dumps(report))


if __name__ == "__main__":
    main()
