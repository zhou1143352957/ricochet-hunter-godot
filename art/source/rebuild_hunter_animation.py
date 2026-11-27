"""Rebake hunter actions from the existing model without repainting its atlas."""

import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunter_animation import (ANIMATION_DURATIONS, ANIMATION_FPS, HUNTER_HAND_REST,
                              HUNTER_SHOULDER, author_hunter_animation)
from model_export import export_model


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'art/source/characters.blend'
MODEL = ROOT / 'assets/models/hunter.glb'
MANIFEST = ROOT / 'assets/models/manifest.json'

bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scene = bpy.context.scene
root = bpy.data.objects['Hunter']
groups = list(root.children)
nodes = {group.name.removeprefix('Hunter_'): group for group in groups}
scene.frame_set(0)
for group in groups:
    group.animation_data_clear()
for action in list(bpy.data.actions):
    if action.name.startswith('Hunter_'):
        bpy.data.actions.remove(action)

# Two authored rest pivots recover the existing model's uniform normalization.
unit_scale = ((nodes['DrawHand'].location - nodes['LeftArm'].location).length
              / (HUNTER_HAND_REST - HUNTER_SHOULDER).length)
offset = HUNTER_SHOULDER - nodes['LeftArm'].location / unit_scale
author_hunter_animation(root, groups, offset, unit_scale)
preview_location = root.location.copy()
root.location = (0, 0, 0)
bpy.context.view_layer.update()
document = export_model(root, MODEL, True)
root.location = preview_location

manifest = json.loads(MANIFEST.read_text())
hunter = next(asset for asset in manifest['assets'] if asset['asset'] == 'hunter')
hunter['bytes'] = MODEL.stat().st_size
hunter['animation_fps'] = ANIMATION_FPS
hunter['animations'] = [item['name'] for item in document['animations']]
hunter['animation_lengths'] = {
    item['name']: max(document['accessors'][sampler['input']]['max'][0]
                      for sampler in item['samplers'])
    for item in document['animations']}
for action, duration in ANIMATION_DURATIONS.items():
    assert abs(hunter['animation_lengths'][action] - duration) < 1e-6
manifest['total_bytes'] = sum(asset['bytes'] for asset in manifest['assets'])
MANIFEST.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')

for group in groups:
    for track in group.animation_data.nla_tracks:
        track.mute = track.name != 'idle'
scene.frame_set(0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
print(json.dumps({'hunter_animation_ready': hunter, 'unit_scale': unit_scale,
                  'authored_offset': list(offset), 'total_bytes': manifest['total_bytes']}), flush=True)
