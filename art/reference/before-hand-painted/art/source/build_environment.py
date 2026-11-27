"""Author an original low-poly forest training ground and its shared atlas."""

from pathlib import Path
import json
import math

import bpy
from mathutils import Vector


ROOT = Path('/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot')
SOURCE = ROOT / 'art/source/environment.blend'
MODEL = ROOT / 'assets/models/environment.glb'
ATLAS = ROOT / 'art/source/environment_atlas.png'
PREVIEW = ROOT / 'art/previews/environment.png'
DETAIL_PREVIEW = ROOT / 'art/previews/environment-detail.png'
PITCH_LENGTH = math.sqrt(340)
SIN_PITCH = 14 / PITCH_LENGTH
COS_PITCH = 12 / PITCH_LENGTH
PIXELS_PER_METRE = 50
FLOOR_MIN = (156 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FLOOR_MAX = (624 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FLOOR_LENGTH = FLOOR_MAX - FLOOR_MIN
FIELD_MIN = (116 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FIELD_MAX = (720 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FIELD_HALF_WIDTH = 6.40
ATLAS_SIZE = 1024
ATLAS_RECTS = {
    'grass': (0.025, 0.690, 0.475, 0.975),
    'sand': (0.525, 0.690, 0.975, 0.975),
    'stone': (0.025, 0.350, 0.310, 0.640),
    'wood': (0.355, 0.350, 0.645, 0.640),
    'roof': (0.690, 0.350, 0.975, 0.640),
    'solid': (0.025, 0.025, 0.975, 0.300),
}

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene


def color(hex_color):
    text = hex_color.lstrip('#')
    values = [int(text[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    return tuple(value / 12.92 if value <= 0.04045 else
                 ((value + 0.055) / 1.055) ** 2.4 for value in values) + (1.0,)


def blend_color(first, second, amount):
    return tuple(first[index] * (1.0 - amount) + second[index] * amount
                 for index in range(3)) + (1.0,)


def world_location(x, z, height=0.0):
    return (x, -z, height)


def z_for_screen(screen_y, height=0.0):
    return ((screen_y - 400) / (PIXELS_PER_METRE * SIN_PITCH)
            + height * COS_PITCH / SIN_PITCH)


def map_uv(uv, kind):
    u0, v0, u1, v1 = ATLAS_RECTS[kind]
    return u0 + uv[0] * (u1 - u0), v0 + uv[1] * (v1 - v0)


def material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1.0, 1.0, 1.0, 1.0)
    mat.node_tree.nodes.clear()
    bsdf = mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.name = 'Principled BSDF'
    bsdf.inputs['Base Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.90
    bsdf.inputs['Specular IOR Level'].default_value = 0.15
    output = mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    return mat


def connect(tree, output, socket):
    if isinstance(output, (int, float)):
        socket.default_value = output
    else:
        tree.links.new(output, socket)


def math_node(tree, operation, first, second=None):
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = operation
    connect(tree, first, node.inputs[0])
    if second is not None:
        connect(tree, second, node.inputs[1])
    return node.outputs[0]


def ramp(tree, value, stops):
    node = tree.nodes.new('ShaderNodeValToRGB')
    first, last = node.color_ramp.elements
    first.position, first.color = stops[0][0], color(stops[0][1])
    last.position, last.color = stops[-1][0], color(stops[-1][1])
    for position, hex_color in stops[1:-1]:
        entry = node.color_ramp.elements.new(position)
        entry.color = color(hex_color)
    tree.links.new(value, node.inputs['Fac'])
    return node.outputs['Color']


def source_shader(kind):
    mat = material('Atlas author: ' + kind)
    tree = mat.node_tree
    uv = tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'AuthorUV'
    separate = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(uv.outputs['UV'], separate.inputs[0])
    u, v = separate.outputs['X'], separate.outputs['Y']
    if kind in ('grass', 'solid'):
        return mat
    if kind == 'sand':
        wave = math_node(tree, 'SINE', math_node(tree, 'MULTIPLY', v, math.pi))
        pigment = ramp(tree, wave, [(0.0, '#F9F9F7'), (1.0, '#FFFFFF')])
    elif kind == 'stone':
        wave = math_node(tree, 'ADD', math_node(tree, 'MULTIPLY', u, 0.55),
                         math_node(tree, 'MULTIPLY', v, 0.45))
        pigment = ramp(tree, wave, [(0.0, '#F1F1EE'), (0.55, '#FCFCFA'),
                                    (1.0, '#FFFFFF')])
    elif kind == 'wood':
        bend = math_node(tree, 'MULTIPLY',
                         math_node(tree, 'SINE', math_node(tree, 'MULTIPLY', v, 4.0)), 0.24)
        sine = math_node(tree, 'SINE', math_node(tree, 'ADD',
                         math_node(tree, 'MULTIPLY', u, math.tau * 2.0), bend))
        wave = math_node(tree, 'ADD', math_node(tree, 'MULTIPLY', sine, 0.5), 0.5)
        pigment = ramp(tree, wave, [(0.0, '#DADAD7'), (0.11, '#EFEFEB'),
                                    (0.375, '#FAFAF6'), (1.0, '#FFFFFF')])
    else:
        wave = math_node(tree, 'SINE', math_node(tree, 'MULTIPLY', u, math.pi))
        pigment = ramp(tree, wave, [(0.0, '#E8EDF1'), (0.35, '#F5F7FA'),
                                    (1.0, '#FFFFFF')])
    tree.links.new(pigment, tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def mesh_object(name, vertices, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def bake_atlas():
    atlas = bpy.data.images.new('ForestOutpost NeutralAtlas', width=ATLAS_SIZE,
                                height=ATLAS_SIZE, alpha=False)
    atlas.colorspace_settings.name = 'sRGB'
    boards = []
    for index, kind in enumerate(ATLAS_RECTS):
        mat = source_shader(kind)
        board = mesh_object('Atlas author board: ' + kind,
                            [(index * 2, 0, 0), (index * 2 + 1, 0, 0),
                             (index * 2 + 1, 1, 0), (index * 2, 1, 0)], [(0, 1, 2, 3)], mat)
        author = board.data.uv_layers.new(name='AuthorUV')
        target = board.data.uv_layers.new(name='AtlasUV')
        for loop, point in zip(board.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            author.data[loop.index].uv = point
            target.data[loop.index].uv = map_uv(point, kind)
        board.data.uv_layers.active = target
        target.active_render = True
        texture = mat.node_tree.nodes.new('ShaderNodeTexImage')
        texture.image = atlas
        mat.node_tree.nodes.active = texture
        boards.append(board)
    bpy.ops.object.select_all(action='DESELECT')
    for board in boards:
        board.select_set(True)
    bpy.context.view_layer.objects.active = boards[0]
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=8)
    atlas.filepath_raw = str(ATLAS)
    atlas.file_format = 'PNG'
    atlas.save()
    atlas.pack()
    for board in boards:
        bpy.data.objects.remove(board, do_unlink=True)
    for mat in list(bpy.data.materials):
        if mat.name.startswith('Atlas author:'):
            bpy.data.materials.remove(mat)
    return atlas


atlas = bake_atlas()


def textured_material(name, kind):
    mat = material(name)
    mat['atlas_region'] = kind
    texture = mat.node_tree.nodes.new('ShaderNodeTexImage')
    texture.image = atlas
    texture.interpolation = 'Linear'
    uv = mat.node_tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    pigment = mat.node_tree.nodes.new('ShaderNodeVertexColor')
    pigment.layer_name = 'Pigment'
    multiply = mat.node_tree.nodes.new('ShaderNodeMixRGB')
    multiply.blend_type = 'MULTIPLY'
    multiply.inputs[0].default_value = 1.0
    mat.node_tree.links.new(uv.outputs['UV'], texture.inputs['Vector'])
    mat.node_tree.links.new(texture.outputs['Color'], multiply.inputs[1])
    mat.node_tree.links.new(pigment.outputs['Color'], multiply.inputs[2])
    mat.node_tree.links.new(multiply.outputs[0],
                             mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


MATS = {
    'grass': textured_material('ENV_Grass_Surface', 'grass'),
    'sand': textured_material('ENV_Sand_Trail', 'sand'),
    'frame': textured_material('ENV_Frame_ShallowStone', 'stone'),
    'threshold': textured_material('ENV_Ground_StoneThreshold', 'stone'),
    'earth': textured_material('ENV_Grass_EarthSide', 'solid'),
    'rock': textured_material('ENV_Rock_Terrace', 'stone'),
    'trunk': textured_material('ENV_Foliage_WarmTrunk', 'wood'),
    'pine': textured_material('ENV_Foliage_Pine', 'solid'),
    'tuft': textured_material('ENV_Foliage_GrassTufts', 'solid'),
    'flower': textured_material('ENV_Flower_Cream', 'solid'),
    'pollen': textured_material('ENV_Flower_Gold', 'solid'),
    'building': textured_material('ENV_Building_StoneBase', 'stone'),
    'wood': textured_material('ENV_Architecture_WarmWood', 'wood'),
    'roof': textured_material('ENV_Roof_BlueTiles', 'roof'),
    'metal': textured_material('ENV_Architecture_GoldFittings', 'solid'),
    'window': textured_material('ENV_Building_BlueGlass', 'solid'),
}


def finish_mesh(obj, hex_color):
    for layer in list(obj.data.uv_layers):
        obj.data.uv_layers.remove(layer)
    uv = obj.data.uv_layers.new(name='UVMap')
    uv.active_render = True
    coords = [vertex.co for vertex in obj.data.vertices]
    bounds = [(min(point[index] for point in coords), max(point[index] for point in coords))
              for index in range(3)]
    pigment = obj.data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    rgba = color(hex_color)
    for polygon in obj.data.polygons:
        dominant = max(range(3), key=lambda index: abs(polygon.normal[index]))
        axes = [(1, 2), (0, 2), (0, 1)][dominant]
        kind = obj.data.materials[polygon.material_index]['atlas_region']
        for loop_index in polygon.loop_indices:
            point = coords[obj.data.loops[loop_index].vertex_index]
            value = tuple((point[axis] - bounds[axis][0]) / (bounds[axis][1] - bounds[axis][0])
                          for axis in axes)
            uv.data[loop_index].uv = map_uv(value, kind)
            pigment.data[loop_index].color = rgba
    return obj


def cuboid(name, point, dimensions, mat, pigment, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=point)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new('Single clean chamfer', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 1
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return finish_mesh(obj, pigment)


def prism(name, polygon, top, bottom, mat, pigment, bevel=0.0):
    count = len(polygon)
    vertices = [world_location(x, z, bottom) for x, z in polygon]
    vertices += [world_location(x, z, top) for x, z in polygon]
    faces = [tuple(range(count)), tuple(range(count * 2 - 1, count - 1, -1))]
    faces += [(index, index + count, (index + 1) % count + count, (index + 1) % count)
              for index in range(count)]
    obj = mesh_object(name, vertices, faces, mat)
    if bevel:
        bpy.context.view_layer.objects.active = obj
        modifier = obj.modifiers.new('Broad rock edge', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 1
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return finish_mesh(obj, pigment)


def rod(name, start, end, radius, mat, pigment, vertices=8, end_radius=None):
    delta = Vector(end) - Vector(start)
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius,
                                  radius2=end_radius if end_radius is not None else radius,
                                  depth=delta.length, location=(Vector(start) + Vector(end)) / 2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
    obj.data.materials.append(mat)
    return finish_mesh(obj, pigment)


def pine_crown(name, point, radius, depth, height, sides, turn, pigment):
    vertices = [(radius * math.cos(turn + math.tau * index / sides),
                 depth * math.sin(turn + math.tau * index / sides), 0.0)
                for index in range(sides)]
    vertices += [(0.035, 0.015, height)]
    faces = [tuple(reversed(range(sides)))]
    faces += [(index, (index + 1) % sides, sides) for index in range(sides)]
    obj = mesh_object(name, vertices, faces, MATS['pine'])
    obj.location = point
    return finish_mesh(obj, pigment)


def grass_blade(name, point, width, height, turn, pigment):
    vertices = [(-width * 0.5, 0, 0), (width * 0.5, 0, 0),
                (-width * 0.32, 0.035, height * 0.58),
                (width * 0.32, 0.035, height * 0.58),
                (width * 0.14, 0.13, height), (0, -0.025, height * 0.55)]
    faces = [(0, 1, 3, 2), (2, 3, 4), (0, 5, 1),
             (0, 2, 4, 5), (1, 5, 4, 3)]
    obj = mesh_object(name, vertices, faces, MATS['tuft'])
    obj.location = point
    obj.rotation_euler.z = turn
    return finish_mesh(obj, pigment)


def petal(name, point, turn):
    vertices = [(-0.042, 0, 0), (0.042, 0, 0), (0.058, 0.095, 0.018),
                (0.028, 0.140, 0.008), (-0.028, 0.140, 0.008),
                (-0.058, 0.095, 0.018), (0, 0.079, 0.038)]
    faces = [(index, (index + 1) % 6, 6) for index in range(6)]
    faces += [tuple(reversed(range(6)))]
    obj = mesh_object(name, vertices, faces, MATS['flower'])
    obj.location = point
    obj.rotation_euler.z = turn
    return finish_mesh(obj, '#FFF0CB')


def roof_tile(name, center, direction, normal, width, length, pigment):
    horizontal = Vector((1, 0, 0))
    center = Vector(center)
    sections = [(-0.5, 0.0), (-0.23, 0.014), (0.23, 0.014), (0.5, 0.0)]
    vertices = []
    for distance in (-length * 0.5, length * 0.5):
        vertices += [tuple(center + horizontal * width * u + direction * distance
                           + normal * (0.018 + crown)) for u, crown in sections]
    vertices += [tuple(center + horizontal * width * u + direction * distance)
                 for distance in (-length * 0.5, length * 0.5) for u in (-0.5, 0.5)]
    faces = [(index, index + 4, index + 5, index + 1) for index in range(3)]
    faces += [(0, 1, 2, 3, 9, 8), (7, 6, 5, 4, 10, 11),
              (0, 8, 10, 4), (3, 7, 11, 9), (8, 9, 11, 10)]
    if direction.y > 0:
        faces = [tuple(reversed(face)) for face in faces]
    obj = mesh_object(name, vertices, faces, MATS['roof'])
    return finish_mesh(obj, pigment)


def empty(name):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    return obj


def join_group(name, parts, parent):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name
    scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    obj.parent = parent
    return obj


def trail_edges(t):
    center = 0.90 * math.sin(math.tau * t - 0.50) + 0.25 * math.sin(math.pi * t)
    width = 1.08 + 0.10 * math.sin(math.pi * t)
    return center - width * 0.5, center + width * 0.5


def clip_x(polygon, boundary, keep_above):
    result = []
    previous = polygon[-1]
    previous_inside = previous[0] >= boundary if keep_above else previous[0] <= boundary
    for point in polygon:
        inside = point[0] >= boundary if keep_above else point[0] <= boundary
        if inside != previous_inside:
            fraction = (boundary - previous[0]) / (point[0] - previous[0])
            result.append((boundary, previous[1] + fraction * (point[1] - previous[1])))
        if inside:
            result.append(point)
        previous, previous_inside = point, inside
    return result


def build_meadow(threshold_z):
    rows, side_steps = 60, 5
    columns = 2 * side_steps + 2
    threshold_left, threshold_right = -0.925, 0.925
    threshold_min, threshold_max = threshold_z - 0.37, threshold_z + 0.37
    vertices, faces, materials = [], [], []
    vertex_indices = {}
    z_rows = [FIELD_MIN + (FIELD_MAX - FIELD_MIN) * row / rows for row in range(rows + 1)]
    z_rows += [threshold_min, threshold_max]
    z_rows.sort()
    row_xs = []
    for z in z_rows:
        t = (z - FIELD_MIN) / (FIELD_MAX - FIELD_MIN)
        left, right = trail_edges(t)
        xs = [-FIELD_HALF_WIDTH + (left + FIELD_HALF_WIDTH) * index / side_steps
              for index in range(side_steps + 1)]
        xs += [right + (FIELD_HALF_WIDTH - right) * index / side_steps
               for index in range(side_steps + 1)]
        row_xs.append(xs)

    def vertex_index(point):
        key = (round(point[0], 8), round(point[1], 8))
        if key not in vertex_indices:
            vertex_indices[key] = len(vertices)
            vertices.append(world_location(key[0], key[1], 0.0))
        return vertex_indices[key]

    for row in range(len(z_rows) - 1):
        z0, z1 = z_rows[row], z_rows[row + 1]
        for column in range(columns - 1):
            polygon = [(row_xs[row][column], z0), (row_xs[row + 1][column], z1),
                       (row_xs[row + 1][column + 1], z1), (row_xs[row][column + 1], z0)]
            left_piece = clip_x(polygon, threshold_left, False)
            middle_piece = clip_x(polygon, threshold_left, True)
            middle_piece = clip_x(middle_piece, threshold_right, False) if middle_piece else []
            right_piece = clip_x(polygon, threshold_right, True)
            for region, piece in enumerate((left_piece, middle_piece, right_piece)):
                if len(piece) < 3:
                    continue
                indices = tuple(vertex_index(point) for point in piece)
                faces.append(indices)
                stone_patch = region == 1 and z0 >= threshold_min and z1 <= threshold_max
                materials.append(2 if stone_patch else 1 if column == side_steps else 0)
    obj = mesh_object('Shared meadow trail and hunter stone patch', vertices, faces, MATS['grass'])
    obj.data.materials.append(MATS['sand'])
    obj.data.materials.append(MATS['threshold'])
    uv = obj.data.uv_layers.new(name='UVMap')
    uv.active_render = True
    pigment = obj.data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    base_grass, brighter_grass = color('#25B57A'), color('#36B980')
    base_sand, warmer_sand = color('#EDD8B7'), color('#E8D2AD')
    for polygon, index in zip(obj.data.polygons, materials):
        polygon.material_index = index
        kind = ('grass', 'sand', 'stone')[index]
        for loop_index in polygon.loop_indices:
            point = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            u = (point.x + FIELD_HALF_WIDTH) / (2 * FIELD_HALF_WIDTH)
            v = (-point.y - FIELD_MIN) / (FIELD_MAX - FIELD_MIN)
            uv.data[loop_index].uv = map_uv((u, v), kind)
            amount = 0.16 + 0.11 * math.sin(point.x * 0.48 - point.y * 0.27)
            rgba = (color('#D6CEB9') if index == 2 else
                    blend_color(base_sand, warmer_sand, 0.10 + 0.05 * math.sin(v * math.pi))
                    if index == 1 else blend_color(base_grass, brighter_grass, amount))
            pigment.data[loop_index].color = rgba
    obj['ground_height'] = 0.0
    obj['hunter_stone_patch_bounds'] = [threshold_left, threshold_right, threshold_min, threshold_max]
    return obj


# The hunter stone patch uses the final manifest and the same ground topology.
manifest = json.loads((ROOT / 'assets/models/manifest.json').read_text())
hunter_center = next(asset['center_y'] for asset in manifest['assets']
                     if asset['asset'] == 'hunter') * 0.95
threshold_z = z_for_screen(678, hunter_center)
ground = [build_meadow(threshold_z)]
frame, earth, rocks, trunks, architecture, roofs = [], [], [], [], [], []
crowns, tufts, flowers = [], [], []

# The field has a thin warm earth edge, rather than a thick blue stone plinth.
earth.append(prism('Thin meadow earth bank',
                    [(-6.40, FIELD_MIN), (6.40, FIELD_MIN),
                     (6.40, FIELD_MAX), (-6.40, FIELD_MAX)],
                    -0.025, -0.22, MATS['earth'], '#957B56'))

# Shallow pale walls follow the complete, unchanged reflecting rectangle.
for side in (-1, 1):
    for segment in range(8):
        depth = FLOOR_LENGTH / 8
        z = FLOOR_MIN + (segment + 0.5) * depth
        frame.append(cuboid('Shallow side wall segment', world_location(side * 4.23, z, 0.035),
                             (0.30, depth - 0.020, 0.23), MATS['frame'], '#CBC7B4', 0.025))
    for z in (FLOOR_MIN - 0.15, FLOOR_MAX + 0.15):
        frame.append(cuboid('Low square wall corner', world_location(side * 4.31, z, 0.075),
                             (0.46, 0.46, 0.31), MATS['frame'], '#D6CEB9', 0.035))
        frame.append(cuboid('Small corner brass plate', world_location(side * 4.31, z, 0.238),
                             (0.14, 0.14, 0.018), MATS['metal'], '#F3B84B', 0.008))
for z in (FLOOR_MIN - 0.15, FLOOR_MAX + 0.15):
    for segment in range(5):
        frame.append(cuboid('Shallow end wall segment',
                             world_location(-3.24 + segment * 1.62, z, 0.035),
                             (1.60, 0.30, 0.23), MATS['frame'], '#CBC7B4', 0.025))

# Several coherent cut-rock terraces replace rounded blue-gray pebble piles.
for side, screen_y, height in ((-1, 293, 1.40), (-1, 468, 0.95), (-1, 654, 0.65),
                             (1, 258, 0.82), (1, 432, 1.17), (1, 569, 0.72)):
    center_x = side * 4.88
    center_z = z_for_screen(screen_y, height * 0.42)
    for tier, (scale, top) in enumerate(((1.0, height * 0.31), (0.84, height * 0.71),
                                       (0.62, height))):
        polygon = [(center_x + side * px * scale, center_z + pz * scale)
                   for px, pz in ((-0.56, -0.45), (-0.45, 0.45), (0.17, 0.56),
                                  (0.61, 0.24), (0.49, -0.48), (-0.09, -0.59))]
        if side == 1:
            polygon.reverse()
        bottom = -0.045 if tier == 0 else height * (0.26 if tier == 1 else 0.66)
        rocks.append(prism('Layered pale cliff terrace', polygon, top, bottom,
                           MATS['rock'], '#CBC7B4' if tier != 2 else '#D0CBB7', 0.028))

# Flat seven-to-nine-sided evergreen crowns give the forest a clear silhouette.
for side in (-1, 1):
    for index, crown_y in enumerate((187, 360, 532)):
        x = side * 5.05
        height = 2.40 + 0.20 * ((index + (side == 1)) % 2)
        z = z_for_screen(crown_y, height * 0.57)
        trunks.append(rod('Faceted pine trunk', world_location(x, z, 0),
                          world_location(x, z, height * 0.78), 0.12,
                          MATS['trunk'], '#AC7145', 7, 0.075))
        for tier, (level, radius, crown_height) in enumerate(((0.24, 0.84, 0.62),
                                                            (0.47, 0.69, 0.55),
                                                            (0.68, 0.50, 0.40))):
            crowns.append(pine_crown('Broad cut pine tier', world_location(x, z, height * level),
                                     radius, radius * 0.86, height * crown_height,
                                     7 + index % 3, side * 0.11 + tier * 0.09,
                                     ('#27996D', '#2A9E70', '#35A776')[tier]))
    x = side * 4.50
    z = z_for_screen(132)
    trunks.append(rod('Upper corner pine trunk', world_location(x, z, 0),
                      world_location(x, z, 1.65), 0.11, MATS['trunk'], '#AC7145', 7, 0.07))
    for tier, (level, radius, crown_height) in enumerate(((0.60, 0.73, 1.08),
                                                        (1.02, 0.60, 0.86),
                                                        (1.48, 0.39, 0.56))):
        crowns.append(pine_crown('Upper corner evergreen tier', world_location(x, z, level),
                                 radius, radius * 0.78, crown_height, 8,
                                 side * 0.16 + tier * 0.1,
                                 ('#27996D', '#2A9E70', '#35A776')[tier]))

# Thick, sparse blades live only in the outer margins; none obscure aiming.
for side in (-1, 1):
    for index, screen_y in enumerate((213, 329, 404, 515, 604, 670)):
        x, z = side * 4.62, z_for_screen(screen_y, 0.12)
        for blade in range(5):
            turn = math.tau * blade / 5 + index * 0.4
            px = x + math.cos(turn) * 0.085
            pz = z + math.sin(turn) * 0.085
            tufts.append(grass_blade('Broad meadow grass blade', world_location(px, pz, 0.005),
                                     0.11, 0.26 + 0.07 * (blade % 3), turn,
                                     '#4CC687' if blade % 2 == 0 else '#37B57C'))

for side in (-1, 1):
    for screen_y in (338, 614):
        x, z = side * 4.66, z_for_screen(screen_y, 0.20)
        flowers.append(rod('Short wildflower stem', world_location(x, z, 0.02),
                           world_location(x, z, 0.24), 0.016, MATS['tuft'], '#37B57C', 6))
        for index in range(5):
            flowers.append(petal('Simple cream flower petal', world_location(x, z, 0.24),
                                  math.tau * index / 5))
        flowers.append(rod('Faceted golden flower centre', world_location(x, z, 0.245),
                           world_location(x, z, 0.295), 0.057, MATS['pollen'], '#F3B84B', 8))

# An original compact watch hut sits within the lower-right decorative envelope.
hut_x, hut_z = 3.22, 7.96100
architecture.append(cuboid('Watch hut pale stone footing', world_location(hut_x, hut_z, 0.065),
                            (1.10, 0.64, 0.13), MATS['building'], '#CBC7B4', 0.025))
architecture.append(cuboid('Watch hut warm timber body', world_location(hut_x, hut_z, 0.440),
                            (1.00, 0.58, 0.62), MATS['wood'], '#AC7145', 0.018))
for px in (-0.46, 0.46):
    for pz in (-0.26, 0.26):
        architecture.append(cuboid('Square watch hut corner post',
                                    world_location(hut_x + px, hut_z + pz, 0.455),
                                    (0.08, 0.075, 0.69), MATS['wood'], '#754B37', 0.010))
for height in (0.21, 0.71):
    architecture.append(cuboid('Broad hut front timber rail',
                                world_location(hut_x, hut_z + 0.300, height),
                                (0.92, 0.04, 0.07), MATS['wood'], '#754B37', 0.008))
architecture.append(cuboid('Watch hut blue door', world_location(hut_x - 0.17, hut_z + 0.302, 0.400),
                            (0.24, 0.035, 0.44), MATS['window'], '#184C83', 0.012))
architecture.append(cuboid('Watch hut small window', world_location(hut_x + 0.25, hut_z + 0.306, 0.475),
                            (0.23, 0.038, 0.23), MATS['window'], '#2B86D5', 0.016))
architecture.append(cuboid('Window central timber mullion', world_location(hut_x + 0.25, hut_z + 0.330, 0.475),
                            (0.030, 0.018, 0.24), MATS['wood'], '#754B37', 0.004))
architecture.append(cuboid('Small brass door latch', world_location(hut_x - 0.11, hut_z + 0.327, 0.390),
                            (0.037, 0.018, 0.065), MATS['metal'], '#F3B84B', 0.005))
architecture.append(cuboid('Watch hut shallow doorstep', world_location(hut_x - 0.17, hut_z + 0.310, 0.035),
                            (0.35, 0.12, 0.07), MATS['building'], '#CBC7B4', 0.012))

roof_half_depth, roof_ridge, roof_eave = 0.34, 1.080, 0.795
roof_half_width = 0.710
roof_vertices = [(hut_x - roof_half_width, -hut_z + roof_half_depth, roof_eave),
                 (hut_x + roof_half_width, -hut_z + roof_half_depth, roof_eave),
                 (hut_x - roof_half_width, -hut_z, roof_ridge),
                 (hut_x + roof_half_width, -hut_z, roof_ridge),
                 (hut_x - roof_half_width, -hut_z - roof_half_depth, roof_eave),
                 (hut_x + roof_half_width, -hut_z - roof_half_depth, roof_eave),
                 (hut_x - roof_half_width, -hut_z, 0.770),
                 (hut_x + roof_half_width, -hut_z, 0.770)]
roof_faces = [(0, 2, 3, 1), (2, 4, 5, 3), (0, 6, 2), (2, 6, 4),
              (1, 3, 7), (3, 5, 7), (0, 1, 7, 6), (4, 6, 7, 5)]
roof_base = mesh_object('Continuous blue gabled roof', roof_vertices, roof_faces, MATS['roof'])
roofs.append(finish_mesh(roof_base, '#184C83'))
for side in (-1, 1):
    direction = Vector((0, -side * roof_half_depth, roof_eave - roof_ridge)).normalized()
    normal = Vector((0, side * direction.z, abs(direction.y)))
    slope_length = math.hypot(roof_half_depth, roof_ridge - roof_eave)
    for row in range(3):
        fraction = (row + 0.5) / 3
        for column in range(6):
            center = (hut_x - 0.588 + column * 0.235,
                      -hut_z - side * roof_half_depth * fraction,
                      roof_ridge + (roof_eave - roof_ridge) * fraction)
            roofs.append(roof_tile('Broad overlapping blue roof tile', center, direction, normal,
                                   0.223, slope_length / 3 + 0.034,
                                   '#2B86D5' if (row + column) % 4 else '#328ED9'))
roofs.append(cuboid('Blue ridge cap', world_location(hut_x, hut_z, 1.098),
                    (1.40, 0.08, 0.044), MATS['roof'], '#2B86D5', 0.009))

root_node = empty('EchoRuinsEnvironment')
for name, parts in (('ArenaMeadowAndTrail', ground), ('ArenaShallowFrame', frame),
                    ('ArenaGroundSides', earth), ('PaleRockTerraces', rocks),
                    ('ForestPineTrunks', trunks), ('WatchHutArchitecture', architecture),
                    ('WatchHutBlueRoof', roofs)):
    join_group(name, parts, root_node)
for name, mesh_name, parts in (('Wind_CedarCrown', 'FacetedEvergreenCrowns', crowns),
                               ('Wind_Fern', 'MeadowGrassTufts', tufts),
                               ('Wind_Flower', 'CreamWildflowers', flowers)):
    wind_root = empty(name)
    wind_root.parent = root_node
    join_group(mesh_name, parts, wind_root)

shipping_meshes = [obj for obj in scene.objects if obj.type == 'MESH']
triangles = 0
for obj in shipping_meshes:
    obj.data.calc_loop_triangles()
    triangles += len(obj.data.loop_triangles)
surfaces = sum(len({polygon.material_index for polygon in obj.data.polygons})
               for obj in shipping_meshes)
assert triangles <= 15000, triangles
assert len(shipping_meshes) <= 12, len(shipping_meshes)
assert surfaces <= 24, surfaces
print(json.dumps({'environment_triangles': triangles, 'maintained_meshes': len(shipping_meshes),
                  'material_surfaces': surfaces, 'atlas_size': ATLAS_SIZE,
                  'hunter_center_scaled': hunter_center, 'hunter_threshold_z': threshold_z}))

bpy.ops.object.select_all(action='DESELECT')
root_node.select_set(True)
for obj in shipping_meshes:
    obj.select_set(True)
for obj in scene.objects:
    if obj.name.startswith('Wind_'):
        obj.select_set(True)
bpy.context.view_layer.objects.active = root_node
bpy.ops.export_scene.gltf(filepath=str(MODEL), export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_materials='EXPORT',
                          export_cameras=False, export_lights=False, export_vertex_color='ACTIVE')

# The portrait is an authoring preview; final daylight is calibrated in Godot.
bpy.ops.object.camera_add(location=(0, -12, 14))
camera = bpy.context.object
camera.name = 'Godot portrait composition preview'
camera.rotation_euler = (-camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 16
scene.camera = camera
bpy.ops.object.light_add(type='AREA', location=(-5, -5, 10))
key = bpy.context.object
key.name = 'Soft clear outpost daylight'
key.data.energy = 1000
key.data.shape = 'DISK'
key.data.size = 5.0
key.data.color = (1.0, 0.97, 0.91)
key.rotation_euler = (-key.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(5, 4, 8))
fill = bpy.context.object
fill.name = 'Wide cool sky fill'
fill.data.energy = 500
fill.data.size = 8.0
fill.data.color = (0.84, 0.93, 1.0)
fill.rotation_euler = (-fill.location).to_track_quat('-Z', 'Y').to_euler()
scene.world = bpy.data.worlds.new('Forest outpost sky')
scene.world.use_nodes = True
scene.world.node_tree.nodes.clear()
background = scene.world.node_tree.nodes.new('ShaderNodeBackground')
background.inputs['Color'].default_value = color('#D9ECE3')
background.inputs['Strength'].default_value = 0.50
camera_background = scene.world.node_tree.nodes.new('ShaderNodeBackground')
camera_background.inputs['Color'].default_value = color('#D9ECE3')
camera_background.inputs['Strength'].default_value = 1.0
light_path = scene.world.node_tree.nodes.new('ShaderNodeLightPath')
world_mix = scene.world.node_tree.nodes.new('ShaderNodeMixShader')
scene.world.node_tree.links.new(light_path.outputs['Is Camera Ray'], world_mix.inputs[0])
scene.world.node_tree.links.new(background.outputs['Background'], world_mix.inputs[1])
scene.world.node_tree.links.new(camera_background.outputs['Background'], world_mix.inputs[2])
world_output = scene.world.node_tree.nodes.new('ShaderNodeOutputWorld')
scene.world.node_tree.links.new(world_mix.outputs[0], world_output.inputs['Surface'])
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 480
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(PREVIEW)
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
bpy.ops.render.render(write_still=True)
camera.location = (6, -12, 5)
camera.rotation_euler = (Vector((3.15, -7.96, 0.4)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.ortho_scale = 3.5
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.filepath = str(DETAIL_PREVIEW)
bpy.ops.render.render(write_still=True)

