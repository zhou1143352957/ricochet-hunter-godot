"""Export one selected model root with the shared production glTF contract."""

import json
import struct

import bpy


def descendants(node):
    values = [node]
    for child in node.children:
        values.extend(descendants(child))
    return values



def export_model(root, path, animated):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in descendants(root):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True,
                              export_yup=True, export_apply=True, export_animations=animated,
                              export_animation_mode='NLA_TRACKS', export_force_sampling=True,
                              export_frame_range=False, export_materials="EXPORT", export_extras=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    payload = path.read_bytes()
    json_length, chunk_type = struct.unpack_from("<II", payload, 12)
    assert chunk_type == 0x4E4F534A
    document = json.loads(payload[20:20 + json_length])
    if animated:
        assert {item['name'] for item in document['animations']} == {'idle', 'draw', 'release'}
    prefix = root.name + "_"
    for node in document.get("nodes", []):
        if node.get("name", "").startswith(prefix):
            node["name"] = node["name"].removeprefix(prefix)
    encoded = json.dumps(document, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
    encoded += b" " * ((4 - len(encoded) % 4) % 4)
    binary = payload[20 + json_length:]
    total = 12 + 8 + len(encoded) + len(binary)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, total)
                     + struct.pack("<II", len(encoded), 0x4E4F534A) + encoded + binary)
    return document
