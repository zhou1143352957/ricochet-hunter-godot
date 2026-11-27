"""Subset the licensed Chinese font sources for the actual runtime copy."""
import json
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[3]
FONT_CACHE = ROOT / "art/source/font-cache"
FONT_OUT = ROOT / "assets/fonts"
text = (FONT_OUT / "subset-characters.txt").read_text(encoding="utf-8")
text += ''.join(path.read_text(encoding="utf-8") for path in (ROOT / "scripts").glob("*.gd"))
text += ''.join(chr(value) for value in range(32, 127))
characters = sorted(set(text))
report = {}
for filename, source, weight in [
    ("NotoSansSC-Regular.ttf", "noto-sans-sc.ttf", 400),
    ("NotoSansSC-Semibold.ttf", "noto-sans-sc.ttf", 600),
    ("NotoSerifSC-Semibold.ttf", "noto-serif-sc.ttf", 600),
]:
    font = TTFont(FONT_CACHE / source)
    missing = [ch for ch in characters if ord(ch) > 127 and ord(ch) not in font.getBestCmap() and ch not in '\t\n\r']
    if missing:
        raise ValueError(f"Font source is missing runtime glyphs: {filename}: {''.join(missing)}")
    font = instantiateVariableFont(font, {"wght": weight}, inplace=True)
    options = subset.Options()
    options.name_IDs = ['*']
    options.name_legacy = True
    options.name_languages = ['*']
    sub = subset.Subsetter(options=options)
    sub.populate(text=''.join(characters))
    sub.subset(font)
    output = FONT_OUT / filename
    font.save(output)
    report[filename] = {"bytes": output.stat().st_size, "source": str((FONT_CACHE / source).relative_to(ROOT)), "weight": weight, "missing_runtime_glyphs": 0}
(FONT_OUT / "subset-characters.txt").write_text(''.join(characters), encoding="utf-8")
(ROOT / "art/source/nightmarket/font-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report))
