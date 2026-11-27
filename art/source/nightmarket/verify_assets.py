"""Verify the runtime art contract and make asset-size visual review plates."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from prepare_assets import resize_rgba


SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[2]
ART = PROJECT / "assets/nightmarket/art.json"
REVIEW = SOURCE / "review"


def image_at(resource: str) -> Image.Image:
    return Image.open(PROJECT / resource.removeprefix("res://"))


def transparent_record(image: Image.Image) -> dict:
    assert image.mode == "RGBA", f"Expected RGBA; got {image.mode}"
    pixels = np.asarray(image)
    alpha = pixels[:, :, 3]
    visible = alpha > 0
    assert visible.any() and (alpha == 0).any(), "Asset must contain art and true transparency"
    key_spill = ((pixels[:, :, 0] > 185) & (pixels[:, :, 2] > 185)
                 & (pixels[:, :, 1] < 85) & (alpha > 32))
    assert not key_spill.any(), "Visible magenta key pixels remain"
    return {"size": list(image.size), "mode": image.mode,
            "transparent_pixels": int((alpha == 0).sum()),
            "partial_alpha_pixels": int(((alpha > 0) & (alpha < 255)).sum()),
            "visible_key_pixels": int(key_spill.sum()), "visible_bounds": list(image.getbbox())}


def main() -> None:
    manifest = json.loads(ART.read_text())
    actors = manifest["actors"]
    expected_actors = {"guard", "spear", "gunner", "fox", "bomber", "raider", "imp", "brute", "shaman", "bulwark", "sapper", "boss"}
    expected_portraits = {"guard", "spear", "gunner", "fox", "bomber", "ice", "lightning", "blast", "heal", "barrier", "repel"}
    assert set(actors) == expected_actors
    assert set(manifest["portraits"]) == expected_portraits
    background = image_at(manifest["background"]["path"])
    assert background.size == (1600, 900)
    result = {"background": {"size": list(background.size), "mode": background.mode}, "actors": {}, "portraits": {}}
    cast = Image.new("RGB", (1440, 210), "#231c29")
    cast_draw = ImageDraw.Draw(cast)
    for index, (kind, actor) in enumerate(actors.items()):
        image = image_at(actor["path"])
        assert image.size == (256, 256)
        assert actor["anchor"] == [128, 232]
        record = transparent_record(image)
        alpha = np.asarray(image)[:, :, 3]
        assert not np.concatenate((alpha[0], alpha[-1], alpha[:, 0], alpha[:, -1])).any(), "Actor touches the canvas edge"
        result["actors"][kind] = record
        height = actor["display_height"]
        scaled = resize_rgba(image, (height, height))
        origin = (index * 120 + 60 - round(128 * height / 256), 168 - round(232 * height / 256))
        cast.paste(scaled, origin, scaled)
        cast_draw.text((index * 120 + 15, 181), kind, fill="#f1dfb7")
    cast.save(REVIEW / "cast-game-size.png")

    machine = image_at(manifest["machine"]["path"])
    assert list(machine.size) == manifest["machine"]["size"]
    result["machine"] = transparent_record(machine)
    alpha = np.asarray(machine)[:, :, 3]
    result["machine"]["reel_alpha_max"] = []
    for x, y, width, height in manifest["machine"]["reels"]:
        cutout = alpha[y : y + height, x : x + width]
        assert cutout.shape == (height, width)
        assert int(cutout.max()) == 0
        result["machine"]["reel_alpha_max"].append(int(cutout.max()))

    frame = image_at(manifest["card_frame"]["path"])
    result["card_frame"] = transparent_record(frame)
    cards = Image.new("RGB", (960, 410), "#231c29")
    cards_draw = ImageDraw.Draw(cards)
    for index, (kind, resource) in enumerate(manifest["portraits"].items()):
        portrait = image_at(resource)
        assert portrait.size == (160, 160)
        result["portraits"][kind] = transparent_record(portrait)
        card = frame.copy()
        face = resize_rgba(portrait, (106, 106))
        card.alpha_composite(face, (24, 37))
        x, y = (index % 6) * 160, (index // 6) * 205
        cards.paste(card, (x, y), card)
        cards_draw.text((x + 44, y + 190), kind, fill="#f1dfb7")
    cards.save(REVIEW / "card-contact.png")
    (SOURCE / "asset_qa.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "passed", "actors": len(actors), "portraits": len(manifest["portraits"]),
                      "reel_alpha_max": result["machine"]["reel_alpha_max"], "visible_key_pixels": 0}))


if __name__ == "__main__":
    main()
