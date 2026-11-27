"""Package isolated native skill-body captures for visual review."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PROJECT = Path(__file__).resolve().parents[2]
PREVIEWS = PROJECT / "art/previews"
FRAME_SIZE = (96, 60)
DISPLAY_ZOOM = 2
COLORS = {"fire": "#98563e", "ice": "#5d8ba3", "storm": "#736292"}


def build() -> None:
    report = json.loads((PREVIEWS / "flight-animation-native/report.json").read_text())
    assert report["status"] == "pass" and not report["failures"]
    elements = report["elements"]
    assert [item["element"] for item in elements] == ["fire", "ice", "storm"]
    font_path = str(PROJECT / "assets/fonts/NotoSansSC-Semibold.ttf")
    title_font = ImageFont.truetype(font_path, 17)
    label_font = ImageFont.truetype(font_path, 18)
    native_frames = {}
    for item in elements:
        assert item["unique_pixel_frames"] == 12
        frames = []
        for record in item["frames"][:12]:
            path = PROJECT / record["screenshot"].removeprefix("res://")
            with Image.open(path) as image:
                assert image.size == FRAME_SIZE
                frames.append(image.convert("RGBA"))
        native_frames[item["element"]] = frames

    frames = []
    for index in range(12):
        canvas = Image.new("RGBA", (720, 228), "#f0eadc")
        draw = ImageDraw.Draw(canvas)
        draw.text((18, 12), "Skill motion · Godot production frames", fill="#354f49", font=title_font)
        for column, element in enumerate(COLORS):
            image = native_frames[element][index].resize(
                (FRAME_SIZE[0] * DISPLAY_ZOOM, FRAME_SIZE[1] * DISPLAY_ZOOM),
                Image.Resampling.LANCZOS,
            )
            canvas.alpha_composite(image, (column * 240 + 24, 56))
            draw.text((column * 240 + 120, 196), element.upper(),
                      fill=COLORS[element], font=label_font, anchor="mm")
        frames.append(canvas.convert("RGB"))
    samples = Image.new("RGB", (720, 228))
    for index, frame in enumerate(frames):
        samples.paste(frame.resize((180, 76), Image.Resampling.LANCZOS),
                      (index % 4 * 180, index // 4 * 76))
    palette = samples.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    boundaries = [round(index * report["frame_interval"] * 100) * 10 for index in range(13)]
    durations = [end - start for start, end in zip(boundaries, boundaries[1:])]
    output = PREVIEWS / "flight-animation-native.gif"
    indexed[0].save(output, save_all=True, append_images=indexed[1:], duration=durations,
                    loop=0, disposal=2, optimize=False)
    with Image.open(output) as animation:
        assert animation.n_frames == 12
    preview = {"source": "native Godot production CombatEffects body rendering",
               "scope": report["scope"], "capture": "art/previews/flight-animation-native/report.json",
               "output": str(output.relative_to(PROJECT)), "frames": 12,
               "native_frame_size": list(FRAME_SIZE), "display_zoom": DISPLAY_ZOOM,
               "resolution": [720, 228], "duration_ms": sum(durations),
               "palette_colors": 256, "dither": "none", "bytes": output.stat().st_size}
    (PREVIEWS / "flight-animation-native-preview.json").write_text(json.dumps(preview, indent=2) + "\n")
    print(json.dumps(preview, indent=2))


if __name__ == "__main__":
    build()
