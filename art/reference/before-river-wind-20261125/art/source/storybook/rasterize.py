"""Rasterize the authored vectors and publish the single 2D art manifest."""
import ast
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image
import resvg_py

SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[2]
OUTPUT = PROJECT / 'assets/illustration'
PREVIEWS = PROJECT / 'art/previews'
SCALE = 3
NAMES = ['arena', 'canopy', 'sprig', 'drifting_leaf', 'hero_idle', 'hero_draw_half', 'hero_draw', 'hero_release',
         'slime', 'slime_blink', 'golem', 'golem_blink', 'boss', 'boss_blink', 'barrel', 'pillar',
         'fx_fire', 'fx_ice', 'fx_storm', 'fx_spark']


def resource(name: str) -> str:
    return f'res://assets/illustration/{name}.png'


def build() -> None:
    records = []
    for script in SOURCE.glob('*.py'):
        ast.parse(script.read_text(), filename=str(script))
    for name in NAMES:
        source = SOURCE / f'{name}.svg'
        root = ET.fromstring(source.read_text())
        width, height = int(root.attrib['width']), int(root.attrib['height'])
        assert root.attrib['viewBox'] == f'0 0 {width} {height}', source
        tags = {node.tag.rsplit('}', 1)[-1] for node in root.iter()}
        assert not tags.intersection({'text', 'image', 'feTurbulence', 'feDisplacementMap', 'foreignObject'}), source
        zoom = 1 if name == 'pillar' else SCALE
        output = OUTPUT / f'{name}.png'
        output.write_bytes(resvg_py.svg_to_bytes(svg_path=str(source), zoom=zoom, skip_system_fonts=True))
        with Image.open(output) as image:
            assert image.size == (width * zoom, height * zoom)
            alpha = image.convert('RGBA').getchannel('A')
            bbox = alpha.getbbox()
            if name == 'arena':
                assert alpha.getextrema() == (255, 255), 'The background must cover the complete viewport.'
            if name == 'canopy':
                assert alpha.crop((36 * zoom, 156 * zoom, 444 * zoom, 624 * zoom)).getbbox() is None, 'Foreground must leave gameplay clear.'
        records.append({'name': name, 'source': str(source.relative_to(PROJECT)), 'runtime': str(output.relative_to(PROJECT)),
                        'canvas': [width, height], 'raster_scale': zoom, 'bytes': output.stat().st_size, 'alpha_bbox': bbox})
    characters = {'hunter': {'canvas': [160, 192], 'pivot': [80, 108], 'display_scale': 0.55, 'feet': [80, 174],
                              'frames': {action: resource(f'hero_{action}') for action in ['idle', 'draw_half', 'draw', 'release']}}}
    for kind in ['slime', 'golem', 'boss', 'barrel']:
        frames = {'idle': resource(kind)}
        if kind != 'barrel':
            frames['blink'] = resource(kind + '_blink')
        characters[kind] = {'canvas': [128, 128], 'pivot': [64, 64], 'frames': frames}
    manifest = {'version': 1, 'art_source': 'code', 'disclosure': 'code-drawn, no image model', 'viewport': [480, 800],
                'raster_scale': SCALE, 'background': resource('arena'), 'foreground': resource('canopy'), 'characters': characters,
                'wall': {'path': resource('pillar'), 'canvas': [64, 128], 'raster_scale': 1},
                'sprig': {'path': resource('sprig'), 'pivot': [24, 58]},
                'leaf': {'path': resource('drifting_leaf'), 'pivot': [12, 8]},
                'sprigs': [[15, 287, 0.52], [465, 344, 0.52], [12, 536, 0.55], [469, 607, 0.55], [30, 708, 0.7], [447, 704, 0.7]],
                'assets': records}
    (OUTPUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    (PREVIEWS / 'storybook-source-qa.json').write_text(json.dumps({'status': 'pass', 'renderer': 'resvg-py 0.5.0', 'art_source': 'code',
                                                                 'asset_count': len(records), 'files': records}, ensure_ascii=False, indent=2) + '\n')
    print(f'Rasterized {len(records)} authored illustrations; {sum(record["bytes"] for record in records):,} runtime PNG bytes.')


if __name__ == '__main__':
    build()
