"""Inspect authored effects and fieldstone at source and gameplay scales."""

import ast
from io import BytesIO
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont, ImageOps
import resvg_py


PROJECT = Path(__file__).resolve().parents[2]
SOURCE = PROJECT / "art/source/storybook"
PREVIEWS = PROJECT / "art/previews"
FONT = ImageFont.load_default(size=16)
SMALL_FONT = ImageFont.load_default(size=13)
ASSETS = {
    "fx_fire": ((96, 96), (48, 48)),
    "fx_ice": ((96, 96), (48, 48)),
    "fx_storm": ((96, 96), (48, 48)),
    "fx_spark": ((96, 96), (48, 48)),
    "fx_fire_trail": ((144, 56), (126, 28)),
    "fx_ice_trail": ((144, 56), (126, 28)),
    "fx_storm_arc": ((128, 96), (64, 48)),
    "fx_impact": ((128, 128), (64, 64)),
    "stone_cap": ((64, 28), (32, 14)),
    "stone_course": ((64, 32), (32, 16)),
    "stone_base": ((64, 28), (32, 14)),
    "stone_chip": ((48, 32), (24, 16)),
}


def inspect() -> tuple[dict[str, Image.Image], list[dict]]:
    for name in ("paint_effects.py", "paint_stones.py"):
        path = SOURCE / name
        ast.parse(path.read_text(), filename=str(path))
    images = {}
    records = []
    forbidden = {"image", "text", "foreignObject", "feTurbulence", "feDisplacementMap", "script"}
    for name, (size, anchor) in ASSETS.items():
        path = SOURCE / f"{name}.svg"
        root = ET.fromstring(path.read_text())
        actual_size = (int(root.attrib["width"]), int(root.attrib["height"]))
        assert actual_size == size, name
        assert root.attrib["viewBox"] == f"0 0 {size[0]} {size[1]}", name
        assert root.attrib["data-anchor"] == f"{anchor[0]} {anchor[1]}", name
        tags = {node.tag.rsplit("}", 1)[-1] for node in root.iter()}
        assert not tags.intersection(forbidden), name
        image = Image.open(BytesIO(resvg_py.svg_to_bytes(
            svg_path=str(path), zoom=3, skip_system_fonts=True
        ))).convert("RGBA")
        assert image.size == (size[0] * 3, size[1] * 3), name
        alpha = image.getchannel("A")
        bbox = alpha.getbbox()
        assert bbox is not None, name
        width, height = image.size
        assert alpha.crop((0, 0, width, 1)).getbbox() is None, name
        assert alpha.crop((0, height - 1, width, height)).getbbox() is None, name
        assert alpha.crop((0, 0, 1, height)).getbbox() is None, name
        assert alpha.crop((width - 1, 0, width, height)).getbbox() is None, name
        image.save(PREVIEWS / f"campaign-{name}-source-preview.png")
        images[name] = image
        records.append({
            "name": name,
            "canvas": size,
            "anchor": anchor,
            "preview_size": image.size,
            "alpha_bbox": bbox,
            "transparent_outer_edge": True,
            "path_count": sum(node.tag.rsplit("}", 1)[-1] == "path" for node in root.iter()),
            "independent_rocks": sum("data-rock" in node.attrib for node in root.iter()),
        })
    return images, records


def fitted(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    return image.resize(size, Image.Resampling.LANCZOS)


def contact_sheet(images: dict[str, Image.Image]) -> None:
    sheet = Image.new("RGBA", (1240, 612), "#f3ecd5")
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "ORIGINAL SVG EFFECTS / MODULAR FIELDSTONE", font=FONT, fill="#354f49")
    for index, (name, (size, anchor)) in enumerate(ASSETS.items()):
        x = (index % 4) * 310
        y = 48 + (index // 4) * 184
        draw.rectangle((x + 8, y + 8, x + 153, y + 142), fill="#e7e2c8")
        draw.rectangle((x + 154, y + 8, x + 302, y + 142), fill="#345b4e")
        art = fitted(images[name], (round(size[0] * 0.86), round(size[1] * 0.86)))
        for center_x in (x + 80, x + 228):
            sheet.alpha_composite(art, (center_x - art.width // 2, y + 74 - art.height // 2))
        draw.text((x + 12, y + 150), name, font=SMALL_FONT, fill="#354f49")
        draw.text((x + 12, y + 168), f"{size[0]}x{size[1]} | anchor {anchor[0]},{anchor[1]}",
                  font=SMALL_FONT, fill="#61796b")
    sheet.convert("RGB").save(PREVIEWS / "campaign-fx-stone-contact.png")


def stone_column(images: dict[str, Image.Image], width: int, height: int) -> Image.Image:
    column = Image.new("RGBA", (width, height))
    crops = {name: images[name].crop(images[name].getchannel("A").getbbox())
             for name in ("stone_cap", "stone_course", "stone_base")}
    cap_height = round(width * crops["stone_cap"].height / crops["stone_cap"].width)
    base_height = round(width * crops["stone_base"].height / crops["stone_base"].width)
    course_height = round(width * crops["stone_course"].height / crops["stone_course"].width)
    cap = fitted(crops["stone_cap"], (width, cap_height))
    base = fitted(crops["stone_base"], (width, base_height))
    course = fitted(crops["stone_course"], (width, course_height))
    step = round(course_height * 0.875)
    for index, y in enumerate(range(cap_height - round(width * 4 / 64), height - base_height, step)):
        row = ImageOps.mirror(course) if index % 2 else course
        column.alpha_composite(row, (0, y))
    column.alpha_composite(cap, (0, 0))
    column.alpha_composite(base, (0, height - base_height))
    return column


def stone_wall(images: dict[str, Image.Image], width: int, height: int) -> Image.Image:
    wall = Image.new("RGBA", (width, height))
    crop = images["stone_course"].crop(images["stone_course"].getchannel("A").getbbox())
    tile_width = round(height * crop.width / crop.height)
    tile = fitted(crop, (tile_width, height))
    for index, x in enumerate(range(0, width, tile_width - 2)):
        row = ImageOps.mirror(tile) if index % 2 else tile
        wall.alpha_composite(row, (x, 0))
    return wall


def projectile(images: dict[str, Image.Image], element: str) -> Image.Image:
    frame = Image.new("RGBA", (100, 60))
    if element in ("fire", "ice"):
        trail = fitted(images[f"fx_{element}_trail"], (60, 24))
        frame.alpha_composite(trail, (22, 18))
    else:
        arc = fitted(images["fx_storm_arc"], (46, 35))
        frame.alpha_composite(arc, (52, 13))
    core = fitted(images[f"fx_{element}"], (28, 28))
    frame.alpha_composite(core, (61, 16))
    return frame


def gameplay_sheet(images: dict[str, Image.Image]) -> None:
    logical = Image.new("RGBA", (560, 370), "#e5e7c9")
    draw = ImageDraw.Draw(logical)
    draw.rectangle((280, 0, 559, 369), fill="#3b6351")
    for shift in (0, 280):
        for index, element in enumerate(("fire", "ice", "storm")):
            logical.alpha_composite(projectile(images, element), (shift + 55, 10 + index * 60))
        logical.alpha_composite(stone_wall(images, 234, 16), (shift + 18, 179))
        for x, width, height in ((24, 26, 70), (81, 34, 120), (148, 42, 158)):
            logical.alpha_composite(stone_column(images, width, height), (shift + x, 353 - height))
        chip = fitted(images["stone_chip"], (24, 16))
        logical.alpha_composite(chip, (shift + 205, 337))
    sheet = logical.resize((1120, 740), Image.Resampling.NEAREST).convert("RGB")
    draw = ImageDraw.Draw(sheet)
    for shift, color in ((0, "#354f49"), (560, "#f3ecd5")):
        for index, element in enumerate(("fire", "ice", "storm")):
            draw.text((shift + 32, 40 + index * 120), element.upper(), font=FONT, fill=color)
        draw.text((shift + 24, 402), "GAME SIZE (2x VIEW) | 28px cores / 60x24px trails", font=SMALL_FONT, fill=color)
        draw.text((shift + 32, 708), "26x70     34x120        42x158       debris", font=SMALL_FONT, fill=color)
    sheet.save(PREVIEWS / "campaign-fx-stone-game-scale.png")


def main() -> None:
    images, records = inspect()
    contact_sheet(images)
    gameplay_sheet(images)
    report = {
        "status": "pass",
        "renderer": "resvg-py",
        "art_source": "authored SVG paths",
        "asset_count": len(records),
        "checks": ["Python AST", "SVG XML", "canvas and anchor", "transparent edges", "prohibited nodes", "3x raster"],
        "stone_display_widths": [26, 34, 42],
        "stone_rendering": "alpha-cropped modules with alternating row orientation",
        "files": records,
    }
    (PREVIEWS / "campaign-fx-stone-source-qa.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(f"PASS: {len(records)} authored assets; source and gameplay contact sheets rendered.")


if __name__ == "__main__":
    main()
