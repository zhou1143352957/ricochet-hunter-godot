"""Render authored layers and measure the full wind-motion footprint."""

import ast
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops
import resvg_py


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "art/source/storybook"
PREVIEWS = ROOT / "art/previews"
SCALE = 3
CANVAS = (480 * SCALE, 800 * SCALE)
BATTLE = (36 * SCALE, 156 * SCALE, 444 * SCALE, 624 * SCALE)
HERO = (190 * SCALE, 628 * SCALE, 290 * SCALE, 735 * SCALE)


def render(name):
    source = SOURCE / f"{name}.svg"
    ET.parse(source)
    png = resvg_py.svg_to_bytes(svg_path=str(source), zoom=SCALE,
                               skip_system_fonts=True)
    image = Image.open(io.BytesIO(png)).convert("RGBA")
    image.save(PREVIEWS / f"{name}-source-preview.png")
    return image


def placed(image, placement, pivot, angle):
    cosine, sine = math.cos(angle), math.sin(angle)
    scale = placement["scale"]
    x, y = placement["position"]
    inverse = (
        cosine / scale, sine / scale,
        SCALE * (pivot[0] - (cosine * x + sine * y) / scale),
        -sine / scale, cosine / scale,
        SCALE * (pivot[1] - (-sine * x + cosine * y) / scale),
    )
    return image.transform(CANVAS, Image.Transform.AFFINE, inverse,
                           Image.Resampling.BICUBIC, fillcolor=0)


def expanded_alpha(image):
    alpha = image.getchannel("A")
    # Expand in the author canvas before placement scale and rotation, matching
    # the runtime's maximum horizontal and vertical sampling displacement.
    for axis, maximum in ((0, math.ceil(3.7 * SCALE)),
                          (1, math.ceil(0.42 * SCALE))):
        original = alpha
        for offset in range(-maximum, maximum + 1):
            inverse = ((1, 0, -offset, 0, 1, 0) if axis == 0 else
                       (1, 0, 0, 0, 1, -offset))
            shifted = original.transform(original.size, Image.Transform.AFFINE,
                                         inverse, fillcolor=0)
            alpha = ImageChops.lighter(alpha, shifted)
    return alpha


def area(alpha):
    return round(sum(count for value, count in enumerate(alpha.histogram())
                     if value > 8) / (SCALE * SCALE), 2)


def check_clear(alpha, rectangle, name):
    occupied = area(alpha.crop(rectangle))
    assert occupied == 0, f"{name} intrudes by {occupied} logical pixels"


def logical_bbox(alpha):
    return [round(value / SCALE, 3) for value in alpha.getbbox()]


def build_review():
    ast.parse((SOURCE / "paint_arena.py").read_text(encoding="utf-8"))
    config = json.loads((SOURCE / "environment_layers.json").read_text())
    layers = {name: render(name) for name in ("arena", "river", "bridge", "canopy")}
    foliage = {name: render(name) for name in config["foliage_assets"]}
    assert all(image.size == CANVAS for image in layers.values())
    for name in ("river", "canopy"):
        check_clear(layers[name].getchannel("A"), BATTLE, name)

    still = layers["arena"].copy()
    still.alpha_composite(layers["river"])
    still.alpha_composite(layers["bridge"])
    still.alpha_composite(layers["canopy"])
    motion_rows = []
    occlusion = ImageChops.lighter(layers["bridge"].getchannel("A"),
                                  layers["canopy"].getchannel("A"))
    for index, placement in enumerate(config["foliage"]):
        spec = config["foliage_assets"][placement["kind"]]
        image = foliage[placement["kind"]]
        assert list(image.size) == [side * SCALE for side in spec["canvas"]]
        footprint = Image.new("L", CANVAS)
        padded_alpha = expanded_alpha(image)
        for step in range(33):
            angle = placement["rotation"] + placement["sway"] * (step / 16 - 1)
            moved = placed(padded_alpha, placement, spec["pivot"], angle)
            footprint = ImageChops.lighter(footprint, moved)
        check_clear(footprint, BATTLE, f"foliage {index} battle")
        check_clear(footprint, HERO, f"foliage {index} hero")
        tile = placed(image, placement, spec["pivot"], placement["rotation"])
        still.alpha_composite(tile)
        occlusion = ImageChops.lighter(occlusion, tile.getchannel("A"))
        motion_rows.append({"index": index, "kind": placement["kind"],
                            "full_motion_bbox": logical_bbox(footprint)})

    still.save(PREVIEWS / "river-forest-source-composite.png")
    still.resize((480, 800), Image.Resampling.LANCZOS).save(
        PREVIEWS / "river-forest-native-scale.png")
    visible_water = ImageChops.subtract(layers["river"].getchannel("A"), occlusion)
    check_clear(visible_water, BATTLE, "visible water")
    feet = (240 * SCALE, round(714.3 * SCALE))
    assert layers["bridge"].getchannel("A").getpixel(feet) == 255

    manifest = json.loads((ROOT / "assets/illustration/manifest.json").read_text())
    spec = manifest["characters"]["hunter"]
    path = ROOT / spec["frames"]["idle"].removeprefix("res://")
    hero = Image.open(path).convert("RGBA")
    preview = still.copy()
    hero_placement = {"position": [240, 678], "scale": spec["display_scale"]}
    preview.alpha_composite(placed(hero, hero_placement, spec["pivot"], 0))
    preview.save(PREVIEWS / "river-forest-with-hero.png")
    level = json.loads((ROOT / "assets/levels.json").read_text())[0]
    for enemy in level["enemies"]:
        spec = manifest["characters"][enemy["kind"]]
        path = ROOT / spec["frames"]["idle"].removeprefix("res://")
        image = Image.open(path).convert("RGBA")
        placement = {"position": [enemy["x"], enemy["y"]],
                     "scale": enemy["radius"] * 2.65 / spec["canvas"][0]}
        preview.alpha_composite(placed(image, placement, spec["pivot"], 0))
    preview.resize((480, 800), Image.Resampling.LANCZOS).save(
        PREVIEWS / "river-forest-first-enemies.png")

    report = {
        "status": "pass", "source": "authored SVG curves", "raster_scale": SCALE,
        "river_centerline_points": len(config["river"]["centerline"]),
        "river_alpha_area_logical_pixels": area(layers["river"].getchannel("A")),
        "visible_water_area_logical_pixels": area(visible_water),
        "visible_lower_water_area_logical_pixels": area(visible_water.crop(
            (0, 640 * SCALE, 480 * SCALE, 744 * SCALE))),
        "battle_water_or_canopy_overlap": 0,
        "battle_or_hero_foliage_overlap_at_max_motion": 0,
        "shader_author_displacement_maximum": [3.7, 0.42],
        "hero_feet_on_bridge": True, "motion_placements": motion_rows,
    }
    (PREVIEWS / "river-forest-source-qa.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items()
                      if key != "motion_placements"}, indent=2))


if __name__ == "__main__":
    build_review()
