"""Authored foliage masters with fixed branch roots and padded motion canvases."""


def foliage_path(d, fill, stroke=None, width=1.0, opacity=None):
    attrs = f'd="{d}" fill="{fill}"'
    if stroke:
        attrs += f' stroke="{stroke}" stroke-width="{width}"'
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    return f'<path {attrs} stroke-linecap="round" stroke-linejoin="round"/>'


def foliage_group(parts, transform=None, opacity=None):
    attrs = f' transform="{transform}"' if transform else ''
    if opacity is not None:
        attrs += f' opacity="{opacity}"'
    return f'<g{attrs}>' + ''.join(parts) + '</g>'


def foliage_document(width, height, pivot, parts):
    definitions = '''<defs>
<linearGradient id="foliage-leaf-light" x1="0" y1="0" x2="0.88" y2="1"><stop stop-color="#dbd996"/><stop offset="0.43" stop-color="#adc17a"/><stop offset="1" stop-color="#729765"/></linearGradient>
<linearGradient id="foliage-leaf-jade" x1="0" y1="0" x2="0.9" y2="1"><stop stop-color="#aac987"/><stop offset="0.42" stop-color="#78a574"/><stop offset="1" stop-color="#467b60"/></linearGradient>
<linearGradient id="foliage-leaf-shadow" x1="0" y1="0" x2="0.8" y2="1"><stop stop-color="#73966a"/><stop offset="0.55" stop-color="#4f765b"/><stop offset="1" stop-color="#365744"/></linearGradient>
<linearGradient id="foliage-far-wash" x1="0" y1="0" x2="0.7" y2="1"><stop stop-color="#b4c89b"/><stop offset="0.5" stop-color="#88aa8b"/><stop offset="1" stop-color="#709889"/></linearGradient>
</defs>'''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" data-anchor="{pivot[0]} {pivot[1]}" '
            'data-codeart="storybook-foliage" stroke-linecap="round" stroke-linejoin="round">'
            + definitions + ''.join(parts) + '</svg>\n')


def foliage_leaf(x, y, size, turn, light=1, kind=0):
    fills = ['url(#foliage-leaf-shadow)', 'url(#foliage-leaf-jade)', 'url(#foliage-leaf-light)']
    contour = (
        'M0 0 C-8 -6 -13 -17 -10 -27 C-8 -33 -3 -38 1 -40 '
        'C7 -35 12 -27 12 -18 C11 -9 5 -3 0 0Z'
        if kind == 0 else
        'M0 0 C-3 -3 -10 -6 -11 -11 C-15 -14 -13 -20 -8 -20 '
        'C-15 -25 -10 -31 -5 -28 C-10 -34 -5 -39 0 -35 '
        'C1 -41 7 -41 8 -36 C15 -37 15 -30 10 -28 '
        'C17 -25 15 -19 10 -18 C14 -13 10 -8 6 -8 C7 -3 2 -1 0 0Z'
    )
    parts = [
        foliage_path(contour, fills[light], '#3c634c', 0.85),
        foliage_path('M0 -1 C1 -11 0 -24 1 -35', 'none', '#3e6b4f', 0.8, .80),
        foliage_path('M1 -10 Q-5 -12 -8 -17 M1 -19 Q-5 -20 -7 -27 '
                     'M1 -12 Q7 -15 9 -21 M1 -25 Q6 -27 7 -32',
                     'none', '#466f51', .55, .74),
        foliage_path('M-6 -26 Q-5 -33 0 -36 M-7 -21 Q-9 -16 -5 -11',
                     'none', '#e4de9d', 1.35, .66 if light == 2 else .43),
        foliage_path('M5 -28 Q10 -20 6 -13 Q5 -18 3 -20Z',
                     '#385f49', opacity=.16),
    ]
    return foliage_group(parts, f'translate({x} {y}) rotate({turn}) scale({size})')


def foliage_bough_left():
    parts = [
        foliage_path('M13 125 C38 113 55 96 81 85 C104 76 121 73 137 58 '
                     'C156 42 182 43 201 31', 'none', '#354d40', 7.2),
        foliage_path('M13 124 C40 110 56 94 81 84 C104 75 121 72 138 57 '
                     'C156 43 180 41 199 30', 'none', '#847d54', 4.4),
        foliage_path('M17 122 C40 108 55 95 74 87 M115 72 Q134 63 145 51 '
                     'M160 46 Q179 44 192 36', 'none', '#c2ad70', 1.2),
        foliage_path('M43 107 Q38 81 30 65 M70 91 Q77 65 88 42 '
                     'M95 80 Q115 55 128 30 M123 69 Q149 75 166 92 '
                     'M154 48 Q163 29 174 20', 'none', '#4e6145', 2.6),
        foliage_path('M45 105 Q43 85 33 71 M75 85 Q82 64 87 50 '
                     'M101 76 Q116 55 125 37 M130 71 Q147 78 159 88',
                     'none', '#b7b477', .85),
    ]
    leaves = [
        (36, 99, .87, -53, 0, 0), (47, 102, .86, 42, 1, 1),
        (57, 96, .95, -28, 1, 0), (70, 90, .94, 66, 2, 0),
        (74, 85, .97, -34, 1, 1), (89, 79, .98, 33, 2, 0),
        (101, 77, .79, -63, 0, 1), (117, 71, .96, 68, 1, 0),
        (127, 65, .92, -23, 2, 1), (144, 53, .91, 45, 1, 0),
        (158, 50, .84, -32, 2, 0), (175, 47, .80, 36, 2, 1),
        (191, 36, .63, -8, 1, 0), (158, 84, .71, 112, 1, 0),
        (152, 83, .80, -49, 0, 1), (61, 113, .74, 79, 0, 0),
        (104, 101, .77, 108, 1, 1), (130, 98, .81, 55, 2, 0),
        (34, 81, .61, -35, 2, 0), (87, 52, .63, -19, 2, 1),
        (122, 43, .62, 22, 1, 0), (177, 65, .65, 79, 0, 0),
    ]
    parts += [foliage_leaf(*leaf) for leaf in leaves]
    parts += [
        foliage_path('M25 116 Q31 115 35 110 M82 86 Q86 83 91 84 '
                     'M141 57 Q146 55 150 53', 'none', '#d1c789', .85),
        foliage_path('M23 117 Q27 120 32 118 M111 77 Q114 80 119 77',
                     'none', '#313f32', .8, .45),
    ]
    return foliage_document(216, 144, (12, 126), parts)


def foliage_bough_right():
    parts = [
        foliage_path('M203 126 C184 109 170 88 145 81 C126 77 111 62 98 48 '
                     'C78 30 52 32 29 22', 'none', '#314d40', 7.1),
        foliage_path('M202 124 C182 106 170 86 144 79 C125 74 111 61 97 47 '
                     'C79 33 54 31 30 21', 'none', '#758056', 4.2),
        foliage_path('M196 121 Q178 99 164 90 M137 76 Q116 62 105 48 '
                     'M86 39 Q59 31 38 27', 'none', '#c2b879', 1.25),
        foliage_path('M182 103 Q183 75 179 54 M154 84 Q143 58 143 40 '
                     'M127 68 Q102 77 88 95 M105 52 Q102 32 85 17 '
                     'M59 30 Q43 46 30 54', 'none', '#435e42', 2.65),
        foliage_path('M180 98 Q179 75 178 63 M147 76 Q142 57 143 47 '
                     'M122 70 Q105 79 93 90', 'none', '#afa86d', .85),
    ]
    leaves = [
        (185, 105, .78, 39, 0, 0), (174, 99, .93, -42, 1, 1),
        (165, 87, .91, 20, 1, 0), (151, 80, .97, -65, 2, 0),
        (143, 75, .84, 36, 1, 1), (130, 65, .93, -27, 1, 0),
        (115, 58, .82, 48, 0, 0), (103, 48, .94, -55, 2, 1),
        (87, 41, .74, 17, 2, 0), (70, 35, .76, -47, 1, 0),
        (48, 29, .65, -62, 2, 1), (29, 31, .53, 3, 1, 0),
        (101, 87, .83, -115, 0, 1), (96, 89, .72, 41, 1, 0),
        (141, 103, .80, -103, 1, 1), (170, 116, .70, -72, 0, 0),
        (51, 46, .66, -93, 1, 0), (33, 57, .61, 22, 1, 1),
        (178, 68, .62, -12, 2, 0), (140, 48, .59, 33, 2, 1),
        (83, 24, .53, -48, 1, 0),
    ]
    parts += [foliage_leaf(*leaf) for leaf in leaves]
    parts += [foliage_path('M190 114 L185 111 M157 85 L153 81 '
                          'M104 55 L99 51 M45 29 L39 28', 'none', '#dfd094', .9)]
    return foliage_document(216, 144, (204, 126), parts)


def foliage_crown_far():
    parts = [
        foliage_path('M10 80 C9 67 19 57 34 57 C32 42 47 30 61 35 '
                     'C67 21 83 22 92 32 C105 20 122 29 123 41 '
                     'C140 38 153 49 151 62 C165 61 177 71 174 85 '
                     'C184 98 174 112 162 113 C159 125 144 130 132 123 '
                     'C120 133 105 126 99 121 C85 129 69 123 62 117 '
                     'C48 126 33 116 34 105 C18 109 8 97 10 80Z',
                     'url(#foliage-far-wash)', '#6d927a', .8),
        foliage_path('M305 74 C303 60 317 52 329 53 C326 38 339 30 350 33 '
                     'C358 20 375 24 379 36 C392 27 405 35 408 45 '
                     'C421 34 438 41 438 54 C456 52 469 65 464 80 '
                     'C476 93 468 108 455 109 C451 125 433 130 420 123 '
                     'C407 132 395 125 389 119 C373 128 358 123 351 117 '
                     'C336 125 322 116 322 105 C309 104 300 90 305 74Z',
                     'url(#foliage-far-wash)', '#6d927a', .8),
        foliage_path('M17 88 C33 83 39 92 40 104 C51 103 54 116 68 116 '
                     'C81 111 84 118 97 114 C109 122 126 115 133 116 '
                     'C147 111 164 107 170 98 C169 113 160 119 149 117 '
                     'C140 127 125 126 118 120 C109 130 97 124 91 119 '
                     'C76 126 64 120 62 114 C49 121 37 114 38 105 '
                     'C23 106 17 98 17 88Z', '#658a79', opacity=.35),
        foliage_path('M313 85 C323 80 333 89 336 101 C352 99 355 109 366 111 '
                     'C379 105 389 112 399 114 C412 113 421 113 428 107 '
                     'C437 112 451 103 461 94 C461 111 451 119 440 119 '
                     'C430 127 416 123 411 120 C397 128 387 121 381 117 '
                     'C369 125 355 117 352 113 C338 117 326 110 326 102 '
                     'C315 103 312 91 313 85Z', '#668b7c', opacity=.32),
        foliage_path('M27 66 C31 53 43 49 51 52 C57 40 68 38 77 43 '
                     'C88 34 98 43 98 50 C110 43 121 51 121 59 '
                     'C133 53 143 62 142 69 C125 75 118 69 111 67 '
                     'C100 74 93 68 88 63 C76 70 65 65 64 59 '
                     'C47 67 42 62 35 66Z', '#c5d2a5', opacity=.65),
        foliage_path('M323 64 C327 49 339 45 348 51 C354 39 366 38 375 45 '
                     'C387 38 396 46 395 53 C408 47 417 54 418 61 '
                     'C433 53 445 62 446 72 C433 77 423 70 418 68 '
                     'C405 75 396 67 389 64 C374 71 365 64 364 60 '
                     'C348 69 340 61 334 66Z', '#c1d0a3', opacity=.63),
        foliage_path('M47 91 Q65 79 81 80 M101 99 Q122 89 136 91 '
                     'M335 88 Q351 76 368 81 M393 98 Q414 87 431 92',
                     'none', '#a9c39d', 1.3, .60),
        foliage_path('M44 59 Q57 54 65 57 M87 42 Q95 43 98 48 '
                     'M328 60 Q340 53 348 57 M394 50 Q408 48 414 55',
                     'none', '#dae0b6', 1.4, .66),
    ]
    for x, y, size, turn, light, kind in [
        (43, 88, .40, -53, 1, 0), (68, 72, .46, 26, 2, 1),
        (91, 99, .44, -30, 1, 0), (122, 73, .42, 49, 2, 0),
        (148, 91, .35, 33, 1, 1), (334, 90, .39, -38, 1, 0),
        (359, 72, .45, 26, 2, 1), (389, 99, .43, -23, 1, 0),
        (423, 77, .41, 34, 2, 0), (449, 91, .35, -37, 1, 1),
    ]:
        parts.append(foliage_group([foliage_leaf(x, y, size, turn, light, kind)], opacity=.48))
    return foliage_document(480, 156, (240, 144), parts)


def foliage_reed_clump():
    parts = [
        foliage_path('M32 103 C28 79 25 47 20 14 C25 39 32 61 33 79Z',
                     '#4c7654', '#345c44', .65),
        foliage_path('M33 103 C33 67 41 40 47 24 C44 53 41 73 37 99Z',
                     '#83a363', '#436745', .65),
        foliage_path('M30 103 C24 83 15 70 12 55 C25 67 29 77 34 99Z',
                     '#71965c', '#3f6a48', .65),
        foliage_path('M36 102 C40 81 48 67 53 58 C51 77 44 91 39 103Z',
                     '#b0bb72', '#557646', .65),
        foliage_path('M32 101 Q28 61 21 20 M34 100 Q39 63 46 30 '
                     'M31 101 Q22 77 15 61 M37 101 Q45 80 50 64',
                     'none', '#c9ce91', .82, .79),
        foliage_path('M33 102 C35 86 31 70 29 55 M34 96 Q43 76 43 58',
                     'none', '#3c6648', 1.1),
        foliage_leaf(28, 77, .53, -34, 1, 1),
        foliage_leaf(33, 84, .56, 31, 2, 0),
        foliage_leaf(28, 92, .48, -49, 0, 0),
        foliage_leaf(35, 95, .46, 55, 1, 1),
        foliage_path('M36 93 Q43 74 43 54', 'none', '#54764d', .9),
        foliage_path('M43 54 C40 54 38 51 40 49 C40 45 44 46 45 49 '
                     'C47 46 51 48 49 51 C52 53 49 56 46 55 C45 58 42 57 43 54Z',
                     '#f1e6ba', '#b6ac7d', .4),
        '<circle cx="44.5" cy="52" r="1.4" fill="#d5a85c"/>',
        foliage_path('M20 45 Q18 34 17 28', 'none', '#456a48', .9),
        foliage_path('M16 28 C13 24 14 20 17 21 C21 22 22 26 19 30Z',
                     '#c8bb79', '#8c9160', .5),
        foliage_path('M15 23 L19 27', 'none', '#e8db9e', .75),
        foliage_path('M28 102 Q34 99 40 103', 'none', '#395d42', 1.1),
    ]
    return foliage_document(64, 112, (32, 103), parts)


def foliage_masters():
    return {
        'bough_left': foliage_bough_left(),
        'bough_right': foliage_bough_right(),
        'crown_far': foliage_crown_far(),
        'reed_clump': foliage_reed_clump(),
    }
