"""Author repeatable reflection strokes for the river's moving paint layer."""

from pathlib import Path


SOURCE = Path(__file__).resolve().parent
WIDTH = 256
HEIGHT = 96


def build() -> None:
    reflections = """
<path d="M-18 16 C4 12 18 18 36 16 C50 14 58 10 78 12 C93 14 103 18 122 16 C141 13 157 13 170 16 C187 19 204 12 224 13 C242 14 251 18 274 16" fill="none" stroke="#d9efd9" stroke-width="2.2" stroke-opacity="0.42"/>
<path d="M9 18 C29 22 40 18 58 17 M105 17 C119 20 130 17 138 17 M204 16 C216 19 231 17 242 16" fill="none" stroke="#f6f1cc" stroke-width="0.85" stroke-opacity="0.74"/>
<path d="M27 34 C42 29 57 31 73 35 C62 35 44 37 27 34Z M135 37 C154 32 178 32 195 36 C181 40 149 41 135 37Z M221 31 C240 30 258 31 268 34 C251 37 235 37 221 31Z" fill="#aedcca" fill-opacity="0.28"/>
<path d="M-20 49 C0 53 14 46 33 48 C52 50 64 54 82 51 C103 48 118 45 137 49 C158 54 171 50 190 47 C211 44 221 49 237 51 C252 52 265 49 276 49" fill="none" stroke="#ecf2d8" stroke-width="1.4" stroke-opacity="0.53"/>
<path d="M46 52 C54 55 68 54 76 52 M126 51 C142 56 153 54 164 53 M224 53 L239 54" fill="none" stroke="#fff4d7" stroke-width="0.8" stroke-opacity="0.48"/>
<path d="M8 69 C22 65 39 65 49 68 C38 71 18 71 8 69Z M78 75 C102 67 122 68 143 73 C121 78 98 78 78 75Z M177 68 C194 62 214 65 224 69 C210 73 188 72 177 68Z" fill="#c0e5ce" fill-opacity="0.24"/>
<path d="M-18 84 C3 80 16 86 31 85 C54 82 67 79 86 83 C106 86 119 86 137 82 C154 78 165 82 186 84 C207 87 222 79 244 81 C259 82 264 85 274 84" fill="none" stroke="#c9e9d1" stroke-width="1.8" stroke-opacity="0.42"/>
<path d="M14 84 L30 83 M65 82 L76 82 M173 84 C179 86 190 87 198 84" fill="none" stroke="#fff4d7" stroke-width="0.7" stroke-opacity="0.62"/>
"""
    tiles = "".join(
        f'<g transform="translate({offset} 0)">{reflections}</g>'
        for offset in [-WIDTH, 0, WIDTH]
    )
    document = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        'data-codeart="storybook-river-reflections">'
        '<g stroke-linecap="round" stroke-linejoin="round">'
        + tiles
        + '</g></svg>\n'
    )
    (SOURCE / 'water_flow.svg').write_text(document)
    print('Authored the repeatable river reflection strokes.')


if __name__ == '__main__':
    build()
