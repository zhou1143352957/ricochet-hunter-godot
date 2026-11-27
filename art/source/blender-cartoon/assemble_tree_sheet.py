"""Assemble the rendered model views into a labelled review sheet."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path(__file__).resolve().parent
FONT = "/System/Library/Fonts/Supplemental/Verdana.ttf"
TILE = 512
PADDING = 24
GAP = 20
HEADER = 70
LABEL = 36
FOOTER = 42
VIEW_LABELS = {
    "front": "Front / -Y / 10 deg",
    "side": "Side / +X / 10 deg",
    "back": "Back / +Y / 10 deg",
    "three-quarter": "Three-quarter / +X -Y / 20 deg",
}


def assemble():
    metadata_path = OUTPUT / "tree-turnaround.json"
    metadata = json.loads(metadata_path.read_text())
    width = PADDING * 2 + TILE * 2 + GAP
    height = PADDING * 2 + HEADER + (TILE + LABEL) * 2 + GAP + FOOTER
    sheet = Image.new("RGB", (width, height), "#eee9db")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.truetype(FONT, size=25)
    label = ImageFont.truetype(FONT, size=18)
    detail = ImageFont.truetype(FONT, size=14)
    draw.text((PADDING, PADDING), "OAK / ONE MODEL, FOUR VIEWS", fill="#435b4d", font=title)
    draw.text((PADDING, PADDING + 37), "Blender 5.3 / geometry and pigment materials / research study", fill="#687665", font=detail)
    for index, view in enumerate(metadata["views"]):
        image = Image.open(view["image"]).convert("RGB")
        x = PADDING + (index % 2) * (TILE + GAP)
        y = PADDING + HEADER + (index // 2) * (TILE + LABEL + GAP)
        sheet.paste(image, (x, y))
        draw.rectangle((x, y, x + TILE - 1, y + TILE - 1), outline="#c9cbbb")
        draw.text((x, y + TILE + 8), VIEW_LABELS[view["view"]], fill="#435b4d", font=label)
    draw.text((PADDING, height - PADDING - 23), "Same geometry in every view. Art direction is still under review.", fill="#687665", font=detail)
    destination = OUTPUT / "tree-turnaround-contact.png"
    sheet.save(destination)
    metadata["contact_sheet"] = str(destination)
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({"contact_sheet": str(destination), "size": list(sheet.size)}))


if __name__ == "__main__":
    assemble()
