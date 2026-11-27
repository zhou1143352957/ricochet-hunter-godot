"""Create original bronze, wood and paper-machine cues without external samples."""
import json
import math
import random
import wave
from pathlib import Path

RATE = 22050
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "assets/nightmarket/audio"
OUT.mkdir(parents=True, exist_ok=True)


def write(name, samples):
    peak = max(abs(value) for value in samples) or 1.0
    gain = min(1.0, 0.72 / peak)
    pcm = bytearray()
    for value in samples:
        sample = max(-32767, min(32767, round(value * gain * 32767)))
        pcm.extend(sample.to_bytes(2, "little", signed=True))
    with wave.open(str(OUT / f"{name}.wav"), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(pcm)


def add_tone(samples, at, length, frequency, amplitude, decay=6.0, metal=False):
    offset = int(at * RATE)
    for index in range(int(length * RATE)):
        if offset + index >= len(samples):
            break
        t = index / RATE
        envelope = min(1.0, t * 220.0) * math.exp(-decay * t / length)
        tone = math.sin(math.tau * frequency * t)
        if metal:
            tone += 0.34 * math.sin(math.tau * frequency * 2.76 * t)
            tone += 0.18 * math.sin(math.tau * frequency * 4.13 * t)
        else:
            tone += 0.18 * math.sin(math.tau * frequency * 2.0 * t)
        samples[offset + index] += amplitude * envelope * tone


def blank(length):
    return [0.0] * int(length * RATE)


rng = random.Random(27112026)
lever = blank(1.08)
for at in [0.0, 0.08, 0.18, 0.31, 0.49, 0.68, 0.82, 0.93]:
    add_tone(lever, at, 0.1, 95 + at * 80, 0.28, 7.0)
    add_tone(lever, at, 0.16, 590 + at * 140, 0.11, 9.0, True)
write("lever", lever)

for name, notes, length in [
    ("reward", [(0.0, 587.33), (0.09, 739.99), (0.18, 880.0)], 0.7),
    ("summon", [(0.0, 440.0), (0.09, 659.25)], 0.55),
    ("spell", [(0.0, 392.0), (0.07, 523.25), (0.14, 783.99)], 0.65),
    ("victory", [(0.0, 293.66), (0.17, 369.99), (0.34, 440.0), (0.59, 587.33), (0.79, 880.0)], 1.55),
    ("defeat", [(0.0, 293.66), (0.22, 220.0), (0.46, 146.83)], 1.4),
]:
    samples = blank(length)
    for at, frequency in notes:
        add_tone(samples, at, 0.55, frequency, 0.22, 5.0, True)
    write(name, samples)

for name, frequency, length in [("hit", 130.0, 0.19), ("camp", 72.0, 0.38)]:
    samples = blank(length)
    add_tone(samples, 0.0, length, frequency, 0.42, 7.0)
    add_tone(samples, 0.0, length * 0.6, frequency * 4.4, 0.12, 9.0, True)
    for index in range(len(samples)):
        t = index / RATE
        samples[index] += rng.uniform(-0.12, 0.12) * math.exp(-22 * t / length)
    write(name, samples)

music = blank(24.0)
melody = [293.66, 369.99, 440.0, 369.99, 293.66, 220.0, 246.94, 293.66,
          369.99, 440.0, 587.33, 440.0, 369.99, 293.66, 246.94, 220.0,
          293.66, 440.0, 369.99, 293.66, 246.94, 220.0, 246.94, 293.66,
          369.99, 440.0, 369.99, 293.66, 246.94, 220.0, 246.94, 293.66]
for index, frequency in enumerate(melody):
    add_tone(music, index * 0.75, 1.35, frequency, 0.12, 7.0)
    if index % 4 == 0:
        add_tone(music, index * 0.75, 2.7, 146.83 if index % 8 == 0 else 110.0, 0.065, 4.0)
# The loop's last pluck decays into silence at the same amplitude as its beginning.
for index in range(int(0.12 * RATE)):
    music[-index - 1] *= index / (0.12 * RATE)
write("nightmarket_loop", music)
(OUT / "manifest.json").write_text(json.dumps({
    "source": "original procedural audio", "sample_rate": RATE,
    "theme": "muted bronze chimes, lacquered wood, pentatonic plucked strings",
    "clips": ["lever", "reward", "summon", "spell", "hit", "camp", "victory", "defeat", "nightmarket_loop"]
}, indent=2), encoding="utf-8")
print(json.dumps({"output": str(OUT), "clips": 9}))
