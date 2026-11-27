"""Author the forest courtyard as editable, portable SVG illustrations."""

from pathlib import Path
from xml.sax.saxutils import escape


SOURCE = Path(__file__).resolve().parent
PALETTE = {
    "outline": "#354f49",
    "deep": "#395e55",
    "jade": "#5c9276",
    "sage": "#90b58e",
    "mint": "#c3d7ae",
    "paper": "#f2e9cc",
    "cream": "#fff4d7",
    "stone": "#bbc3a6",
    "stoneShadow": "#879d8f",
    "amber": "#e9b66d",
}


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


def fern(x, y, scale=1.0, turn=0.0):
    # These paired fronds are deliberately uneven, with a quieter far side.
    parts = [path("M0 0 C-4 -14 -4 -29 1 -47", "none", "#3f765d", 1.2)]
    for d, color in [
        ("M-2 -8 C-15 -9 -19 -18 -16 -23 C-7 -19 -3 -15 -2 -8Z", "#639975"),
        ("M-3 -16 C-14 -18 -17 -25 -15 -30 C-7 -26 -4 -23 -3 -16Z", "#85ac82"),
        ("M-3 -25 C-13 -28 -13 -35 -11 -39 C-5 -35 -3 -31 -3 -25Z", "#a2c39a"),
        ("M-1 -34 C-7 -39 -6 -44 -3 -48 C0 -44 1 -38 -1 -34Z", "#b9d2aa"),
        ("M-2 -9 C10 -12 16 -18 15 -25 C6 -23 1 -17 -2 -9Z", "#4f8768"),
        ("M-3 -20 C7 -23 12 -31 9 -34 C3 -31 0 -26 -3 -20Z", "#6a9c77"),
        ("M-2 -31 C5 -34 8 -41 6 -44 C1 -41 -1 -35 -2 -31Z", "#92b88b"),
    ]:
        parts.append(path(d, color, "#47755e", 0.5))
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})")


def flowers(x, y, scale=1.0, turn=0.0):
    parts = [
        path("M0 0 Q-3 -9 -2 -18 M1 0 Q7 -8 7 -23", "none", "#628c64", 1.15),
        path("M-1 -6 C-10 -5 -12 -12 -8 -14 C-3 -13 -1 -9 -1 -6Z", "#9fb489"),
        path("M3 -7 C11 -8 15 -15 10 -16 C5 -14 4 -11 3 -7Z", "#85a682"),
        path(
            "M-2 -19 C-9 -23 -9 -26 -6 -27 C-3 -29 -2 -25 -1 -24 "
            "C1 -30 4 -28 5 -26 C8 -24 3 -21 2 -20 C6 -19 5 -15 2 -15 "
            "C0 -13 -2 -17 -2 -19Z",
            "#fff4d7",
            "#cbbd95",
            0.5,
        ),
        path(
            "M7 -24 C2 -27 2 -31 5 -31 C8 -34 10 -30 10 -29 "
            "C13 -33 16 -30 14 -27 C19 -27 18 -23 15 -23 "
            "C12 -19 9 -22 7 -24Z",
            "#f5e8c7",
            "#c7b990",
            0.5,
        ),
        element("circle", cx=-1, cy=-22, r=1.9, fill="#e9b66d"),
        element("circle", cx=11, cy=-27, r=1.8, fill="#e9b66d"),
    ]
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})")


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


def distant_forest():
    return [
        path("M0 0H480V158H0Z", "url(#forest-wash)"),
        path(
            "M0 24 C22 12 33 20 48 7 C63 -3 79 6 89 18 C113 5 132 13 146 5 "
            "C160 -2 181 6 188 21 C211 8 230 16 238 10 C258 -2 275 5 286 18 "
            "C307 3 324 10 339 17 C356 4 377 5 388 18 C412 6 431 15 444 3 "
            "C459 -4 476 9 480 14 V149H0Z",
            "#adc6a3",
        ),
        path(
            "M0 74 C13 51 32 45 46 61 C59 39 88 44 93 65 C104 43 123 47 137 63 "
            "C158 50 173 59 181 74 C198 58 215 56 229 71 C249 56 269 61 284 76 "
            "C303 50 324 48 341 66 C357 48 379 49 389 64 C413 49 433 56 443 68 "
            "C460 49 473 53 480 67 V154H0Z",
            "#91b299",
        ),
        group(
            [
                path("M65 148 C78 134 78 116 73 98 C71 90 65 81 66 68 C67 58 72 50 74 42 L82 44 C78 55 74 65 78 78 C84 91 86 109 84 127 C84 138 89 143 94 149Z", "#749486"),
                path("M76 97 C62 94 52 89 48 78 C55 86 62 87 73 87Z M82 119 C97 111 101 98 97 87 C105 101 97 119 84 129Z", "#749486"),
                path("M75 145 C82 124 78 107 76 96 M73 78 Q69 61 76 48", "none", "#acc2a5", 1.0),
                path("M113 149 C129 135 127 117 121 103 C116 91 116 76 121 63 L128 61 C123 79 127 91 130 105 C134 120 130 137 140 150Z", "#789989"),
                path("M123 99 C109 91 105 79 108 67 C110 79 116 86 125 89Z M128 116 C140 106 145 92 142 81 C149 94 143 113 129 125Z", "#789989"),
                path("M124 135 Q129 118 124 106 M122 87 Q119 77 123 66", "none", "#acc2a5", 1.0),
                path("M332 149 C344 135 345 120 341 102 C337 89 339 69 342 55 L350 56 C345 73 344 87 349 100 C354 116 349 135 360 150Z", "#749486"),
                path("M344 105 C327 92 323 82 327 71 C329 82 335 88 345 94Z M350 125 C365 114 372 99 370 84 C379 101 368 121 350 133Z", "#749486"),
                path("M344 145 Q349 124 345 110 M342 92 Q340 73 345 61", "none", "#acc2a5", 1.0),
                path("M398 149 C410 137 407 121 402 107 C398 94 401 82 404 75 L410 75 C404 90 410 102 413 115 C418 134 414 141 425 149Z", "#789989"),
                path("M404 111 C389 98 383 87 388 78 C389 88 396 95 406 102Z M410 120 C423 111 427 101 426 92 C430 104 424 118 413 129Z", "#789989"),
                path("M410 142 Q413 129 407 113", "none", "#acc2a5", 1.0),
            ],
            opacity=0.88,
        ),
        # A weathered arch sits in the soft distance, below the foliage and behind the title.
        group(
            [
                path(
                    "M186 143 L187 89 C187 53 209 36 240 36 C272 36 293 56 293 87 "
                    "L294 143 L277 143 L277 88 C277 67 263 54 240 54 C216 54 203 67 203 89 "
                    "L202 143Z",
                    "url(#arch-stone)",
                    "#95ae96",
                    1.1,
                ),
                path("M188 87 L201 89 M192 65 L206 72 M205 46 L216 59 M229 37 L230 55 M252 38 L251 55 M273 48 L263 60 M288 68 L274 76 M292 92 L277 93", "none", "#a6b99c", 1.0),
                path("M188 124 L202 124 M278 124 L293 122 M190 107 L201 107 M277 108 L293 109", "none", "#a8bc9e", 1.0),
                path("M197 58 C202 54 205 50 214 50 M272 57 Q281 62 283 69", "none", "#dce0bb", 2),
                path("M206 48 C204 52 203 56 206 59 M230 45 Q240 40 250 45 M286 85 Q282 90 284 96", "none", "#9bb495", 0.8),
                path("M193 117 C192 108 194 100 192 95 M287 119 C289 112 288 105 290 100", "none", "#d5dbc0", 1.6),
                path("M241 39 C247 45 246 49 241 52 C236 49 235 45 241 39Z", "none", "#a6b399", 0.8),
                path("M240 42V49 M238 46H244", "none", "#dce0bd", 0.7),
                path("M187 121 C179 113 183 102 178 95 C176 92 173 92 171 93", "none", "#849f79", 1),
                leaf(183, 111, 0.42, -63, "#adbf8f", "#799675"),
                leaf(189, 121, 0.38, 39, "#a2b884", "#799675"),
                leaf(189, 75, 0.48, -43, "#a8be91", "#7f9e7e"),
                leaf(196, 83, 0.42, 49, "#b7ca9d", "#89a881"),
                leaf(289, 107, 0.47, 31, "#92b28c", "#6f977e"),
            ],
            opacity=0.78,
        ),
        path(
            "M0 130 C15 124 28 131 39 125 C54 113 77 122 87 134 C112 121 135 128 146 139 "
            "C169 131 184 139 197 144 C222 136 253 139 274 147 C294 135 315 136 332 143 "
            "C344 128 367 127 383 139 C402 120 424 130 435 137 C449 122 468 125 480 134 V158H0Z",
            "#6c9a80",
        ),
        path("M9 136 Q24 130 34 137 M50 132 Q63 126 75 134 M403 139 Q412 132 424 137 M447 137 Q459 128 469 135", "none", "#b7cda2", 2.3, opacity=0.75),
        path("M73 135 C82 126 95 126 102 136 M124 141 C132 133 141 136 145 141 M340 141 C348 132 358 133 363 140 M374 137 C382 131 388 133 392 138", "none", "#a9c49c", 1.5, opacity=0.8),
        leaf(109, 145, 0.41, -36, "#8dac81", "#638771"),
        leaf(365, 146, 0.43, 52, "#9fbd8d", "#638771"),
    ]


def courtyard():
    parts = [
        path("M36 156 H444 V624 H36Z", "url(#courtyard-wash)"),
        # Broad pigment shapes describe a single worn surface without a tiled grid.
        path("M37 156H442V191 C388 183 346 187 294 181 C213 171 157 193 101 186 C79 183 57 184 37 192Z", "#e2dfbd", opacity=0.62),
        path("M36 293 C94 280 153 296 211 287 C264 278 308 284 356 297 C396 303 422 295 444 285 V319 C397 325 369 316 336 312 C290 306 255 303 204 309 C143 318 81 310 36 316Z", "#e1dec0", opacity=0.34),
        path("M36 435 C101 451 153 437 210 444 C264 454 318 434 366 443 C396 449 421 451 444 445 V482 C388 469 337 479 283 477 C224 474 174 465 111 479 C79 485 60 477 36 479Z", "#dce0be", opacity=0.38),
        path("M36 571 C94 565 140 578 196 577 C254 573 302 567 346 580 C379 589 413 578 444 575 V624H36Z", "#dfddbc", opacity=0.46),
        path("M36 171 C61 206 72 247 51 286 C45 302 46 324 36 340Z", "#bbcca6", opacity=0.40),
        path("M444 160 C431 173 419 218 430 248 C440 278 433 306 444 326Z", "#bed0ac", opacity=0.34),
        path("M36 455 C58 448 64 476 57 496 C41 528 48 554 36 573Z", "#bbcca6", opacity=0.40),
        path("M444 466 C423 483 429 515 422 540 C417 558 432 576 444 577Z", "#becdad", opacity=0.42),
    ]
    stones = [
        ("M67 195 C95 185 123 187 137 194 L146 218 C124 223 96 227 71 219 L63 207Z", "M72 197 Q105 188 130 197", "#ede8ca"),
        ("M291 206 C312 200 331 202 345 210 L349 230 C329 236 309 233 291 227 L286 218Z", "M296 208 Q318 203 337 212", "#eae7c9"),
        ("M79 307 C98 299 121 299 142 307 L147 326 C127 334 99 337 83 329 L75 319Z", "M84 308 Q112 301 135 309", "#e8e6c8"),
        ("M285 330 C309 327 333 330 346 341 L344 357 C324 363 299 359 284 351 L281 342Z", "M290 333 Q316 328 337 339", "#ede9cd"),
        ("M182 373 C203 367 222 370 233 379 L231 394 C213 402 193 400 181 392 L177 384Z", "M187 375 Q207 371 225 380", "#e6e4c5"),
        ("M59 448 C82 439 103 442 122 450 L121 470 C101 477 78 475 60 467 L54 457Z", "M66 450 Q89 443 116 453", "#e9e6c7"),
        ("M322 486 C343 478 364 483 377 492 L377 507 C359 514 337 512 322 503 L317 494Z", "M328 486 Q351 481 370 492", "#eae7c7"),
        ("M145 529 C166 520 196 523 211 535 L210 551 C191 556 167 557 147 547 L141 538Z", "M151 530 Q179 525 202 536", "#ece8c8"),
        ("M258 573 C278 563 307 567 322 577 L323 595 C301 601 279 601 262 592 L255 583Z", "M265 575 Q290 568 315 578", "#ece7c7"),
    ]
    for body, rim, color in stones:
        parts.append(path(body, color, "#cbd0b0", 0.75))
        parts.append(path(rim, "none", "#f7f0d3", 1.2))
    # Shallow cracks remain fine, interrupted and subordinate to the combat sprites.
    for d in [
        "M163 214 L159 225 L164 231 M162 226 L173 223",
        "M400 266 L391 270 L394 279",
        "M215 312 L224 316 L224 323",
        "M86 390 L80 398 L83 405 M80 398 L72 398",
        "M397 415 L403 422 L399 434",
        "M261 494 L255 501 L258 508",
        "M85 558 L93 564 L89 573",
        "M386 591 L392 599 L389 605",
    ]:
        parts.append(path(d, "none", "#b9c4a6", 0.8, opacity=0.75))
    for d in [
        "M49 227 Q54 219 60 224 Q59 229 54 230Z",
        "M417 356 Q425 350 432 355 Q430 360 421 360Z",
        "M54 518 Q60 511 68 516 Q64 522 57 522Z",
        "M407 555 Q414 546 423 552 Q420 559 413 559Z",
    ]:
        parts.append(path(d, "#a9be96", opacity=0.60))
    # Painterly tree shade: connected leaf silhouettes, rather than noisy speckles.
    parts.extend(
        [
            path("M36 172 C62 176 90 195 85 209 C78 220 68 223 53 218 C48 237 59 241 49 250 L36 259Z", "#809b83", opacity=0.12),
            path("M36 292 C48 278 64 286 65 296 C84 296 85 306 76 314 C67 317 56 313 54 322 L36 333Z", "#809b83", opacity=0.10),
            path("M444 203 C427 197 412 210 418 222 C399 224 398 237 410 244 C407 258 420 263 429 257 C432 271 439 272 444 270Z", "#7e9b82", opacity=0.12),
            path("M36 482 C49 474 68 483 62 496 C76 504 72 516 63 520 C66 530 54 540 45 535 L36 544Z", "#809b83", opacity=0.12),
            path("M444 559 C426 548 412 558 416 570 C395 575 401 589 414 591 C411 603 431 610 444 603Z", "#7e9b82", opacity=0.10),
        ]
    )
    return parts


def stone_frame():
    parts = [
        path("M28 149 H452 V157 H28Z", "#8ea68d", "#668a77", 0.8),
        path("M28 149 H452 V153 H28Z", "#c0cbae"),
        path("M28 153 H452", "none", "#e0e1be", 0.85),
        path("M28 157 H36 V624 L28 634Z", "#7d9a83", "#658774", 0.8),
        path("M444 157 H452 V634 L444 624Z", "#739680", "#60826f", 0.8),
        path("M29 160 L34 160 L34 621 L29 628Z", "#afbea0"),
        path("M446 160 L450 160 L450 627 L446 621Z", "#acbd9e"),
        path("M29 174 V615 M447 174 V615", "none", "#d4dcb8", 0.9),
        path("M28 624 H190 L183 638 H28Z", "#86a088", "#62816f", 0.8),
        path("M290 624 H452 V638 H297Z", "#86a088", "#62816f", 0.8),
        path("M29 624 H190 L187 629 H29Z M290 624 H451 V629 H293Z", "#c5ccad"),
        path("M30 626 H188 M292 626 H450", "none", "#e2e1bd", 0.8),
    ]
    for d in [
        "M30 204 L35 203 M29 258 L35 259 M30 317 L35 315 M29 373 L35 374 M30 434 L35 432 M29 493 L35 495 M30 555 L35 555",
        "M445 208 L450 207 M445 262 L451 263 M445 324 L450 322 M445 381 L451 382 M445 441 L450 439 M445 500 L451 502 M445 562 L450 562",
        "M75 150 V156 M137 150 V156 M210 150 V156 M274 150 V156 M344 150 V156 M409 150 V156",
        "M79 625 V634 M134 625 V635 M349 625 V635 M402 625 V634",
    ]:
        parts.append(path(d, "none", "#829b82", 0.8))
    return parts


def southern_path():
    return [
        path("M0 624H480V800H0Z", "url(#meadow-wash)"),
        path("M0 666 C59 636 100 650 145 645 C194 636 219 656 260 643 C329 625 383 655 424 643 L480 635V800H0Z", "#729b75", opacity=0.25),
        path("M190 624H290 C289 650 279 657 285 678 C287 700 302 720 307 734 C265 748 217 748 173 735 C188 713 197 696 194 676 C190 655 187 645 190 624Z", "url(#entry-wash)"),
        path("M194 645 C216 641 267 641 287 645 M195 676 C222 672 263 674 284 678 M188 710 C219 704 266 706 296 713", "none", "#cecbb0", 0.85),
        path("M198 645 Q238 640 281 645 M199 677 Q239 673 279 678 M193 711 Q242 708 288 713", "none", "#f5ebcc", 1.2),
        path("M211 653 L207 663 L211 668 M275 694 L272 699 L277 703", "none", "#bcc2a3", 0.7),
        path("M181 737 Q218 728 240 734 Q269 728 302 737", "none", "#647f63", 1.5, opacity=0.65),
        # Tufts settle into the open entry instead of creating two rectangular green walls.
        path("M153 644 C164 637 174 638 181 643 L187 661 C174 666 157 656 149 651Z", "#8cad80"),
        path("M290 647 C302 636 323 638 335 647 C324 655 307 656 293 654Z", "#86a67c"),
        path("M179 690 L187 677 L186 692 L193 683 L193 697Z", "#a2b987"),
        path("M289 710 L291 699 L297 706 L303 696 L301 712Z", "#9bb487"),
        fern(135, 706, 0.85, -24),
        fern(349, 698, 0.92, 23),
        leaf(98, 701, 0.65, -72, "#afc59a", "#769772"),
        leaf(117, 712, 0.59, 54, "#91b084", "#638a65"),
        leaf(376, 708, 0.56, -39, "#a9c194", "#769772"),
        flowers(160, 720, 0.72, -9),
        flowers(326, 716, 0.67, 10),
        path("M38 724 Q54 714 74 720 M397 725 Q418 716 439 723", "none", "#bed0a0", 2.0, opacity=0.55),
    ]


def side_gardens():
    parts = [
        path("M0 143H28V634H0Z M452 143H480V634H452Z", "#648d74"),
        # Narrow stream ribbons are below the garden banks and outside every ricochet edge.
        path("M0 222 C9 230 11 255 7 280 C3 300 5 325 9 345 C13 369 5 392 0 399Z", "#7fa6a0"),
        path("M0 235 C6 247 7 272 4 284 C0 307 3 328 5 341", "none", "#b3cec0", 1.0),
        path("M480 380 C472 394 468 415 473 436 C478 456 470 481 470 503 C472 526 476 531 480 537Z", "#729fa0"),
        path("M479 395 C474 414 474 426 477 439 M473 480 Q472 503 477 521", "none", "#b5cfc2", 1.0),
        path("M0 153 C17 170 19 186 14 198 C26 201 23 222 17 233 L25 249 V160 L21 153Z", "#547e65"),
        path("M480 157 C463 163 461 183 465 196 C451 205 457 223 462 230 L456 266 V159Z", "#547e65"),
    ]
    for args in [
        (21, 211, 0.48, -23),
        (17, 323, 0.49, 10),
        (25, 433, 0.56, -7),
        (16, 566, 0.64, -29),
        (463, 300, 0.54, 20),
        (461, 376, 0.58, -10),
        (469, 496, 0.56, 29),
        (459, 597, 0.56, 9),
    ]:
        parts.append(fern(*args))
    for args in [
        (20, 246, 0.57, -12),
        (19, 470, 0.63, 14),
        (460, 253, 0.60, 8),
        (466, 555, 0.66, -9),
    ]:
        parts.append(flowers(*args))
    for d in [
        "M7 366 C5 358 10 352 15 355 C19 362 15 369 7 366Z",
        "M15 372 C13 365 19 362 24 366 C26 372 20 376 15 372Z",
        "M459 334 C457 327 461 323 467 326 C472 333 468 337 459 334Z",
        "M465 342 C462 338 468 333 474 337 C477 343 472 346 465 342Z",
    ]:
        parts.append(path(d, "#b3b99a", "#71907a", 0.7))
    return parts


def canopy():
    parts = [
        # Near trunks lean around the artwork. Every solid branch stays outside the field.
        path("M0 41 C15 64 16 95 10 127 C6 151 13 173 12 198 L0 213Z", "#536c56", "#354f49", 1.1),
        path("M0 75 C8 96 6 115 2 130 M4 155 Q8 169 6 188", "none", "#93a67c", 1.9),
        path("M480 33 C462 62 467 91 471 115 C475 139 465 158 468 186 L480 205Z", "#536c56", "#354f49", 1.1),
        path("M478 77 Q468 100 476 123 M474 145 Q470 158 474 176", "none", "#93a67c", 1.8),
        path("M0 52 C22 40 36 30 60 28 C90 27 107 17 114 0 H0Z", "#496e58", "#354f49", 1.15),
        path("M480 47 C458 38 439 36 416 28 C395 21 387 13 380 0 H480Z", "#496e58", "#354f49", 1.15),
        path("M3 48 C29 38 42 31 63 30 M474 45 Q449 38 423 31", "none", "#a2af80", 1.4),
        path("M0 91 C16 91 20 77 36 75 C48 74 64 66 70 57 L74 61 C63 75 52 77 38 80 C20 82 18 97 0 100Z", "#6d7858", "#3b5b49", 0.9),
        path("M1 94 C16 95 22 81 35 79 C51 76 64 70 70 62", "none", "#b1b789", 1.2),
        path("M480 91 C466 91 458 78 443 75 C431 71 421 66 416 57 L412 61 C420 74 431 77 443 80 C458 85 461 98 480 100Z", "#6d7858", "#3b5b49", 0.9),
        path("M478 94 Q461 88 444 79 Q426 73 417 63", "none", "#b1b789", 1.2),
        # Joined crown silhouettes give the canopy a foliage shape rather than a row of circles.
        path(
            "M0 0H163 C154 16 141 21 129 18 C134 33 119 43 106 37 C105 51 85 52 77 44 "
            "C74 61 60 60 50 53 C48 70 25 67 17 59 C13 79 6 85 0 83Z",
            "#5c9276",
            "#3f725a",
            0.95,
        ),
        path(
            "M319 0H480V80 C463 82 456 67 459 58 C442 68 426 60 425 47 "
            "C410 58 397 48 397 38 C381 45 367 36 370 23 C349 28 330 20 319 0Z",
            "#5c9276",
            "#3f725a",
            0.95,
        ),
        path("M0 0H150 C140 10 126 13 111 11 C106 23 88 24 76 18 C62 28 48 28 39 21 C24 35 10 27 0 31Z", "#a7c395"),
        path("M331 0H480V28 C466 33 451 28 440 21 C426 27 409 24 404 15 C388 24 374 19 364 10 C351 14 342 8 331 0Z", "#9ebd8e"),
        path("M4 34 C19 27 29 29 35 37 C39 28 56 29 59 37 C49 45 43 49 32 45 C22 53 12 49 4 44Z", "#7faa7e"),
        path("M65 25 C78 20 88 22 93 29 C93 34 82 37 75 32 C69 38 61 34 61 30Z", "#8bb382"),
        path("M117 12 C128 6 140 7 145 14 C140 23 127 24 118 19Z", "#81ac7d"),
        path("M347 8 C359 6 372 13 370 19 C359 23 349 19 344 15Z", "#7ca77b"),
        path("M392 24 C406 22 416 29 412 35 C402 42 391 36 387 31Z", "#83ab7e"),
        path("M431 33 C442 28 453 31 456 37 C470 33 476 41 477 47 C465 51 455 49 448 44 C439 48 427 42 431 33Z", "#83ab7e"),
        path("M28 58 C34 50 42 53 48 55 C43 63 34 65 28 58Z M76 44 C82 38 90 42 96 42 C94 49 83 52 76 44Z", "#436f58", opacity=0.5),
        path("M426 51 C433 45 442 46 448 54 C440 60 429 59 426 51Z M383 33 Q392 31 397 40 Q389 45 383 40Z", "#436f58", opacity=0.5),
        path("M5 45 C16 41 28 44 32 51 M50 43 C58 37 68 38 74 44 M96 30 Q105 22 116 26 M408 30 Q420 25 427 34 M442 43 Q452 40 459 48", "none", "#c3d7ae", 2.3),
        path("M13 31 Q22 28 30 32 M67 27 Q77 24 84 28 M123 11 Q135 7 141 12 M349 11 Q358 9 365 15 M398 28 Q407 29 408 33 M435 36 Q444 32 449 36", "none", "#d6dfb2", 1.35),
    ]
    for args in [
        (24, 46, 0.84, -53, "#9bbc8a", "#648f6a"),
        (45, 51, 0.81, 38, "#85af7f", "#527e62"),
        (76, 35, 0.71, -28, "#b7ce9c", "#7aa174"),
        (103, 22, 0.61, 47, "#91b987", "#5a8866"),
        (4, 114, 0.71, 75, "#92b780", "#648d64"),
        (17, 167, 0.64, -68, "#a4c58d", "#668f65"),
        (21, 91, 0.59, -43, "#9dbb86", "#658c64"),
        (36, 80, 0.59, 39, "#b4cb98", "#779c6f"),
        (62, 72, 0.48, -17, "#98b67e", "#628760"),
        (456, 49, 0.86, 54, "#a1bf8f", "#648e6c"),
        (430, 50, 0.82, -34, "#82a878", "#567f62"),
        (404, 28, 0.66, 23, "#b6ca98", "#799b71"),
        (379, 16, 0.65, -46, "#94b786", "#60886a"),
        (476, 115, 0.71, -71, "#a2bc88", "#668d68"),
        (465, 176, 0.62, 72, "#90b079", "#567f62"),
        (459, 92, 0.62, 38, "#9dbb86", "#658c64"),
        (442, 81, 0.53, -40, "#bdd09d", "#779c6f"),
        (421, 73, 0.46, 23, "#98b67e", "#628760"),
    ]:
        parts.append(leaf(*args))
    # Tucked ferns give the two lower corners different silhouettes.
    parts.extend(
        [
            fern(16, 721, 1.18, -22),
            fern(43, 729, 0.96, 22),
            leaf(74, 732, 0.88, -58, "#bdd0a0", "#759970"),
            leaf(23, 712, 0.89, 61, "#92b37e", "#588360"),
            flowers(94, 729, 0.69, -9),
            fern(463, 720, 1.12, 19),
            fern(435, 729, 0.92, -20),
            leaf(404, 733, 0.86, 59, "#a7c08c", "#759970"),
            leaf(458, 708, 0.91, -62, "#a2bd86", "#628968"),
            flowers(386, 731, 0.67, 10),
        ]
    )
    return parts


def build():
    definitions = """<defs>
<linearGradient id="forest-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#d9dec0"/><stop offset="1" stop-color="#a9c29d"/></linearGradient>
<linearGradient id="arch-stone" x1="0" y1="0" x2="1" y2="0.6"><stop stop-color="#dce0bf"/><stop offset="0.45" stop-color="#c4ccb0"/><stop offset="1" stop-color="#aabda1"/></linearGradient>
<linearGradient id="courtyard-wash" x1="0" y1="0" x2="0.75" y2="1"><stop stop-color="#f0eace"/><stop offset="0.52" stop-color="#e9e5c8"/><stop offset="1" stop-color="#e1dfbe"/></linearGradient>
<linearGradient id="entry-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#e2dfbe"/><stop offset="1" stop-color="#e9dec0"/></linearGradient>
<linearGradient id="meadow-wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#92af83"/><stop offset="1" stop-color="#658e70"/></linearGradient>
</defs>"""
    arena_parts = distant_forest()
    arena_parts.extend(side_gardens())
    arena_parts.extend(courtyard())
    arena_parts.extend(southern_path())
    arena_parts.extend(stone_frame())
    (SOURCE / "arena.svg").write_text(document(480, 800, arena_parts, definitions), encoding="utf-8")
    (SOURCE / "canopy.svg").write_text(document(480, 800, canopy()), encoding="utf-8")

    sprig_parts = [
        leaf(24, 58, 0.92, -26, "#b7ce9c", "#6e9770"),
        leaf(24, 58, 0.85, 43, "#90b58e", "#557e62"),
        leaf(24, 58, 0.66, -69, "#80a47a", "#557e62"),
        path("M24 61 Q24 45 20 29", "none", "#456f57", 1.1),
    ]
    (SOURCE / "sprig.svg").write_text(document(48, 64, sprig_parts, anchor="24 58"), encoding="utf-8")
    drifting_leaf = [
        path("M3 8 C9 1 16 1 22 4 C21 12 13 16 3 8Z", "#d4bc83", "#978b62", 0.6),
        path("M2 9 Q10 7 19 5", "none", "#978b62", 0.65),
        path("M7 7 Q11 4 16 4", "none", "#f0deb0", 1.0),
    ]
    (SOURCE / "drifting_leaf.svg").write_text(document(24, 16, drifting_leaf, anchor="12 8"), encoding="utf-8")
    print("Authored arena, canopy, sprig and drifting leaf SVG masters.")


if __name__ == "__main__":
    build()
