"""Author the forest courtyard as editable, portable SVG illustrations."""

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape


SOURCE = Path(__file__).resolve().parent


def element(tag, **attributes):
    attributes = {
        key.replace("_", "-"): value
        for key, value in attributes.items()
        if value is not None
    }
    values = " ".join(
        f'{name}="{escape(str(value))}"' for name, value in attributes.items()
    )
    return f"<{tag} {values}/>"


def path(d, fill, stroke=None, width=1.0, **attributes):
    return element(
        "path",
        d=d,
        fill=fill,
        stroke=stroke,
        stroke_width=width if stroke else None,
        stroke_linecap="round" if stroke else None,
        stroke_linejoin="round" if stroke else None,
        **attributes,
    )


def group(contents, transform=None, opacity=None):
    attributes = ""
    if transform:
        attributes += f' transform="{transform}"'
    if opacity is not None:
        attributes += f' opacity="{opacity}"'
    return "<g" + attributes + ">" + "".join(contents) + "</g>"


def leaf(x, y, scale=1.0, turn=0.0, color="#90b58e", shade="#5c9276"):
    return group(
        [
            path(
                "M0 0 C-9 -10 -11 -21 -5 -33 C4 -30 12 -18 9 -7 C7 -2 3 0 0 0Z",
                color,
                "#527d62",
                0.7,
            ),
            path("M0 0 C0 -10 -1 -21 -5 -30", "none", shade, 0.8),
            path("M-1 -10 Q-6 -14 -7 -20 M-2 -18 Q3 -20 5 -24", "none", shade, 0.5),
            path("M-4 -29 C-8 -22 -7 -16 -5 -12", "none", "#d7e0b9", 1.25),
        ],
        f"translate({x} {y}) rotate({turn}) scale({scale})",
    )






def document(width, height, contents, definitions="", anchor=None):
    anchor_attribute = f' data-anchor="{anchor}"' if anchor else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" data-codeart="storybook"{anchor_attribute}>\n'
        + definitions
        + "\n".join(contents)
        + "\n</svg>\n"
    )


# The sampled water ribbon is also the contract used by the runtime flow map.
RIVER_KNOTS = [
    [14, -30, 35], [14, 70, 32], [13, 170, 27], [13, 285, 25],
    [13, 402, 27], [13, 516, 28], [15, 601, 29], [21, 640, 40],
    [58, 670, 64], [121, 684, 78], [198, 687, 82],
    [283, 684, 82], [376, 680, 86], [511, 694, 103],
]


def river_centerline():
    points = []
    for index in range(len(RIVER_KNOTS) - 1):
        a = RIVER_KNOTS[max(0, index - 1)]
        b = RIVER_KNOTS[index]
        c = RIVER_KNOTS[index + 1]
        d = RIVER_KNOTS[min(len(RIVER_KNOTS) - 1, index + 2)]
        for step in range(20):
            t = step / 20
            value = [0.5 * (2 * b[axis] + (-a[axis] + c[axis]) * t
                     + (2 * a[axis] - 5 * b[axis] + 4 * c[axis] - d[axis]) * t * t
                     + (-a[axis] + 3 * b[axis] - 3 * c[axis] + d[axis]) * t * t * t)
                     for axis in range(3)]
            points.append([round(number, 3) for number in value])
    points.append(RIVER_KNOTS[-1])
    return points


def ribbon_edges(points, half_width=0.5):
    left, right = [], []
    for index, point in enumerate(points):
        previous = points[max(0, index - 1)]
        following = points[min(len(points) - 1, index + 1)]
        dx, dy = following[0] - previous[0], following[1] - previous[1]
        length = math.hypot(dx, dy)
        normal = (-dy / length, dx / length)
        distance = point[2] * half_width
        left.append((point[0] + normal[0] * distance, point[1] + normal[1] * distance))
        right.append((point[0] - normal[0] * distance, point[1] - normal[1] * distance))
    return left, right


def polyline(points, closed=False):
    first, *others = points
    result = f'M{first[0]:.3f} {first[1]:.3f}'
    result += ' '.join(f'L{x:.3f} {y:.3f}' for x, y in others)
    return result + ('Z' if closed else '')


def ribbon(points, half_width=0.5):
    left, right = ribbon_edges(points, half_width)
    return polyline(left + list(reversed(right)), True)


def distant_forest():
    parts = [
        path('M0 0H480V156H0Z', 'url(#sky-wash)'),
        path('M0 65 C39 29 72 41 111 23 C149 7 167 26 196 37 C223 11 254 18 279 35 C319 11 346 20 374 38 C416 19 448 34 480 51V156H0Z', '#b4c8b0'),
        path('M0 97 C36 56 75 63 104 72 C137 51 170 69 191 86 C222 63 252 67 273 83 C307 49 343 60 365 83 C403 60 444 79 480 90V156H0Z', '#8da98e'),
        path('M0 122 C31 94 62 102 83 109 C116 87 148 100 163 118 C195 95 225 103 243 120 C276 93 306 98 327 116 C361 93 391 94 411 115 C441 102 467 105 480 117V156H0Z', '#6d917c'),
        path('M0 149 Q39 140 76 148 Q99 143 120 149 L480 145V164H0Z', '#537b68'),
    ]
    # Bare trunks stay fixed while their separate crown layer moves in wind.
    for x, width, tilt, color in [(49, 10, -7, '#6d8b79'), (99, 8, 6, '#6c8b76'),
                                   (153, 7, -5, '#78987e'), (325, 11, 8, '#678676'),
                                   (392, 8, -6, '#6b8978'), (444, 11, 7, '#607f70')]:
        parts.append(path(f'M{x} 153 C{x+width} 136 {x+tilt} 117 {x+tilt+3} 84 L{x+tilt+width} 78 C{x+tilt+width-4} 109 {x+width+3} 125 {x+width+5} 153Z', color))
        parts.append(path(f'M{x+tilt+5} 112 Q{x-11} 99 {x-10} 91 M{x+tilt+width-2} 127 Q{x+21} 109 {x+23} 97', 'none', color, 3))
        parts.append(path(f'M{x+width-3} 144 Q{x+width-6} 129 {x+tilt+6} 113', 'none', '#acc1a1', 0.8, opacity=0.52))
    parts.extend([
        path('M186 146 L187 88 C187 55 210 35 241 36 C273 37 294 56 294 88 L295 146 L277 146 L277 91 C277 68 263 55 240 55 C216 55 204 69 204 91 L203 146Z', 'url(#arch-stone)', '#849a7d', 1.1),
        path('M189 85L203 87 M194 65L208 73 M208 47L219 60 M232 38L233 55 M254 40L252 57 M275 50L264 62 M289 71L276 78 M293 104L278 106 M189 112L203 112 M188 130L203 130 M278 130L294 128', 'none', '#95a58b', 1.15),
        path('M193 82C193 68 206 52 222 48 M234 41Q242 40 249 43 M274 55Q284 62 286 70', 'none', '#e6ddbb', 2, opacity=0.9),
        path('M204 94 Q196 106 199 119 M279 91 Q286 112 282 126', 'none', '#6d9274', 2),
        path('M190 116Q183 111 185 98 M292 108Q303 100 299 91', 'none', '#668c70', 1.2),
        path('M206 52 C210 47 216 47 219 51 C216 57 209 59 206 52Z M282 91 C279 83 286 79 291 81 C294 87 288 93 282 91Z', '#94ae81'),
        path('M219 146 L262 146 L268 154 L212 154Z', '#668e70'),
        path('M217 137 C215 126 220 121 223 125 L225 142Z M257 143 C258 129 262 126 265 132 L264 146Z', '#86a57a'),
    ])
    return parts


def river_banks(points):
    parts = [
        path('M0 145H32V642L0 667Z M452 145H480V643L452 651Z', '#436f5c'),
        path('M0 627 C67 612 117 633 163 633 C205 623 245 644 297 628 C340 618 393 636 480 622V800H0Z', 'url(#bank-wash)'),
        path(ribbon(points, 0.68), '#3f685b'),
        path(ribbon(points, 0.595), '#8f9470', opacity=0.86),
        path('M0 747 C52 715 90 731 139 732 C168 719 200 737 237 729 C278 724 315 742 351 730 C405 717 444 724 480 743V800H0Z', 'url(#southern-meadow)'),
        path('M173 749 C202 738 283 736 309 749 L312 800H164Z', 'url(#path-wash)'),
        path('M176 752 Q241 743 308 752 M187 778Q240 769 295 777', 'none', '#dec596', 1.1, opacity=0.9),
        path('M12 147 L27 153L27 623L18 628 C24 591 20 559 20 531 C24 501 21 463 20 431 C24 399 20 365 20 331 C24 298 18 264 21 230 C26 204 24 180 12 147Z', '#7b9472'),
        path('M453 157 C465 177 459 205 463 229 C459 258 465 280 460 306 C463 334 455 361 460 387 C456 415 463 442 459 473 C464 500 459 532 462 558 C458 585 465 608 458 636 L452 636V157Z', '#577e62'),
        path('M26 159L26 621 M455 173Q460 257 455 307 M455 411Q460 490 455 598', 'none', '#abbb8e', 1.2, opacity=0.7),
    ]
    # Hand-placed washes and exposed stones describe the banks without a noise fill.
    for d, fill in [
        ('M43 637C68 628 95 638 105 652 C77 654 66 646 43 647Z', '#7fa174'),
        ('M119 645C131 633 153 637 171 645L176 659C155 660 135 651 119 645Z', '#94ae7a'),
        ('M302 645C322 629 348 636 362 647L347 655C330 651 316 659 302 645Z', '#86a377'),
        ('M370 647C387 635 416 635 436 646L429 660C403 657 391 663 370 647Z', '#6b956a'),
        ('M58 745C71 732 95 737 105 745Q84 754 58 745Z', '#9bab72'),
        ('M335 746C346 733 373 734 390 745Q369 756 335 746Z', '#a0b47d'),
        ('M7 763C27 750 47 757 65 765L49 776L17 777Z', '#557a54'),
        ('M424 765C441 751 469 756 480 763V790H439Z', '#587d57'),
    ]:
        parts.append(path(d, fill, opacity=0.65))
    for d, fill in [
        ('M50 646C46 638 51 632 61 632 C72 632 79 641 75 648Z', '#a1a18a'),
        ('M117 640C119 631 130 628 139 633 L145 643 C134 648 124 646 117 640Z', '#b9b493'),
        ('M354 642C354 633 366 629 375 634 L381 644C372 647 362 648 354 642Z', '#949f86'),
        ('M421 644 C419 635 430 629 440 635 L445 646 C438 649 428 650 421 644Z', '#b0af8e'),
        ('M52 750 C51 742 61 738 70 742L74 750L64 755Z', '#a9ac8d'),
        ('M388 750 C392 741 404 742 411 749L408 756L396 758Z', '#a9ad8e'),
    ]:
        parts.append(path(d, fill, '#4e7460', 0.7))
    return parts


def courtyard():
    parts = [path('M36 156H444V624H36Z', 'url(#courtyard-wash)')]
    # Broad, shaped pigment glazes give the floor a readable hand-painted surface.
    for d, fill, opacity in [
        ('M36 159H235 C225 200 191 219 146 238 C119 271 74 282 36 270Z', '#f8e4ac', 0.46),
        ('M214 156H444V314 C393 306 361 281 334 253 C297 230 253 207 214 156Z', '#c5d0a6', 0.23),
        ('M36 320C79 327 120 311 170 324 C222 343 276 326 321 339 C364 345 406 322 444 329V402 C397 391 362 413 317 402 C271 386 221 407 171 393 C121 377 83 399 36 389Z', '#e4d4a5', 0.23),
        ('M36 527C87 506 131 537 177 526 C225 515 269 540 319 529 C367 516 403 539 444 533V624H36Z', '#a9bb8c', 0.18),
        ('M36 230C80 211 109 230 116 263 C101 276 81 281 36 275Z', '#92a47b', 0.13),
        ('M444 403C410 386 384 402 383 430 C394 450 415 446 444 458Z', '#879e80', 0.14),
    ]:
        parts.append(path(d, fill, opacity=opacity))
    stones = [
        ('M57 203 C79 189 106 190 126 204L128 220 C99 229 78 222 61 220Z', '#eee2b8'),
        ('M302 201 C324 194 352 201 367 214L359 230 C340 235 316 226 303 218Z', '#eadfba'),
        ('M73 311 C92 300 119 303 135 317L133 330 C112 338 88 332 74 324Z', '#e8dab1'),
        ('M305 339 C328 327 356 335 375 347L369 364 C347 370 321 361 307 355Z', '#eadbb4'),
        ('M54 448 C75 438 100 445 114 455L108 470 C86 476 66 468 53 462Z', '#f1e4bd'),
        ('M300 473 C320 462 350 466 367 480L361 498 C339 501 313 492 300 485Z', '#eadbb1'),
        ('M77 559 C97 548 124 553 146 566L139 582 C117 587 94 582 78 573Z', '#e9ddb8'),
        ('M302 575 C323 566 350 570 370 583L365 601 C340 606 316 597 303 590Z', '#eee2bb'),
    ]
    for d, fill in stones:
        parts.append(path(d, fill, '#c4c5a0', 0.55, opacity=0.55))
    parts.extend([
        path('M58 204Q92 193 117 206 M76 313Q101 303 127 316 M58 449Q82 442 107 454 M80 560Q106 552 136 565 M305 477Q332 468 358 480', 'none', '#fff0ce', 0.9, opacity=0.72),
        path('M36 175 C68 170 84 197 74 208 C63 219 62 228 75 238 C87 243 82 258 64 265 L36 273Z', '#557a5c', opacity=0.13),
        path('M36 295 C55 285 73 294 65 306 C82 307 79 322 65 325 C70 338 55 346 36 341Z', '#63876a', opacity=0.11),
        path('M444 186 C423 179 405 194 416 210 C400 221 407 237 425 235 C421 254 435 260 444 254Z', '#527c64', opacity=0.13),
        path('M444 517 C414 506 404 526 418 540 C402 550 408 566 427 565 C423 579 439 586 444 579Z', '#5a8267', opacity=0.13),
        path('M114 275L121 282L118 290 M282 294L277 302L285 310 M72 403L78 410L75 419 M392 428L384 434L390 443 M188 482L195 489L191 498 M278 552L269 558L273 566', 'none', '#b6bb93', 0.75, opacity=0.52),
        path('M48 250Q55 243 63 247 Q59 255 48 250Z M421 380Q430 372 437 378 Q431 385 421 380Z M47 536Q53 527 62 532Q59 541 47 536Z M423 595Q432 588 438 594Q430 602 423 595Z', '#a3b78a', opacity=0.55),
    ])
    return parts


def stone_frame():
    parts = [
        path('M27 148H453V157H27Z', '#789275', '#4b715c', 0.9),
        path('M27 148H453V152H27Z', '#bdc4a2'),
        path('M30 150H450', 'none', '#e3ddae', 1.2),
        path('M27 156H36V624L27 637Z', '#768d73', '#4c705c', 0.8),
        path('M444 156H453V637L444 624Z', '#66856e', '#456c5b', 0.8),
        path('M28 160H32V621L28 628Z M446 160H450V627L446 621Z', '#a9b894'),
        path('M30 169V615 M447 169V615', 'none', '#d9dab1', 0.8),
        path('M27 624H190L186 639H27Z M290 624H453V639H296Z', '#6e8b70', '#4b705c', 0.85),
        path('M28 624H190L187 629H28Z M290 624H452V629H293Z', '#bec6a1'),
        path('M30 626H187 M293 626H450', 'none', '#f0e4bc', 0.85),
    ]
    joints = [
        'M70 148V156 M131 148V156 M197 148V156 M263 148V156 M331 148V156 M396 148V156',
        'M28 216L35 214 M28 279L35 281 M28 347L35 345 M28 412L35 414 M28 478L35 476 M28 548L35 550',
        'M445 216L452 214 M445 279L452 281 M445 347L452 345 M445 412L452 414 M445 478L452 476 M445 548L452 550',
        'M76 626V635 M134 626V635 M350 626V635 M407 626V635',
    ]
    for d in joints:
        parts.append(path(d, 'none', '#748d71', 0.95))
    parts.extend([
        path('M28 246L33 240L36 247 M28 467L34 461 M446 314L451 308 M445 575L452 569 M114 150L123 155L129 152 M370 625L383 631', 'none', '#879873', 0.7),
        path('M28 191L33 186L35 189 M27 365L34 358 M27 574L33 567 M447 230L452 225 M446 454L452 448 M168 149Q175 153 183 150 M319 624Q328 629 337 626', 'none', '#9db17c', 1.3),
    ])
    return parts


def water_surface(points):
    water_defs = """<defs>
<clipPath id="water-visible"><path d="M0 0H480V800H0Z M36 156V624H444V156Z" clip-rule="evenodd" fill-rule="evenodd"/></clipPath>
<clipPath id="river-shape"><path d="RIVER_OUTLINE"/></clipPath>
<linearGradient id="water-wash" x1="0" y1="0" x2="0.3" y2="1"><stop stop-color="#77b9b4"/><stop offset="0.5" stop-color="#599b9e"/><stop offset="0.77" stop-color="#529ba5"/><stop offset="1" stop-color="#86c2b6"/></linearGradient>
</defs>"""
    water_defs = water_defs.replace('RIVER_OUTLINE', ribbon(points))
    left, right = ribbon_edges(points, 0.5)
    inner_left, inner_right = ribbon_edges(points, 0.39)
    parts = [
        path(ribbon(points), 'url(#water-wash)', '#326c77', 0.8),
        path(ribbon(points, 0.36), '#347d88', opacity=0.32),
        path(polyline(left + list(reversed(inner_left)), True), '#b2d6bb', opacity=0.59),
        path(polyline(right + list(reversed(inner_right)), True), '#a6d0bd', opacity=0.31),
        path(polyline(left), 'none', '#e0e2bc', 0.85, opacity=0.52),
        path(polyline(right), 'none', '#315f69', 1.5, opacity=0.72),
    ]
    # Long, quiet glazes leave room for the runtime's moving current highlights.
    glazes = [
        ('M27 654C60 648 93 667 141 664 C178 665 200 672 223 668 C267 663 286 672 321 667 C355 662 410 665 462 679', '#d7e0b9', 2.4, 0.30),
        ('M38 676C72 679 106 694 143 691 C181 688 204 698 246 694 C281 691 322 699 355 692 C397 687 437 695 480 704', '#add9c6', 3.2, 0.23),
        ('M17 638C27 659 62 674 97 676 M110 698C138 704 158 699 179 704 M283 707C318 702 339 710 365 703 M407 670C431 671 448 679 473 680', '#baded0', 1.0, 0.40),
        ('M35 706C70 695 99 711 128 708 M290 661C321 654 341 661 366 657 M389 713C422 709 448 722 480 716', '#3a818a', 3.2, 0.26),
        ('M6 73C10 94 8 113 9 137 M7 171C12 194 7 221 9 245 M9 331C11 353 7 375 8 394 M9 469C12 490 8 506 11 530 M11 564C9 579 14 597 15 613', '#d7e3c6', 0.8, 0.43),
    ]
    for d, color, width, opacity in glazes:
        parts.append(path(d, 'none', color, width, opacity=opacity))
    reflections = [
        ('M47 652 C59 651 64 659 63 665 C76 661 81 668 78 675 C67 679 56 667 47 672Z', '#477c6b'),
        ('M129 650 C142 648 151 658 149 665 C139 669 131 660 128 668Z', '#61927b'),
        ('M334 645 C346 645 359 651 355 661 C366 658 374 666 370 672 C355 675 341 663 334 670Z', '#397b72'),
        ('M406 644 C419 639 433 649 431 657 C419 660 411 652 406 661Z', '#477d72'),
    ]
    for d, color in reflections:
        parts.append(path(d, color, opacity=0.19))
    return document(480, 800, ['<g clip-path="url(#water-visible)"><g clip-path="url(#river-shape)">', *parts, '</g></g>'], water_defs)


def bridge():
    parts = [
        path('M184 625L297 625L314 754L166 754Z', '#274f4b', opacity=0.16),
        path('M196 624H284L304 746L176 746Z', '#675740', '#4b5342', 1.0),
        path('M196 624H284L300 741L180 741Z', '#b59661'),
    ]
    shades = ['#b6955f', '#c5a36b', '#bd9c64', '#c9a874', '#bfa16f', '#b89964']
    for index in range(10):
        top, bottom = 624 + index * 11.6, 624 + (index + 1) * 11.6
        half_top = 44 + (top - 624) * 0.14
        half_bottom = 44 + (bottom - 624) * 0.14
        board = [(240 - half_top, top), (240 + half_top, top),
                 (240 + half_bottom, bottom), (240 - half_bottom, bottom)]
        parts.append(path(polyline(board, True), shades[index % len(shades)], '#785e42', 0.6))
        parts.append(path(f'M{242-half_top:.2f} {top+1.2:.2f}Q241 {top+0.4:.2f} {238+half_top:.2f} {top+1.2:.2f}', 'none', '#e0bf81', 0.85, opacity=0.87))
        parts.append(path(f'M{247-half_top:.2f} {top+5.6:.2f} C214 {top+3.3:.2f} 242 {top+7:.2f} 276 {top+5.4:.2f}', 'none', '#9b794c', 0.5, opacity=0.63))
        parts.append(path(f'M210 {top+8.1:.2f} C228 {top+6.3:.2f} 256 {top+9.7:.2f} {233+half_top:.2f} {top+8.8:.2f}', 'none', '#d9b77a', 0.65, opacity=0.62))
    parts.extend([
        path('M194 625L180 741L174 743L190 625Z', '#7d6647', '#4b5342', 0.75),
        path('M286 625L300 741L306 743L290 625Z', '#806648', '#4b5342', 0.75),
        path('M191 626L178 739 M288 626L303 739', 'none', '#ccb077', 1.4),
        path('M179 741H300L302 747H177Z', '#997c52', '#69583f', 0.6),
        path('M184 742H296', 'none', '#dec391', 1.0),
        path('M215 645C217 641 227 642 230 645 C226 649 218 649 215 645Z M265 680C268 675 279 677 281 680 C278 684 270 684 265 680Z M196 716C199 712 211 713 213 717 C209 721 201 721 196 716Z', 'none', '#886842', 0.6),
        path('M190 628L196 628L194 655L188 655Z M285 628H291L294 655H288Z', '#846b49', '#465844', 0.75),
        path('M181 708H188L184 739H177Z M292 708H299L303 739H296Z', '#8b704b', '#465844', 0.75),
        path('M188 626Q192 624 197 627L195 630H189Z M284 626Q288 624 292 627L291 630H285Z M177 706Q181 703 188 707L187 711H178Z M291 706Q296 703 301 708L298 711H292Z', '#c9b37d', '#637150', 0.6),
        path('M192 627L182 713 M289 627L297 713', 'none', '#b7a47c', 1.25),
        path('M191 630Q207 636 230 630 M248 631Q270 636 290 632', 'none', '#715b40', 0.7, opacity=0.33),
        path('M167 745Q162 740 157 747L169 751 M310 746Q320 738 327 746L315 751', '#7b965f'),
        path('M48 654C49 647 58 645 65 651L66 658L56 661Z', '#a6aa8f', '#557664', 0.6),
        path('M419 660C420 651 431 648 439 656L438 665L428 667Z', '#a7af91', '#527766', 0.6),
        path('M52 650Q58 647 62 651 M423 655Q430 651 435 655', 'none', '#d9d6af', 0.85),
    ])
    return document(480, 800, parts)


def canopy():
    return [
        path('M0 0H11C9 25 18 40 15 60 C9 86 13 111 18 131 C18 154 11 168 10 194L0 208Z', '#425f48', '#304d41', 1.1),
        path('M0 26C7 44 9 61 6 76 M7 109Q12 132 8 151 M4 174Q5 185 4 194', 'none', '#899a69', 1.8),
        path('M480 0H470C472 24 462 44 466 62 C472 81 467 103 463 126 C460 149 470 161 470 190L480 207Z', '#405f49', '#304d41', 1.1),
        path('M479 27Q470 49 474 68 M469 106Q465 125 470 145 M474 167L475 189', 'none', '#90a071', 1.75),
        path('M7 84C19 77 26 68 45 66L48 70C30 73 22 85 10 91Z', '#586c4b', '#344e40', 0.8),
        path('M472 85C457 79 448 68 432 66L429 70C447 76 455 87 470 92Z', '#576b4b', '#344e40', 0.8),
        path('M10 86Q26 77 45 69 M470 87Q451 76 432 69', 'none', '#a5ab74', 0.9),
        path('M4 157L7 161L4 170 M474 147L478 152L475 160', 'none', '#304d41', 1.0),
    ]


def foliage_path(d, fill, stroke=None, width=1.0, opacity=None):
    return path(d, fill, stroke, width, opacity=opacity)


def foliage_group(parts, transform=None, opacity=None):
    return group(parts, transform, opacity)


def foliage_document(width, height, pivot, parts):
    definitions = '''<defs>
<linearGradient id="foliage-leaf-light" x1="0" y1="0" x2="0.88" y2="1"><stop stop-color="#dbd996"/><stop offset="0.43" stop-color="#adc17a"/><stop offset="1" stop-color="#729765"/></linearGradient>
<linearGradient id="foliage-leaf-jade" x1="0" y1="0" x2="0.9" y2="1"><stop stop-color="#aac987"/><stop offset="0.42" stop-color="#78a574"/><stop offset="1" stop-color="#467b60"/></linearGradient>
<linearGradient id="foliage-leaf-shadow" x1="0" y1="0" x2="0.8" y2="1"><stop stop-color="#73966a"/><stop offset="0.55" stop-color="#4f765b"/><stop offset="1" stop-color="#365744"/></linearGradient>
<linearGradient id="foliage-far-wash" x1="0" y1="0" x2="0.7" y2="1"><stop stop-color="#b4c89b"/><stop offset="0.5" stop-color="#88aa8b"/><stop offset="1" stop-color="#709889"/></linearGradient>
</defs>'''
    return document(width, height, parts, definitions, f"{pivot[0]} {pivot[1]}")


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


def environment_layers(points):
    assets = {
        'bough_left': {'path': 'res://assets/illustration/bough_left.png', 'canvas': [216, 144], 'pivot': [12, 126]},
        'bough_right': {'path': 'res://assets/illustration/bough_right.png', 'canvas': [216, 144], 'pivot': [204, 126]},
        'crown_far': {'path': 'res://assets/illustration/crown_far.png', 'canvas': [480, 156], 'pivot': [240, 144]},
        'reed_clump': {'path': 'res://assets/illustration/reed_clump.png', 'canvas': [64, 112], 'pivot': [32, 103]},
        'sprig': {'path': 'res://assets/illustration/sprig.png', 'canvas': [48, 64], 'pivot': [24, 58]},
    }
    foliage = [
        {'kind': 'crown_far', 'position': [240, 142], 'scale': 1.0, 'rotation': 0.0, 'sway': 0.008, 'phase': 1.4, 'z_index': -14},
        {'kind': 'bough_left', 'position': [4, 143], 'scale': 1.0, 'rotation': 0.0, 'sway': 0.045, 'phase': 0.1, 'z_index': 6},
        {'kind': 'bough_right', 'position': [476, 143], 'scale': 1.0, 'rotation': 0.0, 'sway': 0.042, 'phase': 0.8, 'z_index': 6},
    ]
    for index, (x, y, scale, rotation) in enumerate([
        (11, 243, 0.44, -0.08), (13, 367, 0.47, 0.03), (12, 493, 0.46, -0.04), (12, 601, 0.46, 0.06),
        (468, 254, 0.43, 0.08), (469, 376, 0.47, -0.03), (469, 498, 0.44, 0.04), (470, 608, 0.43, -0.06),
        (13, 730, 0.60, -0.05), (468, 731, 0.60, 0.04), (91, 758, 0.47, -0.06), (388, 758, 0.48, 0.05),
    ]):
        foliage.append({'kind': 'reed_clump', 'position': [x, y], 'scale': scale, 'rotation': rotation,
                        'sway': 0.064 if y > 620 else 0.052, 'phase': index * 0.63 + 0.7, 'z_index': 7})
    for index, (x, y, scale, turn) in enumerate([(45, 756, 0.70, -0.22), (135, 758, 0.65, 0.19),
                                               (346, 757, 0.63, -0.18), (437, 756, 0.67, 0.22)]):
        foliage.append({'kind': 'sprig', 'position': [x, y], 'scale': scale, 'rotation': turn,
                        'sway': 0.075, 'phase': index * 1.3 + 2.0, 'z_index': 7})
    return {'version': 1, 'river': {'path': 'res://assets/illustration/river.png', 'centerline': points},
            'bridge': {'path': 'res://assets/illustration/bridge.png'}, 'foliage_assets': assets, 'foliage': foliage}


def build():
    definitions = """<defs>
<linearGradient id="sky-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#d9dfc2"/><stop offset="0.52" stop-color="#c2d1b7"/><stop offset="1" stop-color="#8dad91"/></linearGradient>
<linearGradient id="arch-stone" x1="0" y1="0" x2="1" y2="0.7"><stop stop-color="#d5d0ac"/><stop offset="0.43" stop-color="#bec3a3"/><stop offset="1" stop-color="#8faaa0"/></linearGradient>
<linearGradient id="courtyard-wash" x1="0" y1="0" x2="0.75" y2="1"><stop stop-color="#f1e1b2"/><stop offset="0.50" stop-color="#e5d9ac"/><stop offset="1" stop-color="#c4ce9f"/></linearGradient>
<linearGradient id="bank-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8ca674"/><stop offset="0.46" stop-color="#6b9169"/><stop offset="1" stop-color="#4c7759"/></linearGradient>
<linearGradient id="southern-meadow" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8fab75"/><stop offset="1" stop-color="#426b51"/></linearGradient>
<linearGradient id="path-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#bea77a"/><stop offset="1" stop-color="#958665"/></linearGradient>
</defs>"""
    points = river_centerline()
    arena_parts = [path('M0 0H480V800H0Z', '#648c72')]
    arena_parts.extend(distant_forest())
    arena_parts.extend(river_banks(points))
    arena_parts.extend(courtyard())
    arena_parts.extend(stone_frame())
    (SOURCE / 'arena.svg').write_text(document(480, 800, arena_parts, definitions), encoding='utf-8')
    (SOURCE / 'river.svg').write_text(water_surface(points), encoding='utf-8')
    (SOURCE / 'bridge.svg').write_text(bridge(), encoding='utf-8')
    (SOURCE / 'canopy.svg').write_text(document(480, 800, canopy()), encoding='utf-8')
    (SOURCE / 'environment_layers.json').write_text(json.dumps(environment_layers(points), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name, svg in foliage_masters().items():
        (SOURCE / f'{name}.svg').write_text(svg, encoding='utf-8')
    sprig_parts = [
        leaf(24, 58, 0.92, -26, '#b6cc8d', '#63885c'),
        leaf(24, 58, 0.85, 43, '#89b079', '#486f50'),
        leaf(24, 58, 0.66, -69, '#6e985f', '#426c4f'),
        path('M24 61Q24 45 20 29', 'none', '#456f57', 1.1),
    ]
    (SOURCE / 'sprig.svg').write_text(document(48, 64, sprig_parts, anchor='24 58'), encoding='utf-8')
    drifting_leaf = [
        path('M3 8C9 1 16 1 22 4C21 12 13 16 3 8Z', '#d4bc83', '#978b62', 0.6),
        path('M2 9Q10 7 19 5', 'none', '#978b62', 0.65),
        path('M7 7Q11 4 16 4', 'none', '#f0deb0', 1.0),
    ]
    (SOURCE / 'drifting_leaf.svg').write_text(document(24, 16, drifting_leaf, anchor='12 8'), encoding='utf-8')
    print('Authored the river, bridge, fixed forest, foliage and courtyard environment masters.')


if __name__ == '__main__':
    build()
