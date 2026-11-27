"""Author the original hand-painted Ricochet Hunter model set in Blender.

The editable brush studies, rounded geometry, pivots and GLB atlases are authored
here. Material marks follow the structure; no photos or noise textures are used.
"""

from array import array
from pathlib import Path
import json
import math
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunter_animation import (ANIMATION_FPS, HUNTER_FORKS, HUNTER_HAND_DRAWN,
                              HUNTER_HAND_REST, HUNTER_POUCH_OFFSET, HUNTER_SHOULDER,
                              author_hunter_animation, hunter_elbow)
from model_export import descendants, export_model

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "assets" / "models"
PREVIEW_DIR = ROOT / "art" / "previews"
SOURCE_DIR = ROOT / "art" / "source"
TEXTURE_DIR = ROOT / "assets" / "textures" / "characters"
PAINT_DIR = SOURCE_DIR / "character_paint"
for directory in (MODEL_DIR, PREVIEW_DIR, TEXTURE_DIR, PAINT_DIR):
    directory.mkdir(parents=True, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def linear_channel(value):
    value = value / 255.0
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def rgb(value):
    value = value.lstrip("#")
    return tuple(linear_channel(int(value[index:index + 2], 16)) for index in (0, 2, 4))


COLORS = {
    "ivory": rgb("eef0d8"), "stone": rgb("668c94"),
    "stone_light": rgb("95b1ac"), "stone_dark": rgb("375a69"),
    "ink": rgb("304b54"), "blue": rgb("467f9e"),
    "blue_light": rgb("82b4bd"), "jade": rgb("58a77b"),
    "jade_light": rgb("b7d879"), "moss": rgb("7dab68"),
    "gold": rgb("e5b75d"), "ochre": rgb("e89a4e"),
    "coral": rgb("b65f3c"), "coral_light": rgb("e9a983"),
    "skin": rgb("edc49b"), "skin_light": rgb("f4dec0"),
    "wood": rgb("a66b46"), "wood_light": rgb("dbaf76"),
    "leather": rgb("674b41"), "cream": rgb("f4dec0"),
    "glow": rgb("ffe2a0"), "teal_dark": rgb("2c536c"),
    "pillar": rgb("aabbb0"), "pillar_light": rgb("d5d9bd"),
    "pillar_dark": rgb("718b86"),
}


class BrushStudy:
    """Rasterize explicit hand-designed paths and keep an editable SVG master."""

    def __init__(self, name, tone=0.96, size=512):
        self.name, self.size = name, size
        self.pixels = array("f", [tone, tone, tone, 1.0]) * (size * size)
        shade = round(tone * 255)
        self.elements = [f'<rect width="512" height="512" fill="rgb({shade},{shade},{shade})"/>']

    def blend(self, x, y, tone, opacity):
        if not (0 <= x < self.size and 0 <= y < self.size):
            return
        offset = ((self.size - y - 1) * self.size + x) * 4
        for channel in range(3):
            self.pixels[offset + channel] += (tone - self.pixels[offset + channel]) * opacity

    def polygon(self, points, tone):
        low_y = max(0, math.floor(min(point[1] for point in points)))
        high_y = min(self.size - 1, math.ceil(max(point[1] for point in points)))
        for y in range(low_y, high_y + 1):
            intersections = []
            for first, second in zip(points, points[1:] + points[:1]):
                if (first[1] <= y + 0.5 < second[1]) or (second[1] <= y + 0.5 < first[1]):
                    intersections.append(first[0] + (y + 0.5 - first[1]) * (second[0] - first[0]) / (second[1] - first[1]))
            intersections.sort()
            for left, right in zip(intersections[::2], intersections[1::2]):
                for x in range(max(0, math.floor(left)), min(self.size, math.ceil(right))):
                    self.blend(x, y, tone, 1)
        shade = round(tone * 255)
        coordinates = " ".join(f"{x},{y}" for x, y in points)
        self.elements.append(f'<polygon points="{coordinates}" fill="rgb({shade},{shade},{shade})"/>')

    def stroke(self, points, width, tone, opacity=1):
        radius = width / 2
        for first, second in zip(points, points[1:]):
            dx, dy = second[0] - first[0], second[1] - first[1]
            length_sq = dx * dx + dy * dy
            low_x = max(0, math.floor(min(first[0], second[0]) - radius - 1))
            high_x = min(self.size - 1, math.ceil(max(first[0], second[0]) + radius + 1))
            low_y = max(0, math.floor(min(first[1], second[1]) - radius - 1))
            high_y = min(self.size - 1, math.ceil(max(first[1], second[1]) + radius + 1))
            for y in range(low_y, high_y + 1):
                for x in range(low_x, high_x + 1):
                    ratio = min(1, max(0, ((x + 0.5 - first[0]) * dx + (y + 0.5 - first[1]) * dy) / length_sq)) if length_sq else 0
                    distance = math.hypot(x + 0.5 - first[0] - ratio * dx, y + 0.5 - first[1] - ratio * dy)
                    coverage = min(1, max(0, radius + 0.7 - distance))
                    if coverage:
                        self.blend(x, y, tone, coverage * opacity)
        shade = round(tone * 255)
        coordinates = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        self.elements.append(f'<polyline points="{coordinates}" fill="none" stroke="rgb({shade},{shade},{shade})" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>')

    def curve(self, points, width, tone, opacity=1):
        first, handle_one, handle_two, last = points
        samples = []
        for index in range(41):
            t = index / 40
            samples.append(tuple((1 - t) ** 3 * first[axis] + 3 * (1 - t) ** 2 * t * handle_one[axis] + 3 * (1 - t) * t * t * handle_two[axis] + t ** 3 * last[axis] for axis in (0, 1)))
        self.stroke(samples, width, tone, opacity)

    def save(self):
        image = bpy.data.images.new(self.name + "_BrushStudy", width=self.size, height=self.size, alpha=False)
        image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(self.pixels)
        image.filepath_raw = str(PAINT_DIR / (self.name + ".png"))
        image.file_format = "PNG"
        image.save()
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">\n' + "\n".join(self.elements) + "\n</svg>\n"
        (PAINT_DIR / (self.name + ".svg")).write_text(svg, encoding="utf-8")
        return image


def brush_studies():
    fabric = BrushStudy("fabric")
    fabric.polygon([(20, 0), (84, 0), (119, 171), (105, 334), (72, 512), (15, 512), (62, 319), (70, 139)], 0.86)
    fabric.polygon([(329, 0), (365, 0), (336, 172), (357, 349), (413, 512), (353, 512), (316, 336), (319, 165)], 0.84)
    fabric.curve([(124, 507), (202, 397), (203, 228), (166, 49)], 22, 1.0)
    fabric.curve([(397, 436), (343, 302), (373, 151), (414, 37)], 15, 1.0)
    fabric.curve([(167, 476), (223, 492), (281, 486), (337, 454)], 8, 0.88)

    stone = BrushStudy("stone", 0.94)
    stone.polygon([(0, 0), (512, 0), (512, 56), (401, 51), (329, 78), (216, 48), (106, 65), (0, 44)], 1.0)
    stone.polygon([(0, 0), (42, 46), (34, 206), (53, 308), (32, 512), (0, 512)], 0.99)
    stone.polygon([(113, 414), (154, 391), (272, 414), (365, 386), (478, 395), (512, 441), (512, 512), (139, 512)], 0.88)
    stone.stroke([(367, 21), (350, 90), (371, 121), (340, 157)], 8, 0.72)
    stone.stroke([(351, 91), (405, 105)], 5, 0.77)
    stone.stroke([(374, 21), (358, 87), (379, 117)], 5, 1.0)
    stone.polygon([(28, 301), (54, 284), (98, 301), (90, 318), (39, 326)], 0.99)
    stone.polygon([(440, 223), (471, 211), (488, 236), (461, 244)], 0.99)

    wood = BrushStudy("wood-staves", 0.93)
    for points, width, tone in [
        ([(33, 0), (11, 161), (59, 332), (43, 512)], 10, 0.74),
        ([(115, 0), (151, 182), (96, 307), (129, 512)], 9, 0.75),
        ([(227, 0), (192, 202), (226, 388), (218, 512)], 8, 0.79),
        ([(303, 0), (331, 163), (290, 328), (321, 512)], 11, 0.74),
        ([(417, 0), (448, 172), (404, 383), (443, 512)], 9, 0.76),
        ([(488, 0), (470, 221), (502, 381), (485, 512)], 6, 0.82),
    ]:
        wood.curve(points, width, tone)
        wood.curve([(x + 8, y) for x, y in points], width * 0.7, 1.0)
    wood.curve([(70, 168), (118, 172), (135, 250), (82, 271)], 10, 0.78)
    wood.curve([(82, 271), (48, 241), (52, 192), (70, 168)], 8, 0.79)
    wood.curve([(82, 192), (100, 205), (106, 235), (87, 246)], 6, 0.76)
    wood.curve([(349, 301), (393, 336), (386, 400), (357, 421)], 8, 0.79)
    wood.polygon([(178, 0), (201, 0), (180, 203), (181, 433), (199, 512), (178, 512), (166, 397), (164, 183)], 0.97)

    end = BrushStudy("wood-end", 0.96)
    end.stroke([(167, 0), (163, 193), (168, 512)], 9, 0.72)
    end.stroke([(343, 0), (348, 289), (341, 512)], 8, 0.74)
    for points, width, tone in [
        ([(33, 189), (114, 81), (347, 66), (474, 190)], 8, 0.80),
        ([(474, 190), (533, 341), (268, 421), (78, 352)], 7, 0.82),
        ([(78, 352), (12, 311), (10, 219), (33, 189)], 8, 0.80),
        ([(142, 220), (215, 124), (374, 191), (391, 267)], 7, 0.82),
        ([(391, 267), (365, 333), (201, 369), (127, 285)], 8, 0.82),
        ([(225, 243), (266, 210), (311, 245), (300, 278)], 6, 0.75),
    ]:
        end.curve(points, width, tone)
    end.curve([(46, 172), (148, 43), (367, 57), (490, 188)], 8, 1.0)

    leaves = BrushStudy("leaf", 0.95)
    leaves.polygon([(251, 0), (278, 83), (270, 229), (253, 512), (0, 512), (0, 0)], 0.82)
    leaves.curve([(246, 504), (270, 341), (264, 155), (255, 0)], 14, 1.0)
    for points in [
        [(262, 354), (199, 321), (163, 261), (99, 257)],
        [(265, 269), (207, 239), (171, 185), (141, 161)],
        [(261, 160), (218, 141), (198, 97), (183, 82)],
        [(260, 353), (325, 326), (355, 285), (426, 266)],
        [(267, 267), (311, 233), (330, 185), (374, 150)],
        [(260, 160), (293, 136), (308, 95), (328, 75)],
    ]:
        leaves.curve(points, 7, 0.97)

    leather = BrushStudy("leather", 0.93)
    leather.polygon([(19, 19), (493, 19), (474, 48), (44, 55), (39, 472), (19, 493)], 1.0)
    leather.stroke([(52, 68), (57, 440), (111, 466), (440, 460)], 7, 0.77)
    leather.curve([(102, 197), (189, 129), (377, 133), (433, 253)], 25, 0.98)
    for x, y in [(82, 430), (146, 447), (214, 447), (283, 446), (350, 444), (417, 434)]:
        leather.stroke([(x - 8, y), (x + 8, y - 2)], 5, 1.0)

    sap = BrushStudy("sap", 0.96)
    sap.polygon([(321, 0), (512, 0), (512, 512), (355, 512), (396, 381), (381, 251), (349, 153)], 0.87)
    sap.curve([(126, 188), (123, 128), (194, 63), (235, 99)], 37, 1.0)
    sap.curve([(98, 373), (139, 407), (169, 413), (197, 410)], 21, 0.99)

    hair = BrushStudy("hair", 0.95)
    hair.curve([(114, 459), (52, 350), (65, 173), (126, 40)], 26, 0.81)
    hair.curve([(241, 512), (288, 371), (188, 137), (249, 0)], 18, 0.86)
    hair.curve([(385, 463), (433, 323), (353, 149), (406, 20)], 23, 0.84)
    hair.curve([(157, 413), (125, 248), (141, 142), (165, 93)], 18, 1.0)
    hair.curve([(316, 411), (335, 270), (273, 162), (290, 61)], 16, 0.99)
    return {study.name: study.save() for study in (fabric, stone, wood, end, leaves, leather, sap, hair)}


STUDIES = brush_studies()


def material(name, roughness, study=None, metallic=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1, 1, 1, 1)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.name = "SourcePrincipled"
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Specular IOR Level"].default_value = 0.17
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "Color"
    albedo = vertex.outputs["Color"]
    if study is not None:
        uv = nodes.new("ShaderNodeUVMap")
        uv.uv_map = "PaintUV"
        texture = nodes.new("ShaderNodeTexImage")
        texture.name = "EditableBrushStudy"
        texture.image = STUDIES[study]
        texture.extension = "EXTEND"
        links.new(uv.outputs["UV"], texture.inputs["Vector"])
        pigment = nodes.new("ShaderNodeMixRGB")
        pigment.blend_type = "MULTIPLY"
        pigment.inputs[0].default_value = 1
        links.new(vertex.outputs["Color"], pigment.inputs[1])
        links.new(texture.outputs["Color"], pigment.inputs[2])
        albedo = pigment.outputs[0]
    links.new(albedo, shader.inputs["Base Color"])
    if emission is not None:
        shader.inputs["Emission Color"].default_value = (*emission, 1)
        shader.inputs["Emission Strength"].default_value = 0.35
    return mat


MATS = {
    "cloth": material("ToonFabric", 0.93, "fabric"),
    "leaf": material("ToonLeaf", 0.90, "leaf"),
    "sap": material("ToonSap", 0.79, "sap"),
    "skin": material("FaceSkin", 0.86),
    "stone": material("ToonStone", 0.98, "stone"),
    "wood": material("ToonWood", 0.91, "wood-staves"),
    "wood_end": material("ToonWoodEnd", 0.91, "wood-end"),
    "hair": material("ToonHair", 0.96, "hair"),
    "leather": material("ToonLeather", 0.91, "leather"),
    "metal": material("ToonMetal", 0.63, metallic=0.12),
    "glow": material("AmberCore", 0.76, emission=COLORS["glow"]),
    "detail": material("DetailInk", 0.98),
    "eye": material("EyeSurface", 0.67),
}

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


def paint(obj, color, mat="cloth", shade=0.085):
    base = COLORS[color] if isinstance(color, str) else color
    if not obj.data.materials:
        obj.data.materials.append(MATS[mat])
    attr = obj.data.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
    low = Vector([min(vertex.co[axis] for vertex in obj.data.vertices) for axis in range(3)])
    high = Vector([max(vertex.co[axis] for vertex in obj.data.vertices) for axis in range(3)])
    for polygon in obj.data.polygons:
        for loop_index in polygon.loop_indices:
            co = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            height = (co.z - low.z) / (high.z - low.z) if high.z != low.z else 0.5
            factor = 1.0 + shade * (height * 2 - 1)
            if mat == "stone":
                edge = max(abs((co[axis] - low[axis]) / (high[axis] - low[axis]) * 2 - 1) for axis in range(3) if high[axis] != low[axis])
                factor += max(0, edge - 0.65) * 0.22
            attr.data[loop_index].color = (*[min(1, channel * factor) for channel in base], 1)
    return obj


def surface_uv(obj, mode="faces"):
    layer = obj.data.uv_layers.get("PaintUV") or obj.data.uv_layers.new(name="PaintUV")
    low = Vector([min(vertex.co[axis] for vertex in obj.data.vertices) for axis in range(3)])
    high = Vector([max(vertex.co[axis] for vertex in obj.data.vertices) for axis in range(3)])
    span = high - low
    def unit(co, axis):
        return (co[axis] - low[axis]) / span[axis] if span[axis] else 0.5
    for polygon in obj.data.polygons:
        normal_axis = max(range(3), key=lambda axis: abs(polygon.normal[axis]))
        for loop_index in polygon.loop_indices:
            co = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            if mode == "cylinder":
                uv = ((math.atan2(co.y, co.x) + math.pi) / math.tau, unit(co, 2))
                if polygon.center.y < 0 and polygon.center.x < 0 and uv[0] > 0.9:
                    uv = (uv[0] - 1, uv[1])
            elif mode == "top":
                uv = (unit(co, 0), unit(co, 1))
            elif mode == "front" or normal_axis == 1:
                uv = (unit(co, 0), unit(co, 2))
            elif normal_axis == 0:
                uv = (unit(co, 1), unit(co, 2))
            else:
                uv = (unit(co, 0), unit(co, 1))
            layer.data[loop_index].uv = uv
    return obj


def finish(obj, name, section, color, mat="cloth", smooth=True):
    obj.name = active_root.name + "_Mesh_" + name
    bpy.ops.object.select_all(action="DESELECT")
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
    surface_uv(obj, "front" if mat in ("cloth", "hair", "leather", "sap") else "faces")
    obj.parent = part(section)
    obj.select_set(False)
    return obj


def ellipsoid(name, center, scale, color, section="Body", mat="cloth", segments=16, rings=10):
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
    bevel_mod.segments = 2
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
    across = along.cross(Vector((0, -1, 0))).normalized()
    bulge = Vector((0, -0.028, 0.012))
    vertices = [tuple(start), tuple(start + along * 0.29 - across * width * 0.53),
                tuple(start + along * 0.64 - across * width * 0.41), tuple(tip),
                tuple(start + along * 0.66 + across * width * 0.46),
                tuple(start + along * 0.32 + across * width * 0.49),
                tuple(start + along * 0.43 + bulge)]
    faces = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]
    obj = mesh_object(name, vertices, faces, color, section, "leaf", False)
    bpy.context.view_layer.objects.active = obj
    solid = obj.modifiers.new("LeafThickness", "SOLIDIFY")
    solid.thickness = 0.015
    bpy.ops.object.modifier_apply(modifier=solid.name)
    obj.data.color_attributes.remove(obj.data.color_attributes["Color"])
    paint(obj, color, "leaf", 0.05)
    layer = obj.data.uv_layers["PaintUV"]
    for loop_index, loop in enumerate(obj.data.loops):
        co = obj.data.vertices[loop.vertex_index].co - start
        layer.data[loop_index].uv = (0.5 + co.dot(across) / width, co.dot(along) / along.length_squared)
    return obj


def diamond(name, center, width, color, section="Body", mat="metal", thickness=0.025):
    return block(name, center, (width, thickness, width), color, section, width * 0.1, mat, (0, math.pi / 4, 0))


def eye(name, x, y, z, size=0.06, section="Head", golden=False):
    ellipsoid(name + "Socket", (x, y, z), (size * 1.10, size * 0.43, size * 1.34), "ink", section, "eye", 12, 8)
    ellipsoid(name + "White", (x, y - size * 0.22, z + size * 0.04), (size * 0.91, size * 0.34, size * 1.15), "glow" if golden else "cream", section, "glow" if golden else "eye", 12, 8)
    if not golden:
        ellipsoid(name + "Pupil", (x + size * 0.09, y - size * 0.50, z + size * 0.03), (size * 0.53, size * 0.19, size * 0.82), "ink", section, "eye", 12, 8)
        ellipsoid(name + "Catchlight", (x - size * 0.16, y - size * 0.69, z + size * 0.42), (size * 0.18, size * 0.10, size * 0.23), "cream", section, "eye", 10, 6)


def hunter():
    ellipsoid("BlueTunic", (0, 0.015, 0.68), (0.24, 0.175, 0.265), "blue")
    for side in (-1, 1):
        ellipsoid("Trouser", (side * 0.115, 0.01, 0.29), (0.11, 0.125, 0.215), "teal_dark")
        ellipsoid("Boot", (side * 0.12, -0.055, 0.11), (0.12, 0.182, 0.11), "leather", mat="leather")
        block("BootSole", (side * 0.12, -0.055, 0.033), (0.242, 0.345, 0.058), "ink", bevel=0.025, mat="leather")
        tube("BootStitch", [(side * 0.12 - 0.08, -0.201, 0.12), (side * 0.12, -0.223, 0.145), (side * 0.12 + 0.08, -0.201, 0.12)], 0.009, "wood_light", mat="detail")
    ring("Belt", (0, 0, 0.485), 0.228, 0.168, 0.027, "leather", mat="leather")
    block("Buckle", (0, -0.19, 0.487), (0.104, 0.04, 0.086), "gold", bevel=0.012, mat="metal")
    block("BuckleHole", (0, -0.214, 0.487), (0.058, 0.012, 0.045), "ink", bevel=0.008, mat="detail")
    tube("CoatSeam", [(-0.005, -0.157, 0.555), (-0.015, -0.184, 0.69), (0, -0.158, 0.875)], 0.011, "teal_dark", mat="detail")
    for z in (0.62, 0.72, 0.82):
        ellipsoid("CoatButton", (0.035, -0.178, z), (0.02, 0.016, 0.02), "gold", mat="metal", segments=12, rings=8)
    for side in (-1, 1):
        tube("PocketStitch", [(side * 0.065, -0.16, 0.59), (side * 0.12, -0.158, 0.565), (side * 0.18, -0.129, 0.59)], 0.006, "blue_light", mat="detail")
    vertices = []
    rows = [(0.95, 0.225, 0.1), (0.81, 0.272, 0.15), (0.60, 0.30, 0.20), (0.43, 0.315, 0.25)]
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
    tube("CapeHem", [(-0.315, 0.278, 0.445), (-0.24, 0.27, 0.425), (-0.12, 0.317, 0.44), (0, 0.267, 0.425), (0.12, 0.317, 0.44), (0.24, 0.27, 0.425), (0.315, 0.278, 0.445)], 0.009, "blue_light", "Cape", "detail", 8)
    tube("CapeCollar", [(-0.22, -0.015, 0.94), (-0.15, -0.14, 0.935), (0, -0.184, 0.924), (0.15, -0.14, 0.935), (0.22, -0.015, 0.94)], 0.05, "blue", "Cape", sides=10)
    block("Satchel", (-0.25, 0.04, 0.565), (0.18, 0.17, 0.19), "wood", bevel=0.047, mat="leather")
    block("SatchelFlap", (-0.25, -0.055, 0.605), (0.173, 0.043, 0.098), "wood_light", bevel=0.023, mat="leather")
    ellipsoid("BagClasp", (-0.25, -0.084, 0.58), (0.025, 0.016, 0.027), "gold", mat="metal", segments=12, rings=8)
    tube("BagStrap", [(-0.2, -0.11, 0.86), (-0.2, -0.192, 0.715), (-0.245, -0.10, 0.58)], 0.025, "leather", mat="leather", sides=8)
    elbow = hunter_elbow(HUNTER_HAND_REST)
    sleeve = ellipsoid("LeftSleeve", (HUNTER_SHOULDER + elbow) / 2,
                        (0.093, 0.089, 0.194), "blue", "LeftArm")
    sleeve.rotation_euler = (elbow - HUNTER_SHOULDER).to_track_quat('Z', 'Y').to_euler()
    tube("LeftForearm", [elbow, HUNTER_HAND_REST], 0.064, "blue", "LeftForearm", "cloth", 10)
    ellipsoid("DrawHand", HUNTER_HAND_REST, (0.073, 0.073, 0.079), "skin", "DrawHand", "skin")
    ellipsoid("DrawThumb", HUNTER_HAND_REST + Vector((-0.017, -0.046, 0.025)),
               (0.036, 0.035, 0.047), "skin_light", "DrawHand", "skin", 14, 8)
    pouch = HUNTER_HAND_REST + HUNTER_POUCH_OFFSET
    ellipsoid("LeatherShotPouch", pouch, (0.048, 0.027, 0.034),
               "leather", "DrawHand", "leather", 12, 6)
    ellipsoid("RightSleeve", (0.276, -0.025, 0.80), (0.103, 0.106, 0.15), "blue", "RightArm")
    ellipsoid("RightForearm", (0.365, -0.13, 0.815), (0.095, 0.136, 0.084), "blue", "RightArm")
    ellipsoid("RightHand", (0.445, -0.23, 0.845), (0.081, 0.071, 0.091), "skin", "RightArm", "skin")
    tube("SlingshotGrip", [(0.45, -0.31, 0.755), (0.45, -0.31, 0.91), (0.45, -0.31, 0.98)], 0.038, "wood", "RightArm", "wood", 10)
    tube("ForkLeft", [(0.45, -0.31, 0.915), (0.345, -0.31, 1.00), (0.34, -0.31, 1.09)], 0.032, "wood_light", "RightArm", "wood", 10)
    tube("ForkRight", [(0.45, -0.31, 0.915), (0.56, -0.31, 1.00), (0.57, -0.31, 1.09)], 0.032, "wood_light", "RightArm", "wood", 10)
    ring("GripWrap", (0.45, -0.31, 0.805), 0.041, 0.041, 0.012, "coral", "RightArm", "detail", count=16)
    for section, fork in HUNTER_FORKS.items():
        tube(section, [fork, pouch], 0.013, "cream", section, "detail", 8)
    ellipsoid("HairSkull", (0, 0.03, 1.265), (0.347, 0.285, 0.337), "leather", "Head", "hair", 20, 12)
    ellipsoid("Face", (0, -0.198, 1.238), (0.30, 0.15, 0.263), "skin", "Head", "skin", 20, 12)
    for side in (-1, 1):
        ellipsoid("Ear", (side * 0.302, -0.11, 1.236), (0.053, 0.047, 0.075), "skin", "Head", "skin", 16, 10)
        ellipsoid("EarInset", (side * 0.319, -0.151, 1.236), (0.023, 0.012, 0.042), "coral_light", "Head", "detail", 12, 8)
        ellipsoid("Sideburn", (side * 0.285, -0.16, 1.345), (0.061, 0.046, 0.12), "leather", "Head", "hair", 14, 8)
    for x, z, tilt in [(-0.18, 1.436, -0.25), (-0.075, 1.463, -0.18), (0.04, 1.46, 0.12), (0.16, 1.435, 0.3)]:
        lock = ellipsoid("CurvedFringe", (x, -0.292, z - 0.055), (0.088, 0.052, 0.09), "leather", "Head", "hair", 14, 8)
        lock.rotation_euler.y = tilt
    ellipsoid("HatCrown", (0, 0.035, 1.533), (0.353, 0.267, 0.174), "ochre", "Head", segments=20, rings=12)
    ring("HatBand", (0, 0.032, 1.50), 0.344, 0.258, 0.018, "coral", "Head", count=24)
    ellipsoid("HatBrim", (0, -0.123, 1.488), (0.355, 0.155, 0.033), "gold", "Head", segments=20, rings=8)
    tube("BrimSeam", [(-0.29, -0.194, 1.502), (-0.15, -0.251, 1.502), (0, -0.27, 1.502), (0.15, -0.251, 1.502), (0.29, -0.194, 1.502)], 0.008, "coral", "Head", "detail")
    leaf("HatLeaf", (-0.29, 0.04, 1.532), (-0.36, 0.03, 1.735), 0.14, "jade_light", "Head")
    eye("LeftEye", -0.108, -0.342, 1.275, 0.066)
    eye("RightEye", 0.108, -0.342, 1.275, 0.066)
    ellipsoid("Nose", (0, -0.37, 1.195), (0.043, 0.039, 0.036), "skin_light", "Head", "skin", 16, 10)
    for side in (-1, 1):
        tube("Brow", [(side * 0.17, -0.319, 1.379), (side * 0.12, -0.347, 1.395), (side * 0.065, -0.335, 1.385)], 0.017, "leather", "Head", "detail", 8)
        ellipsoid("Cheek", (side * 0.191, -0.311, 1.196), (0.039, 0.012, 0.023), "coral_light", "Head", "detail", 14, 8)
    tube("Smile", [(-0.065, -0.317, 1.139), (0, -0.344, 1.119), (0.065, -0.317, 1.139)], 0.013, "leather", "Head", "detail", 8)
    ellipsoid("SmileTooth", (0, -0.35, 1.133), (0.029, 0.008, 0.01), "cream", "Head", "eye", 10, 6)
    diamond("Charm", (0.153, -0.18, 0.76), 0.074, "jade_light", "Charm", "metal")
    return {"Head": (0, 0, 1.23), "Cape": (0, 0.10, 0.94),
            "LeftArm": HUNTER_SHOULDER, "LeftForearm": elbow,
            "DrawHand": HUNTER_HAND_REST, **HUNTER_FORKS,
            "RightArm": (0.23, 0, 0.88), "Charm": (0.153, -0.18, 0.76)}, 0.82


def slime():
    profile = [(0.0, 0.32), (0.065, 0.438), (0.17, 0.50), (0.30, 0.477), (0.44, 0.412), (0.60, 0.335), (0.74, 0.218), (0.83, 0.068), (0.842, 0.006)]
    segments = 24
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
    mesh_object("SculptedBody", vertices, faces, "jade", "Body", "sap")
    ellipsoid("LeftLobe", (-0.28, -0.005, 0.11), (0.205, 0.255, 0.10), "moss", mat="sap", segments=18, rings=8)
    ellipsoid("RightLobe", (0.29, 0.00, 0.095), (0.20, 0.25, 0.089), "moss", mat="sap", segments=18, rings=8)
    eye("LeftEye", -0.15, -0.347, 0.447, 0.082)
    eye("RightEye", 0.145, -0.347, 0.447, 0.082)
    tube("LeftBrow", [(-0.205, -0.317, 0.552), (-0.145, -0.352, 0.568), (-0.075, -0.343, 0.536)], 0.021, "moss", "Head", "detail", sides=8)
    tube("RightBrow", [(0.065, -0.343, 0.535), (0.127, -0.352, 0.567), (0.197, -0.317, 0.552)], 0.021, "moss", "Head", "detail", sides=8)
    tube("Mouth", [(-0.087, -0.369, 0.316), (-0.015, -0.395, 0.294), (0.060, -0.375, 0.317)], 0.022, "moss", "Head", "detail")
    for side in (-1, 1):
        ellipsoid("SoftCheek", (side * 0.285, -0.305, 0.345), (0.09, 0.036, 0.065), "jade_light", "Head", "sap", 14, 8)
        ellipsoid("LittleHand", (side * 0.455, -0.03, 0.27), (0.084, 0.095, 0.112), "jade_light", mat="sap", segments=18, rings=10)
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
    count = 32
    vertices = [(math.cos(index * math.tau / count) * radius, math.sin(index * math.tau / count) * radius, z) for z, radius in profile for index in range(count)]
    faces = []
    for row in range(len(profile) - 1):
        for index in range(count):
            nex = (index + 1) % count
            faces.append((row * count + index, row * count + nex, (row + 1) * count + nex, (row + 1) * count + index))
    faces.extend([tuple(range(count - 1, -1, -1)), tuple((len(profile) - 1) * count + index for index in range(count))])
    surface_uv(mesh_object("BulgedWoodStaves", vertices, faces, "wood", mat="wood"), "cylinder")
    for z, rad in ((0.13, 0.364), (0.56, 0.357)):
        hoop_vertices = []
        for height, radius in [(z - 0.044, rad + 0.02), (z + 0.044, rad + 0.02), (z + 0.044, rad - 0.017), (z - 0.044, rad - 0.017)]:
            for step in range(24):
                angle = step * math.tau / 24
                hoop_vertices.append((radius * math.cos(angle), radius * math.sin(angle), height))
        hoop_faces = []
        for row in range(4):
            for step in range(24):
                hoop_faces.append((row * 24 + step, row * 24 + (step + 1) % 24, ((row + 1) % 4) * 24 + (step + 1) % 24, ((row + 1) % 4) * 24 + step))
        mesh_object("ThickForgedHoop", hoop_vertices, hoop_faces, "ink", mat="metal")
        ring("HoopHighlight", (0, 0, z + 0.041), rad + 0.023, rad + 0.023, 0.006, "stone_light", mat="detail", count=24)
        for index in range(6):
            angle = math.tau * index / 6
            ellipsoid("HoopRivet", (math.cos(angle) * (rad + 0.018), math.sin(angle) * (rad + 0.018), z), (0.016, 0.016, 0.017), "gold", mat="metal", segments=10, rings=6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.279, depth=0.040, location=(0, 0, 0.69))
    surface_uv(finish(bpy.context.object, "Lid", "Body", "wood_light", "wood_end", False), "top")
    for offset in (-0.10, 0.10):
        span = math.sqrt(0.275 * 0.275 - offset * offset)
        tube("LidPlankSeam", [(offset, -span, 0.714), (offset, span, 0.714)], 0.006, "leather", mat="wood")
    diamond("EmberSeal", (0, -0.390, 0.37), 0.22, "coral", mat="metal", thickness=0.037)
    leaf("FireInsignia", (-0.015, -0.422, 0.28), (0.016, -0.431, 0.464), 0.18, "cream", "Body")
    leaf("FireInsigniaInner", (-0.013, -0.438, 0.301), (0.032, -0.447, 0.409), 0.09, "gold", "Body")
    tube("Fuse", [(0.17, -0.01, 0.704), (0.215, -0.02, 0.815), (0.16, -0.045, 0.875), (0.095, -0.092, 0.853)], 0.021, "cream", mat="wood", sides=8)
    ellipsoid("FuseEmber", (0.095, -0.092, 0.853), (0.027, 0.030, 0.034), "coral_light", mat="glow", segments=12, rings=8)
    return {}, 0.36


def pillar():
    block("Plinth", (0, 0, 0.064), (1.0, 1.0, 0.128), "pillar_dark", bevel=0.035)
    block("CarvedStone", (0, 0, 0.292), (0.926, 0.931, 0.389), "pillar", bevel=0.095)
    block("TopCap", (0, 0, 0.49), (0.954, 0.957, 0.10), "pillar_light", bevel=0.036)
    for side in (-1, 1):
        block("CornerInlay", (side * 0.405, -0.472, 0.298), (0.058, 0.025, 0.26), "pillar_dark", bevel=0.006, mat="metal")
        block("SideInlay", (side * 0.472, -0.40, 0.298), (0.025, 0.058, 0.26), "pillar_dark", bevel=0.006, mat="metal")
    tube("FrontRune", [(-0.16, -0.470, 0.337), (0.0, -0.477, 0.41), (0.15, -0.470, 0.34), (0.015, -0.477, 0.23), (0.11, -0.470, 0.185)], 0.014, "pillar_dark", mat="stone")
    ring("TopBorder", (0, 0, 0.548), 0.35, 0.35, 0.014, "pillar_dark", mat="detail", count=4)
    diamond("TopRune", (0, -0.475, 0.297), 0.126, "pillar_light", mat="stone", thickness=0.025)
    tube("TopCrack", [(-0.32, 0.15, 0.536), (-0.16, 0.035, 0.538), (-0.03, 0.09, 0.538), (0.04, -0.105, 0.536)], 0.006, "pillar_dark", mat="stone")
    tube("TopCrackBranch", [(-0.16, 0.035, 0.538), (-0.21, -0.09, 0.535)], 0.006, "pillar_dark", mat="stone")
    ellipsoid("MossFoot", (-0.34, 0.31, 0.138), (0.13, 0.16, 0.050), "moss", segments=14, rings=8)
    leaf("MossLeaf", (-0.34, 0.31, 0.145), (-0.29, 0.21, 0.291), 0.15, "jade", "Body")
    return {}, 0.26


def bake_atlas(name, meshes):
    size = 512 if name in ("Hunter", "Boss") else 256
    image = bpy.data.images.new(name + "_AlbedoAtlas", width=size, height=size, alpha=False)
    image.colorspace_settings.name = "sRGB"
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in meshes:
        mesh.select_set(True)
        atlas_uv = mesh.data.uv_layers.new(name="AtlasUV")
        mesh.data.uv_layers.active = atlas_uv
        atlas_uv.active_render = True
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0.02, area_weight=0.5)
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
    bpy.ops.object.bake(type="DIFFUSE", margin=4, use_clear=True)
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
                uv = nodes.new("ShaderNodeUVMap")
                uv.uv_map = "AtlasUV"
                links.new(uv.outputs["UV"], texture.inputs["Vector"])
                links.new(texture.outputs["Color"], shader.inputs["Base Color"])
                output = nodes.new("ShaderNodeOutputMaterial")
                links.new(shader.outputs["BSDF"], output.inputs["Surface"])
                shipping[source_mat.name] = mat
            slot.material = shipping[source_mat.name]
        for layer in list(mesh.data.uv_layers):
            if layer.name != "AtlasUV":
                mesh.data.uv_layers.remove(layer)
        mesh.data.uv_layers.active = mesh.data.uv_layers["AtlasUV"]
        mesh.data.uv_layers["AtlasUV"].active_render = True
    return image


def configure_hunter_bands(groups, unit_scale):
    pouch = HUNTER_HAND_REST + HUNTER_POUCH_OFFSET
    for group in groups:
        section = group.name.removeprefix('Hunter_')
        if section not in HUNTER_FORKS:
            continue
        direction = pouch - HUNTER_FORKS[section]
        rotation = Vector((0, 0, 1)).rotation_difference(direction.normalized())
        length = direction.length * unit_scale
        for child in group.children:
            for vertex in child.data.vertices:
                vertex.co = rotation.inverted() @ vertex.co
                vertex.co.z /= length
        group.rotation_mode = 'QUATERNION'
        group.rotation_quaternion = rotation
        group.scale.z = length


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
    active_root["art_source"] = "Original rounded Blender geometry with editable hand-painted material studies"
    active_root["orientation"] = "Godot Y up; face +Z; pivot at base"
    if name == 'Hunter':
        configure_hunter_bands(groups, unit_scale)
    bpy.context.view_layer.update()
    image = bake_atlas(name, meshes)
    if name == 'Hunter':
        author_hunter_animation(active_root, groups, offset, unit_scale)
    glb_path = MODEL_DIR / (name.lower() + ".glb")
    document = export_model(active_root, glb_path, name == 'Hunter')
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
        "mesh_nodes": len(meshes), "surface_count": sum(len(mesh["primitives"]) for mesh in document["meshes"]),
        "material_count": len(material_names),
        "materials": material_names, "parts": [g.name.removeprefix(name + "_") for g in groups],
        "bytes": glb_path.stat().st_size,
        "vertex_color": "COLOR_0", "textures": len(document.get("images", [])),
        "texture_size": [image.size[0], image.size[1]],
        "texture_path": "res://assets/textures/characters/" + name.lower() + "-albedo.png",
        "uv": "TEXCOORD_0", "vertex_color_role": "White multiplier; PaintSource retained in Blender",
        "source": "Original artwork authored with Blender; no third-party art",
    }
    if name == 'Hunter':
        record['animations'] = [item['name'] for item in document['animations']]
        record['animation_lengths'] = {
            item['name']: max(document['accessors'][sampler['input']]['max'][0] for sampler in item['samplers'])
            for item in document['animations']}
        record['animation_fps'] = ANIMATION_FPS
    assert len(material_names) <= 9, record
    assert triangle_count <= 14000, record
    assert all("COLOR_0" in primitive["attributes"] for mesh in document["meshes"] for primitive in mesh["primitives"]), "Missing vertex paint export"
    assert all("TEXCOORD_0" in primitive["attributes"] for mesh in document["meshes"] for primitive in mesh["primitives"]), "Missing atlas UV export"
    assert all("NORMAL" in primitive["attributes"] for mesh in document["meshes"] for primitive in mesh["primitives"]), "Missing surface normals"
    assert all(not any(key.startswith("TEXCOORD_") and key != "TEXCOORD_0" for key in primitive["attributes"]) for mesh in document["meshes"] for primitive in mesh["primitives"]), "Only the shipping atlas UV may be exported"
    assert all(mat["pbrMetallicRoughness"]["baseColorTexture"].get("texCoord", 0) == 0 for mat in document["materials"]), "Runtime samples TEXCOORD_0"
    assert len(document["images"]) == 1, "An asset must share one atlas across its animation parts"
    assert all("baseColorTexture" in mat["pbrMetallicRoughness"] for mat in document["materials"]), "Missing albedo atlas"
    asset_records.append(record)
    if name == 'Hunter':
        for group in groups:
            for track in group.animation_data.nla_tracks:
                track.mute = track.name != 'idle'
        bpy.context.scene.frame_set(0)
    print(json.dumps({"asset_ready": record}), flush=True)
    return active_root


roots = []
for asset_name, build in [("Hunter", hunter), ("Slime", slime), ("Golem", golem), ("Boss", boss), ("Barrel", barrel), ("Pillar", pillar)]:
    roots.append(finalize_asset(asset_name, build))

manifest = {
    "version": 1, "units": "metres", "up_axis": "Y", "front_axis": "+Z",
    "authored_in": bpy.app.version_string, "assets": asset_records,
    "total_bytes": sum(record["bytes"] for record in asset_records),
    "total_triangles": sum(record["triangles"] for record in asset_records),
    "note": "Original rounded geometry with hand-painted material atlases. COLOR_0 is a white multiplier. Runtime collision remains in the battle simulation.",
}
assert manifest["total_triangles"] <= 30000, manifest["total_triangles"]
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
scene.cycles.samples = 20
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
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
scene.render.filepath = str(PREVIEW_DIR / "characters-hunter-hand-painted.png")
bpy.ops.render.render(write_still=True)
for index, root in enumerate(roots):
    for obj in descendants(root):
        obj.hide_render = True

# This contact view uses the gameplay elevation and 50 pixels per metre.
for root, position in zip(roots, [(-2.3, -1.4, 0), (0, -1.4, 0), (2.3, -1.4, 0), (-2.3, 1.6, 0), (0, 1.6, 0), (2.3, 1.6, 0)]):
    root.location = position
    for obj in descendants(root):
        obj.hide_render = False
camera.location = (0, -12, 14)
camera.rotation_euler = (Vector((0, 0, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera_data.ortho_scale = 9.6
scene.render.resolution_x = 480
scene.render.resolution_y = 420
scene.render.filepath = str(PREVIEW_DIR / "characters-game-scale.png")
bpy.ops.render.render(write_still=True)

for root in roots:
    for obj in descendants(root):
        obj.hide_render = True
for index in (1, 3, 4, 5):
    subject = roots[index]
    subject.location = (0, 0, 0)
    for obj in descendants(subject):
        obj.hide_render = False
    target = Vector((0, 0, asset_records[index]["height"] * 0.46))
    camera.location = target + Vector((1.9, -6.5, 5.1))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.ortho_scale = max(1.65, asset_records[index]["height"] * 1.22)
    scene.render.resolution_x = 650
    scene.render.resolution_y = 700
    scene.render.filepath = str(PREVIEW_DIR / (asset_records[index]["asset"] + "-hand-painted.png"))
    bpy.ops.render.render(write_still=True)
    for obj in descendants(subject):
        obj.hide_render = True
print(json.dumps({"total_triangles": manifest["total_triangles"], "total_bytes": manifest["total_bytes"], "assets": len(manifest["assets"])}), flush=True)
