"""Build the original, deliberately soft audio palette for the ruins."""

from array import array
import json
import math
from pathlib import Path
import random
import sys
import wave


SAMPLE_RATE = 22050
TAU = math.tau
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "assets" / "audio"
TARGET_PEAK = 0.5


def smooth_gate(time, duration, attack=0.012, release=0.065):
    rise = min(1.0, time / attack)
    fall = min(1.0, max(0.0, duration - time) / release)
    return math.sin(rise * math.pi / 2.0) ** 2 * math.sin(fall * math.pi / 2.0) ** 2


def soft_noise(count, cutoff, seed, circular=False):
    rng = random.Random(seed)
    source = [rng.uniform(-1.0, 1.0) for _ in range(count)]
    amount = 1.0 - math.exp(-TAU * cutoff / SAMPLE_RATE)
    first = 0.0
    second = 0.0
    output = [0.0] * count
    passes = 2 if circular else 1
    for _ in range(passes):
        for index, value in enumerate(source):
            first += amount * (value - first)
            second += amount * (first - second)
            output[index] = second
    return output


def bell(duration, frequency, decay=5.0):
    output = []
    for index in range(round(duration * SAMPLE_RATE)):
        time = index / SAMPLE_RATE
        body = math.sin(TAU * frequency * time)
        body += 0.23 * math.sin(TAU * frequency * 2.0 * time) * math.exp(-6.0 * time)
        body += 0.08 * math.sin(TAU * frequency * 3.0 * time) * math.exp(-9.0 * time)
        output.append(body * math.exp(-decay * time) * smooth_gate(time, duration))
    return output


def add_note(output, note, start, gain=1.0):
    offset = round(start * SAMPLE_RATE)
    for index, value in enumerate(note):
        if offset + index >= len(output):
            break
        output[offset + index] += value * gain


def launch(element):
    settings = {
        "fire": (0.27, 190.0, 95.0, 1000.0, 41),
        "ice": (0.33, 490.0, 720.0, 750.0, 42),
        "storm": (0.25, 260.0, 410.0, 1200.0, 43),
    }
    duration, start, end, cutoff, seed = settings[element]
    count = round(duration * SAMPLE_RATE)
    noise = soft_noise(count, cutoff, seed)
    output = []
    for index in range(count):
        time = index / SAMPLE_RATE
        sweep = start * time + (end - start) * time * time / (2.0 * duration)
        tone = math.sin(TAU * sweep)
        if element == "ice":
            tone += 0.22 * math.sin(TAU * sweep * 2.0)
            body = 0.68 * tone + 0.3 * noise[index]
        elif element == "storm":
            tone = math.sin(TAU * sweep + 0.8 * math.sin(TAU * 55.0 * time))
            body = 0.52 * tone + 1.3 * noise[index]
        else:
            body = 0.55 * tone + 1.9 * noise[index]
        output.append(body * math.exp(-5.0 * time) * smooth_gate(time, duration))
    return output


def impact(element):
    if element == "ice":
        output = bell(0.42, 784.0, 7.0)
        add_note(output, bell(0.34, 1175.0, 9.0), 0.045, 0.19)
        return output
    duration = 0.34 if element == "fire" else 0.27
    count = round(duration * SAMPLE_RATE)
    noise = soft_noise(count, 900.0, 51 if element == "fire" else 52)
    output = []
    for index in range(count):
        time = index / SAMPLE_RATE
        frequency = 115.0 if element == "fire" else 280.0
        body = math.sin(TAU * frequency * time) * math.exp(-11.0 * time)
        body += 0.25 * math.sin(TAU * frequency * 2.0 * time) * math.exp(-17.0 * time)
        body += noise[index] * (1.8 if element == "fire" else 1.2) * math.exp(-15.0 * time)
        output.append(body * smooth_gate(time, duration, attack=0.006))
    return output


def shatter():
    duration = 0.63
    output = [0.0] * round(duration * SAMPLE_RATE)
    for start, frequency, gain in [
        (0.0, 1046.5, 0.65),
        (0.035, 1396.9, 0.34),
        (0.082, 1568.0, 0.24),
        (0.15, 1174.7, 0.22),
        (0.23, 880.0, 0.15),
    ]:
        # Crystal fragments use fundamentals only, keeping the upper end soft.
        for index in range(round(0.36 * SAMPLE_RATE)):
            time = index / SAMPLE_RATE
            offset = round(start * SAMPLE_RATE) + index
            if offset >= len(output):
                break
            output[offset] += gain * math.sin(TAU * frequency * time) * math.exp(-15.0 * time) * smooth_gate(time, 0.36)
    noise = soft_noise(len(output), 1050.0, 61)
    return [value + noise[index] * math.exp(-9.0 * index / SAMPLE_RATE) * smooth_gate(index / SAMPLE_RATE, duration) * 0.35 for index, value in enumerate(output)]


def melt():
    duration = 0.59
    count = round(duration * SAMPLE_RATE)
    noise = soft_noise(count, 650.0, 62)
    output = []
    for index in range(count):
        time = index / SAMPLE_RATE
        fizz = noise[index] * (1.0 + 0.35 * math.sin(TAU * 24.0 * time))
        warm = 0.3 * math.sin(TAU * (190.0 * time - 65.0 * time * time))
        output.append((fizz + warm) * math.exp(-5.0 * time) * smooth_gate(time, duration, attack=0.023))
    return output


def explosion():
    duration = 0.78
    count = round(duration * SAMPLE_RATE)
    noise = soft_noise(count, 850.0, 63)
    output = []
    for index in range(count):
        time = index / SAMPLE_RATE
        bass = math.sin(TAU * (90.0 * time - 28.0 * time * time)) * math.exp(-6.0 * time)
        wood = 0.23 * math.sin(TAU * 185.0 * time) * math.exp(-13.0 * time)
        air = noise[index] * 2.2 * math.exp(-8.0 * time)
        output.append((bass + wood + air) * smooth_gate(time, duration, attack=0.008, release=0.15))
    return output


def hurt():
    output = [0.0] * round(0.59 * SAMPLE_RATE)
    add_note(output, bell(0.38, 293.66, 9.0), 0.0, 0.8)
    add_note(output, bell(0.39, 196.0, 8.0), 0.15, 0.65)
    return output


def victory():
    output = [0.0] * round(2.35 * SAMPLE_RATE)
    for start, frequency, gain in [
        (0.0, 293.66, 0.65),
        (0.17, 369.99, 0.65),
        (0.34, 440.0, 0.65),
        (0.55, 587.33, 0.8),
        (0.59, 293.66, 0.28),
        (0.59, 440.0, 0.28),
    ]:
        add_note(output, bell(1.7, frequency, 2.6), start, gain)
    return output


def ambience():
    duration = 16.0
    count = round(duration * SAMPLE_RATE)
    left_noise = soft_noise(count, 330.0, 71, circular=True)
    right_noise = soft_noise(count, 400.0, 72, circular=True)
    left = []
    right = []
    for index in range(count):
        time = index / SAMPLE_RATE
        breath = 0.64 + 0.27 * math.cos(TAU * time / duration)
        rustle = 0.72 + 0.2 * math.sin(TAU * 3.0 * time / duration)
        left.append(left_noise[index] * breath * 0.3 + right_noise[index] * rustle * 0.06)
        right.append(right_noise[index] * breath * 0.3 + left_noise[index] * rustle * 0.06)
    for start, frequency, pan in [
        (1.3, 293.66, 0.24),
        (5.2, 369.99, 0.71),
        (9.1, 440.0, 0.38),
        (12.8, 329.63, 0.67),
    ]:
        note = bell(2.6, frequency, 2.4)
        add_note(left, note, start, 0.028 * math.sqrt(1.0 - pan))
        add_note(right, note, start, 0.028 * math.sqrt(pan))
    return left, right


def write_clip(name, left, right=None):
    channels = [left] if right is None else [left, right]
    peak = max(abs(value) for channel in channels for value in channel)
    gain = TARGET_PEAK / peak
    pcm = array("h")
    square_sum = 0.0
    for index in range(len(left)):
        for channel in channels:
            value = channel[index] * gain
            pcm.append(round(value * 32767.0))
            square_sum += value * value
    if sys.byteorder != "little":
        pcm.byteswap()
    path = OUTPUT / f"{name}.wav"
    with wave.open(str(path), "wb") as output:
        output.setnchannels(len(channels))
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(pcm.tobytes())
    return {
        "file": path.name,
        "duration": len(left) / SAMPLE_RATE,
        "sample_rate": SAMPLE_RATE,
        "channels": len(channels),
        "peak": TARGET_PEAK,
        "rms": math.sqrt(square_sum / len(pcm)),
        "bytes": path.stat().st_size,
    }


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    clips = {}
    for element in ["fire", "ice", "storm"]:
        clips[f"{element}_launch"] = write_clip(f"{element}_launch", launch(element))
        clips[f"{element}_hit"] = write_clip(f"{element}_hit", impact(element))
    clips["shatter"] = write_clip("shatter", shatter())
    clips["melt"] = write_clip("melt", melt())
    clips["explosion"] = write_clip("explosion", explosion())
    clips["hurt"] = write_clip("hurt", hurt())
    clips["victory"] = write_clip("victory", victory())
    clips["bounce"] = write_clip("bounce", bell(0.17, 349.23, 22.0))
    left, right = ambience()
    clips["forest_loop"] = write_clip("forest_loop", left, right)
    manifest = {"origin": "Original local procedural synthesis", "clips": clips}
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"clips": len(clips), "bytes": sum(clip["bytes"] for clip in clips.values()), "output": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
