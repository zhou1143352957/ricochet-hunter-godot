"""Render the authored paving and moss without saving camera changes."""

import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])


def closeup_focus():
    paving = bpy.data.objects["FlagstonePaving"]
    return Vector(paving["review_focus_position"]), paving["review_focus_cell"]


def frame_camera(camera, target, elevation, yaw, width):
    distance = 20.0
    camera.location = target + Vector(
        (
            distance * math.cos(elevation) * math.sin(yaw),
            -distance * math.cos(elevation) * math.cos(yaw),
            distance * math.sin(elevation),
        )
    )
    camera.rotation_euler = (
        (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    camera.data.ortho_scale = width


def render_view(scene, camera, destination):
    scene.render.filepath = str(destination)
    bpy.ops.render.render(write_still=True)
    return {
        "image": str(destination),
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "camera_position": list(camera.location),
        "camera_euler_radians": list(camera.rotation_euler),
        "horizontal_ortho_scale_metres": camera.data.ortho_scale,
    }


def main():
    args = parse_args()
    source = args.scene.resolve(strict=True)
    output = args.output_dir.resolve()
    output.mkdir(exist_ok=True)
    version = source.stem.removeprefix("plaza-structure-")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    camera = scene.camera
    original_camera = (
        camera.location.copy(),
        camera.rotation_euler.copy(),
        camera.data.ortho_scale,
    )
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    views = [render_view(scene, camera, output / f"plaza-structure-{version}.png")]
    target, cell_index = closeup_focus()
    frame_camera(camera, target, math.radians(55.0), 0.0, 2.9)
    views.append(
        render_view(scene, camera, output / f"stone-moss-closeup-{version}.png")
    )
    frame_camera(camera, target, math.radians(35.0), math.radians(25.0), 2.9)
    views.append(
        render_view(scene, camera, output / f"stone-moss-oblique-{version}.png")
    )
    camera.location, camera.rotation_euler, camera.data.ortho_scale = original_camera
    report = {
        "source_scene": str(source),
        "author_scene_saved": False,
        "runtime_integrated": False,
        "engine": "CYCLES",
        "samples": scene.cycles.samples,
        "world": scene.world.name,
        "lights": [obj.name for obj in scene.objects if obj.type == "LIGHT"],
        "view_transform": scene.view_settings.view_transform,
        "exposure": scene.view_settings.exposure,
        "focus_position": list(target),
        "focus_weathered_stone_index": cell_index,
        "views": views,
    }
    (output / f"plaza-render-{version}-qa.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print("PLAZA_REVIEW_RESULT " + json.dumps(report))


if __name__ == "__main__":
    main()
