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
DETAIL_PREVIEW = ROOT / 'art/previews/environment-detail.png'
PAINTER_PYTHON = Path('/Users/zhoujie/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3')
ATLAS_SIZE = 1024
PIXEL_REGIONS = {
    'stone_a': (16, 16, 304, 272),
    'stone_b': (320, 16, 608, 272),
    'stone_c': (624, 16, 1008, 272),
    'stone_d': (16, 288, 304, 544),
    'frame': (320, 288, 608, 544),
    'column': (624, 288, 1008, 544),
    'forest': (16, 560, 432, 784),
    'crown': (448, 560, 720, 784),
    'bark': (736, 560, 1008, 784),
    'leaf': (16, 800, 272, 1008),
    'rock': (288, 800, 544, 1008),
    'gold': (560, 800, 688, 1008),
    'petal': (704, 800, 816, 1008),
    'endgrain': (832, 800, 1008, 1008),
}


"""Original, editable stone pigments for the Echo Ruins atlas."""


def stone_board(size, variant):
    """Paint one quiet stone board; variants are authored for values 0 through 3."""
    from PIL import Image, ImageDraw, ImageFilter

    supersample = 3
    width, height = size
    canvas = Image.new("RGB", (width * supersample, height * supersample), "#AABBB0")
    short_side = min(canvas.size)
    cool = "#718B86"
    warm = "#D5D9BD"
    moss = "#779E68"

    def point(position):
        return position[0] * canvas.width, position[1] * canvas.height

    def apply_brush(mask, pigment, softness):
        mask = mask.filter(ImageFilter.GaussianBlur(softness * short_side / 256))
        canvas.paste(pigment, (0, 0), mask)

    def ellipse(box, pigment, opacity, softness):
        mask = Image.new("L", canvas.size, 0)
        bounds = (*point(box[:2]), *point(box[2:]))
        ImageDraw.Draw(mask).ellipse(bounds, fill=opacity)
        apply_brush(mask, pigment, softness)

    def fissure(anchors, pigment, brush_width, opacity, softness):
        mask = Image.new("L", canvas.size, 0)
        points = [point(anchor) for anchor in anchors]
        widths = (0.24, 0.50, 0.43, 0.16)
        left, right = [], []
        diameter = brush_width * short_side / 256
        for index, centre in enumerate(points):
            before = points[max(0, index - 1)]
            after = points[min(len(points) - 1, index + 1)]
            dx, dy = after[0] - before[0], after[1] - before[1]
            length = (dx * dx + dy * dy) ** 0.5
            offset = diameter * widths[index]
            nx, ny = -dy / length * offset, dx / length * offset
            left.append((centre[0] + nx, centre[1] + ny))
            right.append((centre[0] - nx, centre[1] - ny))
        ImageDraw.Draw(mask).polygon(left + right[::-1], fill=opacity)
        apply_brush(mask, pigment, softness)

    def polygon(vertices, pigment, opacity, softness):
        mask = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(mask).polygon([point(vertex) for vertex in vertices], fill=opacity)
        apply_brush(mask, pigment, softness)

    def curve(controls, pigment, brush_width, opacity, softness):
        mask = Image.new("L", canvas.size, 0)
        brush = ImageDraw.Draw(mask)
        p0, p1, p2, p3 = [point(control) for control in controls]
        path = []
        for step in range(49):
            t = step / 48
            inv = 1 - t
            path.append(tuple(inv ** 3 * p0[axis] + 3 * inv ** 2 * t * p1[axis]
                              + 3 * inv * t ** 2 * p2[axis] + t ** 3 * p3[axis]
                              for axis in (0, 1)))
        diameter = max(1, round(brush_width * short_side / 256))
        brush.line(path, fill=opacity, width=diameter, joint="curve")
        radius = diameter / 2
        for end in (path[0], path[-1]):
            brush.ellipse((end[0] - radius, end[1] - radius,
                           end[0] + radius, end[1] + radius), fill=opacity)
        apply_brush(mask, pigment, softness)

    boards = (
        {
            "washes": (
                ((-0.10, 0.31, 0.57, 0.99), cool, 30, 20),
                ((0.24, 0.05, 0.86, 0.57), warm, 22, 18),
                ((0.51, 0.51, 1.12, 0.83), "#BCC8BB", 32, 14),
            ),
            "broad_stroke": ((0.09, 0.52), (0.20, 0.43), (0.43, 0.51),
                             (0.66, 0.56), (0.57, 0.64), (0.29, 0.60)),
            "wear": (
                (((0.59, 0.031), (0.67, 0.019), (0.76, 0.044), (0.85, 0.027)), 8.4, 140),
                (((0.83, 0.048), (0.87, 0.035), (0.90, 0.045), (0.93, 0.020)), 6.8, 100),
            ),
            "cracks": (
                (((0.025, 0.35), (0.08, 0.34), (0.20, 0.39), (0.255, 0.365)), 8.2, 120),
                (((0.12, 0.365), (0.13, 0.32), (0.17, 0.30), (0.155, 0.27)), 6.4, 98),
            ),
            "moss": ((0.00, 0.96), (0.04, 0.85), (0.10, 0.87),
                     (0.145, 0.92), (0.115, 1.00), (0.00, 1.00)),
            "moss_brush": (-0.02, 0.87, 0.085, 1.02),
        },
        {
            "washes": (
                ((0.40, -0.04, 1.04, 0.52), cool, 27, 21),
                ((-0.10, 0.24, 0.57, 0.72), warm, 24, 17),
                ((0.34, 0.58, 1.03, 1.06), "#B9C5B8", 26, 19),
            ),
            "broad_stroke": ((0.31, 0.19), (0.45, 0.15), (0.72, 0.24),
                             (0.82, 0.32), (0.62, 0.35), (0.42, 0.28)),
            "wear": (
                (((0.035, 0.55), (0.014, 0.62), (0.047, 0.73), (0.024, 0.82)), 8.8, 132),
            ),
            "cracks": (
                (((0.985, 0.755), (0.93, 0.74), (0.86, 0.69), (0.77, 0.675)), 8.6, 118),
                (((0.862, 0.705), (0.844, 0.731), (0.846, 0.786), (0.819, 0.812)), 6.5, 92),
            ),
            "moss": ((0.89, 0.00), (0.955, 0.035), (1.00, 0.015),
                     (1.00, 0.145), (0.949, 0.11), (0.91, 0.095)),
            "moss_brush": (0.939, -0.03, 1.03, 0.103),
        },
        {
            "washes": (
                ((0.05, 0.17, 0.72, 0.74), "#C0CDBC", 22, 23),
                ((0.49, 0.13, 1.10, 0.89), cool, 17, 23),
                ((-0.13, 0.58, 0.49, 1.10), warm, 19, 22),
            ),
            "broad_stroke": ((0.24, 0.46), (0.37, 0.37), (0.57, 0.42),
                             (0.77, 0.52), (0.62, 0.59), (0.39, 0.54)),
            "wear": (
                (((0.265, 0.967), (0.33, 0.938), (0.418, 0.956), (0.497, 0.963)), 8.0, 105),
            ),
            "cracks": (),
            "moss": (),
            "moss_brush": (),
        },
        {
            "washes": (
                ((-0.08, 0.17, 0.54, 0.86), cool, 29, 19),
                ((0.27, 0.02, 0.93, 0.55), warm, 25, 18),
                ((0.41, 0.44, 1.10, 0.95), "#BAC7B8", 31, 18),
            ),
            "broad_stroke": ((0.21, 0.61), (0.41, 0.53), (0.72, 0.58),
                             (0.88, 0.67), (0.73, 0.72), (0.37, 0.69)),
            "wear": (
                (((0.970, 0.20), (0.943, 0.27), (0.966, 0.35), (0.978, 0.415)), 9.0, 129),
            ),
            "cracks": (
                (((0.305, 0.015), (0.29, 0.085), (0.334, 0.119), (0.43, 0.155)), 8.0, 115),
                (((0.334, 0.119), (0.316, 0.129), (0.289, 0.164), (0.279, 0.182)), 6.3, 88),
            ),
            "moss": ((0.944, 0.895), (0.987, 0.926), (1.00, 1.00),
                     (0.85, 1.00), (0.887, 0.956), (0.928, 0.948)),
            "moss_brush": (0.924, 0.935, 1.037, 1.030),
        },
    )

    board = boards[variant]
    for box, pigment, opacity, softness in board["washes"]:
        ellipse(box, pigment, opacity, softness)
    polygon(board["broad_stroke"], "#C5CFC0", 13 if variant == 2 else 20, 7)

    if board["moss"]:
        polygon(board["moss"], moss, 105, 3.6)
        ellipse(board["moss_brush"], moss, 64, 4.5)

    for controls, brush_width, opacity in (() if variant == 2 else board["wear"]):
        curve(controls, warm, brush_width + 5, 35, 3.0)
        curve(controls, warm, brush_width, opacity, 1.1)

    for controls, brush_width, opacity in board["cracks"]:
        fissure(controls, cool, brush_width + 3, 24, 1.8)
        fissure(controls, cool, brush_width, opacity, 0.45)

    curve(((0.0, 0.996), (0.26, 0.993), (0.68, 0.997), (1.0, 0.995)),
          cool, 3.0, 82, 0.5)
    curve(((0.004, 0.0), (0.006, 0.28), (0.003, 0.70), (0.005, 1.0)),
          cool, 2.7, 74, 0.5)

    return canvas.resize(size, Image.Resampling.LANCZOS)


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
        'frame': '#668C94', 'column': '#668C94', 'forest': '#3A7D72',
        'crown': '#438369', 'bark': '#A66B46', 'leaf': '#43886D',
        'rock': '#718E8B', 'gold': '#E5B75D', 'petal': '#EEE5C9',
        'endgrain': '#A66B46',
    }
    image = Image.new('RGB', (size[0] * 3, size[1] * 3), bases[kind])
    if kind in ('frame', 'column'):
        image = paint_patch(image, [(0.0, 0.67), (0.20, 0.59), (0.55, 0.73),
                                    (0.81, 0.68), (1.0, 0.86), (1.0, 1.0), (0.0, 1.0)],
                            '#375A69', 85, 0.035)
        image = paint_patch(image, [(0.0, 0.03), (0.31, 0.01), (0.51, 0.08),
                                    (0.78, 0.03), (1.0, 0.11), (0.82, 0.22), (0.35, 0.15)],
                            '#ADBCAF', 70, 0.035)
        image = paint_stroke(image, [(0.05, 0.10), (0.22, 0.085), (0.47, 0.10),
                                     (0.58, 0.085)], '#C2CBB4', 0.029, 130)
        image = paint_stroke(image, [(0.04, 0.39), (0.12, 0.44), (0.16, 0.59)],
                            '#375A69', 0.025, 130, 0.006)
        image = paint_patch(image, [(0.74, 0.06), (0.90, 0.02), (1.0, 0.04),
                                    (1.0, 0.26), (0.91, 0.31), (0.85, 0.19), (0.76, 0.21)],
                            '#7DAB68', 120, 0.016)
        if kind == 'column':
            image = paint_stroke(image, [(0.44, 0.20), (0.41, 0.33), (0.45, 0.45)],
                                '#D5D9BD', 0.022, 110)
            image = paint_stroke(image, [(0.45, 0.45), (0.59, 0.46), (0.63, 0.55)],
                                '#375A69', 0.030, 110)
    elif kind == 'forest':
        for points, pigment, opacity in (
            ([(0.0, 0.06), (0.30, 0.0), (0.43, 0.15), (0.36, 0.38),
              (0.10, 0.49), (0.0, 0.35)], '#779E68', 75),
            ([(0.54, 0.28), (0.78, 0.17), (1.0, 0.24), (1.0, 0.62),
              (0.79, 0.58), (0.62, 0.43)], '#244F50', 70),
            ([(0.01, 0.70), (0.27, 0.58), (0.47, 0.69), (0.58, 0.89),
              (0.49, 1.0), (0.03, 1.0)], '#668E69', 60),
            ([(0.60, 0.79), (0.79, 0.65), (1.0, 0.67), (1.0, 1.0),
              (0.69, 1.0)], '#3D7465', 85),
        ):
            image = paint_patch(image, points, pigment, opacity, 0.065)
        image = paint_stroke(image, [(0.06, 0.57), (0.18, 0.53), (0.32, 0.56)],
                            '#94AA77', 0.042, 45, 0.020)
        image = paint_stroke(image, [(0.58, 0.10), (0.71, 0.08), (0.83, 0.13)],
                            '#94AA77', 0.047, 40, 0.024)
    elif kind == 'crown':
        for points, pigment, opacity in (
            ([(0.0, 0.58), (0.15, 0.49), (0.39, 0.56), (0.56, 0.81),
              (0.47, 1.0), (0.0, 1.0)], '#2C6257', 90),
            ([(0.10, 0.10), (0.37, 0.04), (0.66, 0.16), (0.71, 0.40),
              (0.50, 0.49), (0.21, 0.34)], '#779E68', 95),
            ([(0.59, 0.55), (0.77, 0.40), (1.0, 0.51), (1.0, 0.82),
              (0.72, 0.85)], '#568F68', 90),
        ):
            image = paint_patch(image, points, pigment, opacity, 0.030)
        image = paint_stroke(image, [(0.18, 0.27), (0.30, 0.19), (0.48, 0.25)],
                            '#92B27B', 0.037, 70, 0.012)
        image = paint_stroke(image, [(0.64, 0.67), (0.78, 0.60), (0.92, 0.69)],
                            '#92B27B', 0.038, 70, 0.012)
        image = paint_stroke(image, [(0.10, 0.66), (0.26, 0.61), (0.40, 0.67)],
                            '#286152', 0.040, 85, 0.010)
    elif kind == 'bark':
        for points, pigment, width, opacity in (
            ([(0.12, 0.02), (0.17, 0.25), (0.13, 0.48), (0.20, 0.78), (0.18, 1.0)],
             '#674B41', 0.048, 105),
            ([(0.39, 0.0), (0.35, 0.28), (0.43, 0.55), (0.37, 0.76), (0.44, 1.0)],
             '#DBAF76', 0.060, 95),
            ([(0.64, 0.0), (0.68, 0.26), (0.60, 0.51), (0.66, 0.71), (0.60, 1.0)],
             '#674B41', 0.036, 100),
            ([(0.86, 0.0), (0.80, 0.35), (0.87, 0.60), (0.82, 1.0)],
             '#DBAF76', 0.046, 95),
        ):
            image = paint_stroke(image, points, pigment, width, opacity, 0.008)
        image = paint_patch(image, [(0.46, 0.58), (0.58, 0.53), (0.64, 0.65),
                                    (0.57, 0.78), (0.46, 0.74)], '#674B41', 80, 0.012)
    elif kind == 'leaf':
        image = paint_patch(image, [(0.28, 0.0), (0.73, 0.0), (0.75, 0.28),
                                    (0.58, 0.56), (0.36, 0.48)], '#9CB777', 115, 0.070)
        image = paint_patch(image, [(0.0, 0.73), (0.24, 0.61), (0.59, 0.76),
                                    (1.0, 0.67), (1.0, 1.0), (0.0, 1.0)], '#244F50', 90, 0.070)
        image = paint_stroke(image, [(0.50, 0.10), (0.48, 0.44), (0.50, 0.87)],
                            '#B2CA87', 0.033, 135, 0.008)
        for points in ([(0.22, 0.32), (0.48, 0.45)],
                       [(0.75, 0.38), (0.49, 0.54)],
                       [(0.27, 0.61), (0.50, 0.72)]):
            image = paint_stroke(image, points, '#A9C183', 0.025, 85, 0.009)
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

    atlas = Image.new('RGB', (ATLAS_SIZE, ATLAS_SIZE), '#244F50')
    stone_kinds = ('stone_a', 'stone_b', 'stone_c', 'stone_d')
    for kind, rect in PIXEL_REGIONS.items():
        size = (rect[2] - rect[0], rect[3] - rect[1])
        board = (stone_board(size, stone_kinds.index(kind)) if kind in stone_kinds
                 else paint_material_board(size, kind))
        atlas.paste(board, (rect[0], rect[1]))
    atlas.save(ATLAS)
    print(json.dumps({'painted_atlas': str(ATLAS), 'size': [ATLAS_SIZE, ATLAS_SIZE],
                      'hand_designed_boards': len(PIXEL_REGIONS)}))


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
subprocess.run([str(PAINTER_PYTHON), str(Path(__file__)), '--paint-atlas'], check=True)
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
    'stone': material('ENV_Stone_HandPaintFloor', 'stone_a'),
    'forest': material('ENV_Ground_PaintedForest', 'forest'),
    'threshold': material('ENV_Ground_StoneThreshold', 'stone_c'),
    'frame': material('ENV_Frame_SoftStone', 'frame'),
    'column': material('ENV_Architecture_BrokenColumn', 'column'),
    'crown': material('ENV_Foliage_PaintedCanopy', 'crown'),
    'bark': material('ENV_Foliage_PaintedBark', 'bark'),
    'endgrain': material('ENV_Architecture_WoodEndgrain', 'endgrain'),
    'leaf': material('ENV_Foliage_PaintedLeaf', 'leaf'),
    'rock': material('ENV_Rock_MossSurface', 'rock'),
    'petal': material('ENV_Flower_Cream', 'petal'),
    'gold': material('ENV_Flower_Gold', 'gold'),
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
    regions = (
        ('stone_a', 'stone_c', 'stone_c'),
        ('stone_c', 'stone_c', 'stone_b'),
        ('stone_c', 'stone_c', 'stone_c'),
        ('stone_d', 'stone_c', 'stone_c'),
        ('stone_c', 'stone_c', 'stone_b'),
        ('stone_a', 'stone_c', 'stone_d'),
    )
    rectangles = []
    for row, (near, far) in enumerate(zip(screen_rows, screen_rows[1:])):
        for column in range(3):
            rectangles.append((cuts[row][column], cuts[row][column + 1],
                               z_for_screen(near), z_for_screen(far),
                               0, regions[row][column], bool(row % 2)))
    patch = (-1.05, 1.05, threshold_z - 0.55, threshold_z + 0.55)
    rectangles += [
        (-FIELD_HALF_WIDTH, -4.08, FIELD_MIN, FIELD_MAX, 1, 'forest', False),
        (4.08, FIELD_HALF_WIDTH, FIELD_MIN, FIELD_MAX, 1, 'forest', False),
        (-4.08, 4.08, FIELD_MIN, FLOOR_MIN, 1, 'forest', False),
        (-4.08, patch[0], FLOOR_MAX, patch[2], 1, 'forest', False),
        (patch[1], 4.08, FLOOR_MAX, patch[2], 1, 'forest', False),
        (patch[0], patch[1], FLOOR_MAX, patch[2], 2, 'stone_c', False),
        (-4.08, patch[0], patch[2], patch[3], 1, 'forest', False),
        (patch[1], 4.08, patch[2], patch[3], 1, 'forest', False),
        (-4.08, 4.08, patch[3], FIELD_MAX, 1, 'forest', False),
        (patch[0], patch[1], patch[2], patch[3], 2, 'stone_c', False),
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

    for x0, x1, z0, z1, material_index, region, flip in rectangles:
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
            face_data.append((material_index, region, flip, x0, x1, z0, z1))
    obj = mesh_object('EchoRuinsSharedGround', vertices, faces, MATS['stone'])
    obj.data.materials.append(MATS['forest'])
    obj.data.materials.append(MATS['threshold'])
    uv = prepare_attributes(obj)
    board_index = obj.data.attributes.new(name='PaintBoard', type='INT', domain='FACE')
    for polygon, data in zip(obj.data.polygons, face_data):
        material_index, region, flip, x0, x1, z0, z1 = data
        polygon.material_index = material_index
        board_index.data[polygon.index].value = list(PIXEL_REGIONS).index(region)
        for loop_index in polygon.loop_indices:
            point = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
            if material_index == 1:
                value = ((point.x + FIELD_HALF_WIDTH) / (2 * FIELD_HALF_WIDTH),
                         (-point.y - FIELD_MIN) / (FIELD_MAX - FIELD_MIN))
            else:
                u = (point.x - x0) / (x1 - x0)
                value = (1 - u if flip else u, (-point.y - z0) / (z1 - z0))
            uv.data[loop_index].uv = map_uv(value, region)
    obj['stone_slab_count'] = 18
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


def crown_blob(name, point, radii, phase):
    segments, rings = 18, 8
    vertices = [(0, 0, radii[2])]
    source_uv = [(0.5, 1)]
    for ring in range(1, rings):
        phi = math.pi * ring / rings
        for index in range(segments):
            theta = math.tau * index / segments
            lobes = 1 + 0.070 * math.cos(3 * theta + phase) + 0.035 * math.sin(5 * theta - phi)
            radial = math.sin(phi) * lobes
            vertices.append((radii[0] * radial * math.cos(theta),
                             radii[1] * radial * math.sin(theta),
                             radii[2] * math.cos(phi) + 0.06 * math.sin(theta + phase) * math.sin(phi)))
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
    obj = mesh_object(name, vertices, faces, MATS['crown'])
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
            uv.data[loop_index].uv = map_uv((u, v), 'crown')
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
tree_specs = ((-4.50, 102, 1.00), (4.50, 106, 1.02),
              (-5.20, 313, 0.86), (5.22, 337, 0.90),
              (-5.20, 514, 0.86), (5.22, 531, 0.88),
              (-4.35, 681, 0.85), (4.42, 687, 0.82))
clusters = ((-0.14, 0.02, 0.34, 0.80, 0.65, 0.68),
            (0.30, 0.20, 0.02, 0.61, 0.59, 0.53),
            (-0.29, -0.25, -0.11, 0.57, 0.56, 0.54))
for index, (x, screen_y, scale) in enumerate(tree_specs):
    side = -1 if x < 0 else 1
    centre_height = 1.85 * scale
    base_z = z_for_screen(screen_y, centre_height)
    wood_parts.append(rod('Worn forest trunk', world_location(x, base_z),
                          world_location(x + 0.045, base_z, centre_height), 0.13 * scale, 0.085 * scale))
    for branch in (-1, 1):
        wood_parts.append(rod('Tree reaching branch',
                              world_location(x, base_z, centre_height * 0.56),
                              world_location(x + branch * 0.32 * scale, base_z - 0.08,
                                             centre_height * 0.91), 0.067 * scale, 0.029 * scale))
    for cluster, (dx, dz, dh, rx, rz, rh) in enumerate(clusters):
        crown_parts.append(crown_blob('Authored foliage volume',
                                      world_location(x + side * dx * scale, base_z + dz * scale,
                                                     centre_height + dh * scale),
                                      (rx * scale, rz * scale, rh * scale), index * 0.8 + cluster))
for x, screen_y, turn in ((-4.97, 487, 0.35), (5.13, 622, -0.42)):
    z = z_for_screen(screen_y, 0.17)
    wood_parts.append(rod('Fallen carved wood', world_location(x - 0.12, z - 0.42, 0.16),
                          world_location(x + 0.20, z + 0.38, 0.20), 0.15, 0.12))
shipping_meshes.append(join_group('ForestWarmWood', wood_parts, root_node))
shipping_meshes.append(join_group('ForestPaintedCrowns', crown_parts, wind_crown))

rock_parts = []
for index, (x, screen_y, size) in enumerate(((-4.92, 289, 0.33), (4.98, 407, 0.40),
                                              (-5.07, 611, 0.38), (4.91, 674, 0.36),
                                              (-5.57, 363, 0.27), (5.30, 580, 0.24))):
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
for index, (x, screen_y) in enumerate(((-4.80, 255), (4.87, 358), (-4.85, 463),
                                       (4.93, 594), (-4.86, 706), (4.93, 724))):
    point = world_location(x, z_for_screen(screen_y, 0.12), 0.035)
    for leaf in range(5):
        leaf_parts.append(leaf_blade('Broad painted fern', point, 0.39 + 0.045 * (leaf % 3),
                                    0.16, (leaf - 2) * 0.57 + index * 0.23,
                                    0.20 + 0.018 * leaf))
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
assert triangles <= 15000, triangles
assert len(shipping_meshes) <= 12, len(shipping_meshes)
assert surfaces <= 24, surfaces
print(json.dumps({'environment_triangles': triangles, 'maintained_meshes': len(shipping_meshes),
                  'material_surfaces': surfaces, 'atlas_size': ATLAS_SIZE, 'stone_slabs': 18,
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

