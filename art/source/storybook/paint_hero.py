"""Draw registered storybook slingshot poses from authored vector paths."""

from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
PALETTE = {
    "outline": "#354f49",
    "deep": "#395e55",
    "cream": "#fff4d7",
    "paper": "#f2e9cc",
    "skin": "#f2cba0",
    "skinShade": "#dba77f",
    "blush": "#dfab88",
    "teal": "#668f99",
    "tealLight": "#8bb0b1",
    "tealShade": "#426d79",
    "tealDeep": "#365764",
    "amber": "#e9b66d",
    "amberLight": "#f4d092",
    "terracotta": "#c97853",
    "rust": "#925445",
    "leather": "#ae7957",
    "leatherShade": "#79523f",
    "leatherLight": "#cf9a6b",
    "hair": "#765345",
    "hairLight": "#a27351",
    "jade": "#5c9276",
    "mint": "#c3d7ae",
}


def path(d: str, color: str, line: bool = True, width: float = 2.4) -> str:
    stroke = f' stroke="{PALETTE["outline"]}" stroke-width="{width}"' if line else ""
    return f'<path class="c-{color}" d="{d}"{stroke}/>'


def line(d: str, color: str = "outline", width: float = 1.5) -> str:
    return f'<path fill="none" stroke="{PALETTE[color]}" stroke-width="{width}" d="{d}"/>'


def group(name: str, art: list[str], pivot: str = "", angle: float = 0.0) -> str:
    transform = f' transform="rotate({angle} {pivot})"' if angle else ""
    anchor = f' data-pivot="{pivot}"' if pivot else ""
    return f'<g id="{name}"{anchor}{transform}>\n' + "\n".join(art) + "\n</g>"


def legs() -> str:
    return group("planted-legs", [
        path("M58 133 Q65 131 77 137 L77 159 Q73 165 61 161 L55 153Z", "tealDeep"),
        path("M81 134 Q90 131 102 137 L103 158 Q98 165 88 161 L84 153Z", "tealShade"),
        path("M57 146 Q67 151 76 147 L77 155 Q66 159 59 155Z", "tealLight", False),
        path("M85 147 Q95 151 102 147 L103 155 Q96 159 87 156Z", "teal", False),
        line("M65 142 L65 148 M93 141 L94 149", "tealLight", 1.9),
        path("M58 155 Q65 158 76 156 L78 166 Q78 172 71 174 L53 173 Q47 171 51 167Z", "leatherShade", width=2.7),
        path("M54 162 Q63 165 75 163 L75 168 Q63 170 52 168Z", "leather", False),
        line("M52 170 Q63 172 76 169", "amber", 1.6),
        path("M87 156 Q93 159 103 155 L107 165 Q119 168 114 173 L92 174 Q85 172 85 166Z", "leather", width=2.7),
        path("M88 158 Q95 162 103 159 L105 166 L92 167Z", "leatherLight", False),
        line("M89 170 Q102 171 114 171", "amberLight", 1.6),
        line("M64 159 L67 165 M93 160 L96 166", "paper", 1.5),
    ])


def cape() -> str:
    return group("cape", [
        path("M58 86 Q43 93 39 116 Q36 132 29 140 Q48 144 64 134 L84 103Z", "rust", width=2.6),
        path("M56 92 Q47 102 44 120 Q41 130 37 135 Q47 137 56 130 L65 98Z", "terracotta", False),
        line("M49 112 Q49 126 43 133", "amber", 1.4),
        path("M101 88 Q115 92 124 105 Q119 117 108 122 L98 101Z", "rust"),
    ], "79 91")


def coat() -> str:
    return group("coat", [
        path("M61 86 Q77 90 98 86 Q108 94 108 108 L101 140 Q88 149 69 145 L51 138 Q53 120 49 106 Q48 95 61 86Z", "teal", width=2.7),
        path("M92 90 Q104 94 104 105 L99 136 Q86 143 80 142 L79 105Z", "tealShade", False),
        path("M60 94 Q68 94 73 101 L68 131 Q59 135 54 130 L57 109Z", "tealLight", False),
        path("M51 131 Q69 140 83 138 Q94 137 103 133 L101 142 Q79 149 51 140Z", "tealDeep", False),
        line("M72 105 Q75 124 72 136 M87 125 L94 124", "tealDeep", 1.6),
        line("M57 111 L61 109 M96 133 L98 129 M58 137 Q77 142 98 137", "tealLight", 1.4),
        path("M68 93 L96 93 L82 107Z", "cream", False),
        path("M61 88 L76 94 L70 105 L55 94Z", "tealLight", width=1.5),
        path("M96 87 L82 95 L89 104 L105 94Z", "tealShade", width=1.5),
        path("M53 128 Q74 134 101 128 L101 134 Q73 139 53 135Z", "leatherShade", width=1.6),
        path("M74 129 L86 129 L87 136 L75 137Z", "amber", width=1.5),
        path("M77 131 L83 131 L83 134 L78 135Z", "leatherShade", False),
        path("M98 93 L103 97 L57 140 L52 135Z", "leatherShade", width=1.2),
        line("M98 97 L56 136", "leatherLight", 1.4),
    ])


def bag() -> str:
    return group("satchel", [
        path("M43 123 Q49 119 60 122 L63 141 Q53 148 42 142 L38 132Z", "leather", width=2.5),
        path("M40 126 Q50 128 59 124 L61 133 Q50 138 42 133Z", "leatherShade", width=1.7),
        path("M43 126 Q49 125 54 126 L58 130 Q49 133 43 130Z", "leatherLight", False),
        path("M48 128 L52 128 L53 137 L49 138Z", "amber", width=1.3),
        line("M45 140 Q52 142 58 138", "amberLight", 1.3),
    ])


def head(focused: bool) -> str:
    eyebrows = [line("M63 66 L72 69 M91 69 L100 66", "hair", 2.5)] if focused else [
        line("M63 67 Q68 64 73 66 M91 66 Q96 64 101 67", "hair", 2.2)]
    mouth = line("M77 86 Q84 87 88 84", "rust", 1.9) if focused else line("M77 84 Q82 90 88 84", "rust", 1.9)
    return group("head", [
        path("M52 45 Q47 54 44 61 Q38 64 44 76 L48 80 L58 74Z", "skin", width=2.0),
        path("M106 55 Q115 51 120 61 Q122 70 116 77 L109 77Z", "skinShade", width=2.0),
        path("M44 59 Q41 38 59 28 Q72 21 91 23 Q109 25 119 35 L136 32 Q130 46 119 49 Q124 65 117 84 L105 96 L52 91 Q44 83 43 73Z", "terracotta", width=2.8),
        path("M105 34 Q118 48 116 68 L111 85 L101 91 L86 86 L90 54Z", "rust", False),
        path("M50 54 Q48 37 63 30 Q77 24 96 28 Q105 29 113 36 Q82 32 65 46Z", "amber", False),
        line("M57 38 Q68 30 88 31 M99 31 L105 34", "amberLight", 2.1),
        path("M56 52 Q70 42 85 47 Q101 45 113 58 L110 79 Q101 96 81 97 Q61 96 51 83 L49 66Z", "skin", width=2.6),
        path("M54 57 Q74 46 90 54 Q78 53 76 66 Q65 73 57 71 L53 82 Q47 72 54 57Z", "cream", False),
        path("M101 58 Q110 64 107 81 Q97 91 82 92 L79 97 Q99 97 110 81 L113 60Z", "skinShade", False),
        path("M51 58 Q54 43 66 43 Q71 43 77 47 Q83 41 92 44 L111 53 L112 63 Q102 60 97 54 L91 60 L83 53 L76 58 L66 53 L60 63Z", "hair", width=2.0),
        path("M55 53 Q58 45 68 47 L73 52 L66 49 L61 56Z", "hairLight", False),
        path("M82 47 Q87 45 93 48 L102 55 L94 52Z", "hairLight", False),
        path("M63 71 Q69 68 74 71 Q76 76 71 79 Q63 78 63 71Z", "cream", False),
        path("M91 71 Q97 68 102 71 Q104 76 98 79 Q91 78 91 71Z", "cream", False),
        path("M67 70 Q73 69 73 75 Q72 81 67 79 Q64 75 67 70Z", "outline", False),
        path("M96 70 Q102 69 102 75 Q101 81 96 79 Q93 75 96 70Z", "outline", False),
        path("M67 71 Q70 70 70 73 Q68 75 67 73Z", "cream", False),
        path("M96 71 Q99 70 99 73 Q97 75 96 73Z", "cream", False),
        *eyebrows,
        line("M84 75 Q88 80 84 81", "skinShade", 1.8),
        path("M57 79 Q62 77 66 81 Q63 84 58 83Z", "blush", False),
        path("M100 81 Q104 77 108 79 L107 83 Q102 84 100 81Z", "blush", False),
        mouth,
        path("M43 54 Q70 34 91 39 Q107 40 119 51 L116 58 Q104 47 90 46 Q67 43 49 61Z", "amber", width=2.1),
        path("M49 53 Q75 37 98 44", "amberLight", False),
        line("M52 54 Q76 41 98 45 M104 46 L112 50", "amberLight", 1.7),
        path("M111 39 Q117 32 125 37 Q124 45 116 48 Q111 47 111 39Z", "jade", width=1.5),
        line("M115 44 L121 38 M117 42 L116 38", "mint", 1.3),
    ], "81 91")


def scarf() -> str:
    return group("scarf", [
        path("M54 84 Q68 95 86 93 L104 85 L110 92 Q97 104 81 104 Q62 102 50 93Z", "terracotta", width=2.5),
        path("M53 89 Q75 104 105 90 L106 97 Q89 109 72 103 L54 97Z", "rust", False),
        line("M58 91 Q79 101 100 94", "amber", 1.8),
        path("M100 94 Q111 93 115 101 L107 110 L98 107Z", "amber", width=1.7),
        path("M108 104 Q120 105 128 116 L140 119 Q127 130 115 122 L105 112Z", "terracotta", width=2.2),
        path("M112 108 L126 120 L134 121 Q125 126 117 120Z", "rust", False),
        line("M116 111 L128 119", "amberLight", 1.5),
    ], "103 101")


def idle_arms() -> str:
    return group("arms", [
        path("M55 100 Q44 98 42 111 L43 124 L53 125 L61 111Z", "teal", width=2.5),
        path("M43 114 L43 125 L52 125 L55 117Z", "tealShade", False),
        path("M42 121 L53 121 L53 127 Q46 131 41 127Z", "paper", width=1.7),
        path("M42 127 Q41 135 46 137 L53 135 L54 128 L49 125Z", "skin", width=2.1),
        line("M46 130 L46 134 M50 130 L50 133", "skinShade", 1.2),
        path("M104 99 Q113 98 117 112 L122 116 L117 125 Q103 119 98 107Z", "tealShade", width=2.5),
        path("M112 108 L117 115 L121 116 L118 123 L111 120Z", "teal", False),
        path("M113 116 L122 116 L122 123 L116 126 L112 122Z", "paper", width=1.5),
    ])


def aiming_arms(pose: str) -> str:
    right_arm = [
        path("M103 100 Q115 101 114 113 L106 128 Q94 136 83 134 L78 127 L84 120 L98 120 L101 109Z", "tealShade", width=2.5),
        path("M109 108 Q111 116 102 125 L88 128 L86 123 L100 121 L105 112Z", "teal", False),
        line("M107 107 L109 112 M99 126 L93 128", "tealLight", 1.6),
        path("M81 122 L90 121 L93 130 L83 135 L78 130Z", "paper", width=1.7),
    ]
    if pose == "draw":
        left_arm = [
            path("M56 102 Q44 104 47 117 Q50 131 62 134 L76 142 L82 135 L68 124 L60 119 L62 110Z", "teal", width=2.5),
            path("M50 112 Q49 125 62 129 L74 138 L76 134 L64 124 L57 120Z", "tealShade", False),
            path("M72 133 L79 134 L84 141 L76 145 L70 138Z", "paper", width=1.6),
            line("M53 108 L57 113 M60 127 L65 130", "tealLight", 1.7),
        ]
    elif pose == "draw_half":
        left_arm = [
            path("M56 102 Q44 104 47 116 Q51 125 62 126 L76 129 L83 122 L69 117 L61 115 L61 108Z", "teal", width=2.5),
            path("M49 112 Q50 121 62 123 L75 127 L78 123 L65 119 L57 116Z", "tealShade", False),
            path("M73 119 L81 120 L85 128 L77 132 L71 125Z", "paper", width=1.6),
            line("M52 108 L56 112 M60 122 L66 123", "tealLight", 1.7),
        ]
    else:
        left_arm = [
            path("M56 102 Q45 103 45 115 Q47 125 58 129 L71 126 L72 117 L61 116 L60 108Z", "teal", width=2.5),
            path("M48 113 Q49 123 60 125 L68 123 L68 120 L58 120Z", "tealShade", False),
            path("M63 117 L72 116 L75 124 L68 130 L61 125Z", "paper", width=1.6),
            path("M68 118 L69 110 Q72 106 74 109 L73 116 L78 113 Q81 112 81 115 L75 121 L71 126 Q67 129 65 124Z", "skin", width=1.9),
            line("M70 117 L72 119 M69 121 L72 123", "skinShade", 1.3),
        ]
    return group("arms", right_arm + left_arm)


def idle_slingshot() -> str:
    art = [
        path("M120 123 L120 109 Q109 101 107 94 L104 85 Q104 81 109 81 Q113 81 115 91 L124 98 L127 91 L129 80 Q130 76 135 79 L135 93 Q133 103 126 109 L126 123 Q124 128 120 123Z", "leather", width=2.6),
        path("M123 121 L123 106 Q112 99 110 91 L108 85 L110 84 L116 96 L123 103 L130 96 L132 83 L133 82 L132 93 Q130 103 126 107 L125 121Z", "leatherLight", False),
        line("M119 113 L125 113 M119 117 L125 117 M120 121 L125 121", "rust", 1.3),
        path("M102 84 L110 83 L112 88 L104 89Z", "amber", width=1.2),
        path("M128 80 L136 81 L135 86 L128 85Z", "amber", width=1.2),
    ]
    art += [line("M107 86 Q116 102 132 83", "rust", 1.9),
            path("M115 96 L121 94 L124 99 L118 103Z", "leatherShade", width=1.3)]
    art += [
        path("M119 106 Q121 103 125 106 L128 109 L127 116 Q124 120 120 117 L117 112Z", "skin", width=2.0),
        line("M122 108 L126 110 M121 112 L126 114", "skinShade", 1.3),
    ]
    return '<g id="slingshot" data-pivot="123 112" transform="translate(0 17)">\n' + "\n".join(art) + "\n</g>"


def forward_slingshot(pose: str) -> str:
    # Both fork attachments bracket the immutable gameplay muzzle at (80,108).
    pouch_y = {"draw_half": 125, "draw": 139, "release": 108}[pose]
    art = [
        path("M78 142 L78 123 Q68 120 64 112 L61 103 Q60 98 65 98 Q69 98 71 108 L74 113 L80 117 L86 113 L89 108 L91 101 Q92 96 97 99 L98 109 Q94 120 84 124 L84 141 Q82 147 78 142Z", "leather", width=2.6),
        path("M81 141 L81 122 Q71 118 68 110 L65 103 L66 102 L72 114 L80 120 L89 115 L94 103 L96 102 L94 110 Q91 120 83 123 L82 141Z", "leatherLight", False),
        line("M78 130 L84 130 M78 135 L84 135 M79 140 L83 140", "rust", 1.3),
        path("M62 105 L69 104 L71 110 L63 112Z", "amber", width=1.2),
        path("M91 104 L98 106 L97 112 L89 110Z", "amber", width=1.2),
        line("M64 107 L68 106 M92 106 L96 107", "amberLight", 1.3),
    ]
    if pose == "draw":
        art += [
            line("M66 108 L80 139 L94 108", "rust", 2.1),
            line("M66 107.4 L80 138.4 L94 107.4", "amberLight", 0.75),
        ]
    elif pose == "draw_half":
        art += [
            line("M66 108 Q71 119 80 125 Q89 118 94 108", "rust", 2.1),
            line("M66 107.4 Q71 118.4 80 124.4 Q89 117.4 94 107.4", "amberLight", 0.75),
        ]
    else:
        art += [
            line("M66 108 L94 108", "rust", 2.0),
            line("M67 107.4 L93 107.4", "amberLight", 0.75),
        ]
    art += [
        path("M76 126 Q79 123 84 125 L88 130 Q87 136 82 136 L77 133 L74 130Z", "skinShade", width=2.0),
        line("M79 127 L84 129 M78 130 L84 132", "skin", 1.3),
    ]
    if pose in ("draw_half", "draw"):
        art += [
            path(f"M75 {pouch_y - 3} Q80 {pouch_y - 7} 85 {pouch_y - 3} L85 {pouch_y + 3} Q80 {pouch_y + 7} 75 {pouch_y + 3}Z", "leatherShade", width=1.6),
            path(f"M77 {pouch_y - 3} Q80 {pouch_y - 5} 83 {pouch_y - 1} L82 {pouch_y + 2} L77 {pouch_y + 1}Z", "amber", False),
            path(f"M73 {pouch_y - 2} Q76 {pouch_y - 5} 79 {pouch_y - 4} L78 {pouch_y} L84 {pouch_y + 1} Q87 {pouch_y + 2} 85 {pouch_y + 5} L77 {pouch_y + 6} Q72 {pouch_y + 5} 72 {pouch_y + 1}Z", "skin", width=1.8),
            line(f"M75 {pouch_y + 1} L78 {pouch_y + 3} M79 {pouch_y + 3} L83 {pouch_y + 3}", "skinShade", 1.2),
        ]
    else:
        art += [path("M77 105 Q80 103 83 105 L83 111 Q80 113 77 111Z", "leatherShade", width=1.3),
                line("M79 105 L81 105", "leatherLight", 1.0)]
    return (
        '<g id="slingshot" data-pivot="80 130" data-muzzle="80 108" '
        'data-fork-left="66 108" data-fork-right="94 108" '
        f'data-pouch="80 {pouch_y}" data-pull-distance="{pouch_y - 108}">\n'
        + "\n".join(art) + "\n</g>"
    )


def render_pose(pose: str) -> str:
    upper = [cape(), coat(), bag()]
    if pose == "idle":
        upper.append(idle_arms())
    else:
        upper.append(aiming_arms(pose))
    upper += [head(pose in ("draw", "draw_half")), scarf(),
              idle_slingshot() if pose == "idle" else forward_slingshot(pose)]
    css = "\n".join(f".c-{name}{{fill:{color};}}" for name, color in PALETTE.items())
    muzzle = 'data-muzzle="80 108" ' if pose != "idle" else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="192" viewBox="0 0 160 192" '
        'data-anchor="80 108" ' + muzzle + 'data-facing="front" data-codeart="storybook-hero" '
        'stroke-linecap="round" stroke-linejoin="round">\n'
        '<title>Forest slingshot adventurer: ' + pose + '</title>\n'
        '<desc>Authored vector pose. Shared root 80,108; planted soles at 174. No image model.</desc>\n'
        '<style>' + css + '</style>\n'
        + legs() + "\n" + group("upper-body", upper, "80 140") + "\n</svg>\n"
    )


def main() -> None:
    for pose in ("idle", "draw_half", "draw", "release"):
        svg = render_pose(pose)
        root = ET.fromstring(svg)
        assert root.attrib["data-anchor"] == "80 108"
        (ROOT / f"hero_{pose}.svg").write_text(svg, encoding="utf-8")
        if pose != "idle":
            assert root.attrib["data-muzzle"] == "80 108"
        print(f"hero_{pose}.svg: 160x192, anchor=(80,108), planted feet y=174")


if __name__ == "__main__":
    main()
