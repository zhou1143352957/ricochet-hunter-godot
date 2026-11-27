"""Author the original Ricochet Hunter model set in Blender.

Run with Blender's Python. Rounded geometry, directional albedo atlases,
pivots and GLB exports are deterministic. No photographs or external art.
"""

from pathlib import Path
import json
import math
import struct

import bmesh
import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "assets" / "models"
PREVIEW_DIR = ROOT / "art" / "previews"
SOURCE_DIR = ROOT / "art" / "source"
TEXTURE_DIR = ROOT / "assets" / "textures" / "characters"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
TEXTURE_DIR.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def linear_channel(value):
    value = value / 255.0
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def rgb(value):
    value = value.lstrip("#")
    return tuple(linear_channel(int(value[index:index + 2], 16)) for index in (0, 2, 4))


COLORS = {
    "ivory": rgb("f3f3da"), "stone": rgb("779ab3"),
    "stone_light": rgb("bdd5d6"), "stone_dark": rgb("3b526e"),
    "ink": rgb("25384e"), "blue": rgb("468cbf"),
    "blue_light": rgb("96d6db"), "jade": rgb("48af81"),
    "jade_light": rgb("a7da79"), "moss": rgb("226f6b"),
    "gold": rgb("ffcc78"), "ochre": rgb("f08a45"),
    "coral": rgb("ed7555"), "coral_light": rgb("ffba87"),
    "skin": rgb("f6bf91"), "skin_light": rgb("ffe5b8"),
    "wood": rgb("b97949"), "wood_light": rgb("ebc083"),
    "leather": rgb("70474a"), "cream": rgb("fff8e5"),
    "glow": rgb("ffdb86"), "teal_dark": rgb("305078"),
}


def material(name, roughness, metallic=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1.0, 1.0, 1.0, 1.0)
    nodes = mat.node_tree.nodes
    nodes.clear()
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.name = "SourcePrincipled"
    output = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Specular IOR Level"].default_value = 0.20
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "Color"
    mat.node_tree.links.new(vertex.outputs["Color"], shader.inputs["Base Color"])
    if emission is not None:
        shader.inputs["Emission Color"].default_value = (*emission, 1.0)
        shader.inputs["Emission Strength"].default_value = 0.55
    return mat


MATS = {
    "cloth": material("ToonFabric", 0.95),
    "leaf": material("ToonLeaf", 0.94),
    "skin": material("FaceSkin", 0.86),
    "stone": material("ToonStone", 0.98),
    "wood": material("ToonWood", 0.91),
    "leather": material("ToonLeather", 0.92),
    "metal": material("ToonMetal", 0.57, 0.15),
    "glow": material("AmberCore", 0.72, emission=COLORS["glow"]),
    "detail": material("DetailInk", 0.95),
    "eye": material("EyeSurface", 0.64),
}


def add_directional_brush(mat, frequency, bend, dark, light):
    """Use a few coherent curves, rather than noise, to describe a surface."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Generated"], split.inputs["Vector"])

    def math_node(operation, first, second=None):
        node = nodes.new("ShaderNodeMath")
        node.operation = operation
        for index, value in enumerate((first, second)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                node.inputs[index].default_value = value
            else:
                links.new(value, node.inputs[index])
        return node.outputs[0]

    wobble = math_node("MULTIPLY", math_node("SINE", math_node("MULTIPLY", split.outputs["Z"], 7.0)), bend)
    phase = math_node("ADD", math_node("MULTIPLY", split.outputs["X"], frequency), wobble)
    curve = math_node("GREATER_THAN", math_node("SINE", phase), 0.86)
    ramp = nodes.new("ShaderNodeMixRGB")
    ramp.blend_type = "MIX"
    ramp.inputs[1].default_value = (light, light, light, 1)
    ramp.inputs[2].default_value = (dark, dark, dark, 1)
    links.new(curve, ramp.inputs[0])
    multiply = nodes.new("ShaderNodeMixRGB")
    multiply.blend_type = "MULTIPLY"
    multiply.inputs[0].default_value = 1
    vertex = next(node for node in nodes if node.bl_idname == "ShaderNodeVertexColor")
    shader = next(node for node in nodes if node.bl_idname == "ShaderNodeBsdfPrincipled")
    links.new(vertex.outputs["Color"], multiply.inputs[1])
    links.new(ramp.outputs[0], multiply.inputs[2])
    links.new(multiply.outputs[0], shader.inputs["Base Color"])


add_directional_brush(MATS["wood"], 34.0, 1.45, 0.63, 1.0)
add_directional_brush(MATS["stone"], 9.0, 1.10, 0.92, 1.035)
add_directional_brush(MATS["cloth"], 8.0, 0.25, 0.96, 1.02)

active_root = None
parts = {}
asset_records = []


def part(name):
    key = active_root.name + "_" + name
    if key not in parts:
        node = bpy.data.objects.new(key, None)
        bpy.context.collection.objects.link(node)
        node.parent = active_root
        node.empty_display_type = "PLAIN_AXES"
        node.empty_display_size = 0.12
        parts[key] = node
    return parts[key]


def paint(obj, color, mat="cloth", shade=0.10):
    base = COLORS[color] if isinstance(color, str) else color
    if not obj.data.materials:
        obj.data.materials.append(MATS[mat])
    attr = obj.data.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
    for polygon in obj.data.polygons:
        for loop_index in polygon.loop_indices:
            co = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            factor = 1.0 + shade * (0.65 * math.tanh(co.z * 2.8) + 0.25 * math.sin(co.x * 2.0 + co.y * 1.4))
            attr.data[loop_index].color = (*[max(0.0, min(1.0, c * factor)) for c in base], 1.0)
    return obj


def finish(obj, name, section, color, mat="cloth", smooth=True):
    obj.name = active_root.name + "_Mesh_" + name
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    mesh.to_mesh(obj.data)
    mesh.free()
    for poly in obj.data.polygons:
        poly.use_smooth = smooth
    paint(obj, color, mat)
    obj.parent = part(section)
    obj.select_set(False)
    return obj


def ellipsoid(name, center, scale, color, section="Body", mat="cloth", segments=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1.0, location=center)
    obj = bpy.context.object
    obj.scale = scale
    return finish(obj, name, section, color, mat)


def block(name, center, size, color, section="Body", bevel=0.035, mat="stone", rotation=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    obj = bpy.context.object
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel_mod = obj.modifiers.new("SculptedEdges", "BEVEL")
    bevel_mod.width = bevel
    bevel_mod.segments = 4
    bpy.ops.object.modifier_apply(modifier=bevel_mod.name)
    normal_mod = obj.modifiers.new("FaceWeightedNormals", "WEIGHTED_NORMAL")
    normal_mod.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier=normal_mod.name)
    if rotation is not None:
        obj.rotation_euler = rotation
    return finish(obj, name, section, color, mat, smooth=True)


def mesh_object(name, vertices, faces, color, section="Body", mat="cloth", smooth=True):
    mesh = bpy.data.meshes.new(active_root.name + "_" + name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return finish(obj, name, section, color, mat, smooth)


def tube(name, points, radius, color, section="Body", mat="cloth", sides=6):
    points = [Vector(point) for point in points]
    vertices = []
    for index, point in enumerate(points):
        direction = (points[min(index + 1, len(points) - 1)] - points[max(0, index - 1)]).normalized()
        reference = Vector((0, 0, 1)) if abs(direction.z) < 0.85 else Vector((0, 1, 0))
        right = direction.cross(reference).normalized()
        up = direction.cross(right).normalized()
        for side in range(sides):
            angle = side * math.tau / sides
            vertices.append(tuple(point + radius * (math.cos(angle) * right + math.sin(angle) * up)))
    faces = []
    for index in range(len(points) - 1):
        for side in range(sides):
            next_side = (side + 1) % sides
            faces.append((index * sides + side, index * sides + next_side, (index + 1) * sides + next_side, (index + 1) * sides + side))
    faces.extend([tuple(range(sides - 1, -1, -1)), tuple((len(points) - 1) * sides + side for side in range(sides))])
    return mesh_object(name, vertices, faces, color, section, mat)


def ring(name, center, radius_x, radius_y, thickness, color, section="Body", mat="cloth", axis="Z", count=24):
    points = []
    for index in range(count + 1):
        angle = math.tau * index / count
        x = radius_x * math.cos(angle)
        y = radius_y * math.sin(angle)
        offset = Vector((x, y, 0)) if axis == "Z" else Vector((x, 0, y))
        points.append(tuple(Vector(center) + offset))
    return tube(name, points, thickness, color, section, mat)


def leaf(name, start, tip, width, color="jade", section="Head"):
    start, tip = Vector(start), Vector(tip)
    along = tip - start
    perpendicular = along.cross(Vector((0, -1, 0))).normalized()
    bulge = Vector((0, -0.035, 0.015))
    vertices = [tuple(start), tuple(start + along * 0.35 - perpendicular * width * 0.55),
                tuple(start + along * 0.65 - perpendicular * width * 0.42), tuple(tip),
                tuple(start + along * 0.65 + perpendicular * width * 0.42),
                tuple(start + along * 0.35 + perpendicular * width * 0.55),
                tuple(start + along * 0.40 + bulge)]
    faces = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]
    obj = mesh_object(name, vertices, faces, color, section, "leaf", False)
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("LeafThickness", "SOLIDIFY")
    mod.thickness = 0.012
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if obj.data.color_attributes.get("Color") is not None:
        obj.data.color_attributes.remove(obj.data.color_attributes["Color"])
    paint(obj, color, "leaf")
    crease_color = tuple(min(1.0, channel * 1.28 + 0.008) for channel in COLORS[color])
    tube(name + "Vein", [tuple(start), tuple(start + along * 0.4 + bulge + Vector((0, -0.008, 0))), tuple(tip)], 0.008, crease_color, section, "detail")


def diamond(name, center, width, color, section="Body", mat="metal", thickness=0.025):
    return block(name, center, (width, thickness, width), color, section, width * 0.1, mat, (0, math.pi / 4, 0))


def eye(name, x, y, z, size=0.06, section="Head", golden=False):
    ellipsoid(name + "Socket", (x, y, z), (size * 1.10, size * 0.43, size * 1.34), "ink", section, "eye", 16, 10)
    ellipsoid(name + "White", (x, y - size * 0.22, z + size * 0.04), (size * 0.91, size * 0.34, size * 1.15), "glow" if golden else "cream", section, "glow" if golden else "eye", 16, 10)
    if not golden:
        ellipsoid(name + "Pupil", (x + size * 0.09, y - size * 0.50, z + size * 0.03), (size * 0.53, size * 0.19, size * 0.82), "ink", section, "eye", 14, 10)
        ellipsoid(name + "Catchlight", (x - size * 0.16, y - size * 0.69, z + size * 0.42), (size * 0.18, size * 0.10, size * 0.23), "cream", section, "eye", 10, 6)


def hunter():
    ellipsoid("RoundCoat", (0, 0.015, 0.68), (0.24, 0.175, 0.265), "ochre")
    for side in (-1, 1):
        ellipsoid("Trouser", (side * 0.115, 0.01, 0.29), (0.11, 0.125, 0.215), "teal_dark")
        ellipsoid("Boot", (side * 0.12, -0.055, 0.11), (0.12, 0.182, 0.11), "leather", mat="leather")
        block("BootSole", (side * 0.12, -0.055, 0.033), (0.242, 0.345, 0.058), "ink", bevel=0.025, mat="leather")
        tube("BootStitch", [(side * 0.12 - 0.08, -0.201, 0.12), (side * 0.12, -0.223, 0.145), (side * 0.12 + 0.08, -0.201, 0.12)], 0.009, "wood_light", mat="detail")
    ring("Belt", (0, 0, 0.485), 0.228, 0.168, 0.027, "leather", mat="leather")
    block("Buckle", (0, -0.19, 0.487), (0.104, 0.04, 0.086), "gold", bevel=0.012, mat="metal")
    block("BuckleHole", (0, -0.214, 0.487), (0.058, 0.012, 0.045), "ink", bevel=0.008, mat="detail")
    tube("CoatSeam", [(-0.005, -0.157, 0.555), (-0.015, -0.184, 0.69), (0, -0.158, 0.875)], 0.011, "coral", mat="detail")
    for z in (0.62, 0.72, 0.82):
        ellipsoid("CoatButton", (0.035, -0.178, z), (0.02, 0.016, 0.02), "gold", mat="metal", segments=12, rings=8)
    for side in (-1, 1):
        tube("PocketStitch", [(side * 0.065, -0.16, 0.59), (side * 0.12, -0.158, 0.565), (side * 0.18, -0.129, 0.59)], 0.009, "coral_light", mat="detail")
    vertices = []
    rows = [(0.95, 0.225, 0.1), (0.81, 0.272, 0.15), (0.60, 0.33, 0.20), (0.39, 0.36, 0.25)]
    for layer in (0, 1):
        for z, width, y in rows:
            for column in range(7):
                u = column / 3 - 1
                vertices.append((width * u, y + 0.045 * (1 - u * u) + 0.028 * math.cos(column * math.pi) + layer * 0.034, z + (0.023 * math.cos(column * math.pi) if z < 0.4 else 0)))
    faces = []
    for layer in (0, 1):
        offset = layer * 28
        for row in range(3):
            for column in range(6):
                face = (offset + row * 7 + column, offset + row * 7 + column + 1, offset + (row + 1) * 7 + column + 1, offset + (row + 1) * 7 + column)
                faces.append(face if layer else tuple(reversed(face)))
    perimeter = list(range(7)) + [13, 20, 27] + list(range(26, 20, -1)) + [14, 7]
    for index, first in enumerate(perimeter):
        second = perimeter[(index + 1) % len(perimeter)]
        faces.append((first, second, second + 28, first + 28))
    mesh_object("ThickFoldedCape", vertices, faces, "blue", "Cape")
    tube("CapeHem", [(-0.36, 0.278, 0.413), (-0.24, 0.27, 0.367), (-0.12, 0.317, 0.413), (0, 0.267, 0.367), (0.12, 0.317, 0.413), (0.24, 0.27, 0.367), (0.36, 0.278, 0.413)], 0.014, "blue_light", "Cape", "detail", 8)
    tube("CapeCollar", [(-0.22, -0.015, 0.94), (-0.15, -0.14, 0.935), (0, -0.184, 0.924), (0.15, -0.14, 0.935), (0.22, -0.015, 0.94)], 0.05, "blue", "Cape", sides=10)
    block("Satchel", (-0.25, 0.04, 0.565), (0.18, 0.17, 0.19), "wood", bevel=0.047, mat="leather")
    block("SatchelFlap", (-0.25, -0.055, 0.605), (0.173, 0.043, 0.098), "wood_light", bevel=0.023, mat="leather")
    ellipsoid("BagClasp", (-0.25, -0.084, 0.58), (0.025, 0.016, 0.027), "gold", mat="metal", segments=12, rings=8)
    tube("BagStrap", [(-0.2, -0.11, 0.86), (-0.2, -0.192, 0.715), (-0.245, -0.10, 0.58)], 0.025, "leather", mat="leather", sides=8)
    ellipsoid("LeftSleeve", (-0.285, 0.0, 0.77), (0.108, 0.111, 0.15), "ochre", "LeftArm")
    ellipsoid("LeftHand", (-0.325, -0.09, 0.657), (0.083, 0.079, 0.085), "skin", "LeftArm", "skin")
    ellipsoid("LeftThumb", (-0.27, -0.14, 0.676), (0.036, 0.035, 0.047), "skin_light", "LeftArm", "skin", 14, 8)
    ellipsoid("RightSleeve", (0.276, -0.025, 0.80), (0.103, 0.106, 0.15), "ochre", "RightArm")
    ellipsoid("RightForearm", (0.365, -0.13, 0.815), (0.095, 0.136, 0.084), "ochre", "RightArm")
    ellipsoid("RightHand", (0.445, -0.23, 0.845), (0.081, 0.071, 0.091), "skin", "RightArm", "skin")
    tube("SlingshotGrip", [(0.45, -0.31, 0.755), (0.45, -0.31, 0.91), (0.45, -0.31, 0.98)], 0.038, "wood", "RightArm", "wood", 10)
    tube("ForkLeft", [(0.45, -0.31, 0.915), (0.345, -0.31, 1.00), (0.34, -0.31, 1.14)], 0.032, "wood_light", "RightArm", "wood", 10)
    tube("ForkRight", [(0.45, -0.31, 0.915), (0.56, -0.31, 1.00), (0.57, -0.31, 1.14)], 0.032, "wood_light", "RightArm", "wood", 10)
    ring("GripWrap", (0.45, -0.31, 0.805), 0.041, 0.041, 0.012, "coral", "RightArm", "detail", count=16)
    tube("Elastic", [(0.34, -0.31, 1.12), (0.455, -0.365, 1.077), (0.57, -0.31, 1.12)], 0.013, "cream", "RightArm", "detail", 8)
    ellipsoid("HairSkull", (0, 0.03, 1.265), (0.347, 0.285, 0.337), "leather", "Head", "leather", 28, 18)
    ellipsoid("Face", (0, -0.198, 1.238), (0.30, 0.15, 0.263), "skin", "Head", "skin", 28, 18)
    for side in (-1, 1):
        ellipsoid("Ear", (side * 0.302, -0.11, 1.236), (0.053, 0.047, 0.075), "skin", "Head", "skin", 16, 10)
        ellipsoid("EarInset", (side * 0.319, -0.151, 1.236), (0.023, 0.012, 0.042), "coral_light", "Head", "detail", 12, 8)
        ellipsoid("Sideburn", (side * 0.285, -0.16, 1.345), (0.061, 0.046, 0.12), "leather", "Head", "leather", 16, 10)
    for x, z, tilt in [(-0.18, 1.436, -0.25), (-0.075, 1.463, -0.18), (0.04, 1.46, 0.12), (0.16, 1.435, 0.3)]:
        lock = ellipsoid("CurvedFringe", (x, -0.292, z - 0.055), (0.088, 0.052, 0.09), "leather", "Head", "leather", 18, 10)
        lock.rotation_euler.y = tilt
    ellipsoid("HatCrown", (0, 0.035, 1.533), (0.353, 0.288, 0.155), "ochre", "Head", segments=28, rings=14)
    ring("HatBand", (0, 0.032, 1.50), 0.344, 0.277, 0.025, "coral", "Head", count=32)
    ellipsoid("HatBrim", (0, -0.23, 1.488), (0.358, 0.193, 0.033), "gold", "Head", segments=28, rings=10)
    tube("BrimSeam", [(-0.29, -0.338, 1.502), (-0.15, -0.399, 1.502), (0, -0.415, 1.502), (0.15, -0.399, 1.502), (0.29, -0.338, 1.502)], 0.008, "coral", "Head", "detail")
    leaf("HatLeaf", (-0.29, 0.04, 1.532), (-0.395, 0.03, 1.755), 0.14, "jade_light", "Head")
    eye("LeftEye", -0.108, -0.342, 1.275, 0.066)
    eye("RightEye", 0.108, -0.342, 1.275, 0.066)
    ellipsoid("Nose", (0, -0.37, 1.195), (0.043, 0.039, 0.036), "skin_light", "Head", "skin", 16, 10)
    for side in (-1, 1):
        tube("Brow", [(side * 0.17, -0.319, 1.379), (side * 0.12, -0.347, 1.395), (side * 0.065, -0.335, 1.385)], 0.017, "leather", "Head", "detail", 8)
        ellipsoid("Cheek", (side * 0.191, -0.311, 1.196), (0.039, 0.012, 0.023), "coral_light", "Head", "detail", 14, 8)
    tube("Smile", [(-0.065, -0.317, 1.139), (0, -0.344, 1.119), (0.065, -0.317, 1.139)], 0.013, "leather", "Head", "detail", 8)
    ellipsoid("SmileTooth", (0, -0.35, 1.133), (0.029, 0.008, 0.01), "cream", "Head", "eye", 10, 6)
    diamond("Charm", (0.153, -0.18, 0.76), 0.074, "jade_light", "Charm", "metal")
    return {"Head": (0, 0, 1.23), "Cape": (0, 0.10, 0.94), "LeftArm": (-0.23, 0, 0.88), "RightArm": (0.23, 0, 0.88), "Charm": (0.153, -0.18, 0.76)}, 0.82


def slime():
    profile = [(0.0, 0.32), (0.065, 0.438), (0.17, 0.50), (0.30, 0.477), (0.44, 0.412), (0.60, 0.335), (0.74, 0.218), (0.83, 0.068), (0.842, 0.006)]
    segments = 32
    vertices = []
    for z, radius in profile:
        for index in range(segments):
            angle = math.tau * index / segments
            breathing = 1 + 0.045 * math.cos(angle * 3) + 0.028 * math.sin(angle * 2)
            vertices.append((math.cos(angle) * radius * breathing, math.sin(angle) * radius * 0.80, z))
    faces = []
    for row in range(len(profile) - 1):
        for index in range(segments):
            nex = (index + 1) % segments
            faces.append((row * segments + index, row * segments + nex, (row + 1) * segments + nex, (row + 1) * segments + index))
    faces.extend([tuple(range(segments - 1, -1, -1)), tuple((len(profile) - 1) * segments + index for index in range(segments))])
    mesh_object("SculptedBody", vertices, faces, "jade", "Body", "leaf")
    ellipsoid("LeftLobe", (-0.28, -0.005, 0.11), (0.205, 0.255, 0.10), "moss", mat="leaf", segments=18, rings=8)
    ellipsoid("RightLobe", (0.29, 0.00, 0.095), (0.20, 0.25, 0.089), "moss", mat="leaf", segments=18, rings=8)
    ellipsoid("BrowLight", (-0.15, -0.09, 0.655), (0.185, 0.24, 0.082), "jade_light", "Head", "leaf", segments=18, rings=8)
    eye("LeftEye", -0.15, -0.347, 0.447, 0.082)
    eye("RightEye", 0.145, -0.347, 0.447, 0.082)
    tube("LeftBrow", [(-0.205, -0.317, 0.552), (-0.145, -0.352, 0.568), (-0.075, -0.343, 0.536)], 0.021, "moss", "Head", "detail", sides=8)
    tube("RightBrow", [(0.065, -0.343, 0.535), (0.127, -0.352, 0.567), (0.197, -0.317, 0.552)], 0.021, "moss", "Head", "detail", sides=8)
    tube("Mouth", [(-0.087, -0.369, 0.316), (-0.015, -0.395, 0.294), (0.060, -0.375, 0.317)], 0.022, "moss", "Head", "detail")
    for side in (-1, 1):
        ellipsoid("SoftCheek", (side * 0.285, -0.305, 0.345), (0.09, 0.036, 0.065), "jade_light", "Head", "detail", 18, 10)
        ellipsoid("LittleHand", (side * 0.455, -0.03, 0.27), (0.084, 0.095, 0.112), "jade_light", mat="leaf", segments=18, rings=10)
    ellipsoid("ForeheadHighlight", (-0.17, -0.215, 0.689), (0.115, 0.038, 0.045), "jade_light", "Head", "detail", 18, 10)
    leaf("CrownCenter", (-0.025, 0.025, 0.792), (0.06, -0.045, 1.112), 0.20, "jade", "Crown")
    leaf("CrownLeft", (-0.02, 0.05, 0.815), (-0.272, -0.005, 0.993), 0.20, "moss", "Crown")
    leaf("CrownRight", (0.01, 0.05, 0.802), (0.267, 0.008, 0.973), 0.205, "jade_light", "Crown")
    ellipsoid("CrownBud", (0.01, -0.07, 0.802), (0.043, 0.045, 0.050), "gold", "Crown", "metal", 12, 8)
    return {"Head": (0, 0, 0.43), "Crown": (0, 0, 0.79)}, 0.40


def golem():
    block("Chest", (0, 0.015, 0.51), (0.55, 0.395, 0.49), "stone", bevel=0.125)
    block("Waist", (0, 0.04, 0.265), (0.34, 0.29, 0.14), "stone_dark", bevel=0.034)
    for side in (-1, 1):
        block("Foot", (side * 0.153, -0.015, 0.125), (0.255, 0.355, 0.245), "stone_dark", bevel=0.072)
        block("Shoulder", (side * 0.346, 0.035, 0.63), (0.29, 0.38, 0.33), "stone", "LeftShoulder" if side < 0 else "RightShoulder", 0.088)
        block("Forearm", (side * 0.397, -0.005, 0.392), (0.25, 0.27, 0.275), "stone", "LeftArm" if side < 0 else "RightArm", 0.075)
        block("Knuckle", (side * 0.424, -0.071, 0.304), (0.198, 0.245, 0.17), "stone_light", "LeftArm" if side < 0 else "RightArm", 0.055)
        for offset in (-0.045, 0.035):
            tube("FingerCarving", [(side * 0.423 + offset, -0.18, 0.281), (side * 0.423 + offset, -0.18, 0.334)], 0.008, "stone_dark", "LeftArm" if side < 0 else "RightArm", "stone")
    block("HeadStone", (0, -0.015, 0.822), (0.51, 0.395, 0.41), "stone", "Head", 0.106)
    block("FaceInset", (0, -0.196, 0.792), (0.365, 0.055, 0.231), "stone_dark", "Head", 0.052)
    block("BrowLeft", (-0.10, -0.223, 0.904), (0.185, 0.070, 0.078), "stone", "Head", 0.023, rotation=(0, -0.18, 0))
    block("BrowRight", (0.10, -0.223, 0.904), (0.185, 0.070, 0.078), "stone", "Head", 0.023, rotation=(0, 0.18, 0))
    eye("LeftEye", -0.098, -0.246, 0.827, 0.047, golden=True)
    eye("RightEye", 0.098, -0.246, 0.827, 0.047, golden=True)
    block("NoseRidge", (0, -0.235, 0.769), (0.074, 0.071, 0.132), "stone_light", "Head", 0.021)
    tube("MouthCarving", [(-0.102, -0.218, 0.712), (0, -0.224, 0.694), (0.102, -0.218, 0.712)], 0.012, "ink", "Head", "stone")
    diamond("CoreFrame", (0, -0.214, 0.49), 0.178, "gold", mat="metal", thickness=0.038)
    diamond("Core", (0, -0.245, 0.49), 0.115, "glow", mat="glow", thickness=0.025)
    tube("ChestRuneLeft", [(-0.178, -0.177, 0.573), (-0.145, -0.190, 0.505), (-0.189, -0.176, 0.427)], 0.010, "ivory", mat="stone")
    tube("ChestRuneRight", [(0.178, -0.177, 0.573), (0.145, -0.190, 0.505), (0.189, -0.176, 0.427)], 0.010, "ivory", mat="stone")
    for side in (-1, 1):
        section = "LeftShoulder" if side < 0 else "RightShoulder"
        ellipsoid("MossPad", (side * 0.352, 0.022, 0.777), (0.115, 0.155, 0.038), "moss", section, segments=16, rings=8)
        for index in range(3):
            x = side * (0.275 + index * 0.048)
            leaf("MossLeaf", (x, -0.015, 0.781), (x + side * 0.07, -0.07, 0.885 + 0.018 * index), 0.095, "jade_light" if index % 2 else "jade", section)
    tube("ChestSplit", [(-0.24, -0.149, 0.64), (-0.12, -0.196, 0.65), (-0.04, -0.203, 0.61)], 0.014, "stone_dark", mat="detail")
    tube("HeadCrack", [(0.19, -0.148, 1.007), (0.135, -0.19, 0.986), (0.147, -0.203, 0.944)], 0.011, "stone_dark", "Head", "detail")
    block("ForeheadCrest", (0, 0.027, 1.013), (0.156, 0.207, 0.11), "stone", "Head", 0.026)
    diamond("ForeheadRune", (0, -0.183, 0.958), 0.056, "gold", "Head", "metal", 0.019)
    return {"Head": (0, 0, 0.82), "LeftArm": (-0.34, 0, 0.57), "RightArm": (0.34, 0, 0.57), "LeftShoulder": (-0.34, 0, 0.63), "RightShoulder": (0.34, 0, 0.63)}, 0.49


def boss():
    block("LowerBody", (0, 0.07, 0.42), (0.86, 0.64, 0.61), "stone_dark", bevel=0.17)
    block("Chest", (0, 0.02, 0.92), (1.12, 0.72, 0.79), "stone", bevel=0.20)
    block("ChestInset", (0, -0.322, 0.91), (0.52, 0.055, 0.54), "teal_dark", bevel=0.060)
    for side in (-1, 1):
        block("MassiveFoot", (side * 0.35, -0.09, 0.154), (0.56, 0.76, 0.305), "stone_dark", bevel=0.12)
        for finger in range(3):
            block("ToePlate", (side * 0.35 + (finger - 1) * 0.15, -0.415, 0.155), (0.123, 0.15, 0.175), "stone", bevel=0.025)
        shoulder = "LeftShoulder" if side < 0 else "RightShoulder"
        arm = "LeftArm" if side < 0 else "RightArm"
        block("FloatingShoulder", (side * 0.775, 0.04, 1.066), (0.59, 0.70, 0.55), "stone", shoulder, 0.155, rotation=(0, side * 0.12, side * 0.08))
        block("ShoulderJadePlate", (side * 0.775, -0.309, 1.075), (0.36, 0.055, 0.29), "jade", shoulder, 0.043)
        diamond("ShoulderSeal", (side * 0.775, -0.351, 1.07), 0.15, "gold", shoulder, "metal")
        block("Forearm", (side * 0.83, 0.00, 0.65), (0.465, 0.52, 0.49), "stone", arm, 0.145)
        block("Fist", (side * 0.89, -0.075, 0.418), (0.445, 0.545, 0.33), "stone_light", arm, 0.115)
        for finger in range(3):
            tube("FistCarving", [(side * 0.88 + (finger - 1) * 0.098, -0.321, 0.333), (side * 0.88 + (finger - 1) * 0.098, -0.324, 0.477)], 0.012, "stone_dark", arm, "stone")
        leaf("ShoulderMoss", (side * 0.78, 0.025, 1.32), (side * 1.02, -0.04, 1.56), 0.24, "moss", shoulder)
        leaf("ShoulderMossInner", (side * 0.70, 0.035, 1.32), (side * 0.74, -0.06, 1.60), 0.23, "jade", shoulder)
    block("HeadStone", (0, -0.03, 1.483), (0.88, 0.66, 0.67), "stone", "Head", 0.155)
    block("FaceInset", (0, -0.347, 1.447), (0.65, 0.041, 0.39), "stone_dark", "Head", 0.056)
    for side in (-1, 1):
        block("HeavyBrow", (side * 0.184, -0.391, 1.64), (0.34, 0.090, 0.136), "stone", "Head", 0.032, rotation=(0, side * 0.17, 0))
        eye("GuardianEye", side * 0.18, -0.392, 1.492, 0.076, golden=True)
        tube("CrownHorn", [(side * 0.33, 0.01, 1.73), (side * 0.44, 0.035, 1.94), (side * 0.70, 0.06, 2.08)], 0.080, "jade", "Head", "stone", 5)
        diamond("CrownGoldMount", (side * 0.33, -0.297, 1.747), 0.148, "gold", "Head", "metal", 0.035)
        tube("CheekCarving", [(side * 0.27, -0.37, 1.43), (side * 0.20, -0.40, 1.36), (side * 0.12, -0.397, 1.36)], 0.012, "ivory", "Head", "stone")
    block("Nose", (0, -0.402, 1.37), (0.149, 0.16, 0.21), "stone_light", "Head", 0.045)
    tube("MouthCarving", [(-0.205, -0.368, 1.286), (0, -0.386, 1.264), (0.205, -0.368, 1.286)], 0.026, "ink", "Head", "stone")
    diamond("CrownCenter", (0, -0.287, 1.817), 0.257, "jade", "Head", "stone", 0.08)
    diamond("CrownCore", (0, -0.342, 1.817), 0.117, "gold", "Head", "metal", 0.025)
    diamond("CoreFrame", (0, -0.382, 0.925), 0.35, "gold", mat="metal", thickness=0.045)
    diamond("RunicHeart", (0, -0.423, 0.925), 0.23, "glow", mat="glow", thickness=0.031)
    for side in (-1, 1):
        tube("ChestRunes", [(side * 0.395, -0.317, 1.176), (side * 0.315, -0.369, 1.107), (side * 0.36, -0.34, 0.976), (side * 0.318, -0.34, 0.718)], 0.019, "gold", mat="metal")
        block("RibJadePlate", (side * 0.435, -0.228, 0.657), (0.225, 0.19, 0.21), "jade", bevel=0.040)
    for side in (-1, 1):
        shoulder = "LeftShoulder" if side < 0 else "RightShoulder"
        block("OverhangingShoulderCrest", (side * 0.80, 0.035, 1.375), (0.53, 0.59, 0.12), "stone_light", shoulder, 0.055)
        tube("ShoulderCrease", [(side * 0.92, -0.328, 1.185), (side * 0.77, -0.351, 1.20), (side * 0.64, -0.318, 1.15)], 0.021, "stone_dark", shoulder, "detail")
        block("CrownProng", (side * 0.22, 0.045, 1.895), (0.19, 0.26, 0.35), "jade", "Head", 0.046, rotation=(0, side * 0.18, 0))
    tube("ForeheadCrack", [(0.26, -0.22, 1.788), (0.18, -0.34, 1.749), (0.21, -0.36, 1.685)], 0.018, "stone_dark", "Head", "detail")
    return {"Head": (0, 0, 1.52), "LeftArm": (-0.78, 0, 0.92), "RightArm": (0.78, 0, 0.92), "LeftShoulder": (-0.775, 0, 1.066), "RightShoulder": (0.775, 0, 1.066)}, 1.07


def barrel():
    profile = [(0.015, 0.291), (0.13, 0.36), (0.37, 0.391), (0.59, 0.34), (0.70, 0.285)]
    count = 16
    for stave in range(count):
        middle = stave * math.tau / count
        half = math.pi / count * 0.93
        vertices = []
        for z, radius in profile:
            for angle in (middle - half, middle + half):
                vertices.append((math.cos(angle) * radius, math.sin(angle) * radius, z))
        faces = [(row * 2, row * 2 + 1, (row + 1) * 2 + 1, (row + 1) * 2) for row in range(len(profile) - 1)]
        obj = mesh_object("WoodStave", vertices, faces, "wood" if stave % 3 != 1 else "wood_light", mat="wood", smooth=True)
        bpy.context.view_layer.objects.active = obj
        solid = obj.modifiers.new("WoodThickness", "SOLIDIFY")
        solid.thickness = 0.029
        bpy.ops.object.modifier_apply(modifier=solid.name)
        if obj.data.color_attributes.get("Color") is not None:
            obj.data.color_attributes.remove(obj.data.color_attributes["Color"])
        paint(obj, "wood" if stave % 3 != 1 else "wood_light", "wood")
    for z, rad in ((0.13, 0.364), (0.56, 0.357)):
        hoop_vertices = []
        for height, radius in [(z - 0.044, rad + 0.02), (z + 0.044, rad + 0.02), (z + 0.044, rad - 0.017), (z - 0.044, rad - 0.017)]:
            for step in range(32):
                angle = step * math.tau / 32
                hoop_vertices.append((radius * math.cos(angle), radius * math.sin(angle), height))
        hoop_faces = []
        for row in range(4):
            for step in range(32):
                hoop_faces.append((row * 32 + step, row * 32 + (step + 1) % 32, ((row + 1) % 4) * 32 + (step + 1) % 32, ((row + 1) % 4) * 32 + step))
        mesh_object("ThickForgedHoop", hoop_vertices, hoop_faces, "ink", mat="metal")
        ring("HoopHighlight", (0, 0, z + 0.041), rad + 0.023, rad + 0.023, 0.006, "stone_light", mat="detail", count=32)
        for index in range(6):
            angle = math.tau * index / 6
            ellipsoid("HoopRivet", (math.cos(angle) * (rad + 0.018), math.sin(angle) * (rad + 0.018), z), (0.016, 0.016, 0.017), "gold", mat="metal", segments=10, rings=6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.279, depth=0.040, location=(0, 0, 0.69))
    finish(bpy.context.object, "Lid", "Body", "wood", "wood", False)
    for offset in (-0.15, 0, 0.15):
        span = math.sqrt(0.275 * 0.275 - offset * offset)
        tube("LidPlankSeam", [(offset, -span, 0.714), (offset, span, 0.714)], 0.006, "leather", mat="wood")
    diamond("EmberSeal", (0, -0.390, 0.37), 0.22, "coral", mat="metal", thickness=0.037)
    leaf("FireInsignia", (-0.015, -0.422, 0.28), (0.016, -0.431, 0.464), 0.18, "cream", "Body")
    leaf("FireInsigniaInner", (-0.013, -0.438, 0.301), (0.032, -0.447, 0.409), 0.09, "gold", "Body")
    tube("Fuse", [(0.17, -0.01, 0.704), (0.215, -0.02, 0.815), (0.16, -0.045, 0.875), (0.095, -0.092, 0.853)], 0.021, "cream", mat="wood", sides=8)
    ellipsoid("FuseEmber", (0.095, -0.092, 0.853), (0.027, 0.030, 0.034), "coral_light", mat="glow", segments=12, rings=8)
    return {}, 0.36


def pillar():
    block("Plinth", (0, 0, 0.064), (1.0, 1.0, 0.128), "stone_dark", bevel=0.035)
    block("CarvedStone", (0, 0, 0.292), (0.926, 0.931, 0.389), "stone", bevel=0.095)
    block("TopCap", (0, 0, 0.49), (0.954, 0.957, 0.10), "stone_light", bevel=0.036)
    for side in (-1, 1):
        block("CornerInlay", (side * 0.405, -0.472, 0.298), (0.058, 0.025, 0.26), "stone_dark", bevel=0.006, mat="metal")
        block("SideInlay", (side * 0.472, -0.40, 0.298), (0.025, 0.058, 0.26), "stone_dark", bevel=0.006, mat="metal")
    tube("FrontRune", [(-0.16, -0.470, 0.337), (0.0, -0.477, 0.41), (0.15, -0.470, 0.34), (0.015, -0.477, 0.23), (0.11, -0.470, 0.185)], 0.014, "stone_dark", mat="stone")
    ring("TopBorder", (0, 0, 0.548), 0.35, 0.35, 0.014, "stone_dark", mat="detail", count=4)
    diamond("TopRune", (0, -0.475, 0.297), 0.126, "stone_light", mat="stone", thickness=0.025)
    tube("TopCrack", [(-0.32, 0.15, 0.536), (-0.16, 0.035, 0.538), (-0.03, 0.09, 0.538), (0.04, -0.105, 0.536)], 0.006, "stone_dark", mat="stone")
    tube("TopCrackBranch", [(-0.16, 0.035, 0.538), (-0.21, -0.09, 0.535)], 0.006, "stone_dark", mat="stone")
    ellipsoid("MossFoot", (-0.34, 0.31, 0.138), (0.13, 0.16, 0.050), "moss", segments=14, rings=8)
    leaf("MossLeaf", (-0.34, 0.31, 0.145), (-0.29, 0.21, 0.291), 0.15, "jade", "Body")
    return {}, 0.26


def descendants(node):
    values = [node]
    for child in node.children:
        values.extend(descendants(child))
    return values


def bake_atlas(name, meshes):
    size = 1024 if name in ("Hunter", "Boss") else 512
    image = bpy.data.images.new(name + "_AlbedoAtlas", width=size, height=size, alpha=False)
    image.colorspace_settings.name = "sRGB"
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in meshes:
        mesh.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0.01, area_weight=0.5)
    bpy.ops.object.mode_set(mode="OBJECT")

    copies = []
    for mesh in meshes:
        copy = mesh.copy()
        copy.data = mesh.data.copy()
        bpy.context.collection.objects.link(copy)
        matrix = mesh.matrix_world.copy()
        copy.parent = None
        copy.matrix_world = matrix
        copies.append(copy)
        mesh.hide_render = True
    bpy.ops.object.select_all(action="DESELECT")
    for copy in copies:
        copy.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    target = bpy.context.object
    target.name = name + "_AtlasBakeTarget"
    bake_nodes = []
    for slot in target.material_slots:
        mat = slot.material
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.name = "AtlasBakeTarget"
        node.image = image
        mat.node_tree.nodes.active = node
        bake_nodes.append((mat, node))
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    scene.render.bake.use_selected_to_active = False
    bpy.ops.object.bake(type="DIFFUSE", margin=8, use_clear=True)
    image.filepath_raw = str(TEXTURE_DIR / (name.lower() + "-albedo.png"))
    image.file_format = "PNG"
    image.save()
    bpy.data.objects.remove(target, do_unlink=True)
    for mat, node in bake_nodes:
        mat.node_tree.nodes.remove(node)

    shipping = {}
    for mesh in meshes:
        mesh.hide_render = False
        attr = mesh.data.color_attributes["Color"]
        source = mesh.data.color_attributes.new(name="PaintSource", type="FLOAT_COLOR", domain="CORNER")
        for index, value in enumerate(attr.data):
            source.data[index].color = value.color
            value.color = (1, 1, 1, 1)
        mesh.data.color_attributes.active_color_index = mesh.data.color_attributes.find("Color")
        mesh.data.color_attributes.render_color_index = mesh.data.color_attributes.find("Color")
        for slot in mesh.material_slots:
            source_mat = slot.material
            if source_mat.name not in shipping:
                mat = bpy.data.materials.new(name + "_" + source_mat.name)
                mat.use_nodes = True
                mat.diffuse_color = (1, 1, 1, 1)
                nodes, links = mat.node_tree.nodes, mat.node_tree.links
                nodes.clear()
                shader = nodes.new("ShaderNodeBsdfPrincipled")
                shader.name = "AtlasPrincipled"
                source_shader = next(node for node in source_mat.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled")
                for key in ("Roughness", "Metallic", "Specular IOR Level", "Emission Color", "Emission Strength"):
                    shader.inputs[key].default_value = source_shader.inputs[key].default_value
                shader.inputs["Base Color"].default_value = (1, 1, 1, 1)
                texture = nodes.new("ShaderNodeTexImage")
                texture.name = "AlbedoAtlas"
                texture.image = image
                links.new(texture.outputs["Color"], shader.inputs["Base Color"])
                output = nodes.new("ShaderNodeOutputMaterial")
                links.new(shader.outputs["BSDF"], output.inputs["Surface"])
                shipping[source_mat.name] = mat
            slot.material = shipping[source_mat.name]
    return image


def finalize_asset(name, builder):
    global active_root
    active_root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(active_root)
    active_root.empty_display_type = "CIRCLE"
    active_root.empty_display_size = 0.60
    pivots, center_z = builder()
    bpy.context.view_layer.update()
    groups = list(active_root.children)
    meshes = []
    for group in groups:
        pieces = [obj for obj in group.children if obj.type == "MESH"]
        bpy.ops.object.select_all(action="DESELECT")
        for obj in pieces:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = pieces[0]
        if len(pieces) > 1:
            bpy.ops.object.join()
        merged = bpy.context.object
        world = merged.matrix_world.copy()
        for vertex in merged.data.vertices:
            vertex.co = world @ vertex.co
        merged.matrix_world = Matrix.Identity(4)
        merged.name = name + "_" + group.name.removeprefix(name + "_") + "Geometry"
        merged.parent = group
        meshes.append(merged)
    all_points = [vertex.co.copy() for mesh in meshes for vertex in mesh.data.vertices]
    low = Vector([min(point[axis] for point in all_points) for axis in range(3)])
    high = Vector([max(point[axis] for point in all_points) for axis in range(3)])
    offset = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
    unit_scale = 1.0 / (high.x - low.x)
    for mesh in meshes:
        for vertex in mesh.data.vertices:
            vertex.co = (vertex.co - offset) * unit_scale
    for group in groups:
        section = group.name.removeprefix(name + "_")
        pivot = (Vector(pivots.get(section, (0, 0, 0))) - offset) * unit_scale if section in pivots else Vector((0, 0, 0))
        for child in group.children:
            for vertex in child.data.vertices:
                vertex.co -= pivot
        group.location = pivot
    active_root["art_source"] = "Original rounded Blender geometry and directional albedo atlas"
    active_root["orientation"] = "Godot Y up; face +Z; pivot at base"
    bpy.context.view_layer.update()
    image = bake_atlas(name, meshes)
    glb_path = MODEL_DIR / (name.lower() + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in descendants(active_root):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = active_root
    bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", use_selection=True,
                              export_yup=True, export_apply=True, export_animations=False,
                              export_materials="EXPORT", export_extras=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    payload = glb_path.read_bytes()
    json_length, chunk_type = struct.unpack_from("<II", payload, 12)
    assert chunk_type == 0x4E4F534A
    document = json.loads(payload[20:20 + json_length])
    for node in document.get("nodes", []):
        if node.get("name", "").startswith(name + "_"):
            node["name"] = node["name"].removeprefix(name + "_")
    encoded = json.dumps(document, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
    encoded += b" " * ((4 - len(encoded) % 4) % 4)
    binary = payload[20 + json_length:]
    total = 12 + 8 + len(encoded) + len(binary)
    glb_path.write_bytes(struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(encoded), 0x4E4F534A) + encoded + binary)
    for mesh in meshes:
        mesh.data.calc_loop_triangles()
    triangle_count = sum(len(mesh.data.loop_triangles) for mesh in meshes)
    material_names = sorted({slot.material.name for mesh in meshes for slot in mesh.material_slots if slot.material is not None})
    normalized_low = (low - offset) * unit_scale
    normalized_high = (high - offset) * unit_scale
    record = {
        "asset": name.lower(), "path": "res://assets/models/" + glb_path.name,
        "root": name, "bounds": {"min": [normalized_low.x, normalized_low.z, -normalized_high.y],
                                   "max": [normalized_high.x, normalized_high.z, -normalized_low.y]},
        "center_y": (center_z - offset.z) * unit_scale,
        "height": (high.z - low.z) * unit_scale,
        "width": 1.0, "triangles": triangle_count,
        "mesh_nodes": len(meshes), "material_count": len(material_names),
        "materials": material_names, "parts": [g.name.removeprefix(name + "_") for g in groups],
        "bytes": glb_path.stat().st_size,
        "vertex_color": "COLOR_0", "textures": len(document.get("images", [])),
        "texture_size": [image.size[0], image.size[1]],
        "texture_path": "res://assets/textures/characters/" + name.lower() + "-albedo.png",
        "uv": "TEXCOORD_0", "vertex_color_role": "White multiplier; PaintSource retained in Blender",
        "source": "Original artwork authored with Blender; no third-party art",
    }
    assert len(material_names) <= 9, record
    assert triangle_count <= (24000 if name == "Hunter" else 18000 if name == "Boss" else 12000), record
    assert all("COLOR_0" in primitive["attributes"] for mesh in document["meshes"] for primitive in mesh["primitives"]), "Missing vertex paint export"
    assert all("TEXCOORD_0" in primitive["attributes"] for mesh in document["meshes"] for primitive in mesh["primitives"]), "Missing atlas UV export"
    assert len(document["images"]) == 1, "An asset must share one atlas across its animation parts"
    assert all("baseColorTexture" in mat["pbrMetallicRoughness"] for mat in document["materials"]), "Missing albedo atlas"
    asset_records.append(record)
    return active_root


roots = []
for asset_name, build in [("Hunter", hunter), ("Slime", slime), ("Golem", golem), ("Boss", boss), ("Barrel", barrel), ("Pillar", pillar)]:
    roots.append(finalize_asset(asset_name, build))

manifest = {
    "version": 1, "units": "metres", "up_axis": "Y", "front_axis": "+Z",
    "authored_in": bpy.app.version_string, "assets": asset_records,
    "total_bytes": sum(record["bytes"] for record in asset_records),
    "total_triangles": sum(record["triangles"] for record in asset_records),
    "note": "Original rounded cartoon geometry with directional albedo atlases. COLOR_0 is a white multiplier. Runtime collision remains in the battle simulation.",
}
assert manifest["total_triangles"] <= 65000, manifest["total_triangles"]
(MODEL_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

for root, position in zip(roots, [(-1.8, -1.2, 0), (0, -1.2, 0), (1.8, -1.2, 0), (-1.8, 1.1, 0), (0, 1.1, 0), (1.8, 1.1, 0)]):
    root.location = position

preview_material = bpy.data.materials.new("PreviewWarmPaper")
preview_material.use_nodes = True
preview_shader = next(node for node in preview_material.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled")
preview_shader.inputs["Base Color"].default_value = (*rgb("dae8e4"), 1)
preview_shader.inputs["Roughness"].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.016))
floor = bpy.context.object
floor.name = "PreviewFloor"
floor.data.materials.append(preview_material)

world = bpy.context.scene.world or bpy.data.worlds.new("SoftStudioWorld")
bpy.context.scene.world = world
world.use_nodes = True
world_shader = next(node for node in world.node_tree.nodes if node.bl_idname == "ShaderNodeBackground")
world_shader.inputs["Color"].default_value = (*rgb("cde7f0"), 1)
world_shader.inputs["Strength"].default_value = 0.30

for name, position, power, color, size in [
    ("ClearKey", (-3, -4, 7), 400, (1.0, 0.98, 0.91), 5.0),
    ("CoolFill", (5, 0, 4), 180, (0.78, 0.91, 1.0), 5.0),
    ("Rim", (0, 5, 6), 240, (1.0, 1.0, 0.96), 4.0),
]:
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector((0, 0, 0.55)) - obj.location).to_track_quat("-Z", "Y").to_euler()

camera_data = bpy.data.cameras.new("CharacterContactCamera")
camera = bpy.data.objects.new("CharacterContactCamera", camera_data)
bpy.context.collection.objects.link(camera)
camera.location = (2.4, -8.8, 9.8)
camera.rotation_euler = (Vector((0, 0, 0.45)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.type = "ORTHO"
camera_data.ortho_scale = 6.50
bpy.context.scene.camera = camera
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 1200
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = -0.2
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(PREVIEW_DIR / "characters-contact.png")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE_DIR / "characters.blend"))
bpy.ops.render.render(write_still=True)
for root in roots:
    root.hide_render = True
    for obj in descendants(root):
        obj.hide_render = True
hero = roots[0]
hero.location = (0, 0, 0)
for obj in descendants(hero):
    obj.hide_render = False
camera.location = (2.0, -6.5, 5.5)
camera.rotation_euler = (Vector((0, 0, 0.85)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.ortho_scale = 2.1
scene.render.resolution_x = 700
scene.render.resolution_y = 850
scene.render.filepath = str(PREVIEW_DIR / "characters-hunter-cartoon.png")
bpy.ops.render.render(write_still=True)
print(json.dumps(manifest, indent=2))
