"""Author the small, readable illustrated combat motifs."""
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
OUTLINE = '#354f49'


def svg(name: str, art: str) -> None:
    root = f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96" data-codeart="storybook" data-anchor="48 48"><g stroke-linecap="round" stroke-linejoin="round">{art}</g></svg>'
    (SOURCE / f'fx_{name}.svg').write_text(root)


def build() -> None:
    svg('fire', '''
<path d="M48 10 C52 27 67 25 65 42 C74 38 77 31 78 27 C90 49 87 71 73 82 C58 94 33 90 21 75 C10 59 20 43 30 31 C28 46 33 49 36 47 C40 32 33 25 48 10Z" fill="#d7824c" stroke="#835647" stroke-width="2.5"/>
<path d="M47 24 C50 35 60 38 56 52 C65 49 69 45 72 40 C77 57 76 72 63 79 C48 88 29 78 28 65 C25 55 34 52 39 43 C38 59 43 61 46 53 C52 42 45 38 47 24Z" fill="#efbf73"/>
<path d="M49 47 C55 57 60 57 60 66 C65 60 66 61 66 63 C65 76 58 80 49 80 C36 79 35 67 43 60 C42 68 46 67 49 47Z" fill="#fff4d7"/>
<path d="M30 64 C26 68 29 77 36 79" fill="none" stroke="#f4d598" stroke-width="2.4"/>
''')
    svg('ice', '''
<path d="M48 7 L76 33 L73 67 L48 89 L22 67 L20 33Z" fill="#92c5ca" stroke="#4c7782" stroke-width="2.4"/>
<path d="M48 7 L45 42 L20 33Z" fill="#d4e8d9"/>
<path d="M48 7 L76 33 L45 42Z" fill="#ecf3db"/>
<path d="M45 42 L48 89 L22 67 L20 33Z" fill="#90c6cd"/>
<path d="M45 42 L76 33 L73 67 L48 89Z" fill="#5d9eaf"/>
<path d="M45 42 L48 89 L63 62Z" fill="#b7ded8"/>
<path d="M48 15 L46 36 M29 36 L30 61 M47 51 L49 75" fill="none" stroke="#fff4d7" stroke-width="3.1"/>
<path d="M48 7 L76 33 L73 67 L48 89 L22 67 L20 33Z" fill="none" stroke="#4c7782" stroke-width="2.4"/>
''')
    svg('storm', '''
<path d="M53 6 L22 52 L44 52 L33 91 L76 39 L52 39 L67 6Z" fill="#ab91c4" stroke="#655783" stroke-width="2.5"/>
<path d="M55 15 L32 47 L52 45 L42 71 L65 45 L48 45 L58 15Z" fill="#fff0cd"/>
<path d="M15 29 L18 21 L21 28 L28 31 L20 33 L17 39 L15 34 L9 31Z M78 71 L82 64 L85 71 L91 74 L84 77 L82 84 L79 78 L72 75Z" fill="#dccce0" stroke="#7b6995" stroke-width="1.5"/>
''')
    svg('spark', '''
<path d="M48 9 Q51 39 60 42 L88 48 L61 54 Q53 59 48 87 Q43 58 36 54 L8 48 L35 42 Q43 36 48 9Z" fill="#dcc3dc" stroke="#90749f" stroke-width="1.8"/>
<path d="M48 25 L52 44 L71 48 L52 52 L48 71 L44 52 L25 48 L44 44Z" fill="#fff4d7"/>
''')


if __name__ == '__main__':
    build()
    print('Authored four illustrated combat motifs.')
