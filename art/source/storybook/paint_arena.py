"""Author ten campaign environments as editable, portable SVG illustrations."""

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

import natural_late_biomes


SOURCE = Path(__file__).resolve().parent


def element(tag, **attributes):
    attributes = {
        key.replace("_", "-"): value
        for key, value in attributes.items()
        if value is not None
    }
    values = " ".join(
        f'{name}="{escape(str(value))}"' for name, value in attributes.items()
    )
    return f"<{tag} {values}/>"


def path(d, fill, stroke=None, width=1.0, **attributes):
    return element(
        "path",
        d=d,
        fill=fill,
        stroke=stroke,
        stroke_width=width if stroke else None,
        stroke_linecap="round" if stroke else None,
        stroke_linejoin="round" if stroke else None,
        **attributes,
    )


def group(contents, transform=None, opacity=None):
    attributes = ""
    if transform:
        attributes += f' transform="{transform}"'
    if opacity is not None:
        attributes += f' opacity="{opacity}"'
    return "<g" + attributes + ">" + "".join(contents) + "</g>"


def leaf(x, y, scale=1.0, turn=0.0, color="#90b58e", shade="#5c9276"):
    return group(
        [
            path(
                "M0 0 C-9 -10 -11 -21 -5 -33 C4 -30 12 -18 9 -7 C7 -2 3 0 0 0Z",
                color,
                "#527d62",
                0.7,
            ),
            path("M0 0 C0 -10 -1 -21 -5 -30", "none", shade, 0.8),
            path("M-1 -10 Q-6 -14 -7 -20 M-2 -18 Q3 -20 5 -24", "none", shade, 0.5),
            path("M-4 -29 C-8 -22 -7 -16 -5 -12", "none", "#d7e0b9", 1.25),
        ],
        f"translate({x} {y}) rotate({turn}) scale({scale})",
    )


def document(width, height, contents, definitions="", anchor=None):
    anchor_attribute = f' data-anchor="{anchor}"' if anchor else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" data-codeart="storybook"{anchor_attribute}>\n'
        + definitions
        + "\n".join(contents)
        + "\n</svg>\n"
    )


# The sampled water ribbon is also the contract used by the runtime flow map.
RIVER_KNOTS = [
    [8, -30, 24],
    [8, 70, 22],
    [8, 170, 22],
    [8, 285, 22],
    [8, 402, 23],
    [8, 516, 24],
    [10, 620, 26],
    [15, 653, 38],
    [55, 680, 62],
    [121, 696, 78],
    [198, 700, 84],
    [283, 699, 84],
    [376, 698, 88],
    [511, 707, 103],
]


def river_centerline():
    points = []
    for index in range(len(RIVER_KNOTS) - 1):
        a = RIVER_KNOTS[max(0, index - 1)]
        b = RIVER_KNOTS[index]
        c = RIVER_KNOTS[index + 1]
        d = RIVER_KNOTS[min(len(RIVER_KNOTS) - 1, index + 2)]
        for step in range(20):
            t = step / 20
            value = [
                0.5
                * (
                    2 * b[axis]
                    + (-a[axis] + c[axis]) * t
                    + (2 * a[axis] - 5 * b[axis] + 4 * c[axis] - d[axis]) * t * t
                    + (-a[axis] + 3 * b[axis] - 3 * c[axis] + d[axis]) * t * t * t
                )
                for axis in range(3)
            ]
            points.append([round(number, 3) for number in value])
    points.append(RIVER_KNOTS[-1])
    return points


def ribbon_edges(points, half_width=0.5):
    left, right = [], []
    for index, point in enumerate(points):
        previous = points[max(0, index - 1)]
        following = points[min(len(points) - 1, index + 1)]
        dx, dy = following[0] - previous[0], following[1] - previous[1]
        length = math.hypot(dx, dy)
        normal = (-dy / length, dx / length)
        distance = point[2] * half_width
        left.append((point[0] + normal[0] * distance, point[1] + normal[1] * distance))
        right.append((point[0] - normal[0] * distance, point[1] - normal[1] * distance))
    return left, right


def polyline(points, closed=False):
    first, *others = points
    result = f"M{first[0]:.3f} {first[1]:.3f}"
    result += " ".join(f"L{x:.3f} {y:.3f}" for x, y in others)
    return result + ("Z" if closed else "")


def ribbon(points, half_width=0.5):
    left, right = ribbon_edges(points, half_width)
    return polyline(left + list(reversed(right)), True)


THEMES = {
    "forest": {
        "sky": "#eee8cc",
        "mist": "#b9c7a7",
        "ground": "#b8c89a",
        "light": "#e8e9bc",
        "shade": "#8ca986",
        "deep": "#4a715d",
        "earth": "#d6c295",
        "stone": "#a7b69b",
        "bark": "#a38a60",
        "bark_dark": "#675f46",
        "bark_light": "#d0b379",
        "water": "#7cc0bc",
        "leaf": "#90b78f",
    },
    "bamboo": {
        "sky": "#edf0d6",
        "mist": "#c2d5be",
        "ground": "#bccdae",
        "light": "#eaf1cc",
        "shade": "#8fb299",
        "deep": "#4c7f6e",
        "earth": "#d1ceaa",
        "stone": "#a9beb2",
        "bark": "#819b73",
        "bark_dark": "#48695c",
        "bark_light": "#b6c98b",
        "water": "#8accc4",
        "leaf": "#92c3a6",
    },
    "meadow": {
        "sky": "#f2edce",
        "mist": "#cbd7b6",
        "ground": "#c8d89e",
        "light": "#f3f0c7",
        "shade": "#a1bc86",
        "deep": "#668c61",
        "earth": "#e0cda4",
        "stone": "#afbda0",
        "bark": "#aba07b",
        "bark_dark": "#68795b",
        "bark_light": "#dac99b",
        "water": "#87c9c0",
        "leaf": "#add190",
    },
    "ruins": {
        "sky": "#dae5de",
        "mist": "#b4cbbd",
        "ground": "#bfcaba",
        "light": "#edf0d6",
        "shade": "#95afa2",
        "deep": "#627f75",
        "earth": "#d4d0b6",
        "stone": "#a8bbb0",
        "bark": "#859678",
        "bark_dark": "#546b56",
        "bark_light": "#bed0a4",
        "water": "#88babc",
        "leaf": "#83af9b",
    },
    "autumn": {
        "sky": "#f5e3be",
        "mist": "#d6c19b",
        "ground": "#d8c09a",
        "light": "#f3e5c4",
        "shade": "#b79f7c",
        "deep": "#84695c",
        "earth": "#e3c498",
        "stone": "#b7ad94",
        "bark": "#b78b5f",
        "bark_dark": "#805d46",
        "bark_light": "#e6bd82",
        "water": "#98c4b9",
        "leaf": "#dfaf76",
    },
    "canyon": {
        "sky": "#f3e5c7",
        "mist": "#d8b697",
        "ground": "#d9b994",
        "light": "#f0d9b3",
        "shade": "#c09a7a",
        "deep": "#936f58",
        "earth": "#e6cda8",
        "stone": "#b69176",
        "bark": "#ab8060",
        "bark_dark": "#83614f",
        "bark_light": "#d6ac7e",
        "water": "#8bc5c8",
        "leaf": "#bcc293",
    },
    "marsh": {
        "sky": "#7c98a6",
        "mist": "#9db8b1",
        "ground": "#a8c0ab",
        "light": "#dce4ca",
        "shade": "#789b92",
        "deep": "#3f6667",
        "earth": "#bbc3a3",
        "stone": "#93afa4",
        "bark": "#8e9478",
        "bark_dark": "#606d5c",
        "bark_light": "#c0c4a1",
        "water": "#91bdc4",
        "leaf": "#9cc6ad",
    },
    "cavern": {
        "sky": "#abbfc5",
        "mist": "#91a5b5",
        "ground": "#b6c4cb",
        "light": "#dde6e7",
        "shade": "#91adbc",
        "deep": "#546e82",
        "earth": "#c4c9d4",
        "stone": "#93a4b8",
        "bark": "#899b99",
        "bark_dark": "#5b7180",
        "bark_light": "#bdd0ce",
        "water": "#9ecdd9",
        "leaf": "#aabccc",
    },
    "snow": {
        "sky": "#e4edef",
        "mist": "#b7cdd2",
        "ground": "#dce7e5",
        "light": "#faf6e8",
        "shade": "#afc8d0",
        "deep": "#5c8190",
        "earth": "#e9ecdf",
        "stone": "#9db5c0",
        "bark": "#878f89",
        "bark_dark": "#5b7077",
        "bark_light": "#bbc3af",
        "water": "#a5d2df",
        "leaf": "#c1dbd1",
    },
    "sanctuary": {
        "sky": "#f4edd8",
        "mist": "#d7dabc",
        "ground": "#dedabc",
        "light": "#f8f0d5",
        "shade": "#c1c3a0",
        "deep": "#829174",
        "earth": "#e8d7b6",
        "stone": "#c6c4a9",
        "bark": "#a9a88a",
        "bark_dark": "#82846a",
        "bark_light": "#d7d1a9",
        "water": "#abd3ca",
        "leaf": "#c7d5a2",
    },
}


def defs(colors):
    return f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{colors["sky"]}"/><stop offset="1" stop-color="{colors["mist"]}"/></linearGradient>
<linearGradient id="ground" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="336" y2="800"><stop stop-color="{colors["light"]}"/><stop offset=".5" stop-color="{colors["ground"]}"/><stop offset="1" stop-color="{colors["shade"]}"/></linearGradient>
<linearGradient id="bark" x1="0" y1="0" x2="1" y2=".1"><stop stop-color="{colors["bark_dark"]}"/><stop offset=".43" stop-color="{colors["bark"]}"/><stop offset=".61" stop-color="{colors["bark_light"]}"/><stop offset="1" stop-color="{colors["bark_dark"]}"/></linearGradient>
<linearGradient id="rock" x1="0" y1="0" x2=".75" y2="1"><stop stop-color="{colors["light"]}"/><stop offset=".5" stop-color="{colors["stone"]}"/><stop offset="1" stop-color="{colors["deep"]}"/></linearGradient>
</defs>'''


def leaf_fan(x, y, size, turn, dark, middle, light):
    leaves = [
        path("M0 0Q-15 0 -17 -10Q-7 -14 0 -2Z", dark),
        path("M1 0Q-11 -11 -7 -20Q4 -17 5 -4Z", middle),
        path("M4 0Q2 -16 12 -20Q20 -10 8 1Z", light),
        path("M8 1Q15 -8 25 -2Q23 9 10 7Z", middle),
        path("M-3 3Q-14 0 -15 8Q-6 13 1 7Z", middle),
        path("M1 4Q8 0 12 9Q7 16 1 9Z", dark),
        path("M-9 -7L0 1L10 -11M0 1L17 2", "none", dark, 0.7, opacity=0.37),
        path("M5 -11L10 -15M14 0L20 0", "none", light, 1.05, opacity=0.65),
    ]
    return group(leaves, f"translate({x} {y}) rotate({turn}) scale({size})")


def oak_cluster(x, y, scale, colors, turn=0, distant=False):
    dark, middle, light = (
        (colors["shade"], colors["mist"], colors["ground"])
        if distant
        else (colors["deep"], colors["shade"], colors["light"])
    )
    parts = [
        path(
            "M-57 5C-63 -3 -55 -11 -49 -13Q-55 -27 -40 -30Q-40 -42 -24 -37Q-14 -52 -4 -40Q12 -50 20 -34Q41 -39 46 -25Q63 -28 62 -12Q78 -5 65 9Q68 23 50 25Q39 38 22 28Q7 41 -9 29Q-28 40 -38 24Q-60 26 -57 5Z",
            dark,
            dark,
            0.65,
        ),
        path(
            "M-54 -3Q-58 -19 -40 -21Q-40 -34 -27 -30Q-12 -41 -2 -31Q14 -43 21 -25Q37 -30 43 -19Q60 -23 59 -8Q68 1 54 9Q48 24 35 17Q25 29 12 19Q-1 28 -12 17Q-31 24 -34 11Q-49 19 -54 -3Z",
            middle,
        ),
        path(
            "M-36 -25Q-25 -41 -12 -31Q-3 -40 5 -29Q22 -34 28 -19Q13 -13 1 -16Q-13 -10 -21 -18Z",
            light,
            opacity=0.72,
        ),
        path("M29 -14Q40 -25 50 -13Q58 -12 58 -4Q45 2 30 -3Z", light, opacity=0.53),
        path(
            "M-39 9Q-29 18 -22 10M8 19Q21 28 31 14M44 8Q57 16 62 6",
            "none",
            middle,
            2.2,
            opacity=0.6,
        ),
    ]
    positions = [
        (-46, -6, 0.37, -22),
        (-29, -23, 0.48, -19),
        (-15, -8, 0.42, 18),
        (1, -28, 0.46, -7),
        (17, -17, 0.44, 18),
        (39, -10, 0.45, 26),
        (-34, 10, 0.36, -8),
        (-9, 13, 0.4, 13),
        (18, 9, 0.41, -19),
        (44, 13, 0.33, 28),
    ]
    for index, (lx, ly, size, angle) in enumerate(positions):
        parts.append(
            leaf_fan(lx, ly, size, angle, dark, middle, light if index < 6 else middle)
        )
    return group(
        parts,
        f"translate({x} {y}) rotate({turn}) scale({scale})",
        0.63 if distant else 1,
    )


def fern(x, y, size, colors, turn=0, opacity=1):
    parts = [path("M-20 5Q0 -2 20 6Q5 10 -20 5Z", colors["deep"], opacity=0.14)]
    for stem, lean, length in [(-5, -13, 26), (0, -2, 36), (6, 16, 29)]:
        parts.append(
            path(
                f"M{stem} 6Q{lean * 0.3:.1f} {-length * 0.56:.1f} {lean} {-length}",
                "none",
                colors["deep"],
                0.8,
            )
        )
        for i in range(1, 6):
            t = i / 6
            sy = 6 - (length + 6) * t
            sx = stem * (1 - t) + lean * t * t
            width = 9 * math.sin(math.pi * t) + 1
            parts.append(
                path(
                    f"M{sx:.1f} {sy:.1f}Q{sx - width:.1f} {sy - 9:.1f} {sx - width - 2:.1f} {sy - 2:.1f}Q{sx - width * 0.45:.1f} {sy + 2:.1f} {sx:.1f} {sy:.1f}Q{sx + width * 0.8:.1f} {sy - 9:.1f} {sx + width + 1:.1f} {sy - 3:.1f}Q{sx + width * 0.6:.1f} {sy + 1:.1f} {sx:.1f} {sy:.1f}Z",
                    colors["shade"],
                    colors["deep"],
                    0.45,
                )
            )
        parts.append(
            path(
                f"M{stem} 5Q{lean * 0.3:.1f} {-length * 0.5:.1f} {lean} {-length + 3}",
                "none",
                colors["light"],
                0.6,
                opacity=0.77,
            )
        )
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({size})", opacity)


def leaf_shadow(x, y, scale, colors, turn=0):
    parts = [
        path(
            "M-41 9Q-20 -5 3 3Q23 -3 45 9Q21 24 -8 19Q-24 24 -41 9Z",
            colors["deep"],
            opacity=0.075,
        )
    ]
    for lx, ly, size, angle in [
        (-27, 2, 0.48, 22),
        (-10, 10, 0.55, -17),
        (11, -1, 0.7, 10),
        (30, 10, 0.45, 41),
    ]:
        parts.append(
            group(
                [
                    leaf_fan(
                        lx,
                        ly,
                        size,
                        angle,
                        colors["deep"],
                        colors["deep"],
                        colors["deep"],
                    )
                ],
                opacity=0.105,
            )
        )
    parts.append(
        path(
            "M-33 15L25 -3M-17 9L-27 -2M5 1L19 12",
            "none",
            colors["deep"],
            0.8,
            opacity=0.055,
        )
    )
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})")


def grass_island(x, y, width, height, colors, turn=0, opacity=1):
    return group(
        [
            path(
                "M-57 8Q-63 -6 -42 -11Q-33 -25 -13 -19Q6 -27 20 -17Q42 -23 48 -9Q66 -7 60 5Q69 17 45 22Q24 34 5 25Q-18 33 -33 24Q-51 27 -57 8Z",
                colors["shade"],
                opacity=0.20,
            ),
            path(
                "M-54 1Q-43 -14 -29 -10Q-17 -20 -3 -15Q12 -22 24 -12Q39 -17 51 -4Q27 2 4 0Q-23 8 -54 1Z",
                colors["light"],
                opacity=0.26,
            ),
            path(
                "M-39 3Q-19 -4 -3 -1L14 2Q-8 9 -25 9Z M17 12Q29 2 47 4L55 9Q34 10 25 17Z M-36 17Q-27 12 -13 15L0 20Q-18 22 -36 17Z",
                colors["ground"],
                opacity=0.67,
            ),
            path(
                "M-45 8Q-30 3 -18 8M-11 2Q6 -1 17 3M20 20Q36 11 51 15",
                "none",
                colors["light"],
                1.9,
                opacity=0.25,
            ),
            path(
                "M-32 25L-18 26M37 -10L46 -6", "none", colors["deep"], 0.7, opacity=0.12
            ),
        ],
        f"translate({x} {y}) rotate({turn}) scale({width / 122:.4f} {height / 54:.4f})",
        opacity,
    )


def bamboo_spray(x, y, scale, turn, colors, opacity=1):
    parts = [
        path(
            "M-42 4Q-5 -10 38 -1M-22 0Q-17 -16 -1 -27M0 -4Q12 -21 29 -19M16 -3Q30 5 43 19",
            "none",
            colors["deep"],
            0.85,
        )
    ]
    for lx, ly, angle, size in [
        (-31, 2, -77, 0.85),
        (-23, -3, -40, 0.86),
        (-17, -13, -68, 0.89),
        (-6, -22, -40, 0.80),
        (-12, -4, -7, 0.96),
        (-2, -6, 20, 0.92),
        (12, -17, 2, 0.88),
        (24, -18, 20, 0.86),
        (13, -1, 83, 0.83),
        (25, 5, 36, 0.89),
        (37, 16, 30, 0.77),
        (29, -1, 65, 0.86),
    ]:
        parts.append(
            group(
                [
                    path(
                        "M0 0Q-5 -12 0 -31Q5 -16 0 0Z",
                        colors["shade"],
                        colors["deep"],
                        0.4,
                    ),
                    path(
                        "M0 -2Q1 -13 0 -26", "none", colors["light"], 0.6, opacity=0.62
                    ),
                ],
                f"translate({lx} {ly}) rotate({angle}) scale({size})",
            )
        )
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})", opacity)


def bamboo_culm(x, foot, height, width, lean, colors, opacity=1):
    parts = [
        path(
            f"M{-width / 2:.1f} 0Q{-width / 2 + lean * 0.4:.1f} {-height * 0.56:.1f} {lean - width * 0.4:.1f} {-height}L{lean + width * 0.4:.1f} {-height - 1}Q{width / 2 + lean * 0.4:.1f} {-height * 0.56:.1f} {width / 2:.1f} 0Z",
            colors["bark"],
            colors["bark_dark"],
            0.55,
        ),
        path(
            f"M{-width * 0.18:.1f} -3Q{lean * 0.4 - width * 0.18:.1f} {-height * 0.56:.1f} {lean - width * 0.2:.1f} {-height + 5}",
            "none",
            colors["bark_light"],
            max(0.7, width * 0.17),
            opacity=0.76,
        ),
    ]
    for i in range(1, 7):
        t = i / 7
        px, py = lean * t * t, -height * t
        parts.append(
            path(
                f"M{px - width * 0.62:.1f} {py:.1f}L{px + width * 0.59:.1f} {py - 1:.1f}",
                "none",
                colors["deep"],
                max(0.7, width * 0.17),
            )
        )
        parts.append(
            path(
                f"M{px - width * 0.5:.1f} {py + 2:.1f}L{px + width * 0.49:.1f} {py + 1:.1f}",
                "none",
                colors["light"],
                max(0.65, width * 0.13),
                opacity=0.66,
            )
        )
        if i % 2:
            parts.append(
                bamboo_spray(
                    px, py, min(height / 380, 0.73), -18 if i % 3 else 165, colors, 0.9
                )
            )
    return group(parts, f"translate({x} {foot})", opacity)


def flower_bed(x, y, scale, colors, hue="#e7cf83", turn=0):
    parts = [
        grass_island(0, 1, 91, 29, colors),
        turf(-21, 4, 0.65, colors, -15),
        turf(18, 8, 0.63, colors, 17),
    ]
    for lx, ly, size in [
        (-24, -2, 0.85),
        (-9, -9, 1),
        (9, -2, 0.92),
        (23, -4, 0.77),
        (-2, 8, 0.74),
    ]:
        parts.append(
            path(
                f"M{lx} {ly + 12}Q{lx + 3} {ly + 3} {lx} {ly - 4}",
                "none",
                colors["deep"],
                0.8,
            )
        )
        petals = [
            path(
                "M0 0Q-8 -4 -7 -9Q-1 -10 1 -3Q0 -11 6 -11Q11 -4 4 -1Q12 -3 14 3Q12 10 5 4Q10 11 4 14Q-3 12 0 5Q-8 9 -11 4Q-10 -3 0 0Z",
                hue,
                colors["shade"],
                0.55,
            ),
            element(
                "ellipse",
                cx=2,
                cy=1,
                rx=2.8,
                ry=2.5,
                fill=colors["bark_light"],
                stroke=colors["bark_dark"],
                stroke_width=0.45,
            ),
            path(
                "M-3 -6L-1 -3M6 -6L4 -3M9 4L6 3",
                "none",
                colors["light"],
                0.65,
                opacity=0.8,
            ),
        ]
        parts.append(group(petals, f"translate({lx} {ly - 5}) scale({size * 0.56})"))
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})")


def paving_block(x, y, width, height, colors, turn=0, moss=False, opacity=1):
    parts = [
        path(
            "M-43 -9L-22 -16L24 -14L44 -5L37 18L-25 23L-45 14Z",
            colors["shade"],
            colors["deep"],
            0.55,
        ),
        path(
            "M-43 -16L-22 -23L24 -21L44 -12L37 10L-25 16L-45 7Z",
            colors["stone"],
            colors["deep"],
            0.65,
        ),
        path(
            "M-37 -14L-20 -19L23 -17L38 -10L32 5L-23 11L-39 4Z",
            colors["light"],
            opacity=0.45,
        ),
        path(
            "M-36 -14L-19 -19L22 -17M-38 4L-24 10M30 7L36 -8",
            "none",
            colors["light"],
            1.1,
            opacity=0.84,
        ),
        path(
            "M-8 -20L-3 -9L-10 0L-6 12M-3 -9L11 -8L17 2M25 -17L22 -8",
            "none",
            colors["deep"],
            0.6,
            opacity=0.5,
        ),
    ]
    if moss:
        parts.extend(
            [
                path(
                    "M-45 0Q-33 -4 -28 1Q-27 7 -16 9Q-18 15 -29 16L-43 12Z M29 -19Q40 -15 44 -10L40 -3Q31 -6 31 -13Z",
                    colors["ground"],
                    colors["shade"],
                    0.45,
                ),
                path(
                    "M-35 3L-32 10M-25 8L-21 13M35 -14L39 -10",
                    "none",
                    colors["light"],
                    0.7,
                    opacity=0.77,
                ),
            ]
        )
    return group(
        parts,
        f"translate({x} {y}) rotate({turn}) scale({width / 89:.4f} {height / 46:.4f})",
        opacity,
    )


def crystal_cluster(x, y, scale, colors, turn=0, opacity=1):
    return group(
        [
            element(
                "ellipse",
                cx=1,
                cy=-11,
                rx=34,
                ry=27,
                fill=colors["light"],
                opacity=0.15,
            ),
            path(
                "M-20 3L-25 -23L-14 -43L-5 -24L-3 6Z",
                colors["shade"],
                colors["deep"],
                0.65,
            ),
            path(
                "M-14 -43L-13 -18L-3 6L-12 6L-20 -20Z", "#b7d8d7", colors["deep"], 0.45
            ),
            path("M-5 5L-6 -40L6 -59L19 -39L14 7Z", "#a4cdd6", colors["deep"], 0.7),
            path("M6 -59L4 -28L14 7L1 5L-6 -40Z", "#d9ebe4", colors["deep"], 0.5),
            path("M14 5L18 -20L29 -35L38 -20L31 9Z", "#9ebccf", colors["deep"], 0.6),
            path("M29 -35L26 -13L31 9L21 6L18 -20Z", "#c4e2dc", colors["deep"], 0.45),
            path(
                "M5 -49L0 -37L2 -12M-14 -35L-17 -21M29 -27L24 -17",
                "none",
                colors["light"],
                1.1,
                opacity=0.83,
            ),
            path(
                "M-22 8Q-7 2 12 7Q24 2 39 10Q14 16 -22 8Z",
                colors["stone"],
                colors["deep"],
                0.65,
            ),
        ],
        f"translate({x} {y}) rotate({turn}) scale({scale})",
        opacity,
    )


def sandstone_slab(x, y, width, depth, colors, turn=0, opacity=1):
    parts = [
        path(
            "M-45 1L-37 -14L-7 -19L6 -14L30 -16L47 -5L41 11L16 17L-4 12L-25 16Z",
            colors["shade"],
            colors["deep"],
            0.42,
        ),
        path(
            "M-45 -3L-37 -19L-7 -24L6 -19L30 -21L47 -10L41 5L16 11L-4 7L-25 10Z",
            colors["earth"],
            colors["shade"],
            0.55,
        ),
        path(
            "M-39 -4L-32 -15L-8 -19L6 -15L26 -18L39 -9L36 -1L14 5L-3 1L-24 5Z",
            colors["light"],
            opacity=0.64,
        ),
        path(
            "M-29 -13L-4 -17L10 -12L28 -14M-35 3L-21 6M19 7L35 2",
            "none",
            colors["light"],
            1.05,
            opacity=0.74,
        ),
        path(
            "M-4 -20L-7 -10L2 -5L-2 3M19 -16L13 -7L17 -1M-20 9L-22 14",
            "none",
            colors["deep"],
            0.6,
            opacity=0.46,
        ),
        path(
            "M-3 -17L-5 -9L4 -4M21 -15L16 -6",
            "none",
            colors["light"],
            0.55,
            opacity=0.82,
        ),
    ]
    return group(
        parts,
        f"translate({x} {y}) rotate({turn}) scale({width / 94:.4f} {depth / 35:.4f})",
        opacity,
    )


def pebble_patch(x, y, scale, colors, opacity=0.65):
    pieces = [
        element("ellipse", cx=0, cy=3, rx=22, ry=5, fill=colors["deep"], opacity=0.13),
        path(
            "M-22 1L-17 -7L-8 -9L-2 -4L-3 3L-16 5Z",
            colors["stone"],
            colors["deep"],
            0.55,
        ),
        path(
            "M-8 1L-3 -11L7 -14L17 -8L16 4L5 7Z", colors["stone"], colors["deep"], 0.65
        ),
        path("M15 4L16 -3L23 -5L29 0L25 6Z", colors["stone"], colors["deep"], 0.5),
        path(
            "M-17 -6L-8 -8L-3 -4M-2 -9L7 -12L14 -8M18 -2L23 -4",
            "none",
            colors["light"],
            1.3,
        ),
        path("M0 1L6 4L14 3M-15 1L-8 2", "none", colors["shade"], 0.8),
    ]
    return group(pieces, f"translate({x} {y}) scale({scale})", opacity)


def turf(x, y, scale, colors, turn=0):
    return group(
        [
            path(
                "M-24 7Q-20 1 -10 3Q-6 -1 2 3Q13 0 24 8Q9 13 -24 7Z",
                colors["shade"],
                opacity=0.35,
            ),
            path(
                "M-13 7Q-18 -3 -17 -11Q-9 -6 -8 5M-4 8Q-6 -5 0 -18Q3 -8 2 6M6 8Q8 -4 19 -10Q15 3 10 9",
                colors["shade"],
                colors["deep"],
                0.5,
                opacity=0.42,
            ),
            path(
                "M-12 6Q-16 -3 -17 -8M-1 7Q0 -3 0 -13M9 8L16 -6",
                "none",
                colors["light"],
                0.8,
                opacity=0.74,
            ),
            path(
                "M-23 6L-17 3M18 10L25 8M-1 13L6 12",
                "none",
                colors["deep"],
                0.6,
                opacity=0.32,
            ),
        ],
        f"translate({x} {y}) rotate({turn}) scale({scale})",
    )


def leaf_scatter(x, y, scale, colors, turn=0):
    return group(
        [
            path(
                "M-12 -2Q-8 -10 0 -7Q3 0 -4 3Z", colors["earth"], colors["shade"], 0.5
            ),
            path(
                "M4 2Q8 -5 15 -1Q14 8 5 7Z",
                colors["shade"],
                colors["deep"],
                0.4,
                opacity=0.5,
            ),
            path("M-11 -1L-2 -5M6 5L13 1", "none", colors["light"], 0.6),
            path("M18 0L23 -2M-22 5L-17 4", "none", colors["deep"], 0.55, opacity=0.4),
        ],
        f"translate({x} {y}) rotate({turn}) scale({scale})",
        0.65,
    )


def pine(x, foot, height, colors, snow=True, opacity=1):
    parts = [
        path(
            f"M-5 0Q-2 {-height * 0.35:.1f} -3 {-height * 0.72:.1f}L1 {-height + 7}L7 0Z",
            colors["bark_dark"],
        ),
        path(
            f"M-1 -2L1 {-height * 0.61:.1f}",
            "none",
            colors["bark_light"],
            1.1,
            opacity=0.6,
        ),
    ]
    for tier, (distance, width) in enumerate(
        [(1.0, 0.09), (0.88, 0.15), (0.73, 0.22), (0.56, 0.29), (0.36, 0.34)]
    ):
        top = -height * distance
        half = height * width
        depth = height * (0.23 if tier == 0 else 0.26)
        parts.append(
            path(
                f"M1 {top:.1f}Q{half * 0.18:.1f} {top + depth * 0.33:.1f} {half * 0.35:.1f} {top + depth * 0.51:.1f}Q{half * 0.54:.1f} {top + depth * 0.64:.1f} {half:.1f} {top + depth * 0.91:.1f}L{half * 0.77:.1f} {top + depth * 0.99:.1f}L{half * 0.88:.1f} {top + depth * 1.15:.1f}Q{half * 0.49:.1f} {top + depth * 1.16:.1f} {half * 0.35:.1f} {top + depth * 1.02:.1f}Q{half * 0.11:.1f} {top + depth * 1.22:.1f} {-half * 0.11:.1f} {top + depth * 1.09:.1f}Q{-half * 0.44:.1f} {top + depth * 1.3:.1f} {-half * 0.58:.1f} {top + depth * 1.12:.1f}L{-half * 0.9:.1f} {top + depth * 1.19:.1f}L{-half * 0.78:.1f} {top + depth * 0.99:.1f}L{-half:.1f} {top + depth * 0.99:.1f}Q{-half * 0.38:.1f} {top + depth * 0.68:.1f} {-half * 0.23:.1f} {top + depth * 0.41:.1f}Z",
                colors["deep"],
                colors["shade"],
                0.7,
            )
        )
        parts.append(
            path(
                f"M0 {top + depth * 0.4:.1f}Q{-half * 0.3:.1f} {top + depth * 0.74:.1f} {-half * 0.68:.1f} {top + depth * 0.88:.1f}Q{-half * 0.11:.1f} {top + depth * 0.78:.1f} 2 {top + depth * 0.66:.1f}Q{half * 0.3:.1f} {top + depth * 0.86:.1f} {half * 0.66:.1f} {top + depth * 0.93:.1f}",
                "none",
                colors["shade"],
                1.35,
                opacity=0.67,
            )
        )
        if snow:
            parts.append(
                path(
                    f"M1 {top - 2:.1f}Q{half * 0.19:.1f} {top + depth * 0.28:.1f} {half * 0.39:.1f} {top + depth * 0.5:.1f}Q{half * 0.68:.1f} {top + depth * 0.65:.1f} {half * 0.9:.1f} {top + depth * 0.84:.1f}Q{half * 0.76:.1f} {top + depth * 0.91:.1f} {half * 0.63:.1f} {top + depth * 0.82:.1f}Q{half * 0.39:.1f} {top + depth * 0.93:.1f} {half * 0.19:.1f} {top + depth * 0.78:.1f}Q{half * 0.08:.1f} {top + depth * 0.94:.1f} {-half * 0.07:.1f} {top + depth * 0.84:.1f}Q{-half * 0.35:.1f} {top + depth * 0.98:.1f} {-half * 0.52:.1f} {top + depth * 0.85:.1f}Q{-half * 0.68:.1f} {top + depth * 0.98:.1f} {-half * 0.91:.1f} {top + depth * 0.91:.1f}Q{-half * 0.35:.1f} {top + depth * 0.57:.1f} {-half * 0.19:.1f} {top + depth * 0.3:.1f}Z",
                    colors["shade"],
                    colors["deep"],
                    0.38,
                )
            )
            parts.append(
                path(
                    f"M1 {top - 2:.1f}Q{half * 0.2:.1f} {top + depth * 0.3:.1f} {half * 0.38:.1f} {top + depth * 0.49:.1f}Q{half * 0.67:.1f} {top + depth * 0.63:.1f} {half * 0.88:.1f} {top + depth * 0.79:.1f}Q{half * 0.74:.1f} {top + depth * 0.87:.1f} {half * 0.57:.1f} {top + depth * 0.76:.1f}Q{half * 0.4:.1f} {top + depth * 0.85:.1f} {half * 0.21:.1f} {top + depth * 0.72:.1f}Q{half * 0.03:.1f} {top + depth * 0.87:.1f} {-half * 0.12:.1f} {top + depth * 0.76:.1f}Q{-half * 0.36:.1f} {top + depth * 0.9:.1f} {-half * 0.51:.1f} {top + depth * 0.78:.1f}Q{-half * 0.69:.1f} {top + depth * 0.92:.1f} {-half * 0.85:.1f} {top + depth * 0.86:.1f}Q{-half * 0.31:.1f} {top + depth * 0.55:.1f} {-half * 0.16:.1f} {top + depth * 0.3:.1f}Z",
                    colors["light"],
                )
            )
            parts.append(
                path(
                    f"M{-half * 0.61:.1f} {top + depth * 0.76:.1f}Q{-half * 0.15:.1f} {top + depth * 0.63:.1f} 1 {top + depth * 0.51:.1f}",
                    "none",
                    "#ffffff",
                    1.2,
                    opacity=0.78,
                )
            )
        for side in [-1, 1]:
            parts.append(
                path(
                    f"M{side * half * 0.42:.1f} {top + depth * 0.99:.1f}L{side * half * 0.5:.1f} {top + depth * 1.09:.1f}M{side * half * 0.69:.1f} {top + depth * 1.0:.1f}L{side * half * 0.79:.1f} {top + depth * 1.12:.1f}",
                    "none",
                    colors["deep"],
                    0.7,
                    opacity=0.56,
                )
            )
    return group(parts, f"translate({x} {foot})", opacity)


def footholds(colors, theme):
    points = river_centerline()
    parts = [path(ribbon(points, 0.535), colors["earth"], opacity=0.42)]
    parts.extend(
        [
            path(
                "M0 758C43 741 61 752 94 742C124 730 159 757 190 742C219 735 252 751 280 738C308 729 344 753 376 743C408 732 450 747 480 745V800H0Z",
                "url(#ground)",
            ),
            path(
                "M166 751C192 740 209 749 240 744C269 739 287 744 311 750L328 800H153Z",
                colors["earth"],
                opacity=0.73,
            ),
            path(
                "M168 773Q231 760 314 774", "none", colors["light"], 2.1, opacity=0.62
            ),
        ]
    )
    for x, y, scale in [
        (42, 661, 0.52),
        (125, 661, 0.48),
        (339, 658, 0.55),
        (443, 677, 0.56),
        (81, 756, 0.42),
        (381, 754, 0.52),
    ]:
        parts.append(pebble_patch(x, y, scale, colors, 0.83))
    if theme == "forest":
        for x, y, size, turn in [
            (43, 771, 0.75, -8),
            (119, 781, 0.7, 14),
            (368, 782, 0.68, -12),
            (443, 772, 0.8, 8),
        ]:
            parts.append(turf(x, y, size, colors, turn))
        parts.append(
            path(
                "M318 748Q342 735 367 746Q391 737 404 748L403 754Q365 749 320 756Z",
                colors["deep"],
                opacity=0.21,
            )
        )
    elif theme == "canyon":
        parts.append(
            path(
                "M0 780L24 764L59 767L78 780L68 800H0Z M375 781L397 761L444 766L480 781V800H381Z",
                colors["stone"],
                colors["shade"],
                1,
            )
        )
        parts.append(
            path(
                "M3 783L42 772L69 781M385 785L404 772L453 778",
                "none",
                colors["light"],
                2.2,
            )
        )
    elif theme == "snow":
        parts.append(
            path(
                "M0 769Q24 759 57 768Q87 750 132 767L147 790Q78 782 0 800Z M342 783Q364 760 395 769Q430 749 480 770V800H336Z",
                colors["light"],
                colors["shade"],
                0.7,
            )
        )
        parts.append(
            path(
                "M29 777Q64 769 93 774M381 780Q412 768 454 776",
                "none",
                "#ffffff",
                1.6,
                opacity=0.7,
            )
        )
    return parts


def shoreline_foreground(colors, theme):
    parts = edge_terrain(colors, theme)
    bank_color = colors["light"] if theme == "snow" else colors["ground"]
    for top, length, bulge in [
        (100, 72, 11),
        (226, 59, 7),
        (337, 92, 14),
        (474, 83, 8),
        (579, 51, 13),
    ]:
        parts.append(
            path(
                f"M20.6 {top}Q{bulge} {top + 8} {bulge + 1} {top + 20}Q{bulge - 5} {top + length * 0.62:.1f} 16 {top + length}L20.6 {top + length + 6}Z",
                bank_color,
                colors["shade"],
                0.55,
            )
        )
        parts.append(
            path(
                f"M19 {top + 12}Q{bulge + 2} {top + length * 0.5:.1f} 18 {top + length - 6}",
                "none",
                colors["light"],
                0.8,
                opacity=0.65,
            )
        )
    for x, y, size in [
        (0, 142, 0.44),
        (1, 294, 0.43),
        (-1, 417, 0.5),
        (0, 559, 0.49),
        (4, 632, 0.48),
        (46, 660, 0.48),
        (107, 664, 0.56),
        (164, 663, 0.43),
        (313, 661, 0.46),
        (365, 662, 0.57),
        (436, 666, 0.5),
        (32, 744, 0.47),
        (122, 749, 0.55),
        (340, 748, 0.51),
        (434, 751, 0.63),
    ]:
        parts.append(pebble_patch(x, y, size, colors, 0.92))
        if theme == "snow":
            parts.append(
                group(
                    [
                        path(
                            "M-21 -4Q-13 -13 -5 -7Q5 -19 15 -8Q24 -9 27 1Q8 -1 -1 0Q-15 2 -21 -4Z",
                            colors["light"],
                            colors["shade"],
                            0.42,
                        ),
                        path(
                            "M-15 -7L-9 -9M2 -11Q8 -15 13 -9",
                            "none",
                            "#ffffff",
                            0.8,
                            opacity=0.8,
                        ),
                    ],
                    f"translate({x} {y}) scale({size} {size * 0.72})",
                )
            )
        elif theme == "forest":
            parts.append(
                group(
                    [
                        path(
                            "M-17 1Q-12 -4 -6 -3L-2 2Q7 0 10 4L-4 6Q-13 5 -17 1Z",
                            colors["shade"],
                        ),
                        path(
                            "M-12 0Q-7 -2 -4 1M0 4L6 3",
                            "none",
                            colors["light"],
                            0.6,
                            opacity=0.6,
                        ),
                    ],
                    f"translate({x} {y}) scale({size})",
                )
            )
    if theme == "forest":
        parts.extend(
            [
                oak_cluster(-30, 14, 1.28, colors, -7),
                oak_cluster(495, 17, 1.3, colors, 11),
                path(
                    "M0 648Q28 645 42 652Q60 651 74 657Q62 661 47 655Q34 654 21 659L4 654Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.65,
                ),
                path(
                    "M331 650Q352 646 367 656Q389 652 417 661L446 655L460 660Q433 666 414 667Q385 659 367 661Q349 658 333 655Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.65,
                ),
                path(
                    "M5 650Q30 649 42 654M337 652Q352 649 366 658M388 657L408 663M422 663L444 659",
                    "none",
                    colors["bark_light"],
                    0.9,
                    opacity=0.75,
                ),
                path(
                    "M0 783Q21 766 58 768Q86 759 116 771L133 778Q93 772 71 778Q33 769 0 795Z M368 787Q407 765 444 776L480 767V778Q447 785 424 781Q397 786 382 798Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.8,
                ),
            ]
        )
        for x, y, size, turn in [
            (55, 666, 0.51, -12),
            (141, 665, 0.43, 10),
            (340, 665, 0.47, -13),
            (438, 671, 0.5, 15),
            (49, 769, 0.9, -10),
            (127, 793, 0.7, 15),
            (360, 790, 0.82, -9),
            (450, 773, 0.97, 13),
        ]:
            parts.append(fern(x, y, size, colors, turn))
        for y in [194, 324, 459, 578]:
            parts.append(fern(4, y, 0.30, colors, -7, 0.85))
    elif theme == "canyon":
        parts.extend(
            [
                path(
                    "M0 650L22 646L48 652L62 647L84 657L79 664L36 660L0 660Z M326 649L344 646L367 653L388 648L417 653L439 649L480 657V669L435 661L406 664L368 659L343 661Z",
                    colors["stone"],
                    colors["deep"],
                    0.7,
                ),
                path(
                    "M0 650L22 646L48 652L62 647L82 656L55 657L35 653L17 655Z M333 652L344 647L367 654L389 649L416 654L438 650L472 657L432 657L409 660L376 656Z",
                    colors["light"],
                    opacity=0.8,
                ),
                path(
                    "M0 769L27 758L62 763L79 778L52 792L0 790Z M358 785L382 759L417 767L438 758L480 771V800H359Z",
                    colors["stone"],
                    colors["deep"],
                    0.75,
                ),
                path(
                    "M1 771L29 762L60 767L73 776L44 781Z M365 786L384 764L417 773L439 763L477 773L449 781L412 780L393 790Z",
                    colors["light"],
                    opacity=0.73,
                ),
                path(
                    "M23 762L21 773L33 781M63 769L52 781M397 774L401 782L394 797M441 771L435 781",
                    "none",
                    colors["deep"],
                    0.75,
                    opacity=0.65,
                ),
            ]
        )
    elif theme == "snow":
        parts.extend(
            [
                path(
                    "M0 649Q17 643 32 651Q48 646 65 653Q83 651 94 657Q71 661 54 656Q29 659 13 654L0 656Z M328 653Q348 645 365 652Q392 641 409 654Q429 648 449 655Q467 651 480 659V663Q452 657 432 660Q412 654 396 658Q378 651 358 655Q343 654 328 656Z",
                    colors["light"],
                    colors["shade"],
                    0.55,
                ),
                path(
                    "M0 652Q20 647 32 653M340 653Q355 650 367 653M384 651Q398 648 409 655M438 657L458 658",
                    "none",
                    "#ffffff",
                    1.4,
                    opacity=0.77,
                ),
                path(
                    "M0 764Q26 749 59 759Q93 745 125 762L144 781Q81 770 53 784Q28 778 0 793Z M337 784Q360 759 393 769Q427 746 480 764V800Q432 785 400 790Q378 780 337 799Z",
                    colors["light"],
                    colors["shade"],
                    0.65,
                ),
                path(
                    "M21 769Q39 761 59 766M90 760Q109 759 119 767M365 780Q381 770 400 776M421 767Q445 758 467 767",
                    "none",
                    "#ffffff",
                    1.6,
                    opacity=0.72,
                ),
            ]
        )
    elif theme == "bamboo":
        parts.extend(
            [
                bamboo_spray(-4, 30, 1.12, -7, colors),
                bamboo_spray(476, 26, 1.18, 176, colors),
                path(
                    "M23 650L102 659L105 664L23 655Z M337 656L420 647L423 652L338 661Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.6,
                ),
                path(
                    "M45 652L44 657M67 655L66 660M90 658L90 661M359 654L360 659M384 651L385 656M408 649L409 654",
                    "none",
                    colors["bark_light"],
                    1.0,
                ),
            ]
        )
        for x, y, scale, angle in [
            (47, 667, 0.36, -12),
            (136, 666, 0.33, 17),
            (342, 665, 0.35, -14),
            (441, 667, 0.39, 13),
            (46, 784, 0.89, -12),
            (119, 791, 0.73, 11),
            (363, 787, 0.82, -14),
            (442, 782, 0.94, 14),
        ]:
            parts.append(fern(x, y, scale, colors, angle))
    elif theme == "meadow":
        for x, y, size, hue, turn in [
            (37, 667, 0.56, "#e8d88d", -11),
            (134, 669, 0.46, "#e7bcc1", 10),
            (350, 667, 0.5, "#e6cf86", -9),
            (434, 671, 0.52, "#e7bcb7", 12),
            (43, 785, 1.1, "#e8cf84", -13),
            (135, 798, 0.8, "#e7b7b6", 10),
            (355, 790, 0.84, "#e8dc9e", -12),
            (445, 784, 1.07, "#dcb0b5", 14),
        ]:
            parts.append(flower_bed(x, y, size, colors, hue, turn))
        for x, y, size, turn in [
            (6, 185, 0.41, -9),
            (2, 303, 0.41, 8),
            (6, 414, 0.42, -12),
            (2, 539, 0.40, 7),
            (473, 231, 0.39, 8),
            (475, 371, 0.4, -10),
            (473, 488, 0.4, 11),
            (475, 608, 0.4, -9),
        ]:
            parts.append(turf(x, y, size, colors, turn))
    elif theme == "ruins":
        parts.extend(
            [
                paving_block(13, 53, 81, 76, colors, -10, True),
                paving_block(470, 49, 78, 73, colors, 12, True),
                paving_block(44, 655, 47, 14, colors, -7, True),
                paving_block(128, 655, 45, 14, colors, 11, True),
                paving_block(347, 655, 46, 14, colors, -11, True),
                paving_block(432, 656, 45, 16, colors, 8, True),
                paving_block(60, 783, 87, 39, colors, -8, True),
                paving_block(392, 786, 91, 39, colors, 12, True),
            ]
        )
        for x, y, width, height, angle in [
            (-2, 188, 35, 30, -8),
            (1, 354, 34, 31, 9),
            (-1, 553, 36, 30, -9),
            (481, 248, 35, 33, 9),
            (480, 455, 34, 30, -9),
            (482, 604, 34, 27, 8),
        ]:
            parts.append(paving_block(x, y, width, height, colors, angle, True, 0.93))
        for x, y, size, turn in [
            (49, 783, 0.7, -13),
            (133, 793, 0.72, 14),
            (347, 793, 0.73, -12),
            (441, 781, 0.74, 14),
        ]:
            parts.append(fern(x, y, size, colors, turn))
    elif theme == "autumn":
        parts.extend(
            [
                maple_cluster(-29, 17, 1.25, colors, -9),
                maple_cluster(498, 17, 1.27, colors, 11),
                path(
                    "M7 651Q30 645 48 654L80 650L107 659L102 664L78 656L48 660L24 653L8 656Z M336 655L365 649L397 658L425 651L459 660L455 664L425 657L397 663L365 655L340 659Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.65,
                ),
                path(
                    "M12 652Q32 649 48 658M342 656L365 652L396 661L420 656",
                    "none",
                    colors["bark_light"],
                    1.1,
                    opacity=0.68,
                ),
            ]
        )
        for index, (x, y, scale) in enumerate(
            [
                (46, 668, 0.7),
                (139, 668, 0.6),
                (345, 667, 0.64),
                (438, 673, 0.7),
                (52, 781, 1.38),
                (139, 792, 1.04),
                (355, 790, 1.17),
                (439, 779, 1.38),
            ]
        ):
            parts.append(leaf_scatter(x, y, scale, colors, index * 21))
        for x, y, size, angle in [
            (44, 787, 0.77, -15),
            (132, 794, 0.66, 14),
            (354, 792, 0.7, -13),
            (446, 785, 0.83, 11),
        ]:
            parts.append(fern(x, y, size, colors, angle))
    return parts


def edge_terrain(colors, theme):
    parts = [
        path("M0 0H21V116H0Z", "url(#sky)"),
        path(
            "M0 96H21V641Q21 651 31 658Q43 665 63 672L44 677Q16 668 7 650L0 630Z",
            "url(#ground)",
        ),
    ]
    if theme in ["forest", "autumn", "bamboo", "marsh"]:
        parts.extend(
            [
                path(
                    "M0 76Q10 83 14 102L11 171Q16 190 14 221L18 264Q12 285 15 309L11 362Q17 383 14 414L19 463Q13 480 17 509L12 552Q18 580 13 610L21 641L10 648Q3 628 4 605L0 597Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.65,
                ),
                path(
                    "M5 98L8 158M8 242Q14 267 9 290M7 370L10 401M9 473L12 504M6 556Q10 584 7 603",
                    "none",
                    colors["bark_light"],
                    1.0,
                    opacity=0.67,
                ),
                path(
                    "M459 0H480V649L468 644Q476 608 470 579Q461 538 469 492Q476 443 467 398Q459 360 468 316Q476 270 466 229Q460 180 469 136Q478 88 469 53Z",
                    colors["bark"],
                    colors["bark_dark"],
                    0.65,
                ),
                path(
                    "M477 27Q471 61 476 92M474 152L472 181M472 254Q476 280 471 311M472 403Q477 427 472 453M474 523L472 552M475 609L471 630",
                    "none",
                    colors["bark_light"],
                    1.1,
                    opacity=0.68,
                ),
            ]
        )
    elif theme == "canyon":
        parts.extend(
            [
                path(
                    "M0 0H21L17 46L21 85L15 116L20 154L12 191L19 229L13 270L21 299L13 337L19 370L12 412L19 449L13 491L21 534L14 570L19 602L21 644L8 650L0 636Z",
                    colors["stone"],
                    colors["shade"],
                    0.65,
                ),
                path(
                    "M0 59L15 56M0 113L18 106M0 198L17 206M0 309L17 300M0 421L15 413M0 535L18 540M0 609L16 602",
                    "none",
                    colors["light"],
                    1.1,
                    opacity=0.81,
                ),
                path(
                    "M459 0H480V650L465 643L460 610L466 575L460 532L468 489L461 443L469 409L462 370L468 328L461 277L468 233L461 191L468 147L461 102L466 59Z",
                    colors["stone"],
                    colors["deep"],
                    0.65,
                ),
                path(
                    "M460 59L477 65M463 162L480 153M465 283L480 289M464 400L480 393M465 516L480 521M463 607L480 610",
                    "none",
                    colors["light"],
                    1.2,
                    opacity=0.73,
                ),
            ]
        )
    elif theme == "snow":
        parts.extend(
            [
                path(
                    "M0 62Q12 57 21 64V113Q7 108 0 114Z M0 144Q11 138 21 147V169Q12 164 0 170Z M0 226Q12 217 21 228V253Q8 248 0 256Z M0 320Q13 317 21 328V349Q9 343 0 349Z M0 421Q10 414 21 423V449Q9 444 0 452Z M0 535Q12 524 21 538V561Q8 557 0 564Z M0 610Q13 602 21 616V644H0Z",
                    colors["light"],
                    colors["shade"],
                    0.45,
                ),
                path("M459 0H480V96L472 102L459 90Z", colors["mist"]),
                path("M459 96H480V644H459Z", colors["deep"], opacity=0.7),
                path(
                    "M459 138Q470 133 480 136V165Q471 158 459 164Z M459 216Q470 210 480 213V242Q472 235 459 243Z M459 299Q470 291 480 295V323Q470 317 459 325Z M459 387Q469 380 480 383V408Q468 402 459 411Z M459 515Q470 507 480 513V539Q468 531 459 541Z M459 588Q470 582 480 586V614Q469 604 459 616Z",
                    colors["light"],
                    colors["shade"],
                    0.45,
                ),
            ]
        )
    else:
        parts.extend(
            [
                path("M459 0H480V116H459Z", "url(#sky)"),
                path("M459 96H480V657L466 649L459 644Z", "url(#ground)"),
            ]
        )
    return parts


def forest_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V220H0Z", "url(#sky)"),
    ]
    parts.extend(
        [
            path(
                "M0 83C45 47 83 66 128 44C179 34 204 59 249 46C294 28 336 58 381 45C420 39 455 65 480 70V191H0Z",
                colors["mist"],
            ),
            path(
                "M0 133Q59 92 105 119Q156 68 199 103Q250 78 285 107Q339 76 383 112Q426 96 480 135V216H0Z",
                colors["shade"],
                opacity=0.6,
            ),
        ]
    )
    for x, top, foot, width in [
        (31, 39, 181, 10),
        (74, 3, 188, 13),
        (129, 18, 171, 8),
        (183, 4, 158, 8),
        (315, 0, 162, 7),
        (363, 16, 183, 9),
        (425, 1, 203, 15),
        (464, 32, 183, 11),
    ]:
        parts.append(
            path(
                f"M{x - width / 2} {foot}L{x - width / 3} {top}L{x + width / 3} {top - 4}L{x + width / 2} {foot}Q{x} {foot - 6} {x - width / 2} {foot}Z",
                colors["deep"],
                opacity=0.32,
            )
        )
        parts.append(
            path(
                f"M{x} {top + 35}L{x - 17} {top + 19}M{x + 1} {top + 67}L{x + 19} {top + 43}",
                "none",
                colors["deep"],
                2,
                opacity=0.26,
            )
        )
    for x, y, scale, turn in [
        (35, 47, 0.85, -11),
        (93, 39, 0.7, 8),
        (156, 44, 0.69, -6),
        (323, 36, 0.62, 9),
        (393, 31, 0.94, -7),
        (461, 64, 0.74, 15),
        (43, 105, 0.58, 2),
        (129, 89, 0.61, -8),
        (358, 92, 0.55, 7),
        (436, 115, 0.71, -4),
    ]:
        parts.append(oak_cluster(x, y, scale, colors, turn, True))
    parts.extend(
        [
            path(
                "M-10 160C36 125 68 164 113 132C150 109 173 137 218 125C271 96 301 136 343 124C393 143 437 123 492 164L500 800H-20Z",
                "url(#ground)",
            ),
            path(
                "M270 119C252 172 198 213 193 272C189 337 243 395 247 453C253 516 217 564 218 613L229 652L266 657C252 603 276 552 275 509C274 431 220 386 217 319C214 249 278 188 298 128Z",
                colors["earth"],
                opacity=0.73,
            ),
            path(
                "M271 137C247 192 214 222 208 269C204 331 254 390 259 447C266 513 238 565 236 615",
                "none",
                colors["light"],
                2.6,
                opacity=0.38,
            ),
            path(
                "M0 198C52 168 98 181 117 217C94 245 38 244 0 236Z M350 224C386 195 442 214 480 203V295C424 311 382 278 350 224Z",
                colors["shade"],
                opacity=0.28,
            ),
            path(
                "M6 352C42 317 108 318 139 363C108 402 52 379 5 405Z M326 398C374 368 433 380 480 359V471C420 488 355 455 326 398Z",
                colors["shade"],
                opacity=0.24,
            ),
            path(
                "M22 548C61 507 127 520 155 564C138 603 84 628 30 605Z M343 557C387 524 448 534 480 528V623C432 650 381 613 343 557Z",
                colors["shade"],
                opacity=0.29,
            ),
            path(
                "M127 128C150 122 166 125 180 135L321 362L274 348Z",
                colors["light"],
                opacity=0.18,
            ),
            path("M191 126L218 124L353 320L335 309Z", colors["light"], opacity=0.12),
            path(
                "M461 -20Q437 43 452 111Q464 173 448 237Q429 315 448 375Q460 440 444 513Q431 559 417 589L384 616Q405 616 433 602L447 583Q450 609 466 622L480 627V-20Z",
                "url(#bark)",
                colors["bark_dark"],
                1.1,
            ),
            path(
                "M448 52Q437 92 452 120Q470 166 455 205Q439 243 442 278M450 327Q439 363 450 393Q459 435 447 479M445 517Q433 554 414 584L398 598",
                "none",
                colors["bark_dark"],
                1.55,
                opacity=0.68,
            ),
            path(
                "M458 43Q446 91 460 129Q470 157 461 192M448 259Q441 306 450 338M456 381Q465 421 455 460M449 500Q435 558 424 580L408 599M461 563Q460 595 472 609",
                "none",
                colors["bark_light"],
                1.8,
                opacity=0.72,
            ),
            path(
                "M443 146Q432 126 404 121L394 111Q417 113 442 130L452 145Z M450 270Q427 248 402 239L385 222Q416 229 439 250L453 255Z M448 407Q430 386 412 388L400 377Q423 379 451 397Z",
                colors["bark"],
                colors["bark_dark"],
                0.7,
            ),
            path(
                "M438 567Q410 594 382 596L358 612Q379 617 403 605L421 603L449 580Z M454 567Q452 592 480 607V622Q461 616 450 598Z",
                colors["bark"],
                colors["bark_dark"],
                0.7,
            ),
            path(
                "M366 611Q389 607 403 599Q422 596 436 579M458 584Q466 602 476 609",
                "none",
                colors["bark_light"],
                1.4,
                opacity=0.68,
            ),
        ]
    )
    for x, y, scale, turn in [
        (-17, 103, 1.18, -16),
        (477, 81, 1.17, 13),
        (445, 173, 0.54, -18),
        (449, 293, 0.45, 17),
        (450, 433, 0.43, -3),
    ]:
        parts.append(oak_cluster(x, y, scale, colors, turn))
    for x, y, width, height, turn in [
        (73, 287, 168, 62, -13),
        (368, 339, 177, 70, 12),
        (105, 457, 160, 66, 9),
        (353, 525, 164, 62, -13),
        (112, 628, 162, 46, -7),
        (319, 193, 123, 39, 8),
        (138, 173, 111, 32, -15),
    ]:
        parts.append(grass_island(x, y, width, height, colors, turn))
    for x, y, scale, turn in [
        (96, 218, 1.65, -12),
        (362, 263, 1.6, 24),
        (104, 386, 1.7, 7),
        (367, 438, 1.7, -15),
        (120, 556, 1.55, 21),
        (353, 600, 1.25, -22),
        (238, 317, 0.65, 19),
        (260, 528, 0.67, -21),
    ]:
        parts.append(leaf_shadow(x, y, scale, colors, turn))
    for x, y, scale, turn in [
        (51, 191, 0.7, -16),
        (92, 238, 0.6, 9),
        (384, 237, 0.8, -13),
        (424, 298, 0.75, 15),
        (57, 356, 0.8, -10),
        (115, 392, 0.63, 12),
        (338, 429, 0.7, -18),
        (426, 469, 0.8, 7),
        (63, 548, 0.78, 14),
        (129, 575, 0.58, -10),
        (339, 587, 0.66, 9),
        (401, 615, 0.73, -9),
        (151, 294, 0.38, 16),
        (302, 319, 0.38, -6),
        (162, 477, 0.38, -17),
        (309, 512, 0.42, 8),
    ]:
        parts.append(turf(x, y, scale, colors, turn))
    for x, y, size in [
        (91, 281, 0.46),
        (352, 342, 0.42),
        (105, 480, 0.52),
        (382, 541, 0.56),
        (171, 604, 0.4),
    ]:
        parts.append(pebble_patch(x, y, size, colors, 0.49))
    for index, (x, y) in enumerate(
        [
            (44, 283),
            (403, 342),
            (81, 421),
            (337, 484),
            (55, 593),
            (366, 619),
            (255, 220),
            (271, 568),
        ]
    ):
        parts.append(leaf_scatter(x, y, 0.63, colors, index * 29))
    for x, y, scale, turn, opacity in [
        (31, 223, 0.64, -18, 0.94),
        (117, 254, 0.43, 14, 0.78),
        (414, 201, 0.75, -12, 0.95),
        (367, 290, 0.5, 11, 0.88),
        (37, 387, 0.73, -19, 0.98),
        (121, 420, 0.48, 15, 0.81),
        (419, 475, 0.66, 10, 0.92),
        (332, 472, 0.47, -14, 0.85),
        (49, 579, 0.83, -16, 1),
        (135, 614, 0.47, 16, 0.83),
        (407, 600, 0.89, 17, 1),
        (367, 622, 0.67, -19, 0.92),
        (155, 314, 0.30, 12, 0.6),
        (300, 356, 0.32, -14, 0.62),
        (308, 583, 0.28, 12, 0.59),
    ]:
        parts.append(fern(x, y, scale, colors, turn, opacity))
    for x, y, size, angle in [
        (68, 211, 0.35, -17),
        (61, 237, 0.38, 13),
        (399, 235, 0.46, 11),
        (30, 414, 0.4, -16),
        (455, 498, 0.41, 12),
        (72, 598, 0.45, -15),
        (393, 628, 0.4, 16),
    ]:
        parts.append(
            leaf_fan(
                x, y, size, angle, colors["deep"], colors["shade"], colors["ground"]
            )
        )
    for x, y, scale in [(412, 617, 0.6), (378, 604, 0.44), (55, 562, 0.35)]:
        parts.append(
            group(
                [
                    path(
                        "M-8 0Q-6 -10 2 -9Q10 -8 12 0Z",
                        colors["bark_light"],
                        colors["bark_dark"],
                        0.6,
                    ),
                    path("M0 0L0 7L4 7L4 0", colors["earth"], colors["bark_dark"], 0.5),
                    path("M-3 -6Q2 -8 6 -5", "none", colors["light"], 0.8),
                ],
                f"translate({x} {y}) scale({scale})",
            )
        )
    parts.extend(
        [
            path(
                "M28 263Q55 258 77 269M320 305Q347 291 366 300M46 443Q81 431 110 447M354 503Q385 490 423 504M120 635Q143 626 165 633",
                "none",
                colors["light"],
                1.5,
                opacity=0.54,
            ),
            path(
                "M31 270L45 274M84 327L93 325M341 349L351 346M399 416L413 414M58 502L72 505M317 578L328 574",
                "none",
                colors["deep"],
                0.8,
                opacity=0.22,
            ),
        ]
    )
    return parts


def canyon_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V181H0Z", "url(#sky)"),
    ]
    parts.extend(
        [
            path(
                "M0 119L24 111L28 72L80 64L84 36L147 37L158 80L187 90L192 57L244 50L254 94L281 106L286 68L347 67L354 99L377 102L385 47L439 53L444 96L480 113V214H0Z",
                colors["mist"],
            ),
            path(
                "M0 137L41 137L48 108L101 99L109 128L139 132L146 97L203 106L207 144L276 141L281 107L323 105L331 132L370 138L374 103L439 104L447 145L480 151V231H0Z",
                colors["shade"],
                opacity=0.69,
            ),
            path(
                "M49 78L73 73L83 43L141 45M196 68L239 61L249 100M391 55L434 61L438 99",
                "none",
                colors["light"],
                2,
                opacity=0.61,
            ),
            path(
                "M-10 186C43 155 83 191 134 172C187 151 222 184 267 169C312 143 349 175 392 169C443 182 462 164 490 201V800H-10Z",
                "url(#ground)",
            ),
            path(
                "M39 212L112 185L196 203L227 228L198 259L120 261L85 281L27 268Z",
                colors["light"],
                opacity=0.36,
            ),
            path(
                "M255 220L300 187L381 195L429 228L405 267L333 279L278 261Z",
                colors["shade"],
                opacity=0.21,
            ),
            path(
                "M52 338L92 303L168 311L214 346L197 401L133 422L72 400L26 368Z",
                colors["shade"],
                opacity=0.22,
            ),
            path(
                "M227 359L296 331L360 347L412 385L399 435L339 447L284 429L230 398Z",
                colors["light"],
                opacity=0.28,
            ),
            path(
                "M41 516L89 478L153 492L192 537L178 580L113 589L52 566L22 533Z",
                colors["light"],
                opacity=0.3,
            ),
            path(
                "M274 518L324 489L389 497L432 544L413 598L351 616L294 588L261 545Z",
                colors["shade"],
                opacity=0.19,
            ),
            path(
                "M187 652L198 616L229 598L257 596L277 622L301 651Z",
                colors["earth"],
                opacity=0.68,
            ),
            path(
                "M480 0L459 0L453 69L431 77L437 112L414 131L427 177L409 201L429 250L413 269L431 311L422 348L438 384L431 426L451 470L441 524L458 570L452 617L480 642Z",
                "url(#rock)",
                colors["deep"],
                1.1,
            ),
            path(
                "M455 91L468 93L480 85M433 151L454 161L480 156M427 217L449 233L480 225M434 282L449 299L480 283M440 366L459 378L480 372M449 453L465 466L480 458M456 532L469 550L480 542",
                "none",
                colors["light"],
                2.2,
                opacity=0.73,
            ),
            path(
                "M446 91L442 132L454 147M439 230L446 276L457 290M451 380L447 413L459 435M463 465L457 490L465 518",
                "none",
                colors["deep"],
                1.05,
                opacity=0.47,
            ),
            path(
                "M0 171L19 155L47 181L53 217L37 246L27 293L0 310Z M0 383L34 360L53 391L42 427L25 443L0 455Z M0 536L35 514L56 543L47 574L21 599L0 618Z",
                colors["stone"],
                colors["shade"],
                1.1,
                opacity=0.71,
            ),
            path(
                "M2 189L25 177L40 189M2 218L31 207L43 216M3 386L27 375L43 391M2 545L31 531L47 546M2 569L33 559L44 568",
                "none",
                colors["light"],
                1.6,
                opacity=0.74,
            ),
        ]
    )
    for x, y, width, depth, turn, opacity in [
        (279, 186, 109, 25, -7, 0.44),
        (214, 255, 113, 26, 11, 0.58),
        (232, 333, 89, 28, -14, 0.57),
        (197, 413, 125, 32, 7, 0.55),
        (264, 497, 121, 36, -10, 0.59),
        (249, 587, 137, 40, 3, 0.66),
        (102, 285, 113, 21, -10, 0.33),
        (369, 314, 86, 27, 13, 0.38),
        (103, 454, 96, 26, 7, 0.35),
        (355, 564, 117, 26, -9, 0.35),
    ]:
        parts.append(sandstone_slab(x, y, width, depth, colors, turn, opacity))
    parts.extend(
        [
            path(
                "M84 225L109 238L146 236L159 250M117 239L111 255L121 269M288 292L303 307L333 303L344 319M306 307L298 323L310 339M86 376L100 387L128 386M100 387L93 401L108 411M337 455L356 471L383 466L394 483M356 471L347 487M111 543L136 549L156 537M136 550L142 568L136 580M330 610L346 619L373 615",
                "none",
                colors["deep"],
                0.8,
                opacity=0.37,
            ),
            path(
                "M85 222L111 235L145 233M289 289L305 304L332 300M87 373L101 384L128 383M338 452L357 468L383 463M112 540L136 546L154 534",
                "none",
                colors["light"],
                0.9,
                opacity=0.57,
            ),
            path(
                "M84 86L106 83M91 93L136 88M286 78L324 77M293 89L338 87M390 73L430 80M32 143L83 139M162 115L185 119M292 154L321 151M402 130L430 133",
                "none",
                colors["light"],
                1.1,
                opacity=0.47,
            ),
            path(
                "M102 65L106 107L96 117M300 79L294 124L305 137M411 63L406 104L417 115",
                "none",
                colors["deep"],
                0.7,
                opacity=0.22,
            ),
        ]
    )
    for d in [
        "M36 283C94 253 151 276 193 256",
        "M39 322C87 296 139 319 166 303",
        "M22 432C75 409 138 432 181 414",
        "M50 467C110 447 140 465 185 451",
        "M348 281C389 265 420 285 453 279",
        "M347 427C379 404 422 430 453 416",
        "M331 576C367 556 407 580 451 566",
    ]:
        parts.append(path(d, "none", colors["light"], 1.1, opacity=0.66))
    for x, y, size in [
        (90, 230, 0.55),
        (161, 327, 0.6),
        (85, 404, 0.62),
        (365, 347, 0.6),
        (342, 489, 0.69),
        (120, 543, 0.59),
        (174, 607, 0.49),
        (376, 603, 0.57),
    ]:
        parts.append(pebble_patch(x, y, size, colors, 0.68))
    for x, y, turn in [
        (84, 319, 8),
        (355, 241, -14),
        (103, 468, -11),
        (375, 527, 12),
        (157, 576, 3),
    ]:
        parts.append(
            group(
                [
                    path(
                        "M-18 -3L-5 2L4 -4L18 1M-4 2L-2 10L8 14M4 -4L7 -10",
                        "none",
                        colors["deep"],
                        0.7,
                        opacity=0.46,
                    ),
                    path(
                        "M-17 -1L-6 4L-3 10",
                        "none",
                        colors["light"],
                        0.65,
                        opacity=0.62,
                    ),
                ],
                f"translate({x} {y}) rotate({turn})",
            )
        )
    return parts


def snow_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V196H0Z", "url(#sky)"),
    ]
    parts.extend(
        [
            path(
                "M0 122L51 77L73 84L131 28L187 98L219 79L263 104L321 32L364 72L393 49L446 105L480 112V215H0Z",
                colors["mist"],
            ),
            path(
                "M131 28Q136 68 157 94Q169 115 193 125L146 142L119 104L102 82Z M321 32Q328 56 344 68Q356 84 372 88L364 130L317 124L301 86Z M393 49Q401 73 420 84L451 119L422 134L397 99L381 87Z",
                colors["deep"],
                opacity=0.25,
            ),
            path(
                "M77 83Q104 59 130 29L140 46L144 62L155 70L174 86L155 78L145 87L136 72L124 81L114 74L104 86L94 83Z M281 83Q304 59 321 33L330 50L343 55L354 70L338 63L329 73L320 60L309 70L301 64Z M371 75L393 50L400 64L413 69L426 86L409 78L400 87L393 75L383 82Z",
                colors["light"],
                opacity=0.96,
            ),
            path(
                "M109 79Q102 106 91 119L63 135M127 84Q128 110 142 131M329 77Q333 92 349 105M395 85Q394 105 409 120",
                "none",
                colors["light"],
                1.35,
                opacity=0.5,
            ),
            path(
                "M148 76L153 99L166 109M340 75L343 94L358 109M405 77L413 104L428 117",
                "none",
                colors["deep"],
                0.75,
                opacity=0.27,
            ),
            path(
                "M0 144Q62 113 123 143Q182 110 239 145Q291 124 339 153Q397 123 480 149V228H0Z",
                colors["shade"],
                opacity=0.46,
            ),
        ]
    )
    for x, foot, height, opacity in [
        (22, 175, 90, 0.36),
        (74, 158, 103, 0.34),
        (124, 179, 82, 0.24),
        (373, 173, 119, 0.37),
        (422, 185, 91, 0.43),
        (464, 162, 119, 0.42),
    ]:
        parts.append(pine(x, foot, height, colors, True, opacity))
    parts.extend(
        [
            path(
                "M-12 192C44 173 78 184 115 164C168 146 207 178 241 157C282 141 315 169 358 162C405 177 444 158 492 184V800H-12Z",
                "url(#ground)",
            ),
            path(
                "M0 254C71 208 112 252 182 217C255 183 330 226 480 213V248C379 280 314 242 263 275C197 308 123 267 59 306L0 315Z",
                colors["shade"],
                opacity=0.27,
            ),
            path(
                "M0 386C66 354 128 389 182 354C243 316 329 371 480 330V374C385 407 325 386 264 417C194 449 129 406 69 441L0 449Z",
                colors["shade"],
                opacity=0.19,
            ),
            path(
                "M0 529C66 490 121 533 198 494C272 454 337 500 480 478V520C380 551 319 532 256 564C171 604 112 555 45 600L0 604Z",
                colors["shade"],
                opacity=0.24,
            ),
            path(
                "M0 210Q49 191 89 209Q130 193 165 215Q115 243 89 237Q61 256 0 244Z M299 282Q358 244 404 273Q445 253 480 279V313Q433 304 399 319Q343 313 299 282Z",
                colors["light"],
                opacity=0.85,
            ),
            path(
                "M0 441Q44 420 89 437Q133 419 178 445Q123 472 93 466Q53 484 0 471Z M297 546Q354 517 396 537Q440 516 480 541V571Q429 563 392 575Q337 566 297 546Z",
                colors["light"],
                opacity=0.84,
            ),
            path(
                "M205 176C222 247 176 302 193 361C211 424 233 462 224 511C207 560 243 605 238 657L263 656C257 600 235 564 240 514C250 449 213 401 207 354C201 303 245 248 229 174Z",
                colors["earth"],
                opacity=0.24,
            ),
            path(
                "M199 216Q225 236 217 262M182 338Q212 347 218 369M211 471Q240 483 238 508M211 581Q241 600 246 625",
                "none",
                colors["light"],
                2.5,
                opacity=0.68,
            ),
            path(
                "M0 343Q32 322 54 339L68 368Q45 385 0 374Z M362 409Q381 385 416 397L436 424Q409 442 374 435Z",
                colors["stone"],
                colors["shade"],
                0.8,
                opacity=0.7,
            ),
            path(
                "M0 342Q31 320 54 338L58 350Q24 345 0 359Z M362 408Q385 384 416 398L427 411Q391 404 365 422Z",
                colors["light"],
                colors["shade"],
                0.5,
            ),
        ]
    )
    parts.append(pine(475, 414, 319, colors, True, 0.83))
    parts.append(pine(-12, 313, 226, colors, True, 0.6))
    parts.append(pine(489, 627, 189, colors, True, 0.79))
    parts.extend(
        [
            path(
                "M34 293Q45 264 44 247Q49 270 44 291L55 315L46 310L38 299L23 305L20 301Z M427 589Q416 569 420 548Q424 558 423 568L438 559L440 563L424 574L432 589Z",
                colors["bark"],
                colors["bark_dark"],
                0.7,
                opacity=0.73,
            ),
            path(
                "M34 292L38 296L47 307M419 571L425 569L437 561",
                "none",
                colors["light"],
                1.5,
                opacity=0.91,
            ),
            path(
                "M75 266Q96 258 119 269Q130 267 141 271M297 329Q321 320 346 330Q354 327 365 333M74 495Q95 486 121 497M303 579Q328 569 352 582",
                "none",
                colors["shade"],
                1.15,
                opacity=0.56,
            ),
            path(
                "M75 264Q99 256 117 266M299 327Q320 318 345 328M76 493Q96 484 119 494M305 577Q330 567 351 580",
                "none",
                "#ffffff",
                1.4,
                opacity=0.84,
            ),
        ]
    )
    for x, y, size in [
        (122, 270, 0.4),
        (317, 345, 0.52),
        (122, 499, 0.48),
        (336, 585, 0.5),
        (172, 627, 0.4),
    ]:
        parts.append(pebble_patch(x, y, size, colors, 0.52))
    for x, y, turn in [
        (222, 271, -8),
        (208, 303, -13),
        (198, 335, 4),
        (208, 395, 16),
        (225, 429, 13),
        (237, 538, -8),
        (231, 571, 3),
        (242, 609, 13),
    ]:
        parts.append(
            group(
                [
                    element(
                        "ellipse",
                        cx=-4,
                        cy=0,
                        rx=2.2,
                        ry=4.2,
                        fill=colors["shade"],
                        opacity=0.42,
                    ),
                    element(
                        "ellipse",
                        cx=6,
                        cy=9,
                        rx=2.2,
                        ry=4.2,
                        fill=colors["shade"],
                        opacity=0.35,
                    ),
                    path("M-5 -4L-3 -4M5 5L7 5", "none", colors["light"], 0.6),
                ],
                f"translate({x} {y}) rotate({turn})",
            )
        )
    for d in [
        "M68 186Q104 177 132 185",
        "M310 224Q356 213 378 224",
        "M59 294Q79 286 106 292",
        "M291 459Q320 445 349 454",
        "M79 557Q111 545 143 554",
        "M331 631Q364 623 393 630",
    ]:
        parts.append(path(d, "none", "#ffffff", 1.0, opacity=0.57))
    return parts


def bamboo_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V220H0Z", "url(#sky)"),
        path(
            "M0 109Q65 85 126 111Q199 78 258 105Q332 82 480 108V231H0Z", colors["mist"]
        ),
    ]
    for x, foot, height, width, lean in [
        (29, 192, 185, 5, 13),
        (72, 184, 172, 5, -10),
        (116, 177, 175, 4, 18),
        (158, 171, 168, 4, -6),
        (318, 183, 181, 5, 8),
        (367, 199, 179, 5, -14),
        (409, 190, 189, 6, 13),
        (455, 203, 191, 6, -11),
    ]:
        parts.append(bamboo_culm(x, foot, height, width, lean, colors, 0.34))
    parts.extend(
        [
            path(
                "M0 185Q53 157 119 180Q186 152 245 176Q317 145 372 178Q436 158 480 186V800H0Z",
                "url(#ground)",
            ),
            path(
                "M200 650L187 602Q179 557 206 520L277 428Q299 394 278 358L215 270Q198 241 228 195L261 189Q227 242 249 268L306 353Q329 400 301 443L231 532Q209 565 218 607L237 652Z",
                colors["earth"],
                opacity=0.69,
            ),
            path(
                "M205 625Q186 577 221 531L290 434Q313 398 292 363M229 249Q230 222 244 205",
                "none",
                colors["light"],
                2.6,
                opacity=0.4,
            ),
            path(
                "M131 165L150 165L394 464L370 459Z M176 161L187 166L396 380L385 375Z",
                colors["light"],
                opacity=0.22,
            ),
        ]
    )
    for x, y, width, height, turn in [
        (92, 239, 151, 55, -13),
        (357, 282, 178, 60, 16),
        (100, 403, 179, 67, 10),
        (357, 486, 147, 70, -16),
        (117, 571, 162, 62, 16),
        (354, 621, 176, 47, -8),
        (162, 333, 100, 36, 8),
    ]:
        parts.append(grass_island(x, y, width, height, colors, turn))
    for x, foot, height, width, lean, opacity in [
        (42, 617, 644, 13, -40, 0.86),
        (15, 404, 425, 10, 32, 0.77),
        (78, 305, 333, 8, -54, 0.72),
        (464, 626, 657, 15, -8, 0.88),
        (442, 383, 397, 11, 26, 0.76),
        (485, 509, 529, 10, -12, 0.73),
    ]:
        parts.append(bamboo_culm(x, foot, height, width, lean, colors, opacity))
    for x, y, scale, turn in [
        (101, 219, 1.5, 42),
        (367, 359, 1.75, -14),
        (82, 485, 1.67, 32),
        (360, 579, 1.75, -21),
    ]:
        parts.append(
            group(
                [bamboo_spray(0, 0, scale, turn, colors)], f"translate({x} {y})", 0.075
            )
        )
    for x, y, size, turn in [
        (70, 263, 0.56, -18),
        (140, 336, 0.44, 11),
        (397, 320, 0.73, -9),
        (91, 461, 0.63, 17),
        (376, 506, 0.59, -16),
        (95, 609, 0.81, -13),
        (361, 637, 0.73, 11),
    ]:
        parts.append(fern(x, y, size, colors, turn, 0.83))
    for x, y, size in [
        (176, 254, 0.45),
        (335, 408, 0.51),
        (166, 517, 0.45),
        (287, 611, 0.57),
    ]:
        parts.append(pebble_patch(x, y, size, colors, 0.62))
    parts.extend(
        [
            path(
                "M69 355Q94 340 117 350M341 229Q365 218 390 228M60 523Q88 510 115 522M322 547Q348 537 373 546",
                "none",
                colors["light"],
                1.4,
                opacity=0.46,
            ),
            path(
                "M112 616L122 613M327 324L339 329M76 315L89 312",
                "none",
                colors["deep"],
                0.7,
                opacity=0.23,
            ),
        ]
    )
    return parts


def meadow_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V217H0Z", "url(#sky)"),
        path(
            "M31 65Q28 48 47 45Q59 27 78 40Q102 30 111 51Q129 51 133 65Q89 75 31 65Z M258 43Q273 28 286 34Q298 15 317 30Q337 22 349 41Q369 39 373 54Q303 65 258 43Z",
            colors["light"],
            opacity=0.88,
        ),
        path(
            "M30 64Q74 70 119 64M278 46Q320 55 358 48",
            "none",
            colors["mist"],
            1.1,
            opacity=0.41,
        ),
        path(
            "M0 143C67 107 96 135 155 118C212 89 252 138 317 115C380 82 421 123 480 106V225H0Z",
            colors["mist"],
        ),
        path(
            "M0 163Q59 133 116 154Q184 121 234 150Q301 124 367 155Q424 125 480 159V225H0Z",
            colors["shade"],
            opacity=0.52,
        ),
        path("M340 161L347 91L364 87L373 161Z", colors["earth"], colors["deep"], 0.75),
        path("M343 94L356 78L369 93Z", colors["bark_dark"], colors["deep"], 0.7),
        path("M352 119L358 117L360 158H352Z", colors["bark"], colors["deep"], 0.5),
        path(
            "M355 102L327 69L332 65L360 97L383 66L389 70L364 103L393 131L388 137L360 109L335 139L329 134Z",
            colors["light"],
            colors["bark_dark"],
            0.7,
        ),
        path(
            "M337 79L340 75M348 90L351 86M373 83L378 87M377 119L382 115M342 124L347 128",
            "none",
            colors["stone"],
            1.0,
        ),
        path("M41 174V143L67 129L92 143V173Z", colors["earth"], colors["shade"], 0.65),
        path(
            "M36 143L67 122L98 143L91 150L67 133L43 150Z",
            colors["bark_dark"],
            colors["deep"],
            0.6,
        ),
        path(
            "M57 153H72V175H57Z M78 150H85V158H78Z",
            colors["stone"],
            colors["deep"],
            0.55,
        ),
        path(
            "M0 204C64 177 121 198 164 181C215 169 267 196 313 181C364 165 416 188 480 179V800H0Z",
            "url(#ground)",
        ),
        path(
            "M216 653Q231 604 210 562L175 486Q153 444 177 400L254 286Q281 246 290 202L323 196Q303 255 279 297L203 412Q188 445 204 481L242 555Q265 605 253 656Z",
            colors["earth"],
            opacity=0.62,
        ),
        path(
            "M181 455Q126 443 83 418L58 421Q114 464 180 479Z",
            colors["earth"],
            opacity=0.48,
        ),
        path(
            "M241 624Q251 595 229 553M184 433Q191 410 203 396M275 286L305 220",
            "none",
            colors["light"],
            2.4,
            opacity=0.44,
        ),
    ]
    for x, y, width, height, turn in [
        (78, 255, 193, 59, -10),
        (364, 264, 197, 70, 10),
        (104, 384, 172, 59, 16),
        (349, 417, 205, 74, -16),
        (87, 575, 186, 83, -12),
        (363, 595, 176, 63, 15),
        (143, 214, 126, 34, 8),
    ]:
        parts.append(grass_island(x, y, width, height, colors, turn))
    for x, y, size, hue, turn in [
        (37, 248, 0.78, "#e9d480", -13),
        (411, 252, 0.93, "#dfb4b0", 10),
        (76, 364, 0.69, "#f0dc96", 17),
        (405, 432, 0.91, "#d8bec1", -11),
        (55, 592, 1.12, "#e9ca84", -14),
        (409, 612, 1.08, "#e5b9b0", 11),
        (119, 538, 0.62, "#ede2b2", 15),
    ]:
        parts.append(flower_bed(x, y, size, colors, hue, turn))
    for x, y, scale, turn in [
        (93, 287, 0.7, 10),
        (353, 337, 0.75, -11),
        (72, 453, 0.74, -13),
        (311, 550, 0.7, 12),
        (151, 620, 0.64, -15),
        (385, 527, 0.75, 17),
    ]:
        parts.append(turf(x, y, scale, colors, turn))
    for x, y, size in [(118, 312, 0.55), (335, 478, 0.65), (165, 593, 0.46)]:
        parts.append(pebble_patch(x, y, size, colors, 0.48))
    parts.extend(
        [
            path(
                "M55 202Q88 194 117 204M312 222Q356 207 389 221M46 328Q74 316 110 324M297 390Q336 371 367 387M55 495Q104 478 139 494M316 572Q344 557 375 568",
                "none",
                colors["light"],
                1.5,
                opacity=0.54,
            ),
            path(
                "M63 528L80 525M337 310L354 313M117 409L129 405M373 630L387 628",
                "none",
                colors["shade"],
                1.1,
                opacity=0.63,
            ),
        ]
    )
    return parts


def ruins_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V203H0Z", "url(#sky)"),
        path(
            "M0 90Q37 54 75 73Q107 44 148 70Q186 51 219 81Q266 48 303 71Q355 43 394 74Q435 55 480 89V204H0Z",
            colors["mist"],
        ),
        path(
            "M37 157L42 70L68 63L86 74L90 159Z M394 169L400 52L425 47L447 61L452 166Z",
            colors["stone"],
            colors["shade"],
            0.8,
        ),
        path(
            "M41 71L42 59L70 53L91 68L86 79L66 70Z M398 53L406 39L431 40L452 53L447 66L425 56Z",
            colors["light"],
            colors["shade"],
            0.7,
        ),
        path(
            "M154 173L156 94Q158 39 197 19Q239 2 280 18Q324 40 326 90L330 174L305 172L301 93Q300 54 275 40Q239 22 209 40Q184 56 183 94L184 174Z",
            colors["stone"],
            colors["deep"],
            1.1,
        ),
        path(
            "M158 95Q161 44 199 26Q239 9 280 24Q316 43 323 93",
            "none",
            colors["light"],
            3.6,
            opacity=0.75,
        ),
        path(
            "M156 101L183 101M164 70L188 78M184 40L200 57M215 20L221 41M256 15L253 36M291 29L279 47M314 59L294 72M325 95L301 95",
            "none",
            colors["deep"],
            0.95,
            opacity=0.41,
        ),
        path(
            "M170 112L164 128L177 141M313 119L306 132L316 147",
            "none",
            colors["deep"],
            0.75,
            opacity=0.45,
        ),
        path(
            "M0 192Q43 175 104 187Q164 176 217 190Q284 167 347 184Q416 175 480 190V800H0Z",
            "url(#ground)",
        ),
        path(
            "M157 199L179 176L300 178L330 204L319 217L174 220Z",
            colors["stone"],
            colors["shade"],
            0.8,
        ),
        path(
            "M174 206L187 191L294 192L312 205L305 211L180 214Z",
            colors["light"],
            opacity=0.71,
        ),
        path(
            "M50 233L60 217L83 221L87 348L73 362L47 354Z M425 285L445 277L460 291L459 436L442 450L420 436Z",
            colors["stone"],
            colors["shade"],
            0.65,
            opacity=0.76,
        ),
        path(
            "M51 244L86 250M48 291L87 296M49 336L85 341M425 308L459 318M422 355L459 365M421 402L460 411",
            "none",
            colors["deep"],
            0.75,
            opacity=0.3,
        ),
        path(
            "M58 239L62 321M433 301L435 399", "none", colors["light"], 1.7, opacity=0.73
        ),
    ]
    for x, y, width, height, turn, moss, opacity in [
        (219, 267, 126, 57, -7, True, 0.7),
        (319, 279, 103, 48, 8, False, 0.56),
        (127, 305, 91, 46, -9, True, 0.61),
        (206, 361, 125, 64, 6, True, 0.68),
        (308, 379, 114, 55, -8, True, 0.61),
        (130, 443, 103, 51, -14, True, 0.59),
        (231, 462, 123, 58, 7, False, 0.64),
        (333, 467, 111, 51, -10, True, 0.6),
        (195, 556, 131, 60, -8, True, 0.69),
        (308, 566, 124, 59, 8, True, 0.64),
        (221, 639, 129, 49, 1, False, 0.72),
        (94, 576, 85, 44, -12, True, 0.5),
    ]:
        parts.append(paving_block(x, y, width, height, colors, turn, moss, opacity))
    for x, y, width, height, turn in [
        (76, 204, 149, 48, -12),
        (395, 242, 151, 54, 11),
        (96, 398, 149, 42, -8),
        (380, 538, 136, 48, 16),
        (74, 625, 112, 43, -12),
    ]:
        parts.append(grass_island(x, y, width, height, colors, turn))
    for x, y, size, turn in [
        (57, 269, 0.67, -14),
        (75, 346, 0.59, 15),
        (429, 351, 0.67, -13),
        (412, 443, 0.64, 16),
        (85, 591, 0.7, -11),
        (381, 614, 0.71, 14),
        (127, 201, 0.44, -13),
        (345, 201, 0.47, 10),
    ]:
        parts.append(fern(x, y, size, colors, turn, 0.86))
    parts.extend(
        [
            path(
                "M54 220Q38 235 47 258Q65 269 56 285Q49 302 64 322M438 283Q422 306 440 324Q454 340 439 361Q427 378 445 391M177 71Q157 58 152 77Q146 91 132 96M313 70Q335 46 348 69",
                "none",
                colors["deep"],
                1.5,
                opacity=0.55,
            )
        ]
    )
    for x, y, size, angle in [
        (42, 247, 0.35, -10),
        (57, 279, 0.32, 11),
        (56, 316, 0.34, -18),
        (433, 315, 0.34, 17),
        (442, 354, 0.37, -21),
        (439, 385, 0.34, 13),
        (152, 79, 0.42, -9),
        (339, 63, 0.41, 12),
    ]:
        parts.append(
            leaf_fan(
                x, y, size, angle, colors["deep"], colors["shade"], colors["ground"]
            )
        )
    return parts


def maple_cluster(x, y, scale, colors, turn=0, distant=False):
    dark, middle, light = (
        ("#bb9b78", "#d1b28a", "#e6cd9f")
        if distant
        else ("#99694f", "#d49b66", "#edc787")
    )
    parts = [
        path(
            "M-56 2L-62 -7L-51 -12L-56 -23L-38 -24L-32 -40L-20 -33L-9 -47L1 -36L16 -43L24 -28L44 -31L46 -17L61 -14L56 -2L69 7L57 15L61 25L45 28L34 39L20 30L7 41L-5 29L-21 34L-30 22L-45 23L-50 11Z",
            dark,
            dark,
            0.65,
        ),
        path(
            "M-52 -7L-43 -18L-30 -19L-25 -30L-13 -25L-4 -37L7 -28L19 -30L25 -18L40 -22L46 -7L58 0L47 8L46 19L31 18L20 28L8 19L-6 25L-15 14L-31 18L-35 6L-49 9Z",
            middle,
        ),
        path(
            "M-31 -25L-25 -34L-15 -29L-6 -38L2 -29L18 -34L22 -23L35 -25L40 -16L18 -10L2 -15L-11 -10L-20 -20Z",
            light,
            opacity=0.74,
        ),
    ]
    for lx, ly, size, angle in [
        (-35, -6, 0.42, -19),
        (-19, -20, 0.5, 9),
        (1, -15, 0.48, -9),
        (23, -9, 0.46, 15),
        (44, 4, 0.41, -13),
        (-18, 11, 0.45, 13),
        (9, 15, 0.47, -19),
        (31, 22, 0.4, 15),
    ]:
        parts.append(
            group(
                [
                    path(
                        "M0 4L-9 8L-8 0L-17 -6L-8 -9L-8 -18L0 -14L6 -25L11 -14L20 -15L17 -5L25 0L14 6L14 14L5 9Z",
                        light if ly < 0 else middle,
                        dark,
                        0.5,
                    ),
                    path(
                        "M2 10L6 -15M6 -4L-6 -8M6 -4L17 0",
                        "none",
                        dark,
                        0.5,
                        opacity=0.46,
                    ),
                ],
                f"translate({lx} {ly}) rotate({angle}) scale({size})",
            )
        )
    return group(
        parts,
        f"translate({x} {y}) rotate({turn}) scale({scale})",
        0.72 if distant else 1,
    )


def autumn_scene(colors):
    parts = [
        path("M0 0H480V800H0Z", "url(#ground)"),
        path("M0 0H480V216H0Z", "url(#sky)"),
        path(
            "M0 111Q43 86 91 111Q151 70 204 97Q277 64 323 91Q390 70 480 113V215H0Z",
            colors["mist"],
        ),
    ]
    for x, y, scale, turn in [
        (31, 67, 0.88, -12),
        (112, 86, 0.79, 11),
        (185, 61, 0.7, -7),
        (319, 72, 0.85, 9),
        (411, 63, 0.97, -11),
        (478, 100, 0.75, 14),
    ]:
        parts.append(
            path(
                f"M{x - 4} 185Q{x - 3} 138 {x + 3} {y + 21}L{x + 10} {y + 16}Q{x + 6} 137 {x + 8} 185Z",
                colors["bark_dark"],
                opacity=0.34,
            )
        )
        parts.append(maple_cluster(x, y, scale, colors, turn, True))
    parts.extend(
        [
            path(
                "M0 186Q63 152 120 176Q187 164 243 182Q303 148 361 178Q419 152 480 191V800H0Z",
                "url(#ground)",
            ),
            path(
                "M236 655Q213 604 234 570L295 492Q319 466 291 435L219 364Q185 335 190 299L208 220L236 208L219 297Q210 321 240 349L313 422Q354 461 321 503L259 582Q243 611 271 653Z",
                colors["earth"],
                opacity=0.71,
            ),
            path(
                "M238 628Q229 601 250 573M304 476Q322 459 299 438M211 312Q207 294 213 278",
                "none",
                colors["light"],
                2.8,
                opacity=0.46,
            ),
            path(
                "M0 0H32Q49 85 32 153Q18 209 36 266Q50 326 34 386Q22 444 40 508Q51 568 36 608L63 641L35 636L18 610L0 631Z",
                "url(#bark)",
                colors["bark_dark"],
                1.0,
            ),
            path(
                "M24 94Q40 65 34 40M18 203Q8 180 20 155M29 301Q40 326 29 345M22 417Q8 446 24 473M30 540Q44 569 28 595",
                "none",
                colors["bark_light"],
                1.55,
                opacity=0.73,
            ),
            path(
                "M22 158Q60 138 89 145L102 137Q64 126 35 145Z M26 347Q53 331 77 333L91 323Q58 313 27 329Z",
                colors["bark"],
                colors["bark_dark"],
                0.7,
            ),
            path(
                "M441 332Q451 285 442 251L456 234Q463 285 454 335L472 390L456 398L437 363L421 382L390 399L408 378L430 354Z",
                "url(#bark)",
                colors["bark_dark"],
                0.8,
            ),
            path(
                "M444 284L445 322M442 352L417 376M452 352L461 383",
                "none",
                colors["bark_light"],
                1.4,
                opacity=0.73,
            ),
            path(
                "M368 444L431 471L435 489L416 494L356 462Z",
                colors["bark"],
                colors["bark_dark"],
                0.8,
            ),
            element(
                "ellipse",
                cx=425,
                cy=482,
                rx=11,
                ry=9,
                fill=colors["bark_light"],
                stroke=colors["bark_dark"],
                stroke_width=0.7,
            ),
            element(
                "ellipse",
                cx=425,
                cy=482,
                rx=5,
                ry=4,
                fill="none",
                stroke=colors["bark"],
                stroke_width=0.8,
            ),
            path(
                "M365 452L417 475M370 459L408 477",
                "none",
                colors["bark_dark"],
                0.75,
                opacity=0.56,
            ),
        ]
    )
    for x, y, scale, turn in [
        (-19, 69, 1.22, -15),
        (483, 59, 1.19, 15),
        (65, 153, 0.47, 12),
        (464, 223, 0.58, -11),
        (441, 353, 0.48, 16),
        (70, 347, 0.43, -7),
    ]:
        parts.append(maple_cluster(x, y, scale, colors, turn))
    for x, y, width, height, turn in [
        (109, 247, 148, 55, 14),
        (341, 303, 177, 56, -13),
        (92, 425, 173, 63, -14),
        (371, 527, 143, 65, 13),
        (122, 578, 163, 52, 16),
    ]:
        parts.append(grass_island(x, y, width, height, colors, turn))
    for index, (x, y, size) in enumerate(
        [
            (77, 215, 1.1),
            (146, 281, 1.2),
            (367, 259, 1.3),
            (71, 385, 1.3),
            (375, 415, 1.1),
            (126, 505, 1.1),
            (390, 577, 1.4),
            (82, 614, 1.3),
            (331, 625, 1.1),
            (243, 393, 0.6),
            (285, 574, 0.65),
        ]
    ):
        parts.append(leaf_scatter(x, y, size, colors, index * 23))
        for lx, ly, angle in [(-14, -6, -18), (1, 5, 19), (15, -3, -14)]:
            parts.append(
                group(
                    [
                        path(
                            "M0 0L-7 3L-6 -3L-11 -7L-5 -9L-2 -16L3 -12L8 -15L10 -7L15 -4L9 2L8 8L2 5Z",
                            "#c69b6e",
                            colors["deep"],
                            0.5,
                            opacity=0.78,
                        ),
                        path("M0 3L2 -11", "none", colors["light"], 0.6),
                    ],
                    f"translate({x + lx * size} {y + ly * size}) rotate({angle}) scale({size * 0.63})",
                )
            )
    for x, y, size, turn in [
        (55, 294, 0.69, -17),
        (401, 322, 0.62, 13),
        (102, 538, 0.57, -14),
        (387, 629, 0.73, 11),
    ]:
        parts.append(fern(x, y, size, colors, turn, 0.73))
    for x, y, size in [(140, 342, 0.5), (348, 478, 0.64), (162, 624, 0.46)]:
        parts.append(pebble_patch(x, y, size, colors, 0.63))
    return parts


def marsh_scene(colors):
    return natural_late_biomes.background_parts("marsh", colors, path, element, group)


def cavern_scene(colors):
    return natural_late_biomes.background_parts("cavern", colors, path, element, group)


def sanctuary_scene(colors):
    return natural_late_biomes.background_parts(
        "sanctuary", colors, path, element, group
    )


SCENES = {
    "forest": forest_scene,
    "bamboo": bamboo_scene,
    "meadow": meadow_scene,
    "ruins": ruins_scene,
    "autumn": autumn_scene,
    "canyon": canyon_scene,
    "marsh": marsh_scene,
    "cavern": cavern_scene,
    "snow": snow_scene,
    "sanctuary": sanctuary_scene,
}

FOLIAGE_KINDS = {
    "forest": ["bough_left", "bough_right", "reed_clump", "sprig"],
    "bamboo": ["reed_clump", "sprig"],
    "meadow": ["reed_clump", "sprig"],
    "ruins": ["reed_clump", "sprig"],
    "autumn": ["bough_left", "bough_right", "reed_clump", "sprig"],
    "canyon": ["reed_clump"],
    "marsh": ["reed_clump", "sprig"],
    "cavern": [],
    "snow": ["reed_clump"],
    "sanctuary": ["reed_clump", "sprig"],
}


def chapter_background(theme):
    colors = THEMES[theme]
    parts = SCENES[theme](colors)
    parts.extend(footholds(colors, theme))
    return document(480, 800, parts, defs(colors))


def chapter_foreground(theme):
    colors = THEMES[theme]
    if theme in ["marsh", "cavern", "sanctuary"]:
        parts = edge_terrain(colors, theme)
        parts.extend(
            natural_late_biomes.foreground_parts(theme, colors, path, element, group)
        )
    else:
        parts = shoreline_foreground(colors, theme)
    return document(480, 800, parts, defs(colors))


def water_surface(points):
    water_defs = """<defs>
<clipPath id="water-visible"><path d="M0 0H480V800H0Z M22 96V644H458V96Z" clip-rule="evenodd" fill-rule="evenodd"/></clipPath>
<clipPath id="river-shape"><path d="RIVER_OUTLINE"/></clipPath>
<linearGradient id="water-wash" x1="0" y1="0" x2="0.3" y2="1"><stop stop-color="#77b9b4"/><stop offset="0.5" stop-color="#599b9e"/><stop offset="0.77" stop-color="#529ba5"/><stop offset="1" stop-color="#86c2b6"/></linearGradient>
</defs>"""
    water_defs = water_defs.replace("RIVER_OUTLINE", ribbon(points))
    left, right = ribbon_edges(points, 0.5)
    inner_left, inner_right = ribbon_edges(points, 0.39)
    parts = [
        path(ribbon(points), "url(#water-wash)", "#326c77", 0.8),
        path(ribbon(points, 0.36), "#347d88", opacity=0.32),
        path(
            polyline(left + list(reversed(inner_left)), True), "#b2d6bb", opacity=0.59
        ),
        path(
            polyline(right + list(reversed(inner_right)), True), "#a6d0bd", opacity=0.31
        ),
        path(polyline(left), "none", "#e0e2bc", 0.85, opacity=0.52),
        path(polyline(right), "none", "#315f69", 1.5, opacity=0.72),
    ]
    # Long, quiet glazes leave room for the runtime's moving current highlights.
    glazes = [
        (
            "M27 654C60 648 93 667 141 664 C178 665 200 672 223 668 C267 663 286 672 321 667 C355 662 410 665 462 679",
            "#d7e0b9",
            2.4,
            0.30,
        ),
        (
            "M38 676C72 679 106 694 143 691 C181 688 204 698 246 694 C281 691 322 699 355 692 C397 687 437 695 480 704",
            "#add9c6",
            3.2,
            0.23,
        ),
        (
            "M17 638C27 659 62 674 97 676 M110 698C138 704 158 699 179 704 M283 707C318 702 339 710 365 703 M407 670C431 671 448 679 473 680",
            "#baded0",
            1.0,
            0.40,
        ),
        (
            "M35 706C70 695 99 711 128 708 M290 661C321 654 341 661 366 657 M389 713C422 709 448 722 480 716",
            "#3a818a",
            3.2,
            0.26,
        ),
        (
            "M6 73C10 94 8 113 9 137 M7 171C12 194 7 221 9 245 M9 331C11 353 7 375 8 394 M9 469C12 490 8 506 11 530 M11 564C9 579 14 597 15 613",
            "#d7e3c6",
            0.8,
            0.43,
        ),
    ]
    for d, color, width, opacity in glazes:
        parts.append(path(d, "none", color, width, opacity=opacity))
    reflections = [
        (
            "M47 652 C59 651 64 659 63 665 C76 661 81 668 78 675 C67 679 56 667 47 672Z",
            "#477c6b",
        ),
        ("M129 650 C142 648 151 658 149 665 C139 669 131 660 128 668Z", "#61927b"),
        (
            "M334 645 C346 645 359 651 355 661 C366 658 374 666 370 672 C355 675 341 663 334 670Z",
            "#397b72",
        ),
        ("M406 644 C419 639 433 649 431 657 C419 660 411 652 406 661Z", "#477d72"),
    ]
    for d, color in reflections:
        parts.append(path(d, color, opacity=0.19))
    return document(
        480,
        800,
        [
            '<g clip-path="url(#water-visible)"><g clip-path="url(#river-shape)">',
            *parts,
            "</g></g>",
        ],
        water_defs,
    )


def bridge():
    parts = [
        path("M184 625L297 625L314 754L166 754Z", "#274f4b", opacity=0.16),
        path("M196 624H284L304 746L176 746Z", "#675740", "#4b5342", 1.0),
        path("M196 624H284L300 741L180 741Z", "#b59661"),
    ]
    shades = ["#b6955f", "#c5a36b", "#bd9c64", "#c9a874", "#bfa16f", "#b89964"]
    for index in range(10):
        top, bottom = 624 + index * 11.6, 624 + (index + 1) * 11.6
        half_top = 44 + (top - 624) * 0.14
        half_bottom = 44 + (bottom - 624) * 0.14
        board = [
            (240 - half_top, top),
            (240 + half_top, top),
            (240 + half_bottom, bottom),
            (240 - half_bottom, bottom),
        ]
        parts.append(
            path(polyline(board, True), shades[index % len(shades)], "#785e42", 0.6)
        )
        parts.append(
            path(
                f"M{242 - half_top:.2f} {top + 1.2:.2f}Q241 {top + 0.4:.2f} {238 + half_top:.2f} {top + 1.2:.2f}",
                "none",
                "#e0bf81",
                0.85,
                opacity=0.87,
            )
        )
        parts.append(
            path(
                f"M{247 - half_top:.2f} {top + 5.6:.2f} C214 {top + 3.3:.2f} 242 {top + 7:.2f} 276 {top + 5.4:.2f}",
                "none",
                "#9b794c",
                0.5,
                opacity=0.63,
            )
        )
        parts.append(
            path(
                f"M210 {top + 8.1:.2f} C228 {top + 6.3:.2f} 256 {top + 9.7:.2f} {233 + half_top:.2f} {top + 8.8:.2f}",
                "none",
                "#d9b77a",
                0.65,
                opacity=0.62,
            )
        )
    parts.extend(
        [
            path("M194 625L180 741L174 743L190 625Z", "#7d6647", "#4b5342", 0.75),
            path("M286 625L300 741L306 743L290 625Z", "#806648", "#4b5342", 0.75),
            path("M191 626L178 739 M288 626L303 739", "none", "#ccb077", 1.4),
            path("M179 741H300L302 747H177Z", "#997c52", "#69583f", 0.6),
            path("M184 742H296", "none", "#dec391", 1.0),
            path(
                "M215 645C217 641 227 642 230 645 C226 649 218 649 215 645Z M265 680C268 675 279 677 281 680 C278 684 270 684 265 680Z M196 716C199 712 211 713 213 717 C209 721 201 721 196 716Z",
                "none",
                "#886842",
                0.6,
            ),
            path(
                "M190 628L196 628L194 655L188 655Z M285 628H291L294 655H288Z",
                "#846b49",
                "#465844",
                0.75,
            ),
            path(
                "M181 708H188L184 739H177Z M292 708H299L303 739H296Z",
                "#8b704b",
                "#465844",
                0.75,
            ),
            path(
                "M188 626Q192 624 197 627L195 630H189Z M284 626Q288 624 292 627L291 630H285Z M177 706Q181 703 188 707L187 711H178Z M291 706Q296 703 301 708L298 711H292Z",
                "#c9b37d",
                "#637150",
                0.6,
            ),
            path("M192 627L182 713 M289 627L297 713", "none", "#b7a47c", 1.25),
            path(
                "M191 630Q207 636 230 630 M248 631Q270 636 290 632",
                "none",
                "#715b40",
                0.7,
                opacity=0.33,
            ),
            path(
                "M167 745Q162 740 157 747L169 751 M310 746Q320 738 327 746L315 751",
                "#7b965f",
            ),
            path(
                "M48 654C49 647 58 645 65 651L66 658L56 661Z", "#a6aa8f", "#557664", 0.6
            ),
            path(
                "M419 660C420 651 431 648 439 656L438 665L428 667Z",
                "#a7af91",
                "#527766",
                0.6,
            ),
            path(
                "M52 650Q58 647 62 651 M423 655Q430 651 435 655",
                "none",
                "#d9d6af",
                0.85,
            ),
        ]
    )
    return document(
        480, 800, [group(parts, "translate(0 644) scale(1 .835) translate(0 -624)")]
    )


def foliage_path(d, fill, stroke=None, width=1.0, opacity=None):
    return path(d, fill, stroke, width, opacity=opacity)


def foliage_group(parts, transform=None, opacity=None):
    return group(parts, transform, opacity)


def foliage_document(width, height, pivot, parts):
    definitions = """<defs>
<linearGradient id="foliage-leaf-light" x1="0" y1="0" x2="0.88" y2="1"><stop stop-color="#dbd996"/><stop offset="0.43" stop-color="#adc17a"/><stop offset="1" stop-color="#729765"/></linearGradient>
<linearGradient id="foliage-leaf-jade" x1="0" y1="0" x2="0.9" y2="1"><stop stop-color="#aac987"/><stop offset="0.42" stop-color="#78a574"/><stop offset="1" stop-color="#467b60"/></linearGradient>
<linearGradient id="foliage-leaf-shadow" x1="0" y1="0" x2="0.8" y2="1"><stop stop-color="#73966a"/><stop offset="0.55" stop-color="#4f765b"/><stop offset="1" stop-color="#365744"/></linearGradient>
<linearGradient id="foliage-far-wash" x1="0" y1="0" x2="0.7" y2="1"><stop stop-color="#b4c89b"/><stop offset="0.5" stop-color="#88aa8b"/><stop offset="1" stop-color="#709889"/></linearGradient>
</defs>"""
    return document(width, height, parts, definitions, f"{pivot[0]} {pivot[1]}")


def foliage_leaf(x, y, size, turn, light=1, kind=0):
    fills = [
        "url(#foliage-leaf-shadow)",
        "url(#foliage-leaf-jade)",
        "url(#foliage-leaf-light)",
    ]
    contour = (
        "M0 0 C-8 -6 -13 -17 -10 -27 C-8 -33 -3 -38 1 -40 "
        "C7 -35 12 -27 12 -18 C11 -9 5 -3 0 0Z"
        if kind == 0
        else "M0 0 C-3 -3 -10 -6 -11 -11 C-15 -14 -13 -20 -8 -20 "
        "C-15 -25 -10 -31 -5 -28 C-10 -34 -5 -39 0 -35 "
        "C1 -41 7 -41 8 -36 C15 -37 15 -30 10 -28 "
        "C17 -25 15 -19 10 -18 C14 -13 10 -8 6 -8 C7 -3 2 -1 0 0Z"
    )
    parts = [
        foliage_path(contour, fills[light], "#3c634c", 0.85),
        foliage_path("M0 -1 C1 -11 0 -24 1 -35", "none", "#3e6b4f", 0.8, 0.80),
        foliage_path(
            "M1 -10 Q-5 -12 -8 -17 M1 -19 Q-5 -20 -7 -27 "
            "M1 -12 Q7 -15 9 -21 M1 -25 Q6 -27 7 -32",
            "none",
            "#466f51",
            0.55,
            0.74,
        ),
        foliage_path(
            "M-6 -26 Q-5 -33 0 -36 M-7 -21 Q-9 -16 -5 -11",
            "none",
            "#e4de9d",
            1.35,
            0.66 if light == 2 else 0.43,
        ),
        foliage_path("M5 -28 Q10 -20 6 -13 Q5 -18 3 -20Z", "#385f49", opacity=0.16),
    ]
    return foliage_group(parts, f"translate({x} {y}) rotate({turn}) scale({size})")


def foliage_bough_left():
    parts = [
        foliage_path(
            "M13 125 C38 113 55 96 81 85 C104 76 121 73 137 58 C156 42 182 43 201 31",
            "none",
            "#354d40",
            7.2,
        ),
        foliage_path(
            "M13 124 C40 110 56 94 81 84 C104 75 121 72 138 57 C156 43 180 41 199 30",
            "none",
            "#847d54",
            4.4,
        ),
        foliage_path(
            "M17 122 C40 108 55 95 74 87 M115 72 Q134 63 145 51 M160 46 Q179 44 192 36",
            "none",
            "#c2ad70",
            1.2,
        ),
        foliage_path(
            "M43 107 Q38 81 30 65 M70 91 Q77 65 88 42 "
            "M95 80 Q115 55 128 30 M123 69 Q149 75 166 92 "
            "M154 48 Q163 29 174 20",
            "none",
            "#4e6145",
            2.6,
        ),
        foliage_path(
            "M45 105 Q43 85 33 71 M75 85 Q82 64 87 50 "
            "M101 76 Q116 55 125 37 M130 71 Q147 78 159 88",
            "none",
            "#b7b477",
            0.85,
        ),
    ]
    leaves = [
        (36, 99, 0.87, -53, 0, 0),
        (47, 102, 0.86, 42, 1, 1),
        (57, 96, 0.95, -28, 1, 0),
        (70, 90, 0.94, 66, 2, 0),
        (74, 85, 0.97, -34, 1, 1),
        (89, 79, 0.98, 33, 2, 0),
        (101, 77, 0.79, -63, 0, 1),
        (117, 71, 0.96, 68, 1, 0),
        (127, 65, 0.92, -23, 2, 1),
        (144, 53, 0.91, 45, 1, 0),
        (158, 50, 0.84, -32, 2, 0),
        (175, 47, 0.80, 36, 2, 1),
        (191, 36, 0.63, -8, 1, 0),
        (158, 84, 0.71, 112, 1, 0),
        (152, 83, 0.80, -49, 0, 1),
        (61, 113, 0.74, 79, 0, 0),
        (104, 101, 0.77, 108, 1, 1),
        (130, 98, 0.81, 55, 2, 0),
        (34, 81, 0.61, -35, 2, 0),
        (87, 52, 0.63, -19, 2, 1),
        (122, 43, 0.62, 22, 1, 0),
        (177, 65, 0.65, 79, 0, 0),
    ]
    parts += [foliage_leaf(*leaf) for leaf in leaves]
    parts += [
        foliage_path(
            "M25 116 Q31 115 35 110 M82 86 Q86 83 91 84 M141 57 Q146 55 150 53",
            "none",
            "#d1c789",
            0.85,
        ),
        foliage_path(
            "M23 117 Q27 120 32 118 M111 77 Q114 80 119 77",
            "none",
            "#313f32",
            0.8,
            0.45,
        ),
    ]
    return foliage_document(216, 144, (12, 126), parts)


def foliage_bough_right():
    parts = [
        foliage_path(
            "M203 126 C184 109 170 88 145 81 C126 77 111 62 98 48 C78 30 52 32 29 22",
            "none",
            "#314d40",
            7.1,
        ),
        foliage_path(
            "M202 124 C182 106 170 86 144 79 C125 74 111 61 97 47 C79 33 54 31 30 21",
            "none",
            "#758056",
            4.2,
        ),
        foliage_path(
            "M196 121 Q178 99 164 90 M137 76 Q116 62 105 48 M86 39 Q59 31 38 27",
            "none",
            "#c2b879",
            1.25,
        ),
        foliage_path(
            "M182 103 Q183 75 179 54 M154 84 Q143 58 143 40 "
            "M127 68 Q102 77 88 95 M105 52 Q102 32 85 17 "
            "M59 30 Q43 46 30 54",
            "none",
            "#435e42",
            2.65,
        ),
        foliage_path(
            "M180 98 Q179 75 178 63 M147 76 Q142 57 143 47 M122 70 Q105 79 93 90",
            "none",
            "#afa86d",
            0.85,
        ),
    ]
    leaves = [
        (185, 105, 0.78, 39, 0, 0),
        (174, 99, 0.93, -42, 1, 1),
        (165, 87, 0.91, 20, 1, 0),
        (151, 80, 0.97, -65, 2, 0),
        (143, 75, 0.84, 36, 1, 1),
        (130, 65, 0.93, -27, 1, 0),
        (115, 58, 0.82, 48, 0, 0),
        (103, 48, 0.94, -55, 2, 1),
        (87, 41, 0.74, 17, 2, 0),
        (70, 35, 0.76, -47, 1, 0),
        (48, 29, 0.65, -62, 2, 1),
        (29, 31, 0.53, 3, 1, 0),
        (101, 87, 0.83, -115, 0, 1),
        (96, 89, 0.72, 41, 1, 0),
        (141, 103, 0.80, -103, 1, 1),
        (170, 116, 0.70, -72, 0, 0),
        (51, 46, 0.66, -93, 1, 0),
        (33, 57, 0.61, 22, 1, 1),
        (178, 68, 0.62, -12, 2, 0),
        (140, 48, 0.59, 33, 2, 1),
        (83, 24, 0.53, -48, 1, 0),
    ]
    parts += [foliage_leaf(*leaf) for leaf in leaves]
    parts += [
        foliage_path(
            "M190 114 L185 111 M157 85 L153 81 M104 55 L99 51 M45 29 L39 28",
            "none",
            "#dfd094",
            0.9,
        )
    ]
    return foliage_document(216, 144, (204, 126), parts)


def foliage_reed_clump():
    parts = [
        foliage_path(
            "M32 103 C28 79 25 47 20 14 C25 39 32 61 33 79Z", "#4c7654", "#345c44", 0.65
        ),
        foliage_path(
            "M33 103 C33 67 41 40 47 24 C44 53 41 73 37 99Z", "#83a363", "#436745", 0.65
        ),
        foliage_path(
            "M30 103 C24 83 15 70 12 55 C25 67 29 77 34 99Z", "#71965c", "#3f6a48", 0.65
        ),
        foliage_path(
            "M36 102 C40 81 48 67 53 58 C51 77 44 91 39 103Z",
            "#b0bb72",
            "#557646",
            0.65,
        ),
        foliage_path(
            "M32 101 Q28 61 21 20 M34 100 Q39 63 46 30 "
            "M31 101 Q22 77 15 61 M37 101 Q45 80 50 64",
            "none",
            "#c9ce91",
            0.82,
            0.79,
        ),
        foliage_path(
            "M33 102 C35 86 31 70 29 55 M34 96 Q43 76 43 58", "none", "#3c6648", 1.1
        ),
        foliage_leaf(28, 77, 0.53, -34, 1, 1),
        foliage_leaf(33, 84, 0.56, 31, 2, 0),
        foliage_leaf(28, 92, 0.48, -49, 0, 0),
        foliage_leaf(35, 95, 0.46, 55, 1, 1),
        foliage_path("M36 93 Q43 74 43 54", "none", "#54764d", 0.9),
        foliage_path(
            "M43 54 C40 54 38 51 40 49 C40 45 44 46 45 49 "
            "C47 46 51 48 49 51 C52 53 49 56 46 55 C45 58 42 57 43 54Z",
            "#f1e6ba",
            "#b6ac7d",
            0.4,
        ),
        '<circle cx="44.5" cy="52" r="1.4" fill="#d5a85c"/>',
        foliage_path("M20 45 Q18 34 17 28", "none", "#456a48", 0.9),
        foliage_path(
            "M16 28 C13 24 14 20 17 21 C21 22 22 26 19 30Z", "#c8bb79", "#8c9160", 0.5
        ),
        foliage_path("M15 23 L19 27", "none", "#e8db9e", 0.75),
        foliage_path("M28 102 Q34 99 40 103", "none", "#395d42", 1.1),
    ]
    return foliage_document(64, 112, (32, 103), parts)


def foliage_masters():
    return {
        "bough_left": foliage_bough_left(),
        "bough_right": foliage_bough_right(),
        "reed_clump": foliage_reed_clump(),
    }


def prop_stone_cluster():
    colors = ["#a7b8a6", "#bbcab0", "#93aa9f", "#c7cfb3"]
    parts = [
        element("ellipse", cx=36, cy=42, rx=29, ry=3.3, fill="#426c63", opacity=0.20)
    ]
    for index, (x, y, width, height) in enumerate(
        [(18, 33, 20, 15), (41, 32, 29, 23), (59, 36, 18, 13), (31, 20, 22, 16)]
    ):
        parts.append(
            group(
                [
                    path(
                        f"M{-width * 0.49:.2f} 0L{-width * 0.28:.2f} {-height * 0.51:.2f}L{width * 0.19:.2f} {-height * 0.57:.2f}L{width * 0.50:.2f} {-height * 0.19:.2f}L{width * 0.43:.2f} {height * 0.33:.2f}Q0 {height * 0.52:.2f} {-width * 0.44:.2f} {height * 0.28:.2f}Z",
                        colors[index],
                        "#4e776b",
                        0.9,
                    ),
                    path(
                        f"M{-width * 0.34:.2f} {-height * 0.13:.2f}Q{-width * 0.07:.2f} {-height * 0.50:.2f} {width * 0.26:.2f} {-height * 0.27:.2f}",
                        "none",
                        "#e2e1c0",
                        1.3,
                    ),
                    path(
                        f"M{width * 0.35:.2f} {-height * 0.25:.2f}L{width * 0.39:.2f} {height * 0.24:.2f}L0 {height * 0.36:.2f}",
                        "none",
                        "#718f83",
                        0.9,
                    ),
                ],
                f"translate({x} {y})",
            )
        )
    parts.append(
        path(
            "M14 29Q20 23 24 28Q30 24 34 31L28 34L19 33Z M43 24Q49 20 53 24L55 27H47Z",
            "#759967",
            opacity=0.92,
        )
    )
    return document(72, 48, parts, anchor="36 43")


def prop_flower_clump():
    parts = [
        element("ellipse", cx=32, cy=60, rx=22, ry=2.5, fill="#476b52", opacity=0.17)
    ]
    for x, y, turn in [(21, 57, -47), (35, 59, 32), (44, 58, 59), (29, 60, -16)]:
        parts.append(leaf(x, y, 0.45, turn, "#92b27c", "#608c61"))
    for x, y, color in [
        (15, 27, "#e3b091"),
        (30, 17, "#eee1bc"),
        (47, 29, "#d6a2a0"),
        (29, 37, "#f1e6c8"),
    ]:
        parts.append(path(f"M{x} 59Q{x - 4} 40 {x} {y}", "none", "#678e66", 1.0))
        for turn in [0, 72, 144, 216, 288]:
            parts.append(
                group(
                    [
                        element(
                            "ellipse",
                            cx=0,
                            cy=-4,
                            rx=3.2,
                            ry=5.1,
                            fill=color,
                            stroke="#9e8e72",
                            stroke_width=0.35,
                        )
                    ],
                    f"translate({x} {y}) rotate({turn})",
                )
            )
        parts.append(element("ellipse", cx=x, cy=y, rx=2.0, ry=2.0, fill="#dab66f"))
    return document(64, 64, parts, anchor="32 60")


def prop_fern():
    parts = [
        element("ellipse", cx=32, cy=59, rx=22, ry=2.6, fill="#426854", opacity=0.16)
    ]
    for index, turn in enumerate([-55, -24, 16, 51]):
        frond = [path("M0 0Q0 -21 7 -46", "none", "#426d55", 1.1)]
        for tip in [10, 18, 26, 34, 41]:
            spread = (48 - tip) * 0.27
            frond.append(
                path(
                    f"M1 {-tip}Q{-spread} {-tip - 7} {-spread - 3} {-tip - 3}Q{-spread - 1} {-tip + 2} 1 {-tip + 2} M1 {-tip - 2}Q{spread + 5} {-tip - 10} {spread + 6} {-tip - 5}Q{spread + 3} {-tip + 1} 1 {-tip + 1}",
                    "#7fab80" if index % 2 else "#94b68b",
                    "#5f8969",
                    0.45,
                )
            )
        parts.append(group(frond, f"translate(32 59) rotate({turn}) scale(.75)"))
    return document(64, 64, parts, anchor="32 60")


def prop_mushroom():
    parts = [
        element("ellipse", cx=32, cy=59, rx=21, ry=3.1, fill="#466a59", opacity=0.17)
    ]
    for x, y, scale in [(24, 30, 1.0), (45, 44, 0.60), (12, 48, 0.40)]:
        parts.append(
            group(
                [
                    path("M-5 7L-7 27Q1 31 7 25L4 7Z", "#e8dfbd", "#8c9d7f", 0.8),
                    path(
                        "M-20 5Q-17 -16 0 -17Q17 -14 21 6Q2 13 -20 5Z",
                        "#b98371",
                        "#705e58",
                        1.0,
                    ),
                    path(
                        "M-17 7Q0 15 18 7L17 10Q0 17 -16 11Z",
                        "#dcb69a",
                        "#927b69",
                        0.45,
                    ),
                    path("M-14 -2Q-8 -13 2 -12", "none", "#e2b392", 1.9),
                    element("ellipse", cx=-4, cy=-6, rx=3, ry=2.4, fill="#ecdaba"),
                    element("ellipse", cx=11, cy=0, rx=2.4, ry=2.2, fill="#ead6b4"),
                ],
                f"translate({x} {y}) scale({scale})",
            )
        )
    return document(64, 64, parts, anchor="32 60")


def prop_crystal():
    parts = [
        element("ellipse", cx=32, cy=75, rx=22, ry=2.8, fill="#46697d", opacity=0.18)
    ]
    for x, y, scale in [(29, 73, 1.0), (46, 74, 0.67), (15, 74, 0.45)]:
        parts.append(
            group(
                [
                    path(
                        "M-11 0L-14 -43L-2 -68L11 -42L12 -4L0 3Z",
                        "#8db6c6",
                        "#4f7b8b",
                        0.9,
                    ),
                    path("M-2 -68L-3 -7L-11 0L-14 -43Z", "#c4d8d5"),
                    path("M-2 -68L11 -42L12 -4L-3 -7Z", "#73a4b9"),
                    path("M-7 -44L-6 -12M-1 -58L0 -42", "none", "#eff0d9", 1.3),
                ],
                f"translate({x} {y}) scale({scale})",
            )
        )
    return document(64, 80, parts, anchor="32 76")


def prop_lantern():
    parts = [
        element("ellipse", cx=32, cy=74, rx=20, ry=3, fill="#5f7053", opacity=0.18),
        path("M30 72L31 6L35 5L36 72Z", "#8d8160", "#576a54", 0.8),
        path("M33 12Q44 6 51 15V25", "none", "#68734f", 1.4),
        path("M40 24L60 24L58 44L42 44Z", "#d6ba78", "#7b7652", 0.85),
        path("M39 24L50 18L61 24Z M42 44H58L60 48H40Z", "#8a8b63", "#657450", 0.75),
        path("M44 27H55L54 41H45Z", "#f1df9f"),
        path("M49 27V42", "none", "#cba367", 0.75),
        path("M20 72Q25 65 29 72Q37 64 43 72L41 75H22Z", "#8b9d68"),
    ]
    return document(64, 80, parts, anchor="32 76")


def prop_masters():
    return {
        "stone_cluster": prop_stone_cluster(),
        "flower_clump": prop_flower_clump(),
        "fern": prop_fern(),
        "mushroom": prop_mushroom(),
        "crystal": prop_crystal(),
        "lantern": prop_lantern(),
    }


def prop_assets():
    dimensions = {
        "stone_cluster": ([72, 48], [36, 43]),
        "flower_clump": ([64, 64], [32, 60]),
        "fern": ([64, 64], [32, 60]),
        "mushroom": ([64, 64], [32, 60]),
        "crystal": ([64, 80], [32, 76]),
        "lantern": ([64, 80], [32, 76]),
    }
    return {
        kind: {
            "path": f"res://assets/illustration/{kind}.png",
            "canvas": canvas,
            "pivot": pivot,
            "raster_scale": 3,
        }
        for kind, (canvas, pivot) in dimensions.items()
    }


def theme_props(theme):
    feature = {
        "forest": "fern",
        "bamboo": "fern",
        "meadow": "flower_clump",
        "ruins": "mushroom",
        "autumn": "mushroom",
        "canyon": "stone_cluster",
        "marsh": "fern",
        "cavern": "crystal",
        "snow": "crystal",
        "sanctuary": "lantern",
    }[theme]
    tint = "#ffffff"
    props = [
        {
            "kind": "stone_cluster",
            "position": [61, 677],
            "scale": 0.68,
            "rotation": -0.05,
            "z_index": -17,
            "tint": tint,
        },
        {
            "kind": "stone_cluster",
            "position": [433, 687],
            "scale": 0.64,
            "rotation": 0.06,
            "z_index": -17,
            "tint": tint,
        },
        {
            "kind": "stone_cluster",
            "position": [130, 746],
            "scale": 0.44,
            "rotation": -0.02,
            "z_index": -17,
            "tint": tint,
        },
        {
            "kind": "stone_cluster",
            "position": [361, 749],
            "scale": 0.48,
            "rotation": 0.10,
            "z_index": -17,
            "tint": tint,
        },
    ]
    positions = [
        (49, 744, 0.53, -0.12),
        (117, 758, 0.49, 0.08),
        (375, 759, 0.48, -0.08),
        (436, 744, 0.58, 0.11),
    ]
    for x, y, scale, rotation in positions:
        props.append(
            {
                "kind": feature,
                "position": [x, y],
                "scale": scale,
                "rotation": rotation,
                "z_index": 7,
                "tint": tint,
            }
        )
    if theme in ["forest", "bamboo", "meadow", "autumn", "marsh"]:
        for x, y, scale, rotation in [(82, 729, 0.43, -0.11), (396, 733, 0.44, 0.08)]:
            props.append(
                {
                    "kind": "flower_clump",
                    "position": [x, y],
                    "scale": scale,
                    "rotation": rotation,
                    "z_index": 7,
                    "tint": tint,
                }
            )
    if theme in ["ruins", "cavern", "sanctuary"]:
        props.extend(
            [
                {
                    "kind": "lantern",
                    "position": [153, 748],
                    "scale": 0.40,
                    "rotation": 0.0,
                    "z_index": 7,
                    "tint": tint,
                },
                {
                    "kind": "lantern",
                    "position": [325, 750],
                    "scale": 0.40,
                    "rotation": 0.0,
                    "z_index": 7,
                    "tint": tint,
                },
            ]
        )
    return props


def environment_layers(points):
    assets = {
        "bough_left": {
            "path": "res://assets/illustration/bough_left.png",
            "canvas": [216, 144],
            "pivot": [12, 126],
        },
        "bough_right": {
            "path": "res://assets/illustration/bough_right.png",
            "canvas": [216, 144],
            "pivot": [204, 126],
        },
        "reed_clump": {
            "path": "res://assets/illustration/reed_clump.png",
            "canvas": [64, 112],
            "pivot": [32, 103],
        },
        "sprig": {
            "path": "res://assets/illustration/sprig.png",
            "canvas": [48, 64],
            "pivot": [24, 58],
        },
    }
    foliage = [
        {
            "kind": "bough_left",
            "position": [2, 85],
            "scale": 0.58,
            "rotation": 0.0,
            "sway": 0.045,
            "phase": 0.1,
            "z_index": 6,
        },
        {
            "kind": "bough_right",
            "position": [478, 85],
            "scale": 0.58,
            "rotation": 0.0,
            "sway": 0.042,
            "phase": 0.8,
            "z_index": 6,
        },
    ]
    for index, (x, y, scale, rotation) in enumerate(
        [
            (7, 243, 0.32, -0.08),
            (7, 367, 0.34, 0.03),
            (7, 493, 0.33, -0.04),
            (7, 601, 0.33, 0.06),
            (473, 254, 0.32, 0.08),
            (473, 376, 0.34, -0.03),
            (473, 498, 0.32, 0.04),
            (473, 608, 0.32, -0.06),
            (13, 730, 0.60, -0.05),
            (468, 731, 0.60, 0.04),
            (91, 758, 0.47, -0.06),
            (388, 758, 0.48, 0.05),
        ]
    ):
        foliage.append(
            {
                "kind": "reed_clump",
                "position": [x, y],
                "scale": scale,
                "rotation": rotation,
                "sway": 0.064 if y > 620 else 0.052,
                "phase": index * 0.63 + 0.7,
                "z_index": 7,
            }
        )
    for index, (x, y, scale, turn) in enumerate(
        [
            (45, 756, 0.70, -0.22),
            (135, 758, 0.65, 0.19),
            (346, 757, 0.63, -0.18),
            (437, 756, 0.67, 0.22),
        ]
    ):
        foliage.append(
            {
                "kind": "sprig",
                "position": [x, y],
                "scale": scale,
                "rotation": turn,
                "sway": 0.075,
                "phase": index * 1.3 + 2.0,
                "z_index": 7,
            }
        )
    themes = {
        theme: {
            "background": f"res://assets/illustration/arena_{theme}.png",
            "background_raster_scale": 2,
            "foreground": f"res://assets/illustration/foreground_{theme}.png",
            "foreground_raster_scale": 2,
            "foliage_kinds": FOLIAGE_KINDS[theme],
            "palette": {
                "water": colors["water"],
                "foliage": colors["leaf"],
                "stone": colors["stone"],
                "bridge": colors["earth"],
            },
            "props": theme_props(theme),
        }
        for theme, colors in THEMES.items()
    }
    return {
        "version": 1,
        "river": {"path": "res://assets/illustration/river.png", "centerline": points},
        "bridge": {"path": "res://assets/illustration/bridge.png"},
        "foliage_assets": assets,
        "foliage": foliage,
        "prop_assets": prop_assets(),
        "themes": themes,
    }


def build():
    points = river_centerline()
    for theme in THEMES:
        (SOURCE / f"arena_{theme}.svg").write_text(
            chapter_background(theme), encoding="utf-8"
        )
        (SOURCE / f"foreground_{theme}.svg").write_text(
            chapter_foreground(theme), encoding="utf-8"
        )
    (SOURCE / "river.svg").write_text(water_surface(points), encoding="utf-8")
    (SOURCE / "bridge.svg").write_text(bridge(), encoding="utf-8")
    (SOURCE / "environment_layers.json").write_text(
        json.dumps(environment_layers(points), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    for name, svg in foliage_masters().items():
        (SOURCE / f"{name}.svg").write_text(svg, encoding="utf-8")
    for name, svg in prop_masters().items():
        (SOURCE / f"{name}.svg").write_text(svg, encoding="utf-8")
    sprig_parts = [
        leaf(24, 58, 0.92, -26, "#b6cc8d", "#63885c"),
        leaf(24, 58, 0.85, 43, "#89b079", "#486f50"),
        leaf(24, 58, 0.66, -69, "#6e985f", "#426c4f"),
        path("M24 61Q24 45 20 29", "none", "#456f57", 1.1),
    ]
    (SOURCE / "sprig.svg").write_text(
        document(48, 64, sprig_parts, anchor="24 58"), encoding="utf-8"
    )
    drifting_leaf = [
        path("M3 8C9 1 16 1 22 4C21 12 13 16 3 8Z", "#d4bc83", "#978b62", 0.6),
        path("M2 9Q10 7 19 5", "none", "#978b62", 0.65),
        path("M7 7Q11 4 16 4", "none", "#f0deb0", 1.0),
    ]
    (SOURCE / "drifting_leaf.svg").write_text(
        document(24, 16, drifting_leaf, anchor="12 8"), encoding="utf-8"
    )
    print(
        "Authored ten campaign backgrounds, six prop masters, river, bridge and foliage layers."
    )


if __name__ == "__main__":
    build()
