"""Build and bake the original cartoon forest platform in Blender."""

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
FLOOR_CENTER = (FLOOR_MIN + FLOOR_MAX) / 2
ATLAS_SIZE = 2048
ATLAS_RECTS = {
    'stone': (0.025, 0.525, 0.975, 0.975),
    'bark': (0.025, 0.025, 0.475, 0.485),
    'leaf': (0.505, 0.025, 0.725, 0.485),
    'rock': (0.755, 0.025, 0.975, 0.485),
}

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene


def color(hex_color):
    text = hex_color.lstrip('#')
    values = [int(text[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    return tuple(value / 12.92 if value <= 0.04045 else
                 ((value + 0.055) / 1.055) ** 2.4 for value in values) + (1,)


def material(name, hex_color, roughness=0.88):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    rgba = color(hex_color)
    mat.diffuse_color = rgba
    mat.node_tree.nodes.clear()
    bsdf = mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.name = 'Principled BSDF'
    output = mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    bsdf.inputs['Base Color'].default_value = rgba
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Specular IOR Level'].default_value = 0.22
    return mat


def connect(tree, output, socket):
    if isinstance(output, (int, float)):
        socket.default_value = output
    else:
        tree.links.new(output, socket)


def math_node(tree, operation, left, right=None):
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = operation
    connect(tree, left, node.inputs[0])
    if right is not None:
        connect(tree, right, node.inputs[1])
    return node.outputs[0]


def ramp(tree, value, stops, interpolation='LINEAR'):
    node = tree.nodes.new('ShaderNodeValToRGB')
    node.color_ramp.interpolation = interpolation
    first, last = node.color_ramp.elements
    first.position, first.color = stops[0][0], color(stops[0][1])
    last.position, last.color = stops[-1][0], color(stops[-1][1])
    for position, hex_color in stops[1:-1]:
        element = node.color_ramp.elements.new(position)
        element.color = color(hex_color)
    tree.links.new(value, node.inputs['Fac'])
    return node.outputs['Color']


def mix_color(tree, factor, base, detail):
    node = tree.nodes.new('ShaderNodeMixRGB')
    node.blend_type = 'MIX'
    connect(tree, factor, node.inputs[0])
    connect(tree, base, node.inputs[1])
    if isinstance(detail, str):
        node.inputs[2].default_value = color(detail)
    else:
        connect(tree, detail, node.inputs[2])
    return node.outputs[0]


def stroke_mask(tree, u, v, start, end, width):
    dx, dy = end[0] - start[0], end[1] - start[1]
    pu = math_node(tree, 'SUBTRACT', u, start[0])
    pv = math_node(tree, 'SUBTRACT', v, start[1])
    projection = math_node(tree, 'ADD', math_node(tree, 'MULTIPLY', pu, dx),
                           math_node(tree, 'MULTIPLY', pv, dy))
    projection = math_node(tree, 'DIVIDE', projection, dx * dx + dy * dy)
    projection = math_node(tree, 'MINIMUM', math_node(tree, 'MAXIMUM', projection, 0.0), 1.0)
    offset_u = math_node(tree, 'SUBTRACT', pu, math_node(tree, 'MULTIPLY', projection, dx))
    offset_v = math_node(tree, 'SUBTRACT', pv, math_node(tree, 'MULTIPLY', projection, dy))
    distance = math_node(tree, 'ADD', math_node(tree, 'MULTIPLY', offset_u, offset_u),
                         math_node(tree, 'MULTIPLY', offset_v, offset_v))
    return math_node(tree, 'LESS_THAN', distance, width * width)


def mineral_marks(tree, u, v, kind):
    paths = {
        'stone': [([(0.04, 0.065), (0.13, 0.079), (0.17, 0.105)], 0.0020),
                  ([(0.13, 0.079), (0.12, 0.100)], 0.0015),
                  ([(0.82, 0.178), (0.87, 0.206), (0.895, 0.208)], 0.0018),
                  ([(0.047, 0.375), (0.075, 0.404), (0.107, 0.407)], 0.0018),
                  ([(0.64, 0.460), (0.68, 0.455), (0.705, 0.469)], 0.0016),
                  ([(0.30, 0.650), (0.35, 0.671), (0.38, 0.697)], 0.0017),
                  ([(0.86, 0.797), (0.81, 0.813), (0.785, 0.837)], 0.0020),
                  ([(0.05, 0.907), (0.12, 0.930), (0.14, 0.960)], 0.0020)],
        'rock': [([(0.05, 0.14), (0.38, 0.30), (0.49, 0.56), (0.82, 0.70)], 0.006),
                 ([(0.35, 0.03), (0.43, 0.19)], 0.004),
                 ([(0.79, 0.28), (0.66, 0.39)], 0.004)]
    }
    mask = 0.0
    for points, width in paths[kind]:
        for start, end in zip(points, points[1:]):
            segment = stroke_mask(tree, u, v, start, end, width)
            mask = math_node(tree, 'MAXIMUM', mask, segment)
    return mask


def source_shader(kind):
    mat = material('Atlas source: ' + kind, '#FFFFFF')
    tree = mat.node_tree
    uv = tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'AuthorUV'
    separate = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(uv.outputs['UV'], separate.inputs[0])
    u, v = separate.outputs['X'], separate.outputs['Y']
    if kind == 'leaf':
        base = ramp(tree, v, [(0.0, '#226F6B'), (0.38, '#48AF81'),
                              (0.82, '#78CC87'), (1.0, '#A7DA79')])
        center = math_node(tree, 'ABSOLUTE', math_node(tree, 'SUBTRACT', u, 0.5))
        spine = math_node(tree, 'LESS_THAN', center, 0.018)
        branches = math_node(tree, 'ADD', math_node(tree, 'MULTIPLY', v, 3.0),
                             math_node(tree, 'MULTIPLY', center, 2.1))
        branches = math_node(tree, 'LESS_THAN', math_node(tree, 'FRACT', branches), 0.048)
        vein = math_node(tree, 'MAXIMUM', spine, math_node(tree, 'MULTIPLY', branches, 0.42))
        pigment = mix_color(tree, math_node(tree, 'MULTIPLY', vein, 0.48), base, '#A7DA79')
    else:
        noise = tree.nodes.new('ShaderNodeTexNoise')
        tree.links.new(uv.outputs['UV'], noise.inputs['Vector'])
        noise.inputs['Scale'].default_value = 2.6 if kind == 'stone' else 2.2
        noise.inputs['Detail'].default_value = 0.0
        noise.inputs['Roughness'].default_value = 0.2
        if kind == 'stone':
            base = ramp(tree, noise.outputs['Fac'], [(0.12, '#C5DCD8'), (0.55, '#D5E4D9'),
                                                    (0.90, '#E9EFE0')])
            pigment = mix_color(tree, math_node(tree, 'MULTIPLY', mineral_marks(tree, u, v, kind), 0.44),
                                base, '#728F9D')
        elif kind == 'bark':
            wave = tree.nodes.new('ShaderNodeTexWave')
            wave.wave_type = 'BANDS'
            wave.bands_direction = 'X'
            wave.wave_profile = 'SIN'
            tree.links.new(uv.outputs['UV'], wave.inputs['Vector'])
            wave.inputs['Scale'].default_value = 4.8
            wave.inputs['Distortion'].default_value = 3.2
            wave.inputs['Detail'].default_value = 0.0
            wave.inputs['Detail Scale'].default_value = 0.7
            base = ramp(tree, wave.outputs['Fac'], [(0.0, '#70474A'), (0.075, '#946345'),
                                                    (0.29, '#B97949'), (0.73, '#D19960'),
                                                    (0.94, '#EBC083'), (1.0, '#B97949')])
            pigment = mix_color(tree, 0.17, base,
                                ramp(tree, noise.outputs['Fac'], [(0.15, '#9E6C4A'),
                                                                  (0.85, '#DCA971')]))
        else:
            base = ramp(tree, noise.outputs['Fac'], [(0.12, '#638696'), (0.52, '#779AB3'),
                                                    (0.89, '#BDD5D6')])
            pigment = mix_color(tree, math_node(tree, 'MULTIPLY', mineral_marks(tree, u, v, kind), 0.22),
                                base, '#3B526E')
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


def empty(name, point=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.location = point
    return obj


def world_location(x, z, height=0.0):
    return (x, -z, height)


def z_for_screen(screen_y, height=0.0):
    return (screen_y - 400) / (PIXELS_PER_METRE * SIN_PITCH) + height * COS_PITCH / SIN_PITCH


def map_uv(uv, kind):
    u0, v0, u1, v1 = ATLAS_RECTS[kind]
    return u0 + uv[0] * (u1 - u0), v0 + uv[1] * (v1 - v0)


def bake_atlas():
    atlas = bpy.data.images.new('Environment CartoonAtlas', width=ATLAS_SIZE,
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
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.name = 'Shared baked atlas target'
        tex.image = atlas
        mat.node_tree.nodes.active = tex
        boards.append(board)
    bpy.ops.object.select_all(action='DESELECT')
    for board in boards:
        board.select_set(True)
    bpy.context.view_layer.objects.active = boards[0]
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=12)
    atlas.filepath_raw = str(ATLAS)
    atlas.file_format = 'PNG'
    atlas.save()
    atlas.pack()
    for board in boards:
        bpy.data.objects.remove(board, do_unlink=True)
    for mat in list(bpy.data.materials):
        if mat.name.startswith('Atlas source:'):
            bpy.data.materials.remove(mat)
    return atlas


atlas = bake_atlas()


def textured_material(name):
    mat = material(name, '#FFFFFF')
    texture = mat.node_tree.nodes.new('ShaderNodeTexImage')
    texture.image = atlas
    texture.interpolation = 'Linear'
    uv = mat.node_tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    mat.node_tree.links.new(uv.outputs['UV'], texture.inputs['Vector'])
    mat.node_tree.links.new(texture.outputs['Color'],
                           mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


MATS = {
    'stone': textured_material('ENV_Stone_PaintedAtlas'),
    'stone_bevel': material('ENV_Stone_IvoryBevel', '#EDF1DF'),
    'stone_side': material('ENV_Stone_BlueSide', '#A3BEC5'),
    'frame': textured_material('ENV_Frame_BlueStoneAtlas'),
    'frame_bevel': material('ENV_Frame_MintEdge', '#BEDAD6'),
    'foundation': material('ENV_Foundation_BlueGrey', '#638B9D'),
    'recess': material('ENV_Recess_MutedBlue', '#88A5B0'),
    'bark': textured_material('ENV_Bark_DirectionalAtlas'),
    'leaf': textured_material('ENV_Foliage_LeafVeinAtlas'),
    'rock': textured_material('ENV_Rock_MineralAtlas'),
    'volume': material('ENV_Foliage_RoundedPigment', '#FFFFFF'),
    'moss': material('ENV_Foliage_SoftMoss', '#63B886'),
    'flower': material('ENV_Flower_Cream', '#FFF1CD', 0.77),
    'coral': material('ENV_Flower_Coral', '#F09B82', 0.77),
    'pollen': material('ENV_Flower_Amber', '#F3C76C', 0.77),
}
volume_color = MATS['volume'].node_tree.nodes.new('ShaderNodeVertexColor')
volume_color.layer_name = 'Pigment'
MATS['volume'].node_tree.links.new(volume_color.outputs['Color'],
                                  MATS['volume'].node_tree.nodes['Principled BSDF'].inputs['Base Color'])
stone_color = MATS['stone'].node_tree.nodes.new('ShaderNodeVertexColor')
stone_color.layer_name = 'Pigment'
stone_tint = MATS['stone'].node_tree.nodes.new('ShaderNodeMixRGB')
stone_tint.blend_type = 'MULTIPLY'
stone_tint.inputs[0].default_value = 1.0
stone_texture = next(node for node in MATS['stone'].node_tree.nodes if node.bl_idname == 'ShaderNodeTexImage')
MATS['stone'].node_tree.links.new(stone_texture.outputs['Color'], stone_tint.inputs[1])
MATS['stone'].node_tree.links.new(stone_color.outputs['Color'], stone_tint.inputs[2])
MATS['stone'].node_tree.links.new(stone_tint.outputs[0],
                                 MATS['stone'].node_tree.nodes['Principled BSDF'].inputs['Base Color'])


def solid_pigment(obj, hex_color):
    pigment = obj.data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    rgba = color(hex_color)
    for entry in pigment.data:
        entry.color = rgba


def clear_uv_layers(obj):
    for layer in list(obj.data.uv_layers):
        obj.data.uv_layers.remove(layer)


def planar_uv(obj, kind, world=False):
    clear_uv_layers(obj)
    uv = obj.data.uv_layers.new(name='UVMap')
    uv.active_render = True
    coords = [obj.matrix_world @ vertex.co if world else vertex.co for vertex in obj.data.vertices]
    if world:
        for loop in obj.data.loops:
            point = coords[loop.vertex_index]
            uv.data[loop.index].uv = map_uv(((point.x + 4.08) / 8.16,
                                            (-point.y - FLOOR_MIN) / FLOOR_LENGTH), kind)
        return
    lo_x, hi_x = min(point.x for point in coords), max(point.x for point in coords)
    lo_y, hi_y = min(point.y for point in coords), max(point.y for point in coords)
    for loop in obj.data.loops:
        point = coords[loop.vertex_index]
        uv.data[loop.index].uv = map_uv(((point.x - lo_x) / (hi_x - lo_x),
                                        (point.y - lo_y) / (hi_y - lo_y)), kind)


def cuboid(name, point, dimensions, mat, bevel=0.07, bevel_mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=point)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    clear_uv_layers(obj)
    obj.data.materials.append(mat)
    if bevel_mat:
        obj.data.materials.append(bevel_mat)
    if bevel:
        modifier = obj.modifiers.new('Clean rounded edge', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 3
        if bevel_mat:
            modifier.material = 1
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return obj


def prism(name, polygon, top, bottom, mat, bevel_mat, bevel=0.05):
    count = len(polygon)
    vertices = [(x, -z, bottom) for x, z in polygon] + [(x, -z, top) for x, z in polygon]
    faces = [tuple(range(count)), tuple(range(count * 2 - 1, count - 1, -1))]
    faces.extend((index, index + count, (index + 1) % count + count, (index + 1) % count)
                 for index in range(count))
    obj = mesh_object(name, vertices, faces, mat)
    obj.data.materials.append(MATS['stone_side'])
    obj.data.materials.append(bevel_mat)
    for face in obj.data.polygons:
        face.material_index = 0 if face.index == 1 else 1
    modifier = obj.modifiers.new('Physical stone chamfer', 'BEVEL')
    modifier.width = bevel
    modifier.segments = 2
    modifier.material = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    return obj


def ellipsoid(name, point, scale, mat, subdivision=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivision, radius=1, location=point)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    clear_uv_layers(obj)
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def rod(name, start, end, radius, mat, vertices=10, end_radius=None):
    delta = Vector(end) - Vector(start)
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius,
                                  radius2=end_radius if end_radius is not None else radius * 0.65,
                                  depth=delta.length, location=(Vector(start) + Vector(end)) / 2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = delta.to_track_quat('Z', 'Y').to_euler()
    clear_uv_layers(obj)
    obj.data.materials.append(mat)
    if mat == MATS['bark']:
        uv = obj.data.uv_layers.new(name='UVMap')
        uv.active_render = True
        for polygon in obj.data.polygons:
            points = [obj.data.vertices[obj.data.loops[index].vertex_index].co
                      for index in polygon.loop_indices]
            values = [(math.atan2(point.y, point.x) / math.tau + 0.5,
                       point.z / delta.length + 0.5) for point in points]
            if len(polygon.vertices) > 4:
                values = [(point.x / (radius * 2) + 0.5, point.y / (radius * 2) + 0.5)
                          for point in points]
            elif max(point[0] for point in values) - min(point[0] for point in values) > 0.5:
                values = [(0.0 if u > 0.5 else u, v) for u, v in values]
            for index, value in zip(polygon.loop_indices, values):
                uv.data[index].uv = map_uv(value, 'bark')
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def thick_leaf(name, point, length, width, rotation):
    shape = [(0, 0, 0), (-width * 0.40, length * 0.32, 0.07),
             (-width * 0.49, length * 0.64, 0.08), (0, length, 0.04),
             (width * 0.49, length * 0.64, 0.08), (width * 0.40, length * 0.32, 0.07),
             (0, length * 0.34, 0.15), (0, length * 0.67, 0.16)]
    vertices = shape + [(x, y, z - 0.047) for x, y, z in shape]
    top = [(0, 1, 6), (1, 2, 6), (2, 7, 6), (2, 3, 7),
           (3, 4, 7), (4, 6, 7), (4, 5, 6), (5, 0, 6)]
    top = [tuple(reversed(face)) for face in top]
    faces = top + [tuple(index + 8 for index in reversed(face)) for face in top]
    faces.extend((index, (index + 1) % 6, (index + 1) % 6 + 8, index + 8) for index in range(6))
    obj = mesh_object(name, vertices, faces, MATS['leaf'])
    obj.location = point
    obj.rotation_euler = rotation
    uv = obj.data.uv_layers.new(name='UVMap')
    for loop in obj.data.loops:
        vertex = obj.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = map_uv((vertex.x / width + 0.5, vertex.y / length), 'leaf')
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def cloud(name, point, scale, phase=0):
    segments, rings = 32, 16
    vertices = [(0, 0, scale[2])]
    for ring in range(1, rings):
        phi = math.pi * ring / rings
        for segment in range(segments):
            theta = math.tau * segment / segments
            radius = 1 + 0.105 * math.cos(theta * 3 + phase) * math.sin(phi) ** 2
            radius += 0.046 * math.sin(theta * 5 - phi * 2 + phase) * math.sin(phi) ** 2
            vertices.append((math.cos(theta) * math.sin(phi) * scale[0] * radius,
                             math.sin(theta) * math.sin(phi) * scale[1] * radius,
                             math.cos(phi) * scale[2] * (1 + 0.045 * math.cos(theta * 3 + phase))))
    bottom = len(vertices)
    vertices.append((0, 0, -scale[2]))
    faces = [(0, 1 + segment, 1 + (segment + 1) % segments) for segment in range(segments)]
    for ring in range(rings - 2):
        start = 1 + ring * segments
        next_start = start + segments
        for segment in range(segments):
            following = (segment + 1) % segments
            faces.append((start + segment, next_start + segment, next_start + following, start + following))
    last = 1 + (rings - 2) * segments
    faces.extend((last + segment, bottom, last + (segment + 1) % segments) for segment in range(segments))
    obj = mesh_object(name, vertices, faces, MATS['volume'])
    obj.location = point
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    pigment = obj.data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    light = Vector((-0.42, -0.55, 0.72)).normalized()
    palette = [color('#2B8174'), color('#48AF81'), color('#91D387')]
    for loop in obj.data.loops:
        vertex = obj.data.vertices[loop.vertex_index]
        normal = Vector((vertex.co.x / scale[0] ** 2, vertex.co.y / scale[1] ** 2,
                         vertex.co.z / scale[2] ** 2)).normalized()
        value = normal.dot(light)
        pigment.data[loop.index].color = palette[2 if value > 0.58 else 1 if value > -0.14 else 0]
    return obj


def join_group(name, objects, parent=None):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name
    scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    if parent:
        obj.parent = parent
    return obj


floor_parts, frame_parts, base_parts, forest_parts = [], [], [], []
wind_leaves, wind_flowers, wind_crowns = [], [], []

# Blue stone sides are a real solid foundation, visible below the mint deck.
base_parts.append(cuboid('Lower rounded forest foundation', world_location(0, FLOOR_CENTER, -0.49),
                         (8.97, FLOOR_LENGTH + 0.75, 0.60), MATS['foundation'], 0.17))
base_parts.append(cuboid('Raised platform shoulder', world_location(0, FLOOR_CENTER, -0.23),
                         (8.73, FLOOR_LENGTH + 0.43, 0.33), MATS['stone_side'], 0.10))
base_parts.append(cuboid('Quiet narrow stone seams', world_location(0, FLOOR_CENTER, -0.135),
                         (8.16, FLOOR_LENGTH, 0.13), MATS['recess'], 0.045))

# Unequal row lengths and staggered joints remove the previous checkerboard.
row_weights = [1.48, 1.73, 1.62, 1.94, 1.52, 1.85, 1.67, 1.73]
row_depths = [weight / sum(row_weights) * FLOOR_LENGTH for weight in row_weights]
row_z = FLOOR_MIN
stone_count = 0
row_edges = [(-4.08, -1.32, 1.74, 4.08), (-4.08, -1.82, 1.20, 4.08),
             (-4.08, -0.68, 2.09, 4.08), (-4.08, -2.02, 0.91, 4.08),
             (-4.08, -1.04, 1.78, 4.08), (-4.08, -2.42, 0.06, 2.43, 4.08),
             (-4.08, -1.31, 1.19, 4.08), (-4.08, -2.12, 0.72, 4.08)]


def row_boundary(base, row, x):
    if row == 0 or row == len(row_depths):
        return base
    edge_weight = math.cos(x * math.pi / 8.16)
    return base + 0.065 * edge_weight * (math.sin(x * 1.25 + row * 0.9) +
                                         0.33 * math.sin(x * 2.2 - row * 0.7))


for row, (depth, boundaries) in enumerate(zip(row_depths, row_edges)):
    for index in range(len(boundaries) - 1):
        x0, x1 = boundaries[index] + 0.011, boundaries[index + 1] - 0.011
        cut = 0.09 if (row + index) % 4 == 1 else 0.04
        xm = (x0 + x1) / 2
        polygon = [(x0 + cut, row_boundary(row_z, row, x0 + cut) + 0.011),
                   (xm, row_boundary(row_z, row, xm) + 0.011),
                   (x1 - 0.045, row_boundary(row_z, row, x1 - 0.045) + 0.011),
                   (x1, row_boundary(row_z, row, x1) + 0.056),
                   (x1, row_boundary(row_z + depth, row + 1, x1) - cut - 0.011),
                   (x1 - cut, row_boundary(row_z + depth, row + 1, x1 - cut) - 0.011),
                   (xm, row_boundary(row_z + depth, row + 1, xm) - 0.011),
                   (x0 + 0.04, row_boundary(row_z + depth, row + 1, x0 + 0.04) - 0.011),
                   (x0, row_boundary(row_z + depth, row + 1, x0) - 0.051),
                   (x0, row_boundary(row_z, row, x0) + cut + 0.011)]
        tile = prism('Mint handcut slab %02d' % stone_count, polygon, 0.0, -0.19,
                     MATS['stone'], MATS['stone_bevel'], 0.027)
        planar_uv(tile, 'stone', world=True)
        tint = '#DFECEE' if stone_count in (3, 11, 18) else '#F4F4EA' if stone_count in (7, 21) else '#FFFFFF'
        solid_pigment(tile, tint)
        floor_parts.append(tile)
        stone_count += 1
    row_z += depth

# Wide low frames lie entirely outside the fixed reflecting boundary.
for side in (-1, 1):
    for segment in range(8):
        depth = FLOOR_LENGTH / 8
        z = FLOOR_MIN + (segment + 0.5) * depth
        block = cuboid('Thick blue frame block', world_location(side * 4.28, z, -0.095),
                        (0.36, depth - 0.022, 0.33), MATS['frame'], 0.06, MATS['frame_bevel'])
        planar_uv(block, 'rock')
        frame_parts.append(block)
    for z in (FLOOR_MIN - 0.02, FLOOR_MAX + 0.02):
        block = cuboid('Rounded frame corner', world_location(side * 4.35, z, -0.055),
                        (0.47, 0.50, 0.38), MATS['frame'], 0.10, MATS['frame_bevel'])
        planar_uv(block, 'rock')
        frame_parts.append(block)
for z in (FLOOR_MIN - 0.155, FLOOR_MAX + 0.155):
    for segment in range(5):
        block = cuboid('Low broad end frame', world_location(-3.4 + segment * 1.7, z, -0.105),
                        (1.685, 0.27, 0.32), MATS['frame'], 0.055, MATS['frame_bevel'])
        planar_uv(block, 'rock')
        frame_parts.append(block)

# Only a few broad worn seams describe age; they never become raised obstacles.
for side in (-1, 1):
    for screen_y in (214, 393, 583):
        z = z_for_screen(screen_y)
        frame_parts.append(ellipsoid('Soft moss in frame seam', world_location(side * 4.34, z, 0.050),
                                     (0.072, 0.18, 0.035), MATS['moss'], 2))

# The hero stands on a mint stone cap whose centre follows the fixed manifest.
manifest = json.loads((ROOT / 'assets/models/manifest.json').read_text())
hunter_center = next(asset['center_y'] for asset in manifest['assets'] if asset['asset'] == 'hunter') * 0.95
threshold_z = z_for_screen(678, hunter_center)
base_parts.append(cuboid('Hero rounded dais base', world_location(0, threshold_z + 0.04, -0.20),
                         (2.20, 1.06, 0.34), MATS['foundation'], 0.13))
cap = cuboid('Hero handcut mint dais cap', world_location(0, threshold_z, -0.045),
              (1.97, 0.89, 0.15), MATS['stone'], 0.075, MATS['stone_bevel'])
planar_uv(cap, 'stone')
base_parts.append(cap)

# Large continuous crowns frame the empty title area at its outside corners.
for side in (-1, 1):
    x = side * 5.28
    z = z_for_screen(92, 2.70)
    forest_parts.append(rod('Rounded warm tree trunk', world_location(x, z, -0.31),
                            world_location(x - side * 0.08, z, 2.75), 0.27, MATS['bark'], 12, 0.16))
    forest_parts.append(rod('Broad curved tree branch', world_location(x, z, 1.24),
                            world_location(x - side * 0.42, z + 0.11, 2.27), 0.105, MATS['bark'], 10, 0.06))
    wind_crowns.append(cloud('Continuous scalloped tree crown', world_location(x, z, 2.70),
                             (1.18, 0.86, 0.67), side * 0.3))
    wind_crowns.append(cloud('Rounded high tree lobe', world_location(x + side * 0.37, z + 0.1, 3.15),
                             (0.85, 0.73, 0.54), side * 0.7))
    back_x, back_z = side * 5.85, z - 1.46
    forest_parts.append(rod('Secondary forest trunk', world_location(back_x, back_z, -0.25),
                            world_location(back_x, back_z, 3.94), 0.22, MATS['bark'], 12, 0.14))
    wind_crowns.append(cloud('Quiet high canopy behind title', world_location(back_x, back_z, 3.72),
                             (1.21, 0.84, 0.71), side * 1.1))

# Side shrubs are full rounded volumes whose inner edges stay outside play.
for side in (-1, 1):
    for index, screen_y in enumerate((234, 359, 500, 677)):
        height = 0.55 if index < 3 else 0.69
        x = side * (5.26 if index < 3 else 5.31)
        z = z_for_screen(screen_y, height)
        wind_crowns.append(cloud('Full side woodland shrub', world_location(x, z, height),
                                 (0.96 if index < 3 else 1.03, 0.71, 0.48), side * (index + 0.9)))
        forest_parts.append(ellipsoid('Fresh moss shoulder below shrub', world_location(x, z, -0.30),
                                      (0.98, 0.85, 0.20), MATS['moss'], 2))

# Thick leaf rosettes replace the previous stacks of tiny flat fern fragments.
for side in (-1, 1):
    for index, screen_y in enumerate((189, 310, 427, 568, 662)):
        x, z = side * 5.11, z_for_screen(screen_y, 0.07)
        for sprig in range(5):
            turn = math.tau * sprig / 5 + index * 0.47
            wind_leaves.append(thick_leaf('Broad rosette leaf', world_location(x, z, 0.055),
                                          0.74 + sprig % 2 * 0.08, 0.39,
                                          (0.24 + sprig % 2 * 0.16, 0, turn)))
        forest_parts.append(ellipsoid('Small soft rosette base', world_location(x, z, -0.065),
                                      (0.37, 0.40, 0.10), MATS['moss'], 2))

# Blue-gray rocks have broad mineral streaks and a single clean moss cap.
for side in (-1, 1):
    for index, screen_y in enumerate((272, 403, 550, 695)):
        x = side * (4.75 if index < 3 else 4.83)
        z = z_for_screen(screen_y, 0.25)
        rock = ellipsoid('Rounded blue mineral boulder', world_location(x, z, 0.13),
                          (0.42, 0.57, 0.39), MATS['rock'], 2)
        rock.rotation_euler.z = side * (0.18 + index * 0.22)
        planar_uv(rock, 'rock')
        forest_parts.append(rock)
        forest_parts.append(ellipsoid('Single broad moss rock cap', world_location(x + side * 0.05, z - 0.04, 0.456),
                                      (0.32, 0.36, 0.075), MATS['moss'], 2))

# Sparse readable blossoms stay in the narrow outer margins and above HUD.
for side in (-1, 1):
    for cluster, screen_y in enumerate((332, 606)):
        x, z = side * 4.71, z_for_screen(screen_y, 0.30)
        for blossom in range(2):
            px, pz = x + side * blossom * 0.10, z + (blossom - 0.5) * 0.23
            height = 0.28 + blossom * 0.11
            wind_flowers.append(rod('Simple curved flower stem', world_location(px, pz, 0.015),
                                    world_location(px - side * 0.025, pz, height), 0.018, MATS['moss'], 8))
            wind_flowers.append(thick_leaf('One flower stem leaf', world_location(px, pz, 0.10),
                                          0.29, 0.15, (0.35, 0, side * 1.2)))
            for petal in range(5):
                turn = math.tau * petal / 5
                obj = ellipsoid('Full rounded cartoon petal',
                                world_location(px + math.cos(turn) * 0.099,
                                               pz + math.sin(turn) * 0.099, height),
                                (0.105, 0.072, 0.035), MATS['flower'] if cluster == 0 else MATS['coral'], 1)
                obj.rotation_euler.z = -turn
                wind_flowers.append(obj)
            wind_flowers.append(ellipsoid('Round amber blossom centre', world_location(px, pz, height + 0.04),
                                          (0.058, 0.058, 0.036), MATS['pollen'], 1))

for obj in frame_parts + base_parts + forest_parts + wind_leaves + wind_flowers:
    solid_pigment(obj, '#FFFFFF')

root_node = empty('EchoRuinsEnvironment')
for name, parts in (('PaintedArenaFloor', floor_parts), ('ArenaThickFrame', frame_parts),
                    ('ArenaFoundation', base_parts), ('ForestRootsAndRocks', forest_parts)):
    join_group(name, parts, root_node)
for name, parts in (('Wind_Fern', wind_leaves), ('Wind_Flower', wind_flowers),
                    ('Wind_CedarCrown', wind_crowns)):
    wind_root = empty(name)
    wind_root.parent = root_node
    join_group(name.replace('Wind_', 'Rounded'), parts, wind_root)

shipping_meshes = [obj for obj in scene.objects if obj.type == 'MESH']
triangles = 0
for obj in shipping_meshes:
    obj.data.calc_loop_triangles()
    triangles += len(obj.data.loop_triangles)
assert triangles < 45000, 'The authored environment must meet the explicit triangle budget.'

# Export only the seven maintained asset groups, before preview lights/camera.
bpy.ops.object.select_all(action='DESELECT')
root_node.select_set(True)
for obj in scene.objects:
    if obj.type == 'MESH' or obj.name.startswith('Wind_'):
        obj.select_set(True)
bpy.context.view_layer.objects.active = root_node
bpy.ops.export_scene.gltf(filepath=str(MODEL), export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_materials='EXPORT',
                          export_cameras=False, export_lights=False, export_vertex_color='ACTIVE')

# The source preview uses the exact runtime projection with neutral daylight.
bpy.ops.object.camera_add(location=(0, -12, 14))
camera = bpy.context.object
camera.name = 'Godot portrait composition preview'
camera.rotation_euler = (-camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 16
scene.camera = camera
bpy.ops.object.light_add(type='AREA', location=(-5, -4, 11))
key = bpy.context.object
key.name = 'Clear neutral canopy daylight'
key.data.energy = 1100
key.data.shape = 'DISK'
key.data.size = 5.0
key.data.color = (1.0, 0.97, 0.91)
key.rotation_euler = (-key.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(5, 4, 8))
fill = bpy.context.object
fill.name = 'Blue sky bounce'
fill.data.energy = 600
fill.data.size = 8.0
fill.data.color = (0.78, 0.90, 1.0)
fill.rotation_euler = (-fill.location).to_track_quat('-Z', 'Y').to_euler()
scene.world = bpy.data.worlds.new('Bright mint forest sky')
scene.world.use_nodes = True
scene.world.node_tree.nodes.clear()
background = scene.world.node_tree.nodes.new('ShaderNodeBackground')
background.inputs['Color'].default_value = color('#DDEDE7')
background.inputs['Strength'].default_value = 0.42
camera_background = scene.world.node_tree.nodes.new('ShaderNodeBackground')
camera_background.inputs['Color'].default_value = color('#DDEDE7')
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
camera.location = (8, -7, 8)
camera.rotation_euler = (Vector((3.6, 0.25, 0.15)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.ortho_scale = 5.8
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.filepath = str(DETAIL_PREVIEW)
bpy.ops.render.render(write_still=True)

result = {'model': str(MODEL), 'source': str(SOURCE), 'preview': str(PREVIEW),
          'detail_preview': str(DETAIL_PREVIEW), 'atlas': str(ATLAS),
          'triangles': triangles, 'mesh_objects': len(shipping_meshes),
          'materials': len(MATS), 'bytes': MODEL.stat().st_size, 'floor_slabs': stone_count,
          'atlas_pixels': [ATLAS_SIZE, ATLAS_SIZE], 'wind_groups': 3,
          'original_art': True, 'texture_method': 'Blender diffuse-color atlas bake'}
print(json.dumps(result))
