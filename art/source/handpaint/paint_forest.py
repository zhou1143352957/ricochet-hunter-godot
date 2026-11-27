"""Rasterize the authored woodland strip from explicit editable SVG paths."""

from pathlib import Path
import json
import subprocess
import xml.etree.ElementTree as ET

from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
SOURCE_DIR = Path(__file__).resolve().parent
SVG_PATH = SOURCE_DIR / "forest.svg"
PNG_PATH = SOURCE_DIR / "forest.png"
PREVIEW_PATH = ROOT / "art/previews/manual-forest-strip.png"
NODE = Path("/opt/homebrew/bin/node")
SHARP = Path(
    "/Users/zhoujie/.cache/codex-runtimes/codex-primary-runtime/"
    "dependencies/node/node_modules/sharp"
)


SVG = '''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="161" viewBox="0 0 480 161" preserveAspectRatio="none">
<title>Echo Ruins — authored woodland canopy study</title>
<desc>Three painted depth groups, tapered timber, paired leaves and broad gouache marks. The central clearing meets the oblique courtyard below.</desc>

<!-- The pale underpainting remains a single quiet value behind distant shapes. -->
<rect width="480" height="161" fill="#cbd6b5"/>
<path d="M0 0H480V42C430 46 400 34 360 45C310 50 292 31 260 38C212 42 190 26 144 34C97 44 52 38 0 50Z" fill="#d6dbb5"/>
<path d="M0 86C58 73 93 85 131 76C177 67 221 82 263 74C312 64 373 90 412 75C438 67 459 71 480 65V161H0Z" fill="#aac0a2"/>
<path d="M121 115C161 101 197 106 234 103C262 101 308 108 344 119L356 161H116Z" fill="#98b298"/>
<path d="M134 24C153 23 173 15 191 18C213 20 227 30 244 26C265 21 278 15 296 18C320 21 336 34 349 36" fill="none" stroke="#e0e1bf" stroke-width="6" stroke-linecap="round" opacity=".36"/>
<path d="M148 91C168 87 186 94 210 89C231 84 250 95 273 91C288 88 308 91 330 96" fill="none" stroke="#d5dcbc" stroke-width="7" stroke-linecap="round" opacity=".25"/>

<!-- Far trees: silhouettes are broad and lighter than the middle foliage. -->
<g fill="#a3b99b">
 <path d="M72 139C76 115 72 93 74 68L70 30L78 28L80 65L89 53L92 56L81 73L87 139Z"/>
 <path d="M167 131L171 77L164 62L166 58L172 67L169 36L175 34L179 86L185 131Z"/>
 <path d="M226 126L229 68L224 50L227 48L233 62L238 31L244 33L238 84L240 126Z"/>
 <path d="M281 132L278 79L272 59L276 57L283 70L288 40L294 42L290 85L294 132Z"/>
 <path d="M352 132C350 101 346 87 350 60L352 30L358 30L358 66L369 49L372 52L358 76L362 132Z"/>
 <path d="M409 140L403 90L407 59L403 26L410 24L414 69L423 58L426 62L416 81L420 140Z"/>
 <path d="M0 23C15 10 26 17 34 12C39 2 48 1 58 6C70 -4 89 1 92 12C105 13 111 23 110 35C126 42 121 56 109 59C99 70 81 67 71 61C57 73 42 70 36 60C20 64 7 55 4 44L0 44Z"/>
 <path d="M110 9C121 4 131 9 135 16C151 8 167 15 168 28C181 30 187 41 181 53C166 60 153 57 145 51C135 62 119 59 117 49C101 52 89 44 92 32C92 19 101 15 110 17Z"/>
 <path d="M194 -4C204 -2 211 4 210 12C222 10 232 18 228 29C239 37 232 48 220 51C208 61 190 51 187 43C174 48 162 39 165 27C160 14 175 8 182 10Z"/>
 <path d="M285 3C296 -2 310 7 310 17C321 16 333 25 329 38C341 48 332 58 318 59C306 69 291 61 286 53C274 59 260 52 259 40C249 30 255 17 270 16C270 8 278 1 285 3Z"/>
 <path d="M343 3C356 -4 370 3 373 14C385 11 401 18 400 31C410 39 407 54 394 58C383 68 366 61 359 55C346 64 331 56 332 43C320 36 324 23 337 20Z"/>
 <path d="M434 8C446 -1 460 4 464 16C476 15 485 20 489 32V63C475 70 461 61 456 55C443 63 427 57 426 47C413 43 413 27 425 24C423 16 428 11 434 8Z"/>
</g>
<g fill="#b8c9a8" opacity=".72">
 <path d="M109 17C119 10 129 13 133 22C139 20 145 22 149 27C135 27 124 24 116 28C110 27 105 24 109 17Z"/>
 <path d="M179 16C188 9 200 11 203 19C213 21 216 29 211 34C201 28 192 27 185 30C177 29 173 23 179 16Z"/>
 <path d="M273 24C283 15 297 19 302 28C313 26 320 34 316 43C303 38 291 36 279 41C270 38 267 31 273 24Z"/>
 <path d="M347 20C357 13 367 16 370 24C381 22 390 31 385 39C373 32 361 32 351 36C345 32 341 26 347 20Z"/>
</g>

<!-- Middle trunks lean into the grove rather than creating an eye-level horizon. -->
<g fill="#79977f">
 <path d="M90 161L98 144L101 104L97 82L90 68L94 64L104 80L106 39L114 35L116 82L130 64L134 67L117 96L120 145L131 161Z"/>
 <path d="M150 154L156 133L154 98L160 72L156 53L162 51L169 80L165 104L170 133L179 153Z"/>
 <path d="M305 154L313 132L311 107L304 91L308 87L316 96L318 63L324 62L325 108L323 134L334 154Z"/>
 <path d="M375 161L380 143L378 108L384 75L379 53L386 50L391 76L387 102L390 142L402 161Z"/>
</g>
<g fill="#8fab8c">
 <path d="M0 48C9 38 23 38 28 46C37 33 53 35 62 43C78 32 95 40 96 52C111 58 109 75 94 79C79 91 60 85 54 75C41 84 24 83 20 72C8 78 -3 72 -4 62Z"/>
 <path d="M120 45C131 37 143 42 145 50C159 44 173 51 172 62C184 70 178 85 164 86C151 95 136 88 132 79C118 85 105 76 109 64C104 54 113 46 120 45Z"/>
 <path d="M286 49C297 37 311 43 316 52C329 45 343 50 345 62C356 64 360 78 349 87C335 95 321 86 318 79C304 88 290 82 289 74C276 72 274 58 286 49Z"/>
 <path d="M373 46C384 35 400 40 406 50C422 43 434 55 434 64C447 66 452 81 442 90C429 104 411 95 406 87C392 95 376 87 376 78C362 78 358 61 373 54Z"/>
</g>
<g fill="#b0c29a">
 <path d="M35 47C43 42 52 44 57 50C69 46 82 50 84 58C70 59 59 60 49 63C38 62 31 56 35 47Z"/>
 <path d="M127 52C137 45 146 50 149 57C159 54 166 62 162 70C152 68 142 66 130 70C123 65 120 58 127 52Z"/>
 <path d="M295 53C305 47 314 54 316 62C326 58 336 63 337 71C325 72 313 69 304 72C296 68 290 61 295 53Z"/>
 <path d="M385 53C395 46 407 49 411 58C423 54 430 62 427 70C414 69 404 65 394 70C385 69 380 61 385 53Z"/>
</g>
<g fill="none" stroke="#a9bf9a" stroke-width="2.8" stroke-linecap="round" opacity=".58">
 <path d="M105 107L108 137"/>
 <path d="M161 109L164 132"/>
 <path d="M319 114L317 133"/>
 <path d="M386 112L385 137"/>
</g>

<!-- Near timber: authored forks and three broad pigment bands follow the wood. -->
<path d="M1 161L25 147L35 116L37 74L29 44L13 31L-9 22L-6 9L18 21L35 31L31 -4H48L51 39L70 29L87 6L96 12L80 38L54 53L52 100L48 128L57 154L66 161Z" fill="#777d60"/>
<path d="M11 161L31 143L41 116L43 71L39 48L25 32L7 24L8 19L28 26L42 38L40 -4H45L48 44L65 36L79 25L75 33L50 51L48 98L43 127L48 149L58 161Z" fill="#a59668"/>
<path d="M16 30L31 40L39 58L37 91L35 125L23 151L10 161H1L25 147L35 116L37 74L29 44Z" fill="#5f7566"/>
<path d="M49 67L47 97L41 121L36 136M42 31L44 43M37 141L34 152M27 37L32 41" fill="none" stroke="#c2b37e" stroke-width="2.5" stroke-linecap="round" opacity=".8"/>
<path d="M40 79C44 84 44 89 40 94C37 90 37 84 40 79Z" fill="#5b6f5a"/>
<path d="M41 82C43 85 42 89 40 91" fill="none" stroke="#b7a775" stroke-width="1.1" stroke-linecap="round"/>

<path d="M424 161L436 147L443 111L440 75L424 54L405 44L390 24L398 16L414 34L436 46L441 38L447 -5H463L460 47L473 27L487 20L488 33L477 38L461 64L459 108L464 145L480 161Z" fill="#737c60"/>
<path d="M439 158L447 131L448 97L446 64L437 49L416 40L405 29L411 31L442 44L450 43L454 -4H461L457 48L454 91L454 113L459 145L467 161Z" fill="#a6986c"/>
<path d="M457 62L462 48L477 27L487 20L488 33L477 38L461 64L459 108L464 145L480 161H468L457 145L454 112Z" fill="#5e7766"/>
<path d="M451 66L452 96L450 124M448 137L446 149M435 54L440 59M455 13L454 29" fill="none" stroke="#c5b581" stroke-width="2.5" stroke-linecap="round" opacity=".76"/>
<path d="M450 100C454 103 454 111 450 116C447 111 447 105 450 100Z" fill="#61705a"/>
<path d="M42 58C45 62 46 68 45 73L43 104L40 113L41 92Z" fill="#b8a772" opacity=".72"/>
<path d="M452 51L452 74L450 85L449 68L447 56Z" fill="#b8a772" opacity=".72"/>
<g fill="none" stroke="#d0bc84" stroke-linecap="round">
 <path d="M41 57C42 62 43 67 42 73M42 98L40 107M32 137L28 143" stroke-width="1.25" opacity=".74"/>
 <path d="M450 57L451 66M451 85L450 93M452 126L451 132" stroke-width="1.25" opacity=".7"/>
</g>
<g fill="none" stroke="#5b705c" stroke-linecap="round" opacity=".74">
 <path d="M36 61L37 66M35 104L33 111M47 132L49 138" stroke-width="1.1"/>
 <path d="M456 76L457 81M455 119L456 124M463 148L466 152" stroke-width="1.1"/>
</g>

<!-- Foreground crowns share the green groups of the 3D leaves beside the HUD. -->
<path d="M-8 -8H118C129 -1 128 14 118 18C125 29 113 40 101 39C97 52 79 58 67 48C56 58 38 53 37 41C24 50 7 47 5 36C-8 42 -17 32 -17 20Z" fill="#4f776c"/>
<path d="M-7 -8H107C116 -3 123 7 116 15C105 22 96 16 93 11C87 25 69 28 61 19C56 34 36 36 28 26C15 37 -2 27 -2 18Z" fill="#63885f"/>
<path d="M12 -2C25 -9 40 -2 44 7C60 0 71 8 70 17C82 11 92 15 94 22C86 29 76 25 71 20C58 30 46 24 41 19C29 27 19 19 18 13C6 19 2 8 12 -2Z" fill="#a8bc78"/>
<path d="M2 27C12 18 25 23 28 30C38 28 45 34 43 41C32 44 24 36 18 36C9 42 1 37 2 27Z" fill="#7e9e70"/>
<path d="M69 38C77 30 89 32 92 39C101 36 109 42 105 48C95 55 83 47 79 47C72 51 64 45 69 38Z" fill="#77996c"/>

<path d="M381 -6H490V31C480 45 464 45 456 36C446 50 430 48 423 39C411 51 394 43 394 33C380 38 367 29 371 18C364 8 369 -2 381 -6Z" fill="#4f776c"/>
<path d="M384 -7H490V14C477 27 462 24 455 19C446 32 431 29 425 22C415 33 399 27 397 18C383 24 371 15 376 7Z" fill="#63885f"/>
<path d="M395 1C406 -8 419 -2 425 7C436 1 450 8 449 17C461 10 475 16 475 24C464 28 454 23 449 19C437 29 426 20 422 16C410 23 400 18 398 13C388 17 386 7 395 1Z" fill="#a8bc78"/>
<path d="M388 27C398 21 409 24 412 33C420 28 430 32 429 39C417 45 409 38 405 37C397 45 383 37 388 27Z" fill="#799b70"/>
<path d="M453 34C462 27 475 30 479 37L481 45C470 46 461 42 457 39C450 45 445 40 453 34Z" fill="#7d9e70"/>
<g fill="#acbe7a">
 <path d="M29 21C26 14 30 8 36 8C39 15 35 20 29 21Z"/>
 <path d="M30 21C37 18 44 20 45 25C38 28 33 26 30 21Z"/>
 <path d="M81 43C78 37 81 31 87 31C90 38 86 41 81 43Z"/>
 <path d="M81 43C87 39 94 40 96 45C90 49 85 47 81 43Z"/>
 <path d="M435 19C431 12 434 6 440 5C444 12 440 16 435 19Z"/>
 <path d="M435 19C441 16 449 17 450 23C443 26 438 24 435 19Z"/>
</g>
<g fill="none" stroke="#708e63" stroke-width=".85" stroke-linecap="round">
 <path d="M29 21L35 11M30 21L41 24M81 43L86 34M81 43L92 45M435 19L439 8M435 19L446 22"/>
</g>

<!-- Small paired leaves are placed by the artist at readable contour breaks. -->
<g fill="#aabd7b">
 <path d="M54 43C48 36 52 26 60 25C63 35 60 41 54 43Z"/>
 <path d="M54 43C59 35 70 33 74 40C66 46 60 47 54 43Z"/>
 <path d="M102 25C97 19 99 11 106 8C110 17 107 22 102 25Z"/>
 <path d="M103 25C108 18 117 17 121 23C114 29 108 29 103 25Z"/>
 <path d="M407 31C402 24 404 14 412 11C416 21 413 28 407 31Z"/>
 <path d="M407 31C415 24 425 26 426 33C417 37 412 37 407 31Z"/>
 <path d="M455 45C448 37 451 27 459 25C463 35 460 42 455 45Z"/>
 <path d="M455 45C462 38 472 39 474 46C466 51 459 50 455 45Z"/>
</g>
<g fill="none" stroke="#6f8e65" stroke-width=".9" stroke-linecap="round">
 <path d="M54 43L59 30M54 43L68 40M102 25L106 14M103 25L116 23M407 31L411 17M407 31L421 32M455 45L458 31M455 45L469 46"/>
</g>

<!-- Low bushes meet the physical side trees without adding a separate ground. -->
<path d="M-6 161V147C5 140 16 144 19 150C24 135 40 132 48 141C57 128 72 130 78 140C90 136 103 144 103 155L119 161Z" fill="#4f776c"/>
<path d="M-3 154C6 145 15 149 19 153C24 140 39 137 47 148C55 135 69 138 75 148C89 143 99 151 100 157C69 156 41 158 -3 161Z" fill="#648264"/>
<path d="M362 161L381 152C381 141 395 138 401 146C408 131 424 130 432 142C441 132 455 138 458 147C467 141 479 141 486 150V161Z" fill="#4f776c"/>
<path d="M383 157C389 147 398 146 403 154C410 138 423 137 430 149C440 139 452 145 455 154C465 145 478 146 484 157V161H383Z" fill="#648264"/>
<g fill="#b2c183">
 <path d="M40 150C33 144 33 134 40 129C46 138 44 146 40 150Z"/>
 <path d="M40 150C48 143 57 145 60 152C51 156 44 155 40 150Z"/>
 <path d="M427 151C420 144 423 133 431 131C434 141 432 147 427 151Z"/>
 <path d="M427 151C435 145 445 148 446 156C438 159 431 156 427 151Z"/>
</g>

<!-- These six broad pigment strokes provide a painted edge, never grain. -->
<g fill="none" stroke-linecap="round">
 <path d="M13 9C20 4 29 7 33 10M48 14C52 11 60 12 64 16" stroke="#c3cc96" stroke-width="3.1" opacity=".58"/>
 <path d="M74 38C78 35 82 36 86 39" stroke="#acc183" stroke-width="2.8" opacity=".53"/>
 <path d="M402 7C409 4 414 6 417 10M434 18C438 16 443 16 446 19" stroke="#c3cc96" stroke-width="3.1" opacity=".58"/>
 <path d="M460 35C465 33 470 34 473 38" stroke="#acc183" stroke-width="2.8" opacity=".53"/>
 <path d="M24 146C30 142 33 143 36 146M57 142C61 140 67 141 70 144" stroke="#aac07e" stroke-width="2.4" opacity=".6"/>
 <path d="M408 145C414 141 419 144 422 146M438 146C442 144 447 145 450 148" stroke="#aac07e" stroke-width="2.4" opacity=".6"/>
</g>
</svg>
'''


def main():
    ET.fromstring(SVG)
    SVG_PATH.write_text(SVG, encoding="utf-8")
    rasterizer = (
        "const sharp = require(process.argv[1]);"
        "sharp(process.argv[2], {density: 384}).resize(1536, 516, {fit: 'fill'})"
        ".removeAlpha().png().toFile(process.argv[3])"
        ".catch(error => { console.error(error); process.exitCode = 1; });"
    )
    subprocess.run(
        [str(NODE), "--eval", rasterizer, str(SHARP), str(SVG_PATH), str(PNG_PATH)],
        check=True,
    )
    with Image.open(PNG_PATH) as painting:
        painting.resize((480, 161), Image.Resampling.LANCZOS).save(PREVIEW_PATH)
        print(
            json.dumps(
                {
                    "svg": str(SVG_PATH),
                    "png": str(PNG_PATH),
                    "view_box": [0, 0, 480, 161],
                    "pixels": list(painting.size),
                    "preview": str(PREVIEW_PATH),
                    "authorship": "Explicit authored Bezier paths and pigment marks",
                }
            )
        )


if __name__ == "__main__":
    main()
