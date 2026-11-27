"""Check portrait ground alignment in the authored scene and exported GLB."""

from collections import defaultdict
import json
import math
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / 'art/previews/manual-environment-alignment.json'
ATLAS_SIZE = 2048
PIXEL_TOLERANCE = 0.0001
UV_TOLERANCE = 0.0000003
SIN_PITCH = 14 / math.sqrt(340)
COS_PITCH = 12 / math.sqrt(340)
ENTRY_TOP = 624.0
ENTRY_JOIN = 682.7023647076383
ENTRY_BOTTOM = 724.4614778377296


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def project(point):
    return (240 + point.x * 50,
            400 - (point.y * SIN_PITCH + point.z * COS_PITCH) * 50)


def material_samples(ground, material_name):
    samples = []
    uv = ground.data.uv_layers.active.data
    for face in ground.data.polygons:
        if ground.data.materials[face.material_index].name != material_name:
            continue
        for loop_index in face.loop_indices:
            vertex = ground.data.vertices[ground.data.loops[loop_index].vertex_index]
            point = ground.matrix_world @ vertex.co
            samples.append((tuple(point), project(point), tuple(uv[loop_index].uv)))
    require(samples, material_name + ': no painted ground faces.')
    return samples


def edge_v(samples, screen_y):
    values = {uv[1] for _, screen, uv in samples
              if abs(screen[1] - screen_y) < PIXEL_TOLERANCE}
    require(len(values) == 1, 'The painted horizontal edge must have one UV height.')
    return next(iter(values))


def check_ground(ground):
    threshold = material_samples(ground, 'ENV_Ground_StoneThreshold')
    paving = material_samples(ground, 'ENV_Stone_HandPaintFloor')
    bounds = [min(screen[axis] for _, screen, _ in threshold) for axis in (0, 1)]
    bounds += [max(screen[axis] for _, screen, _ in threshold) for axis in (0, 1)]
    expected_bounds = (187.5, ENTRY_TOP, 292.5, ENTRY_BOTTOM)
    require(all(abs(a - b) < PIXEL_TOLERANCE for a, b in zip(bounds, expected_bounds)),
            'The entrance must cover its complete 105 x 100.46148 design-pixel strip.')

    coincident_uvs = defaultdict(list)
    join_positions = set()
    max_uv_error = 0.0
    for point, screen, uv in threshold:
        coincident_uvs[point].append(uv)
        if abs(screen[1] - ENTRY_JOIN) < PIXEL_TOLERANCE:
            join_positions.add(point)
        # These atlas pixels are the independent one-pixel-inset authoring contract.
        image_x = (screen[0] - 187.5) / 105.0
        image_y = (screen[1] - ENTRY_TOP) / (ENTRY_BOTTOM - ENTRY_TOP)
        expected_uv = ((17 + image_x * 590) / ATLAS_SIZE,
                       1 - (1473 + image_y * 414) / ATLAS_SIZE)
        error = max(abs(actual - expected) for actual, expected in zip(uv, expected_uv))
        max_uv_error = max(max_uv_error, error)
        require(error < UV_TOLERANCE,
                'The entrance must sample the complete upright painted atlas rectangle.')
    for values in coincident_uvs.values():
        require(len(set(values)) == 1, 'Coincident entrance vertices have discontinuous UVs.')
    require(len(join_positions) == 2, 'The entrance must retain both shared join endpoints.')
    require(all(len(coincident_uvs[point]) > 1 for point in join_positions),
            'Both sides of the entrance join must share their painted UV endpoints.')

    top_v = edge_v(threshold, ENTRY_TOP)
    join_v = edge_v(threshold, ENTRY_JOIN)
    bottom_v = edge_v(threshold, ENTRY_BOTTOM)
    require(top_v > join_v > bottom_v, 'Entrance UV height must decrease toward the player.')
    require(abs(top_v - (1 - 1473 / ATLAS_SIZE)) < UV_TOLERANCE,
            'The entrance starts at the painted atlas top edge.')
    require(abs(bottom_v - (1 - 1887 / ATLAS_SIZE)) < UV_TOLERANCE,
            'The entrance ends at the painted atlas bottom edge.')
    paving_top_v = edge_v(paving, 156.0)
    paving_bottom_v = edge_v(paving, ENTRY_TOP)
    require(paving_top_v > paving_bottom_v,
            'Paving and entrance must have the same downward painting orientation.')
    return {'threshold_screen_bounds': bounds, 'join_screen_y': ENTRY_JOIN,
            'threshold_coincident_positions': len(coincident_uvs),
            'shared_join_positions': len(join_positions),
            'threshold_uv_top_join_bottom': [top_v, join_v, bottom_v],
            'paving_uv_top_bottom': [paving_top_v, paving_bottom_v],
            'max_threshold_uv_error': max_uv_error}


def inspect_scene(label):
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
    require(len(meshes) == 14, label + ': exactly fourteen production meshes are required.')
    triangles = surfaces = 0
    atlas_images = {}
    for obj in meshes:
        obj.data.calc_loop_triangles()
        triangles += len(obj.data.loop_triangles)
        surfaces += len({face.material_index for face in obj.data.polygons})
        require(len(obj.data.uv_layers) == 1, obj.name + ': exactly one UV layer is required.')
        for material in obj.data.materials:
            require(material.node_tree is not None,
                    material.name + ': the authored material must have a node tree.')
            for node in material.node_tree.nodes:
                if node.type == 'TEX_IMAGE':
                    require(node.image is not None, material.name + ': texture image is missing.')
                    atlas_images[node.image.as_pointer()] = node.image
    require(triangles <= 20000 and surfaces <= 24, label + ': environment exceeds its budget.')
    require(len(atlas_images) == 1, label + ': all production materials must share one atlas.')
    image = next(iter(atlas_images.values()))
    require(tuple(image.size) == (ATLAS_SIZE, ATLAS_SIZE), label + ': atlas must be 2048 x 2048.')
    ground = bpy.data.objects['EchoRuinsSharedGround']
    return {'meshes': len(meshes), 'triangles': triangles, 'surfaces': surfaces,
            'atlas_image': image.name, 'atlas_size': list(image.size),
            'ground': check_ground(ground)}


bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'art/source/environment.blend'))
source = inspect_scene('Source')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / 'assets/models/environment.glb'))
exported = inspect_scene('GLB')
require(source['triangles'] == exported['triangles']
        and source['surfaces'] == exported['surfaces'],
        'The exported model must preserve the authored triangle and surface counts.')
report = {'source': source, 'glb': exported, 'failures': []}
REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'alignment_report': str(REPORT), 'result': 'PASS',
                  'source': source, 'glb': exported}), flush=True)
