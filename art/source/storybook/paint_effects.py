"""Author static elemental icons, particles and impact brushwork."""

from pathlib import Path


SOURCE = Path(__file__).resolve().parent


def write_svg(
    name: str,
    art: str,
    size: tuple[int, int] = (96, 96),
    anchor: tuple[int, int] = (48, 48),
    definitions: str = "",
) -> None:
    width, height = size
    document = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'data-codeart="storybook-element-{name}" '
        f'data-anchor="{anchor[0]} {anchor[1]}">'
        f'<defs>{definitions}</defs>'
        '<g stroke-linecap="round" stroke-linejoin="round">'
        f'{art}</g></svg>\n'
    )
    (SOURCE / f"fx_{name}.svg").write_text(document, encoding="utf-8")


def fire() -> str:
    return """
<circle cx="48" cy="52" r="40" fill="url(#fire-halo)"/>
<path d="M48 8 C50 24 62 27 65 39 C73 33 76 24 77 21 C88 44 88 67 75 81 C63 94 38 92 22 79 C9 67 12 51 23 35 C23 47 29 49 33 44 C39 33 35 22 48 8Z" fill="#db743f" stroke="#995538" stroke-width="2.2"/>
<path d="M47 21 C52 37 61 37 57 49 C67 45 72 40 75 35 C80 52 79 69 66 79 C54 88 32 82 25 70 C20 60 29 51 35 44 C33 59 43 64 47 53 C53 41 42 36 47 21Z" fill="#f2ad50"/>
<path d="M48 40 C57 55 61 52 64 62 C69 57 71 54 72 51 C75 66 66 78 54 82 C38 85 30 71 38 60 C40 72 45 69 48 59 C51 53 48 48 48 40Z" fill="#ffdc84"/>
<path d="M49 55 C54 62 61 65 57 73 C52 80 42 77 42 70 C43 67 47 62 49 55Z" fill="#fff7dc"/>
<path d="M23 55 C18 62 20 71 28 77 M72 64 Q70 74 64 77" fill="none" stroke="#ffd488" stroke-width="2.2"/>
<path d="M16 25 Q18 31 14 34 Q10 31 16 25Z M84 68 Q88 73 84 77 Q80 74 84 68Z" fill="#eaa151"/>
<path d="M18 80 L14 85 M79 15 L83 10" fill="none" stroke="#f2bc66" stroke-width="2.4"/>
"""


def ice() -> str:
    return """
<circle cx="48" cy="48" r="40" fill="url(#ice-halo)"/>
<path d="M14 57 C17 48 25 48 28 54 C34 50 42 53 42 61 C47 65 44 74 34 74 C25 78 14 72 14 66 C10 63 11 59 14 57Z M64 28 C70 23 77 27 77 32 C85 31 89 38 84 44 C83 51 72 53 67 46 C58 48 57 35 64 28Z" fill="#c6e4e5" fill-opacity="0.42"/>
<path d="M47 7 L73 30 L69 63 L49 88 L25 66 L21 34Z" fill="#7cbfce" stroke="#527d91" stroke-width="2.1"/>
<path d="M47 7 L45 43 L21 34Z" fill="#def3eb"/>
<path d="M47 7 L73 30 L45 43Z" fill="#f7f9e6"/>
<path d="M21 34 L45 43 L49 88 L25 66Z" fill="#a5dce0"/>
<path d="M45 43 L73 30 L69 63 L49 88Z" fill="#5f9db9"/>
<path d="M45 43 L62 63 L49 88Z" fill="#c4e8e4"/>
<path d="M47 14 L46 35 M28 40 L30 60 M49 51 L50 75" fill="none" stroke="#fffbed" stroke-width="2.8"/>
<path d="M47 7 L73 30 L69 63 L49 88 L25 66 L21 34Z" fill="none" stroke="#527d91" stroke-width="2.1"/>
<path d="M14 27 L20 33 L17 44 L10 37Z M79 57 L86 64 L82 76 L75 67Z" fill="#bee6e6" stroke="#78acbf" stroke-width="1.4"/>
<path d="M14 28 L13 36 L20 33 M79 59 L78 65 L85 64" fill="none" stroke="#f2f8e5" stroke-width="1.4"/>
<path d="M9 62 L15 62 M12 59 L12 65 M80 15 L87 15 M83.5 11.5 L83.5 18.5" fill="none" stroke="#dceee6" stroke-width="1.6"/>
"""


def storm() -> str:
    return """
<circle cx="48" cy="49" r="40" fill="url(#storm-halo)"/>
<path d="M19 42 C22 26 33 18 49 21 C67 18 82 35 77 54 C79 70 66 82 48 79 C31 83 16 69 18 52Z" fill="#9784bd" stroke="#726293" stroke-width="1.9"/>
<path d="M25 41 C28 28 45 24 57 29 C69 34 73 47 67 60 C64 72 49 74 38 68 C27 65 20 53 25 41Z" fill="#baa5d4"/>
<path d="M31 34 C35 27 48 26 55 29 C47 29 40 34 36 42 C29 45 27 39 31 34Z" fill="#e0d3e9"/>
<path d="M33 43 C43 38 52 36 66 45 C73 51 65 64 55 66 C42 71 34 62 30 54 C33 53 36 48 33 43Z" fill="#d5c4e3"/>
<path d="M40 38 L50 42 L45 50 L59 46 L52 58 L62 59 M38 56 L47 61 L58 54" fill="none" stroke="#fff4d1" stroke-width="3.3"/>
<path d="M41 38 L50 42 L45 50 L59 46 L52 58 L62 59" fill="none" stroke="#fffbed" stroke-width="1.25"/>
<path d="M18 39 L9 37 L14 28 L7 26 M77 34 L85 25 L80 20 L88 14 M77 64 L88 68 L84 76 L90 81 M22 70 L15 77 L21 85" fill="none" stroke="#b298d5" stroke-width="3.1"/>
<path d="M18 39 L9 37 L14 28 M77 34 L85 25 L80 20 M77 64 L88 68 L84 76 M22 70 L15 77" fill="none" stroke="#f8f0d4" stroke-width="1.2"/>
<path d="M30 16 Q45 11 57 16 M81 44 Q85 53 79 60 M58 85 Q44 89 35 83" fill="none" stroke="#d2bcdf" stroke-width="2.0"/>
"""


def spark() -> str:
    return """
<path d="M48 8 Q52 39 59 42 L88 48 L60 55 Q53 63 48 88 Q43 63 36 55 L8 48 L35 42 Q43 35 48 8Z" fill="#e3c7df" stroke="#a183a5" stroke-width="1.5"/>
<path d="M48 24 L52 44 L73 48 L52 52 L48 73 L44 52 L24 48 L44 44Z" fill="#fff8dd"/>
<path d="M20 19 L27 26 M72 21 L66 27 M72 72 L78 78 M25 72 L19 78" fill="none" stroke="#f1dfb8" stroke-width="2.0"/>
"""


def impact() -> str:
    return """
<circle cx="64" cy="64" r="48" fill="url(#impact-halo)"/>
<path d="M61 16 L70 42 L84 27 L81 48 L109 39 L89 60 L114 68 L86 74 L103 96 L79 86 L75 115 L62 89 L45 105 L48 83 L20 93 L40 72 L14 62 L43 54 L26 31 L51 42Z" fill="#edbc77" fill-opacity="0.52"/>
<path d="M63 27 L68 49 L82 37 L77 56 L100 48 L83 63 L103 69 L79 72 L94 89 L75 81 L72 103 L63 82 L49 93 L53 76 L31 81 L47 67 L27 62 L50 56 L38 41 L56 51Z" fill="#ffdfa0" fill-opacity="0.91"/>
<path d="M64 42 L69 58 L84 54 L74 65 L85 75 L68 73 L63 89 L58 72 L42 77 L52 64 L42 54 L59 57Z" fill="#fff9e4"/>
<path d="M29 19 L35 28 M98 20 L93 30 M108 103 L99 96 M20 107 L31 99 M12 40 L23 44 M105 13 L101 20" fill="none" stroke="#ffd58b" stroke-width="2.1"/>
<path d="M44 17 Q54 11 64 13 M110 51 Q117 61 112 71 M81 111 Q67 119 57 113 M15 73 Q11 62 17 54" fill="none" stroke="#f2c48c" stroke-width="1.4" stroke-opacity="0.58"/>
"""


def halo(identifier: str, center: str, edge: str) -> str:
    return (
        f'<radialGradient id="{identifier}">'
        f'<stop stop-color="{center}" stop-opacity="0.43"/>'
        f'<stop offset="0.56" stop-color="{center}" stop-opacity="0.18"/>'
        f'<stop offset="1" stop-color="{edge}" stop-opacity="0"/>'
        '</radialGradient>'
    )


def build() -> None:
    write_svg("fire", fire(), definitions=halo("fire-halo", "#ffc974", "#e68a4f"))
    write_svg("ice", ice(), definitions=halo("ice-halo", "#c8eced", "#83b5cb"))
    write_svg("storm", storm(), definitions=halo("storm-halo", "#d4b7e9", "#8e73b4"))
    write_svg("spark", spark())
    write_svg(
        "impact",
        impact(),
        (128, 128),
        (64, 64),
        halo("impact-halo", "#ffda94", "#f6cb8e"),
    )
    print("Authored four elemental motifs and impact brushwork.")


if __name__ == "__main__":
    build()
