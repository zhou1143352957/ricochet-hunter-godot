"""Rasterize the authored vectors and publish the single 2D art manifest."""
import ast
from io import BytesIO
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops, ImageFilter
import resvg_py

SOURCE = Path(__file__).resolve().parent
PROJECT = SOURCE.parents[2]
OUTPUT = PROJECT / 'assets/illustration'
PREVIEWS = PROJECT / 'art/previews'
SCALE = 3
NAMES = ['drifting_leaf', 'hero_idle', 'hero_draw_half', 'hero_draw', 'hero_release',
         'slime', 'slime_blink', 'golem', 'golem_blink', 'boss', 'boss_blink', 'barrel',
         'fx_fire', 'fx_ice', 'fx_storm', 'fx_spark', 'river', 'bridge',
         'water_flow', 'fx_impact',
         'stone_cap', 'stone_course', 'stone_base', 'stone_chip']


def resource(name: str) -> str:
    return f'res://assets/illustration/{name}.png'


def changed_pixels(before: Image.Image, after: Image.Image) -> int:
    difference = ImageChops.difference(before, after)
    strongest = difference.getchannel('R')
    for channel in ['G', 'B', 'A']:
        strongest = ImageChops.lighter(strongest, difference.getchannel(channel))
    return strongest.point(lambda value: 255 if value > 8 else 0).histogram()[255]


def bake_flight_animations() -> tuple[dict, list[dict]]:
    authored = json.loads((SOURCE / 'flight_animation.json').read_text())
    assert set(authored['animations']) == {'fire', 'ice', 'storm'}
    animations = {}
    records = []
    for element, spec in authored['animations'].items():
        width, height = spec['frame_size']
        zoom = spec['raster_scale']
        columns = spec['columns']
        count = spec['frame_count']
        pivot_x, pivot_y = spec['pivot']
        assert [width, height] == [128, 80] and [pivot_x, pivot_y] == [96, 40]
        assert count == len(spec['frames']) == 12 and columns == 4 and zoom == SCALE
        assert spec['fps'] == 18 and spec['display_scale'] == 0.75
        assert spec['path'] == resource(f'flight_{element}')
        frame_width, frame_height = width * zoom, height * zoom
        atlas = Image.new('RGBA', (frame_width * columns, frame_height * math.ceil(count / columns)))
        frames = []
        bounds = []
        for index, relative in enumerate(spec['frames']):
            source = PROJECT / relative
            root = ET.fromstring(source.read_text())
            assert (int(root.attrib['width']), int(root.attrib['height'])) == (width, height), source
            assert root.attrib['viewBox'] == f'0 0 {width} {height}', source
            assert root.attrib['data-anchor'] == f'{pivot_x} {pivot_y}', source
            tags = {node.tag.rsplit('}', 1)[-1] for node in root.iter()}
            assert not tags.intersection({'text', 'image', 'feTurbulence', 'feDisplacementMap', 'foreignObject'}), source
            raster = resvg_py.svg_to_bytes(svg_path=str(source), zoom=zoom, skip_system_fonts=True)
            with Image.open(BytesIO(raster)) as image:
                frame = image.convert('RGBA')
            assert frame.size == (frame_width, frame_height), source
            alpha = frame.getchannel('A')
            bbox = alpha.getbbox()
            assert bbox is not None, source
            margin = zoom * 2
            assert bbox[0] >= margin and bbox[1] >= margin and bbox[2] <= frame_width - margin and bbox[3] <= frame_height - margin, f'{source}: preserve the atlas filtering margin.'
            bounds.append(bbox)
            frames.append(frame)
            atlas.paste(frame, (index % columns * frame_width, index // columns * frame_height))
        core_box = ((pivot_x - 18) * zoom, (pivot_y - 20) * zoom,
                    (pivot_x + 24) * zoom, (pivot_y + 20) * zoom)
        full_changes = []
        core_changes = []
        for index, frame in enumerate(frames):
            previous = frames[(index - 1) % count]
            full_changes.append(changed_pixels(previous, frame))
            core_changes.append(changed_pixels(previous.crop(core_box), frame.crop(core_box)))
        assert min(full_changes) > 0 and min(core_changes) > 0, f'{element}: both the body and its motion must change between frames.'
        output = OUTPUT / f'flight_{element}.png'
        atlas.save(output)
        animations[element] = {key: spec[key] for key in [
            'path', 'frame_size', 'pivot', 'raster_scale', 'columns', 'frame_count', 'fps', 'display_scale']}
        records.append({'name': f'flight_{element}', 'source': 'art/source/storybook/flight_animation.json',
                        'runtime': str(output.relative_to(PROJECT)), 'kind': 'flight-animation-atlas',
                        'canvas': [width, height], 'raster_scale': zoom, 'runtime_size': list(atlas.size),
                        'frame_count': count, 'columns': columns, 'pivot': spec['pivot'],
                        'bytes': output.stat().st_size, 'frame_alpha_bboxes': bounds,
                        'consecutive_changed_pixels': full_changes, 'consecutive_core_changed_pixels': core_changes})
    return animations, records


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
    flight_animations, flight_records = bake_flight_animations()
    records.extend(flight_records)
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
                'raster_scale': SCALE, 'characters': characters, 'flight_animations': flight_animations,
                'stones': {'parts': stone_parts, 'chip': resource('stone_chip')},
                'leaf': {'path': resource('drifting_leaf'), 'pivot': [12, 8]},
                'environment': environment,
                'assets': records}
    (OUTPUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    (PREVIEWS / 'storybook-source-qa.json').write_text(json.dumps({'status': 'pass', 'renderer': 'resvg-py 0.5.0', 'art_source': 'code',
                                                                 'asset_count': len(records), 'illustration_count': len(names) + len(flight_records),
                                                                 'still_illustration_count': len(names), 'animation_atlas_count': len(flight_records),
                                                                 'animation_frame_count': sum(record['frame_count'] for record in flight_records),
                                                                 'coordinate_map_count': 1, 'files': records}, ensure_ascii=False, indent=2) + '\n')
    print(f'Rasterized {len(names)} still illustrations, {len(flight_records)} animation atlases and one river coordinate map; {sum(record["bytes"] for record in records):,} runtime PNG bytes.')


if __name__ == '__main__':
    build()
