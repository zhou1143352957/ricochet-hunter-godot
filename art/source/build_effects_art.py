"""Author the original painted silhouettes used by batched combat effects."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "assets" / "effects"

FLAME = """
<path d="M72 8C73 28 100 40 105 62C112 85 100 111 76 119C46 128 19 111 18 86C17 63 33 51 41 34C41 49 48 57 56 57C69 46 76 26 72 8Z" fill="#C65F3E"/>
<path d="M72 13C73 32 98 46 101 67C105 87 95 107 74 114C49 122 24 107 23 86C22 69 33 56 39 48C42 58 49 64 57 63C72 50 78 34 72 13Z" fill="#EE9450"/>
<path d="M72 13C77 32 71 48 57 63C49 64 42 58 39 48C33 56 22 69 23 86C23 102 38 113 54 117C44 108 41 99 44 87C47 73 64 64 72 53C82 37 77 25 72 13Z" fill="#FFC16E"/>
<path d="M91 52C104 72 103 91 92 104C85 113 74 116 64 117C77 103 87 88 91 72C93 64 93 58 91 52Z" fill="#DB7C45"/>
<path d="M66 61C66 75 82 80 82 95C82 108 72 116 59 114C44 112 34 103 37 89C39 81 44 75 49 71C47 82 51 88 56 90C63 81 68 72 66 61Z" fill="#FFE6A0"/>
<path d="M62 89C65 96 72 101 69 109C66 115 56 115 51 110C46 105 48 99 52 96C53 102 57 104 60 104C64 100 63 95 62 89Z" fill="#FFF5D1"/>
<path d="M29 81C28 91 32 99 40 105" fill="none" stroke="#FFD591" stroke-width="3" stroke-linecap="round"/>
<path d="M81 41C85 46 88 52 89 57" fill="none" stroke="#F8B567" stroke-width="2" stroke-linecap="round"/>
"""

BOLT = """
<path d="M79 7L29 69Q26 73 31 75L53 77L40 119Q38 124 43 121L106 57Q110 53 104 52L78 51L95 11Q97 7 92 7Z" fill="#7776AE"/>
<path d="M80 12L35 69L60 72L47 111L101 57L71 56L88 12Z" fill="#ADA3DB"/>
<path d="M80 12L35 69L60 72L47 111L72 66L53 65L86 12Z" fill="#E2DCF2"/>
<path d="M71 56L101 57L47 111L72 66Z" fill="#918AC5"/>
<path d="M80 17L47 62L59 63L53 71L65 72L55 95L82 62L66 61L79 41Z" fill="#FFF4D5"/>
<path d="M42 65L50 54M75 79L88 65" fill="none" stroke="#F8F1D7" stroke-width="2.5" stroke-linecap="round"/>
"""


def write_art(name: str, body: str) -> None:
    source = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" '
        'viewBox="0 0 128 128">\n'
        + body.strip()
        + "\n</svg>\n"
    )
    (OUTPUT / f"{name}.svg").write_text(source, encoding="utf-8")


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_art("flame", FLAME)
    write_art("bolt", BOLT)
    print("Authored two original 256px effect illustrations.")
