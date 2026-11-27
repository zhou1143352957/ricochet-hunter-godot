"""Inspect authored articulation and visible environment geometry without saving sources."""

from collections import Counter, defaultdict
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path('/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot')
REPORT = ROOT / 'art/previews/slingshot-source-qa.json'
TOLERANCE = 3e-6
SIN_PITCH = 14 / math.sqrt(340)
COS_PITCH = 12 / math.sqrt(340)
PLAY_RECT = (36, 156, 444, 624)
MARGIN_RECT = (32, 152, 448, 628)
DECOR_NAMES = ('BrokenForestColumns', 'ForestWarmWood', 'ForestPaintedCrowns',
               'MossBoundaryRocks', 'FernLeafClusters', 'FlowerHeads',
               'WoodlandMushrooms')
failures = []
report = {'animation_samples': [], 'environment': {}, 'source_sample_hz': 120, 'covered_runtime_hz': [60, 120]}


def check(condition, message):
    if not condition:
        failures.append(message)


def mean(points):
    return sum(points, Vector((0, 0, 0))) / len(points)


def geometry_points(obj):
    return [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]


def leather_center(obj):
    indices = {index for face in obj.data.polygons
               if obj.data.materials[face.material_index].name.endswith('ToonLeather')
               for index in face.vertices}
    assert indices, 'The shot pouch must have its dedicated leather surface.'
    return mean([obj.matrix_world @ obj.data.vertices[index].co for index in indices])


def signed_area(points):
    return sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(points, points[1:] + points[:1])) / 2 if len(points) >= 3 else 0


def bounds(points):
    return [min(point[axis] for point in points) for axis in (0, 1)] + [
        max(point[axis] for point in points) for axis in (0, 1)]


def clip_convex(points, clipper):
    if signed_area(clipper) < 0:
        clipper = clipper[::-1]
    output = list(points)
    for start, end in zip(clipper, clipper[1:] + clipper[:1]):
        if not output:
            return []
        current, output = output, []
        previous = current[-1]
        previous_side = ((end[0] - start[0]) * (previous[1] - start[1])
                         - (end[1] - start[1]) * (previous[0] - start[0]))
        for point in current:
            side = ((end[0] - start[0]) * (point[1] - start[1])
                    - (end[1] - start[1]) * (point[0] - start[0]))
            if (side >= 0) != (previous_side >= 0):
                weight = previous_side / (previous_side - side)
                output.append(tuple(a + weight * (b - a) for a, b in zip(previous, point)))
            if side >= 0:
                output.append(point)
            previous, previous_side = point, side
    return output


def overlap_area(points, rect):
    box = bounds(points)
    if box[2] <= rect[0] or box[0] >= rect[2] or box[3] <= rect[1] or box[1] >= rect[3]:
        return 0.0
    x0, y0, x1, y1 = rect
    return abs(signed_area(clip_convex(points, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])))


def project(point):
    return (240 + point.x * 50, 400 + (-point.y * SIN_PITCH - point.z * COS_PITCH) * 50)


def above_ground(points):
    result = []
    previous = points[-1]
    for point in points:
        if (point.z >= 0) != (previous.z >= 0):
            weight = previous.z / (previous.z - point.z)
            result.append(previous.lerp(point, weight))
        if point.z >= 0:
            result.append(point)
        previous = point
    return result


bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'art/source/characters.blend'))
scene = bpy.context.scene
root = bpy.data.objects['Hunter']
root.location = (0, 0, 0)
nodes = {node.name.removeprefix('Hunter_'): node for node in root.children}
for node in nodes.values():
    check(node.animation_data is not None and
          {track.name for track in node.animation_data.nla_tracks} == {'idle', 'draw', 'release'},
          node.name + ': all three authored actions are required.')
    for track in node.animation_data.nla_tracks:
        track.mute = True
scene.frame_set(0)
bpy.context.view_layer.update()
band_rest = {name: nodes[name].location.copy() for name in ('ElasticLeft', 'ElasticRight')}
right_rest = nodes['RightArm'].location.copy()
forearm = bpy.data.objects['Hunter_LeftForearmGeometry']
check(len(forearm.data.vertices) == 20, 'Forearm must keep its two ten-point endpoint rings.')
forearm_rest = geometry_points(forearm)
arm_length = (mean(forearm_rest[10:]) - mean(forearm_rest[:10])).length
band_radii = {}
for name in band_rest:
    points = geometry_points(bpy.data.objects['Hunter_' + name + 'Geometry'])
    check(len(points) == 16, name + ': expected exactly two eight-point endpoint rings.')
    band_radii[name] = (points[0] - mean(points[:8])).length


def set_pose(kind, frame):
    for node in nodes.values():
        for track in node.animation_data.nla_tracks:
            track.mute = track.name != kind
    scene.frame_set(math.floor(frame), subframe=frame % 1)
    bpy.context.view_layer.update()


assert scene.render.fps == 120, 'Source actions must be genuinely recomputed at 120 fps.'
samples = [(kind, frame) for kind, duration in (('idle', 2), ('draw', 1), ('release', 0.4))
           for frame in range(round(duration * scene.render.fps) + 1)]
for kind, frame in samples:
    set_pose(kind, frame)
    label = kind + ':' + str(frame)
    connection_tolerance = 0.0002 if frame % 1 else TOLERANCE
    pouch = leather_center(bpy.data.objects['Hunter_DrawHandGeometry'])
    result = {'action': kind, 'frame': frame, 'seconds': frame / scene.render.fps, 'bands': {}}
    for name in band_rest:
        points = geometry_points(bpy.data.objects['Hunter_' + name + 'Geometry'])
        start, end = mean(points[:8]), mean(points[8:])
        attachment = nodes['RightArm'].matrix_world @ (band_rest[name] - right_rest)
        radius = (points[0] - start).length
        start_gap, end_gap = (start - attachment).length, (end - pouch).length
        check(start_gap < TOLERANCE, label + ' ' + name + ': band detached from its wooden fork.')
        check(end_gap < connection_tolerance, label + ' ' + name + ': band detached from the leather pouch.')
        check(abs(radius - band_radii[name]) < TOLERANCE,
              label + ' ' + name + ': elastic thickness changes under longitudinal stretch.')
        result['bands'][name] = {'fork_gap_m': start_gap, 'pouch_gap_m': end_gap,
                                 'radius_m': radius, 'length_m': (end - start).length}
    points = geometry_points(forearm)
    elbow, hand = mean(points[:10]), mean(points[10:])
    shoulder = nodes['LeftArm'].matrix_world.translation
    check((elbow - nodes['LeftForearm'].matrix_world.translation).length < TOLERANCE,
          label + ': forearm detached from its elbow pivot.')
    check((hand - nodes['DrawHand'].matrix_world.translation).length < TOLERANCE,
          label + ': forearm detached from its hand pivot.')
    upper_length, lower_length = (elbow - shoulder).length, (hand - elbow).length
    check(abs(upper_length - arm_length) < TOLERANCE,
          label + ': upper arm length changes while drawing.')
    check(abs(lower_length - arm_length) < TOLERANCE,
          label + ': forearm length changes while drawing.')
    result['upper_arm_m'], result['forearm_m'] = upper_length, lower_length
    report['animation_samples'].append(result)

for obj in scene.objects:
    if obj.type == 'MESH':
        obj.hide_render = not (obj.name.startswith('Hunter_') or obj.name == 'PreviewFloor')
scene.render.threads_mode = 'FIXED'
scene.render.threads = 4
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.camera.location = (3.0, -5.2, 3.2)
scene.camera.rotation_euler = (Vector((0.02, -0.03, 0.87)) - scene.camera.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera.data.ortho_scale = 2.08
report['pose_previews'] = []
for kind, frame, suffix in (('draw', 0, 'rest'), ('draw', 60, 'half'),
                            ('draw', 120, 'full'), ('release', 24, 'release')):
    set_pose(kind, frame)
    path = ROOT / ('art/previews/hunter-slingshot-' + suffix + '.png')
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    report['pose_previews'].append(str(path.relative_to(ROOT)))

bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'art/source/environment.blend'))
objects = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
counts = {'triangles': 0, 'meshes': len(objects), 'surfaces': 0}
for obj in objects:
    obj.data.calc_loop_triangles()
    counts['triangles'] += len(obj.data.loop_triangles)
    counts['surfaces'] += len({face.material_index for face in obj.data.polygons})
    check(len(obj.data.uv_layers) == 1 and obj.data.uv_layers[0].name == 'UVMap',
          obj.name + ': production geometry must keep one UVMap.')
check(counts['triangles'] <= 20000 and counts['meshes'] <= 14 and counts['surfaces'] <= 24,
      'Environment exceeds its resource budget.')
report['environment']['counts'] = counts
report['environment']['decoration_projection'] = {}
for name in DECOR_NAMES + ('RuinLowStoneFrame',):
    obj = bpy.data.objects[name]
    vertices = geometry_points(obj)
    projected = []
    for triangle in obj.data.loop_triangles:
        points = [vertices[index] for index in triangle.vertices]
        if name == 'RuinLowStoneFrame':
            points = above_ground(points)
        if len(points) >= 3:
            projected.append([project(point) for point in points])
    area = sum(overlap_area(points, PLAY_RECT) for points in projected)
    margin_area = sum(overlap_area(points, MARGIN_RECT) for points in projected)
    check(area < 1e-6, name + ': visible decoration crosses into the play rectangle.')
    if name != 'RuinLowStoneFrame':
        check(margin_area < 1e-6, name + ': visible decoration violates its four-pixel margin.')
    report['environment']['decoration_projection'][name] = {
        'play_overlap_px2': area, 'four_pixel_margin_overlap_px2': margin_area}

distant = bpy.data.objects['DistantForestPainting']
box = bounds([project(point) for point in geometry_points(distant)])
check(abs(box[1] + 10) < 1e-4 and abs(box[3] - 151) < 1e-4,
      'Distant forest must remain entirely in the top screen band -10..151.')
check(not bpy.data.objects['OverheadCanopyShadowLeaves'].visible_camera,
      'Shadow canopy leaves must be excluded from direct camera visibility.')
report['environment']['distant_forest_screen_bounds'] = box

ground = bpy.data.objects['EchoRuinsSharedGround']
vertices = geometry_points(ground)
check(max(abs(point.z) for point in vertices) < TOLERANCE, 'Ground must remain a single level surface.')
check(len({tuple(round(value, 6) for value in point) for point in vertices}) == len(vertices),
      'Ground must share vertices instead of duplicating adjacent tile edges.')
edges = Counter(tuple(sorted((face.vertices[index], face.vertices[(index + 1) % len(face.vertices)])))
                for face in ground.data.polygons for index in range(len(face.vertices)))
boundary = [edge for edge, usage in edges.items() if usage == 1]
check(all(usage in (1, 2) for usage in edges.values()), 'Ground has a non-manifold edge.')
check(len(vertices) - len(edges) + len(ground.data.polygons) == 1, 'Ground must be one shared topology disk.')
field = (-6.4, (-10 - 400) / (50 * SIN_PITCH), 6.4, (824 - 400) / (50 * SIN_PITCH))
for a_index, b_index in boundary:
    a, b = vertices[a_index], vertices[b_index]
    check(any(abs(a[axis] - expected) < TOLERANCE and abs(b[axis] - expected) < TOLERANCE
              for axis, expected in ((0, field[0]), (0, field[2]), (1, -field[1]), (1, -field[3]))),
          'Ground contains an interior open edge.')
area = sum(abs(signed_area([(vertices[index].x, -vertices[index].y) for index in triangle.vertices]))
           for triangle in ground.data.loop_triangles)
check(abs(area - (field[2] - field[0]) * (field[3] - field[1])) < 2e-5,
      'Ground surface does not fully cover the design field.')
manifest = json.loads((ROOT / 'assets/models/manifest.json').read_text())
hunter = next(item for item in manifest['assets'] if item['asset'] == 'hunter')
scaled_center = hunter['center_y'] * 0.95
threshold_z = (678 - 400) / (50 * SIN_PITCH) + scaled_center * COS_PITCH / SIN_PITCH
patch = ground['hunter_stone_patch_bounds']
check(abs((patch[2] + patch[3]) / 2 - threshold_z) < TOLERANCE,
      'Hunter threshold uses a stale manifest center.')
report['environment']['ground'] = {'vertices': len(vertices), 'faces': len(ground.data.polygons),
                                  'edges': len(edges), 'interior_shared_edges': len(edges) - len(boundary),
                                  'outer_edges': len(boundary),
                                  'area_m2': area, 'hunter_threshold_z': threshold_z}
report['failures'] = failures
REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'source_qa_report': str(REPORT), 'animation_samples': len(samples),
                  'counts': counts, 'failures': failures}), flush=True)
assert not failures, '\n'.join(failures)
