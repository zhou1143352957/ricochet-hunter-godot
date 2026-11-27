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
MUSIC_BPM = 80
MUSIC_BARS = 16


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


def background_music():
    """Compose a sixteen-bar melody with circular note tails and room returns."""
    import numpy as np

    beat = 60.0 / MUSIC_BPM
    duration = MUSIC_BARS * 4.0 * beat
    count = round(duration * SAMPLE_RATE)
    left = np.zeros(count, dtype=np.float64)
    right = np.zeros(count, dtype=np.float64)
    voices = {
        "flute": (0.075, 0.18, [(1.0, 1.0, 0.12), (2.0, 0.16, 0.4), (3.0, 0.035, 1.4)]),
        "pluck": (0.008, 0.11, [(1.0, 1.0, 3.2), (2.0, 0.28, 5.0), (3.0, 0.10, 8.0), (4.0, 0.04, 11.0)]),
        "bass": (0.022, 0.26, [(1.0, 1.0, 0.8), (2.0, 0.10, 1.8)]),
        "pad": (0.48, 0.60, [(1.0, 1.0, 0.0), (2.0, 0.075, 0.0), (3.0, 0.015, 0.0)]),
        "bell": (0.007, 0.25, [(1.0, 1.0, 2.5), (2.02, 0.24, 4.0), (3.02, 0.06, 7.0)]),
    }

    def note(midi, length, instrument):
        attack, release, partials = voices[instrument]
        time = np.arange(round(length * SAMPLE_RATE), dtype=np.float64) / SAMPLE_RATE
        frequency = 440.0 * 2.0 ** ((midi - 69.0) / 12.0)
        phase = TAU * frequency * time
        if instrument == "flute":
            phase += 0.10 * np.sin(TAU * 4.8 * time) * (1.0 - np.exp(-4.0 * time))
        sound = np.zeros(len(time), dtype=np.float64)
        for ratio, gain, decay in partials:
            sound += gain * np.sin(phase * ratio) * np.exp(-decay * time)
        rise = np.minimum(1.0, time / attack)
        fall = np.minimum(1.0, np.maximum(0.0, length - time) / release)
        return sound * np.sin(rise * math.pi / 2.0) ** 2 * np.sin(fall * math.pi / 2.0) ** 2

    def place(midi, start, length, gain, pan, instrument):
        samples = note(midi, length, instrument)
        offset = round(start * SAMPLE_RATE) % count
        first = min(len(samples), count - offset)
        gains = (gain * math.sqrt((1.0 - pan) * 0.5), gain * math.sqrt((1.0 + pan) * 0.5))
        for channel, channel_gain in zip((left, right), gains):
            channel[offset:offset + first] += samples[:first] * channel_gain
            tail = len(samples) - first
            if tail > 0:
                channel[:tail] += samples[first:] * channel_gain

    # D major, with a quiet E-minor bridge and a final A chord returning to D.
    chords = [
        (38, [62, 66, 69, 73]), (43, [55, 59, 62, 66]),
        (35, [59, 62, 66, 69]), (45, [57, 61, 64, 71]),
        (38, [62, 66, 69, 73]), (43, [55, 59, 62, 66]),
        (35, [59, 62, 66, 69]), (45, [57, 61, 64, 71]),
        (40, [59, 62, 64, 67]), (43, [55, 59, 62, 67]),
        (42, [57, 62, 66, 69]), (45, [57, 61, 64, 71]),
        (38, [62, 66, 69, 73]), (43, [55, 59, 62, 66]),
        (35, [59, 62, 66, 69]), (45, [57, 61, 64, 71]),
    ]
    melody = [
        [(0.0, 74, 1.5), (1.75, 76, 0.75), (2.75, 78, 1.0)],
        [(0.25, 78, 0.75), (1.25, 76, 0.75), (2.25, 74, 1.5)],
        [(0.0, 71, 1.0), (1.25, 74, 0.8), (2.25, 78, 1.4)],
        [(0.25, 76, 1.0), (1.5, 73, 0.75), (2.5, 69, 1.2)],
        [(0.25, 74, 0.75), (1.25, 76, 0.75), (2.25, 78, 0.75), (3.25, 81, 0.6)],
        [(0.25, 81, 0.9), (1.5, 78, 1.6), (3.25, 76, 0.65)],
        [(0.0, 74, 1.5), (1.75, 71, 0.7), (2.75, 69, 1.0)],
        [(0.0, 73, 0.75), (1.0, 76, 1.0), (2.25, 74, 1.3)],
        [(0.25, 71, 0.75), (1.25, 76, 1.0), (2.75, 78, 1.0)],
        [(0.25, 76, 0.75), (1.25, 74, 0.75), (2.25, 71, 1.5)],
        [(0.0, 69, 0.75), (1.0, 74, 0.75), (2.0, 78, 0.75), (3.0, 81, 0.75)],
        [(0.25, 78, 0.9), (1.5, 76, 0.9), (2.75, 73, 1.0)],
        [(0.0, 74, 1.5), (1.75, 76, 0.75), (2.75, 78, 1.0)],
        [(0.25, 78, 0.75), (1.25, 81, 0.75), (2.25, 83, 0.75), (3.25, 81, 0.6)],
        [(0.0, 78, 1.0), (1.25, 74, 1.0), (2.75, 71, 1.0)],
        [(0.0, 73, 0.9), (1.25, 76, 0.9), (2.75, 69, 1.1)],
    ]
    pattern = [(0.0, 0), (0.5, 2), (1.5, 1), (2.0, 3), (2.5, 2), (3.5, 1)]
    for bar, (bass, chord) in enumerate(chords):
        start = bar * 4.0 * beat
        place(bass, start, 2.7 * beat, 0.15, 0.0, "bass")
        place(bass + 7, start + 2.0 * beat, 1.8 * beat, 0.075, 0.0, "bass")
        for note_index, pitch in enumerate(chord[:3]):
            place(pitch - 12, start, 4.4 * beat, 0.026, (-0.22, 0.0, 0.22)[note_index], "pad")
        for index, (position, chord_index) in enumerate(pattern):
            place(chord[chord_index], start + position * beat, 1.65 * beat, 0.11, -0.33 if index % 2 == 0 else 0.33, "pluck")
        for position, pitch, length in melody[bar]:
            place(pitch, start + position * beat, length * beat, 0.24, -0.04, "flute")
        if bar in (1, 5, 9, 13):
            place(chord[2] + 12, start + 3.0 * beat, 2.4 * beat, 0.055, 0.40, "bell")
            place(chord[1] + 12, start + 3.5 * beat, 2.3 * beat, 0.038, -0.40, "bell")

    dry_left, dry_right = left.copy(), right.copy()
    for delay, gain in [(0.113, 0.15), (0.271, 0.09), (0.431, 0.055), (0.683, 0.028)]:
        offset = round(delay * SAMPLE_RATE)
        left += np.roll(dry_right, offset) * gain
        right += np.roll(dry_left, offset) * gain
    left -= np.mean(left)
    right -= np.mean(right)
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
    left, right = background_music()
    clips["ruins_music"] = write_clip("ruins_music", left, right)
    manifest = {
        "origin": "Original local composition and synthesis",
        "music": {"title": "Echoes Through the Leaves", "bpm": MUSIC_BPM, "bars": MUSIC_BARS, "beats_per_bar": 4, "key": "D major", "instruments": ["flute", "plucked strings", "soft bass", "warm pad", "celesta"]},
        "clips": clips,
    }
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"clips": len(clips), "bytes": sum(clip["bytes"] for clip in clips.values()), "output": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
