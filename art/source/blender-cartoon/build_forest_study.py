"""Build a fully editable, portrait forest study with no bitmap textures."""

import json
import math
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


OUTPUT = Path(__file__).resolve().parent
INK = "#354f49"
COLORS = {
    "grass": "#a2bda0",
    "grass_light": "#c9d6ac",
    "grass_shade": "#7a9f8c",
    "path": "#d3bd92",
    "path_shade": "#bca57e",
    "path_light": "#ead7ac",
    "leaf": "#83a36b",
    "leaf_light": "#b9c977",
    "leaf_shade": "#4f7b68",
    "mint": "#c3d7ae",
    "bark": "#9b7756",
    "bark_light": "#be9566",
    "bark_shade": "#675c49",
    "wood": "#b99061",
    "wood_light": "#d9b47a",
    "wood_shade": "#815f47",
    "stone": "#a5b49c",
    "stone_light": "#d1d4b7",
    "stone_shade": "#718b7c",
    "water": "#71a9ad",
    "water_light": "#c8ded4",
    "water_shade": "#578e99",
    "flower": "#f5dc9d",
    "terracotta": "#c97853",
    "cream": "#fff4d7",
}


def linear_channel(value):
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def color(hex_color):
    return tuple(linear_channel(int(hex_color[i:i + 2], 16) / 255.0) for i in (1, 3, 5)) + (1.0,)


def material(name, pigment, ambient=0.18):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = color(pigment)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    shade = nodes.new("ShaderNodeBsdfToon")
    shade.inputs["Color"].default_value = color(pigment)
    shade.inputs["Size"].default_value = 0.92
    shade.inputs["Smooth"].default_value = 0.16
    pigment_node = nodes.new("ShaderNodeEmission")
    pigment_node.inputs["Color"].default_value = color(pigment)
    pigment_node.inputs["Strength"].default_value = 0.7
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = ambient
    links.new(shade.outputs[0], mix.inputs[1])
    links.new(pigment_node.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs[0])
    return mat


def mesh(name, vertices, faces, materials, indices=None, smooth=False, collection=None):
    data = bpy.data.meshes.new(name + "Mesh")
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    for mat in materials:
        data.materials.append(mat)
    for polygon in data.polygons:
        polygon.use_smooth = smooth
        if indices:
            polygon.material_index = indices[polygon.index]
    return obj


def move_to_collection(obj, collection):
    for previous in list(obj.users_collection):
        previous.objects.unlink(obj)
    collection.objects.link(obj)


def curve(name, points, thickness, mat, collection=None, radii=None):
    data = bpy.data.curves.new(name + "Curve", "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 10
    data.bevel_depth = thickness
    data.bevel_resolution = 2
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for index, point in enumerate(points):
        node = spline.bezier_points[index]
        node.co = point
        node.handle_left_type = "AUTO"
        node.handle_right_type = "AUTO"
        if radii:
            node.radius = radii[index]
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    data.materials.append(mat)
    return obj


def sphere(name, position, scale, mat, collection=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0, location=position)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    if collection:
        move_to_collection(obj, collection)
    return obj


def river_y(x):
    return -4.35 + 0.24 * math.sin(x * 0.7) + 0.08 * math.cos(x * 1.3)


def ground_z(x, y):
    base = 0.09 + 0.07 * math.sin(x * 0.46) * math.cos(y * 0.35)
    base += 0.035 * math.cos(y * 0.63)
    distance = abs(y - river_y(x))
    channel = max(0.0, 1.0 - distance / 1.65)
    return base - 0.53 * channel * channel * (3.0 - 2.0 * channel)


def path_x(y):
    progress = (y + 2.65) / 18.0
    return -1.45 * math.sin(progress * 3.3) + 0.5 * math.sin(progress * 7.1)


def ground_material():
    mat = material("Ground_WidePigmentFields", COLORS["grass"], 0.22)
    attribute = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    attribute.layer_name = "GroundPigment"
    for node in mat.node_tree.nodes:
        if node.bl_idname in {"ShaderNodeBsdfToon", "ShaderNodeEmission"}:
            mat.node_tree.links.new(attribute.outputs["Color"], node.inputs["Color"])
    return mat


def terrain():
    vertices, faces = [], []
    x_steps, y_steps = 76, 116
    for row in range(y_steps + 1):
        for column in range(x_steps + 1):
            x = -11 + column * 22.0 / x_steps
            y = -10 + row * (25.0 + 0.36 * math.sin(x * 0.35 + 0.4)) / y_steps
            vertices.append((x, y, ground_z(x, y)))
    for row in range(y_steps):
        for column in range(x_steps):
            first = row * (x_steps + 1) + column
            faces.append((first, first + 1, first + x_steps + 2, first + x_steps + 1))
    obj = mesh("ContinuousRollingGround", vertices, faces, [ground_material()], smooth=True)
    attribute = obj.data.color_attributes.new(name="GroundPigment", type="FLOAT_COLOR", domain="POINT")
    low, high = Vector(color(COLORS["grass_shade"])[:3]), Vector(color(COLORS["grass_light"])[:3])
    patches = [(-3.4, 0.4, 2.3, 3.1), (3.6, 4.5, 2.2, 3.5), (-3.8, 9.3, 2.6, 2.4)]
    for index, (x, y, _) in enumerate(vertices):
        t = 0.57 + 0.09 * math.sin(y * 0.25) + 0.05 * math.cos(x * 0.5 + y * 0.16)
        for px, py, width, height in patches:
            amount = math.exp(-((x - px) / width) ** 2 - ((y - py) / height) ** 2)
            t -= amount * 0.17
        pigment = low.lerp(high, t)
        attribute.data[index].color = (*pigment, 1.0)


def dirt_path():
    vertices, faces = [], []
    rows = 106
    for index in range(rows + 1):
        y = -2.65 + index * 16.9 / rows
        width = 0.78 - 0.64 * index / rows
        width += 0.035 * math.sin(index * 0.13)
        center = path_x(y)
        for side in (-1, 1):
            x = center + side * width
            vertices.append((x, y, ground_z(x, y) + 0.019))
    for index in range(rows):
        faces.append((index * 2, index * 2 + 1, index * 2 + 3, index * 2 + 2))
    mesh("ForestFootpath", vertices, faces, [MATS["path"]], smooth=True)
    for index, y in enumerate([-2.0, 0.7, 3.7, 6.4, 9.9, 13.0]):
        center = path_x(y)
        points = [(center - 0.38, y - 0.07, ground_z(center, y) + 0.033),
                  (center - 0.05, y + 0.02, ground_z(center, y) + 0.034),
                  (center + 0.34, y - 0.03, ground_z(center, y) + 0.033)]
        curve(f"FootpathBroadBrush_{index}", points, 0.018, MATS["path_light"])
    for side in (-1, 1):
        points = []
        for index in range(34):
            y = -2.65 + index * 16.9 / 33
            x = path_x(y) + side * (0.77 - 0.64 * index / 33)
            points.append((x, y, ground_z(x, y) + 0.022))
        curve(f"SoftPathEdge_{side}", points, 0.012, MATS["path_shade"])


def paint_ground():
    for index, (x, y, width, height) in enumerate([
        (-2.8, -1.1, 0.83, 0.27), (3.1, 0.6, 1.05, 0.36),
        (-3.2, 2.2, 1.13, 0.31), (2.6, 4.4, 0.94, 0.35),
        (-2.8, 6.1, 0.80, 0.32), (3.4, 8.0, 1.07, 0.39),
        (-2.7, 9.5, 1.06, 0.34), (2.1, 11.3, 0.92, 0.29),
        (-3.7, 13.2, 1.27, 0.40), (3.1, 13.4, 0.88, 0.24),
    ]):
        points = [(x, y, ground_z(x, y) + 0.018)]
        count = 24
        for sample in range(count):
            angle = sample * math.tau / count
            scallop = 1 + 0.15 * math.sin(angle * 3 + index) + 0.055 * math.cos(angle * 5)
            px, py = x + math.cos(angle) * width * scallop, y + math.sin(angle) * height * scallop
            points.append((px, py, ground_z(px, py) + 0.018))
        faces = [(0, sample + 1, (sample + 1) % count + 1) for sample in range(count)]
        mesh(f"BroadGroundBrush_{index}", points, faces, [MATS["ground_brush"]], smooth=True)
        for stroke in range(3):
            length = 0.18 + stroke * 0.10
            px, py = x - width * 0.35 + stroke * 0.26, y + height * 0.4
            curve(f"GrassBrushStroke_{index}_{stroke}",
                  [(px, py, ground_z(px, py) + 0.028),
                   (px + length * 0.5, py + 0.01, ground_z(px + length * 0.5, py) + 0.029),
                   (px + length, py + 0.006, ground_z(px + length, py) + 0.027)],
                  0.011, MATS["ground_brush_light"])


def distant_hills():
    for band in range(2):
        vertices, faces = [], []
        for index in range(65):
            x = -12 + index * 24.0 / 64
            y = 14.55 + band * 0.70
            ridge = 0.41 + 0.31 * math.sin(x * 0.33 + band * 1.3) + 0.09 * math.sin(x * 0.74)
            vertices.extend([(x, y, -0.4), (x, y, ridge)])
        for index in range(64):
            faces.append((index * 2, index * 2 + 2, index * 2 + 3, index * 2 + 1))
        mesh(f"DistantRollingRidge_{band}", vertices, faces, [MATS[f"far_hill_{band}"]], smooth=True)


def leaf(name, origin, length, width, angle, bend, materials, collection=None):
    points, faces = [], []
    count = 6
    for index in range(count + 1):
        progress = index / count
        span = width * math.sin(progress * math.pi)
        along = length * progress
        lift = bend * math.sin(progress * math.pi * 0.75)
        for lateral in (-span, 0.0, span):
            ridge = 0.025 * math.sin(progress * math.pi) if lateral == 0 else 0.0
            x = origin[0] + along * math.cos(angle) - lateral * math.sin(angle)
            y = origin[1] + along * math.sin(angle) + lateral * math.cos(angle)
            points.append((x, y, origin[2] + lift + ridge))
    for index in range(count):
        for side in range(2):
            first = index * 3 + side
            faces.append((first, first + 1, first + 4, first + 3))
    return mesh(name, points, faces, materials, [i % len(materials) for i in range(len(faces))], collection=collection)


def grass(name, x, y, size=1.0):
    z = ground_z(x, y) + 0.022
    for blade in range(5):
        angle = blade * 1.2 + x * 0.08
        height = (0.20 + blade % 3 * 0.085) * size
        lean = (0.12 + 0.03 * (blade % 2)) * size
        vertices, faces = [], []
        for index in range(6):
            t = index / 5
            center_x = x + math.cos(angle) * lean * t * t
            center_y = y + math.sin(angle) * lean * t * t
            width = 0.047 * size * (1 - t) * (0.7 + t)
            for side in (-1, 1):
                vertices.append((center_x - math.sin(angle) * width * side,
                                 center_y + math.cos(angle) * width * side,
                                 z + height * t))
        for index in range(5):
            faces.append((index * 2, index * 2 + 1, index * 2 + 3, index * 2 + 2))
        mesh(f"{name}_Blade_{blade}", vertices, faces, [MATS["leaf"], MATS["grass_light"]], [blade % 2] * len(faces), collection=PLANTS)


def fern(name, x, y, size=1.0):
    z = ground_z(x, y) + 0.025
    for frond in range(5):
        angle = frond * math.tau / 5 + 0.25
        reach = size * (0.45 + 0.055 * frond)
        points = [(x, y, z),
                  (x + reach * 0.4 * math.cos(angle), y + reach * 0.4 * math.sin(angle), z + size * 0.32),
                  (x + reach * math.cos(angle), y + reach * math.sin(angle), z + size * 0.26)]
        curve(f"{name}_Frond_{frond}", points, 0.012 * size, MATS["leaf_shade"], PLANTS, [1.0, 0.8, 0.12])
        for pair in range(1, 7):
            t = pair / 7.0
            center = (x + reach * t * math.cos(angle), y + reach * t * math.sin(angle), z + size * (0.38 * math.sin(t * 1.5)))
            for side in (-1, 1):
                leaf_angle = angle + side * (1.16 - 0.2 * t)
                leaf(f"{name}_Leaf_{frond}_{pair}_{side}", center,
                     size * 0.16 * (1 - t * 0.66), size * 0.044 * (1 - t * 0.5),
                     leaf_angle, size * 0.025, [MATS["leaf"], MATS["mint"]], PLANTS)


def stone(name, x, y, scale, turn=0.0):
    z = ground_z(x, y)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=(x, y, z + scale[2] * 0.51))
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler.z = turn
    for vertex in obj.data.vertices:
        factor = 1.0 + 0.07 * math.sin(vertex.co.x * 3.0 + vertex.co.y * 1.8)
        vertex.co *= factor
        if vertex.co.z < -0.55:
            vertex.co.z = -0.55
    obj.data.update()
    for key in ["stone", "stone_light", "stone_shade"]:
        obj.data.materials.append(MATS[key])
    for face in obj.data.polygons:
        face.material_index = 1 if face.normal.z > 0.38 else (2 if face.normal.x > 0.2 else 0)
    bevel = obj.modifiers.new("HandRoundedRockEdges", "BEVEL")
    bevel.width = 0.07
    bevel.segments = 2
    move_to_collection(obj, STONES)
    return obj


def stone_cluster(name, x, y, size=1.0):
    for index, (dx, dy, sx, sy, sz) in enumerate([
        (-0.20, 0.02, 0.55, 0.39, 0.42), (0.29, 0.13, 0.39, 0.34, 0.31),
        (0.02, -0.27, 0.28, 0.31, 0.24), (-0.42, -0.18, 0.21, 0.24, 0.18),
    ]):
        stone(f"{name}_{index}", x + dx * size, y + dy * size,
              (sx * size, sy * size, sz * size), index * 0.49)


def canopy_layer(name, position, radius, materials, collection):
    sides, rings = 32, 5
    vertices = [(position[0], position[1], position[2] + radius * 0.37)]
    faces, indices = [], []
    for ring in range(1, rings + 1):
        progress = ring / rings
        for side in range(sides):
            angle = side * math.tau / sides
            scallop = 1 + 0.10 * math.sin(angle * 5) + 0.035 * math.cos(angle * 9)
            span = radius * progress * scallop
            lift = radius * (0.06 + 0.31 * (1 - progress * progress))
            vertices.append((position[0] + span * math.cos(angle),
                             position[1] + span * math.sin(angle) * 0.79,
                             position[2] + lift))
    for side in range(sides):
        faces.append((0, 1 + side, 1 + (side + 1) % sides))
        indices.append(1)
    for ring in range(rings - 1):
        first_ring = 1 + ring * sides
        next_ring = first_ring + sides
        for side in range(sides):
            following = (side + 1) % sides
            faces.append((first_ring + side, next_ring + side, next_ring + following, first_ring + following))
            indices.append(0 if ring > 1 else 1)
    bottom_center = len(vertices)
    vertices.append((position[0], position[1], position[2] - radius * 0.13))
    last_ring = 1 + (rings - 1) * sides
    for side in range(sides):
        faces.append((bottom_center, last_ring + (side + 1) % sides, last_ring + side))
        indices.append(2)
    return mesh(name, vertices, faces, materials, indices, smooth=True, collection=collection)


def tree(name, x, y, size=1.0, distant=False):
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    z = ground_z(x, y)
    height = 4.25 * size
    vertices, faces, indices = [], [], []
    rings, sides = 12, 18
    for row in range(rings):
        t = row / (rings - 1)
        radius = size * (0.21 + 0.48 * (1 - t) ** 1.8)
        if row == 0:
            radius *= 1.46
        for side in range(sides):
            angle = side * math.tau / sides
            root_flare = 1 + 0.12 * math.sin(angle * 4) * (1 - t) ** 3
            vertices.append((x + radius * root_flare * math.cos(angle) + 0.45 * size * math.sin(t * 1.9),
                             y + radius * root_flare * math.sin(angle) + 0.11 * size * t,
                             z + height * t))
    for row in range(rings - 1):
        for side in range(sides):
            first = row * sides + side
            next_side = row * sides + (side + 1) % sides
            faces.append((first, next_side, next_side + sides, first + sides))
            indices.append(1 if side in [8, 9, 10, 11] else (2 if side in [0, 1, 2] else 0))
    trunk_mats = [MATS["bark"], MATS["bark_light"], MATS["bark_shade"]]
    if distant:
        trunk_mats = [MATS["distant_bark"], MATS["distant_bark_light"], MATS["distant_bark"]]
    mesh(name + "_SculptedTrunk", vertices, faces, trunk_mats, indices, smooth=True, collection=collection)
    for root in range(6):
        angle = root * math.tau / 6 + 0.35
        reach = size * (0.95 + 0.15 * (root % 2))
        points = [(x + 0.25 * size * math.cos(angle), y + 0.25 * size * math.sin(angle), z + size * 0.45),
                  (x + reach * 0.65 * math.cos(angle), y + reach * 0.65 * math.sin(angle), z + size * 0.09),
                  (x + reach * math.cos(angle), y + reach * math.sin(angle), ground_z(x + reach * math.cos(angle), y + reach * math.sin(angle)) + 0.015)]
        curve(f"{name}_Root_{root}", points, 0.16 * size, trunk_mats[2], collection, [1.0, 0.65, 0.05])
    for branch in range(6):
        angle = branch * math.tau / 6 + 0.6
        reach = size * (1.13 + 0.12 * (branch % 2))
        base = (x + size * 0.43, y + size * 0.06, z + height * 0.68)
        points = [base,
                  (x + reach * 0.55 * math.cos(angle), y + reach * 0.55 * math.sin(angle), z + height * 0.88),
                  (x + reach * math.cos(angle), y + reach * math.sin(angle), z + height * 1.02)]
        curve(f"{name}_Branch_{branch}", points, size * 0.15, trunk_mats[0], collection, [1.2, 0.9, 0.3])
    if not distant:
        for groove in range(5):
            angle = 3.15 + groove * 0.27
            points = []
            for index in range(7):
                t = 0.08 + index * 0.125
                radius = size * (0.215 + 0.48 * (1 - t) ** 1.8)
                points.append((x + radius * math.cos(angle + math.sin(t * 4.5 + groove) * 0.04) + 0.45 * size * math.sin(t * 1.9),
                               y + radius * math.sin(angle) + 0.11 * size * t,
                               z + height * t))
            curve(f"{name}_BarkGroove_{groove}", points, size * 0.018, MATS["bark_shade"], collection)
    canopy_mats = [MATS["leaf"], MATS["leaf_light"], MATS["leaf_shade"]]
    if distant:
        canopy_mats = [MATS["distant_leaf"], MATS["distant_leaf_light"], MATS["distant_leaf"]]
    lobes = [(-1.47, -0.32, -0.08, 1.10), (0.08, -0.94, 0.23, 1.06),
             (1.46, -0.16, 0.32, 1.07), (-0.95, 0.95, 0.43, 1.04),
             (0.99, 0.83, 0.69, 1.13), (-0.12, 0.04, 1.25, 1.27),
             (-1.72, 0.18, -0.48, 0.75), (1.65, 0.60, -0.21, 0.81)]
    for index, (dx, dy, dz, radius) in enumerate(lobes):
        location = (x + dx * size, y + dy * size, z + height + dz * size)
        canopy_layer(f"{name}_LayeredCrown_{index}", location, radius * size, canopy_mats, collection)
        if not distant:
            for spray in range(22):
                angle = spray * 2.399963 + index * 0.27
                distance = (0.24 + 0.68 * (spray % 6) / 5) * radius * size
                origin = (location[0] + distance * math.cos(angle),
                          location[1] + distance * math.sin(angle) * 0.79,
                          location[2] + radius * size * (0.38 - 0.15 * distance / (radius * size)))
                leaf(f"{name}_SurfaceLeaf_{index}_{spray}", origin,
                     (0.29 + (spray % 3) * 0.035) * size, 0.13 * size,
                     angle + 0.24, 0.065 * size,
                     [MATS["leaf_light"], MATS["leaf"]], collection)
    return collection


def bridge():
    collection = bpy.data.collections.new("HandBuiltWoodenBridge")
    bpy.context.scene.collection.children.link(collection)
    for index in range(14):
        y = -6.38 + index * 0.265
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.018 * math.sin(index * 0.7), y, 0.43 + 0.012 * math.cos(index)))
        obj = bpy.context.object
        obj.name = f"BridgePlank_{index:02d}"
        obj.dimensions = (2.16 + 0.04 * math.cos(index), 0.248, 0.14)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = obj.modifiers.new("RoundedHandCutEdges", "BEVEL")
        bevel.width = 0.048
        bevel.segments = 3
        obj.data.materials.append(MATS["wood_light" if index % 4 == 0 else "wood"])
        move_to_collection(obj, collection)
        for stroke in range(2):
            points = [(-0.88, y + (-0.045 + stroke * 0.09), 0.514),
                      (-0.33, y + (-0.028 + stroke * 0.09), 0.517),
                      (0.35, y + (-0.052 + stroke * 0.09), 0.517),
                      (0.86, y + (-0.034 + stroke * 0.09), 0.514)]
            curve(f"BridgeWoodGrain_{index}_{stroke}", points, 0.012,
                  MATS["wood_light" if stroke else "wood_shade"], collection)
        for side in (-1, 1):
            sphere(f"BridgePeg_{index}_{side}", (side * 0.93, y, 0.509), (0.028, 0.028, 0.016), MATS["wood_shade"], collection)
    for side in (-1, 1):
        curve(f"BridgeUnderBeam_{side}", [(side * 0.9, -6.6, 0.31), (side * 0.9, -2.71, 0.31)], 0.09, MATS["wood_shade"], collection)
        for index, y in enumerate([-6.5, -5.32, -4.02, -2.79]):
            curve(f"BridgePost_{side}_{index}", [(side * 1.10, y, 0.27), (side * 1.13, y + 0.04, 0.89)], 0.072, MATS["wood"], collection)
            sphere(f"BridgePostCap_{side}_{index}", (side * 1.13, y + 0.04, 0.89), (0.105, 0.105, 0.035), MATS["wood_light"], collection)
        curve(f"BridgeRail_{side}", [(side * 1.13, -6.53, 0.84), (side * 1.14, -4.45, 0.80), (side * 1.13, -2.72, 0.85)], 0.065, MATS["wood_light"], collection)


def river():
    vertices, faces = [], []
    rows = 100
    for index in range(rows + 1):
        x = -11 + index * 22.0 / rows
        width = 1.13 + 0.12 * math.sin(x * 0.51)
        for side in (-1, 1):
            vertices.append((x, river_y(x) + side * width, 0.029))
    for index in range(rows):
        faces.append((index * 2, index * 2 + 1, index * 2 + 3, index * 2 + 2))
    mesh("CurvingRiverWater", vertices, faces, [MATS["water"]], smooth=True)
    for index in range(13):
        x = -7.4 + index * 1.2
        y = river_y(x) + 0.6 * math.sin(index * 1.15)
        width = 0.38 + 0.11 * (index % 4)
        points = [(x - width, y, 0.041), (x - width * 0.1, y + 0.025, 0.042), (x + width, y + 0.015, 0.041)]
        curve(f"WaterBroadReflection_{index}", points, 0.018 if index % 3 else 0.026, MATS["water_light"])
    for side in (-1, 1):
        points = []
        for index in range(33):
            x = -11 + index * 22.0 / 32
            width = 1.13 + 0.12 * math.sin(x * 0.51)
            points.append((x, river_y(x) + side * (width - 0.035), 0.04))
        curve(f"RiverbankFoamBrush_{side}", points, 0.025, MATS["water_light"])


def flowers(name, x, y, size=1.0):
    z = ground_z(x, y)
    for stem in range(3):
        dx, dy = math.cos(stem * 2.1) * 0.14 * size, math.sin(stem * 2.1) * 0.12 * size
        top = (x + dx, y + dy, z + (0.23 + 0.07 * stem) * size)
        curve(f"{name}_Stem_{stem}", [(x + dx, y + dy, z), top], 0.012 * size, MATS["leaf_shade"], PLANTS)
        for petal in range(5):
            angle = petal * math.tau / 5
            center = (top[0] + math.cos(angle) * 0.055 * size,
                      top[1] + math.sin(angle) * 0.055 * size, top[2])
            obj = sphere(f"{name}_Petal_{stem}_{petal}", center, (0.055 * size, 0.032 * size, 0.018 * size), MATS["flower"], PLANTS)
            obj.rotation_euler.z = angle
        sphere(f"{name}_Center_{stem}", (top[0], top[1], top[2] + 0.025 * size), (0.029 * size, 0.029 * size, 0.021 * size), MATS["terracotta"], PLANTS)


def dress_scene():
    global TREE_REFERENCE
    TREE_REFERENCE = tree("GrandOakLeft", -6.35, 3.7, 1.23)
    tree("GrandOakRight", 6.38, 7.3, 1.32)
    tree("MidOakLeft", -5.7, 12.5, 0.86)
    tree("MidOakRight", 5.3, 13.8, 0.92)
    for index in range(15):
        x = -8.1 + index * 1.14
        tree(f"DistantOak_{index:02d}", x, 13.5 + 0.8 * math.sin(index * 1.5), 0.32 + index % 4 * 0.035, True)
    for side in (-1, 1):
        for index in range(10):
            x = side * (2.3 + (index % 4) * 0.79)
            y = -7.8 + index * 2.25
            grass(f"PeripheralGrass_{side}_{index}", x, y, 1.0 + (index % 3) * 0.21)
            grass(f"PeripheralGrassPair_{side}_{index}", x + side * 0.27, y + 0.24, 0.8)
        for index, (x, y, size) in enumerate([(3.9, -6.7, 1.35), (4.6, -2.1, 1.35), (4.8, 3.3, 1.2), (4.4, 8.6, 1.05), (3.8, 12.2, 0.9)]):
            fern(f"Fern_{side}_{index}", side * x, y, size)
        for index in range(5):
            x = side * (2.55 + 0.43 * index)
            y = river_y(x) + (1.47 if index % 2 else -1.55)
            stone_cluster(f"BankStones_{side}_{index}", x, y, 0.7 + (index % 3) * 0.15)
            grass(f"BankGrass_{side}_{index}", x + side * 0.23, y + 0.15, 1.22)
        for index, (x, y) in enumerate([(2.1, -7.4), (3.4, -2.0), (4.2, 2.9), (3.5, 8.4)]):
            flowers(f"Wildflower_{side}_{index}", side * x, y, 1.10)
    for index, (x, y) in enumerate([(-2.3, 1.4), (2.65, 5.4), (-2.8, 10.4)]):
        stone_cluster(f"QuietClearingStone_{index}", x, y, 0.32)
        grass(f"QuietClearingGrass_{index}", x + 0.22, y + 0.2, 0.66)


def camera(name, location, target, scale):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    data.type = "ORTHO"
    data.ortho_scale = scale
    data.lens = 50
    return obj


def place_hunter_anchor(scene):
    bpy.context.view_layer.update()
    up = scene.camera.matrix_world.to_quaternion() @ Vector((0, 1, 0))
    desired_up = scene.camera.data.ortho_scale * (0.5 - 720.3 / 800)
    deck_z = 0.51
    deck_y = 4.0 + (desired_up - up.z * deck_z) / up.y
    anchor = bpy.data.objects.new("HunterFootPlacement", None)
    scene.collection.objects.link(anchor)
    anchor.location = (0, deck_y, deck_z)
    anchor.empty_display_type = "PLAIN_AXES"
    anchor.empty_display_size = 0.25
    bpy.context.view_layer.update()
    projected = world_to_camera_view(scene, scene.camera, anchor.location)
    pixel = [projected.x * 480, (1 - projected.y) * 800]
    assert abs(pixel[0] - 240) < 0.05 and abs(pixel[1] - 720.3) < 0.05
    return {"object": anchor.name, "world": list(anchor.location), "pixel": pixel}


def lighting():
    world = bpy.data.worlds.new("WarmPaperSky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = color("#dce6cd")
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32
    sky = world.node_tree.nodes.new("ShaderNodeBackground")
    sky.name = "VisiblePaperSky"
    sky.inputs["Color"].default_value = color("#eef1db")
    sky.inputs["Strength"].default_value = 1.0
    rays = world.node_tree.nodes.new("ShaderNodeLightPath")
    sky_mix = world.node_tree.nodes.new("ShaderNodeMixShader")
    world.node_tree.links.new(rays.outputs["Is Camera Ray"], sky_mix.inputs[0])
    world.node_tree.links.new(world.node_tree.nodes["Background"].outputs[0], sky_mix.inputs[1])
    world.node_tree.links.new(sky.outputs[0], sky_mix.inputs[2])
    world.node_tree.links.new(sky_mix.outputs[0], world.node_tree.nodes["World Output"].inputs[0])
    bpy.context.scene.world = world
    data = bpy.data.lights.new("WarmAfternoonSun", "SUN")
    data.energy = 2.35
    data.angle = math.radians(5.0)
    data.color = (1.0, 0.96, 0.87)
    obj = bpy.data.objects.new("WarmAfternoonSun", data)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = (math.radians(25), math.radians(-30), math.radians(-30))
    data = bpy.data.lights.new("CoolSoftSkyFill", "AREA")
    data.energy = 550
    data.shape = "DISK"
    data.size = 18
    data.color = (0.84, 0.94, 1.0)
    obj = bpy.data.objects.new("CoolSoftSkyFill", data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (5, -8, 12)
    obj.rotation_euler = (Vector((0, 5, 0)) - obj.location).to_track_quat("-Z", "Y").to_euler()


def build():
    global MATS, PLANTS, STONES
    OUTPUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    MATS = {name: material("Pigment_" + name, pigment) for name, pigment in COLORS.items()}
    MATS["distant_leaf"] = material("Pigment_DistantSage", "#a0b59b", 0.20)
    MATS["distant_leaf_light"] = material("Pigment_DistantMint", "#bbcab1", 0.22)
    MATS["ground_brush"] = material("Pigment_GroundScumble", "#a9bda0", 0.22)
    MATS["ground_brush_light"] = material("Pigment_GroundBrushHighlights", "#c2cea6", 0.22)
    MATS["far_hill_0"] = material("Pigment_NearDistantHill", "#b4c8ba", 0.24)
    MATS["far_hill_1"] = material("Pigment_FarDistantHill", "#cbd8c4", 0.28)
    MATS["distant_bark"] = material("Pigment_DistantBark", "#98aa9c", 0.24)
    MATS["distant_bark_light"] = material("Pigment_DistantBarkLight", "#b8c2a6", 0.26)
    PLANTS = bpy.data.collections.new("AuthoredGrassFernsFlowers")
    STONES = bpy.data.collections.new("RoundedRiverbankStones")
    bpy.context.scene.collection.children.link(PLANTS)
    bpy.context.scene.collection.children.link(STONES)
    terrain()
    distant_hills()
    dirt_path()
    paint_ground()
    river()
    bridge()
    dress_scene()
    lighting()
    scene = bpy.context.scene
    scene.camera = camera("PortraitOrthographicGameView", (0, -12, 20), (0, 4, 0), 19.2)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.35
    scene.view_settings.gamma = 1
    scene.render.resolution_x = 480
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.render.use_freestyle = True
    lines = scene.view_layers[0].freestyle_settings.linesets[0]
    lines.linestyle = bpy.data.linestyles.new("WarmInkContours")
    contours = bpy.data.collections.new("WarmInkLandmarks")
    scene.collection.children.link(contours)
    for obj in list(scene.objects):
        if obj.name.startswith(("GrandOak", "MidOak", "Bridge", "BankStones", "Fern", "PeripheralGrass", "Wildflower", "QuietClearing")):
            contours.objects.link(obj)
    lines.select_by_collection = True
    lines.collection = contours
    lines.collection_negation = "INCLUSIVE"
    lines.select_crease = False
    lines.select_edge_mark = False
    lines.select_border = True
    lines.select_silhouette = True
    lines.select_contour = True
    lines.linestyle.color = color(INK)[:3]
    lines.linestyle.alpha = 0.48
    lines.linestyle.thickness = 0.8
    scene.render.filepath = str(OUTPUT / "forest-study-draft.png")
    bpy.ops.render.render(write_still=True)
    foot_anchor = place_hunter_anchor(scene)
    scene.render.resolution_x = 960
    scene.render.resolution_y = 1600
    scene.cycles.samples = 40
    scene.render.filepath = str(OUTPUT / "forest-study.png")
    lines.linestyle.thickness = 1.3
    blend = OUTPUT / "forest-study.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    mesh_objects = [obj for obj in scene.objects if obj.type == "MESH"]
    info = {
        "art_source": "Blender-authored geometry and pigment materials + gpt-image-2.5-flare visual reference",
        "image_model_used": True,
        "visual_reference": str(OUTPUT / "references/riverbank-oak-turnaround.png"),
        "reference_use": "Upper-left design guides crown layers, roots and bark; image pixels are not mapped as textures.",
        "reference_limit": "The generated views are visually similar frontal views; engineering consistency is checked with real model renders.",
        "engine": scene.render.engine,
        "blender": bpy.app.version_string,
        "preview": str(OUTPUT / "forest-study-draft.png"),
        "blend": str(blend),
        "planned_output": str(OUTPUT / "forest-study.png"),
        "game_view": {"resolution": [480, 800], "camera": scene.camera.name,
                      "battle_field": [22, 96, 436, 548], "bridge_foot_anchor": foot_anchor},
        "objects": len(scene.objects),
        "mesh_objects": len(mesh_objects),
        "polygons": sum(len(obj.data.polygons) for obj in mesh_objects),
        "materials": len(bpy.data.materials),
        "textures": 0,
        "status": "needs-visual-review",
    }
    (OUTPUT / "forest-study-build.json").write_text(json.dumps(info, indent=2) + "\n")
    return info


if __name__ == "__main__":
    result = build()
    print(json.dumps(result, indent=2))
