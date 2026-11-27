#!/usr/bin/env python3
"""Author looping, code-drawn elemental flight artwork on a fixed canvas."""

from __future__ import annotations

import argparse
import io
import json
import math
from pathlib import Path


TAU = math.tau
WIDTH = 128
HEIGHT = 80
PIVOT = (96, 40)
FRAME_COUNT = 12
FPS = 18
RASTER_SCALE = 3
DISPLAY_SCALE = 0.75
SOURCE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SOURCE_DIR.parents[2]
PREVIEW_DIR = PROJECT_DIR / "art/previews/flight-animation-art"


def number(value: float) -> str:
    return f"{value:.3f}".rstrip("0").rstrip(".")


def point(value: tuple[float, float]) -> str:
    return f"{number(value[0])},{number(value[1])}"


def smooth_path(points: list[tuple[float, float]], closed: bool = True) -> str:
    """Translate an authored contour into smoothly joined cubic segments."""
    length = len(points)
    commands = [f"M{point(points[0])}"]
    count = length if closed else length - 1
    for index in range(count):
        previous = points[(index - 1) % length] if closed else points[max(index - 1, 0)]
        start = points[index]
        end = points[(index + 1) % length]
        following = (
            points[(index + 2) % length]
            if closed
            else points[min(index + 2, length - 1)]
        )
        control_a = (
            start[0] + (end[0] - previous[0]) / 6,
            start[1] + (end[1] - previous[1]) / 6,
        )
        control_b = (
            end[0] - (following[0] - start[0]) / 6,
            end[1] - (following[1] - start[1]) / 6,
        )
        commands.append(f"C{point(control_a)} {point(control_b)} {point(end)}")
    if closed:
        commands.append("Z")
    return " ".join(commands)


def polygon_path(points: list[tuple[float, float]]) -> str:
    return "M" + " L".join(point(value) for value in points) + " Z"


class Painting:
    def __init__(self, element: str, index: int):
        self.element = element
        self.index = index
        self.layers: list[str] = []
        self.definitions: list[str] = []

    def gradient(self, name: str, colors: list[tuple[str, str, float]]) -> str:
        stops = "".join(
            f'<stop offset="{offset}" stop-color="{color}" stop-opacity="{number(alpha)}"/>'
            for offset, color, alpha in colors
        )
        self.definitions.append(f'<radialGradient id="{name}">{stops}</radialGradient>')
        return f"url(#{name})"

    def path(
        self,
        data: str,
        fill: str = "none",
        stroke: str | None = None,
        width: float = 1,
        opacity: float = 1,
    ) -> None:
        attributes = f'd="{data}" fill="{fill}" opacity="{number(opacity)}"'
        if stroke:
            attributes += (
                f' stroke="{stroke}" stroke-width="{number(width)}"'
                ' stroke-linecap="round" stroke-linejoin="round"'
            )
        self.layers.append(f"<path {attributes}/>")

    def ellipse(
        self,
        x: float,
        y: float,
        rx: float,
        ry: float,
        fill: str,
        opacity: float = 1,
    ) -> None:
        self.layers.append(
            f'<ellipse cx="{number(x)}" cy="{number(y)}" rx="{number(rx)}"'
            f' ry="{number(ry)}" fill="{fill}" opacity="{number(opacity)}"/>'
        )

    def export(self) -> str:
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="80"'
            ' viewBox="0 0 128 80" data-anchor="96 40">\n'
            f'<title>{self.element} flight, frame {self.index:02d}</title>\n'
            "<desc>Code-drawn elemental motion; fixed pivot 96,40; facing right.</desc>\n"
            f"<defs>{''.join(self.definitions)}</defs>\n"
            + "\n".join(self.layers)
            + "\n</svg>\n"
        )


def flame_ribbon(
    phase: float,
    xs: list[float],
    widths: list[float],
    seed: float,
    amplitude: float,
    center_offset: float = 0,
) -> list[tuple[float, float]]:
    top = []
    bottom = []
    for x, base in zip(xs, widths):
        tail_weight = max(0, (116 - x) / 110)
        center = (
            40
            + center_offset
            + tail_weight * 2.6 * math.sin(phase - x * 0.092 + seed)
            + tail_weight * math.sin(2 * phase - x * 0.13 + seed)
        )
        upper = base + amplitude * math.sin(phase - x * 0.16 + seed)
        lower = base + amplitude * math.sin(phase - x * 0.145 + seed + 1.7)
        if base < 2:
            upper = base * (1 + 0.2 * math.sin(phase + seed))
            lower = base * (1 + 0.2 * math.sin(phase + seed + 1.7))
        top.append((x, center - upper))
        bottom.append((x, center + lower))
    return top + bottom[::-1]


def paint_fire(index: int) -> str:
    phase = TAU * index / FRAME_COUNT
    painting = Painting("fire", index)
    halo = painting.gradient(
        "warm-halo",
        [("0%", "#ffe4a0", 0.28), ("62%", "#eead69", 0.12), ("100%", "#eead69", 0)],
    )
    painting.ellipse(96, 40, 24, 24, halo)

    outer = flame_ribbon(
        phase,
        [8, 18, 29, 39, 49, 59, 70, 80, 88, 96, 104, 112, 119, 122],
        [1.2, 5.4, 3.3, 8.8, 6.1, 11.1, 9.8, 15.0, 17.3, 18.7, 17.0, 12.3, 5.3, 0.3],
        0.4,
        2.6,
    )
    painting.path(smooth_path(outer), "#dc7846", "#98563e", 1.1)

    # Dark channels move independently of the warm silhouette.
    for sign, seed in [(-1, 1.1), (1, 3.0)]:
        ridge = [
            (
                x,
                40 + sign * width
                + 1.8 * math.sin(phase - x * 0.16 + seed),
            )
            for x, width in [(21, 2), (37, 5), (53, 6), (69, 9), (80, 10)]
        ]
        painting.path(smooth_path(ridge, False), stroke="#b9613e", width=1.8, opacity=0.62)

    amber = flame_ribbon(
        phase,
        [17, 30, 43, 54, 66, 77, 88, 99, 108, 116, 119],
        [0.6, 3.1, 2.2, 6.2, 5.4, 9.9, 12.9, 13.3, 9.4, 3.3, 0.25],
        2.1,
        1.9,
        -0.5,
    )
    painting.path(smooth_path(amber), "#f1ae52")
    golden = flame_ribbon(
        phase,
        [31, 45, 59, 72, 84, 94, 103, 113, 117],
        [0.5, 2.9, 2.1, 5.1, 6.5, 9.0, 8.1, 3.8, 0.3],
        4.7,
        1.4,
        0.7,
    )
    painting.path(smooth_path(golden), "#ffdc85")

    for sign, seed in [(-1, 0.2), (1, 2.2)]:
        curl_x = 61 + 5 * math.sin(phase + seed)
        curl_y = 40 + sign * (9 + 2.4 * math.cos(phase + seed))
        curl = [
            (curl_x - 18, curl_y + sign * 2),
            (curl_x - 7, curl_y - sign * 3.5),
            (curl_x + 5, curl_y - sign * 1.2),
            (curl_x + 11, curl_y + sign * 2.6),
            (curl_x + 2, curl_y + sign * 0.6),
            (curl_x - 8, curl_y + sign * 1.4),
        ]
        painting.path(smooth_path(curl), "#f8c774", opacity=0.83)

    hot = [
        (83 + 1.3 * math.sin(phase), 40 + 2.2 * math.sin(phase + 1)),
        (92, 35 + 1.3 * math.sin(phase + 2)),
        (101, 34.5 + math.cos(2 * phase)),
        (111.5, 39 + 1.2 * math.sin(phase + 0.7)),
        (105, 44.5 + math.sin(phase + 1.6)),
        (95, 45.8 + 0.8 * math.cos(2 * phase)),
        (87, 43.5 + 1.2 * math.sin(phase + 0.4)),
    ]
    painting.path(smooth_path(hot), "#fff5d7")
    painting.path(
        f"M91,{number(38.5 + math.sin(phase))}"
        f" Q99,{number(35.5 + math.sin(phase + 1))} 105,39.2",
        stroke="#fffcef",
        width=1.3,
        opacity=0.85,
    )

    # Detached tongues fade before wrapping, so the final-to-first step is continuous.
    for offset, sign in [(0.08, -1), (0.42, 1), (0.76, -1)]:
        progress = (index / FRAME_COUNT + offset) % 1
        alpha = math.sin(math.pi * progress) ** 1.3
        x = 74 - progress * 60
        y = 40 + sign * (15 + 2.5 * math.sin(TAU * progress + offset))
        ember = [
            (x - 3.5, y + sign * 0.8),
            (x - 0.7, y - sign * 1.7),
            (x + 3.5, y),
            (x + 0.5, y + sign * 1.5),
        ]
        painting.path(smooth_path(ember), "#f4be68", opacity=alpha * 0.8)
        painting.ellipse(x + 0.4, y, 0.8, 0.65, "#ffe4a2", alpha * 0.85)
    return painting.export()


def subtract(a: tuple[float, float, float], b: tuple[float, float, float]):
    return tuple(a[index] - b[index] for index in range(3))


def cross(a: tuple[float, float, float], b: tuple[float, float, float]):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return sum(a[index] * b[index] for index in range(3))


def normalized(vector: tuple[float, float, float]):
    length = math.sqrt(dot(vector, vector))
    return tuple(value / length for value in vector)


def project(vertex: tuple[float, float, float]) -> tuple[float, float]:
    x, y, z = vertex
    return (96 + x + 0.2 * z, 40 + y + 0.16 * z)


def convex_hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    ordered = sorted(points)

    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    lower = []
    for value in ordered:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], value) <= 0:
            lower.pop()
        lower.append(value)
    upper = []
    for value in reversed(ordered):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], value) <= 0:
            upper.pop()
        upper.append(value)
    return lower[:-1] + upper[:-1]


def paint_ice(index: int) -> str:
    phase = TAU * index / FRAME_COUNT
    painting = Painting("ice", index)
    halo = painting.gradient(
        "frost-halo",
        [("0%", "#d7ede8", 0.32), ("58%", "#a5d4dc", 0.16), ("100%", "#a5d4dc", 0)],
    )
    painting.ellipse(96, 40, 22, 22, halo)

    plume_top = []
    plume_bottom = []
    for x, width in [(12, 0.5), (23, 3.1), (35, 4.8), (48, 3.6), (62, 6.3), (75, 5.0), (88, 1)]:
        center = 40 + 2.0 * math.sin(phase - x * 0.11)
        puff = width + 0.8 * math.sin(2 * phase - x * 0.14)
        plume_top.append((x, center - puff))
        plume_bottom.append((x, center + puff))
    painting.path(smooth_path(plume_top + plume_bottom[::-1]), "#aacfd6", opacity=0.36)

    for offset, sign in [(0.05, -1), (0.3, 1), (0.55, -1), (0.8, 1)]:
        progress = (index / FRAME_COUNT + offset) % 1
        alpha = math.sin(math.pi * progress)
        x = 87 - 70 * progress
        y = 40 + sign * (4 + 6 * progress) + 1.6 * math.sin(TAU * progress + offset)
        radius = 2.8 + 4.5 * progress
        puff = [
            (
                x + radius * math.cos(angle),
                y + radius * 0.58 * math.sin(angle)
                + 0.7 * math.sin(3 * angle + phase),
            )
            for angle in [TAU * sample / 10 for sample in range(10)]
        ]
        painting.path(smooth_path(puff), "#d9e9e4", opacity=0.46 * alpha)
        painting.path(
            f"M{number(x - radius * 0.5)},{number(y + radius * 0.1)}"
            f" Q{number(x)},{number(y - radius * 0.52)}"
            f" {number(x + radius * 0.65)},{number(y - radius * 0.13)}",
            stroke="#80b6c7",
            width=0.85,
            opacity=0.38 * alpha,
        )

    for offset, sign in [(0.13, -1), (0.46, 1), (0.79, -1)]:
        progress = (index / FRAME_COUNT + offset) % 1
        alpha = math.sin(math.pi * progress)
        x = 82 - 58 * progress
        y = 40 + sign * (9 + 5 * progress)
        angle = phase * 2 + offset * TAU
        radius = 2.1 + alpha * 1.5
        length = radius * (0.6 + 0.4 * abs(math.cos(angle)))
        shard = [
            (x + radius, y),
            (x - radius * 0.2, y - length),
            (x - radius, y + 0.3),
            (x + radius * 0.15, y + length),
        ]
        painting.path(polygon_path(shard), "#d7eeea", "#6cabc1", 0.7, alpha)
        painting.path(
            polygon_path([shard[0], shard[1], (x, y)]),
            "#eff8ed",
            opacity=alpha,
        )

    vertices = [(18.0, 0.0, 0.0), (-15.0, 0.0, 0.0)]
    for sample, (radius, x) in enumerate(zip([14, 16, 13, 15, 12], [-1, 0, 2, -1, 0])):
        angle = TAU * sample / 5 + phase
        vertices.append((float(x), radius * math.cos(angle), radius * math.sin(angle)))

    projected = [project(vertex) for vertex in vertices]
    painting.path(polygon_path(convex_hull(projected)), "#9dcbda", "#5d8ba3", 1.2)
    light = normalized((0.45, -0.62, 0.72))
    view = normalized((-0.2, -0.16, 1.0))
    faces = []
    for sample in range(5):
        pair = (sample + 2, (sample + 1) % 5 + 2)
        for tip in (0, 1):
            ids = [tip, *pair]
            triangle = [vertices[value] for value in ids]
            normal = cross(subtract(triangle[1], triangle[0]), subtract(triangle[2], triangle[0]))
            center = tuple(sum(vertex[axis] for vertex in triangle) / 3 for axis in range(3))
            if dot(normal, center) < 0:
                normal = tuple(-value for value in normal)
            normal = normalized(normal)
            if dot(normal, view) <= 0:
                continue
            illumination = dot(normal, light)
            color = (
                "#6096ad" if illumination < 0.03
                else "#8fc9d8" if illumination < 0.35
                else "#c7e7e7" if illumination < 0.72
                else "#f3f8e9"
            )
            faces.append((dot(center, view), ids, color, illumination))

    for _, ids, color, illumination in sorted(faces):
        points = [projected[value] for value in ids]
        painting.path(polygon_path(points), color, "#6f9fb4", 0.72)
        center = (
            sum(value[0] for value in points) / 3,
            sum(value[1] for value in points) / 3,
        )
        inset = [
            (
                center[0] + (value[0] - center[0]) * 0.57,
                center[1] + (value[1] - center[1]) * 0.57,
            )
            for value in points
        ]
        if illumination > 0.35:
            painting.path(
                polygon_path([inset[0], inset[1], center]),
                "#f4faef",
                opacity=0.24,
            )
        if illumination > 0.55:
            painting.path(
                f"M{point(inset[0])} L{point(inset[1])}",
                stroke="#f8fcf4",
                width=0.85,
                opacity=0.8,
            )

    # The near ridge travels between physical facets as the irregular crystal rolls.
    near_ring = max(range(2, 7), key=lambda sample: dot(vertices[sample], view))
    painting.path(
        f"M{point(projected[1])} L{point(projected[near_ring])} L{point(projected[0])}",
        stroke="#e6f3ea",
        width=0.92,
        opacity=0.78,
    )
    painting.ellipse(96, 40, 1.05, 1.05, "#edf6eb", 0.8)
    return painting.export()


def electric_polyline(points: list[tuple[float, float]]) -> str:
    return "M" + " L".join(point(value) for value in points)


def paint_storm(index: int) -> str:
    phase = TAU * index / FRAME_COUNT
    painting = Painting("storm", index)
    halo = painting.gradient(
        "charge-halo",
        [("0%", "#ddd2e5", 0.36), ("60%", "#b9a6d0", 0.18), ("100%", "#b9a6d0", 0)],
    )
    painting.ellipse(96, 40, 24, 24, halo)

    tail = []
    for sample, x in enumerate([12, 25, 37, 49, 61, 73, 88]):
        y = 40 + 3.4 * math.sin(phase + sample * 2.1) + 1.5 * math.sin(3 * phase - sample * 1.4)
        tail.append((x, y))
    tail_path = electric_polyline(tail)
    painting.path(tail_path, stroke="#ae9bcd", width=5.7, opacity=0.27)
    painting.path(tail_path, stroke="#8f7ab2", width=3.0, opacity=0.88)
    painting.path(tail_path, stroke="#eee3ed", width=1.15)
    for sample, sign in [(1, -1), (3, 1), (5, -1)]:
        root = tail[sample]
        branch = [
            root,
            (root[0] - 4.5, root[1] + sign * (4 + math.sin(2 * phase + sample))),
            (root[0] - 10, root[1] + sign * (2 + math.cos(phase + sample))),
            (root[0] - 14, root[1] + sign * (8 + math.sin(phase * 3 + sample))),
        ]
        pulse = 0.58 + 0.3 * math.sin(phase * 2 + sample)
        painting.path(electric_polyline(branch), stroke="#a48ac6", width=2.05, opacity=pulse)
        painting.path(electric_polyline(branch), stroke="#fff1ce", width=0.72, opacity=pulse)

    blob = []
    for sample in range(24):
        angle = TAU * sample / 24
        radius = 16 + 1.35 * math.sin(3 * angle - 2 * phase) + 0.8 * math.cos(5 * angle + phase)
        blob.append((96 + radius * math.cos(angle), 40 + radius * math.sin(angle)))
    painting.path(smooth_path(blob), "#9784bd", "#736292", 1.1)

    inner = []
    for sample in range(18):
        angle = TAU * sample / 18
        radius = 12.0 + 1.25 * math.sin(2 * angle + phase) + 0.7 * math.cos(4 * angle - 2 * phase)
        inner.append(
            (
                96 + 0.9 * math.cos(phase) + radius * math.cos(angle),
                40 + 0.8 * math.sin(phase * 2) + radius * math.sin(angle),
            )
        )
    painting.path(smooth_path(inner), "#baa5d4")
    inner_light = [
        (89 + math.sin(phase), 34 + 1.6 * math.sin(phase + 0.4)),
        (97, 29.6 + math.sin(phase * 2)),
        (104.5 + math.cos(phase), 34.5 + math.sin(phase + 2)),
        (106, 42 + 1.2 * math.cos(phase + 1)),
        (99, 47 + math.sin(phase * 2 + 1)),
        (89, 43 + math.cos(phase)),
    ]
    painting.path(smooth_path(inner_light), "#d7c6e5", opacity=0.9)

    for branch_index, direction in enumerate([-1.75, -0.52, 0.64, 1.85]):
        angle = direction + 0.07 * math.sin(phase * 2 + branch_index)
        root_radius = 14.0
        root = (96 + root_radius * math.cos(angle), 40 + root_radius * math.sin(angle))
        first_angle = angle + 0.12 * math.sin(phase * 3 + branch_index * 1.9)
        second_angle = angle - 0.13 * math.cos(phase * 2 + branch_index)
        stem = [
            root,
            (96 + 18.5 * math.cos(first_angle), 40 + 18.5 * math.sin(first_angle)),
            (96 + 19.3 * math.cos(second_angle), 40 + 19.3 * math.sin(second_angle)),
            (96 + 24 * math.cos(angle + 0.07), 40 + 24 * math.sin(angle + 0.07)),
        ]
        split_angle = angle + 0.29 + 0.07 * math.sin(phase + branch_index)
        fork = [
            stem[1],
            (96 + 20.2 * math.cos(split_angle), 40 + 20.2 * math.sin(split_angle)),
            (96 + 23.0 * math.cos(split_angle + 0.07), 40 + 23.0 * math.sin(split_angle + 0.07)),
        ]
        pulse = 0.72 + 0.25 * math.sin(2 * phase + branch_index * 1.6)
        for branch in (stem, fork):
            data = electric_polyline(branch)
            painting.path(data, stroke="#9d84be", width=3.1, opacity=pulse * 0.45)
            painting.path(data, stroke="#fff0cd", width=1.05, opacity=pulse)

    for current_index in range(3):
        current = []
        for sample in range(8):
            parameter = sample / 7
            angle = -1.9 + parameter * 3.9 + current_index * 1.7 + phase * (1 if current_index == 1 else -1)
            radius = 7 + 2.8 * math.sin(parameter * math.pi + phase + current_index)
            x = 96 + radius * math.cos(angle)
            y = 40 + radius * 0.85 * math.sin(angle)
            current.append((x, y))
        data = smooth_path(current, False)
        painting.path(data, stroke="#a28abb", width=2.65, opacity=0.75)
        painting.path(data, stroke="#fff3d3", width=1.08, opacity=0.95)

    central = [
        (91, 39 + math.sin(phase)),
        (95, 36.6 + math.cos(phase * 2)),
        (97, 40),
        (101, 41.8 + math.sin(phase * 2 + 0.3)),
    ]
    painting.path(electric_polyline(central), stroke="#fff9df", width=1.5)
    painting.ellipse(96, 40, 1.4, 1.4, "#fff9df")

    for offset, sign in [(0.18, -1), (0.52, 1), (0.86, -1)]:
        progress = (index / FRAME_COUNT + offset) % 1
        alpha = math.sin(math.pi * progress)
        x = 80 - progress * 60
        y = 40 + sign * (11 + math.sin(TAU * progress) * 2)
        spark = [
            (x - 2.2, y),
            (x, y - 1.8),
            (x + 2.2, y),
            (x, y + 1.8),
        ]
        painting.path(polygon_path(spark), "#ddd0e7", opacity=alpha * 0.8)
        painting.ellipse(x, y, 0.7, 0.7, "#fff2cc", alpha)
    return painting.export()


PAINTERS = {"fire": paint_fire, "ice": paint_ice, "storm": paint_storm}


def author_frames() -> dict:
    animations = {}
    for element, painter in PAINTERS.items():
        directory = SOURCE_DIR / "flight_frames" / element
        directory.mkdir(parents=True, exist_ok=True)
        frames = []
        for index in range(FRAME_COUNT):
            frame = directory / f"frame-{index:02d}.svg"
            frame.write_text(painter(index), encoding="utf-8")
            frames.append(frame.relative_to(PROJECT_DIR).as_posix())
        animations[element] = {
            "path": f"res://assets/illustration/flight_{element}.png",
            "frame_size": [WIDTH, HEIGHT],
            "pivot": list(PIVOT),
            "raster_scale": RASTER_SCALE,
            "columns": 4,
            "frame_count": FRAME_COUNT,
            "fps": FPS,
            "display_scale": DISPLAY_SCALE,
            "frames": frames,
        }
    document = {
        "art_source": "code",
        "disclosure": "code-drawn, no image model",
        "animations": animations,
    }
    (SOURCE_DIR / "flight_animation.json").write_text(
        json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return document


def render_preview(document: dict) -> None:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
    import resvg_py

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    font_path = PROJECT_DIR / "assets/fonts/NotoSansSC-Semibold.ttf"
    label_font = ImageFont.truetype(str(font_path), 14)
    small_font = ImageFont.truetype(str(font_path), 11)
    display_frames = {}
    verification = {}
    display_size = (round(WIDTH * DISPLAY_SCALE), round(HEIGHT * DISPLAY_SCALE))

    for element, animation in document["animations"].items():
        images = []
        margins = []
        for frame_path in animation["frames"]:
            source = (PROJECT_DIR / frame_path).read_text(encoding="utf-8")
            pixels = resvg_py.svg_to_bytes(svg_string=source, zoom=RASTER_SCALE)
            frame = Image.open(io.BytesIO(pixels)).convert("RGBA")
            images.append(frame)
            box = frame.getchannel("A").getbbox()
            frame_margins = [
                box[0] / RASTER_SCALE,
                box[1] / RASTER_SCALE,
                WIDTH - box[2] / RASTER_SCALE,
                HEIGHT - box[3] / RASTER_SCALE,
            ]
            margins.append(frame_margins)
            assert min(frame_margins) >= 3, (element, frame_path, frame_margins)
            assert frame.getpixel((PIVOT[0] * RASTER_SCALE, PIVOT[1] * RASTER_SCALE))[3] > 128
            assert frame.size == (WIDTH * RASTER_SCALE, HEIGHT * RASTER_SCALE)
        for first in range(FRAME_COUNT):
            for second in range(first + 1, FRAME_COUNT):
                difference = ImageChops.difference(images[first], images[second])
                assert any(maximum > 0 for _, maximum in difference.getextrema()), (
                    element, first, second
                )
        crop = (72 * RASTER_SCALE, 16 * RASTER_SCALE, 120 * RASTER_SCALE, 64 * RASTER_SCALE)
        adjacent_change = []
        core_change = []
        for index in range(FRAME_COUNT):
            difference = ImageChops.difference(images[index], images[(index + 1) % FRAME_COUNT])
            adjacent_change.append(round(sum(ImageStat.Stat(difference).mean) / 4, 3))
            core_change.append(round(sum(ImageStat.Stat(difference.crop(crop)).mean) / 4, 3))
        display_frames[element] = [
            frame.convert("RGBa").resize(display_size, Image.Resampling.LANCZOS).convert("RGBA")
            for frame in images
        ]
        verification[element] = {
            "frames": FRAME_COUNT,
            "all_frames_distinct_by_pixels": True,
            "minimum_margin_logical_px": round(min(min(value) for value in margins), 3),
            "pivot_covered_all_frames": True,
            "adjacent_mean_pixel_change_rgba": adjacent_change,
            "core_adjacent_mean_pixel_change_rgba": core_change,
            "last_to_first_is_final_entry": True,
        }

    def contact(indices: list[int], background: str, destination: str, title: str):
        label_width = 76
        cell_width = 116
        row_height = 94
        canvas = Image.new("RGBA", (label_width + len(indices) * cell_width + 14, 3 * row_height + 42), background)
        draw = ImageDraw.Draw(canvas)
        text_color = "#514f43" if background == "#eee8dc" else "#e3ddce"
        draw.text((14, 9), title, font=label_font, fill=text_color)
        for row, element in enumerate(PAINTERS):
            top = 42 + row * row_height
            draw.text((12, top + 22), element.upper(), font=small_font, fill=text_color)
            for column, index in enumerate(indices):
                left = label_width + column * cell_width
                canvas.alpha_composite(display_frames[element][index], (left + 10, top + 5))
                draw.text((left + 44, top + 70), f"{index:02d}", font=small_font, fill=text_color)
        canvas.save(PREVIEW_DIR / destination)

    contact([0, 2, 4, 6, 8, 10], "#eee8dc", "six-frame-contact.png", "Flight motion · actual 96 × 60 display size")
    contact(list(range(FRAME_COUNT)), "#eee8dc", "all-frames-light.png", "12 authored frames · light background")
    contact(list(range(FRAME_COUNT)), "#31443e", "all-frames-dark.png", "12 authored frames · dark background")

    motion = []
    for index in range(FRAME_COUNT):
        canvas = Image.new("RGBA", (380, 174), "#eee8dc")
        draw = ImageDraw.Draw(canvas)
        draw.text((14, 8), "Flight motion · 18 fps", font=label_font, fill="#514f43")
        for column, element in enumerate(PAINTERS):
            x = 10 + column * 124
            draw.text((x + 24, 35), element.upper(), font=small_font, fill="#514f43")
            canvas.alpha_composite(display_frames[element][index], (x + 8, 55))
            draw.line((x + 80, 122, x + 80, 131), fill="#a89985", width=1)
        motion.append(canvas.convert("RGB"))
    # GIF stores centiseconds, so distribute the rounding across the complete loop.
    preview_delays = [
        (round((index + 1) * 100 / FPS) - round(index * 100 / FPS)) * 10
        for index in range(FRAME_COUNT)
    ]
    motion[0].save(
        PREVIEW_DIR / "motion-preview.gif",
        save_all=True,
        append_images=motion[1:],
        duration=preview_delays,
        loop=0,
        disposal=2,
    )
    (PREVIEW_DIR / "verification.json").write_text(
        json.dumps(verification, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"preview_dir": str(PREVIEW_DIR), "verification": verification}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Render contacts and verify fixed-canvas motion.")
    arguments = parser.parse_args()
    document = author_frames()
    if arguments.preview:
        render_preview(document)
    else:
        print(f"Authored {len(PAINTERS) * FRAME_COUNT} frames and flight_animation.json")


if __name__ == "__main__":
    main()
