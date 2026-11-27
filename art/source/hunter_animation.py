"""Shared Blender pose authoring for the articulated hunter slingshot."""

import math

import bpy
from mathutils import Euler, Vector

ANIMATION_FPS = 120
ANIMATION_DURATIONS = {'idle': 2.0, 'draw': 1.0, 'release': 0.4}
RELEASE_PULL_DURATION = 4.0 / 30.0
HUNTER_SHOULDER = Vector((-0.23, -0.03, 0.88))
HUNTER_HAND_REST = Vector((0.32, -0.31, 1.035))
HUNTER_HAND_DRAWN = Vector((0.06, -0.095, 1.04))
HUNTER_POUCH_OFFSET = Vector((0.05, -0.025, 0.015))
HUNTER_FORKS = {"ElasticLeft": Vector((0.34, -0.31, 1.073)),
                "ElasticRight": Vector((0.57, -0.31, 1.073))}


def hunter_elbow(hand, shoulder=HUNTER_SHOULDER):
    reach = hand - shoulder
    direction = reach.normalized()
    length = 0.35
    assert reach.length <= length * 2, "The authored draw hand must stay inside the arm reach."
    bend = Vector((-0.12, 0.25, -1.0))
    bend = (bend - direction * bend.dot(direction)).normalized()
    return (shoulder + hand) / 2 + bend * math.sqrt(length * length - reach.length_squared / 4)


def author_hunter_animation(root, groups, offset, unit_scale):
    """Bake one source of articulation into three named glTF NLA animations."""
    scene = bpy.context.scene
    scene.render.fps = ANIMATION_FPS
    nodes = {group.name.removeprefix('Hunter_'): group for group in groups}
    bases = {}
    for section, node in nodes.items():
        node.rotation_mode = 'QUATERNION'
        bases[section] = (node.location.copy(), node.rotation_quaternion.copy(), node.scale.copy())
    rest_elbow = hunter_elbow(HUNTER_HAND_REST)
    rest_upper = rest_elbow - HUNTER_SHOULDER
    rest_forearm = HUNTER_HAND_REST - rest_elbow
    right_pivot = Vector((0.23, 0, 0.88))

    def unit(point):
        return (point - offset) * unit_scale

    def release_power(seconds):
        if seconds <= RELEASE_PULL_DURATION:
            return 1.0 - seconds / RELEASE_PULL_DURATION
        if seconds <= 0.2:
            return -(seconds - RELEASE_PULL_DURATION) * 1.2
        if seconds <= 8.0 / 30.0:
            return -0.08 + (seconds - 0.2) * 1.8
        return max(0.0, 0.04 * (0.4 - seconds) / RELEASE_PULL_DURATION)

    def pose(power, seconds, kind):
        cycle = seconds * math.pi
        bob = math.sin(cycle) * 0.012 if kind == 'idle' else 0.008 * power
        lift = Vector((0, 0, bob))
        values = {section: (position + lift * unit_scale, rotation.copy(), scale.copy())
                  for section, (position, rotation, scale) in bases.items()}
        hand = HUNTER_HAND_REST.lerp(HUNTER_HAND_DRAWN, power) + lift
        shoulder = HUNTER_SHOULDER + lift
        elbow = hunter_elbow(hand, shoulder)
        upper_rotation = rest_upper.rotation_difference(elbow - shoulder)
        forearm_rotation = rest_forearm.rotation_difference(hand - elbow)
        values['LeftArm'] = (unit(shoulder), upper_rotation, Vector((1, 1, 1)))
        values['LeftForearm'] = (unit(elbow), forearm_rotation, Vector((1, 1, 1)))
        values['DrawHand'] = (unit(hand), forearm_rotation, Vector((1, 1, 1)))
        right_rotation = Euler((-0.070 * power, 0.0, -0.025 * power)).to_quaternion()
        values['RightArm'] = (unit(right_pivot + lift), right_rotation, Vector((1, 1, 1)))
        pouch = hand + forearm_rotation @ HUNTER_POUCH_OFFSET
        for section, fork in HUNTER_FORKS.items():
            tip = right_pivot + right_rotation @ (fork - right_pivot) + lift
            direction = pouch - tip
            values[section] = (unit(tip), Vector((0, 0, 1)).rotation_difference(direction.normalized()),
                               Vector((1, 1, direction.length * unit_scale)))
        head_tilt = math.sin(cycle) * 0.019 if kind == 'idle' else -power * 0.024
        values['Head'] = (values['Head'][0], Euler((head_tilt, 0, power * 0.022)).to_quaternion(),
                          Vector((1, 1, 1)))
        cape_wave = math.sin(cycle + 0.5) * 0.042 if kind == 'idle' else power * 0.035
        if kind == 'release' and seconds > RELEASE_PULL_DURATION:
            cape_wave += math.sin((seconds - RELEASE_PULL_DURATION) * 24) * 0.045 * (1 - seconds / 0.4)
        values['Cape'] = (values['Cape'][0], Euler((cape_wave, 0, 0)).to_quaternion(),
                          Vector((1, 1, 1)))
        charm_wave = math.sin(cycle + 0.9) * 0.08 if kind == 'idle' else power * 0.045
        values['Charm'] = (values['Charm'][0], Euler((0, 0, charm_wave)).to_quaternion(),
                           Vector((1, 1, 1)))
        return values

    for kind, duration in ANIMATION_DURATIONS.items():
        last_frame = round(duration * ANIMATION_FPS)
        samples = []
        for frame in range(last_frame + 1):
            seconds = frame / ANIMATION_FPS
            power = 0.0 if kind == 'idle' else (seconds if kind == 'draw' else release_power(seconds))
            samples.append(pose(power, seconds, kind))
        for section, node in nodes.items():
            data = node.animation_data_create()
            action = bpy.data.actions.new('Hunter_' + kind + '_' + section)
            action.use_fake_user = True
            data.action = action
            for frame, values in enumerate(samples):
                position, rotation, scale = values[section]
                node.location = position
                node.rotation_quaternion = rotation
                node.scale = scale
                node.keyframe_insert(data_path='location', frame=frame)
                node.keyframe_insert(data_path='rotation_quaternion', frame=frame)
                node.keyframe_insert(data_path='scale', frame=frame)
            track = data.nla_tracks.new()
            track.name = kind
            strip = track.strips.new(kind, 0, action)
            strip.action_frame_start = 0
            strip.action_frame_end = last_frame
            track.mute = True
            data.action = None
    for section, node in nodes.items():
        node.location, node.rotation_quaternion, node.scale = bases[section]
    scene.frame_set(0)
    root['animation_fps'] = ANIMATION_FPS
    root['animation_source'] = 'Blender NLA: idle, draw, release; articulated draw arm and two constant-width elastic bands'
    return bases

