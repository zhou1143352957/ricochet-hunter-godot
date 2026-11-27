"""Prepare the approved night-market paintings as transparent runtime assets."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


PROJECT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).resolve().parent
OUTPUT = PROJECT / "assets/nightmarket"
REVIEW = SOURCE / "review"
KEY = np.array([249.0, 4.0, 250.0], dtype=np.float32)
MASTER_SIZE = (256, 256)
ANCHOR = (128, 232)
MACHINE_SIZE = (480, 320)
REELS = ((96, 150, 71, 76), (179, 150, 71, 76), (262, 150, 71, 76))
LEVER = (415, 133, 50, 144)
LEDGER = (104, 268, 218, 25)
APPROVED_MACHINE = PROJECT / "art/direction/slot-redesign-20261127/concepts/slot-machine-v1.png"

# Source ownership and sole contacts are measured from the accepted cast plate.
ACTORS = {
    "guard": ((0, 0, 362, 367), (165, 359), 100),
    "spear": ((355, 0, 724, 367), (521, 359), 102),
    "gunner": ((724, 0, 1086, 367), (878, 358), 100),
    "fox": ((1086, 0, 1448, 367), (1270, 357), 100),
    "bomber": ((0, 367, 362, 710), (170, 696), 98),
    "raider": ((362, 367, 724, 710), (509, 695), 113),
    "imp": ((724, 367, 1086, 710), (868, 693), 77),
    "brute": ((1086, 367, 1448, 710), (1215, 696), 140),
    "shaman": ((0, 710, 362, 1086), (190, 1071), 103),
    "bulwark": ((362, 710, 724, 1086), (505, 1061), 106),
    "sapper": ((724, 710, 1048, 1086), (856, 1062), 106),
    "boss": ((1048, 710, 1448, 1086), (1222, 1075), 156),
}


def key_rgba(image: Image.Image) -> Image.Image:
    """Remove the painted magenta field, reconstructing the antialiased rim."""
    colors = np.asarray(image.convert("RGB"), dtype=np.float32)
    distance = np.linalg.norm(colors - KEY, axis=2)
    solid = distance >= 160.0
    rim = (distance > 45.0) & ~solid
    nearest = np.zeros_like(colors)
    unresolved = rim.copy()
    offsets = sorted(
        [(x, y) for y in range(-8, 9) for x in range(-8, 9)],
        key=lambda p: p[0] * p[0] + p[1] * p[1],
    )
    height, width = distance.shape
    for dx, dy in offsets:
        if not unresolved.any():
            break
        x0, x1 = max(0, -dx), min(width, width - dx)
        y0, y1 = max(0, -dy), min(height, height - dy)
        target = unresolved[y0:y1, x0:x1]
        available = solid[y0 + dy : y1 + dy, x0 + dx : x1 + dx]
        selected = target & available
        neighbor = colors[y0 + dy : y1 + dy, x0 + dx : x1 + dx]
        nearest[y0:y1, x0:x1][selected] = neighbor[selected]
        target[selected] = False

    alpha = solid.astype(np.float32)
    resolved = rim & ~unresolved
    foreground_delta = nearest[resolved] - KEY
    source_delta = colors[resolved] - KEY
    alpha[resolved] = np.clip(
        np.sum(source_delta * foreground_delta, axis=1)
        / np.sum(foreground_delta * foreground_delta, axis=1),
        0.0,
        1.0,
    )
    visible = alpha > 0.0
    restored = np.zeros_like(colors)
    restored[visible] = np.clip(
        (colors[visible] - (1.0 - alpha[visible, None]) * KEY)
        / alpha[visible, None],
        0.0,
        255.0,
    )
    residue = resolved & (restored[:, :, 0] > 185) & (restored[:, :, 2] > 185) & (restored[:, :, 1] < 85)
    restored[residue] = nearest[residue]
    rgba = np.concatenate((restored, alpha[:, :, None] * 255.0), axis=2)
    return Image.fromarray(np.rint(rgba).astype(np.uint8), "RGBA")


def resize_rgba(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    return image.convert("RGBa").resize(size, Image.Resampling.BOX).convert("RGBA")


def register_actor(tile: Image.Image, contact: tuple[int, int]) -> tuple[Image.Image, dict]:
    bounds = tile.getbbox()
    if bounds is None:
        raise ValueError("The accepted actor crop has no foreground")
    left, top, right, bottom = bounds
    contact_x, contact_y = contact
    scale = min(
        216.0 / (contact_y - top),
        116.0 / (contact_x - left),
        116.0 / (right - contact_x),
    )
    cropped = tile.crop(bounds)
    size = (round(cropped.width * scale), round(cropped.height * scale))
    scaled = resize_rgba(cropped, size)
    origin = (
        round(ANCHOR[0] - (contact_x - left) * scale),
        round(ANCHOR[1] - (contact_y - top) * scale),
    )
    canvas = Image.new("RGBA", MASTER_SIZE)
    canvas.alpha_composite(scaled, origin)
    return canvas, {"source_bounds": list(bounds), "source_contact": list(contact), "scale": scale}


def review_cast(masters: dict[str, Image.Image]) -> None:
    font = ImageFont.load_default()
    sheet = Image.new("RGB", (1024, 840), "#27212e")
    edges = Image.new("RGB", (1536, 560), "#27212e")
    draw = ImageDraw.Draw(sheet)
    for index, (kind, master) in enumerate(masters.items()):
        x, y = (index % 4) * 256, (index // 4) * 280
        sheet.paste(master, (x, y), master)
        draw.text((x + 12, y + 257), kind, fill="#f1dfb7", font=font)
        ex, ey = (index % 6) * 256, (index // 6) * 280
        background = Image.new("RGBA", MASTER_SIZE, "#f1dfb7" if index % 2 == 0 else "#231c29")
        background.alpha_composite(master)
        edges.paste(background.convert("RGB"), (ex, ey))
    sheet.save(REVIEW / "cast-contact.png")
    edges.save(REVIEW / "cast-alpha-light-dark.png")


def prepare_actors() -> dict:
    raw = Image.open(SOURCE / "raw/cast-v1.png")
    metadata = {}
    masters = {}
    for kind, (crop, source_contact, display_height) in ACTORS.items():
        tile = key_rgba(raw.crop(crop))
        contact = (source_contact[0] - crop[0], source_contact[1] - crop[1])
        master, registration = register_actor(tile, contact)
        master.save(OUTPUT / "masters" / f"{kind}.png")
        masters[kind] = master
        metadata[kind] = {
            "path": f"res://assets/nightmarket/masters/{kind}.png",
            "size": list(MASTER_SIZE),
            "anchor": list(ANCHOR),
            "display_height": display_height,
            "visible_bounds": list(master.getbbox()),
            "source_crop": list(crop),
            **registration,
        }
    review_cast(masters)
    (SOURCE / "actors.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return metadata


def prepare_background() -> None:
    image = Image.open(SOURCE / "raw/plaza-v1.png").convert("RGB")
    image.resize((1600, 900), Image.Resampling.LANCZOS).save(OUTPUT / "plaza.png")


def polygon_mask(size: tuple[int, int], points: list[tuple[int, int]]) -> Image.Image:
    mask = Image.new("L", (size[0] * 3, size[1] * 3))
    ImageDraw.Draw(mask).polygon([(x * 3, y * 3) for x, y in points], fill=255)
    return mask.resize(size, Image.Resampling.LANCZOS)


def cut_polygon(image: Image.Image, points: list[tuple[int, int]]) -> Image.Image:
    layer = image.convert("RGBA")
    layer.putalpha(polygon_mask(image.size, points))
    return layer.crop(layer.getbbox())


def prepare_machine() -> dict:
    source = Image.open(APPROVED_MACHINE)
    canvas = Image.new("RGBA", MACHINE_SIZE)
    body_points = [
        (84, 247), (600, 247), (605, 360), (622, 370), (627, 412),
        (617, 451), (615, 577), (621, 620), (630, 651), (635, 692),
        (559, 692), (550, 684), (132, 684), (109, 693), (47, 693),
        (50, 675), (65, 652), (70, 625), (80, 609), (87, 604),
        (77, 595), (75, 579), (84, 537), (75, 500), (77, 453),
        (72, 401), (74, 356),
    ]
    body = source.convert("RGBA")
    body.putalpha(polygon_mask(source.size, body_points))
    canvas.alpha_composite(resize_rgba(body.crop((40, 247, 638, 694)), (378, 175)), (23, 144))

    head_points = [
        (146, 87), (154, 40), (165, 39), (219, 59), (241, 55),
        (249, 45), (296, 44), (310, 26), (339, 10), (366, 13),
        (387, 30), (408, 39), (434, 50), (472, 58), (507, 42),
        (524, 39), (529, 87), (534, 108), (514, 140), (526, 155),
        (538, 182), (517, 203), (487, 212), (461, 219), (437, 220),
        (420, 208), (405, 221), (379, 235), (360, 239), (337, 237),
        (314, 222), (291, 208), (274, 218), (244, 221), (217, 216),
        (198, 204), (185, 187), (169, 183), (147, 170), (147, 151),
        (154, 132), (145, 105),
    ]
    head = cut_polygon(source, head_points)
    canvas.alpha_composite(resize_rgba(head, (260, round(head.height * 260 / head.width))), (81, 0))
    left_points = [
        (41, 204), (54, 191), (43, 168), (59, 155), (65, 132),
        (75, 123), (94, 131), (110, 115), (133, 110), (144, 96),
        (151, 119), (170, 133), (196, 122), (216, 152), (212, 183),
        (223, 208), (214, 229), (193, 238), (176, 244), (155, 256),
        (133, 261), (115, 265), (98, 278), (82, 269), (72, 254),
        (51, 249), (36, 232),
    ]
    right_points = [
        (443, 145), (456, 126), (481, 139), (513, 117), (526, 111),
        (539, 117), (552, 111), (568, 128), (580, 125), (592, 137),
        (588, 157), (601, 176), (599, 208), (590, 225), (601, 243),
        (592, 264), (570, 273), (552, 267), (532, 270), (512, 259),
        (495, 256), (480, 244), (457, 237), (445, 215), (459, 197),
        (447, 181),
    ]
    canvas.alpha_composite(resize_rgba(cut_polygon(source, left_points), (111, 108)), (9, 61))
    canvas.alpha_composite(resize_rgba(cut_polygon(source, right_points), (107, 108)), (309, 61))
    charm_points = [
        (58, 212), (72, 220), (80, 244), (78, 281), (70, 303),
        (81, 326), (77, 350), (83, 383), (87, 426), (81, 440),
        (68, 437), (52, 449), (27, 447), (31, 427), (44, 396),
        (50, 365), (44, 338), (50, 317), (47, 294), (39, 274),
        (38, 251), (50, 236),
    ]
    charm = cut_polygon(source, charm_points)
    canvas.alpha_composite(resize_rgba(charm, (38, 143)), (0, 116))
    lever_points = [
        (652, 176), (672, 177), (687, 190), (695, 218), (693, 263),
        (684, 309), (672, 320), (661, 381), (651, 417), (633, 432),
        (617, 429), (611, 416), (616, 398), (638, 385), (646, 321),
        (638, 312), (631, 277), (626, 233), (629, 208), (637, 188),
    ]
    lever = cut_polygon(source, lever_points)
    canvas.alpha_composite(resize_rgba(lever, (47, 144)), (415, 133))
    hub_points = [
        (612, 354), (630, 363), (645, 384), (657, 394), (660, 413),
        (649, 432), (626, 444), (611, 440), (601, 425), (599, 390),
    ]
    canvas.alpha_composite(resize_rgba(cut_polygon(source, hub_points), (58, 54)), (378, 232))
    rgba = np.asarray(canvas).copy()
    for x, y, width, height in REELS:
        rgba[y : y + height, x : x + width] = 0
    rgba[rgba[:, :, 3] == 0, :3] = 0
    canvas = Image.fromarray(rgba, "RGBA")
    canvas.save(OUTPUT / "machine_frame.png")
    preview = Image.new("RGBA", MACHINE_SIZE, "#231c29")
    for index, (x, y, width, height) in enumerate(REELS):
        slot = Image.new("RGBA", (width, height), "#f1dfb7")
        master = Image.open(OUTPUT / "masters" / f"{['guard', 'gunner', 'fox'][index]}.png")
        visible = master.crop(master.getbbox())
        ratio = min((width - 8) / visible.width, (height - 4) / visible.height)
        icon = resize_rgba(visible, (round(visible.width * ratio), round(visible.height * ratio)))
        slot.alpha_composite(icon, ((width - icon.width) // 2, (height - icon.height) // 2))
        preview.alpha_composite(slot, (x, y))
    preview.alpha_composite(canvas)
    preview.convert("RGB").save(REVIEW / "machine-composite.png")
    return {"path": "res://assets/nightmarket/machine_frame.png", "size": list(MACHINE_SIZE),
            "reels": [list(rect) for rect in REELS], "lever": list(LEVER), "ledger": list(LEDGER)}


def prepare_card_frame() -> dict:
    source = Image.open(APPROVED_MACHINE)
    points = [
        (60, 749), (226, 739), (237, 744), (240, 756), (234, 767),
        (245, 784), (249, 803), (251, 845), (259, 884), (258, 900),
        (249, 917), (245, 942), (222, 953), (211, 968), (185, 967),
        (131, 966), (102, 962), (69, 964), (58, 953), (56, 925),
        (42, 916), (43, 897), (54, 878), (52, 849), (58, 836),
        (62, 802), (53, 790), (48, 778), (48, 758),
    ]
    layer = source.convert("RGBA")
    layer.putalpha(polygon_mask(source.size, points))
    paper_strip = source.crop((179, 296, 235, 305)).resize((147, 20), Image.Resampling.LANCZOS)
    blank_paper = Image.new("RGB", (147, 177))
    for index, y in enumerate(range(0, 177, 20)):
        strip = paper_strip if index % 2 == 0 else paper_strip.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        blank_paper.paste(strip, (0, y))
    paper_layer = Image.new("RGBA", source.size)
    paper_layer.paste(blank_paper, (73, 768))
    paper_mask = polygon_mask(source.size, [(78, 769), (218, 767), (213, 942), (77, 942)])
    layer.paste(paper_layer, (0, 0), paper_mask)
    frame = resize_rgba(layer.crop((38, 735, 264, 971)), (160, 190))
    frame.save(OUTPUT / "card_frame.png")
    return {"path": "res://assets/nightmarket/card_frame.png", "size": [160, 190]}


def prepare_portraits() -> dict:
    portraits = {}
    for kind in ("guard", "spear", "gunner", "fox", "bomber"):
        master = Image.open(OUTPUT / "masters" / f"{kind}.png")
        bounds = master.getbbox()
        left, top, right, bottom = bounds
        portrait = master.crop((max(0, left - 3), max(0, top - 3), min(256, right + 3), min(256, top + round((bottom - top) * 0.71))))
        scale = min(144 / portrait.width, 148 / portrait.height)
        portrait = resize_rgba(portrait, (round(portrait.width * scale), round(portrait.height * scale)))
        icon = Image.new("RGBA", (160, 160))
        icon.alpha_composite(portrait, ((160 - portrait.width) // 2, (160 - portrait.height) // 2))
        icon.save(OUTPUT / "portraits" / f"{kind}.png")
        portraits[kind] = f"res://assets/nightmarket/portraits/{kind}.png"
    return portraits


def prepare_skill_portraits() -> tuple[dict, dict]:
    source = Image.open(SOURCE / "raw/skills-v1.png")
    kinds = ("ice", "lightning", "blast", "heal", "barrier", "repel")
    portraits = {}
    crops = {}
    contact = Image.new("RGB", (960, 210), "#231c29")
    draw = ImageDraw.Draw(contact)
    for index, kind in enumerate(kinds):
        col, row = index % 3, index // 3
        crop = (col * 1280, row * 1080, (col + 1) * 1280, (row + 1) * 1080)
        keyed = key_rgba(source.crop(crop))
        visible = keyed.crop(keyed.getbbox())
        scale = min(148 / visible.width, 148 / visible.height)
        icon = resize_rgba(visible, (round(visible.width * scale), round(visible.height * scale)))
        canvas = Image.new("RGBA", (160, 160))
        canvas.alpha_composite(icon, ((160 - icon.width) // 2, (160 - icon.height) // 2))
        canvas.save(OUTPUT / "portraits" / f"{kind}.png")
        portraits[kind] = f"res://assets/nightmarket/portraits/{kind}.png"
        crops[kind] = list(crop)
        contact.paste(canvas, (index * 160, 5), canvas)
        draw.text((index * 160 + 12, 174), kind, fill="#f1dfb7")
    contact.save(REVIEW / "skill-contact.png")
    return portraits, crops


def publish_manifest(actors: dict, machine: dict, frame: dict, portraits: dict, skill_crops: dict) -> None:
    manifest = {
        "background": {"path": "res://assets/nightmarket/plaza.png", "size": [1600, 900]},
        "machine": machine,
        "card_frame": frame,
        "portraits": portraits,
        "actors": {
            kind: {key: actor[key] for key in ("path", "size", "anchor", "display_height")}
            for kind, actor in actors.items()
        },
        "palette": {"ink": "231c29", "lacquer": "783427", "gold": "c49753", "paper": "f1dfb7", "jade": "7fc6a0"},
    }
    (OUTPUT / "art.json").write_text(json.dumps(manifest, indent=2) + "\n")
    provenance = {
        "generation_records": "generation.json",
        "reference_input": "The configured image tool accepts text prompts only; approved pictures were viewed by the artist but were not attached to generation calls.",
        "background": {"source": "raw/plaza-v1.png", "operation": "LANCZOS resize to the 1600x900 design canvas"},
        "actors": {"source": "raw/cast-v1.png", "operation": "Measured ownership crops, magenta matte reconstruction, premultiplied resizing and sole registration", "registration": "actors.json"},
        "machine": {"art_source": "existing", "source": str(APPROVED_MACHINE.relative_to(PROJECT)),
                    "operation": "Manual silhouette alpha; preserved-aspect beast head and ornamental layers; compact body remap; original bronze lever; zero-alpha reel interiors"},
        "card_frame": {"art_source": "existing", "source": str(APPROVED_MACHINE.relative_to(PROJECT)),
                       "operation": "Original parchment scroll outline and tassels with a mirrored clean-paper strip from the same machine",
                       "paper_source_crop": [179, 296, 235, 305]},
        "fighter_portraits": {"art_source": "existing", "source": "assets/nightmarket/masters", "operation": "Upper-body crops of the same accepted cast"},
        "skill_portraits": {"art_source": "api", "source": "raw/skills-v1.png", "operation": "Measured six-cell ownership crops, reconstructed matte and premultiplied resize", "crops": skill_crops},
    }
    (SOURCE / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")


def main() -> None:
    for folder in (OUTPUT, OUTPUT / "masters", OUTPUT / "portraits", REVIEW):
        folder.mkdir(parents=True, exist_ok=True)
    prepare_background()
    actors = prepare_actors()
    machine = prepare_machine()
    frame = prepare_card_frame()
    portraits = prepare_portraits()
    skills, skill_crops = prepare_skill_portraits()
    portraits.update(skills)
    publish_manifest(actors, machine, frame, portraits, skill_crops)
    print(json.dumps({"background": "assets/nightmarket/plaza.png", "actors": list(actors), "machine": machine}))


if __name__ == "__main__":
    main()
