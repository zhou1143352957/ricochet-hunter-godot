"""Draw the matching paper, jade and amber interface surfaces."""
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).resolve().parent / 'ui'
OUTPUT = PROJECT / 'assets/ui'
SOURCE.mkdir(exist_ok=True)


def write(name: str, width: int, height: int, body: str) -> None:
    text = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" data-codeart="storybook"><g stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
    (SOURCE / f'{name}.svg').write_text(text)
    (OUTPUT / f'{name}.svg').write_text(text)


def surface(name: str, fill: str, shade: str, edge: str, selected: bool = False, state: str = '') -> None:
    y = 4 if state == 'pressed' else 0
    stroke = '#e6bf79' if selected else edge
    body = f'''<path d="M23 8 Q11 8 8 22 L7 102 Q9 119 24 121 L231 120 Q249 117 249 101 L249 25 Q248 10 232 8Z" fill="{shade}" stroke="{edge}" stroke-width="1.8"/>
<g transform="translate(0 {y})"><path d="M23 6 Q12 5 8 20 L7 93 Q8 111 25 113 L231 112 Q246 110 249 92 L248 23 Q246 7 232 6Z" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
<path d="M24 13 Q15 13 15 24 M16 29 L15 79 M28 15 L224 15 Q239 15 240 28" fill="none" stroke="#fff4d7" stroke-opacity="0.38" stroke-width="1.6"/>
<path d="M21 101 Q95 105 151 101 L229 102" fill="none" stroke="{shade}" stroke-opacity="0.55" stroke-width="1.4"/>
<path d="M22 25 Q26 20 32 22 Q28 29 22 25Z M229 90 Q234 88 236 94 Q231 98 229 90Z" fill="#fff4d7" fill-opacity="0.12"/></g>'''
    if selected:
        body += '<path d="M26 21 L230 21 M26 99 L230 99" stroke="#e7c582" stroke-width="1.1" opacity="0.7"/>'
    write('surface_' + name, 256, 128, body)


def build() -> None:
    styles = {
        'primary': ('#6b9276', '#496e5b', '#354f49'),
        'secondary': ('#f1e7cd', '#d1d4b4', '#7c937a'),
        'panel': ('#f2e9d1', '#bec7aa', '#758f79'),
        'hud': ('#f0e7cd', '#cbd0ae', '#789077'),
        'icon': ('#e5e2c1', '#b6c4a5', '#728c74'),
        'number': ('#75957b', '#53705f', '#4d6b5b'),
        'row': ('#f0e7ce', '#ccd1b2', '#91a38a'),
        'row_selected': ('#d8dfba', '#a8ba94', '#6d8b70'),
        'fire': ('#e1b281', '#c28d65', '#977353'),
        'ice': ('#b7d6cd', '#80b1b3', '#678f95'),
        'storm': ('#d1c4dc', '#ad97bd', '#8b7399'),
    }
    for name, (fill, shade, edge) in styles.items():
        surface(name, fill, shade, edge, name in ['row_selected', 'fire', 'ice', 'storm'])
        for state in ['hover', 'pressed']:
            surface(name + '_' + state, fill, shade, edge, name in ['row_selected', 'fire', 'ice', 'storm'], state)
    for element in ['fire', 'ice', 'storm']:
        surface(element + '_quiet', '#e9e5ce', '#cbd0b4', '#98a88d')
    surface('disabled', '#d7dac5', '#b8c2ac', '#99aa96')
    write('emblem', 96, 96, '<path d="M48 7 C64 8 83 21 84 44 C85 68 69 84 48 89 C27 84 11 68 12 44 C13 21 32 8 48 7Z" fill="#d5dbb6" stroke="#6f8d70" stroke-width="2.4"/><path d="M48 16 C62 17 75 29 75 45 C76 61 65 74 48 80 C31 74 20 61 21 45 C21 29 34 17 48 16Z" fill="#f2e9cc" stroke="#a4b18a" stroke-width="1.3"/><path d="M48 69 C47 58 46 44 50 27" fill="none" stroke="#577c62" stroke-width="2.2"/><path d="M47 51 C28 51 26 39 28 32 C41 30 50 38 47 51Z" fill="#91b58e" stroke="#577c62" stroke-width="1.5"/><path d="M49 45 C66 43 71 34 68 24 C52 25 45 33 49 45Z" fill="#b7ce9c" stroke="#577c62" stroke-width="1.5"/><path d="M31 37 L45 47 M65 29 L51 41" fill="none" stroke="#dee6b8" stroke-width="1.8"/><path d="M48 56 L53 64 L48 72 L43 64Z" fill="#e9b66d" stroke="#9c805c" stroke-width="1.5"/>')
    write('heart', 48, 48, '<path d="M24 42 C20 36 5 29 5 17 C5 6 18 4 24 14 C30 4 43 6 43 17 C43 29 28 36 24 42Z" fill="#d78d79" stroke="#986858" stroke-width="2.2"/><path d="M10 17 C10 12 16 10 19 14" fill="none" stroke="#f6d5ab" stroke-width="3.4"/><path d="M27 35 Q34 31 38 23" fill="none" stroke="#b57669" stroke-width="2.2"/>')
    write('star', 48, 48, '<path d="M24 5 L30 17 L43 20 L33 30 L35 43 L24 37 L12 43 L14 30 L4 20 L18 17Z" fill="#e7bb73" stroke="#987756" stroke-width="2.1"/><path d="M24 11 L27 21 L36 22 L27 26 L24 36 L21 27 L11 22 L21 21Z" fill="#fae8af"/>')
    write('sound', 48, 48, '<path d="M8 19 L17 19 L28 10 L28 38 L17 29 L8 29Z" fill="#7d9c81" stroke="#435e53" stroke-width="2.4"/><path d="M33 17 Q40 24 33 31 M37 11 Q49 24 37 37" fill="none" stroke="#597867" stroke-width="2.4"/>')
    write('mute', 48, 48, '<path d="M8 19 L17 19 L28 10 L28 38 L17 29 L8 29Z" fill="#a5b6a0" stroke="#687f6c" stroke-width="2.4"/><path d="M34 18 L43 30 M43 18 L34 30" fill="none" stroke="#a5775d" stroke-width="2.8"/>')
    write('pause', 48, 48, '<path d="M13 11 Q18 9 19 13 L19 36 Q16 39 12 36 L12 14Z M30 11 Q35 9 36 13 L36 36 Q33 39 29 36 L29 14Z" fill="#6f9278" stroke="#466452" stroke-width="2"/><path d="M15 15 L15 31 M32 15 L32 31" stroke="#c3d5ab" stroke-width="1.6"/>')
    write('back', 48, 48, '<path d="M28 11 L15 24 L28 37" fill="none" stroke="#536f5a" stroke-width="4"/><path d="M16 24 L38 24" stroke="#536f5a" stroke-width="4"/>')
    write('slider_knob', 32, 32, '<path d="M16 3 C24 2 29 9 28 17 C29 25 23 30 15 29 C6 29 3 23 3 15 C3 7 8 3 16 3Z" fill="#e5bd7e" stroke="#897252" stroke-width="2"/><path d="M10 9 Q16 5 22 10" fill="none" stroke="#fff0c8" stroke-width="2.4"/>')
    write('flourish', 280, 18, '<path d="M39 11 Q87 13 110 9 M169 9 Q202 13 243 11" fill="none" stroke="#5d7e62" stroke-width="1.2"/><path d="M112 11 Q118 2 131 4 Q125 13 112 11Z M151 4 Q165 2 170 11 Q157 13 151 4Z" fill="#c4d39f" stroke="#678263" stroke-width="1"/><path d="M141 4 L145 9 L141 14 L137 9Z" fill="#e7b975" stroke="#8f7856" stroke-width="1"/>')
    for element in ['fire', 'ice', 'storm']:
        text = (Path(__file__).resolve().parent / f'fx_{element}.svg').read_text()
        (SOURCE / f'{element}.svg').write_text(text)
        (OUTPUT / f'{element}.svg').write_text(text)
    print('Authored the illustrated interface skins and icons.')


if __name__ == '__main__':
    build()
