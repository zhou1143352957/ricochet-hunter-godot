"""Render the three late-biome source studies with the existing game anchors."""

import ast
import importlib.util
import io
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw
import resvg_py


PROJECT = Path(__file__).resolve().parents[2]
SOURCE = PROJECT / "art/source/storybook"
sys.path.insert(0, str(SOURCE))

from paint_arena import chapter_background, chapter_foreground, environment_layers, river_centerline


spec = importlib.util.spec_from_file_location(
    "existing_study", PROJECT / "art/previews/paint-natural-studies.py"
)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


def render_svg(svg):
    content = resvg_py.svg_to_bytes(svg_string=svg, zoom=2, skip_system_fonts=True)
    return Image.open(io.BytesIO(content)).convert("RGBA")


def render_existing(name):
    return render_svg((SOURCE / f"{name}.svg").read_text())


def placed_layer(source, placement, pivot):
    canvas = Image.new("RGBA", (960, 1600))
    study.composite_placement(canvas, source, placement, pivot)
    return canvas


def build():
    ast.parse((SOURCE / "natural_late_biomes.py").read_text())
    river, bridge, hero = [render_existing(name) for name in ("river", "bridge", "hero_idle")]
    contact = Image.new("RGB", (1440, 820), "#eeeade")
    labels = ImageDraw.Draw(contact)
    records = []
    config = environment_layers(river_centerline())
    props = {kind: render_existing(kind) for kind in config["prop_assets"]}
    foliage = {kind: render_existing(kind) for kind in config["foliage_assets"]}
    for index, theme in enumerate(("marsh", "cavern", "sanctuary")):
        theme_config = config["themes"][theme]
        background_svg = chapter_background(theme)
        foreground_svg = chapter_foreground(theme)
        background = render_svg(background_svg)
        foreground = render_svg(foreground_svg)
        assert background.size == (960, 1600)
        assert background.getchannel("A").getextrema() == (255, 255)
        alpha = foreground.getchannel("A")
        protected = {
            "battle": (44, 192, 916, 1288),
            "hunter": (392, 1248, 568, 1462),
        }
        for name, bounds in protected.items():
            assert alpha.crop(bounds).getbbox() is None, (theme, name, bounds)
        prefix = PROJECT / f"art/previews/late-biomes-{theme}"
        Path(str(prefix) + "-background.svg").write_text(background_svg)
        Path(str(prefix) + "-foreground.svg").write_text(foreground_svg)
        background.save(str(prefix) + "-background.png")
        foreground.save(str(prefix) + "-foreground.png")
        preview = background.copy()
        preview.alpha_composite(river)
        placed_props = []
        for placement in theme_config["props"]:
            image = placed_layer(props[placement["kind"]], placement, config["prop_assets"][placement["kind"]]["pivot"])
            placed_props.append((placement, image))
            if placement["z_index"] < 0:
                preview.alpha_composite(image)
        preview.alpha_composite(bridge)
        preview.alpha_composite(foreground)
        occlusion = ImageChops.lighter(bridge.getchannel("A"), foreground.getchannel("A"))
        study.composite_placement(
            preview, hero, {"position": [240, 684], "scale": .55, "rotation": 0}, [80, 108]
        )
        for placement in config["foliage"]:
            if placement["kind"] not in theme_config["foliage_kinds"]:
                continue
            image = placed_layer(foliage[placement["kind"]], placement, config["foliage_assets"][placement["kind"]]["pivot"])
            preview.alpha_composite(image)
            occlusion = ImageChops.lighter(occlusion, image.getchannel("A"))
        for placement, image in placed_props:
            occlusion = ImageChops.lighter(occlusion, image.getchannel("A"))
            if placement["z_index"] > 0:
                preview.alpha_composite(image)
        visible_water = ImageChops.subtract(river.getchannel("A"), occlusion)
        lower_water = visible_water.crop((0, 1288, 960, 1494))
        water_area = sum(count for value, count in enumerate(lower_water.histogram()) if value > 8) / 4
        preview = preview.resize((480, 800), Image.Resampling.LANCZOS)
        preview.save(str(prefix) + "-study.png")
        contact.paste(preview, (index * 480, 0))
        labels.text((index * 480 + 12, 804), f"{theme} - source study", fill="#53655c")
        records.append({
            "theme": theme,
            "background_size": list(background.size),
            "foreground_size": list(foreground.size),
            "background_opaque": True,
            "protected_regions_clear": list(protected),
            "game_anchor": [240, 684],
            "hunter_feet": [240, 720.3],
            "source_study": str(prefix.relative_to(PROJECT)) + "-study.png",
            "lower_water_area": water_area,
            "minimum_lower_water_area": 24000,
            "occlusion": "bridge + chapter foreground + real props + visible foliage",
        })
    contact.save(PROJECT / "art/previews/late-biomes-contact.png")
    valid_water = all(record["lower_water_area"] > 24000 for record in records)
    report = {"status": "pass" if valid_water else "fail", "source": "SVG author studies", "themes": records}
    (PROJECT / "art/previews/late-biomes-source-qa.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))
    assert valid_water, "Every chapter must preserve 24000 logical pixels of visible downstream water."


if __name__ == "__main__":
    build()
