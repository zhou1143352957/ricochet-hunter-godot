"""Render four consistent views from the oak in forest-study.blend."""

import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


OUTPUT = Path(__file__).resolve().parent
VIEW_SIZE = 512
SOURCE_COLLECTION = "GrandOakLeft"
VIEWS = (
    ("front", (0.0, -1.0), 10.0),
    ("side", (1.0, 0.0), 10.0),
    ("back", (0.0, 1.0), 10.0),
    ("three-quarter", (1.0, -1.0), 20.0),
)


def linear_color(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(channel / 12.92 if channel <= 0.04045 else
                 ((channel + 0.055) / 1.055) ** 2.4 for channel in channels) + (1.0,)


def isolate_oak(scene):
    oak = bpy.data.collections[SOURCE_COLLECTION]
    model_objects = list(oak.all_objects)
    keep = set(model_objects)
    for obj in list(bpy.data.objects):
        if obj not in keep and obj.type != "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)
    for collection in list(bpy.data.collections):
        if collection != oak:
            bpy.data.collections.remove(collection)
    scene.camera = None
    return oak, model_objects


def model_geometry(objects):
    dependency_graph = bpy.context.evaluated_depsgraph_get()
    points = []
    triangles = 0
    for obj in objects:
        evaluated = obj.evaluated_get(dependency_graph)
        mesh = evaluated.to_mesh()
        points.extend(obj.matrix_world @ vertex.co for vertex in mesh.vertices)
        mesh.calc_loop_triangles()
        triangles += len(mesh.loop_triangles)
        evaluated.to_mesh_clear()
    minimum = Vector([min(point[axis] for point in points) for axis in range(3)])
    maximum = Vector([max(point[axis] for point in points) for axis in range(3)])
    corners = [Vector((x, y, z)) for x in (minimum.x, maximum.x)
               for y in (minimum.y, maximum.y) for z in (minimum.z, maximum.z)]
    return minimum, maximum, corners, triangles


def studio_floor(center, minimum):
    bpy.ops.mesh.primitive_plane_add(size=200, location=(center.x, center.y, minimum.z - 0.008))
    floor = bpy.context.object
    floor.name = "WarmPaperStudioFloor"
    material = bpy.data.materials.new("WarmPaperStudioPigment")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.inputs["Color"].default_value = linear_color("#ebe8d7")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = linear_color("#ebe8d7")
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.48
    links.new(diffuse.outputs[0], mix.inputs[1])
    links.new(emission.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs[0])
    floor.data.materials.append(material)


def make_camera(scene, name, direction, elevation, center):
    horizontal = Vector((direction[0], direction[1], 0)).normalized()
    angle = math.radians(elevation)
    vector = horizontal * math.cos(angle) + Vector((0, 0, math.sin(angle)))
    data = bpy.data.cameras.new("Oak_" + name)
    camera = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(camera)
    camera.location = center + vector * 25.0
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    data.type = "ORTHO"
    data.clip_end = 250
    return camera


def framing_span(camera, corners):
    rotation = camera.rotation_euler.to_quaternion()
    right = rotation @ Vector((1, 0, 0))
    up = rotation @ Vector((0, 1, 0))
    xs = [point.dot(right) for point in corners]
    ys = [point.dot(up) for point in corners]
    return max(max(xs) - min(xs), max(ys) - min(ys))


def render():
    source = bpy.data.filepath
    scene = bpy.context.scene
    oak, objects = isolate_oak(scene)
    bpy.context.view_layer.update()
    minimum, maximum, corners, triangles = model_geometry(objects)
    center = (minimum + maximum) * 0.5
    studio_floor(center, minimum)
    fill = bpy.data.objects["CoolSoftSkyFill"]
    fill.location = center + Vector((5, -8, 12))
    fill.rotation_euler = (center - fill.location).to_track_quat("-Z", "Y").to_euler()
    scene.world.node_tree.nodes["VisiblePaperSky"].inputs["Color"].default_value = linear_color("#ebe8d7")
    lines = scene.view_layers[0].freestyle_settings.linesets[0]
    lines.collection = oak
    lines.linestyle.thickness = 0.8
    scene.render.resolution_x = VIEW_SIZE
    scene.render.resolution_y = VIEW_SIZE
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.cycles.samples = 32
    cameras = [(name, direction, elevation,
                make_camera(scene, name, direction, elevation, center))
               for name, direction, elevation in VIEWS]
    scale = max(framing_span(camera, corners) for _, _, _, camera in cameras) * 1.18
    view_directory = OUTPUT / "tree-views"
    view_directory.mkdir(exist_ok=True)
    views = []
    for name, direction, elevation, camera in cameras:
        camera.data.ortho_scale = scale
        scene.camera = camera
        path = view_directory / ("oak-" + name + ".png")
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        views.append({
            "view": name,
            "image": str(path),
            "resolution": [VIEW_SIZE, VIEW_SIZE],
            "camera": camera.name,
            "position": list(camera.location),
            "target": list(center),
            "elevation_degrees": elevation,
            "horizontal_direction": list(direction),
            "projection": "ORTHO",
            "ortho_scale": scale,
        })
    scene.camera = cameras[-1][3]
    blend = OUTPUT / "tree-turnaround.blend"
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    report = {
        "status": "research-sample-needs-art-review",
        "source_blend": source,
        "source_collection": SOURCE_COLLECTION,
        "model_objects": len(objects),
        "model_object_names": sorted(obj.name for obj in objects),
        "evaluated_model_triangles": triangles,
        "model_bounds": {"min": list(minimum), "max": list(maximum)},
        "studio_floor_z": minimum.z - 0.008,
        "bounds_method": "Exact evaluated mesh vertices, including converted curves; curve control-point bounding boxes are not used for ground contact.",
        "method": "Orbit four orthographic cameras around one unchanged model; no geometry is regenerated between views.",
        "axis_convention": "Front is -Y, side is +X, back is +Y; front/side/back use a 10 degree elevated model-study camera.",
        "visual_reference": str(OUTPUT / "references/riverbank-oak-turnaround.png"),
        "image_model": "gpt-image-2.5-flare",
        "reference_limit": "Generated images are similar frontal views, not consistent engineering turnarounds. Only their crown, bark and root styling informed this model.",
        "material_source": "Blender geometry and pigment shader nodes; no image textures.",
        "blender_version": bpy.app.version_string,
        "engine": scene.render.engine,
        "samples": scene.cycles.samples,
        "blend": str(blend),
        "views": views,
    }
    (OUTPUT / "tree-turnaround.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = render()
