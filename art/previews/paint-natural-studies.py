"""Author three distinct landscape studies before integrating the campaign set."""

import io
import math
from pathlib import Path
import sys

from PIL import Image, ImageDraw
import resvg_py


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "art/source/storybook"
sys.path.insert(0, str(SOURCE))
from paint_arena import (
    THEMES as PALETTES,
    SCENES,
    FOLIAGE_KINDS,
    chapter_background,
    chapter_foreground,
    environment_layers,
    river_centerline,
    theme_props,
)


def composite_placement(canvas, source, placement, pivot):
    angle, size = placement["rotation"], placement["scale"]
    cosine, sine = math.cos(angle), math.sin(angle)
    x, y = placement["position"]
    inverse = (
        cosine / size,
        sine / size,
        2 * (pivot[0] - (cosine * x + sine * y) / size),
        -sine / size,
        cosine / size,
        2 * (pivot[1] - (-sine * x + cosine * y) / size),
    )
    canvas.alpha_composite(
        source.transform(
            canvas.size,
            Image.Transform.AFFINE,
            inverse,
            Image.Resampling.BICUBIC,
            fillcolor=0,
        )
    )


def render_source(name):
    return Image.open(
        io.BytesIO(
            resvg_py.svg_to_bytes(
                svg_path=str(SOURCE / f"{name}.svg"), zoom=2, skip_system_fonts=True
            )
        )
    ).convert("RGBA")


def build():
    panels = Image.new("RGB", (2400, 1640), "#eeecdf")
    studies = Image.new("RGB", (1440, 820), "#eeecdf")
    labels = ImageDraw.Draw(panels)
    river, bridge, hero = (
        render_source(name) for name in ("river", "bridge", "hero_idle")
    )
    config = environment_layers(river_centerline())
    foliage = {
        name: render_source(name)
        for name in config["foliage_assets"]
        if name != "crown_far"
    }
    props = {name: render_source(name) for name in config["prop_assets"]}
    for index, (theme, draw_scene) in enumerate(SCENES.items()):
        colors = PALETTES[theme]
        svg = chapter_background(theme)
        source = ROOT / f"art/previews/natural-{theme}-study.svg"
        source.write_text(svg, encoding="utf-8")
        image = Image.open(
            io.BytesIO(
                resvg_py.svg_to_bytes(svg_string=svg, zoom=2, skip_system_fonts=True)
            )
        ).convert("RGBA")
        assert image.getchannel("A").getextrema() == (255, 255)
        image.save(ROOT / f"art/previews/natural-{theme}-background.png")
        foreground_svg = chapter_foreground(theme)
        (ROOT / f"art/previews/foreground_{theme}.svg").write_text(
            foreground_svg, encoding="utf-8"
        )
        foreground = Image.open(
            io.BytesIO(
                resvg_py.svg_to_bytes(
                    svg_string=foreground_svg, zoom=2, skip_system_fonts=True
                )
            )
        ).convert("RGBA")
        for protected in [(44, 192, 916, 1288), (392, 1248, 568, 1462)]:
            assert foreground.getchannel("A").crop(protected).getextrema() == (0, 0), (
                theme,
                protected,
            )
        foreground.save(ROOT / f"art/previews/natural-{theme}-foreground.png")
        preview = image.copy()
        preview.alpha_composite(river)
        placements = theme_props(theme)
        for placement in placements:
            if placement["z_index"] < 0:
                composite_placement(
                    preview,
                    props[placement["kind"]],
                    placement,
                    config["prop_assets"][placement["kind"]]["pivot"],
                )
        preview.alpha_composite(bridge)
        preview.alpha_composite(foreground)
        composite_placement(
            preview,
            hero,
            {"position": [240, 684], "scale": 0.55, "rotation": 0},
            [80, 108],
        )
        for placement in config["foliage"]:
            if placement["kind"] in FOLIAGE_KINDS[theme]:
                composite_placement(
                    preview,
                    foliage[placement["kind"]],
                    placement,
                    config["foliage_assets"][placement["kind"]]["pivot"],
                )
        for placement in placements:
            if placement["z_index"] > 0:
                composite_placement(
                    preview,
                    props[placement["kind"]],
                    placement,
                    config["prop_assets"][placement["kind"]]["pivot"],
                )
        preview = preview.resize((480, 800), Image.Resampling.LANCZOS)
        preview.save(ROOT / f"art/previews/natural-{theme}-study.png")
        offset = ((index % 5) * 480, (index // 5) * 820)
        panels.paste(preview, offset)
        labels.text((offset[0] + 12, offset[1] + 804), theme, fill="#53655c")
        if theme in ["forest", "canyon", "snow"]:
            study_index = ["forest", "canyon", "snow"].index(theme)
            studies.paste(preview, (study_index * 480, 0))
            ImageDraw.Draw(studies).text(
                (study_index * 480 + 12, 804), theme, fill="#53655c"
            )
    studies.save(ROOT / "art/previews/natural-three-studies.png")
    panels.save(ROOT / "art/previews/natural-ten-studies.png")
    print(
        "Authored distinct full-landscape SVG studies with fixed river, bridge and actor anchors."
    )


if __name__ == "__main__":
    build()
