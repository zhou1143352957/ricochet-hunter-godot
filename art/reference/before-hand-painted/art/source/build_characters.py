"""Author the original Ricochet Hunter model set in Blender.

Run with Blender's Python. Faceted low-poly geometry, restrained directional albedo atlases,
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
    "ivory": rgb("e9dfc6"), "stone": rgb("cbc7b4"),
    "stone_light": rgb("e6dcc4"), "stone_dark": rgb("8d999a"),
    "ink": rgb("35454d"), "blue": rgb("2b86d5"),
    "blue_light": rgb("68b7e4"), "jade": rgb("25b57a"),
    "jade_light": rgb("69c984"), "moss": rgb("187d64"),
    "gold": rgb("f3b84b"), "ochre": rgb("e79739"),
    "coral": rgb("d8524e"), "coral_light": rgb("ee7660"),
    "skin": rgb("e9b78b"), "skin_light": rgb("f6d3a2"),
    "wood": rgb("ac7145"), "wood_light": rgb("c99560"),
    "leather": rgb("754b37"), "cream": rgb("fff3d4"),
    "glow": rgb("ffcf60"), "teal_dark": rgb("184c83"),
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


add_directional_brush(MATS["wood"], 16.0, 0.60, 0.79, 1.0)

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


def paint(obj, color, mat="cloth", shade=0.035):
    base = COLORS[color] if isinstance(color, str) else color
    if not obj.data.materials:
        obj.data.materials.append(MATS[mat])
    attr = obj.data.color_attributes.new(name="Color", type="FLOAT_COLOR", domain="CORNER")
    for polygon in obj.data.polygons:
        for loop_index in polygon.loop_indices:
            co = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            factor = 1.0 + shade * math.tanh(co.z * 2.0)
            attr.data[loop_index].color = (*[max(0.0, min(1.0, c * factor)) for c in base], 1.0)
    return obj


def finish(obj, name, section, color, mat="cloth", smooth=False):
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


def block(name, center, size, color, section="Body", bevel=0.035, mat="stone", rotation=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    obj = bpy.context.object
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel_mod = obj.modifiers.new("SculptedEdges", "BEVEL")
    bevel_mod.width = bevel
    bevel_mod.segments = 1
    bpy.ops.object.modifier_apply(modifier=bevel_mod.name)
    if rotation is not None:
        obj.rotation_euler = rotation
    return finish(obj, name, section, color, mat, smooth=False)


def mesh_object(name, vertices, faces, color, section="Body", mat="cloth", smooth=False):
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


def loft(name, profiles, color, section="Body", mat="cloth", center=(0, 0), sides=8, flat_front=True):
    if flat_front:
        cross_section = [(-0.62, -1), (0.62, -1), (1, -0.55), (1, 0.55), (0.62, 1), (-0.62, 1), (-1, 0.55), (-1, -0.55)]
    else:
        cross_section = [(math.cos(-math.pi / 2 + math.pi / sides + index * math.tau / sides), math.sin(-math.pi / 2 + math.pi / sides + index * math.tau / sides)) for index in range(sides)]
    count = len(cross_section)
    vertices = [(center[0] + x * rx, center[1] + y * ry, z) for z, rx, ry in profiles for x, y in cross_section]
    faces = []
    for row in range(len(profiles) - 1):
        for index in range(count):
            nex = (index + 1) % count
            faces.append((row * count + index, row * count + nex, (row + 1) * count + nex, (row + 1) * count + index))
    faces.extend([tuple(range(count - 1, -1, -1)), tuple((len(profiles) - 1) * count + index for index in range(count))])
    return mesh_object(name, vertices, faces, color, section, mat)


def disc(name, center, radius_x, radius_z, depth, color, section="Head", mat="eye", sides=10):
    vertices = []
    for y in (center[1] - depth / 2, center[1] + depth / 2):
        for index in range(sides):
            angle = index * math.tau / sides
            vertices.append((center[0] + radius_x * math.cos(angle), y, center[2] + radius_z * math.sin(angle)))
    faces = [tuple(range(sides)), tuple(sides + index for index in range(sides - 1, -1, -1))]
    for index in range(sides):
        nex = (index + 1) % sides
        faces.append((index, nex, sides + nex, sides + index))
    return mesh_object(name, vertices, faces, color, section, mat)


def leaf(name, start, tip, width, color="jade", section="Head"):
    start, tip = Vector(start), Vector(tip)
    along = tip - start
    perpendicular = along.cross(Vector((0, -1, 0))).normalized()
    middle = start + along * 0.48 + Vector((0, -0.035, 0.01))
    vertices = [tuple(start), tuple(start + along * 0.48 - perpendicular * width * 0.50), tuple(tip), tuple(start + along * 0.48 + perpendicular * width * 0.50), tuple(middle)]
    faces = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    obj = mesh_object(name, vertices, faces, color, section, "leaf")
    bpy.context.view_layer.objects.active = obj
    solid = obj.modifiers.new("LeafVolume", "SOLIDIFY")
    solid.thickness = 0.018
    bpy.ops.object.modifier_apply(modifier=solid.name)
    obj.data.color_attributes.remove(obj.data.color_attributes["Color"])
    paint(obj, color, "leaf")
    return obj


def diamond(name, center, width, color, section="Body", mat="metal", thickness=0.025):
    return block(name, center, (width, thickness, width), color, section, width * 0.08, mat, (0, math.pi / 4, 0))


def eye(name, x, y, z, size=0.05, section="Head", golden=False):
    disc(name + "Socket", (x, y, z), size, size * 1.2, 0.015, "ink", section)
    disc(name + "White", (x, y - 0.009, z + size * 0.035), size * 0.82, size * 1.02, 0.011, "glow" if golden else "cream", section, "glow" if golden else "eye")
    if golden:
        return
    disc(name + "Pupil", (x + size * 0.13, y - 0.017, z + size * 0.035), size * 0.42, size * 0.70, 0.007, "ink", section, sides=8)
    disc(name + "Catchlight", (x - size * 0.07, y - 0.023, z + size * 0.37), size * 0.13, size * 0.17, 0.005, "cream", section, sides=6)


def hunter():
    loft("BlueTunic", [(0.435, 0.187, 0.135), (0.62, 0.212, 0.147), (0.85, 0.231, 0.15), (0.93, 0.183, 0.129)], "blue")
    for side in (-1, 1):
        loft("TrouserLeg", [(0.15, 0.081, 0.092), (0.36, 0.088, 0.092), (0.47, 0.102, 0.105)], "teal_dark", center=(side * 0.11, 0.013))
        block("Boot", (side * 0.11, -0.059, 0.085), (0.185, 0.277, 0.16), "leather", bevel=0.028, mat="leather")
        block("BootSole", (side * 0.11, -0.059, 0.028), (0.19, 0.285, 0.044), "ink", bevel=0.012, mat="leather")
    loft("Belt", [(0.458, 0.193, 0.142), (0.505, 0.207, 0.147)], "leather", mat="leather")
    block("BeltBuckle", (0, -0.154, 0.482), (0.076, 0.027, 0.07), "gold", bevel=0.008, mat="metal")
    block("ChestStrap", (-0.118, -0.152, 0.736), (0.043, 0.027, 0.34), "leather", bevel=0.007, mat="leather", rotation=(0, -0.17, 0))
    block("Satchel", (-0.237, 0.011, 0.578), (0.16, 0.139, 0.181), "wood", bevel=0.025, mat="leather")
    block("SatchelFlap", (-0.237, -0.065, 0.623), (0.15, 0.02, 0.077), "leather", bevel=0.012, mat="leather")
    cape_front = [(-0.19, 0.10, 0.928), (0.19, 0.10, 0.928), (0.278, 0.245, 0.51), (0.10, 0.257, 0.44), (-0.10, 0.257, 0.44), (-0.278, 0.245, 0.51)]
    cape_vertices = cape_front + [(x, y + 0.027, z) for x, y, z in cape_front]
    cape_faces = [tuple(range(6)), tuple(range(11, 5, -1))] + [(index, (index + 1) % 6, (index + 1) % 6 + 6, index + 6) for index in range(6)]
    mesh_object("AngularCape", cape_vertices, cape_faces, "teal_dark", "Cape")
    block("BlueCollar", (0, -0.047, 0.946), (0.33, 0.205, 0.074), "blue_light", "Cape", 0.025, "cloth")
    for side in (-1, 1):
        section = "LeftArm" if side < 0 else "RightArm"
        block("Sleeve", (side * 0.269, -0.005, 0.805), (0.143, 0.152, 0.241), "blue", section, 0.023, "cloth", (0, side * 0.22, 0))
        if side < 0:
            block("Cuff", (-0.296, -0.028, 0.688), (0.133, 0.148, 0.055), "teal_dark", section, 0.014, "cloth")
            block("Hand", (-0.303, -0.071, 0.631), (0.12, 0.117, 0.118), "skin", section, 0.02, "skin")
        else:
            block("Forearm", (0.34, -0.099, 0.78), (0.151, 0.194, 0.126), "blue", section, 0.018, "cloth")
            block("Hand", (0.416, -0.182, 0.789), (0.111, 0.107, 0.139), "skin", section, 0.018, "skin")
    tube("SlingGrip", [(0.435, -0.237, 0.719), (0.435, -0.237, 0.904)], 0.027, "wood", "RightArm", "wood", 6)
    tube("SlingForkLeft", [(0.435, -0.237, 0.877), (0.34, -0.237, 0.973), (0.328, -0.237, 1.098)], 0.022, "wood_light", "RightArm", "wood", 6)
    tube("SlingForkRight", [(0.435, -0.237, 0.877), (0.533, -0.237, 0.973), (0.545, -0.237, 1.098)], 0.022, "wood_light", "RightArm", "wood", 6)
    tube("SlingBand", [(0.328, -0.237, 1.082), (0.435, -0.285, 1.04), (0.545, -0.237, 1.082)], 0.011, "cream", "RightArm", "detail", 4)
    loft("FacetedHead", [(0.981, 0.165, 0.139), (1.031, 0.225, 0.187), (1.277, 0.25, 0.203), (1.409, 0.214, 0.177), (1.433, 0.162, 0.133)], "skin", "Head", "skin", sides=12, flat_front=False)
    for side in (-1, 1):
        block("Ear", (side * 0.248, -0.027, 1.2), (0.056, 0.069, 0.105), "skin", "Head", 0.015, "skin")
        block("Sideburn", (side * 0.231, -0.117, 1.319), (0.043, 0.052, 0.144), "leather", "Head", 0.006, "leather")
    loft("HairCap", [(1.351, 0.232, 0.188), (1.448, 0.239, 0.193)], "leather", "Head", "leather", center=(0, 0.015))
    for side in (-1, 1):
        vertices = [(side * 0.025, -0.205, 1.40), (side * 0.175, -0.205, 1.402), (side * 0.115, -0.222, 1.32), (side * 0.025, -0.175, 1.40), (side * 0.175, -0.175, 1.402), (side * 0.115, -0.191, 1.32)]
        mesh_object("HairFringe", vertices, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "leather", "Head", "leather")
    loft("BlueHat", [(1.434, 0.256, 0.211), (1.49, 0.265, 0.213), (1.578, 0.216, 0.181), (1.614, 0.154, 0.13)], "blue", "Head")
    loft("OrangeHatBand", [(1.432, 0.26, 0.215), (1.471, 0.266, 0.217)], "ochre", "Head")
    loft("GoldenBrim", [(1.411, 0.286, 0.238), (1.419, 0.297, 0.248), (1.443, 0.291, 0.241)], "gold", "Head", center=(0, -0.065))
    vertices = [(-0.049, -0.227, 1.491), (0.049, -0.227, 1.491), (0, -0.226, 1.592), (-0.049, -0.204, 1.491), (0.049, -0.204, 1.491), (0, -0.203, 1.592)]
    mesh_object("HatBadge", vertices, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], "gold", "Head", "metal")
    eye("LeftEye", -0.089, -0.207, 1.223, 0.049)
    eye("RightEye", 0.089, -0.207, 1.223, 0.049)
    for side in (-1, 1):
        block("Brow", (side * 0.091, -0.205, 1.312), (0.082, 0.014, 0.021), "leather", "Head", 0.003, "detail", (0, side * 0.09, 0))
    block("Nose", (0, -0.229, 1.144), (0.047, 0.053, 0.046), "skin_light", "Head", 0.009, "skin")
    tube("Smile", [(-0.046, -0.196, 1.079), (0, -0.204, 1.068), (0.046, -0.196, 1.079)], 0.009, "leather", "Head", "detail", 4)
    diamond("Charm", (0.153, -0.18, 0.76), 0.06, "gold", "Charm", "metal")
    return {"Head": (0, 0, 1.23), "Cape": (0, 0.10, 0.94), "LeftArm": (-0.23, 0, 0.88), "RightArm": (0.23, 0, 0.88), "Charm": (0.153, -0.18, 0.76)}, 0.82


def slime():
    loft("LeafBody", [(0, 0.33, 0.245), (0.085, 0.455, 0.315), (0.27, 0.465, 0.323), (0.46, 0.377, 0.286), (0.63, 0.235, 0.188), (0.748, 0.074, 0.06)], "jade", "Body", "leaf", sides=10, flat_front=False)
    eye("LeftEye", -0.123, -0.316, 0.331, 0.061)
    eye("RightEye", 0.123, -0.316, 0.331, 0.061)
    for side in (-1, 1):
        tube("Brow", [(side * 0.187, -0.281, 0.452), (side * 0.12, -0.3, 0.462), (side * 0.069, -0.303, 0.448)], 0.011, "moss", "Head", "detail", 4)
    tube("Mouth", [(-0.062, -0.322, 0.218), (0, -0.329, 0.202), (0.062, -0.322, 0.218)], 0.012, "moss", "Head", "detail", 4)
    leaf("LeafCrownCenter", (-0.022, 0.006, 0.705), (0.065, -0.072, 1.005), 0.205, "jade_light", "Crown")
    leaf("LeafCrownLeft", (-0.018, 0.035, 0.714), (-0.263, 0.026, 0.894), 0.177, "moss", "Crown")
    leaf("LeafCrownRight", (0.022, 0.035, 0.714), (0.27, 0.003, 0.856), 0.183, "jade", "Crown")
    return {"Head": (0, 0, 0.43), "Crown": (0, 0, 0.79)}, 0.40


def golem():
    block("ChestArmor", (0, 0.015, 0.52), (0.525, 0.348, 0.441), "stone", bevel=0.066)
    block("WaistJoint", (0, 0.018, 0.297), (0.318, 0.261, 0.131), "stone_dark", bevel=0.028)
    for side in (-1, 1):
        shoulder = "LeftShoulder" if side < 0 else "RightShoulder"
        arm = "LeftArm" if side < 0 else "RightArm"
        block("Foot", (side * 0.15, -0.025, 0.125), (0.239, 0.323, 0.248), "stone_dark", bevel=0.034)
        block("ToeArmor", (side * 0.15, -0.137, 0.128), (0.22, 0.11, 0.163), "stone", bevel=0.022)
        block("ShoulderArmor", (side * 0.337, 0.018, 0.641), (0.277, 0.346, 0.26), "stone_light", shoulder, 0.047, rotation=(0, side * 0.1, 0))
        block("Forearm", (side * 0.383, -0.005, 0.428), (0.206, 0.252, 0.218), "stone", arm, 0.037)
        block("Fist", (side * 0.388, -0.04, 0.301), (0.209, 0.28, 0.176), "stone_light", arm, 0.029)
        block("FactionShoulderBand", (side * 0.341, -0.162, 0.642), (0.095, 0.022, 0.155), "coral", shoulder, 0.009, "cloth")
    block("HeadStone", (0, -0.005, 0.845), (0.483, 0.353, 0.361), "stone", "Head", 0.052)
    block("FaceShadow", (0, -0.187, 0.839), (0.334, 0.025, 0.175), "ink", "Head", 0.025, "detail")
    for side in (-1, 1):
        block("HeavyBrow", (side * 0.091, -0.212, 0.945), (0.17, 0.067, 0.064), "stone_light", "Head", 0.012, rotation=(0, side * 0.08, 0))
        eye("CoreEye", side * 0.087, -0.208, 0.857, 0.034, golden=True)
    block("NoseRidge", (0, -0.219, 0.809), (0.061, 0.065, 0.095), "stone_light", "Head", 0.011)
    block("MouthCut", (0, -0.196, 0.747), (0.135, 0.014, 0.019), "ink", "Head", 0.003, "detail")
    block("FactionHeadBand", (0, -0.009, 1.006), (0.178, 0.326, 0.042), "coral", "Head", 0.015, "cloth")
    diamond("CoreFrame", (0, -0.171, 0.515), 0.159, "ink", mat="stone", thickness=0.038)
    diamond("WarmCore", (0, -0.199, 0.515), 0.107, "glow", mat="glow", thickness=0.024)
    block("ChestLowerArmor", (0, -0.174, 0.357), (0.294, 0.034, 0.078), "stone_light", bevel=0.019)
    return {"Head": (0, 0, 0.82), "LeftArm": (-0.34, 0, 0.57), "RightArm": (0.34, 0, 0.57), "LeftShoulder": (-0.34, 0, 0.63), "RightShoulder": (0.34, 0, 0.63)}, 0.49


def boss():
    block("LowerBody", (0, 0.055, 0.426), (0.79, 0.53, 0.585), "stone_dark", bevel=0.075)
    block("Breastplate", (0, 0.021, 0.926), (1.018, 0.583, 0.78), "stone", bevel=0.105)
    block("ChestUpperLip", (0, -0.291, 1.228), (0.719, 0.085, 0.135), "stone_light", bevel=0.025)
    for side in (-1, 1):
        arm = "LeftArm" if side < 0 else "RightArm"
        shoulder = "LeftShoulder" if side < 0 else "RightShoulder"
        block("Foot", (side * 0.3, -0.049, 0.152), (0.462, 0.608, 0.3), "stone_dark", bevel=0.06)
        block("ToeArmor", (side * 0.3, -0.298, 0.167), (0.426, 0.164, 0.219), "stone_light", bevel=0.031)
        block("GreatShoulder", (side * 0.721, 0.035, 1.08), (0.525, 0.573, 0.442), "stone", shoulder, 0.083, rotation=(0, side * 0.15, side * 0.06))
        block("ShoulderCrown", (side * 0.719, 0.035, 1.352), (0.554, 0.612, 0.151), "stone_light", shoulder, 0.032, rotation=(0, side * 0.12, 0))
        block("ShoulderFactionMark", (side * 0.721, -0.27, 1.075), (0.211, 0.031, 0.271), "coral", shoulder, 0.012, "cloth")
        block("ArmArmor", (side * 0.762, -0.003, 0.674), (0.383, 0.402, 0.4), "stone", arm, 0.057)
        block("Fist", (side * 0.815, -0.066, 0.432), (0.382, 0.435, 0.265), "stone_light", arm, 0.041)
        block("ArmJoint", (side * 0.762, 0.032, 0.856), (0.244, 0.292, 0.15), "stone_dark", arm, 0.025)
    block("HeadStone", (0, -0.017, 1.526), (0.796, 0.521, 0.56), "stone", "Head", 0.081)
    block("FaceShadow", (0, -0.288, 1.515), (0.557, 0.03, 0.296), "ink", "Head", 0.034, "detail")
    for side in (-1, 1):
        block("HeavyBrow", (side * 0.164, -0.322, 1.691), (0.294, 0.089, 0.1), "stone_light", "Head", 0.019, rotation=(0, side * 0.11, 0))
        eye("CoreEye", side * 0.15, -0.321, 1.54, 0.057, golden=True)
        block("CrownWing", (side * 0.31, 0.008, 1.855), (0.172, 0.311, 0.271), "stone_light", "Head", 0.025, rotation=(0, side * 0.16, 0))
    block("NoseArmor", (0, -0.33, 1.436), (0.12, 0.127, 0.17), "stone_light", "Head", 0.018)
    block("MouthCut", (0, -0.311, 1.327), (0.304, 0.014, 0.026), "ink", "Head", 0.003, "detail")
    block("RedCrownCrest", (0, -0.01, 1.893), (0.211, 0.359, 0.347), "coral", "Head", 0.03, "cloth")
    block("RedForeheadPlate", (0, -0.279, 1.742), (0.182, 0.019, 0.109), "coral", "Head", 0.007, "cloth")
    diamond("CoreFrame", (0, -0.293, 0.947), 0.346, "ink", mat="stone", thickness=0.049)
    diamond("RoyalWarmCore", (0, -0.327, 0.947), 0.244, "glow", mat="glow", thickness=0.035)
    block("RedWaistTabard", (0, -0.246, 0.539), (0.28, 0.038, 0.288), "coral", bevel=0.017, mat="cloth")
    return {"Head": (0, 0, 1.52), "LeftArm": (-0.78, 0, 0.92), "RightArm": (0.78, 0, 0.92), "LeftShoulder": (-0.775, 0, 1.066), "RightShoulder": (0.775, 0, 1.066)}, 1.07


def hoop(name, z, radius, width):
    count = 12
    vertices = []
    for height, radial in [(z - width / 2, radius + 0.014), (z + width / 2, radius + 0.014), (z + width / 2, radius - 0.018), (z - width / 2, radius - 0.018)]:
        for index in range(count):
            angle = index * math.tau / count
            vertices.append((radial * math.cos(angle), radial * math.sin(angle), height))
    faces = []
    for row in range(4):
        for index in range(count):
            faces.append((row * count + index, row * count + (index + 1) % count, ((row + 1) % 4) * count + (index + 1) % count, ((row + 1) % 4) * count + index))
    return mesh_object(name, vertices, faces, "ink", mat="metal")


def barrel():
    count = 12
    profile = [(0.035, 0.288), (0.135, 0.343), (0.37, 0.365), (0.61, 0.334), (0.715, 0.285)]
    for stave in range(count):
        middle = stave * math.tau / count
        half = math.pi / count * 0.97
        vertices = []
        for z, radius in profile:
            for angle in (middle - half, middle + half):
                vertices.append((math.cos(angle) * radius, math.sin(angle) * radius, z))
        faces = [(row * 2, row * 2 + 1, (row + 1) * 2 + 1, (row + 1) * 2) for row in range(len(profile) - 1)]
        obj = mesh_object("BarrelStave", vertices, faces, "wood" if stave % 3 else "wood_light", mat="wood")
        bpy.context.view_layer.objects.active = obj
        solid = obj.modifiers.new("StaveVolume", "SOLIDIFY")
        solid.thickness = 0.019
        bpy.ops.object.modifier_apply(modifier=solid.name)
        obj.data.color_attributes.remove(obj.data.color_attributes["Color"])
        paint(obj, "wood" if stave % 3 else "wood_light", "wood")
    hoop("LowerHoop", 0.164, 0.35, 0.065)
    hoop("UpperHoop", 0.573, 0.349, 0.065)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.282, depth=0.034, location=(0, 0, 0.703))
    finish(bpy.context.object, "BarrelLid", "Body", "wood_light", "wood")
    for offset in (-0.09, 0.09):
        span = math.sqrt(0.276 ** 2 - offset ** 2)
        tube("LidPlankJoint", [(offset, -span, 0.722), (offset, span, 0.722)], 0.005, "leather", mat="detail", sides=4)
    disc("RedEmberLabel", (0, -0.361, 0.382), 0.134, 0.144, 0.024, "coral", "Body", "cloth", 8)
    flame = [(-0.059, 0.327), (-0.077, 0.385), (-0.022, 0.48), (0.018, 0.404), (0.041, 0.435), (0.074, 0.379), (0.051, 0.331)]
    vertices = [(x, y, z) for y in (-0.38, -0.39) for x, z in flame]
    faces = [tuple(range(7)), tuple(range(13, 6, -1))] + [(index, (index + 1) % 7, (index + 1) % 7 + 7, index + 7) for index in range(7)]
    mesh_object("FlameMark", vertices, faces, "cream", mat="detail")
    tube("Fuse", [(0.105, 0, 0.727), (0.151, -0.019, 0.811), (0.113, -0.065, 0.85)], 0.016, "cream", mat="wood", sides=5)
    block("FuseEmber", (0.113, -0.065, 0.85), (0.033, 0.035, 0.046), "glow", bevel=0.007, mat="glow")
    return {}, 0.36


def pillar():
    block("StoneFoot", (0, 0, 0.048), (1, 1, 0.096), "stone_dark", bevel=0.028)
    block("StoneBody", (0, 0, 0.244), (0.923, 0.923, 0.303), "stone", bevel=0.047)
    block("StoneCap", (0, 0, 0.414), (0.97, 0.97, 0.093), "stone_light", bevel=0.032)
    block("FrontJoint", (0, -0.463, 0.235), (0.672, 0.012, 0.013), "stone_dark", bevel=0.002, mat="detail")
    diamond("CarvedSeal", (0, -0.469, 0.265), 0.101, "stone_dark", mat="stone", thickness=0.018)
    tube("TopCrack", [(-0.32, 0.16, 0.463), (-0.18, 0.022, 0.464), (-0.03, 0.049, 0.464), (0.043, -0.09, 0.463)], 0.006, "stone_dark", mat="detail", sides=4)
    return {}, 0.24


def descendants(node):
    values = [node]
    for child in node.children:
        values.extend(descendants(child))
    return values


def bake_atlas(name, meshes):
    size = 512 if name in ("Hunter", "Boss") else 256
    image = bpy.data.images.new(name + "_AlbedoAtlas", width=size, height=size, alpha=False)
    image.colorspace_settings.name = "sRGB"
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in meshes:
        mesh.select_set(True)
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
    active_root["art_source"] = "Original faceted low-poly Blender geometry and restrained albedo atlas"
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
    assert len(material_names) <= 9, record
    assert triangle_count <= 7000, record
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
    "note": "Original faceted low-poly geometry with restrained albedo atlases. COLOR_0 is a white multiplier. Runtime collision remains in the battle simulation.",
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
scene.render.filepath = str(PREVIEW_DIR / "characters-hunter-low-poly.png")
bpy.ops.render.render(write_still=True)
print(json.dumps(manifest, indent=2))
