"""Draw the woodland cast with authored SVG paths and shared registration."""

from pathlib import Path
import xml.etree.ElementTree as ET


DESTINATION = Path(__file__).resolve().parent
PALETTE = {
    "outline": "#354f49",
    "deep": "#395e55",
    "jade": "#5c9276",
    "sage": "#90b58e",
    "mint": "#c3d7ae",
    "paper": "#f2e9cc",
    "cream": "#fff4d7",
    "stone": "#bbc3a6",
    "stone-shadow": "#879d8f",
    "teal": "#668f99",
    "teal-shade": "#426d79",
    "amber": "#e9b66d",
    "terracotta": "#c97853",
    "rust": "#925445",
    "leaf-light": "#b8cf8c",
    "leaf-dark": "#4b8064",
    "wood-light": "#f2d293",
    "wood": "#cb965d",
    "wood-shadow": "#a56e4d",
    "stone-light": "#d9d9bd",
    "stone-deep": "#63867e",
    "eye": "#2e4843",
}


def svg_document(name: str, body: str, width: int = 128, height: int = 128,
                 outline_width: float = 2.6) -> str:
    styles = "".join(f".c-{key}{{fill:{color};}}" for key, color in PALETTE.items())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
 viewBox="0 0 {width} {height}" data-anchor="{width // 2} {height // 2}"
 data-codeart="woodland-{name}" data-facing="front-three-quarter">
 <defs>
  <style>{styles}</style>
  <linearGradient id="jade-wash" x1="0" y1="0" x2="0.86" y2="1">
   <stop stop-color="#afca90"/><stop offset="0.55" stop-color="#90b58e"/>
   <stop offset="1" stop-color="#65977c"/>
  </linearGradient>
  <linearGradient id="stone-wash" x1="0" y1="0" x2="0.85" y2="1">
   <stop stop-color="#d9d9bd"/><stop offset="0.56" stop-color="#bbc3a6"/>
   <stop offset="1" stop-color="#879d8f"/>
  </linearGradient>
  <linearGradient id="blue-stone" x1="0" y1="0" x2="0.82" y2="1">
   <stop stop-color="#a9c2b1"/><stop offset="0.51" stop-color="#84aaa1"/>
   <stop offset="1" stop-color="#63867e"/>
  </linearGradient>
  <linearGradient id="honey-wood" x1="0" y1="0" x2="1" y2="0.65">
   <stop stop-color="#e9b66d"/><stop offset="0.45" stop-color="#cb965d"/>
   <stop offset="1" stop-color="#a56e4d"/>
  </linearGradient>
 </defs>
 <g stroke="#354f49" stroke-width="{outline_width}" stroke-linecap="round" stroke-linejoin="round">
 {body}
 </g>
</svg>
'''


def sprout_eyes(blink: bool) -> str:
    if blink:
        return '''<path d="M37 70 Q44 76 50 70 M78 70 Q85 76 91 70"
         fill="none" stroke-width="2.7"/>'''
    return '''
    <path class="c-eye" d="M38 66 C35 67 35 75 39 78 C43 80 48 78 49 73 C50 68 44 63 38 66Z"/>
    <path class="c-eye" d="M82 65 C78 66 78 75 82 78 C86 80 91 77 92 72 C93 68 88 63 82 65Z"/>
    <path class="c-cream" d="M39 67 C38 68 38 71 40 72 C42 73 44 71 44 69 C43 67 41 66 39 67Z" stroke="none"/>
    <path class="c-cream" d="M82 67 C81 68 81 71 83 72 C85 73 87 71 87 69 C86 67 84 66 82 67Z" stroke="none"/>
    <path class="c-amber" d="M41 76 Q44 78 46 75 M84 76 Q87 78 89 75" fill="none" stroke="#e9b66d" stroke-width="1.4"/>
    '''


def sprout(blink: bool = False) -> str:
    return svg_document("sprout", f'''
    <path class="c-leaf-dark" d="M30 53 C16 52 9 41 11 29 C24 28 37 36 43 48 L40 55Z"/>
    <path class="c-jade" d="M87 53 C99 40 107 32 116 29 C120 42 111 53 99 57Z"/>
    <path class="c-mint" d="M14 33 C24 33 32 41 35 46 C24 44 17 39 14 33Z" stroke="none"/>
    <path d="M17 36 Q27 40 36 50 M109 36 Q102 43 94 50" fill="none" stroke="#395e55" stroke-width="1.4"/>
    <path class="c-leaf-dark" d="M60 40 C60 29 58 22 52 17 L56 14 C64 20 68 29 67 40Z"/>
    <path class="c-sage" d="M55 25 C45 25 34 20 33 10 C44 8 54 13 57 22Z"/>
    <path class="c-leaf-light" d="M60 26 C59 15 69 8 83 10 C82 19 74 27 63 30Z"/>
    <path d="M39 14 Q47 16 54 22 M76 14 Q67 17 63 25" fill="none" stroke="#5c9276" stroke-width="1.5"/>
    <path d="M33 43 C43 32 67 31 83 36 C100 40 106 55 107 67
     C115 78 110 89 103 96 C104 106 84 111 64 108
     C44 113 23 109 19 99 C12 89 19 82 19 72 C20 58 23 51 33 43Z"
     fill="url(#jade-wash)"/>
    <path class="c-jade" d="M21 83 C33 93 46 93 61 91 C79 96 98 89 109 82
     C106 101 95 107 73 107 C58 109 36 110 24 101Z" stroke="none"/>
    <path class="c-mint" d="M30 50 C39 38 58 37 68 40 C55 43 43 49 39 59
     C35 64 28 64 26 60 C25 57 27 53 30 50Z" stroke="none"/>
    <path class="c-leaf-light" d="M54 95 C61 98 77 98 86 95 C82 103 63 104 54 100Z" stroke="none"/>
    <path class="c-sage" d="M23 84 C14 82 11 89 16 94 C19 98 28 97 34 92Z"/>
    <path class="c-jade" d="M102 85 C113 80 117 88 112 94 C109 97 101 95 96 93Z"/>
    <path d="M19 88 L27 92 M108 88 L102 92" fill="none" stroke="#395e55" stroke-width="1.4"/>
    <path class="c-leaf-dark" d="M33 105 C32 108 31 112 36 114 C43 116 49 114 50 108
     M79 107 C80 112 87 115 94 112 C97 110 96 106 94 104"/>
    <path d="M36 58 Q41 53 48 58 M80 56 Q86 52 92 57" fill="none" stroke="#4b8064" stroke-width="2.0"/>
    {sprout_eyes(blink)}
    <path class="c-cream" d="M30 79 Q36 76 38 79 Q37 84 31 83Z M91 79 Q97 76 100 80 Q97 84 92 83Z" stroke="none"/>
    <path d="M53 84 Q64 92 76 83" fill="none" stroke-width="2.2"/>
    <path class="c-cream" d="M55 87 L56 91 Q60 92 61 88 M70 87 L71 90 Q74 89 74 85" stroke-width="1"/>
    <path d="M60 77 Q64 74 67 77" fill="none" stroke="#5c9276" stroke-width="1.2"/>
    <path class="c-leaf-light" d="M73 42 C77 43 79 46 78 48 C74 48 72 46 73 42Z
     M80 48 Q85 49 85 53 Q81 54 80 48Z" stroke="none"/>
    ''')


def stone_eyes(blink: bool) -> str:
    if blink:
        return '''<path d="M43 57 Q49 60 56 56 M73 56 Q79 60 85 57" fill="none" stroke-width="2.5"/>'''
    return '''
    <path class="c-eye" d="M42 51 C47 49 53 50 57 54 L55 61 C50 64 44 61 42 57Z"/>
    <path class="c-eye" d="M72 53 C76 49 83 50 86 53 L86 59 C82 63 77 63 73 59Z"/>
    <path class="c-amber" d="M46 54 Q50 53 53 56 L52 59 Q48 60 46 57Z M76 55 Q80 53 83 56 L82 59 Q78 60 76 57Z" stroke="none"/>
    <path class="c-cream" d="M47 54 L50 54 L49 56 L47 56Z M77 54 L80 54 L79 56 L77 56Z" stroke="none"/>
    '''


def stone_guard(blink: bool = False) -> str:
    return svg_document("moss-guard", f'''
    <path class="c-stone-deep" d="M30 94 C25 99 23 108 28 112 L45 113 C52 109 50 101 47 97Z"/>
    <path class="c-teal-shade" d="M80 96 C77 101 76 109 80 112 L98 112 C104 108 100 98 94 94Z"/>
    <path class="c-stone-shadow" d="M27 51 C20 51 15 58 17 68 L20 79 C19 82 14 89 17 95
     C20 101 30 102 35 96 L39 76 C39 62 36 54 27 51Z"/>
    <path class="c-stone-deep" d="M98 51 C108 53 112 62 109 72 L107 79
     C111 84 114 94 110 99 C103 103 97 101 94 94 L88 74 C87 61 90 54 98 51Z"/>
    <path class="c-stone-light" d="M20 60 Q23 55 28 57 L30 72 Q25 73 22 71Z" stroke="none"/>
    <path d="M22 84 Q27 86 29 84 M21 89 L24 94 M30 89 L30 96 M103 87 L100 97 M108 88 L107 96"
     fill="none" stroke="#63867e" stroke-width="1.4"/>
    <path d="M39 52 C50 44 74 43 86 51 C99 61 100 83 94 96
     C85 105 42 106 33 95 C27 80 28 62 39 52Z" fill="url(#stone-wash)"/>
    <path class="c-stone-shadow" d="M87 56 C95 65 98 84 91 94 C83 101 69 102 61 100
     C76 95 81 87 84 73Z" stroke="none"/>
    <path class="c-stone-light" d="M37 67 Q41 60 48 59 L47 81 Q39 84 35 79Z" stroke="none"/>
    <path class="c-jade" d="M34 84 C45 87 49 87 50 95 L47 102 L39 101 L33 94Z" stroke="none"/>
    <path d="M54 88 L52 96 L58 99 M78 86 L85 90 L83 96" fill="none" stroke="#879d8f" stroke-width="1.3"/>
    <path class="c-stone-deep" d="M53 75 C58 71 67 70 73 76 L75 86 C71 94 58 94 52 85Z" stroke-width="1.5"/>
    <path class="c-amber" d="M56 77 C61 73 66 73 69 77 C72 83 67 89 63 90
     C58 87 54 82 56 77Z" stroke-width="1.4"/>
    <path class="c-cream" d="M60 77 Q63 75 66 77 L63 83Z" stroke="none"/>
    <path d="M61 86 Q64 88 66 85" fill="none" stroke="#a56e4d" stroke-width="1.1"/>
    <path d="M39 33 C43 26 58 24 70 26 L84 30 C94 35 96 48 91 58
     C88 68 74 72 63 71 C50 72 36 66 34 56 C31 47 32 39 39 33Z" fill="url(#blue-stone)"/>
    <path class="c-stone-shadow" d="M84 35 Q95 44 90 57 Q82 65 71 67 L76 49Z" stroke="none"/>
    <path class="c-stone-light" d="M39 37 C43 32 55 31 62 33 L56 41 L39 45Z" stroke="none"/>
    <path class="c-leaf-dark" d="M34 36 C28 32 31 23 39 25 C41 17 53 19 56 23
     C63 15 72 20 75 24 C81 18 92 23 93 31 C101 35 92 42 84 39
     C77 43 70 35 66 37 C58 40 53 33 48 38 C42 39 39 34 34 36Z"/>
    <path class="c-sage" d="M35 29 C36 23 43 23 45 27 C50 21 55 25 59 28
     C65 22 71 24 73 30 C81 25 89 28 89 34 L80 34 L69 32 L59 33 L48 30Z" stroke="none"/>
    <path class="c-leaf-light" d="M42 21 C39 14 43 8 50 9 C52 15 49 20 46 23Z"/>
    <path class="c-mint" d="M48 20 C50 13 56 12 62 14 C61 20 55 24 49 23Z"/>
    <path d="M47 22 L47 15 M51 20 L57 17" fill="none" stroke="#5c9276" stroke-width="1.1"/>
    <path class="c-stone-deep" d="M38 43 L44 46 L43 51 M89 44 L84 46 L85 50" fill="none" stroke="#63867e" stroke-width="1.3"/>
    {stone_eyes(blink)}
    <path class="c-stone-light" d="M60 52 Q64 49 68 53 L68 59 Q64 61 60 58Z" stroke-width="1.4"/>
    <path d="M54 65 Q64 68 75 64" fill="none" stroke-width="1.5"/>
    <path d="M29 105 L29 109 M35 106 L35 111 M87 107 L87 111 M94 105 L94 110"
     fill="none" stroke="#426d79" stroke-width="1.3"/>
    ''')


def elder_eyes(blink: bool) -> str:
    if blink:
        return '''<path d="M40 57 Q47 62 55 57 M73 57 Q81 62 89 57"
         fill="none" stroke="#354f49" stroke-width="2.7"/>'''
    return '''
    <path class="c-eye" d="M39 49 Q49 48 56 54 L54 63 Q47 65 40 59Z"/>
    <path class="c-eye" d="M73 54 Q81 48 90 50 L88 60 Q81 65 75 61Z"/>
    <path class="c-amber" d="M43 53 Q48 52 52 55 L51 60 Q47 62 44 58Z M77 55 Q81 52 86 53 L85 59 Q81 62 78 59Z" stroke="none"/>
    <path class="c-cream" d="M45 54 L47 54 L47 57 L45 57Z M79 55 L81 54 L81 57 L79 58Z" stroke="none"/>
    '''


def elder(blink: bool = False) -> str:
    return svg_document("forest-elder", f'''
    <path class="c-wood-shadow" d="M36 41 C30 32 24 31 21 23 C17 22 11 25 9 20
     C11 17 17 18 19 17 C16 12 18 8 21 9 C24 10 24 16 27 19
     C31 20 33 13 37 14 C41 18 32 23 33 27 L43 34Z"/>
    <path class="c-wood-shadow" d="M87 37 C96 34 99 28 102 25 C107 27 116 26 118 22
     C118 18 111 20 107 19 C110 14 111 9 107 9 C103 10 104 15 101 18
     C98 17 95 12 91 15 C89 18 97 23 94 26 L83 31Z"/>
    <path class="c-leaf-light" d="M18 16 C12 16 9 12 10 8 C17 8 20 11 20 15Z
     M29 24 C33 25 38 28 37 33 C31 34 26 30 27 26Z
     M110 19 C116 13 122 17 120 22 C115 25 112 24 110 22Z" stroke-width="1.5"/>
    <path class="c-teal-shade" d="M27 97 Q17 106 24 114 Q36 118 45 112 L47 102Z
     M82 102 Q78 111 85 115 Q102 120 109 111 L99 97Z"/>
    <path class="c-stone-deep" d="M28 48 C17 47 11 55 13 70 L16 85
     C11 91 10 101 17 105 C26 107 34 104 37 97 L43 64Z"/>
    <path class="c-teal-shade" d="M96 48 C108 47 115 56 113 68 L108 82
     C117 91 120 102 112 108 C103 113 93 105 92 94 L86 62Z"/>
    <path class="c-stone-shadow" d="M17 57 Q23 50 28 54 L30 67 Q23 76 17 69Z" stroke="none"/>
    <path d="M17 90 L24 94 L24 102 M31 92 L30 102 M103 95 L102 104 M109 96 L110 104"
     fill="none" stroke="#395e55" stroke-width="1.4"/>
    <path d="M33 44 C39 33 56 29 69 31 C87 33 98 41 104 55
     C110 70 105 91 95 102 C82 114 47 111 32 100 C23 87 24 59 33 44Z"
     fill="url(#blue-stone)"/>
    <path class="c-stone-deep" d="M94 43 C105 52 108 72 102 89 C96 104 83 108 67 109
     C83 99 86 83 88 66Z" stroke="none"/>
    <path class="c-mint" d="M36 55 C40 43 54 40 62 43 C49 51 44 63 44 77
     L34 82 C31 72 32 63 36 55Z" stroke="none"/>
    <path class="c-jade" d="M30 82 C34 84 40 82 44 85 L49 94 C49 101 43 105 38 103
     C32 99 29 90 30 82Z" stroke="none"/>
    <path d="M35 70 L40 75 L36 80 M97 69 L89 75 L93 81
     M39 100 L45 96 L50 101 M80 102 L86 98" fill="none" stroke="#426d79" stroke-width="1.4"/>
    <path class="c-eye" d="M49 67 C57 59 73 60 81 69 C88 82 78 99 64 101
     C48 98 42 82 49 67Z" stroke-width="2"/>
    <path class="c-wood-shadow" d="M52 69 C59 64 72 64 77 72 C82 84 74 95 64 96
     C54 93 46 82 52 69Z" stroke="none"/>
    <path class="c-amber" d="M63 66 C69 69 78 77 75 84 C73 92 68 96 63 98
     C56 94 52 90 52 83 C51 76 56 73 63 66Z" stroke-width="1.8"/>
    <path class="c-wood-light" d="M62 70 C57 75 55 79 56 84 C58 88 61 90 64 90
     C64 82 68 78 67 74Z" stroke="none"/>
    <path class="c-cream" d="M62 73 Q58 77 59 82 Q61 82 63 77Z" stroke="none"/>
    <path d="M70 83 Q71 89 66 93 M47 74 L49 76 M80 78 L83 77"
     fill="none" stroke="#925445" stroke-width="1.2"/>
    <path d="M38 32 C48 22 77 22 88 32 C96 38 97 52 93 61
     C86 72 73 73 62 71 C47 72 36 65 33 53 C31 46 32 38 38 32Z"
     fill="url(#stone-wash)"/>
    <path class="c-stone-shadow" d="M80 31 C93 35 96 43 92 58 Q86 68 76 68 L75 51Z" stroke="none"/>
    <path class="c-stone-light" d="M38 38 Q47 31 57 33 L53 40 L37 46Z" stroke="none"/>
    <path class="c-jade" d="M36 38 C27 32 31 24 37 23 C38 15 48 15 52 21
     C58 14 68 15 72 21 C81 15 91 20 89 25 C99 25 101 34 93 39
     C86 43 81 36 75 38 C67 41 62 32 57 37 C48 42 45 34 42 38Z"/>
    <path class="c-sage" d="M35 29 C39 23 45 23 49 27 C55 20 60 22 64 27
     C71 22 77 25 78 29 C84 24 91 27 92 32 L84 34 L74 31 L64 32 L54 30 L44 33Z" stroke="none"/>
    <path class="c-leaf-light" d="M57 22 C48 18 47 9 53 8 C58 11 61 17 60 21Z" stroke-width="1.5"/>
    <path class="c-mint" d="M61 22 C63 11 69 8 77 11 C76 18 70 23 65 25Z" stroke-width="1.5"/>
    <path d="M56 13 L59 21 M71 15 L64 22" fill="none" stroke="#5c9276" stroke-width="1.3"/>
    <path d="M38 44 Q48 43 56 47 M74 47 Q84 43 91 45" fill="none" stroke="#63867e" stroke-width="3.1"/>
    {elder_eyes(blink)}
    <path class="c-stone-light" d="M59 47 Q63 42 69 48 L68 59 L64 62 L58 59Z" stroke-width="1.5"/>
    <path d="M52 67 Q64 73 78 66" fill="none" stroke-width="1.7"/>
    <path d="M29 109 L29 113 M36 109 L36 114 M90 110 L90 115 M98 108 L99 113"
     fill="none" stroke="#395e55" stroke-width="1.4"/>
    ''', outline_width=1.9)


def barrel() -> str:
    return svg_document("honey-barrel", '''
    <path class="c-wood-shadow" d="M41 27 Q51 18 72 24 L81 31 L73 39 L42 35Z"/>
    <path d="M76 29 C75 19 84 19 87 14 C89 10 87 8 84 8" fill="none" stroke="#925445" stroke-width="3.2"/>
    <path class="c-amber" d="M91 9 C95 10 95 16 92 17 C89 18 87 13 89 11Z" stroke-width="1.2"/>
    <path class="c-cream" d="M94 7 L94 11 M98 11 L96 13 M90 7 L91 10" fill="none" stroke="#fff4d7" stroke-width="1.3"/>
    <path d="M29 33 C42 23 80 22 99 32 C110 51 111 88 101 107
     C85 117 44 115 27 106 C17 89 18 51 29 33Z" fill="url(#honey-wood)"/>
    <path class="c-wood-shadow" d="M85 36 C98 56 96 88 91 109 L101 106
     C111 80 107 55 98 34Z" stroke="none"/>
    <path class="c-wood-light" d="M30 38 C26 56 27 72 29 88 L35 92 C33 75 32 54 36 40Z" stroke="none"/>
    <path d="M43 41 C38 61 40 88 45 108 M62 44 C57 66 59 94 63 111
     M79 42 C83 65 81 91 79 111 M95 43 C99 65 96 88 93 106"
     fill="none" stroke="#925445" stroke-width="1.6"/>
    <path class="c-wood" d="M29 33 C40 24 81 23 98 32 C100 40 88 46 63 46
     C41 46 27 41 29 33Z"/>
    <path class="c-wood-light" d="M33 33 C48 28 80 27 94 33 C88 39 47 40 33 33Z" stroke="none"/>
    <path d="M45 30 L49 42 M63 29 L64 42 M78 30 L76 42" fill="none" stroke="#a56e4d" stroke-width="1.3"/>
    <path class="c-teal-shade" d="M23 48 C42 54 84 56 105 47 L107 57
     C86 65 42 66 21 57Z" stroke-width="2.1"/>
    <path class="c-stone-shadow" d="M24 49 C43 55 86 56 105 49 L105 52
     C81 60 42 59 23 54Z" stroke="none"/>
    <path class="c-teal-shade" d="M22 91 C47 100 82 100 106 90 L105 101
     C82 112 47 111 25 102Z" stroke-width="2.1"/>
    <path class="c-stone-shadow" d="M23 91 Q65 106 105 92 L104 96
     C83 105 45 106 24 98Z" stroke="none"/>
    <path d="M48 68 C51 64 54 68 53 74 C52 78 48 79 46 75 C45 72 46 69 48 68Z"
     fill="none" stroke="#a56e4d" stroke-width="1.4"/>
    <path d="M48 69 Q51 71 49 75 M70 68 L72 75 L68 83 M36 68 L35 81 M91 69 L89 82"
     fill="none" stroke="#a56e4d" stroke-width="1.3"/>
    <path class="c-amber" d="M30 55 L34 56 L34 60 L30 59Z M90 54 L94 53 L94 57 L90 58Z
     M31 99 L35 100 L35 104 L31 103Z M90 100 L94 99 L94 103 L90 104Z" stroke-width="1.0"/>
    <path d="M77 58 Q84 64 79 72" fill="none" stroke="#f2d293" stroke-width="2"/>
    <path class="c-rust" d="M73 70 L85 71 L88 86 L79 92 L69 84Z" stroke-width="1.6"/>
    <path class="c-amber" d="M74 74 C83 74 84 84 78 87 C73 84 71 79 74 74Z" stroke="none"/>
    <path d="M74 77 Q80 77 78 83 M75 83 L80 79" fill="none" stroke="#925445" stroke-width="1.2"/>
    ''', outline_width=2.4)


def pillar() -> str:
    return svg_document("courtyard-pillar", '''
    <path d="M9 1 L54 1 Q63 1 63 10 L63 119 Q63 127 54 127
     L9 127 Q1 127 1 119 L1 10 Q1 1 9 1Z" fill="url(#stone-wash)" stroke-width="1.7"/>
    <path class="c-stone-shadow" d="M54 3 Q61 4 61 11 L61 118 Q61 124 55 125
     L52 117 L53 14Z" stroke="none"/>
    <path class="c-paper" d="M9 4 L48 4 L49 10 L13 11 L8 16 L5 111
     L3 115 L3 12 Q3 5 9 4Z" stroke="none"/>
    <path class="c-stone-light" d="M10 12 L50 12 L51 25 L9 27Z" stroke="none"/>
    <path d="M4 28 L14 30 L18 27 L56 27 M7 62 L19 64 L28 61 L60 64
     M4 99 L14 96 L21 99 L59 97" fill="none" stroke="#879d8f" stroke-width="1.1"/>
    <path d="M21 30 L22 44 L18 48 M43 64 L41 78 L46 81
     M20 101 L23 110 L20 118" fill="none" stroke="#879d8f" stroke-width="1.1"/>
    <path class="c-mint" d="M8 111 C15 109 17 112 22 110 L24 115 L19 118 L12 117 L7 121Z" stroke="none"/>
    <path class="c-sage" d="M5 114 L11 111 L16 114 L21 113 L21 116 L12 116 L6 120Z" stroke="none"/>
    <path class="c-mint" d="M45 9 Q49 5 55 7 L57 11 L50 11Z" stroke="none"/>
    <path d="M31 33 C28 44 31 52 35 56 C40 61 37 72 32 75
     C25 81 27 89 30 93" fill="none" stroke="#90b58e" stroke-width="1.6"/>
    <path class="c-mint" d="M31 44 Q37 37 42 41 Q40 48 34 49Z
     M33 61 Q26 54 22 58 Q22 65 30 66Z
     M32 79 Q38 73 42 77 Q40 83 33 85Z" stroke="none"/>
    <path d="M8 5 L54 5 M8 123 L53 123" fill="none" stroke="#d9d9bd" stroke-width="1.2"/>
    ''', width=64, height=128, outline_width=1.7)


def validate_document(document: str, name: str) -> int:
    tree = ET.fromstring(document)
    width, height = int(tree.attrib["width"]), int(tree.attrib["height"])
    if tree.attrib["viewBox"] != f"0 0 {width} {height}":
        raise ValueError(f"Invalid registration canvas in {name}")
    forbidden = {"image", "text", "foreignObject", "feTurbulence", "feDisplacementMap"}
    for node in tree.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in forbidden:
            raise ValueError(f"Unsupported element {tag} in {name}")
    return sum(node.tag.rsplit("}", 1)[-1] == "path" for node in tree.iter())


def main() -> None:
    assets = {
        "slime.svg": sprout(),
        "slime_blink.svg": sprout(blink=True),
        "golem.svg": stone_guard(),
        "golem_blink.svg": stone_guard(blink=True),
        "boss.svg": elder(),
        "boss_blink.svg": elder(blink=True),
        "barrel.svg": barrel(),
        "pillar.svg": pillar(),
    }
    for name, document in assets.items():
        count = validate_document(document, name)
        (DESTINATION / name).write_text(document, encoding="utf-8")
        print(f"{name}: {count} authored paths")


if __name__ == "__main__":
    main()
