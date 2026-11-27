"""Package the verified production captures without redrawing game frames."""

import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageFont


PROJECT = Path(__file__).resolve().parents[2]
PREVIEWS = PROJECT / "art/previews"
LABELS = {
    "forest": "Forest",
    "bamboo": "Bamboo grove",
    "meadow": "Flower meadow",
    "ruins": "Moss ruins",
    "autumn": "Autumn woods",
    "canyon": "Sandstone canyon",
    "marsh": "Moonlit marsh",
    "cavern": "Crystal cavern",
    "snow": "Snow forest",
    "sanctuary": "Ancient sanctuary",
}


def read_frame(resource_path: str) -> Image.Image:
    path = PROJECT / resource_path.removeprefix("res://")
    with Image.open(path) as frame:
        assert frame.size == (480, 800), path
        return frame.convert("RGB")


def build_contact(chapters: list[dict]) -> dict:
    assert len(chapters) == 10
    contact = Image.new("RGB", (1200, 888), "#f0eadc")
    draw = ImageDraw.Draw(contact)
    font = ImageFont.truetype(
        str(PROJECT / "assets/fonts/NotoSansSC-Semibold.ttf"), 15
    )
    for index, chapter in enumerate(chapters):
        x, y = index % 5 * 240, index // 5 * 444
        frame = read_frame(chapter["screenshot"])
        contact.paste(frame.resize((240, 400), Image.Resampling.LANCZOS), (x, y + 44))
        label = f'{int(chapter["level_id"]):03d} - {LABELS[chapter["theme"]]}'
        draw.text((x + 12, y + 12), label, fill="#34463e", font=font)
    output = PREVIEWS / "campaign-native-contact.png"
    contact.save(output)
    return {
        "output": str(output.relative_to(PROJECT)),
        "chapters": len(chapters),
        "resolution": list(contact.size),
        "bytes": output.stat().st_size,
    }


def build_flight(flight: dict) -> dict:
    assert flight["maximum_distinct_body_frames"] >= 8, "The production core must animate throughout the capture."
    frames = [read_frame(record["screenshot"]) for record in flight["frames"]]
    assert len(frames) == 16
    palette_samples = Image.new("RGB", (480, 800))
    for index, frame in enumerate(frames):
        palette_samples.paste(
            frame.resize((120, 200), Image.Resampling.LANCZOS),
            (index % 4 * 120, index // 4 * 200),
        )
    palette = palette_samples.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    clocks = [record["presentation_time"] for record in flight["frames"]]
    intervals = [end - start for start, end in zip(clocks, clocks[1:])]
    assert all(interval > 0 for interval in intervals)
    intervals.append(median(intervals))
    durations = [max(10, round(interval * 100) * 10) for interval in intervals]
    output = PREVIEWS / f'campaign-{flight["element"]}-native.gif'
    indexed[0].save(
        output,
        save_all=True,
        append_images=indexed[1:],
        duration=durations,
        loop=0,
        disposal=2,
        optimize=False,
    )
    with Image.open(output) as animation:
        assert animation.n_frames == len(frames)
    return {
        "element": flight["element"],
        "output": str(output.relative_to(PROJECT)),
        "frames": len(frames),
        "duration_ms": sum(durations),
        "resolution": [480, 800],
        "bytes": output.stat().st_size,
        "maximum_distinct_body_frames": flight["maximum_distinct_body_frames"],
        "observed_reflection": flight["observed_reflection"],
        "loop": "repeated capture excerpt",
    }


def build() -> None:
    capture = json.loads((PREVIEWS / "campaign-native-visuals.json").read_text())
    assert capture["status"] == "pass" and not capture["failures"]
    report = {
        "source": "native Godot production render",
        "contact": build_contact(capture["chapters"]),
        "flights": [build_flight(flight) for flight in capture["flights"]],
        "palette_colors": 256,
        "dither": "none",
    }
    output = PREVIEWS / "campaign-native-preview.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    build()
