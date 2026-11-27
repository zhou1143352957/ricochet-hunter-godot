"""Inspect the actual evaluated Blender meshes across every authored action."""
import json
import math
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "art/source/nightmarket"
rig_file = json.loads((ROOT / "assets/nightmarket/rigs.json").read_text())
report = {"actors": {}, "sampled_poses": 0, "painted_triangle_inversions": 0, "duplicate_uv_vertices": 0}

for kind, rig in rig_file["actors"].items():
    armature = bpy.data.objects[kind + "_Rig"]
    mesh = bpy.data.objects[kind + "_SkinnedPaint"]
    texture = mesh.data.materials[0].node_tree.nodes.get("Image Texture").image
    pixels = list(texture.pixels[:])
    painted_faces = []
    for triangle in rig["triangles"]:
        uvs = [rig["uvs"][index] for index in triangle]
        x = min(255, max(0, round(sum(uv[0] for uv in uvs) / 3)))
        y = min(255, max(0, round(sum(uv[1] for uv in uvs) / 3)))
        painted_faces.append(pixels[((255 - y) * 256 + x) * 4 + 3] > 0.25)
    duplicates = len(rig["vertices"]) - len(set(tuple(uv) for uv in rig["uvs"]))
    report["duplicate_uv_vertices"] += duplicates
    actor_report = {"duplicate_uv_vertices": duplicates, "poses": [], "worst_weight_error": 0.0}
    for index in range(len(rig["vertices"])):
        error = abs(sum(weights[index] for weights in rig["weights"].values()) - 1.0)
        actor_report["worst_weight_error"] = max(actor_report["worst_weight_error"], error)
    for clip_name, clip in rig["clips"].items():
        armature.animation_data.action = bpy.data.actions[kind + "_" + clip_name]
        times = set(key["time"] for key in clip["keys"])
        times.update(min(index / 60, clip["duration"]) for index in range(math.ceil(clip["duration"] * 60) + 1))
        for time in sorted(times):
            frame = 1 + time * 60
            bpy.context.scene.frame_set(math.floor(frame), subframe=frame - math.floor(frame))
            evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
            evaluated_mesh = evaluated.to_mesh()
            inversions = []
            for index, triangle in enumerate(rig["triangles"]):
                if not painted_faces[index]:
                    continue
                a, b, c = [evaluated_mesh.vertices[vertex].co for vertex in triangle]
                if (b - a).cross(c - a).z <= 0.0:
                    uvs = [rig["uvs"][vertex] for vertex in triangle]
                    inversions.append([round(sum(uv[axis] for uv in uvs) / 3, 2) for axis in [0, 1]])
            evaluated.to_mesh_clear()
            actor_report["poses"].append({"clip": clip_name, "time": time, "inversions": inversions})
            report["sampled_poses"] += 1
            report["painted_triangle_inversions"] += len(inversions)
    report["actors"][kind] = actor_report

(SOURCE / "rig_qa.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"actors": len(report["actors"]), "sampled_poses": report["sampled_poses"], "painted_triangle_inversions": report["painted_triangle_inversions"],
                  "duplicate_uv_vertices": report["duplicate_uv_vertices"]}))
for kind, actor in report["actors"].items():
    issues = [pose for pose in actor["poses"] if pose["inversions"]]
    if issues:
        print(kind, json.dumps(issues))
if report["painted_triangle_inversions"] or report["duplicate_uv_vertices"]:
    raise RuntimeError("The painted rig contains folded triangles or disconnected UV vertices.")
