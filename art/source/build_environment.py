"""Author the original Echo Ruins environment and its editable painted atlas."""

from pathlib import Path
import json
import math
import subprocess
import sys


ROOT = Path('/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot')
SOURCE = ROOT / 'art/source/environment.blend'
MODEL = ROOT / 'assets/models/environment.glb'
ATLAS = ROOT / 'art/source/environment_atlas.png'
PREVIEW = ROOT / 'art/previews/environment.png'
HANDPAINT_SOURCE = ROOT / 'art/source/handpaint'
GROUND_ART = HANDPAINT_SOURCE / 'courtyard.png'
THRESHOLD_ART = HANDPAINT_SOURCE / 'threshold.png'
DISTANT_ART = HANDPAINT_SOURCE / 'forest.png'
if '--ground-art' in sys.argv:
    GROUND_ART = Path(sys.argv[sys.argv.index('--ground-art') + 1]).resolve()
if '--threshold-art' in sys.argv:
    THRESHOLD_ART = Path(sys.argv[sys.argv.index('--threshold-art') + 1]).resolve()
if '--distant-art' in sys.argv:
    DISTANT_ART = Path(sys.argv[sys.argv.index('--distant-art') + 1]).resolve()
DETAIL_PREVIEW = ROOT / 'art/previews/environment-detail.png'
PAINTER_PYTHON = Path('/Users/zhoujie/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3')
ATLAS_SIZE = 2048
PIXEL_REGIONS = {
    'paving': (16, 16, 1232, 1448),
    'threshold': (16, 1472, 608, 1888),
    'frame': (1264, 16, 1648, 272),
    'column': (1664, 16, 2032, 272),
    'forest': (16, 1904, 1232, 2032),
    'distant': (1264, 288, 2032, 704),
    'crown': (1264, 720, 1648, 1120),
    'bark': (1664, 720, 2032, 1120),
    'leaf': (1264, 1136, 1648, 1520),
    'rock': (1664, 1136, 2032, 1520),
    'water': (624, 1472, 912, 1888),
    'gold': (928, 1472, 1232, 1680),
    'petal': (928, 1696, 1232, 1888),
    'endgrain': (1264, 1536, 1648, 1904),
    'mushroom': (1664, 1536, 2032, 1904),
    'canopy': (1264, 1920, 2032, 2032),
}
CROWN_PROFILES = {'crown': (16, 8, 1.0), 'canopy': (12, 6, 1.75)}


def paint_patch(image, points, hex_color, alpha, softness=0.012):
    from PIL import Image, ImageDraw, ImageFilter, ImageColor

    layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
    coords = [(int(x * image.width), int(y * image.height)) for x, y in points]
    ImageDraw.Draw(layer).polygon(coords, fill=(*ImageColor.getrgb(hex_color), alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(min(image.size) * softness))
    return Image.alpha_composite(image.convert('RGBA'), layer).convert('RGB')


def paint_stroke(image, points, hex_color, width, alpha=150, softness=0.004):
    from PIL import Image, ImageDraw, ImageFilter, ImageColor

    layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
    coords = [(int(x * image.width), int(y * image.height)) for x, y in points]
    ImageDraw.Draw(layer).line(coords, fill=(*ImageColor.getrgb(hex_color), alpha),
                               width=max(1, int(min(image.size) * width)), joint='curve')
    layer = layer.filter(ImageFilter.GaussianBlur(min(image.size) * softness))
    return Image.alpha_composite(image.convert('RGBA'), layer).convert('RGB')


def paint_material_board(size, kind):
    from PIL import Image, ImageDraw, ImageFilter

    bases = {
        'frame': '#80917D', 'column': '#80917D', 'forest': '#648264',
        'crown': '#5B845C', 'canopy': '#729361', 'bark': '#A58058', 'leaf': '#598462',
        'rock': '#829680', 'gold': '#E5B75D', 'petal': '#EEE5C9',
        'endgrain': '#A66B46', 'water': '#529398', 'mushroom': '#BD7857',
    }
    image = Image.new('RGB', (size[0] * 3, size[1] * 3), bases[kind])
    if kind in ('frame', 'column'):
        image = paint_patch(image, [(0.0, 0.67), (0.20, 0.59), (0.55, 0.73),
                                    (0.81, 0.68), (1.0, 0.86), (1.0, 1.0), (0.0, 1.0)],
                            '#425E53', 110, 0.018)
        image = paint_patch(image, [(0.0, 0.03), (0.31, 0.01), (0.51, 0.08),
                                    (0.78, 0.03), (1.0, 0.11), (0.82, 0.22), (0.35, 0.15)],
                            '#BDC7A7', 135, 0.018)
        image = paint_stroke(image, [(0.05, 0.10), (0.22, 0.085), (0.47, 0.10),
                                     (0.58, 0.085)], '#E0D8BA', 0.033, 195, 0.004)
        image = paint_stroke(image, [(0.04, 0.39), (0.12, 0.44), (0.16, 0.59)],
                            '#425E53', 0.025, 190, 0.003)
        image = paint_patch(image, [(0.74, 0.06), (0.90, 0.02), (1.0, 0.04),
                                    (1.0, 0.26), (0.91, 0.31), (0.85, 0.19), (0.76, 0.21)],
                            '#93A756', 185, 0.009)
        if kind == 'column':
            image = paint_stroke(image, [(0.44, 0.20), (0.41, 0.33), (0.45, 0.45)],
                                '#D5D9BD', 0.022, 165)
            image = paint_stroke(image, [(0.45, 0.45), (0.59, 0.46), (0.63, 0.55)],
                                '#425E53', 0.030, 170)
    elif kind == 'forest':
        for points, pigment, opacity in (
            ([(0.0, 0.06), (0.30, 0.0), (0.43, 0.15), (0.36, 0.38),
              (0.10, 0.49), (0.0, 0.35)], '#8CAA73', 85),
            ([(0.54, 0.28), (0.78, 0.17), (1.0, 0.24), (1.0, 0.62),
              (0.79, 0.58), (0.62, 0.43)], '#4B7564', 80),
            ([(0.01, 0.70), (0.27, 0.58), (0.47, 0.69), (0.58, 0.89),
              (0.49, 1.0), (0.03, 1.0)], '#7A9B70', 80),
            ([(0.60, 0.79), (0.79, 0.65), (1.0, 0.67), (1.0, 1.0),
              (0.69, 1.0)], '#547E69', 90),
        ):
            image = paint_patch(image, points, pigment, opacity, 0.065)
        image = paint_stroke(image, [(0.06, 0.57), (0.18, 0.53), (0.32, 0.56)],
                            '#94AA77', 0.042, 45, 0.020)
        image = paint_stroke(image, [(0.58, 0.10), (0.71, 0.08), (0.83, 0.13)],
                            '#94AA77', 0.047, 40, 0.024)
        # Authored tufts follow the ground's screen-oriented UVs and stay outside play.
        tufts = ((0.10, 0.18), (0.14, 0.38), (0.08, 0.59), (0.15, 0.73),
                 (0.87, 0.27), (0.92, 0.48), (0.85, 0.68),
                 (0.24, 0.86), (0.31, 0.91), (0.21, 0.96),
                 (0.72, 0.87), (0.78, 0.94), (0.64, 0.98))
        for cx, cy in tufts:
            for lean, pigment, height in ((-0.010, '#9AAF77', 0.020),
                                          (0.002, '#BDD08F', 0.026),
                                          (0.015, '#88A56D', 0.017)):
                image = paint_patch(image, [(cx - 0.003, cy),
                                            (cx + lean * 0.45, cy - height * 0.64),
                                            (cx + lean, cy - height),
                                            (cx + 0.006, cy - height * 0.27),
                                            (cx + 0.004, cy)],
                                    pigment, 205, 0.001)
    elif kind == 'crown':
        for points, pigment, opacity in (
            ([(0.0, 0.58), (0.15, 0.49), (0.39, 0.56), (0.56, 0.81),
              (0.47, 1.0), (0.0, 1.0)], '#356C5D', 90),
            ([(0.10, 0.10), (0.37, 0.04), (0.66, 0.16), (0.71, 0.40),
              (0.50, 0.49), (0.21, 0.34)], '#92AD70', 105),
            ([(0.59, 0.55), (0.77, 0.40), (1.0, 0.51), (1.0, 0.82),
              (0.72, 0.85)], '#568F68', 90),
        ):
            image = paint_patch(image, points, pigment, opacity + 30, 0.018)
        image = paint_stroke(image, [(0.18, 0.27), (0.30, 0.19), (0.48, 0.25)],
                            '#ACBC73', 0.067, 135, 0.006)
        image = paint_stroke(image, [(0.64, 0.67), (0.78, 0.60), (0.92, 0.69)],
                            '#96B26A', 0.070, 150, 0.008)
        image = paint_stroke(image, [(0.10, 0.66), (0.26, 0.61), (0.40, 0.67)],
                            '#305B42', 0.058, 145, 0.009)
    elif kind == 'canopy':
        image = paint_patch(image, [(0.0, 0.0), (1.0, 0.0), (1.0, 0.30),
                                    (0.89, 0.38), (0.76, 0.30), (0.63, 0.44),
                                    (0.48, 0.36), (0.33, 0.48), (0.18, 0.32),
                                    (0.0, 0.40)], '#B4C578', 205, 0.016)
        image = paint_patch(image, [(0.0, 0.71), (0.13, 0.57), (0.27, 0.70),
                                    (0.40, 0.62), (0.56, 0.78), (0.72, 0.57),
                                    (0.86, 0.67), (1.0, 0.54), (1.0, 1.0),
                                    (0.0, 1.0)], '#2B675D', 220, 0.018)
        image = paint_patch(image, [(0.57, 0.34), (0.73, 0.27), (0.87, 0.38),
                                    (1.0, 0.31), (1.0, 0.57), (0.83, 0.73),
                                    (0.68, 0.62)], '#50876A', 135, 0.012)
        # Ten authored leaf pairs make the small framing crowns read as foliage.
        leaf_groups = ((0.08, 0.27, -0.35, '#A4BA70'),
                       (0.20, 0.42, 0.20, '#95AF6B'),
                       (0.31, 0.22, -0.25, '#BDCE80'),
                       (0.43, 0.48, 0.42, '#8FAA6A'),
                       (0.54, 0.31, -0.38, '#B7C97A'),
                       (0.65, 0.46, 0.25, '#A4BD75'),
                       (0.74, 0.23, -0.25, '#C3D287'),
                       (0.80, 0.51, 0.33, '#9FB773'),
                       (0.88, 0.35, -0.38, '#B5C77A'),
                       (0.95, 0.58, 0.15, '#7EA36B'))
        leaf_shape = ((0, -0.11), (0.027, -0.062), (0.037, 0.006),
                      (0.018, 0.071), (0, 0.097), (-0.030, 0.030),
                      (-0.033, -0.049))
        for cx, cy, turn, pigment in leaf_groups:
            for offset, direction, scale in ((0.0, 1.0, 1.0), (0.043, -1.0, 0.80)):
                angle = turn * direction
                points = [(cx + offset + scale * (x * math.cos(angle) - y * 0.28 * math.sin(angle)),
                           cy + offset * 0.45 + scale * (x / 0.28 * math.sin(angle) + y * math.cos(angle)))
                          for x, y in leaf_shape]
                image = paint_patch(image, points, pigment, 210, 0.004)
    elif kind == 'bark':
        for points, pigment, width, opacity in (
            ([(0.12, 0.02), (0.17, 0.25), (0.13, 0.48), (0.20, 0.78), (0.18, 1.0)],
             '#594A36', 0.053, 165),
            ([(0.39, 0.0), (0.35, 0.28), (0.43, 0.55), (0.37, 0.76), (0.44, 1.0)],
             '#D3AA6B', 0.068, 150),
            ([(0.64, 0.0), (0.68, 0.26), (0.60, 0.51), (0.66, 0.71), (0.60, 1.0)],
             '#594A36', 0.036, 155),
            ([(0.86, 0.0), (0.80, 0.35), (0.87, 0.60), (0.82, 1.0)],
             '#D3AA6B', 0.046, 160),
        ):
            image = paint_stroke(image, points, pigment, width, opacity, 0.003)
        image = paint_patch(image, [(0.46, 0.58), (0.58, 0.53), (0.64, 0.65),
                                    (0.57, 0.78), (0.46, 0.74)], '#674B41', 80, 0.012)
    elif kind == 'leaf':
        image = paint_patch(image, [(0.28, 0.0), (0.73, 0.0), (0.75, 0.28),
                                    (0.58, 0.56), (0.36, 0.48)], '#9CB777', 115, 0.070)
        image = paint_patch(image, [(0.0, 0.73), (0.24, 0.61), (0.59, 0.76),
                                    (1.0, 0.67), (1.0, 1.0), (0.0, 1.0)], '#244F50', 90, 0.070)
        image = paint_stroke(image, [(0.50, 0.10), (0.48, 0.44), (0.50, 0.87)],
                            '#D1CE86', 0.035, 195, 0.003)
        for points in ([(0.22, 0.32), (0.48, 0.45)],
                       [(0.75, 0.38), (0.49, 0.54)],
                       [(0.27, 0.61), (0.50, 0.72)]):
            image = paint_stroke(image, points, '#BFCB82', 0.022, 135, 0.004)
    elif kind == 'rock':
        image = paint_patch(image, [(0.0, 0.0), (0.66, 0.0), (0.77, 0.23),
                                    (0.43, 0.41), (0.0, 0.35)], '#BBC5AE', 95, 0.050)
        image = paint_patch(image, [(0.53, 0.44), (0.70, 0.36), (1.0, 0.51),
                                    (1.0, 1.0), (0.51, 1.0)], '#456B71', 80, 0.040)
        image = paint_stroke(image, [(0.10, 0.44), (0.26, 0.56), (0.31, 0.75)],
                            '#375A69', 0.033, 105, 0.009)
        image = paint_patch(image, [(0.01, 0.05), (0.19, 0.0), (0.43, 0.06),
                                    (0.41, 0.15), (0.24, 0.27), (0.08, 0.21)],
                            '#7DAB68', 140, 0.020)
    elif kind == 'water':
        image = paint_patch(image, [(0.0, 0.0), (0.45, 0.0), (0.38, 0.28),
                                    (0.55, 0.55), (0.32, 0.80), (0.30, 1.0), (0.0, 1.0)],
                            '#79B9AB', 155, 0.025)
        image = paint_patch(image, [(0.69, 0.0), (1.0, 0.0), (1.0, 1.0),
                                    (0.66, 1.0), (0.72, 0.62), (0.61, 0.38)],
                            '#2D7582', 150, 0.032)
        for y in (0.18, 0.48, 0.80):
            image = paint_stroke(image, [(0.12, y), (0.31, y - 0.027), (0.58, y + 0.008)],
                                '#D2E4CE', 0.022, 175, 0.005)
    elif kind == 'mushroom':
        image = paint_patch(image, [(0.0, 0.0), (0.76, 0.0), (0.68, 0.27),
                                    (0.38, 0.38), (0.0, 0.29)], '#E0A16C', 160, 0.030)
        image = paint_patch(image, [(0.0, 0.72), (1.0, 0.66), (1.0, 1.0), (0.0, 1.0)],
                            '#805A4A', 165, 0.016)
        for cx, cy, rx, ry in ((0.27, 0.22, 0.065, 0.038), (0.65, 0.39, 0.087, 0.048),
                               (0.35, 0.57, 0.044, 0.032)):
            layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
            ImageDraw.Draw(layer).ellipse(((cx - rx) * image.width, (cy - ry) * image.height,
                                           (cx + rx) * image.width, (cy + ry) * image.height),
                                          fill=(238, 220, 168, 220))
            image = Image.alpha_composite(image.convert('RGBA'), layer).convert('RGB')
    elif kind == 'gold':
        image = paint_patch(image, [(0.0, 0.0), (0.63, 0.0), (0.48, 0.29),
                                    (0.10, 0.37)], '#FFD394', 95, 0.040)
        image = paint_patch(image, [(0.49, 0.58), (1.0, 0.46), (1.0, 1.0), (0.27, 1.0)],
                            '#AA793F', 70, 0.045)
        image = paint_stroke(image, [(0.21, 0.32), (0.51, 0.19), (0.79, 0.35)],
                            '#FFE4AD', 0.055, 150, 0.010)
    elif kind == 'petal':
        image = paint_patch(image, [(0.0, 0.0), (1.0, 0.0), (0.71, 0.53), (0.20, 0.55)],
                            '#FFF1DB', 100, 0.070)
        image = paint_stroke(image, [(0.50, 0.25), (0.44, 0.69), (0.50, 0.94)],
                            '#DBAF76', 0.038, 60, 0.012)
    else:
        for inset, color_text, width in ((0.08, '#DBAF76', 0.045),
                                         (0.22, '#674B41', 0.030),
                                         (0.37, '#DBAF76', 0.029)):
            layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(layer)
            box = (int(image.width * inset), int(image.height * inset),
                   int(image.width * (1 - inset)), int(image.height * (1 - inset)))
            draw.ellipse(box, outline=color_text, width=int(min(image.size) * width))
            layer = layer.filter(ImageFilter.GaussianBlur(min(image.size) * 0.006))
            image = Image.alpha_composite(image.convert('RGBA'), layer).convert('RGB')
        image = paint_stroke(image, [(0.46, 0.08), (0.44, 0.31), (0.53, 0.51)],
                            '#674B41', 0.033, 105, 0.010)
    return image.resize(size, Image.Resampling.LANCZOS)


def paint_atlas():
    from PIL import Image

    ground_art = Image.open(GROUND_ART).convert('RGB')
    threshold_art = Image.open(THRESHOLD_ART).convert('RGB')
    distant_art = Image.open(DISTANT_ART).convert('RGB')
    atlas = Image.new('RGB', (ATLAS_SIZE, ATLAS_SIZE), '#244F50')
    for kind, rect in PIXEL_REGIONS.items():
        size = (rect[2] - rect[0], rect[3] - rect[1])
        if kind == 'paving':
            board = ground_art.resize(size, Image.Resampling.LANCZOS)
        elif kind == 'threshold':
            board = threshold_art.resize(size, Image.Resampling.LANCZOS)
        elif kind == 'distant':
            board = distant_art.resize(size, Image.Resampling.LANCZOS)
        else:
            board = paint_material_board(size, kind)
        atlas.paste(board, (rect[0], rect[1]))
    atlas.save(ATLAS)
    print(json.dumps({'painted_atlas': str(ATLAS), 'size': [ATLAS_SIZE, ATLAS_SIZE],
                      'ground_art': str(GROUND_ART), 'threshold_art': str(THRESHOLD_ART),
                      'distant_art': str(DISTANT_ART),
                      'painted_boards': len(PIXEL_REGIONS)}))


if '--paint-atlas' in sys.argv:
    paint_atlas()
    raise SystemExit(0)


import bpy
from mathutils import Vector


PITCH_LENGTH = math.sqrt(340)
SIN_PITCH = 14 / PITCH_LENGTH
COS_PITCH = 12 / PITCH_LENGTH
PIXELS_PER_METRE = 50
FLOOR_MIN = (156 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FLOOR_MAX = (624 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FIELD_MIN = (-10 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FIELD_MAX = (824 - 400) / (PIXELS_PER_METRE * SIN_PITCH)
FIELD_HALF_WIDTH = 6.4

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
subprocess.run([str(PAINTER_PYTHON), str(Path(__file__)), '--paint-atlas',
                '--ground-art', str(GROUND_ART), '--threshold-art', str(THRESHOLD_ART),
                '--distant-art', str(DISTANT_ART)], check=True)
atlas = bpy.data.images.load(str(ATLAS), check_existing=False)
atlas.name = 'EchoRuins PaintedAtlas'
atlas.colorspace_settings.name = 'sRGB'
atlas.pack()


def linear_color(hex_color):
    value = hex_color.lstrip('#')
    srgb = [int(value[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    return tuple(channel / 12.92 if channel <= 0.04045
                 else ((channel + 0.055) / 1.055) ** 2.4 for channel in srgb) + (1.0,)


def world_location(x, z, height=0.0):
    return (x, -z, height)


def z_for_screen(screen_y, height=0.0):
    return ((screen_y - 400) / (PIXELS_PER_METRE * SIN_PITCH)
            + height * COS_PITCH / SIN_PITCH)


def map_uv(point, region):
    x0, y0, x1, y1 = PIXEL_REGIONS[region]
    # Sample inside the painted board; atlas padding is never used as pigment.
    return ((x0 + 1 + point[0] * (x1 - x0 - 2)) / ATLAS_SIZE,
            1 - (y1 - 1 - point[1] * (y1 - y0 - 2)) / ATLAS_SIZE)


def material(name, region):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1, 1, 1, 1)
    mat['atlas_region'] = region
    tree = mat.node_tree
    tree.nodes.clear()
    bsdf = tree.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.name = 'Painted Stone BSDF'
    bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
    bsdf.inputs['Roughness'].default_value = 0.88
    bsdf.inputs['Specular IOR Level'].default_value = 0.16
    output = tree.nodes.new('ShaderNodeOutputMaterial')
    uv = tree.nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    texture = tree.nodes.new('ShaderNodeTexImage')
    texture.image = atlas
    texture.interpolation = 'Linear'
    pigment = tree.nodes.new('ShaderNodeVertexColor')
    pigment.layer_name = 'Pigment'
    multiply = tree.nodes.new('ShaderNodeMixRGB')
    multiply.blend_type = 'MULTIPLY'
    multiply.inputs[0].default_value = 1
    tree.links.new(uv.outputs['UV'], texture.inputs['Vector'])
    tree.links.new(texture.outputs['Color'], multiply.inputs[1])
    tree.links.new(pigment.outputs['Color'], multiply.inputs[2])
    tree.links.new(multiply.outputs[0], bsdf.inputs['Base Color'])
    tree.links.new(bsdf.outputs[0], output.inputs['Surface'])
    return mat


MATS = {
    'stone': material('ENV_Stone_HandPaintFloor', 'paving'),
    'forest': material('ENV_Ground_PaintedForest', 'forest'),
    'distant': material('ENV_Distant_ForestBackdrop', 'distant'),
    'threshold': material('ENV_Ground_StoneThreshold', 'threshold'),
    'frame': material('ENV_Frame_SoftStone', 'frame'),
    'column': material('ENV_Architecture_BrokenColumn', 'column'),
    'crown': material('ENV_Foliage_PaintedCanopy', 'crown'),
    'bark': material('ENV_Foliage_PaintedBark', 'bark'),
    'endgrain': material('ENV_Architecture_WoodEndgrain', 'endgrain'),
    'leaf': material('ENV_Foliage_PaintedLeaf', 'leaf'),
    'rock': material('ENV_Rock_MossSurface', 'rock'),
    'petal': material('ENV_Flower_Cream', 'petal'),
    'gold': material('ENV_Flower_Gold', 'gold'),
    'water': material('ENV_Water_PaintedStream', 'water'),
    'mushroom': material('ENV_Fungi_WarmCaps', 'mushroom'),
    'canopy': material('ENV_Foliage_WarmFramingCanopy', 'canopy'),
}


def mesh_object(name, vertices, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def prepare_attributes(obj):
    for layer in list(obj.data.uv_layers):
        obj.data.uv_layers.remove(layer)
    uv = obj.data.uv_layers.new(name='UVMap')
    obj.data.uv_layers.active = uv
    uv.active_render = True
    pigment = obj.data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='CORNER')
    obj.data.color_attributes.active_color_index = 0
    for entry in pigment.data:
        entry.color = (1, 1, 1, 1)
    return uv


def finish_mesh(obj, projection='box'):
    uv = prepare_attributes(obj)
    coords = [vertex.co for vertex in obj.data.vertices]
    bounds = [(min(point[axis] for point in coords), max(point[axis] for point in coords))
              for axis in range(3)]
    angle_origin = (min(math.atan2(point.y, point.x) for point in coords
                        if abs(point.x) + abs(point.y) > 1e-8)
                    if projection == 'cylinder' else 0)
    for polygon in obj.data.polygons:
        region = obj.data.materials[polygon.material_index]['atlas_region']
        dominant = max(range(3), key=lambda axis: abs(polygon.normal[axis]))
        axes = [(1, 2), (0, 2), (0, 1)][dominant]
        angles = [(math.atan2(coords[obj.data.loops[index].vertex_index].y,
                              coords[obj.data.loops[index].vertex_index].x) - angle_origin) / math.tau
                  for index in polygon.loop_indices]
        seam = max(angles) - min(angles) > 0.5
        for loop_index, angle in zip(polygon.loop_indices, angles):
            point = coords[obj.data.loops[loop_index].vertex_index]
            if projection == 'cylinder' and dominant != 2:
                u = angle
                if seam and u < 0.5:
                    u += 1
                value = (u, (point.z - bounds[2][0]) / (bounds[2][1] - bounds[2][0]))
            else:
                value = tuple((point[axis] - bounds[axis][0]) /
                              (bounds[axis][1] - bounds[axis][0]) for axis in axes)
            uv.data[loop_index].uv = map_uv(value, region)
    return obj


def cuboid(name, point, dimensions, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=point)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new('Soft worn stone bevel', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 2
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    return finish_mesh(obj)


def rod(name, start, end, radius, top_radius=None, mat_key='bark', sides=10):
    direction = Vector(end) - Vector(start)
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=radius,
                                  radius2=radius if top_radius is None else top_radius,
                                  depth=direction.length)
    obj = bpy.context.object
    obj.name = name
    obj.location = (Vector(start) + Vector(end)) / 2
    obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    obj.data.materials.append(MATS[mat_key])
    if mat_key == 'bark':
        obj.data.materials.append(MATS['endgrain'])
        for polygon in obj.data.polygons:
            if abs(polygon.normal.z) > 0.95:
                polygon.material_index = 1
    return finish_mesh(obj, 'cylinder')


def empty(name, parent=None):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def join_group(name, parts, parent):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name
    scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    obj.parent = parent
    return obj


def build_ground(threshold_z):
    screen_rows = (156, 232, 300, 381, 464, 548, 624)
    cuts = (
        (-4.08, -1.18, 1.90, 4.08),
        (-4.08, -2.02, 0.76, 4.08),
        (-4.08, -0.70, 2.03, 4.08),
        (-4.08, -1.87, 0.91, 4.08),
        (-4.08, -0.63, 1.56, 4.08),
        (-4.08, -2.26, 0.70, 4.08),
    )
    rectangles = []
    for row, (near, far) in enumerate(zip(screen_rows, screen_rows[1:])):
        for column in range(3):
            rectangles.append((cuts[row][column], cuts[row][column + 1],
                               z_for_screen(near), z_for_screen(far),
                               0, 'paving'))
    patch = (-1.05, 1.05, threshold_z - 0.55, threshold_z + 0.55)
    rectangles += [
        (-FIELD_HALF_WIDTH, -4.08, FIELD_MIN, FIELD_MAX, 1, 'forest'),
        (4.08, FIELD_HALF_WIDTH, FIELD_MIN, FIELD_MAX, 1, 'forest'),
        (-4.08, 4.08, FIELD_MIN, FLOOR_MIN, 1, 'forest'),
        (-4.08, patch[0], FLOOR_MAX, patch[2], 1, 'forest'),
        (patch[1], 4.08, FLOOR_MAX, patch[2], 1, 'forest'),
        (patch[0], patch[1], FLOOR_MAX, patch[2], 2, 'threshold'),
        (-4.08, patch[0], patch[2], patch[3], 1, 'forest'),
        (patch[1], 4.08, patch[2], patch[3], 1, 'forest'),
        (-4.08, 4.08, patch[3], FIELD_MAX, 1, 'forest'),
        (patch[0], patch[1], patch[2], patch[3], 2, 'threshold'),
    ]
    corners = {(round(x, 8), round(z, 8))
               for x0, x1, z0, z1, *_ in rectangles
               for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))}
    vertices, faces, face_data = [], [], []
    indices = {}

    def index_for(point):
        key = tuple(round(axis, 8) for axis in point)
        if key not in indices:
            indices[key] = len(vertices)
            vertices.append(world_location(*key))
        return indices[key]

    for x0, x1, z0, z1, material_index, region in rectangles:
        boundary = []
        for axis, fixed, low, high, reverse in (
            (0, z0, x0, x1, False), (1, x1, z0, z1, False),
            (0, z1, x0, x1, True), (1, x0, z0, z1, True),
        ):
            edge = [point for point in corners
                    if abs(point[1 - axis] - fixed) < 1e-7
                    and low - 1e-7 <= point[axis] <= high + 1e-7]
            edge.sort(key=lambda point: point[axis], reverse=reverse)
            boundary.extend(edge[:-1])
        centre = index_for(((x0 + x1) / 2, (z0 + z1) / 2))
        for i, point in enumerate(boundary):
            # Logical x/z maps to Blender x/-y and reverses winding.
            faces.append((centre, index_for(boundary[(i + 1) % len(boundary)]),
                          index_for(point)))
            face_data.append((material_index, region))
    obj = mesh_object('EchoRuinsSharedGround', vertices, faces, MATS['stone'])
    obj.data.materials.append(MATS['forest'])
    obj.data.materials.append(MATS['threshold'])
    uv = prepare_attributes(obj)
    board_index = obj.data.attributes.new(name='PaintBoard', type='INT', domain='FACE')
    for polygon, data in zip(obj.data.polygons, face_data):
        material_index, region = data
        polygon.material_index = material_index
        board_index.data[polygon.index].value = list(PIXEL_REGIONS).index(region)
        for loop_index in polygon.loop_indices:
            point = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            if material_index == 1:
                value = ((point.x + FIELD_HALF_WIDTH) / (2 * FIELD_HALF_WIDTH),
                         1 - (-point.y - FIELD_MIN) / (FIELD_MAX - FIELD_MIN))
            elif material_index == 0:
                value = ((point.x + 4.08) / 8.16,
                         1 - (-point.y - FLOOR_MIN) / (FLOOR_MAX - FLOOR_MIN))
            else:
                value = ((point.x - patch[0]) / (patch[1] - patch[0]),
                         1 - (-point.y - FLOOR_MAX) / (patch[3] - FLOOR_MAX))
            uv.data[loop_index].uv = map_uv(value, region)
    obj['ground_topology_cells'] = 18
    obj['hunter_stone_patch_bounds'] = patch
    obj['coplanar_ground_layers'] = 1
    obj['shared_topology'] = 'Rectangle boundaries share every inserted edge vertex'
    return obj


def frame_piece(name, start, end, outward):
    # The inner bevel begins on the floor. The near curb stays outside its screen edge.
    profile = ((0, 0), (0.09, 0.045), (0.20, 0.14), (0.32, 0.14),
               (0.39, 0.075), (0.39, -0.055), (0, -0.055))
    vertices = []
    for point in (start, end):
        vertices += [world_location(point[0] + outward[0] * distance,
                                    point[1] + outward[1] * distance, height)
                     for distance, height in profile]
    count = len(profile)
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(index, (index + 1) % count, (index + 1) % count + count, index + count)
              for index in range(count)]
    obj = mesh_object(name, vertices, faces, MATS['frame'])
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.select_set(False)
    modifier = obj.modifiers.new('Worn stone corner rounding', 'BEVEL')
    modifier.width = 0.018
    modifier.segments = 2
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    return finish_mesh(obj)


def broken_column(name, point, height):
    sides = 12
    levels = ((0.0, 0.34), (0.10, 0.34), (0.16, 0.26),
              (height - 0.14, 0.255), (height, 0.26))
    offsets = (0.01, 0.065, 0.07, 0.018, -0.04, -0.055,
               -0.015, 0.025, -0.025, -0.07, -0.015, 0.04)
    vertices = []
    for ring, (z, radius) in enumerate(levels):
        for index in range(sides):
            angle = math.tau * index / sides
            vertices.append((radius * math.cos(angle), radius * math.sin(angle),
                             z + (offsets[index] if ring == len(levels) - 1 else 0)))
    vertices += [(0, 0, 0), (0, 0, height - 0.015)]
    faces = []
    for ring in range(len(levels) - 1):
        for index in range(sides):
            a = ring * sides + index
            b = ring * sides + (index + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    for index in range(sides):
        faces += [(len(vertices) - 2, (index + 1) % sides, index),
                  (len(vertices) - 1, (len(levels) - 1) * sides + index,
                   (len(levels) - 1) * sides + (index + 1) % sides)]
    obj = mesh_object(name, vertices, faces, MATS['column'])
    obj.location = point
    return finish_mesh(obj, 'cylinder')


def crown_blob(name, point, radii, phase, *, region='crown'):
    segments, rings, lobe_gain = CROWN_PROFILES[region]
    vertices = [(0, 0, radii[2])]
    source_uv = [(0.5, 1)]
    for ring in range(1, rings):
        phi = math.pi * ring / rings
        for index in range(segments):
            theta = math.tau * index / segments
            lobes = (1 + 0.070 * lobe_gain * math.cos(3 * theta + phase)
                     + 0.035 * lobe_gain * math.sin(5 * theta - phi))
            radial = math.sin(phi) * lobes
            vertices.append((radii[0] * radial * math.cos(theta),
                             radii[1] * radial * math.sin(theta),
                             radii[2] * math.cos(phi)
                             + 0.06 * lobe_gain * math.sin(theta + phase) * math.sin(phi)))
            source_uv.append((index / segments, 1 - ring / rings))
    bottom = len(vertices)
    vertices.append((0, 0, -radii[2]))
    source_uv.append((0.5, 0))
    faces = []
    for index in range(segments):
        faces.append((0, 1 + index, 1 + (index + 1) % segments))
    for ring in range(rings - 2):
        for index in range(segments):
            a = 1 + ring * segments + index
            b = 1 + ring * segments + (index + 1) % segments
            faces.append((a, a + segments, b + segments, b))
    for index in range(segments):
        a = 1 + (rings - 2) * segments + index
        b = 1 + (rings - 2) * segments + (index + 1) % segments
        faces.append((a, bottom, b))
    obj = mesh_object(name, vertices, faces, MATS[region])
    obj.location = point
    uv = prepare_attributes(obj)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
        values = [source_uv[index] for index in polygon.vertices]
        seam = max(value[0] for value in values) - min(value[0] for value in values) > 0.5
        non_pole_u = [u + (1 if seam and u < 0.5 else 0)
                      for index, (u, v) in zip(polygon.vertices, values) if index not in (0, bottom)]
        for loop_index, (u, v) in zip(polygon.loop_indices, values):
            index = obj.data.loops[loop_index].vertex_index
            if index in (0, bottom):
                u = sum(non_pole_u) / len(non_pole_u)
            elif seam and u < 0.5:
                u += 1
            uv.data[loop_index].uv = map_uv((u, v), region)
    return obj


def leaf_blade(name, point, length, width, turn, lift):
    vertices = [(-width * 0.25, 0, 0), (width * 0.25, 0, 0),
                (-width * 0.5, length * 0.43, lift * 0.52),
                (width * 0.5, length * 0.43, lift * 0.52),
                (0, length, lift), (0, length * 0.42, lift * 0.52 + 0.035),
                (0, length * 0.43, lift * 0.52 - 0.025)]
    faces = [(0, 1, 5), (0, 5, 2), (1, 3, 5), (2, 5, 4),
             (5, 3, 4), (1, 0, 6), (0, 2, 6), (3, 1, 6),
             (6, 2, 4), (3, 6, 4)]
    obj = mesh_object(name, vertices, faces, MATS['leaf'])
    obj.location = point
    obj.rotation_euler.z = turn
    return finish_mesh(obj)


def flower_petal(name, point, turn):
    vertices = [(-0.035, 0, 0), (0.035, 0, 0), (0.07, 0.10, 0.015),
                (0.04, 0.165, 0.0), (-0.04, 0.165, 0.0),
                (-0.07, 0.10, 0.015), (0, 0.085, 0.04), (0, 0.085, -0.02)]
    faces = [(i, (i + 1) % 6, 6) for i in range(6)]
    faces += [((i + 1) % 6, i, 7) for i in range(6)]
    obj = mesh_object(name, vertices, faces, MATS['petal'])
    obj.location = point
    obj.rotation_euler.z = turn
    return finish_mesh(obj)


def fern_frond(point, turn, length, lift):
    axis = Vector((math.sin(turn), math.cos(turn), 0))
    lateral = Vector((math.cos(turn), -math.sin(turn), 0))
    base = Vector(point)
    pieces = []
    stalk = [base + axis * length * t + Vector((0, 0, lift * math.sin(t * math.pi / 2)))
             for t in (0.0, 0.45, 1.0)]
    for start, end in zip(stalk, stalk[1:]):
        pieces.append(rod('Fern arched stem', start, end, 0.008, 0.004, 'leaf', 6))
    for tier in range(4):
        t = 0.18 + tier * 0.18
        start = base + axis * length * t + Vector((0, 0, lift * math.sin(t * math.pi / 2)))
        for side in (-1, 1):
            direction = axis * 0.36 + lateral * side
            leaf_length = length * (0.31 - tier * 0.035)
            pieces.append(leaf_blade('Fern paired leaflet', start, leaf_length,
                                     leaf_length * 0.40,
                                     math.atan2(-direction.x, direction.y), 0.055))
    pieces.append(leaf_blade('Fern tapered tip', stalk[-2], length * 0.30,
                             length * 0.12, -turn, lift * 0.22))
    return pieces


def mushroom_cap(point, radius, height):
    sides = 12
    profile = ((0.0, height), (0.55 * radius, height * 0.91),
               (radius, height * 0.52), (radius * 0.94, height * 0.34),
               (radius * 0.34, height * 0.31))
    vertices = []
    for ring, (width, z) in enumerate(profile):
        for i in range(sides):
            angle = i * math.tau / sides
            vertices.append((width * math.cos(angle), width * math.sin(angle),
                             z + 0.008 * math.cos(angle * 3) * (ring > 0)))
    faces = [(r * sides + i, r * sides + (i + 1) % sides,
              (r + 1) * sides + (i + 1) % sides, (r + 1) * sides + i)
             for r in range(len(profile) - 1) for i in range(sides)]
    faces.append(tuple(reversed(range((len(profile) - 1) * sides, len(profile) * sides))))
    obj = mesh_object('Rounded woodland mushroom cap', vertices, faces, MATS['mushroom'])
    obj.location = point
    for face in obj.data.polygons:
        face.use_smooth = True
    return finish_mesh(obj)


def stream_strip(side):
    steps = 26
    vertices, faces, coordinates = [], [], []
    for i in range(steps + 1):
        t = i / steps
        z = FIELD_MIN + (FIELD_MAX - FIELD_MIN) * t
        drift = 0.040 * math.sin(t * math.tau * 1.25 + side * 0.7)
        width = 0.34 + 0.045 * math.sin(t * math.tau * 2.0)
        for u in (0.0, 0.5, 1.0):
            vertices.append(world_location(side * (4.53 + drift + width * u), z, 0.014))
            coordinates.append((u, t))
        if i:
            for band in range(2):
                a = (i - 1) * 3 + band
                face = (a, a + 1, a + 4, a + 3)
                faces.append(tuple(reversed(face)) if side == 1 else face)
    obj = mesh_object('Forest side stream', vertices, faces, MATS['water'])
    uv = prepare_attributes(obj)
    for face in obj.data.polygons:
        for loop in face.loop_indices:
            uv.data[loop].uv = map_uv(coordinates[obj.data.loops[loop].vertex_index], 'water')
    return obj


def light_ribbon(name, start, end, start_width, end_width):
    vertices = []
    for x, y, height, width in ((*start, start_width), (*end, end_width)):
        vertices += [world_location(x - width / 2, z_for_screen(y, height), height),
                     world_location(x + width / 2, z_for_screen(y, height), height)]
    mat = material('ENV_Light_WarmForestRay', 'petal')
    bsdf = mat.node_tree.nodes.get('Painted Stone BSDF')
    bsdf.inputs['Base Color'].default_value = linear_color('#F2DEAD')
    bsdf.inputs['Alpha'].default_value = 0.045
    obj = mesh_object(name, vertices, [(0, 1, 3, 2)], mat)
    uv = prepare_attributes(obj)
    for loop, coordinate in zip(obj.data.polygons[0].loop_indices,
                                ((0, 1), (1, 1), (1, 0), (0, 0))):
        uv.data[loop].uv = coordinate
    return obj


def distant_forest():
    # The authored painting occupies only the distant band above the playfield.
    centre_y, centre_h = 70.5, 2.8
    centre_z = z_for_screen(centre_y, centre_h)
    vertices = []
    for x, screen_y in ((-4.8, -10), (4.8, -10), (4.8, 151), (-4.8, 151)):
        offset = (screen_y - centre_y) / PIXELS_PER_METRE
        vertices.append((x, -centre_z - offset * SIN_PITCH,
                         centre_h - offset * COS_PITCH))
    tree = MATS['distant'].node_tree
    bsdf = next(node for node in tree.nodes if node.bl_idname == 'ShaderNodeBsdfPrincipled')
    pigment = bsdf.inputs['Base Color'].links[0].from_node
    output = next(node for node in tree.nodes if node.bl_idname == 'ShaderNodeOutputMaterial')
    emission = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(pigment.outputs[0], emission.inputs['Color'])
    tree.links.new(emission.outputs[0], output.inputs['Surface'])
    tree.nodes.remove(bsdf)
    obj = mesh_object('DistantForestPainting', vertices, [(3, 2, 1, 0)], MATS['distant'])
    uv = prepare_attributes(obj)
    coordinates = ((0, 1), (1, 1), (1, 0), (0, 0))
    for loop in obj.data.polygons[0].loop_indices:
        uv.data[loop].uv = map_uv(coordinates[obj.data.loops[loop].vertex_index], 'distant')
    obj['screen_band'] = (-10, 151)
    return obj


root_node = empty('EchoRuinsEnvironment')
root_node['art_direction'] = 'Original hand-painted forest ruins'
wind_crown = empty('Wind_CedarCrown', root_node)
wind_fern = empty('Wind_Fern', root_node)
wind_flower = empty('Wind_Flower', root_node)
manifest = json.loads((ROOT / 'assets/models/manifest.json').read_text())
hunter_center = next(asset['center_y'] for asset in manifest['assets'] if asset['asset'] == 'hunter') * 0.95
threshold_z = z_for_screen(678, hunter_center)
ground = build_ground(threshold_z)
ground.parent = root_node
shipping_meshes = [ground]

frame_parts = []
side_cuts = (FLOOR_MIN, z_for_screen(252), z_for_screen(367),
             z_for_screen(497), FLOOR_MAX)
for side in (-1, 1):
    for index, (near, far) in enumerate(zip(side_cuts, side_cuts[1:])):
        frame_parts.append(frame_piece('Stone side block', (side * 4.08, near + 0.004),
                                       (side * 4.08, far - 0.004), (side, 0)))
for x0, x1 in ((-4.08, -0.012), (0.012, 4.08)):
    frame_parts.append(frame_piece('Far stone lintel', (x0, FLOOR_MIN), (x1, FLOOR_MIN), (0, -1)))
for x0, x1 in ((-4.08, -1.12), (1.12, 4.08)):
    frame_parts.append(frame_piece('Entrance stone curb', (x0, FLOOR_MAX), (x1, FLOOR_MAX), (0, 1)))
shipping_meshes.append(join_group('RuinLowStoneFrame', frame_parts, root_node))

column_parts = []
for index, (x, screen_y, height) in enumerate(((-4.90, 329, 0.86), (4.83, 231, 1.06),
                                               (-4.77, 558, 0.66), (4.88, 473, 0.78))):
    column_parts.append(broken_column('Broken column ' + str(index),
                                     world_location(x, z_for_screen(screen_y, height * 0.4)), height))
shipping_meshes.append(join_group('BrokenForestColumns', column_parts, root_node))

wood_parts, crown_parts = [], []
tree_specs = ((-5.12, 86, 1.25), (5.12, 86, 1.28),
              (-5.18, 302, 1.05), (5.20, 345, 1.06),
              (-5.20, 505, 1.07), (5.19, 531, 1.08),
              (-4.98, 704, 1.04), (5.04, 714, 1.03))
clusters = ((0.10, 0.02, 0.38, 0.64, 0.67, 0.64),
            (0.36, 0.20, 0.03, 0.58, 0.56, 0.49),
            (-0.22, -0.25, -0.09, 0.55, 0.56, 0.50))
for index, (x, screen_y, scale) in enumerate(tree_specs):
    side = -1 if x < 0 else 1
    centre_height = 2.65 * scale
    base_z = z_for_screen(screen_y, centre_height)
    wood_parts.append(rod('Worn forest trunk', world_location(x, base_z),
                          world_location(x + side * 0.075, base_z, centre_height), 0.30 * scale, 0.15 * scale))
    for branch in (-1, 1):
        wood_parts.append(rod('Tree reaching branch',
                              world_location(x, base_z, centre_height * 0.56),
                              world_location(x + branch * 0.34 * scale, base_z - 0.08,
                                             centre_height * 0.91), 0.11 * scale, 0.045 * scale))
    for root_side in (-1, 1):
        points = [world_location(x, base_z, 0.17),
                  world_location(x - side * 0.24, base_z + root_side * 0.22, 0.11),
                  world_location(x - side * 0.43, base_z + root_side * 0.53, 0.06),
                  world_location(x - side * 0.51, base_z + root_side * 0.75, 0.027)]
        for segment, (start, end) in enumerate(zip(points, points[1:])):
            wood_parts.append(rod('Exposed tapering forest root', start, end,
                                   0.095 - segment * 0.025, 0.070 - segment * 0.021,
                                   sides=8))
    for cluster, (dx, dz, dh, rx, rz, rh) in enumerate(clusters):
        crown_parts.append(crown_blob('Authored foliage volume',
                                      world_location(x + side * dx * scale, base_z + dz * scale,
                                                     centre_height + dh * scale),
                                      (rx * scale, rz * scale, rh * scale), index * 0.8 + cluster))
    if index < 2:
        canopy_z = z_for_screen(63, centre_height)
        framing_clusters = ((-0.43, 0.06, -0.06, 0.58, 0.49, 0.38),
                            (0.04, -0.07, 0.18, 0.65, 0.43, 0.44),
                            (0.49, 0.03, -0.04, 0.46, 0.40, 0.32))
        for cluster, (dx, dz, dh, rx, rz, rh) in enumerate(framing_clusters):
            point = world_location(side * (3.24 + dx), canopy_z + dz, centre_height + dh)
            crown_parts.append(crown_blob('Framing canopy leaf cluster', point,
                                          (rx, rz, rh), index * 1.3 + cluster * 1.7,
                                          region='canopy'))
            for edge in (-1, 1):
                leaf_point = (point[0] + edge * rx * 0.50, point[1] - rz * 0.71,
                              point[2] + rh * 0.10)
                crown_parts.append(leaf_blade('Framing canopy silhouette leaf', leaf_point,
                                              0.31 + cluster * 0.035, 0.18 + cluster * 0.018,
                                              math.pi + edge * (0.48 + cluster * 0.08), 0.045))
        wood_parts.append(rod('Canopy inward reaching bough',
                              world_location(x, base_z, centre_height * 0.75),
                              world_location(side * 3.20, z_for_screen(68, centre_height),
                                             centre_height), 0.12, 0.065))
for x, screen_y, turn in ((-4.97, 487, 0.35), (5.13, 622, -0.42)):
    z = z_for_screen(screen_y, 0.17)
    wood_parts.append(rod('Fallen carved wood', world_location(x - 0.12, z - 0.42, 0.16),
                          world_location(x + 0.20, z + 0.38, 0.20), 0.15, 0.12))
shipping_meshes.append(join_group('ForestWarmWood', wood_parts, root_node))
shipping_meshes.append(join_group('ForestPaintedCrowns', crown_parts, wind_crown))

shadow_leaves = []
for cluster, (x, y) in enumerate(((-3.34, 240), (-2.44, 414), (-2.89, 579), (0.55, 121))):
    for leaf in range(5):
        point = world_location(x + (leaf % 3) * 0.24, z_for_screen(y + (leaf // 3) * 12, 3.1), 3.1)
        shadow_leaves.append(leaf_blade('Overhead canopy shadow leaf', point,
                                        0.40 + leaf * 0.035, 0.23,
                                        cluster * 0.92 + (leaf - 2) * 0.59, 0.04))
shadow_canopy = join_group('OverheadCanopyShadowLeaves', shadow_leaves, wind_crown)
shadow_canopy.visible_camera = False
shipping_meshes.append(shadow_canopy)

rock_parts = []
for index, (x, screen_y, size) in enumerate(((-4.96, 272, 0.35), (5.02, 407, 0.40),
                                              (-5.04, 611, 0.40), (4.97, 674, 0.36),
                                              (-5.31, 363, 0.27), (5.18, 580, 0.27),
                                              (-4.98, 148, 0.27), (4.99, 157, 0.25),
                                              (-4.90, 441, 0.20), (4.95, 258, 0.23))):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    obj = bpy.context.object
    obj.name = 'Soft moss stone ' + str(index)
    for vertex in obj.data.vertices:
        p = vertex.co
        shape = 1 + 0.09 * p.x * p.y - 0.055 * p.y * p.z
        p.x *= size * shape
        p.y *= size * 1.3 * shape
        p.z *= size * 0.63
    obj.location = world_location(x, z_for_screen(screen_y, size * 0.4), size * 0.40)
    obj.data.materials.append(MATS['rock'])
    rock_parts.append(finish_mesh(obj))
shipping_meshes.append(join_group('MossBoundaryRocks', rock_parts, root_node))

leaf_parts = []
for index, (x, screen_y) in enumerate(((-4.94, 234), (4.95, 327), (-4.97, 452),
                                       (4.99, 594), (-4.98, 706), (4.99, 724),
                                       (-4.92, 365), (4.95, 498), (-4.92, 557),
                                       (4.95, 213), (-3.13, 140), (3.05, 143))):
    point = world_location(x, z_for_screen(screen_y, 0.12), 0.035)
    for frond in range(3):
        leaf_parts += fern_frond(point, (frond - 1) * 0.72 + (0.0 if index >= 10 else index * 1.13),
                                 0.39 + frond * 0.055, 0.27 + frond * 0.035)
    for leaf in range(3):
        leaf_parts.append(leaf_blade('Broad understory painted leaf', point,
                                     0.31 + leaf * 0.028, 0.19,
                                     (leaf - 1) * 0.8 + (0.0 if index >= 10 else index * 0.76),
                                     0.19 + 0.035 * leaf))
shipping_meshes.append(join_group('FernLeafClusters', leaf_parts, wind_fern))

flower_parts = []
for index, (x, screen_y) in enumerate(((-4.85, 582), (4.81, 429), (5.02, 727))):
    for bloom in range(2):
        z = z_for_screen(screen_y, 0.3) + bloom * 0.20
        px = x + bloom * 0.13
        flower_parts.append(rod('Wildflower stem', world_location(px, z),
                                world_location(px, z, 0.27 + bloom * 0.045),
                                0.014, 0.010, 'leaf', 6))
        centre = world_location(px, z, 0.27 + bloom * 0.045)
        for petal in range(5):
            flower_parts.append(flower_petal('Painted cream petal', centre, math.tau * petal / 5))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=0.050,
                                          location=(centre[0], centre[1], centre[2] + 0.012))
        obj = bpy.context.object
        obj.name = 'Gold pollen centre'
        obj.scale.z = 0.55
        obj.data.materials.append(MATS['gold'])
        flower_parts.append(finish_mesh(obj))
shipping_meshes.append(join_group('FlowerHeads', flower_parts, wind_flower))

fungi = []
for x, screen_y in ((-4.96, 302), (4.93, 446), (-4.92, 639), (4.97, 713)):
    for bloom in range(3):
        radius = 0.11 + bloom * 0.032
        height = 0.16 + bloom * 0.055
        z = z_for_screen(screen_y, height) + bloom * 0.14
        px = x + (bloom - 1) * 0.085
        fungi.append(rod('Ivory woodland mushroom stem', world_location(px, z),
                         world_location(px, z, height), 0.035, 0.024, 'petal', 8))
        fungi.append(mushroom_cap(world_location(px, z, height * 0.72), radius, radius * 0.73))
shipping_meshes.append(join_group('WoodlandMushrooms', fungi, root_node))
shipping_meshes.append(join_group('ForestSideWater', [stream_strip(-1), stream_strip(1)], root_node))
light = light_ribbon('ForestSlantLight', (-1.72, -20, 3.4), (1.24, 204, 0.34), 0.40, 0.90)
light.parent = root_node
shipping_meshes.append(light)
forest = distant_forest()
forest.parent = root_node
shipping_meshes.append(forest)

soil_vertices = [world_location(x, z, height)
                 for height in (0, -0.20)
                 for x, z in ((-FIELD_HALF_WIDTH, FIELD_MIN), (FIELD_HALF_WIDTH, FIELD_MIN),
                              (FIELD_HALF_WIDTH, FIELD_MAX), (-FIELD_HALF_WIDTH, FIELD_MAX))]
soil_faces = [(index, index + 4, (index + 1) % 4 + 4, (index + 1) % 4) for index in range(4)]
soil = finish_mesh(mesh_object('ForestEdgeSoil', soil_vertices, soil_faces, MATS['forest']))
soil.parent = root_node
shipping_meshes.append(soil)

triangles = surfaces = 0
for obj in shipping_meshes:
    obj.data.calc_loop_triangles()
    triangles += len(obj.data.loop_triangles)
    surfaces += len({face.material_index for face in obj.data.polygons})
    assert len(obj.data.uv_layers) == 1 and obj.data.uv_layers[0].name == 'UVMap', obj.name
assert triangles <= 20000, triangles
assert len(shipping_meshes) <= 14, len(shipping_meshes)
assert surfaces <= 24, surfaces
print(json.dumps({'environment_triangles': triangles, 'maintained_meshes': len(shipping_meshes),
                  'material_surfaces': surfaces, 'atlas_size': ATLAS_SIZE, 'ground_cells': 18,
                  'hunter_center_scaled': hunter_center, 'hunter_threshold_z': threshold_z}), flush=True)

bpy.ops.object.select_all(action='DESELECT')
for obj in [root_node, wind_crown, wind_fern, wind_flower] + shipping_meshes:
    obj.select_set(True)
bpy.context.view_layer.objects.active = root_node
bpy.ops.export_scene.gltf(filepath=str(MODEL), export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_materials='EXPORT',
                          export_cameras=False, export_lights=False, export_vertex_color='ACTIVE')

# Authoring portraits check geometry and pigment; Godot daylight is accepted separately.
bpy.ops.object.camera_add(location=(0, -12, 14))
camera = bpy.context.object
camera.name = 'Godot portrait composition preview'
camera.rotation_euler = (-camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 16
scene.camera = camera
bpy.ops.object.light_add(type='AREA', location=(-5, -5, 10))
key = bpy.context.object
key.name = 'Soft warm forest daylight'
key.data.energy = 1000
key.data.shape = 'DISK'
key.data.size = 5
key.data.color = (1.0, 0.97, 0.91)
key.rotation_euler = (-key.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(5, 4, 8))
fill = bpy.context.object
fill.name = 'Wide cool forest sky'
fill.data.energy = 500
fill.data.size = 8
fill.data.color = (0.84, 0.93, 1.0)
fill.rotation_euler = (-fill.location).to_track_quat('-Z', 'Y').to_euler()
scene.world = bpy.data.worlds.new('Echo Ruins forest atmosphere')
scene.world.use_nodes = True
scene.world.node_tree.nodes.clear()
background = scene.world.node_tree.nodes.new('ShaderNodeBackground')
background.inputs['Color'].default_value = linear_color('#B9D1BD')
background.inputs['Strength'].default_value = 0.50
camera_background = scene.world.node_tree.nodes.new('ShaderNodeBackground')
camera_background.inputs['Color'].default_value = linear_color('#3A7D72')
camera_background.inputs['Strength'].default_value = 1
light_path = scene.world.node_tree.nodes.new('ShaderNodeLightPath')
world_mix = scene.world.node_tree.nodes.new('ShaderNodeMixShader')
scene.world.node_tree.links.new(light_path.outputs['Is Camera Ray'], world_mix.inputs[0])
scene.world.node_tree.links.new(background.outputs[0], world_mix.inputs[1])
scene.world.node_tree.links.new(camera_background.outputs[0], world_mix.inputs[2])
world_output = scene.world.node_tree.nodes.new('ShaderNodeOutputWorld')
scene.world.node_tree.links.new(world_mix.outputs[0], world_output.inputs['Surface'])
scene.render.engine = 'CYCLES'
scene.render.threads_mode = 'FIXED'
scene.render.threads = 4
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 480
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(PREVIEW)
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
bpy.ops.render.render(write_still=True)
print('PORTRAIT_PREVIEW_READY ' + str(PREVIEW), flush=True)
camera.location = (8.7, -10, 7)
camera.rotation_euler = (Vector((3.9, -2.8, 0.5)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.ortho_scale = 4.8
scene.render.resolution_x = 960
scene.render.resolution_y = 720
scene.render.filepath = str(DETAIL_PREVIEW)
bpy.ops.render.render(write_still=True)
print('DETAIL_PREVIEW_READY ' + str(DETAIL_PREVIEW), flush=True)

