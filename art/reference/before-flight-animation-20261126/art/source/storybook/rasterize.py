"""Rasterize the authored vectors and publish the single 2D art manifest."""
import ast
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageFilter
import resvg_py

SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[2]
OUTPUT = PROJECT / 'assets/illustration'
PREVIEWS = PROJECT / 'art/previews'
SCALE = 3
NAMES = ['drifting_leaf', 'hero_idle', 'hero_draw_half', 'hero_draw', 'hero_release',
         'slime', 'slime_blink', 'golem', 'golem_blink', 'boss', 'boss_blink', 'barrel',
         'fx_fire', 'fx_ice', 'fx_storm', 'fx_spark', 'river', 'bridge',
         'water_flow', 'fx_fire_trail', 'fx_ice_trail', 'fx_storm_arc', 'fx_impact',
         'stone_cap', 'stone_course', 'stone_base', 'stone_chip']


def resource(name: str) -> str:
    return f'res://assets/illustration/{name}.png'


def bake_flow_coordinates(centerline: list[list[float]]) -> tuple[dict, float]:
    """Store arc distance in RG and bank-to-bank position in B, without color conversion."""
    segments = []
    flow_length = 0.0
    for start, end in zip(centerline, centerline[1:]):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length_squared = dx * dx + dy * dy
        length = math.sqrt(length_squared)
        segments.append((start, dx, dy, length_squared, length, flow_length, end[2] - start[2]))
        flow_length += length
    with Image.open(OUTPUT / 'river.png') as river:
        mask = river.getchannel('A').resize((480, 800), Image.Resampling.LANCZOS)
        mask = mask.filter(ImageFilter.MaxFilter(9))
    coverage = mask.load()
    coordinates = Image.new('RGB', (480, 800), (0, 0, 128))
    pixels = coordinates.load()
    for y in range(800):
        for x in range(480):
            if coverage[x, y] == 0:
                continue
            point_x, point_y = x + 0.5, y + 0.5
            closest_distance = math.inf
            for start, dx, dy, length_squared, length, along, width_delta in segments:
                progress = max(0.0, min(1.0, ((point_x - start[0]) * dx + (point_y - start[1]) * dy) / length_squared))
                offset_x = point_x - start[0] - dx * progress
                offset_y = point_y - start[1] - dy * progress
                distance_squared = offset_x * offset_x + offset_y * offset_y
                if distance_squared >= closest_distance:
                    continue
                closest_distance = distance_squared
                distance = along + length * progress
                width = start[2] + width_delta * progress
                across = 0.5 + (-dy * offset_x + dx * offset_y) / (length * width)
            longitudinal = round(distance / flow_length * 65535)
            lateral = round(max(0.0, min(1.0, across)) * 255)
            pixels[x, y] = (longitudinal >> 8, longitudinal & 255, lateral)
    output = OUTPUT / 'river_coordinates.png'
    coordinates.save(output)
    record = {'name': 'river_coordinates', 'source': 'art/source/storybook/environment_layers.json',
              'runtime': str(output.relative_to(PROJECT)), 'canvas': [480, 800], 'raster_scale': 1,
              'runtime_size': [480, 800], 'bytes': output.stat().st_size, 'kind': 'flow-coordinate-data'}
    return record, flow_length


def build() -> None:
    records = []
    environment = json.loads((SOURCE / 'environment_layers.json').read_text())
    background_names = [Path(theme['background']).stem for theme in environment['themes'].values()]
    foreground_names = [Path(theme['foreground']).stem for theme in environment['themes'].values()]
    prop_names = [Path(asset['path']).stem for asset in environment['prop_assets'].values()]
    foliage_names = [Path(asset['path']).stem for asset in environment['foliage_assets'].values()]
    names = list(dict.fromkeys(NAMES + background_names + foreground_names + prop_names + foliage_names))
    for script in SOURCE.glob('*.py'):
        ast.parse(script.read_text(), filename=str(script))
    for name in names:
        source = SOURCE / f'{name}.svg'
        root = ET.fromstring(source.read_text())
        width, height = int(root.attrib['width']), int(root.attrib['height'])
        assert root.attrib['viewBox'] == f'0 0 {width} {height}', source
        tags = {node.tag.rsplit('}', 1)[-1] for node in root.iter()}
        assert not tags.intersection({'text', 'image', 'feTurbulence', 'feDisplacementMap', 'foreignObject'}), source
        zoom = 2 if name in background_names or name in foreground_names else SCALE
        output = OUTPUT / f'{name}.png'
        output.write_bytes(resvg_py.svg_to_bytes(svg_path=str(source), zoom=zoom, skip_system_fonts=True))
        with Image.open(output) as image:
            assert image.size == (width * zoom, height * zoom)
            alpha = image.convert('RGBA').getchannel('A')
            bbox = alpha.getbbox()
            source_bbox = bbox
            runtime_size = image.size
            assert bbox is not None, f'{name} must contain painted pixels.'
            if name in background_names:
                assert alpha.getextrema() == (255, 255), 'The background must cover the complete viewport.'
            if name in foreground_names:
                assert alpha.crop((22 * zoom, 96 * zoom, 458 * zoom, 644 * zoom)).getbbox() is None, 'Foreground must leave gameplay clear.'
                assert alpha.crop((196 * zoom, 624 * zoom, 284 * zoom, 731 * zoom)).getbbox() is None, 'Foreground must leave the complete hunter canvas clear.'
            if name == 'river':
                assert alpha.crop((22 * zoom, 96 * zoom, 458 * zoom, 644 * zoom)).getbbox() is None, 'The river must remain outside the collision field.'
                environment['river']['raster_scale'] = zoom
            if name in ['bridge', 'stone_cap', 'stone_course', 'stone_base']:
                # Export only the painted footprint so the runtime can align exact bounds.
                cropped = image.crop(source_bbox)
                cropped.save(output)
                runtime_size = cropped.size
                bbox = cropped.getchannel('A').getbbox()
                if name == 'bridge':
                    environment['bridge']['origin'] = [source_bbox[0] / zoom, source_bbox[1] / zoom]
                    environment['bridge']['raster_scale'] = zoom
        records.append({'name': name, 'source': str(source.relative_to(PROJECT)), 'runtime': str(output.relative_to(PROJECT)),
                        'canvas': [width, height], 'raster_scale': zoom, 'runtime_size': runtime_size,
                        'bytes': output.stat().st_size, 'source_alpha_bbox': source_bbox, 'alpha_bbox': bbox})
    coordinate_record, flow_length = bake_flow_coordinates(environment['river']['centerline'])
    records.append(coordinate_record)
    environment['river']['coordinates_path'] = resource('river_coordinates')
    environment['river']['reflection_path'] = resource('water_flow')
    environment['river']['flow_length'] = flow_length
    characters = {'hunter': {'canvas': [160, 192], 'pivot': [80, 108], 'display_scale': 0.55, 'feet': [80, 174],
                              'frames': {action: resource(f'hero_{action}') for action in ['idle', 'draw_half', 'draw', 'release']}}}
    for kind in ['slime', 'golem', 'boss', 'barrel']:
        frames = {'idle': resource(kind)}
        if kind != 'barrel':
            frames['blink'] = resource(kind + '_blink')
        characters[kind] = {'canvas': [128, 128], 'pivot': [64, 64], 'frames': frames}
    stone_parts = {kind: {'path': resource('stone_' + kind), 'raster_scale': SCALE}
                   for kind in ['cap', 'course', 'base']}
    manifest = {'version': 2, 'art_source': 'code', 'disclosure': 'code-drawn, no image model', 'viewport': [480, 800],
                'raster_scale': SCALE, 'characters': characters,
                'stones': {'parts': stone_parts, 'chip': resource('stone_chip')},
                'leaf': {'path': resource('drifting_leaf'), 'pivot': [12, 8]},
                'environment': environment,
                'assets': records}
    (OUTPUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    (PREVIEWS / 'storybook-source-qa.json').write_text(json.dumps({'status': 'pass', 'renderer': 'resvg-py 0.5.0', 'art_source': 'code',
                                                                 'asset_count': len(records), 'illustration_count': len(names),
                                                                 'coordinate_map_count': 1, 'files': records}, ensure_ascii=False, indent=2) + '\n')
    print(f'Rasterized {len(names)} authored illustrations and one river coordinate map; {sum(record["bytes"] for record in records):,} runtime PNG bytes.')


if __name__ == '__main__':
    build()
