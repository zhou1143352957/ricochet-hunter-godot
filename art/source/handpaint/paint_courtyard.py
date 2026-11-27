"""Assemble the authored paving paths and rasterize them for the environment atlas."""

from pathlib import Path
import json
import subprocess
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent
NODE = Path('/opt/homebrew/bin/node')
SHARP = Path('/Users/zhoujie/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp')
BASE = '#cbd2b7'
SEAM = '#8c9a80'


# Every outline is an authored path in the actual 408 by 468 pixel playfield.
STONES = (
    ('northwest', 'M-8-8 H74 Q79-7 79-1 L78 69 Q77 75 71 75 L-3 76 Q-8 73-8 68 Z', '#cbd2b7'),
    ('north-fern', 'M85-8 H155 Q160-5 160 0 L159 70 Q159 75 153 75 L86 74 Q81 73 81 67 L82-2 Q81-7 85-8 Z', '#d5d9bf'),
    ('north-moon', 'M166-8 H233 Q240-5 239 1 L239 68 Q238 74 232 75 L166 74 Q161 71 162 65 L162-2 Q162-6 166-8 Z', '#c2cdb4'),
    ('north-reed', 'M245-8 H316 Q322-5 321 2 L320 69 Q319 75 312 75 L246 75 Q241 73 241 67 L241 0 Q241-6 245-8 Z', '#ccd0b1'),
    ('northeast', 'M327-8 H416 V73 Q397 76 381 74 L329 75 Q324 72 323 65 L324 0 Q323-5 327-8 Z', '#becbb3'),
    ('west-shoulder', 'M-8 79 L58 78 Q64 78 64 84 L65 145 Q65 151 60 154 L-3 153 Q-8 151-8 147 Z', '#c3cdb1'),
    ('fern-bridge', 'M71 78 L140 77 Q145 78 146 83 L145 145 Q144 153 138 153 L73 155 Q67 153 67 147 L66 85 Q66 80 71 78 Z', '#cbd2b7'),
    ('quiet-center', 'M152 78 L225 78 Q231 80 231 86 L231 147 Q229 153 223 154 L153 153 Q148 151 148 144 L148 85 Q148 81 152 78 Z', '#d3d6ba'),
    ('reed-bridge', 'M238 78 L308 77 Q314 79 314 86 L313 147 Q312 153 305 154 L239 153 Q233 152 233 146 L234 85 Q233 80 238 78 Z', '#bcc9b2'),
    ('east-shoulder', 'M320 78 Q338 79 353 77 L416 78 V150 Q404 154 390 153 L321 154 Q316 152 316 145 L316 85 Q316 79 320 78 Z', '#d0d6b8'),
    ('west-moss', 'M-8 157 L80 156 Q86 157 87 163 L86 225 Q85 232 79 233 L-3 232 Q-8 230-8 222 Z', '#cbd2b7'),
    ('broad-leaf', 'M93 156 L162 157 Q167 158 167 164 L166 224 Q167 231 160 233 L95 232 Q89 230 89 224 L89 163 Q89 158 93 156 Z', '#b7c6b0'),
    ('heart-of-stone', 'M173 157 L241 155 Q247 157 247 164 L246 224 Q246 231 240 232 L174 233 Q169 231 169 225 L169 164 Q169 159 173 157 Z', '#cbd2b7'),
    ('reed-corner', 'M253 156 L321 157 Q327 159 327 166 L326 225 Q325 232 319 232 L254 234 Q249 231 249 224 L249 164 Q249 158 253 156 Z', '#d4d7bd'),
    ('east-moss', 'M334 156 L416 156 V229 Q400 232 384 234 L334 232 Q329 230 329 223 L329 164 Q329 158 334 156 Z', '#c0ccb3'),
    ('west-bend', 'M-8 236 L65 236 Q71 237 71 243 L70 304 Q69 312 63 312 L-3 311 Q-8 309-8 302 Z', '#d0d5b8'),
    ('weathered-leaf', 'M77 236 L150 235 Q156 237 156 244 L155 304 Q154 311 148 313 L78 311 Q73 309 73 303 L73 243 Q73 238 77 236 Z', '#c6ceb2'),
    ('midway', 'M162 236 L230 235 Q236 237 236 244 L235 306 Q234 312 228 312 L163 314 Q158 311 158 305 L158 244 Q158 238 162 236 Z', '#d5d9bf'),
    ('broken-moon', 'M242 235 L314 235 Q320 237 320 244 L319 306 Q318 312 311 313 L243 312 Q237 309 238 303 L238 243 Q238 237 242 235 Z', '#bcc9b2'),
    ('east-bend', 'M327 236 L416 235 V309 Q400 312 384 311 L327 313 Q322 310 322 304 L322 243 Q322 238 327 236 Z', '#cbd2b7'),
    ('west-root', 'M-8 315 L72 315 Q78 316 79 322 L79 384 Q77 391 71 392 L-3 390 Q-8 388-8 382 Z', '#bfcbb3'),
    ('leaf-foot', 'M85 316 L156 315 Q163 317 163 325 L162 383 Q161 391 154 392 L86 391 Q81 389 81 382 L81 323 Q81 318 85 316 Z', '#d4d7ba'),
    ('southern-sun', 'M169 316 L243 315 Q249 317 249 324 L248 384 Q247 392 239 393 L170 391 Q165 389 165 382 L165 323 Q165 318 169 316 Z', '#cbd2b7'),
    ('reed-foot', 'M255 316 L324 315 Q330 317 330 324 L329 384 Q328 391 321 392 L256 393 Q251 390 251 383 L251 323 Q251 318 255 316 Z', '#c0cbb3'),
    ('east-root', 'M337 315 L416 316 V387 Q402 391 385 392 L337 391 Q332 389 332 382 L332 323 Q332 317 337 315 Z', '#cbd2b7'),
    ('southwest', 'M-8 396 L60 395 Q66 397 66 404 L65 474 Q63 479 56 479 H-8 Z', '#cbd2b7'),
    ('south-left', 'M72 396 L131 395 Q137 397 138 404 L138 473 Q137 479 130 479 H72 Q68 477 68 472 L68 404 Q68 398 72 396 Z', '#c2cdb4'),
    ('entrance-stone', 'M145 396 L272 395 Q278 397 278 404 L277 475 Q276 479 269 479 H145 Q141 477 140 471 L140 404 Q140 398 145 396 Z', '#cbd2b7'),
    ('south-right', 'M285 395 L342 397 Q348 399 348 406 L347 474 Q346 479 340 479 H285 Q281 477 280 470 L280 403 Q280 398 285 395 Z', '#d1d6ba'),
    ('southeast', 'M355 396 L416 395 V479 H356 Q351 477 350 471 L350 404 Q351 398 355 396 Z', '#bdc9b0'),
)


# Broad, clipped pigment pools give the slabs a painted surface without grain.
WASHES = (
    ('M-12 16 C48-4 99 13 94 30 C62 45 12 41-12 56 Z', '#edf0d4', '.20'),
    ('M159 7 C190 17 205 33 227 19 C247 12 256 37 243 48 C207 60 174 51 159 40 Z', '#789887', '.16'),
    ('M281 24 C326 7 380 17 424 46 L420 61 C368 69 334 47 291 53 Z', '#e4e9ca', '.18'),
    ('M11 88 C49 82 77 97 66 110 C42 126 19 111 4 126 Z', '#eff0d5', '.18'),
    ('M123 88 C153 94 172 84 196 98 C217 112 239 102 253 119 L233 134 C198 122 155 132 122 114 Z', '#a1b79a', '.17'),
    ('M274 90 C320 87 358 98 386 87 L420 102 L415 120 C369 132 324 110 279 121 Z', '#edf0d4', '.16'),
    ('M-8 176 C25 165 53 183 71 170 C88 162 111 177 105 189 C67 205 33 193-8 208 Z', '#e3e8ca', '.20'),
    ('M159 179 C191 164 218 178 228 189 C219 199 193 194 171 207 Z', '#edf0d4', '.16'),
    ('M271 178 C315 167 352 185 389 169 L416 186 L420 201 C365 217 321 196 276 207 Z', '#92ab93', '.15'),
    ('M29 254 C74 245 111 258 137 247 C154 246 163 262 151 272 C110 285 68 265 35 280 Z', '#e8ebce', '.19'),
    ('M177 250 C208 245 226 259 216 273 C202 280 183 276 166 285 L167 271 Z', '#eef0d3', '.16'),
    ('M262 254 C296 243 347 265 380 250 L421 264 L420 283 C365 282 333 274 285 287 Z', '#789a87', '.14'),
    ('M-7 335 C28 320 47 332 66 332 C85 335 82 347 67 350 C39 347 17 359-7 363 Z', '#eff0d4', '.16'),
    ('M108 332 C136 323 174 337 199 326 C224 323 242 342 228 348 C190 353 155 349 118 359 Z', '#94ad93', '.15'),
    ('M276 335 C324 320 368 335 416 321 L419 347 C365 350 324 353 282 354 Z', '#e8ebcf', '.18'),
    ('M-7 417 C24 403 60 417 71 409 C90 402 115 420 100 430 C55 435 31 428-7 444 Z', '#9db197', '.12'),
    ('M152 414 C192 399 224 411 249 408 C266 409 271 420 258 428 C218 433 187 425 156 439 Z', '#ebedd0', '.13'),
    ('M292 419 C328 405 367 421 414 410 L418 433 C373 438 333 428 297 439 Z', '#e6e9c9', '.17'),
)


WORN_LIPS = (
    'M4 7 Q35 3 63 7', 'M91 8 Q117 5 144 8', 'M171 8 Q197 7 222 9',
    'M333 9 Q366 5 395 9', 'M6 85 Q30 83 48 87', 'M78 86 Q104 82 124 86',
    'M159 85 Q187 85 211 87', 'M243 86 Q270 82 298 86', 'M332 85 Q365 86 390 84',
    'M5 164 Q38 159 66 164', 'M98 164 Q123 164 149 163', 'M179 165 Q207 161 231 165',
    'M262 165 Q287 162 310 165', 'M338 164 Q373 164 398 163',
    'M5 244 Q30 241 58 244', 'M81 243 Q110 241 137 245', 'M169 244 Q197 241 221 245',
    'M246 244 Q278 241 304 245', 'M331 244 Q365 240 395 243',
    'M7 324 Q34 322 62 325', 'M90 325 Q117 321 145 325', 'M175 326 Q203 323 234 326',
    'M261 325 Q287 323 315 326', 'M342 324 Q370 323 397 325',
    'M5 405 Q26 402 51 405', 'M80 405 Q101 402 124 405',
    'M153 405 Q184 402 216 405', 'M291 406 Q315 404 335 407', 'M361 405 Q380 403 399 405',
)


MOSS_POOLS = (
    'M-3 74 Q9 70 19 73 L27 76 Q18 79 7 78 L-3 82 Z',
    'M75 58 Q82 60 83 69 L79 78 Q75 80 70 77 L74 70 Z',
    'M-4 152 Q11 148 21 154 L27 156 Q15 160 4 159 L-4 165 Z',
    'M392 76 Q405 71 415 75 L417 83 Q407 81 397 84 L388 81 Z',
    'M408 149 Q398 151 394 155 Q404 160 416 158 L419 150 Z',
    'M-5 231 Q10 228 21 232 L32 234 Q20 238 9 236 L-5 241 Z',
    'M84 220 Q91 224 90 232 L85 239 Q81 236 81 230 Z',
    'M407 226 Q397 230 390 229 L383 233 Q395 238 417 234 L417 226 Z',
    'M-5 310 Q10 306 20 311 L30 314 Q12 317-5 316 Z',
    'M402 310 Q393 307 385 312 L379 315 Q396 319 417 315 L417 307 Z',
    'M-3 391 Q14 385 26 391 L31 394 Q17 399-3 397 Z',
    'M405 387 Q395 389 389 394 L380 396 Q393 400 415 396 L418 388 Z',
    'M64 451 Q69 447 72 458 L69 468 L64 470 L65 460 Z',
    'M345 453 Q352 451 354 459 L350 469 L346 468 Z',
)


ETCHINGS = (
    ('M279 133 Q283 126 290 129 Q289 135 279 133 M280 134 L276 138', '#97aa8b'),
    ('M117 216 Q121 207 130 211 Q128 218 117 216 M118 217 L114 222', '#8fa38b'),
    ('M50 365 Q55 357 62 362 Q59 370 50 365 M51 366 L48 372', '#9baa8e'),
)


CRACKS = (
    'M294 41 L299 47 L298 55 L303 59',
    'M31 118 L39 124 L42 132',
    'M363 192 L359 201 L364 208',
    'M195 294 L188 290 L184 285',
    'M38 352 L41 358 L39 365',
    'M306 371 L300 376 L298 382',
)


def path(d, fill='none', **attributes):
    values = {'d': d, 'fill': fill, **attributes}
    return '<path ' + ' '.join(f'{key.replace("_", "-")}="{value}"'
                              for key, value in values.items()) + '/>'


def svg_document(view_box, pixels, content):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{pixels[0]}" '
            f'height="{pixels[1]}" viewBox="0 0 {view_box[0]} {view_box[1]}" '
            f'preserveAspectRatio="none">\n{content}\n</svg>\n')


def courtyard_svg():
    outlines = '\n'.join(path(d, name=name) for name, d, _ in STONES)
    content = [f'<rect width="408" height="468" fill="{SEAM}"/>',
               '<defs><clipPath id="slab-pigment">' + outlines + '</clipPath></defs>',
               '<g stroke="#829276" stroke-width="0.48" stroke-linejoin="round">']
    content.extend(path(d, fill, id=name) for name, d, fill in STONES)
    content += ['</g>', '<g clip-path="url(#slab-pigment)">']
    content.extend(path(d, pigment, opacity=opacity) for d, pigment, opacity in WASHES)
    content.extend(path(d, stroke='#ebecd0', stroke_width='1.25',
                        stroke_linecap='round', opacity='.44') for d in WORN_LIPS)
    content.extend(path(d, stroke='#788f7a', stroke_width='.66',
                        stroke_linecap='round', opacity='.35') for d in CRACKS)
    content += ['</g>', '<g fill="#789164" opacity=".72">']
    content.extend(path(d, '#789164') for d in MOSS_POOLS)
    content += ['</g>', '<g stroke-width=".72" stroke-linecap="round" opacity=".42">']
    content.extend(path(d, stroke=pigment) for d, pigment in ETCHINGS)
    content += ['</g>',
                # The courtyard and entrance share an uninterrupted pigment strip.
                path('M152 456 Q204 454 256 456 L256 480 H152 Z', BASE)]
    return svg_document((408, 468), (1216, 1432), '\n'.join(content))


def threshold_svg():
    content = [f'<rect width="105" height="100" fill="{BASE}"/>',
               path('M-6 12 Q22 9 47 12 L99 11 Q110 14 110 22 L109 29 '
                    'Q81 30 58 29 L-6 30 Z', '#d1d6ba'),
               path('M-4 31 L47 32 Q51 34 51 39 L50 67 Q48 71 42 71 '
                    'L-4 70 Z', '#c2cdb4'),
               path('M57 32 L109 31 V69 L59 71 Q54 69 54 64 L54 39 Q54 34 57 32 Z',
                    '#d1d6ba'),
               path('M-4 75 Q22 73 50 75 L109 74 V109 H-4 Z', BASE),
               '<g fill="none" stroke="#87967c" stroke-width="1.05" opacity=".74" '
               'stroke-linecap="round" stroke-linejoin="round">',
               path('M-6 30 Q18 29 46 31 Q76 30 111 29'),
               path('M53 36 Q51 51 52 66'),
               path('M-5 72 Q24 73 43 72 L51 74 Q79 71 111 72'),
               '</g>',
               path('M-4 33 Q15 30 37 33', stroke='#e8e9cb', stroke_width='1.15',
                    stroke_linecap='round', opacity='.48'),
               path('M61 35 Q78 31 99 34', stroke='#e9eace', stroke_width='1.10',
                    stroke_linecap='round', opacity='.48'),
               path('M3 78 Q33 75 58 78', stroke='#e8e9cb', stroke_width='1.05',
                    stroke_linecap='round', opacity='.42'),
               path('M6 45 Q18 37 35 43 Q40 50 33 54 Q18 57 6 55 Z', '#e5e8ca', opacity='.17'),
               path('M62 48 Q78 39 99 45 L105 56 Q82 55 65 60 Z', '#9db098', opacity='.16'),
               path('M12 88 Q30 79 46 86 Q53 90 48 94 Q32 96 14 96 Z', '#e4e7c9', opacity='.15'),
               path('M-4 68 Q5 66 10 70 L14 72 Q7 76-4 75 Z', '#789164', opacity='.67'),
               path('M99 69 Q105 65 110 68 V78 Q105 75 97 75 Z', '#789164', opacity='.64'),
               path('M73 57 L77 61 L76 66', stroke='#789079', stroke_width='.66',
                    stroke_linecap='round', opacity='.32'),
               path('M0 0 H105 V10 H0 Z', BASE)]
    return svg_document((105, 100), (592, 416), '\n'.join(content))


def rasterize(svg_path, png_path, pixels):
    code = ("const sharp=require(process.argv[1]);"
            "sharp(process.argv[2]).resize(Number(process.argv[4]),Number(process.argv[5]),"
            "{fit:'fill'}).flatten({background:'#cbd2b7'}).png().toFile(process.argv[3]);")
    subprocess.run([str(NODE), '-e', code, str(SHARP), str(svg_path), str(png_path),
                    str(pixels[0]), str(pixels[1])], check=True)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    reports = []
    for name, document, pixels in (
        ('courtyard', courtyard_svg(), (1216, 1432)),
        ('threshold', threshold_svg(), (592, 416)),
    ):
        svg_path = ROOT / f'{name}.svg'
        png_path = ROOT / f'{name}.png'
        ET.fromstring(document)
        svg_path.write_text(document, encoding='utf-8')
        rasterize(svg_path, png_path, pixels)
        reports.append({'asset': name, 'svg': str(svg_path), 'png': str(png_path),
                        'pixels': list(pixels), 'authored_stones': len(STONES) if name == 'courtyard' else 4})
    print(json.dumps(reports))


if __name__ == '__main__':
    main()
