"""Review campaign SVG layers, actor clearance and complete wind envelopes."""

import ast
import io
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageDraw
import resvg_py


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "art/source/storybook"
PREVIEWS = ROOT / "art/previews"
SCALE = 2
CANVAS = (480 * SCALE, 800 * SCALE)
BATTLE = (22 * SCALE, 96 * SCALE, 458 * SCALE, 644 * SCALE)
HERO = (196 * SCALE, 624 * SCALE, 284 * SCALE, 731 * SCALE)
SHADER_DISPLACEMENT = (3.7, 0.42)
MINIMUM_LOWER_WATER_AREA = 24000


def render(name):
    source = SOURCE / f"{name}.svg"
    root = ET.fromstring(source.read_text())
    width, height = int(root.attrib["width"]), int(root.attrib["height"])
    assert root.attrib["viewBox"] == f"0 0 {width} {height}", source
    forbidden = {"text", "image", "feTurbulence", "feDisplacementMap", "foreignObject"}
    tags = {node.tag.rsplit("}", 1)[-1] for node in root.iter()}
    assert not tags.intersection(forbidden), source
    png = resvg_py.svg_to_bytes(
        svg_path=str(source), zoom=SCALE, skip_system_fonts=True
    )
    image = Image.open(io.BytesIO(png)).convert("RGBA")
    assert image.size == (width * SCALE, height * SCALE), source
    return image


def placed(image, placement, pivot, angle):
    cosine, sine = math.cos(angle), math.sin(angle)
    scale = placement["scale"]
    x, y = placement["position"]
    inverse = (
        cosine / scale,
        sine / scale,
        SCALE * (pivot[0] - (cosine * x + sine * y) / scale),
        -sine / scale,
        cosine / scale,
        SCALE * (pivot[1] - (-sine * x + cosine * y) / scale),
    )
    return image.transform(
        CANVAS, Image.Transform.AFFINE, inverse, Image.Resampling.BICUBIC, fillcolor=0
    )


def expanded_alpha(image):
    alpha = image.getchannel("A")
    for axis, maximum in enumerate(SHADER_DISPLACEMENT):
        original = alpha
        extent = math.ceil(maximum * SCALE)
        for offset in range(-extent, extent + 1):
            inverse = (
                (1, 0, -offset, 0, 1, 0) if axis == 0 else (1, 0, 0, 0, 1, -offset)
            )
            shifted = original.transform(
                original.size, Image.Transform.AFFINE, inverse, fillcolor=0
            )
            alpha = ImageChops.lighter(alpha, shifted)
    return alpha


def area(alpha):
    return round(
        sum(count for value, count in enumerate(alpha.histogram()) if value > 8)
        / (SCALE * SCALE),
        2,
    )


def check_clear(alpha, rectangle, name):
    occupied = area(alpha.crop(rectangle))
    maximum = alpha.crop(rectangle).getextrema()[1]
    assert maximum == 0, (
        f"{name} intrudes by {occupied} logical pixels; maximum alpha {maximum}"
    )


def logical_bbox(alpha):
    return [round(value / SCALE, 3) for value in alpha.getbbox()]


def compose(background, foreground, fixed, config, props, foliage, hero):
    result = background.copy()
    result.alpha_composite(fixed["river"])
    for placement in config["props"]:
        if placement["z_index"] < 0:
            spec = props[placement["kind"]][0]
            result.alpha_composite(
                placed(
                    props[placement["kind"]][1],
                    placement,
                    spec["pivot"],
                    placement["rotation"],
                )
            )
    result.alpha_composite(fixed["bridge"])
    result.alpha_composite(foreground)
    for placement, spec, image in foliage:
        if placement["z_index"] < 0 and placement["kind"] in config["foliage_kinds"]:
            result.alpha_composite(
                placed(image, placement, spec["pivot"], placement["rotation"])
            )
    result.alpha_composite(
        placed(hero, {"position": [240, 684], "scale": 0.55}, [80, 108], 0)
    )
    for placement, spec, image in foliage:
        if placement["z_index"] > 0 and placement["kind"] in config["foliage_kinds"]:
            result.alpha_composite(
                placed(image, placement, spec["pivot"], placement["rotation"])
            )
    for placement in config["props"]:
        if placement["z_index"] > 0:
            spec = props[placement["kind"]][0]
            result.alpha_composite(
                placed(
                    props[placement["kind"]][1],
                    placement,
                    spec["pivot"],
                    placement["rotation"],
                )
            )
    return result


def build_review():
    author = ast.parse((SOURCE / "paint_arena.py").read_text(encoding="utf-8"))
    author_functions = {
        node.name for node in author.body if isinstance(node, ast.FunctionDef)
    }
    assert not author_functions.intersection(
        {"courtyard", "stone_frame", "canopy", "foliage_crown_far"}
    )
    config = json.loads((SOURCE / "environment_layers.json").read_text())
    expected = [
        "forest",
        "bamboo",
        "meadow",
        "ruins",
        "autumn",
        "canyon",
        "marsh",
        "cavern",
        "snow",
        "sanctuary",
    ]
    assert list(config["themes"]) == expected
    fixed = {name: render(name) for name in ("river", "bridge")}
    hero = render("hero_idle")
    check_clear(fixed["river"].getchannel("A"), BATTLE, "river")
    assert "crown_far" not in config["foliage_assets"]
    feet = (240 * SCALE, round(720.3 * SCALE))
    assert fixed["bridge"].getchannel("A").getpixel(feet) == 255

    props = {name: (spec, render(name)) for name, spec in config["prop_assets"].items()}
    foliage = []
    motion_rows = []
    for index, placement in enumerate(config["foliage"]):
        spec = config["foliage_assets"][placement["kind"]]
        image = render(placement["kind"])
        assert list(image.size) == [side * SCALE for side in spec["canvas"]]
        footprint = Image.new("L", CANVAS)
        padded_alpha = expanded_alpha(image)
        for step in range(33):
            angle = placement["rotation"] + placement["sway"] * (step / 16 - 1)
            footprint = ImageChops.lighter(
                footprint, placed(padded_alpha, placement, spec["pivot"], angle)
            )
        check_clear(footprint, BATTLE, f"foliage {index} battle")
        check_clear(footprint, HERO, f"foliage {index} hero")
        foliage.append((placement, spec, image))
        motion_rows.append(
            {
                "index": index,
                "kind": placement["kind"],
                "full_motion_bbox": logical_bbox(footprint),
            }
        )

    contact = Image.new("RGB", (1200, 840), "#ede9d5")
    drawing = ImageDraw.Draw(contact)
    theme_rows = []
    source_paths = set()
    water_areas = []
    water_failures = []
    for index, theme in enumerate(expected):
        theme_config = config["themes"][theme]
        background = render(f"arena_{theme}")
        foreground = render(f"foreground_{theme}")
        assert background.size == CANVAS
        assert foreground.size == CANVAS
        assert background.getchannel("A").getextrema() == (255, 255)
        assert (
            theme_config["background"] == f"res://assets/illustration/arena_{theme}.png"
        )
        assert (
            theme_config["foreground"]
            == f"res://assets/illustration/foreground_{theme}.png"
        )
        assert theme_config["background_raster_scale"] == 2
        assert theme_config["foreground_raster_scale"] == 2
        assert set(theme_config["palette"]) == {"water", "foliage", "stone", "bridge"}
        assert len(theme_config["foliage_kinds"]) == len(
            set(theme_config["foliage_kinds"])
        )
        assert set(theme_config["foliage_kinds"]).issubset(config["foliage_assets"])
        check_clear(foreground.getchannel("A"), BATTLE, f"{theme} foreground battle")
        check_clear(foreground.getchannel("A"), HERO, f"{theme} foreground hero")
        for placement in theme_config["props"]:
            spec, image = props[placement["kind"]]
            footprint = placed(
                image, placement, spec["pivot"], placement["rotation"]
            ).getchannel("A")
            check_clear(footprint, BATTLE, f"{theme} prop battle")
            check_clear(footprint, HERO, f"{theme} prop hero")
        preview = compose(
            background, foreground, fixed, theme_config, props, foliage, hero
        )
        position = ((index % 5) * 240, (index // 5) * 420)
        contact.paste(preview.resize((240, 400), Image.Resampling.LANCZOS), position)
        drawing.text(
            (position[0] + 8, position[1] + 405),
            f"{index * 10 + 1:02d}-{(index + 1) * 10:03d}  {theme}",
            fill="#485e53",
        )
        preview.resize((480, 800), Image.Resampling.LANCZOS).save(
            PREVIEWS / f"campaign-{theme}-with-hero.png"
        )
        source = SOURCE / f"arena_{theme}.svg"
        structure = ET.parse(source)
        foreground_source = SOURCE / f"foreground_{theme}.svg"
        occlusion = ImageChops.lighter(
            fixed["bridge"].getchannel("A"), foreground.getchannel("A")
        )
        for placement, spec, image in foliage:
            if placement["kind"] in theme_config["foliage_kinds"]:
                overlay = placed(image, placement, spec["pivot"], placement["rotation"])
                occlusion = ImageChops.lighter(occlusion, overlay.getchannel("A"))
        for placement in theme_config["props"]:
            spec, image = props[placement["kind"]]
            overlay = placed(image, placement, spec["pivot"], placement["rotation"])
            occlusion = ImageChops.lighter(occlusion, overlay.getchannel("A"))
        visible_water = ImageChops.subtract(fixed["river"].getchannel("A"), occlusion)
        visible_lower = area(
            visible_water.crop((0, 644 * SCALE, 480 * SCALE, 747 * SCALE))
        )
        if visible_lower <= MINIMUM_LOWER_WATER_AREA:
            water_failures.append(
                {
                    "id": "lower_river_visibility",
                    "theme": theme,
                    "value": visible_lower,
                    "threshold": MINIMUM_LOWER_WATER_AREA,
                    "file": foreground_source.name,
                }
            )
        water_areas.append(visible_lower)
        visible_foliage = sum(
            placement["kind"] in theme_config["foliage_kinds"]
            for placement, _, _ in foliage
        )
        theme_rows.append(
            {
                "id": theme,
                "background_alpha": "opaque",
                "path_count": len(
                    structure.findall(".//{http://www.w3.org/2000/svg}path")
                ),
                "foreground": foreground_source.name,
                "foreground_battle_or_actor_overlap": 0,
                "foliage_kinds": theme_config["foliage_kinds"],
                "visible_foliage": visible_foliage,
                "drifting_leaves": bool(
                    set(theme_config["foliage_kinds"]).intersection(
                        {"bough_left", "bough_right"}
                    )
                ),
                "visible_lower_water_area_logical_pixels": visible_lower,
                "visible_water_above_lower_river": area(
                    visible_water.crop((0, 0, 480 * SCALE, 644 * SCALE))
                ),
                "props": len(theme_config["props"]),
                "actor_or_battle_prop_overlap": 0,
            }
        )
        source_paths.add(source.name)
        source_paths.add(foreground_source.name)
    contact.save(PREVIEWS / "campaign-maps-contact.png")

    report = {
        "status": "fail" if water_failures else "pass",
        "art_source": "code",
        "disclosure": "code-drawn, no image model",
        "viewport": [480, 800],
        "battle": [22, 96, 458, 644],
        "battle_area_increase_percent": round((436 * 548 / (408 * 468) - 1) * 100, 2),
        "hero_body": [240, 684],
        "hero_feet": [240, 720.3],
        "hero_feet_on_bridge": True,
        "hero_canvas": [196, 624.6, 284, 730.2],
        "source_count": len(source_paths)
        + len(props)
        + len(config["foliage_assets"])
        + len(fixed),
        "river_centerline_points": len(config["river"]["centerline"]),
        "minimum_visible_lower_water_area_logical_pixels": min(water_areas),
        "battle_water_or_foreground_overlap": 0,
        "battle_or_hero_foliage_overlap_at_max_motion": 0,
        "shader_author_displacement_maximum": SHADER_DISPLACEMENT,
        "wind_angles_per_placement": 33,
        "motion_placements": motion_rows,
        "themes": theme_rows,
        "failures": water_failures,
    }
    (PREVIEWS / "campaign-map-source-qa.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                key: value
                for key, value in report.items()
                if key not in {"motion_placements", "themes"}
            },
            indent=2,
        )
    )
    assert not water_failures, "Some chapters have insufficient visible lower river"


if __name__ == "__main__":
    build_review()
