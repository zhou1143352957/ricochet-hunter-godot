"""Build the approved painted cast as editable, UV-skinned Blender actors."""
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "art/source/nightmarket"
RUNTIME = ROOT / "assets/nightmarket"
ANCHOR = (128.0, 232.0)
CANVAS = 256
GRID = 8
SCALE = 0.01
FPS = 60
BONE_NAMES = ["root", "torso", "head", "arm_front", "arm_back", "leg_front", "leg_back"]

# All points are measured on the accepted master in its shared registered canvas.
ANATOMY = {
    "guard": {"root": (128, 174), "torso": (126, 117), "head": (133, 61), "arm_front": (151, 100), "arm_back": (99, 102), "leg_front": (143, 177), "leg_back": (110, 178), "neck": 84,
              "weapon_front": [(188, 59), (210, 61), (230, 78), (239, 107), (235, 139), (220, 163), (198, 171), (177, 158), (161, 132), (154, 108), (162, 80)]},
    "spear": {"root": (125, 177), "torso": (124, 121), "head": (135, 71), "arm_front": (149, 108), "arm_back": (99, 113), "leg_front": (143, 180), "leg_back": (111, 180), "neck": 90,
              "weapon_line_front": ((34, 180), (243, 44), 7)},
    "gunner": {"root": (128, 175), "torso": (128, 117), "head": (137, 63), "arm_front": (152, 105), "arm_back": (103, 110), "leg_front": (143, 178), "leg_back": (112, 178), "neck": 85,
               "weapon_front": [(138, 91), (184, 84), (237, 80), (242, 99), (193, 111), (145, 115)]},
    "fox": {"root": (128, 181), "torso": (127, 132), "head": (137, 79), "arm_front": (151, 121), "arm_back": (104, 125), "leg_front": (146, 197), "leg_back": (115, 199), "neck": 102,
            "weapon_front": [(168, 41), (204, 41), (205, 140), (164, 144)]},
    "bomber": {"root": (128, 175), "torso": (127, 118), "head": (139, 67), "arm_front": (154, 112), "arm_back": (100, 114), "leg_front": (143, 179), "leg_back": (109, 180), "neck": 88,
               "weapon_front": [(182, 41), (248, 41), (248, 139), (182, 139)]},
    "raider": {"root": (131, 183), "torso": (135, 139), "head": (153, 98), "arm_front": (160, 136), "arm_back": (110, 140), "leg_front": (147, 185), "leg_back": (115, 187), "neck": 118,
               "weapon_front": [(174, 133), (250, 119), (249, 165), (169, 170)]},
    "imp": {"root": (133, 174), "torso": (141, 126), "head": (153, 81), "arm_front": (163, 123), "arm_back": (111, 125), "leg_front": (149, 182), "leg_back": (116, 183), "neck": 107},
    "brute": {"root": (132, 186), "torso": (133, 143), "head": (145, 101), "arm_front": (159, 137), "arm_back": (103, 142), "leg_front": (146, 190), "leg_back": (114, 191), "neck": 124,
              "weapon_front": [(174, 148), (214, 91), (243, 87), (255, 102), (246, 130), (200, 178), (181, 174)]},
    "shaman": {"root": (129, 188), "torso": (127, 146), "head": (143, 93), "arm_front": (151, 138), "arm_back": (101, 137), "leg_front": (139, 207), "leg_back": (115, 207), "neck": 116,
               "weapon_back": [(28, 0), (82, 0), (82, 54), (39, 92), (17, 88), (30, 49)],
               "weapon_line_back": ((65, 43), (76, 229), 6)},
    "bulwark": {"root": (126, 183), "torso": (130, 132), "head": (149, 88), "arm_front": (154, 126), "arm_back": (99, 134), "leg_front": (140, 188), "leg_back": (109, 190), "neck": 110,
                "weapon_front": [(171, 65), (235, 48), (251, 73), (253, 202), (216, 228), (173, 207), (164, 99)]},
    "sapper": {"root": (130, 183), "torso": (133, 135), "head": (153, 91), "arm_front": (158, 129), "arm_back": (106, 134), "leg_front": (145, 186), "leg_back": (115, 189), "neck": 113,
               "weapon_front": [(195, 119), (206, 96), (219, 85), (234, 84), (245, 101), (240, 113), (219, 103), (209, 128), (197, 147), (188, 143)]},
    "boss": {"root": (129, 187), "torso": (137, 140), "head": (149, 95), "arm_front": (160, 140), "arm_back": (100, 143), "leg_front": (145, 192), "leg_back": (110, 195), "neck": 118,
             "weapon_front": [(175, 146), (196, 137), (215, 151), (251, 177), (251, 207), (223, 219), (206, 196), (190, 171)]},
}
WRISTS = {
    "guard": {"front": (177, 120), "back": (84, 140)},
    "spear": {"front": (164, 99), "back": (91, 141)},
    "gunner": {"front": (188, 105), "back": (142, 118)},
    "fox": {"front": (183, 88), "back": (62, 120)},
    "bomber": {"front": (201, 105), "back": (95, 143)},
    "raider": {"front": (175, 154), "back": (106, 168)},
    "imp": {"front": (175, 163), "back": (91, 153)},
    "brute": {"front": (184, 153), "back": (99, 163)},
    "shaman": {"front": (207, 88), "back": (65, 105)},
    "bulwark": {"front": (177, 129), "back": (75, 137)},
    "sapper": {"front": (205, 116), "back": (102, 150)},
    "boss": {"front": (189, 160), "back": (98, 163)},
}


def smooth(low, high, value):
    t = max(0.0, min(1.0, (value - low) / (high - low)))
    return t * t * (3.0 - 2.0 * t)


def point_inside(point, polygon):
    x, y = point
    inside = False
    for index, a in enumerate(polygon):
        b = polygon[index - 1]
        if (a[1] > y) != (b[1] > y):
            crossing = (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
            if x < crossing:
                inside = not inside
    return inside


def line_distance(point, start, end):
    p, a, b = Vector(point), Vector(start), Vector(end)
    segment = b - a
    ratio = max(0.0, min(1.0, (p - a).dot(segment) / segment.length_squared))
    return (p - a - segment * ratio).length


def skin_weights(point, anatomy, wrists):
    x, y = point
    pelvis_x, pelvis_y = anatomy["root"]
    weights = {name: 0.0 for name in BONE_NAMES}
    leg = smooth(pelvis_y + 2, pelvis_y + 25, y)
    front = smooth(pelvis_x - 13, pelvis_x + 13, x)
    weights["leg_front"] = leg * front
    weights["leg_back"] = leg * (1.0 - front)
    torso = 1.0 - smooth(pelvis_y - 28, pelvis_y + 5, y)
    weights["torso"] = (1.0 - leg) * torso
    weights["root"] = (1.0 - leg) * (1.0 - torso)
    head = 1.0 - smooth(anatomy["neck"] - 7, anatomy["neck"] + 9, y)
    if head > 0:
        for name in weights:
            weights[name] *= 1.0 - head
        weights["head"] += head
    arm_influences = {
        side: 1.0 - smooth(6.0, 44.0, line_distance(point, anatomy["arm_" + side], wrists[side]))
        for side in ["front", "back"]
    }
    influence_sum = sum(arm_influences.values())
    arm = min(1.0, influence_sum)
    for name in weights:
        weights[name] *= 1.0 - arm
    if influence_sum > 0:
        for side, influence in arm_influences.items():
            weights["arm_" + side] += arm * influence / influence_sum
    region, influence = weapon_influence(point, anatomy)
    if influence > 0:
        for name in weights:
            weights[name] *= 1.0 - influence
        weights[region] += influence
    total = sum(weights.values())
    return {name: value / total for name, value in weights.items()}


def weapon_influence(point, anatomy):
    for side in ["front", "back"]:
        polygon = anatomy.get("weapon_" + side)
        influence = 0.0
        if polygon:
            distance = min(line_distance(point, a, polygon[index - 1]) for index, a in enumerate(polygon))
            influence = 1.0 if point_inside(point, polygon) else 1.0 - smooth(GRID, GRID + 36.0, distance)
        line = anatomy.get("weapon_line_" + side)
        if line:
            start, end, width = line
            influence = max(influence, 1.0 - smooth(width + GRID, width + GRID + 36.0, line_distance(point, start, end)))
        if influence > 0:
            return "arm_" + side, influence
    return "root", 0.0


def clips_for(kind):
    degrees = lambda values: [math.radians(value) for value in values]
    def key(time, angles, offset=(0, 0)):
        return {"time": time, "angles": degrees(angles), "offset": list(offset)}
    attack = [0, -9, 11, 0]
    if kind in ["gunner", "spear"]:
        attack = [0, -7, 6, 0]
    if kind in ["fox", "shaman"]:
        attack = [0, -10, 8, 0]
    if kind in ["bomber", "sapper"]:
        attack = [0, -13, 12, 0]
    heavy = kind in ["guard", "bulwark", "brute", "boss"]
    if heavy:
        attack = [0, -4, 5, 0]
    arm_swing = 4 if heavy else 7
    leg_swing = 8 if kind in ["fox", "shaman", "bulwark", "boss"] else 11
    return {
        "idle": {"duration": 1.4, "loop": True, "keys": [
            key(0, [0, 0, 0, 0, 0, 0, 0]),
            key(0.7, [0, 1.6, -1.2, -1.7, 1.6, 0, 0], (0, -1.8)),
            key(1.4, [0, 0, 0, 0, 0, 0, 0])]},
        "run": {"duration": 0.7, "loop": True, "keys": [
            key(0, [1.2, -2.2, 1.6, -arm_swing, arm_swing, leg_swing, -leg_swing]),
            key(0.175, [-1.1, 3.2, -2.0, 0, 0, 0, 0], (0, -4)),
            key(0.35, [1.2, -2.2, 1.6, arm_swing, -arm_swing, -leg_swing, leg_swing]),
            key(0.525, [-1.1, 3.2, -2.0, 0, 0, 0, 0], (0, -4)),
            key(0.7, [1.2, -2.2, 1.6, -arm_swing, arm_swing, leg_swing, -leg_swing])]},
        "attack": {"duration": 0.4, "loop": False, "keys": [
            key(0, [0, 0, 0, attack[0], 0, 0, 0]),
            key(0.09, [-4, -7, 3, attack[1], 5, -5, 4], (-3, 0)),
            key(0.17, [5, 9, -3, attack[2], -8, 4, -4], (6 if kind != "gunner" else -6, 0)),
            key(0.4, [0, 0, 0, attack[3], 0, 0, 0])]},
        "hurt": {"duration": 0.24, "loop": False, "keys": [
            key(0, [-8, -4, 3, 3, -3, 2, -2], (-5, 1)),
            key(0.24, [0, 0, 0, 0, 0, 0, 0])]},
        "death": {"duration": 0.55, "loop": False, "keys": [
            key(0, [-6, -5, 3, 5, -3, 3, -3]),
            key(0.2, [31, 5, -4, 5, -3, -3, 5], (10, 17)),
            key(0.55, [82, 5, -5, 5, -3, -3, 5], (23, 61))]},
    }


def plane_point(pixel):
    return Vector(((pixel[0] - ANCHOR[0]) * SCALE, (ANCHOR[1] - pixel[1]) * SCALE, 0.0))


def mesh_from_image(image):
    pixels = list(image.pixels[:])
    occupied = set()
    for y in range(CANVAS):
        for x in range(CANVAS):
            if pixels[((CANVAS - 1 - y) * CANVAS + x) * 4 + 3] > 0.015:
                occupied.add((x // GRID, y // GRID))
    # Transparent surrounding cells keep the soft painted contour intact during bends.
    cells = set()
    for cx, cy in occupied:
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if 0 <= cx + dx < CANVAS // GRID and 0 <= cy + dy < CANVAS // GRID:
                    cells.add((cx + dx, cy + dy))
    points, faces, indices = [], [], {}
    def vertex(point):
        if point not in indices:
            indices[point] = len(points)
            points.append(point)
        return indices[point]
    # One welded surface keeps shoulder, grip and leg joints closed in every pose.
    for cx, cy in sorted(cells, key=lambda cell: (cell[1], cell[0])):
        x, y = cx * GRID, cy * GRID
        a, b, c, d = [vertex(point) for point in [(x, y), (x + GRID, y), (x + GRID, y + GRID), (x, y + GRID)]]
        faces.extend([(a, c, b), (a, d, c)])
    return points, faces


def build_actor(kind, column, row):
    anatomy = ANATOMY[kind]
    image = bpy.data.images.load(str(RUNTIME / "masters" / (kind + ".png")), check_existing=True)
    image.alpha_mode = "STRAIGHT"
    image.pack()
    points, faces = mesh_from_image(image)
    mesh_data = bpy.data.meshes.new(kind + "_PaintedMesh")
    positions = [tuple(plane_point(point)) for point in points]
    mesh_data.from_pydata(positions, [], faces)
    mesh_data.update()
    mesh = bpy.data.objects.new(kind + "_SkinnedPaint", mesh_data)
    bpy.context.collection.objects.link(mesh)
    uv = mesh_data.uv_layers.new(name="ApprovedMasterUV")
    for polygon in mesh_data.polygons:
        for loop_index in polygon.loop_indices:
            x, y = points[mesh_data.loops[loop_index].vertex_index]
            uv.data[loop_index].uv = (x / CANVAS, 1.0 - y / CANVAS)
    material = bpy.data.materials.new(kind + "_ApprovedPaint")
    material.use_nodes = True
    material.surface_render_method = "DITHERED"
    nodes = material.node_tree.nodes
    nodes.clear()
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.interpolation = "Linear"
    paint = nodes.new("ShaderNodeEmission")
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    blend = nodes.new("ShaderNodeMixShader")
    output = nodes.new("ShaderNodeOutputMaterial")
    links = material.node_tree.links
    links.new(texture.outputs["Color"], paint.inputs["Color"])
    links.new(texture.outputs["Alpha"], blend.inputs[0])
    links.new(transparent.outputs[0], blend.inputs[1])
    links.new(paint.outputs[0], blend.inputs[2])
    links.new(blend.outputs[0], output.inputs["Surface"])
    mesh_data.materials.append(material)
    armature_data = bpy.data.armatures.new(kind + "_SevenBoneRig")
    armature = bpy.data.objects.new(kind + "_Rig", armature_data)
    bpy.context.collection.objects.link(armature)
    bpy.context.view_layer.objects.active = armature
    armature.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name in BONE_NAMES:
        bone = armature_data.edit_bones.new(name)
        bone.head = plane_point(anatomy[name])
        lengths = {"root": (0, 18), "torso": (0, 39), "head": (0, 30),
                   "arm_front": (27, -28), "arm_back": (-21, -31),
                   "leg_front": (10, -39), "leg_back": (-9, -38)}
        dx, dy = lengths[name]
        bone.tail = bone.head + Vector((dx * SCALE, dy * SCALE, 0))
        bone.align_roll(Vector((0, 0, 1)))
        if name != "root":
            parent_name = "root" if name in ["torso", "leg_front", "leg_back"] else "torso"
            bone.parent = armature_data.edit_bones[parent_name]
    bpy.ops.object.mode_set(mode="OBJECT")
    armature.select_set(False)
    modifier = mesh.modifiers.new("PaintedCharacterSkin", "ARMATURE")
    modifier.object = armature
    mesh.parent = armature
    armature.location = (column * 3.3, -row * 3.3, 0)
    weight_arrays = {name: [] for name in BONE_NAMES}
    for name in BONE_NAMES:
        mesh.vertex_groups.new(name=name)
    for index, point in enumerate(points):
        weights = skin_weights(point, anatomy, WRISTS[kind])
        for name in BONE_NAMES:
            value = weights[name]
            weight_arrays[name].append(round(value, 6))
            if value > 0:
                mesh.vertex_groups[name].add([index], value, "REPLACE")
    bones = []
    for name in BONE_NAMES:
        bone = armature_data.bones[name]
        parent_name = bone.parent.name if bone.parent else ""
        parent_head = anatomy[parent_name] if parent_name else ANCHOR
        bones.append({"name": name, "parent": parent_name,
                      "position": [anatomy[name][0] - parent_head[0], anatomy[name][1] - parent_head[1]],
                      "length": round(bone.length / SCALE, 4)})
    clips = clips_for(kind)
    armature.animation_data_create()
    actions = {}
    for clip_name, clip in clips.items():
        action = bpy.data.actions.new(kind + "_" + clip_name)
        action.use_fake_user = True
        armature.animation_data.action = action
        for key in clip["keys"]:
            frame = 1.0 + key["time"] * FPS
            for bone_index, name in enumerate(BONE_NAMES):
                pose = armature.pose.bones[name]
                pose.rotation_mode = "XYZ"
                pose.rotation_euler = (0.0, 0.0, -key["angles"][bone_index])
                pose.keyframe_insert(data_path="rotation_euler", frame=frame, group=name)
            root = armature.pose.bones["root"]
            root.location = (key["offset"][0] * SCALE, -key["offset"][1] * SCALE, 0.0)
            root.keyframe_insert(data_path="location", frame=frame, group="root")
        for layer in action.layers:
            for strip in layer.strips:
                for channelbag in strip.channelbags:
                    for curve in channelbag.fcurves:
                        for point in curve.keyframe_points:
                            point.interpolation = "LINEAR"
        track = armature.animation_data.nla_tracks.new()
        track.name = clip_name
        track.strips.new(clip_name, 1, action)
        track.mute = True
        actions[clip_name] = action
        exported = []
        for key in clip["keys"]:
            frame_value = 1.0 + key["time"] * FPS
            whole = math.floor(frame_value)
            bpy.context.scene.frame_set(whole, subframe=frame_value - whole)
            root = armature.pose.bones["root"]
            exported.append({"time": key["time"],
                             "angles": [round(-armature.pose.bones[name].rotation_euler.z, 7) for name in BONE_NAMES],
                             "offset": [round(root.location.x / SCALE, 4), round(-root.location.y / SCALE, 4)]})
        clip["keys"] = exported
    armature.animation_data.action = actions["idle"]
    armature["master"] = "res://assets/nightmarket/masters/" + kind + ".png"
    armature["style_reference"] = "open-battle-v4 / slot-machine-v1"
    armature["runtime_anchor"] = list(ANCHOR)
    return armature, {
        "anchor": list(ANCHOR), "canvas": [CANVAS, CANVAS], "bones": bones,
        "vertices": [[x - ANCHOR[0], y - ANCHOR[1]] for x, y in points],
        "uvs": [[x, y] for x, y in points], "triangles": [list(face) for face in faces],
        "weights": weight_arrays, "clips": clips,
    }, actions


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.fps = FPS
scene.render.resolution_x = 1920
scene.render.resolution_y = 1440
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("NightmarketReviewWorld")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.025, 0.022, 0.035, 1.0)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
actors, built = {}, []
for index, kind in enumerate(ANATOMY):
    armature, rig, actions = build_actor(kind, index % 4, index // 4)
    actors[kind] = rig
    built.append((armature, actions))
camera_data = bpy.data.cameras.new("CastReviewCamera")
camera = bpy.data.objects.new("CastReviewCamera", camera_data)
bpy.context.collection.objects.link(camera)
camera.location = (4.95, -2.22, 20)
camera.rotation_euler = (0, 0, 0)
camera_data.type = "ORTHO"
camera_data.ortho_scale = 13.8
scene.camera = camera
scene.frame_set(1)
(SOURCE / "blender").mkdir(exist_ok=True)
blend_path = SOURCE / "blender/nightmarket-cast.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
(RUNTIME / "rigs.json").write_text(json.dumps({"version": 1, "source": str(blend_path.relative_to(ROOT)), "actors": actors}, separators=(",", ":")), encoding="utf-8")
review = SOURCE / "review"
review.mkdir(exist_ok=True)
for pose_name, frame in [("idle", 1), ("run", 1), ("attack", 11), ("hurt", 1), ("death", 13)]:
    for armature, actions in built:
        armature.animation_data.action = actions[pose_name]
    scene.frame_set(frame)
    scene.render.filepath = str(review / ("blender-" + pose_name + ".png"))
    bpy.ops.render.render(write_still=True)
result = {"blend": str(blend_path), "rigs": str(RUNTIME / "rigs.json"), "actors": len(actors),
          "bones_per_actor": 7, "clips_per_actor": 5,
          "vertices": sum(len(rig["vertices"]) for rig in actors.values()),
          "triangles": sum(len(rig["triangles"]) for rig in actors.values())}
print(json.dumps(result))
