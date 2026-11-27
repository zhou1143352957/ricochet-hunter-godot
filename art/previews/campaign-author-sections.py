THEMES = {
    'forest': {'sky': '#dce2c8', 'far': '#b4c8aa', 'middle': '#91ad8e', 'deep': '#648a72', 'ground': '#c4d0a4', 'light': '#edf0ca', 'shade': '#9bb38a', 'path': '#d2bf94', 'stone': '#b6c3a4', 'water': '#7cc0bc', 'leaf': '#90b78f'},
    'bamboo': {'sky': '#d5e4d4', 'far': '#b1cbbb', 'middle': '#8aafa2', 'deep': '#527e6b', 'ground': '#bacdb3', 'light': '#e4e9cc', 'shade': '#90b29b', 'path': '#cfcbac', 'stone': '#a4bdb0', 'water': '#8accc4', 'leaf': '#92c3a6'},
    'meadow': {'sky': '#e5e9c7', 'far': '#c8d5aa', 'middle': '#a8c38d', 'deep': '#7ca078', 'ground': '#c8d59b', 'light': '#eff1c8', 'shade': '#a4bc82', 'path': '#e2d0a2', 'stone': '#c1c8a7', 'water': '#87c9c0', 'leaf': '#add190'},
    'ruins': {'sky': '#ccdcd1', 'far': '#b7cbbf', 'middle': '#92afa1', 'deep': '#638c7e', 'ground': '#bdc9b5', 'light': '#e5e8cb', 'shade': '#98ae9c', 'path': '#d0cfaf', 'stone': '#a5b7a7', 'water': '#88babc', 'leaf': '#83af9b'},
    'autumn': {'sky': '#eed9b5', 'far': '#d6bd95', 'middle': '#bc9e79', 'deep': '#8c7962', 'ground': '#d4bd91', 'light': '#f2e3bd', 'shade': '#b39e74', 'path': '#e4c797', 'stone': '#c1b797', 'water': '#98c4b9', 'leaf': '#dfaf76'},
    'canyon': {'sky': '#eedfc2', 'far': '#d9bfa1', 'middle': '#bd947a', 'deep': '#8f786a', 'ground': '#d6bba0', 'light': '#f0dfbf', 'shade': '#c0a08b', 'path': '#e5cdaa', 'stone': '#baa78f', 'water': '#8bc5c8', 'leaf': '#bcc293'},
    'marsh': {'sky': '#c4d8d0', 'far': '#a6c3b9', 'middle': '#87ac9e', 'deep': '#517f74', 'ground': '#b0c4ac', 'light': '#d8e2c8', 'shade': '#85a695', 'path': '#c4c8a2', 'stone': '#9eb5a6', 'water': '#91bdc4', 'leaf': '#9cc6ad'},
    'cavern': {'sky': '#8eaaa9', 'far': '#8ca5a9', 'middle': '#788f9a', 'deep': '#5a7682', 'ground': '#b9c4cb', 'light': '#dce4df', 'shade': '#8dabb6', 'path': '#c7ccd0', 'stone': '#95acb8', 'water': '#9ecdd9', 'leaf': '#aabccc'},
    'snow': {'sky': '#dcebe7', 'far': '#c2d9d4', 'middle': '#a1c0be', 'deep': '#729c9f', 'ground': '#dce8df', 'light': '#f4f5e8', 'shade': '#b4cece', 'path': '#d7e3d6', 'stone': '#b4caca', 'water': '#a5d2df', 'leaf': '#c1dbd1'},
    'sanctuary': {'sky': '#eee4c6', 'far': '#d6d8b6', 'middle': '#b6c5a2', 'deep': '#829978', 'ground': '#dfd7b7', 'light': '#f3edcf', 'shade': '#bdbd97', 'path': '#e8d7ad', 'stone': '#d1c7a5', 'water': '#abd3ca', 'leaf': '#c7d5a2'},
}


def theme_definitions(theme):
    colors = THEMES[theme]
    return f'''<defs>
<linearGradient id="sky-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{colors['sky']}"/><stop offset="1" stop-color="{colors['middle']}"/></linearGradient>
<linearGradient id="courtyard-wash" x1="0" y1="0" x2="0.55" y2="1"><stop stop-color="{colors['light']}"/><stop offset="0.42" stop-color="{colors['ground']}"/><stop offset="1" stop-color="{colors['shade']}"/></linearGradient>
<linearGradient id="bank-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{colors['shade']}"/><stop offset="1" stop-color="{colors['deep']}"/></linearGradient>
<linearGradient id="southern-meadow" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{colors['ground']}"/><stop offset="1" stop-color="{colors['deep']}"/></linearGradient>
<linearGradient id="path-wash" x1="0" y1="0" x2="0.2" y2="1"><stop stop-color="{colors['path']}"/><stop offset="1" stop-color="{colors['stone']}"/></linearGradient>
<linearGradient id="arch-stone" x1="0" y1="0" x2="1" y2="0.7"><stop stop-color="{colors['light']}"/><stop offset="1" stop-color="{colors['stone']}"/></linearGradient>
<clipPath id="battle-clip"><path d="M22 96H458V644H22Z"/></clipPath>
</defs>'''


def hill_layers(theme):
    color = THEMES[theme]
    return [
        path('M0 0H480V96H0Z', 'url(#sky-wash)'),
        path('M0 42C55 15 98 34 142 19C195 5 236 33 285 18C333 3 368 35 421 22L480 42V99H0Z', color['far']),
        path('M0 61C41 43 72 57 116 39C154 24 187 64 224 50C262 27 301 48 335 41C383 31 439 49 480 69V104H0Z', color['middle']),
        path('M0 80Q40 64 81 79Q111 65 151 83Q190 71 224 81Q265 70 301 83Q334 69 372 78Q423 70 480 84V103H0Z', color['deep']),
    ]


def wooded_backdrop(theme):
    colors = THEMES[theme]
    parts = []
    for index, (x, top, breadth) in enumerate([(40, 13, 24), (92, 24, 18), (145, 5, 23), (331, 15, 24), (389, 8, 20), (440, 26, 23)]):
        parts.append(path(f'M{x-3} 94L{x-2} {top+25}L{x+3} {top+20}L{x+5} 94Z', colors['deep']))
        if theme == 'snow':
            for tip, half in [(top, breadth * 0.5), (top + 13, breadth * 0.7), (top + 26, breadth)]:
                parts.append(path(f'M{x} {tip}L{x+half} {tip+28}Q{x} {tip+22} {x-half} {tip+28}Z', colors['middle']))
                parts.append(path(f'M{x} {tip}L{x+half*0.68} {tip+19}Q{x} {tip+16} {x-half*0.68} {tip+19}Z', colors['light'], opacity=0.88))
        else:
            shade = colors['far'] if index % 2 == 0 else colors['middle']
            parts.append(path(f'M{x-breadth} {top+23}C{x-breadth-11} {top+6} {x-3} {top-2} {x+2} {top+4}C{x+12} {top-5} {x+breadth+10} {top+4} {x+breadth} {top+20}C{x+breadth+7} {top+38} {x-breadth+2} {top+42} {x-breadth} {top+23}Z', shade))
            parts.append(path(f'M{x-breadth+4} {top+18}Q{x-6} {top+3} {x+7} {top+9}', 'none', colors['light'], 1.9, opacity=0.55))
            parts.append(path(f'M{x} {top+41}Q{x-12} {top+30} {x-breadth+8} {top+26} M{x+2} {top+50}Q{x+12} {top+36} {x+breadth-5} {top+28}', 'none', colors['deep'], 2.0))
    return parts


def bamboo_backdrop(colors):
    parts = []
    for index, x in enumerate([39, 61, 84, 110, 138, 338, 369, 400, 424, 447]):
        tilt = [-9, 6, -3, 10][index % 4]
        parts.append(path(f'M{x} 94L{x+tilt} 8L{x+tilt+6} 6L{x+7} 94Z', colors['deep'], colors['middle'], 0.6))
        for y in [27, 49, 73]:
            cx = x + tilt * (94-y) / 86
            parts.append(path(f'M{cx-1:.2f} {y}L{cx+8:.2f} {y-1}', 'none', colors['far'], 1.4))
            parts.append(path(f'M{cx+3:.2f} {y}Q{cx+18:.2f} {y-16} {cx+33:.2f} {y-17}Q{cx+19:.2f} {y-6} {cx+3:.2f} {y}Z', colors['middle']))
    return parts


def ruined_backdrop(colors, ornate=False):
    parts = []
    for x, height in [(58, 58), (111, 69), (348, 64), (407, 52)]:
        top = 93-height
        parts.extend([
            path(f'M{x} 94L{x+3} {top+9}L{x+17} {top+7}L{x+22} 94Z', colors['stone'], colors['deep'], 0.7),
            path(f'M{x-4} {top+7}L{x+25} {top+5}L{x+23} {top+13}H{x-3}Z', colors['light'], colors['middle'], 0.6),
            path(f'M{x+5} {top+18}L{x+7} 87 M{x+16} {top+20}L{x+18} 88', 'none', colors['shade'], 0.9),
        ])
        if not ornate:
            parts.append(path(f'M{x+8} {top+38}L{x+13} {top+45}L{x+9} {top+51}', 'none', colors['deep'], 0.8))
    arch = 'M176 96V57C176 20 199 5 239 6C279 7 304 27 304 60V96H288V62C288 36 267 20 239 21C211 20 192 34 192 60V96Z'
    parts.append(path(arch, 'url(#arch-stone)', colors['middle'], 0.9))
    parts.append(path('M181 57Q183 29 211 18M228 11Q243 8 255 14M276 24Q293 37 297 56', 'none', colors['light'], 2.0))
    parts.append(path('M180 52L194 55M195 26L203 36M231 7L231 23M268 15L261 29M296 48L284 53', 'none', colors['shade'], 1.0))
    if ornate:
        parts.append(path('M211 70L224 59L239 70L254 59L268 71L252 83L239 72L224 83Z', colors['path'], opacity=0.38))
        parts.append(path('M67 88Q136 58 186 86M293 87Q344 61 418 89', 'none', '#d1b372', 3.0, opacity=0.65))
    else:
        parts.append(path('M190 76Q179 60 171 72M297 65Q313 49 320 62M120 81Q138 57 147 72', 'none', colors['deep'], 1.6))
    return parts


def rocky_backdrop(colors, cavern=False):
    if cavern:
        return [
            path('M0 0H480V46L451 39L423 54L397 23L358 47L320 20L284 39L250 12L215 42L174 23L142 49L110 18L76 44L41 24L0 52Z', colors['deep']),
            path('M0 14L44 43L82 22L115 53L150 30L192 59L226 40L265 57L296 26L336 54L379 36L416 64L450 35L480 53V73L427 83L387 61L342 79L301 54L264 72L224 63L186 75L143 63L105 81L66 62L26 82L0 71Z', colors['middle']),
            path('M54 77L66 34L77 48L71 80Z M402 86L418 47L429 59L421 90Z M114 90L124 57L133 70L128 95Z', '#b4cbd0', colors['deep'], 0.7),
            path('M67 42L69 73M420 56L419 79M126 65L126 86', 'none', colors['light'], 1.5, opacity=0.66),
        ]
    return [
        path('M0 64L15 23L55 21L69 42L93 28L124 30L145 78V96H0Z M327 94L341 35L369 18L397 23L407 43L449 29L480 56V100Z', colors['middle']),
        path('M14 23H55L62 35L19 38Z M344 35L369 18L397 23L397 31L357 46Z', colors['far']),
        path('M35 43L26 90L53 93L61 40Z M374 37L357 91L389 97L397 31Z', colors['deep'], opacity=0.28),
        path('M22 54L58 53M19 65L55 65M351 61L388 57M346 77L385 73M412 56L450 54', 'none', colors['light'], 1.05, opacity=0.48),
        path('M76 95L82 69L91 58L98 75L96 95Z M431 94L437 69L446 61L452 77L450 95Z', colors['shade']),
    ]


def meadow_backdrop(colors):
    return [
        path('M0 88C47 64 83 95 124 74C163 53 211 91 254 72C301 51 346 91 391 71C432 51 460 78 480 76V102H0Z', colors['shade']),
        path('M286 88L293 36H301L309 88Z', colors['path'], colors['deep'], 0.7),
        path('M290 38L296 29L304 37Z', colors['light'], colors['middle'], 0.7),
        path('M298 47L273 22L277 17L302 42L324 15L329 19L306 47L330 73L325 77L301 53L279 77L274 73Z', colors['light'], colors['middle'], 0.75),
        path('M51 92V54L67 44L88 55V92Z', colors['stone'], colors['shade'], 0.7),
        path('M45 56L68 39L95 56L89 60L68 47L50 61Z', colors['deep']),
        path('M61 67H75V93H61Z', colors['path']),
    ]


def marsh_backdrop(colors):
    parts = [path('M0 80Q66 65 125 84Q174 62 236 85Q316 64 388 83Q441 69 480 82V99H0Z', colors['far'], opacity=0.44)]
    for x, turn in [(54, -12), (128, 9), (341, -7), (423, 13)]:
        parts.extend([
            path(f'M{x-4} 96L{x+turn} 24L{x+turn+7} 20L{x+5} 96Z', colors['deep']),
            path(f'M{x+turn} 28Q{x-33} 12 {x-48} 33Q{x-20} 38 {x+turn} 34Q{x+35} 11 {x+46} 34Q{x+25} 39 {x+turn} 34', colors['middle']),
            path(f'M{x-34} 31Q{x-34} 49 {x-27} 63M{x-18} 31Q{x-17} 51 {x-13} 57M{x+21} 29Q{x+19} 47 {x+24} 63M{x+36} 32Q{x+31} 52 {x+37} 61', 'none', colors['shade'], 2.0),
        ])
    return parts


def distant_forest(theme):
    colors = THEMES[theme]
    parts = hill_layers(theme)
    if theme in ['forest', 'autumn', 'snow']:
        parts.extend(wooded_backdrop(theme))
    elif theme == 'bamboo':
        parts.extend(bamboo_backdrop(colors))
    elif theme == 'meadow':
        parts.extend(meadow_backdrop(colors))
    elif theme in ['ruins', 'sanctuary']:
        parts.extend(ruined_backdrop(colors, theme == 'sanctuary'))
    elif theme in ['canyon', 'cavern']:
        parts.extend(rocky_backdrop(colors, theme == 'cavern'))
    elif theme == 'marsh':
        parts.extend(marsh_backdrop(colors))
    return parts


def courtyard(theme):
    colors = THEMES[theme]
    parts = [path('M22 96H458V644H22Z', 'url(#courtyard-wash)')]
    washes = [
        ('M22 97H269C258 134 207 151 152 180C97 185 61 172 22 185Z', colors['light'], 0.43),
        ('M329 96H458V281C420 264 399 239 359 216C324 192 325 137 329 96Z', colors['shade'], 0.19),
        ('M22 275C102 244 161 285 233 269C315 251 374 281 458 257V364C376 346 311 375 233 356C156 339 75 368 22 349Z', colors['path'], 0.17),
        ('M22 509C74 483 135 512 188 496C259 488 317 523 382 502C415 496 438 498 458 513V644H22Z', colors['shade'], 0.24),
    ]
    for d, fill, opacity in washes:
        parts.append(path(d, fill, opacity=opacity))
    # These low contrast oval and tapered marks are designed brush clusters.
    for index, (x, y, width, height, turn) in enumerate([
        (71, 171, 38, 12, -8), (366, 179, 45, 14, 9), (155, 215, 47, 11, -5),
        (286, 238, 39, 9, 11), (93, 294, 54, 14, 8), (389, 311, 43, 12, -6),
        (177, 344, 31, 8, 2), (288, 368, 47, 13, -4), (77, 419, 40, 12, 12),
        (361, 438, 48, 11, -7), (208, 472, 38, 10, 6), (123, 527, 50, 12, -4),
        (374, 554, 41, 13, 8), (252, 591, 55, 13, -6), (52, 611, 27, 9, 2),
    ]):
        parts.append(group([
            element('ellipse', cx=0, cy=0, rx=width, ry=height, fill=colors['light'] if index % 2 == 0 else colors['shade'], opacity=0.12),
            path(f'M{-width*0.75:.2f} -1Q0 {-height*0.6:.2f} {width*0.74:.2f} 1', 'none', colors['light'], 1.0, opacity=0.27),
        ], f'translate({x} {y}) rotate({turn})'))
    parts.extend(theme_floor(theme))
    return ['<g clip-path="url(#battle-clip)">', *parts, '</g>']


def floor_stone(x, y, width, height, colors, opacity=0.35):
    return group([
        path(f'M{-width*.47:.2f} {-height*.17:.2f}Q{-width*.22:.2f} {-height*.64:.2f} {width*.29:.2f} {-height*.39:.2f}L{width*.51:.2f} {height*.15:.2f}Q0 {height*.55:.2f} {-width*.46:.2f} {height*.26:.2f}Z', colors['stone'], colors['shade'], 0.7, opacity=opacity),
        path(f'M{-width*.35:.2f} {-height*.14:.2f}Q0 {-height*.53:.2f} {width*.30:.2f} {-height*.26:.2f}', 'none', colors['light'], 1.1, opacity=opacity+0.16),
    ], f'translate({x} {y})')


def theme_floor(theme):
    colors = THEMES[theme]
    parts = []
    if theme in ['forest', 'bamboo', 'meadow', 'autumn']:
        paths = {
            'forest': 'M113 96C104 186 293 205 284 306C268 405 126 428 180 529C206 577 260 608 270 644H344C325 575 238 548 227 493C207 440 334 395 344 308C353 204 181 186 187 96Z',
            'bamboo': 'M172 96L234 96L218 644H143Z',
            'meadow': 'M278 96C299 165 175 232 179 319C194 399 304 454 306 550L276 644H353C377 570 347 475 279 407C209 332 252 220 346 148L338 96Z',
            'autumn': 'M101 96C164 185 286 211 272 301C244 402 154 464 212 553L279 644H350C282 555 236 485 279 427C332 335 351 265 280 202L171 96Z',
        }
        parts.append(path(paths[theme], colors['path'], opacity=0.42))
        for x, y, width in [(83, 160, 58), (341, 214, 49), (101, 333, 45), (365, 403, 56), (99, 535, 50), (327, 592, 54)]:
            parts.append(floor_stone(x, y, width, width*.34, colors, 0.27))
        for x, y, turn in [(43, 230, 16), (430, 315, -22), (38, 479, 9), (424, 577, -9)]:
            parts.append(group([path('M0 0C9 -7 26 -8 32 0C17 3 12 6 0 0Z', colors['deep'], opacity=0.15), path('M5 0Q17 -4 27 -1', 'none', colors['light'], 0.8, opacity=0.40)], f'translate({x} {y}) rotate({turn})'))
        if theme == 'bamboo':
            for x in [71, 138, 305, 380]:
                parts.append(path(f'M{x} 96L{x+77} 644L{x+99} 644L{x+16} 96Z', colors['deep'], opacity=0.05))
        if theme == 'autumn':
            for index, (x, y) in enumerate([(46, 184), (429, 232), (49, 348), (420, 433), (55, 541), (421, 602)]):
                parts.append(group([path('M0 -7L3 -3L8 -4L6 1L9 5L3 5L1 9L-1 4L-6 5L-4 0L-7 -4L-2 -3Z', '#c58d57', opacity=0.34), path('M1 -3L0 6', 'none', '#b08259', 0.5)], f'translate({x} {y}) rotate({index*31})'))
    elif theme == 'ruins':
        for row, y in enumerate([148, 238, 328, 418, 508, 598]):
            for col, x in enumerate([88, 191, 294, 398]):
                x += 19 if row % 2 else 0
                parts.append(floor_stone(x, y, 91, 49, colors, 0.19 + 0.03 * ((row+col) % 3)))
        parts.append(path('M25 372Q77 353 123 371M343 174Q399 149 458 166M326 623Q388 603 451 617', 'none', colors['deep'], 8.0, opacity=0.06))
    elif theme == 'canyon':
        for d in ['M22 163C107 109 214 161 280 138C343 113 411 166 458 151', 'M22 280C131 232 190 290 279 263C361 241 412 285 458 266', 'M22 393C84 376 164 399 224 374C294 350 367 397 458 374', 'M22 523C118 469 198 527 270 492C351 467 418 521 458 501', 'M22 628C123 587 228 627 313 600C362 582 425 619 458 606']:
            parts.append(path(d, 'none', colors['shade'], 10.0, opacity=0.13))
            parts.append(path(d, 'none', colors['light'], 1.0, opacity=0.27))
        for x, y in [(51, 199), (419, 297), (56, 445), (417, 581)]:
            parts.append(floor_stone(x, y, 41, 19, colors, 0.35))
    elif theme == 'marsh':
        for d in ['M22 134Q88 133 94 169Q88 202 22 197Z', 'M458 228Q391 223 385 263Q401 297 458 291Z', 'M22 404Q74 385 98 420Q87 458 22 466Z', 'M458 516Q389 510 383 551Q401 585 458 579Z']:
            parts.append(path(d, colors['middle'], opacity=0.23))
            parts.append(path(d, 'none', colors['light'], 1.1, opacity=0.37))
        for x, y, width in [(154, 160, 72), (275, 234, 69), (192, 316, 78), (268, 406, 73), (175, 495, 84), (286, 586, 78)]:
            parts.append(floor_stone(x, y, width, 24, colors, 0.23))
    elif theme == 'cavern':
        for row, y in enumerate([156, 278, 400, 522, 638]):
            for x in [87, 229, 374]:
                shift = 30 if row % 2 else 0
                parts.append(path(f'M{x+shift-58} {y-30}L{x+shift+8} {y-46}L{x+shift+59} {y-12}L{x+shift+47} {y+25}L{x+shift-31} {y+36}Z', colors['stone'], colors['shade'], 0.8, opacity=0.20))
        parts.append(path('M42 254L61 262L57 279L78 290M430 432L413 446L424 463L407 479M51 562L72 571L68 584', 'none', colors['deep'], 1.0, opacity=0.26))
    elif theme == 'snow':
        for d in ['M22 99H150C128 133 79 155 22 140Z', 'M458 258C407 231 381 257 364 278C396 295 425 293 458 302Z', 'M22 445C68 433 116 449 129 484C97 509 64 499 22 511Z', 'M458 560C427 536 377 557 355 583C383 607 427 605 458 612Z']:
            parts.append(path(d, colors['light'], opacity=0.68))
        for x, y, width in [(108, 190, 64), (329, 294, 61), (168, 378, 56), (321, 475, 66), (168, 574, 59)]:
            parts.append(floor_stone(x, y, width, 20, colors, 0.18))
        parts.append(path('M56 346Q79 338 104 345M377 176Q407 164 437 175M274 625Q301 615 328 621', 'none', colors['light'], 3.0, opacity=0.72))
    elif theme == 'sanctuary':
        parts.extend([
            element('ellipse', cx=240, cy=367, rx=143, ry=142, fill=colors['path'], opacity=0.15),
            element('ellipse', cx=240, cy=367, rx=121, ry=120, fill='none', stroke=colors['shade'], stroke_width=1.15, opacity=0.26),
            element('ellipse', cx=240, cy=367, rx=103, ry=102, fill='none', stroke=colors['light'], stroke_width=2.4, opacity=0.55),
        ])
        for angle in range(0, 360, 45):
            parts.append(group([path('M0 -114L0 -70M-7 -95L0 -101L7 -95', 'none', colors['shade'], 1.1, opacity=0.24)], f'translate(240 367) rotate({angle})'))
        for x, y in [(79, 164), (392, 184), (80, 553), (391, 582)]:
            parts.append(floor_stone(x, y, 77, 43, colors, 0.23))
    return parts


def prop_stone_cluster():
    colors = ['#a7b8a6', '#bbcab0', '#93aa9f', '#c7cfb3']
    parts = [element('ellipse', cx=36, cy=42, rx=29, ry=3.3, fill='#426c63', opacity=0.20)]
    for index, (x, y, width, height) in enumerate([(18, 33, 20, 15), (41, 32, 29, 23), (59, 36, 18, 13), (31, 20, 22, 16)]):
        parts.append(group([
            path(f'M{-width*.49:.2f} 0L{-width*.28:.2f} {-height*.51:.2f}L{width*.19:.2f} {-height*.57:.2f}L{width*.50:.2f} {-height*.19:.2f}L{width*.43:.2f} {height*.33:.2f}Q0 {height*.52:.2f} {-width*.44:.2f} {height*.28:.2f}Z', colors[index], '#4e776b', 0.9),
            path(f'M{-width*.34:.2f} {-height*.13:.2f}Q{-width*.07:.2f} {-height*.50:.2f} {width*.26:.2f} {-height*.27:.2f}', 'none', '#e2e1c0', 1.3),
            path(f'M{width*.35:.2f} {-height*.25:.2f}L{width*.39:.2f} {height*.24:.2f}L0 {height*.36:.2f}', 'none', '#718f83', 0.9),
        ], f'translate({x} {y})'))
    parts.append(path('M14 29Q20 23 24 28Q30 24 34 31L28 34L19 33Z M43 24Q49 20 53 24L55 27H47Z', '#759967', opacity=0.92))
    return document(72, 48, parts, anchor='36 43')


def prop_flower_clump():
    parts = [element('ellipse', cx=32, cy=60, rx=22, ry=2.5, fill='#476b52', opacity=0.17)]
    for x, y, turn in [(21, 57, -47), (35, 59, 32), (44, 58, 59), (29, 60, -16)]:
        parts.append(leaf(x, y, 0.45, turn, '#92b27c', '#608c61'))
    for x, y, color in [(15, 27, '#e3b091'), (30, 17, '#eee1bc'), (47, 29, '#d6a2a0'), (29, 37, '#f1e6c8')]:
        parts.append(path(f'M{x} 59Q{x-4} 40 {x} {y}', 'none', '#678e66', 1.0))
        for turn in [0, 72, 144, 216, 288]:
            parts.append(group([element('ellipse', cx=0, cy=-4, rx=3.2, ry=5.1, fill=color, stroke='#9e8e72', stroke_width=0.35)], f'translate({x} {y}) rotate({turn})'))
        parts.append(element('ellipse', cx=x, cy=y, rx=2.0, ry=2.0, fill='#dab66f'))
    return document(64, 64, parts, anchor='32 60')


def prop_fern():
    parts = [element('ellipse', cx=32, cy=59, rx=22, ry=2.6, fill='#426854', opacity=0.16)]
    for index, turn in enumerate([-55, -24, 16, 51]):
        frond = [path('M0 0Q0 -21 7 -46', 'none', '#426d55', 1.1)]
        for tip in [10, 18, 26, 34, 41]:
            spread = (48-tip)*0.27
            frond.append(path(f'M1 {-tip}Q{-spread} {-tip-7} {-spread-3} {-tip-3}Q{-spread-1} {-tip+2} 1 {-tip+2} M1 {-tip-2}Q{spread+5} {-tip-10} {spread+6} {-tip-5}Q{spread+3} {-tip+1} 1 {-tip+1}', '#7fab80' if index % 2 else '#94b68b', '#5f8969', 0.45))
        parts.append(group(frond, f'translate(32 59) rotate({turn}) scale(.75)'))
    return document(64, 64, parts, anchor='32 60')


def prop_mushroom():
    parts = [element('ellipse', cx=32, cy=59, rx=21, ry=3.1, fill='#466a59', opacity=0.17)]
    for x, y, scale in [(24, 30, 1.0), (45, 44, .60), (12, 48, .40)]:
        parts.append(group([
            path('M-5 7L-7 27Q1 31 7 25L4 7Z', '#e8dfbd', '#8c9d7f', 0.8),
            path('M-20 5Q-17 -16 0 -17Q17 -14 21 6Q2 13 -20 5Z', '#b98371', '#705e58', 1.0),
            path('M-17 7Q0 15 18 7L17 10Q0 17 -16 11Z', '#dcb69a', '#927b69', 0.45),
            path('M-14 -2Q-8 -13 2 -12', 'none', '#e2b392', 1.9),
            element('ellipse', cx=-4, cy=-6, rx=3, ry=2.4, fill='#ecdaba'),
            element('ellipse', cx=11, cy=0, rx=2.4, ry=2.2, fill='#ead6b4'),
        ], f'translate({x} {y}) scale({scale})'))
    return document(64, 64, parts, anchor='32 60')


def prop_crystal():
    parts = [element('ellipse', cx=32, cy=75, rx=22, ry=2.8, fill='#46697d', opacity=0.18)]
    for x, y, scale in [(29, 73, 1.0), (46, 74, .67), (15, 74, .45)]:
        parts.append(group([
            path('M-11 0L-14 -43L-2 -68L11 -42L12 -4L0 3Z', '#8db6c6', '#4f7b8b', 0.9),
            path('M-2 -68L-3 -7L-11 0L-14 -43Z', '#c4d8d5'),
            path('M-2 -68L11 -42L12 -4L-3 -7Z', '#73a4b9'),
            path('M-7 -44L-6 -12M-1 -58L0 -42', 'none', '#eff0d9', 1.3),
        ], f'translate({x} {y}) scale({scale})'))
    return document(64, 80, parts, anchor='32 76')


def prop_lantern():
    parts = [
        element('ellipse', cx=32, cy=74, rx=20, ry=3, fill='#5f7053', opacity=0.18),
        path('M30 72L31 6L35 5L36 72Z', '#8d8160', '#576a54', 0.8),
        path('M33 12Q44 6 51 15V25', 'none', '#68734f', 1.4),
        path('M40 24L60 24L58 44L42 44Z', '#d6ba78', '#7b7652', 0.85),
        path('M39 24L50 18L61 24Z M42 44H58L60 48H40Z', '#8a8b63', '#657450', 0.75),
        path('M44 27H55L54 41H45Z', '#f1df9f'),
        path('M49 27V42', 'none', '#cba367', 0.75),
        path('M20 72Q25 65 29 72Q37 64 43 72L41 75H22Z', '#8b9d68'),
    ]
    return document(64, 80, parts, anchor='32 76')


def prop_masters():
    return {'stone_cluster': prop_stone_cluster(), 'flower_clump': prop_flower_clump(), 'fern': prop_fern(),
            'mushroom': prop_mushroom(), 'crystal': prop_crystal(), 'lantern': prop_lantern()}


def prop_assets():
    dimensions = {'stone_cluster': ([72, 48], [36, 43]), 'flower_clump': ([64, 64], [32, 60]),
                  'fern': ([64, 64], [32, 60]), 'mushroom': ([64, 64], [32, 60]),
                  'crystal': ([64, 80], [32, 76]), 'lantern': ([64, 80], [32, 76])}
    return {kind: {'path': f'res://assets/illustration/{kind}.png', 'canvas': canvas, 'pivot': pivot, 'raster_scale': 3}
            for kind, (canvas, pivot) in dimensions.items()}


def theme_props(theme):
    feature = {'forest': 'fern', 'bamboo': 'fern', 'meadow': 'flower_clump', 'ruins': 'mushroom',
               'autumn': 'mushroom', 'canyon': 'stone_cluster', 'marsh': 'fern', 'cavern': 'crystal',
               'snow': 'crystal', 'sanctuary': 'lantern'}[theme]
    tint = '#ffffff'
    props = [
        {'kind': 'stone_cluster', 'position': [61, 677], 'scale': 0.68, 'rotation': -.05, 'z_index': -17, 'tint': tint},
        {'kind': 'stone_cluster', 'position': [433, 687], 'scale': 0.64, 'rotation': .06, 'z_index': -17, 'tint': tint},
        {'kind': 'stone_cluster', 'position': [130, 746], 'scale': 0.44, 'rotation': -.02, 'z_index': -17, 'tint': tint},
        {'kind': 'stone_cluster', 'position': [361, 749], 'scale': 0.48, 'rotation': .10, 'z_index': -17, 'tint': tint},
    ]
    positions = [(49, 744, .53, -.12), (117, 758, .49, .08), (375, 759, .48, -.08), (436, 744, .58, .11)]
    for x, y, scale, rotation in positions:
        props.append({'kind': feature, 'position': [x, y], 'scale': scale, 'rotation': rotation, 'z_index': 7, 'tint': tint})
    if theme in ['forest', 'bamboo', 'meadow', 'autumn', 'marsh']:
        for x, y, scale, rotation in [(82, 729, .43, -.11), (396, 733, .44, .08)]:
            props.append({'kind': 'flower_clump', 'position': [x, y], 'scale': scale, 'rotation': rotation, 'z_index': 7, 'tint': tint})
    if theme in ['ruins', 'cavern', 'sanctuary']:
        props.extend([
            {'kind': 'lantern', 'position': [153, 748], 'scale': .40, 'rotation': 0.0, 'z_index': 7, 'tint': tint},
            {'kind': 'lantern', 'position': [325, 750], 'scale': .40, 'rotation': 0.0, 'z_index': 7, 'tint': tint},
        ])
    return props
