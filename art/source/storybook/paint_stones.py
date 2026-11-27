"""Author stackable fieldstone courses with distinct, interlocking rocks."""

from pathlib import Path


SOURCE = Path(__file__).resolve().parent
STYLES = """
.stone{fill:url(#stone-wash);stroke:#59726a;stroke-width:1.25;}
.light{fill:#dedfc1;stroke:none;}
.face{fill:#b5c5ae;stroke:none;}
.shade{fill:#829c90;stroke:none;}
.moss{fill:#87ab78;stroke:none;}
.moss-light{fill:#b4c695;stroke:none;}
.mark{fill:none;stroke:#91a698;stroke-width:0.9;}
.rim{fill:none;stroke:#edf0d4;stroke-width:0.85;}
"""


def document(name: str, art: str, size: tuple[int, int]) -> str:
    width, height = size
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'data-codeart="storybook-fieldstone-{name}" '
        f'data-anchor="{width // 2} {height // 2}">'
        f'<defs><style>{STYLES}</style>'
        '<linearGradient id="stone-wash" x1="0" y1="0" x2="0.9" y2="1">'
        '<stop stop-color="#d1d6b8"/>'
        '<stop offset="0.55" stop-color="#bac6ad"/>'
        '<stop offset="1" stop-color="#95aa9b"/>'
        '</linearGradient></defs>'
        '<g stroke-linecap="round" stroke-linejoin="round">'
        f'{art}</g></svg>\n'
    )


def cap() -> str:
    return """
<g data-rock="left-cap">
 <path class="stone" d="M4 11 L8 6 Q13 3 18 6 L25 9 L26 17 L22 24 L12 25 L4 22 L3 15Z"/>
 <path class="light" d="M5 11 L9 7 Q14 5 18 7 L24 10 L19 14 L10 15Z"/>
 <path class="face" d="M5 12 L10 16 L19 15 L20 22 L12 24 L5 21Z"/>
 <path class="shade" d="M20 14 L25 10 L25 17 L21 23 L18 24Z"/>
 <path class="rim" d="M8 9 Q14 5 19 9"/>
 <path class="mark" d="M9 18 L13 19 L15 22"/>
</g>
<g data-rock="middle-cap">
 <path class="stone" d="M24 6 L29 3 L37 4 L43 8 L44 17 L39 25 L28 24 L23 19 L22 11Z"/>
 <path class="light" d="M24 7 L29 4 L37 5 L42 8 L36 12 L28 12 L23 10Z"/>
 <path class="face" d="M24 11 L29 13 L37 12 L36 21 L29 23 L24 18Z"/>
 <path class="shade" d="M37 12 L43 9 L43 17 L38 24 L34 24Z"/>
 <path class="rim" d="M28 6 L35 6 L38 8"/>
 <path class="mark" d="M29 14 L31 18 L29 21"/>
</g>
<g data-rock="right-cap">
 <path class="stone" d="M44 8 L51 5 L58 8 L61 14 L59 23 L50 25 L41 22 L40 14Z"/>
 <path class="light" d="M44 9 L51 6 L57 9 L60 13 L53 16 L46 14 L41 15Z"/>
 <path class="face" d="M42 16 L47 15 L53 17 L53 23 L49 24 L42 21Z"/>
 <path class="shade" d="M54 16 L60 14 L58 22 L51 24Z"/>
 <path class="rim" d="M47 9 L51 8 L55 10"/>
 <path class="mark" d="M47 17 L49 19 L46 22"/>
</g>
<path class="moss" d="M5 21 Q9 17 13 20 L15 22 L21 21 L20 24 L12 24 L5 23Z M44 9 Q48 6 52 8 L52 11 L47 11 L44 13Z"/>
<path class="moss-light" d="M7 21 Q10 19 13 21 L11 22 L7 23Z M46 9 L49 8 L50 10 L47 10Z"/>
"""


def course() -> str:
    return """
<g data-rock="left-course">
 <path class="stone" d="M5 8 L10 5 L19 6 L25 11 L24 24 L19 29 L9 28 L3 23 L3 14Z"/>
 <path class="light" d="M6 9 L10 6 L19 7 L24 11 L18 15 L11 13 L4 15Z"/>
 <path class="face" d="M4 16 L11 15 L18 17 L19 25 L13 27 L7 25 L4 22Z"/>
 <path class="shade" d="M19 16 L24 12 L23 24 L18 28 L15 28Z"/>
 <path class="rim" d="M9 9 L14 8 L19 10"/>
 <path class="mark" d="M8 18 L12 20 L10 23 M16 11 L17 15"/>
</g>
<g data-rock="middle-course">
 <path class="stone" d="M26 4 L32 2 L40 5 L44 11 L42 23 L36 28 L25 26 L22 18 L23 10Z"/>
 <path class="light" d="M26 5 L32 3 L39 6 L43 11 L34 14 L26 11 L24 10Z"/>
 <path class="face" d="M24 12 L33 15 L36 14 L35 23 L29 26 L25 24 L23 18Z"/>
 <path class="shade" d="M37 14 L43 12 L41 23 L36 27 L32 26Z"/>
 <path class="rim" d="M28 7 L32 5 L36 7"/>
 <path class="mark" d="M29 14 L28 19 L31 22"/>
</g>
<g data-rock="right-course">
 <path class="stone" d="M45 7 L53 5 L59 9 L61 17 L59 26 L53 29 L43 27 L40 20 L41 12Z"/>
 <path class="light" d="M45 8 L52 6 L58 10 L60 15 L53 17 L46 14 L42 14Z"/>
 <path class="face" d="M42 16 L47 15 L53 18 L54 25 L48 27 L43 24 L41 20Z"/>
 <path class="shade" d="M54 18 L60 16 L58 25 L53 28 L50 27Z"/>
 <path class="rim" d="M47 10 L51 8 L55 10"/>
 <path class="mark" d="M47 19 L50 22 L48 25"/>
</g>
<path class="moss" d="M27 24 L30 21 L34 22 L35 25 L40 23 L40 26 L35 27 L29 26Z M55 9 L58 10 L59 14 L56 16 L54 14Z"/>
<path class="moss-light" d="M29 23 L32 22 L33 24 L30 25Z M56 11 L58 12 L57 14 L55 14Z"/>
"""


def base() -> str:
    return """
<ellipse cx="32" cy="23.5" rx="29.5" ry="2.6" fill="#3f6554" fill-opacity="0.14"/>
<g data-rock="left-base">
 <path class="stone" d="M5 13 L10 9 L18 10 L23 15 L21 23 L11 25 L3 22 L3 17Z"/>
 <path class="light" d="M6 13 L10 10 L17 11 L22 15 L15 18 L8 16 L4 18Z"/>
 <path class="face" d="M5 19 L9 17 L16 19 L17 23 L10 24 L4 21Z"/>
 <path class="shade" d="M18 18 L22 16 L20 22 L15 24Z"/>
 <path class="mark" d="M9 18 L12 20 L11 22"/>
</g>
<g data-rock="middle-base">
 <path class="stone" d="M22 8 L27 4 L35 5 L40 12 L37 23 L27 25 L20 20 L19 13Z"/>
 <path class="light" d="M22 9 L27 5 L34 6 L39 12 L31 15 L24 12 L21 14Z"/>
 <path class="face" d="M21 16 L25 14 L32 17 L33 22 L27 24 L22 20Z"/>
 <path class="shade" d="M34 15 L39 13 L36 22 L31 24Z"/>
 <path class="rim" d="M26 8 L29 7 L33 9"/>
 <path class="mark" d="M27 15 L25 18 L28 21"/>
</g>
<g data-rock="right-base">
 <path class="stone" d="M40 10 L46 7 L54 9 L61 16 L60 22 L50 25 L39 23 L36 18Z"/>
 <path class="light" d="M41 11 L46 8 L54 10 L60 16 L51 18 L43 15 L38 17Z"/>
 <path class="face" d="M38 19 L44 16 L52 19 L52 23 L44 23 L40 22Z"/>
 <path class="shade" d="M54 18 L60 17 L59 22 L51 24Z"/>
 <path class="rim" d="M44 12 L49 11 L53 13"/>
 <path class="mark" d="M46 18 L48 20 L46 22"/>
</g>
<g data-rock="front-base-chip">
 <path class="stone" d="M31 20 L36 17 L42 19 L46 23 L42 26 L34 26 L29 23Z"/>
 <path class="light" d="M32 21 L36 18 L41 20 L44 23 L37 23Z"/>
 <path class="shade" d="M39 23 L44 24 L41 25 L34 25Z"/>
</g>
<path class="moss" d="M4 21 Q9 18 13 21 L13 23 L18 22 L19 24 L11 25 L5 23Z M41 23 L45 20 L49 20 L53 23 L57 22 L57 24 L49 25 L42 25Z"/>
<path class="moss-light" d="M6 21 Q10 20 12 22 L8 23Z M46 22 L48 21 L51 23 L47 24Z"/>
"""


def chip() -> str:
    return """
<ellipse cx="24" cy="27.5" rx="21" ry="2" fill="#3f6554" fill-opacity="0.12"/>
<g data-rock="large-chip">
 <path class="stone" d="M11 11 L17 5 L25 3 L31 8 L35 18 L29 26 L16 28 L8 23 L7 16Z"/>
 <path class="light" d="M12 12 L18 6 L24 4 L30 9 L26 16 L17 15 L9 18Z"/>
 <path class="face" d="M9 19 L18 17 L26 18 L24 25 L17 27 L10 23Z"/>
 <path class="shade" d="M28 16 L31 11 L34 18 L28 25 L22 26Z"/>
 <path class="rim" d="M17 10 L22 7 L25 8"/>
 <path class="mark" d="M17 18 L16 21 L19 24"/>
</g>
<g data-rock="right-chip">
 <path class="stone" d="M34 19 L39 15 L44 18 L45 24 L40 28 L31 27 L29 23Z"/>
 <path class="light" d="M34 20 L39 16 L43 19 L39 23 L32 24Z"/>
 <path class="shade" d="M40 23 L44 21 L44 24 L40 27 L35 26Z"/>
</g>
<g data-rock="left-chip">
 <path class="stone" d="M3 23 L7 19 L13 21 L15 26 L9 29 L3 28Z"/>
 <path class="light" d="M4 24 L7 20 L12 22 L11 25 L6 26Z"/>
 <path class="shade" d="M11 25 L14 26 L9 28 L4 27Z"/>
</g>
<g data-rock="front-chip">
 <path class="stone" d="M20 24 L24 21 L30 23 L32 27 L28 29 L21 29 L17 27Z"/>
 <path class="light" d="M20 25 L24 22 L29 24 L30 26 L23 27Z"/>
</g>
<path class="moss" d="M10 23 Q14 20 18 23 L20 26 L16 27 L10 25Z M27 10 L30 9 L32 12 L31 15 L28 14Z"/>
<path class="moss-light" d="M13 23 L16 22 L17 24 L14 25Z M28 11 L30 11 L30 13 L28 13Z"/>
"""


def build() -> None:
    assets = {
        "cap": (cap(), (64, 28)),
        "course": (course(), (64, 32)),
        "base": (base(), (64, 28)),
        "chip": (chip(), (48, 32)),
    }
    for name, (art, size) in assets.items():
        (SOURCE / f"stone_{name}.svg").write_text(
            document(name, art, size), encoding="utf-8"
        )
    print("Authored four modular fieldstone assets from independent, interlocking rocks.")


if __name__ == "__main__":
    build()
