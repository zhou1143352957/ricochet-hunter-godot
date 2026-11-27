"""Package verified native Godot frames with one stable animation palette."""

import json
from pathlib import Path
from statistics import median

from PIL import Image


PROJECT = Path(__file__).resolve().parents[3]
PREVIEWS = PROJECT / "art/previews"


def build() -> None:
    capture = json.loads((PREVIEWS / "river-wind-native-motion.json").read_text())
    assert capture["status"] == "pass", "Native water and wind checks must pass."
    frames = []
    for record in capture["frames"]:
        source = PROJECT / record["path"].removeprefix("res://")
        with Image.open(source) as image:
            assert image.size == (480, 800), source
            frames.append(image.convert("RGB"))

    samples = Image.new("RGB", (480, 600))
    for index in range(12):
        sample = frames[index * (len(frames) - 1) // 11]
        samples.paste(
            sample.resize((120, 200), Image.Resampling.LANCZOS),
            (index % 4 * 120, index // 4 * 200),
        )
    palette = samples.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    indexed = [
        frame.quantize(palette=palette, dither=Image.Dither.NONE)
        for frame in frames
    ]
    times = [record["motion_time"] for record in capture["frames"]]
    intervals = [following - previous for previous, following in zip(times, times[1:])]
    intervals.append(median(intervals))
    durations = [max(10, round(interval * 100) * 10) for interval in intervals]
    output = PREVIEWS / "river-wind-native.gif"
    indexed[0].save(
        output,
        save_all=True,
        append_images=indexed[1:],
        duration=durations,
        loop=0,
        disposal=2,
        optimize=False,
    )
    frames[0].save(PREVIEWS / "river-wind-native-overview.png")
    with Image.open(output) as animation:
        assert animation.n_frames == len(frames)
        assert animation.size == (480, 800)
    report = {
        "source": "native Godot production render",
        "frames": len(frames),
        "resolution": [480, 800],
        "duration_ms": sum(durations),
        "palette_colors": 256,
        "dither": "none",
        "bytes": output.stat().st_size,
        "output": str(output.relative_to(PROJECT)),
    }
    (PREVIEWS / "river-wind-preview.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(
        f"Packaged {len(frames)} native frames into {output.name}; "
        f"{sum(durations) / 1000:.2f} seconds, {output.stat().st_size:,} bytes."
    )


if __name__ == "__main__":
    build()
