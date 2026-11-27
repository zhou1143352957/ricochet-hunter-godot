"""Author the wetland, crystal grotto and ancient-tree campaign landscapes."""

def background_parts(theme, colors, path, element, group):
    painters = {
        "marsh": _marsh_background,
        "cavern": _cavern_background,
        "sanctuary": _sanctuary_background,
    }
    return painters[theme](colors, path, element, group)


def foreground_parts(theme, colors, path, element, group):
    painters = {
        "marsh": _marsh_foreground,
        "cavern": _cavern_foreground,
        "sanctuary": _sanctuary_foreground,
    }
    return painters[theme](colors, path, element, group)


def _willow_crown(x, y, scale, colors, path, group, opacity=1):
    parts = [
        path("M-61 5Q-70 -10 -53 -22Q-43 -43 -23 -35Q-5 -48 10 -35Q34 -46 43 -27Q65 -29 66 -11Q80 2 63 17Q50 30 26 22Q6 35 -12 23Q-37 33 -45 20Q-60 22 -61 5Z", colors["deep"], colors["deep"], .8),
        path("M-58 -4Q-52 -24 -34 -24Q-20 -42 -4 -29Q10 -38 23 -24Q42 -32 49 -16Q66 -18 63 -4Q54 9 35 5Q17 20 -1 11Q-20 20 -31 7Q-48 13 -58 -4Z", colors["shade"]),
        path("M-31 -25Q-10 -36 2 -22Q18 -30 32 -19Q21 -10 6 -14Q-12 -9 -31 -25Z M34 -14Q46 -24 54 -12Q60 -2 43 1Z", colors["light"], opacity=.43),
    ]
    for lx, ly, angle in [(-43, -8, -30), (-29, -22, -12), (-10, -19, 18),
                          (11, -22, 10), (32, -13, 26), (49, -3, 36)]:
        parts.append(group([
            path("M-13 2Q-22 -4 -17 -12Q-7 -13 -2 -3Q-4 -18 6 -18Q17 -11 6 2Q18 -6 23 2Q21 11 7 9Q-5 16 -13 2Z", colors["shade"], colors["deep"], .5),
            path("M-13 -8L-4 1L6 -12M-4 1L18 3", "none", colors["light"], .8, opacity=.53),
        ], f"translate({lx} {ly}) rotate({angle}) scale(.62)"))
    hanging = [(-52, 7, 45, -6), (-38, 12, 53, -3), (-24, 13, 39, 4),
               (-7, 19, 48, 1), (13, 16, 44, -4), (31, 11, 54, 6), (50, 10, 43, 4)]
    for index, (lx, ly, length, lean) in enumerate(hanging):
        parts.append(path(f"M{lx} {ly}Q{lx+lean-3} {ly+length*.5:.1f} {lx+lean} {ly+length}", "none", colors["deep"], 1.0, opacity=.84))
        for step in range(5):
            sy = ly + 5 + step * length / 6
            sx = lx + lean * step / 5
            side = 1 if (step + index) % 2 else -1
            parts.append(path(f"M{sx:.1f} {sy:.1f}Q{sx+side*8:.1f} {sy+1:.1f} {sx+side*6:.1f} {sy+11:.1f}Q{sx+side*1.5:.1f} {sy+8:.1f} {sx:.1f} {sy:.1f}Z", colors["shade"], colors["deep"], .35))
            if step < 3:
                parts.append(path(f"M{sx+side:.1f} {sy+2:.1f}L{sx+side*4:.1f} {sy+7:.1f}", "none", colors["light"], .55, opacity=.55))
    return group(parts, f"translate({x} {y}) scale({scale})", opacity)


def _willow(x, y, scale, colors, path, group, opacity=1):
    parts = [
        path("M-10 8Q-8 -8 -5 -32Q-8 -52 -1 -70L9 -82L15 -79Q4 -57 9 -37Q7 -15 16 8L30 18Q8 19 -1 11Q-18 20 -32 16Z", "url(#bark)", colors["bark_dark"], .75),
        path("M3 -37Q-18 -51 -23 -73L-19 -76Q-10 -61 6 -57M8 -45Q26 -50 34 -75L39 -77Q34 -51 13 -36", "none", colors["bark_dark"], 4.6),
        path("M-2 3Q3 -14 2 -31Q-4 -48 3 -66M9 2Q3 -10 9 -29", "none", colors["bark_light"], 1.2, opacity=.76),
        path("M-9 8Q-20 7 -28 14M9 5Q20 8 25 14", "none", colors["bark_dark"], 1.1),
        _willow_crown(-4, -76, 1, colors, path, group),
    ]
    return group(parts, f"translate({x} {y}) scale({scale})", opacity)


def _reeds(x, y, scale, colors, path, group, turn=0, opacity=1):
    parts = [path("M-24 3Q-8 -4 13 0L27 8Q1 12 -24 3Z", colors["deep"], opacity=.18)]
    for lean, height, bend in [(-17, 35, -8), (-8, 51, -3), (1, 57, 4), (12, 41, 9), (21, 33, 13)]:
        parts.append(path(f"M{lean*.3:.1f} 7Q{lean+bend*.2:.1f} {-height*.57:.1f} {lean+bend} {-height}", "none", colors["deep"], .9))
        parts.append(path(f"M{lean*.3:.1f} 7Q{lean-11} {-height*.5:.1f} {lean-6} {-height*.72:.1f}Q{lean+2} {-height*.48:.1f} {lean*.3:.1f} 7Z", colors["shade"], colors["deep"], .4))
        parts.append(path(f"M{lean*.3:.1f} 7Q{lean+15} {-height*.46:.1f} {lean+21} {-height*.58:.1f}Q{lean+12} {-height*.15:.1f} {lean*.3:.1f} 7Z", colors["ground"], colors["deep"], .4))
        if height > 40:
            parts.append(path(f"M{lean+bend-1} {-height+1}Q{lean+bend-5} {-height-8} {lean+bend-1} {-height-13}Q{lean+bend+4} {-height-12} {lean+bend+3} {-height+1}Z", colors["bark"], colors["bark_dark"], .45))
        parts.append(path(f"M{lean*.3+1:.1f} 6Q{lean+1} {-height*.35:.1f} {lean+10} {-height*.42:.1f}", "none", colors["light"], .7, opacity=.7))
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})", opacity)


def _stone(x, y, width, height, colors, path, group, turn=0, opacity=1):
    parts = [
        path("M-44 0L-36 -11L-13 -18L8 -14L35 -12L47 1L34 17L3 21L-30 16Z", colors["shade"], colors["deep"], .65),
        path("M-44 -7L-36 -18L-13 -25L8 -21L35 -19L47 -6L34 10L3 14L-30 9Z", colors["stone"], colors["deep"], .8),
        path("M-35 -11L-28 -18L-11 -21L7 -17L32 -15L39 -5L29 4L4 8L-26 4Z", colors["light"], opacity=.52),
        path("M-33 -16L-12 -21L6 -18L29 -16M-34 3L-27 6M26 9L34 4", "none", colors["light"], 1.2, opacity=.8),
        path("M-10 -23L-4 -11L-11 -3L-7 10M-4 -11L11 -9L17 1M28 -16L23 -8", "none", colors["deep"], .65, opacity=.46),
        path("M-9 -21L-2 -12L-9 -3M27 -15L23 -6", "none", colors["light"], .6, opacity=.65),
    ]
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({width/91:.4f} {height/39:.4f})", opacity)


def _crystals(x, y, scale, colors, path, element, group, turn=0, opacity=1):
    parts = [
        element("ellipse", cx=0, cy=-11, rx=37, ry=28, fill="#cbebe5", opacity=.12),
        path("M-31 7L-35 -23L-23 -40L-11 -22L-13 10Z", "#8399b7", colors["deep"], .8),
        path("M-23 -40L-23 -12L-13 10L-23 5L-35 -23Z", "#badedb", colors["deep"], .4),
        path("M-11 8L-10 -39L4 -65L20 -44L18 12Z", "#839fb8", colors["deep"], .85),
        path("M4 -65L2 -26L18 12L2 9L-10 -39Z", "#c7e6e2", colors["deep"], .5),
        path("M4 -65L20 -44L15 -25L2 -26Z", "#e8f3e7", colors["deep"], .4),
        path("M18 10L23 -22L37 -39L49 -18L43 14Z", "#96b4c9", colors["deep"], .7),
        path("M37 -39L33 -13L43 14L27 9L23 -22Z", "#c3e4dd", colors["deep"], .45),
        path("M2 -54L-4 -38L-2 -11M-23 -33L-28 -23M37 -31L31 -18", "none", colors["light"], 1.4, opacity=.86),
        path("M-33 9Q-14 2 1 8Q22 1 48 13Q21 23 -33 9Z", colors["stone"], colors["deep"], .8),
        path("M-25 10L-11 9M17 13L30 14", "none", colors["light"], 1.0, opacity=.7),
    ]
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({scale})", opacity)


def _marsh_background(c, p, e, g):
    parts = [p("M0 0H480V800H0Z", c["ground"]), p("M0 0H480V159H0Z", "url(#sky)")]
    parts.extend([
        p("M0 0H480V105Q421 85 367 98Q305 72 253 89Q205 77 154 99Q69 72 0 105Z", "#7f9da7", opacity=.36),
        e("ellipse", cx=280, cy=40, rx=25, ry=25, fill=c["light"], opacity=.7),
        p("M265 21Q289 19 300 40Q291 62 268 56Q277 54 284 40Q281 28 265 21Z", c["sky"], opacity=.6),
        p("M0 86Q42 69 80 90Q130 76 171 91Q219 70 266 90Q314 76 365 93Q427 79 480 98V159H0Z", c["mist"]),
    ])
    for x, y, scale in [(15, 137, .75), (95, 126, .68), (177, 113, .56), (349, 125, .64), (449, 147, .79)]:
        parts.append(_willow(x, y, scale, c, p, g, .47))
    parts.extend([
        p("M0 128Q50 110 88 130Q131 113 181 127Q230 114 277 131Q331 114 381 135Q438 124 480 148V800H0Z", "url(#ground)"),
        p("M0 149Q68 145 105 177Q100 227 48 239L0 247Z M480 251Q421 234 388 272Q389 316 440 339L480 341Z M0 383Q60 365 90 409Q81 450 0 483Z M480 509Q418 487 388 529Q392 574 480 592Z", c["shade"], opacity=.49),
        p("M0 169Q58 163 93 188Q83 216 41 224L0 232Z M480 263Q429 250 399 278Q402 304 442 322L480 327Z M0 400Q61 385 78 417Q61 447 0 465Z M480 522Q427 505 401 537Q413 565 480 578Z", "#6e9f9a", opacity=.51),
        p("M104 147C151 179 147 222 111 268Q75 313 127 348Q169 380 150 432Q125 481 156 522Q188 552 191 647H330Q304 584 307 534Q325 478 282 439Q245 400 277 351Q313 298 280 246Q260 199 300 159Z", c["earth"], opacity=.44),
        p("M141 168Q183 207 153 247Q114 292 154 324Q214 358 194 404Q176 447 208 472Q241 507 221 551Q206 597 244 644H277Q245 586 272 547Q290 495 254 465Q212 422 239 384Q268 342 225 310Q185 272 212 233Q239 192 209 161Z", c["light"], opacity=.19),
        p("M31 255Q87 230 123 257Q127 276 95 289Q55 292 31 276Z M354 349Q404 327 442 349Q446 371 416 384Q373 388 354 365Z M31 534Q82 510 119 539Q119 560 82 571Q40 565 31 554Z", c["deep"], opacity=.1),
        p("M22 126Q43 103 67 124L61 148Q31 143 22 126Z M404 149Q433 126 458 147L452 177Q424 164 404 149Z", c["light"], opacity=.22),
    ])
    for x, y, w, h, turn in [(158, 210, 63, 19, -6), (221, 293, 83, 21, 9), (178, 377, 82, 21, -12),
                              (243, 455, 77, 20, 3), (209, 533, 90, 24, -7), (260, 602, 93, 25, 5)]:
        parts.append(_stone(x, y, w, h, c, p, g, turn, .48))
    for x, y, scale, turn in [(46, 226, .54, -9), (431, 320, .56, 11), (49, 447, .61, -9),
                              (436, 571, .62, 13), (89, 639, .44, -5), (391, 644, .45, 7)]:
        parts.append(_reeds(x, y, scale, c, p, g, turn, .73))
    for d in ["M17 204Q41 191 72 201", "M424 301Q447 307 478 300", "M12 433Q38 422 60 430",
              "M426 554Q449 559 480 553", "M124 257Q160 248 186 259", "M267 379Q302 369 329 380",
              "M127 484Q168 471 188 485", "M294 585Q326 574 359 581"]:
        parts.append(p(d, "none", c["light"], 1.15, opacity=.47))
    for d in ["M106 185Q131 180 149 191Q129 192 116 200Z",
              "M235 232Q270 218 287 237Q267 248 246 246Z",
              "M99 319Q128 307 157 326Q139 338 114 337Z",
              "M252 390Q277 383 298 404Q287 418 264 415Z",
              "M128 479Q158 474 181 492Q163 506 147 501Z",
              "M289 569Q316 558 337 576Q326 588 302 584Z"]:
        parts.append(p(d, c["light"], opacity=.13))
    for d in ["M126 155Q134 162 134 179", "M268 172Q259 185 257 197",
              "M136 254Q126 268 125 283", "M267 304Q263 323 251 334",
              "M169 364Q174 375 168 390", "M173 497Q186 507 190 516",
              "M287 553Q279 568 280 578", "M216 584Q217 597 225 608"]:
        parts.append(p(d, "none", c["deep"], .8, opacity=.15))
    for x, y, scale in [(30, 97, 1.08), (458, 121, 1.1)]:
        parts.append(_willow(x, y, scale, c, p, g, .95))
    parts.extend([
        p("M0 237Q13 251 16 281Q12 321 20 341V374Q5 353 0 329Z M480 343Q466 366 468 408Q477 447 459 465L480 478Z", c["bark_dark"], opacity=.67),
        p("M0 650Q57 637 103 652Q127 637 179 650L181 671Q121 658 72 678L0 684Z M301 650Q337 636 376 652Q422 644 480 664V687Q437 678 404 679Q356 669 304 667Z", c["earth"], opacity=.65),
    ])
    return parts


def _marsh_foreground(c, p, e, g):
    parts = [
        p("M0 0H79Q67 21 82 32Q64 43 74 56Q48 59 44 75Q21 70 19 89H0Z M480 0H408Q415 16 401 28Q420 39 412 53Q438 58 442 75L480 85Z", c["deep"], c["deep"], .55),
        p("M0 10Q29 3 55 21Q39 29 28 28Q42 45 27 58L0 68Z M480 13Q449 8 426 23Q435 38 452 38Q436 53 457 66L480 69Z", c["shade"]),
        p("M0 272Q14 267 19 284L18 312L12 330Q18 344 19 367L13 389Q18 411 18 434L9 449L0 448Z M480 192Q467 191 461 213L463 251L470 268Q463 294 461 318L467 340L461 364V395L480 405Z", c["bark_dark"]),
        p("M4 283Q15 301 9 327Q18 348 12 376M474 212Q465 238 473 262Q464 290 469 319", "none", c["bark_light"], 1.2, opacity=.57),
        g([
            p("M0 650Q38 643 70 653Q94 645 127 653Q147 652 157 667Q135 676 108 670Q88 682 62 672Q33 685 0 675Z M326 650Q350 644 374 653Q400 648 423 660Q450 654 480 666V683Q453 677 427 686Q399 672 372 677Q347 669 326 670Z", c["shade"], c["deep"], .65),
            p("M5 651Q39 647 66 656Q97 650 125 657M345 653Q370 648 393 659Q425 656 455 669", "none", c["light"], 1.25, opacity=.75),
        ], "translate(0 646) scale(1 .25) translate(0 -646)"),
    ]
    for x, y, scale, turn in [(51, 676, .31, -9), (132, 677, .31, 9), (375, 677, .32, -7), (450, 683, .33, 13)]:
        parts.append(_reeds(x, y, scale, c, p, g, turn))
    for x, y, turn in [(90, 716, -8), (139, 705, 11), (365, 719, 7), (425, 711, -13)]:
        parts.append(g([
            p("M-17 1Q-18 -10 -2 -13Q15 -13 18 -2Q10 11 -8 8L0 1Z", c["ground"], c["deep"], .55),
            p("M-12 -5Q-4 -11 9 -6M-11 4L-3 4M1 -10L0 -1", "none", c["light"], .7, opacity=.72),
            p("M-3 10Q7 12 17 6", "none", "#dce9da", .9, opacity=.53),
        ], f"translate({x} {y}) rotate({turn}) scale(.45)"))
    return parts


def _cavern_background(c, p, e, g):
    parts = [p("M0 0H480V800H0Z", "url(#ground)")]
    parts.extend([
        p("M0 0H480V195Q420 135 383 141Q335 116 297 133Q267 109 220 132Q164 111 133 145Q65 129 0 196Z", c["deep"]),
        p("M42 109L83 72L123 78L169 43L210 69L248 39L293 69L345 51L381 91L430 88L459 140L408 149L382 132L337 148L294 129L254 153L213 136L174 162L128 139L94 168Z", c["shade"], opacity=.69),
        p("M157 140L182 106L210 112L237 89L269 109L297 103L322 138L296 148L273 133L246 150L219 131L195 152Z", c["mist"], opacity=.64),
        p("M183 0L199 39L184 61L171 38Z M244 0L260 56L244 86L230 49Z M325 0L338 36L329 70L311 41Z", c["stone"], c["deep"], .8),
        p("M183 3L186 35L178 44M244 5L249 49L243 66M327 6L326 40L320 44", "none", c["light"], 1.15, opacity=.65),
        p("M0 144L29 119L47 146L62 185L48 223L66 257L44 298L58 343L40 382L53 427L37 463L45 518L32 561L40 616L0 657Z", "url(#rock)", c["deep"], .8),
        p("M480 123L452 113L431 149L424 192L441 231L421 276L442 314L426 360L444 401L428 445L445 490L433 536L450 579L440 625L480 661Z", "url(#rock)", c["deep"], .8),
        p("M0 170L21 156L37 193L24 218L43 252L25 278L41 318L24 348L39 391L18 420L34 461L21 498L32 536L15 577L26 614L0 639Z", c["deep"], opacity=.4),
        p("M480 158L462 145L445 182L463 222L445 260L462 297L446 337L465 378L450 416L463 457L448 497L465 536L455 578L480 614Z", c["deep"], opacity=.41),
        p("M38 200L101 170L176 175L218 155L295 163L341 150L420 180L434 230L366 257L285 247L206 272L124 251L59 270Z", c["light"], opacity=.17),
        p("M45 354L111 327L181 339L229 315L300 340L375 317L426 347L430 402L367 428L291 409L215 442L145 420L61 450Z", c["stone"], opacity=.22),
        p("M41 519L100 495L178 508L240 486L302 511L374 484L439 523L426 599L356 615L281 594L207 624L133 600L51 621Z", c["shade"], opacity=.23),
        p("M67 200L108 181L173 188L208 173L245 180M279 190L324 173L367 183L407 195M74 373L117 353L177 365L209 347M247 364L298 362L332 347L389 365M75 543L117 524L168 535L203 517M260 542L312 531L351 516L398 540", "none", c["light"], 1.1, opacity=.44),
    ])
    floor_faces = [
        "M99 224L146 202L193 211L210 240L184 274L127 269L91 250Z",
        "M272 218L323 199L370 213L383 245L347 276L292 262Z",
        "M160 302L200 281L254 290L283 324L249 359L191 352L152 333Z",
        "M67 419L113 387L162 403L176 435L140 464L89 454Z",
        "M284 386L338 364L392 386L405 422L370 458L310 450L270 419Z",
        "M166 490L214 465L266 480L290 514L253 549L195 541L154 513Z",
        "M63 586L113 559L163 577L169 613L133 637L78 623Z",
        "M309 571L354 544L402 563L419 593L384 627L330 616Z",
    ]
    floor_sides = [
        "M91 250L127 269L184 274L210 240L207 247L186 280L127 276L92 256Z",
        "M292 262L347 276L383 245L382 252L349 283L292 269Z",
        "M152 333L191 352L249 359L283 324L282 331L251 367L190 359L153 340Z",
        "M89 454L140 464L176 435L174 442L142 470L89 460Z",
        "M270 419L310 450L370 458L405 422L403 430L372 465L309 457L271 426Z",
        "M154 513L195 541L253 549L290 514L288 522L255 556L194 548L156 519Z",
        "M78 623L133 637L169 613L168 620L135 643L79 629Z",
        "M330 616L384 627L419 593L418 600L386 634L330 623Z",
    ]
    for index, face in enumerate(floor_faces):
        parts.append(p(floor_sides[index], c["deep"], opacity=.15))
        parts.append(p(face, c["earth"] if index % 3 == 0 else c["stone"], c["shade"], .7, opacity=.4))
    for rim in ["M105 225L148 210L185 217L201 239", "M281 222L324 209L362 219L374 244",
                "M168 307L202 291L246 299L272 323", "M77 423L116 397L155 411L166 434",
                "M293 391L339 374L384 392L395 420", "M174 493L216 475L259 488L280 513",
                "M72 588L115 569L155 582", "M317 575L357 555L394 569L409 592"]:
        parts.append(p(rim, "none", c["light"], 1.2, opacity=.53))
    for reflection in ["M31 302L56 286L63 312L88 321L68 337L67 359L46 344L30 349Z",
                       "M429 365L449 345L459 365L475 371L455 382L457 401L438 387L420 386Z",
                       "M22 571L44 554L52 572L75 580L56 589L52 610L35 594L20 595Z"]:
        parts.append(p(reflection, "#d7ece7", opacity=.12))
    cracks = [
        "M87 274L101 283L98 306L119 314L131 338M98 306L80 318",
        "M390 262L378 286L389 307L374 328M389 307L408 309",
        "M183 352L188 367L176 382L186 397L207 399",
        "M231 448L225 466L238 481L233 498M238 481L259 476",
        "M79 481L90 499L83 518L99 532M390 480L374 501L385 524",
        "M303 607L293 593L305 578L298 563",
    ]
    for crack in cracks:
        parts.append(p(crack, "none", c["deep"], .7, opacity=.36))
    for d in ["M26 217L44 224L33 249", "M29 365L46 371L39 399", "M454 245L441 251L456 279",
              "M449 430L436 441L450 465", "M29 513L39 527L31 547", "M453 559L445 584L458 592"]:
        parts.append(p(d, "none", c["light"], 1.8, opacity=.6))
    for x, y, size, turn in [(43, 152, .95, -13), (415, 140, .97, 14), (28, 320, .69, -14),
                              (452, 387, .64, 17), (18, 592, .62, -12), (457, 609, .65, 12)]:
        parts.append(_crystals(x, y, size, c, p, e, g, turn))
    for x, y, w, h, turn in [(120, 165, 41, 14, 3), (377, 308, 39, 15, -8), (124, 485, 34, 13, 8), (362, 633, 48, 15, -7)]:
        parts.append(_stone(x, y, w, h, c, p, g, turn, .56))
    parts.extend([
        p("M22 657L79 644L111 651L151 646L176 662L165 679L112 673L73 684L22 676Z M314 660L351 645L392 655L433 648L480 669V695L444 683L393 682L349 674L319 679Z", c["stone"], c["deep"], .6),
        p("M35 658L75 651L110 658L148 653M330 662L352 653L391 661L435 656", "none", c["light"], 1.4, opacity=.7),
    ])
    return parts


def _cavern_foreground(c, p, e, g):
    parts = [
        p("M0 0H112L99 23L73 31L80 52L49 61L37 85L0 90Z M480 0H363L375 27L408 35L405 56L437 68L449 88L480 94Z", c["deep"], c["deep"], .6),
        p("M0 8L44 12L72 28L56 43L28 44L17 66L0 72Z M480 14L449 16L415 35L433 49L453 53L470 74L480 78Z", c["stone"], opacity=.59),
        p("M0 149L14 151L20 171L12 189L20 215L15 237L19 261L9 286L17 310L13 338L19 365L9 389L17 418L12 443L18 470L9 494L16 526L10 550L18 578L14 605L20 627L0 644Z M480 131L465 136L460 158L469 183L461 210L468 239L460 263L470 291L462 318L469 341L461 369L470 393L462 422L468 449L461 474L469 500L462 532L469 557L461 585L466 611L459 635L480 644Z", c["stone"], c["deep"], .6),
        p("M4 164L15 181L8 204M5 262L15 278L10 297M5 359L14 378L9 399M475 151L465 169L470 189M475 282L465 300L471 321M475 417L466 436L471 455M474 555L465 576L473 596", "none", c["light"], 1.25, opacity=.7),
    ]
    for x, y, w, h, turn in [(52, 654, 38, 10, -7), (130, 654, 31, 9, 7), (366, 654, 40, 10, -6),
                            (448, 660, 36, 11, 7), (71, 769, 60, 20, -10), (405, 770, 64, 20, 4)]:
        parts.append(_stone(x, y, w, h, c, p, g, turn))
    for x, y, size, turn in [(34, 674, .24, -9), (135, 676, .25, 9), (348, 676, .25, -8), (446, 690, .28, 13)]:
        parts.append(_crystals(x, y, size, c, p, e, g, turn))
    return parts


def _root(x, y, width, depth, colors, path, group, turn=0):
    parts = [
        path("M-56 -3Q-30 -24 -7 -15Q10 -16 28 -5L56 5L48 12Q27 8 13 4Q-4 7 -21 1Q-34 7 -58 9Z", "url(#bark)", colors["bark_dark"], .7),
        path("M-49 -1Q-24 -15 -6 -8Q10 -10 29 0L45 5", "none", colors["bark_light"], 1.4, opacity=.8),
        path("M-42 6Q-23 -1 -10 3Q9 7 17 2M-6 -13L-10 -3M27 -4L25 5", "none", colors["bark_dark"], .75),
        path("M-35 -6Q-27 -10 -18 -7Q-11 -2 -19 0Q-28 2 -31 -3Q-31 -7 -23 -6", "none", colors["bark_dark"], .7, opacity=.7),
        path("M-26 -8Q-33 -4 -25 0M-9 1Q9 3 24 1M-45 3L-35 1M29 8L38 9", "none", colors["bark_light"], .6, opacity=.69),
        path("M-14 -12L-24 -19L-20 -20L-8 -12Z M29 1L40 -3L42 -1L31 5Z", colors["bark"], colors["bark_dark"], .5),
    ]
    return group(parts, f"translate({x} {y}) rotate({turn}) scale({width/114:.4f} {depth/36:.4f})")


def _ancient_tree(c, p, g):
    parts = [
        p("M187 100Q213 74 207 42Q194 12 205 -31L229 -64L266 -63Q284 -29 275 6Q266 40 287 65L328 97Q307 109 281 90Q265 99 248 89Q224 109 211 97Q197 105 187 100Z", "url(#bark)", c["bark_dark"], 1.05),
        p("M217 28Q180 12 150 -21Q126 -39 97 -45M273 27Q309 1 340 -20Q377 -41 399 -34", "none", c["bark_dark"], 15),
        p("M218 27Q180 7 150 -23Q126 -39 99 -42M272 24Q310 -2 341 -23Q376 -42 397 -37", "none", c["bark"], 10),
        p("M213 92Q232 66 228 40Q221 18 231 -25M253 84Q257 57 250 34Q243 10 254 -40", "none", c["bark_light"], 2.2, opacity=.73),
        p("M223 90L216 77L224 65M266 79L257 68L263 51M236 11L231 0L240 -14", "none", c["bark_dark"], 1.35),
    ]
    crowns = [
        "M0 0H140Q128 30 98 33Q77 52 51 37Q31 49 0 40Z",
        "M48 0H258Q250 23 220 22Q192 38 171 26Q140 44 119 27Q79 33 48 0Z",
        "M244 0H449Q430 28 406 24Q382 42 357 27Q331 43 314 29Q275 33 244 0Z",
        "M410 0H480V47Q459 61 439 45Q415 48 410 23Z",
    ]
    for index, crown in enumerate(crowns):
        parts.append(p(crown, c["deep"] if index % 2 else c["shade"], c["deep"], .75))
    parts.extend([
        p("M16 0H112Q94 18 72 19Q46 30 22 17Z M135 0H224Q213 17 189 16Q161 27 143 13Z M284 0H374Q362 18 338 15Q315 28 292 14Z M421 0H478V20Q454 27 421 0Z", c["light"], opacity=.56),
        p("M0 65Q69 46 122 68L182 87Q136 95 102 82Q52 74 0 91Z M297 89Q349 61 395 73Q443 52 480 69V93Q438 87 405 92Q359 79 322 101Z", c["mist"], opacity=.62),
    ])
    return parts


def _sanctuary_background(c, p, e, g):
    parts = [p("M0 0H480V800H0Z", "url(#ground)"), p("M0 0H480V142H0Z", "url(#sky)")]
    parts.extend([
        p("M0 99Q62 68 129 86Q180 70 234 99Q291 72 348 94Q410 77 480 105V160H0Z", c["mist"]),
        p("M0 123Q79 104 129 121Q184 102 235 123Q293 104 356 124Q418 107 480 128V800H0Z", "url(#ground)"),
        p("M365 0L413 0L332 307L219 536L195 524L281 292Z", c["light"], opacity=.22),
        p("M400 0H427L345 248L280 386L258 375L317 214Z", "#fff6d7", opacity=.16),
        p("M0 162Q31 139 69 153Q95 170 72 194L29 209L0 237Z M480 202Q440 174 411 195Q393 221 417 247L480 285Z M0 464Q46 443 80 463Q108 487 87 521L34 542L0 585Z", c["shade"], opacity=.3),
    ])
    for x, y, w, depth, turn in [(10, 176, 140, 40, -25), (472, 249, 147, 42, 24),
                                (4, 396, 154, 47, -17), (478, 494, 156, 47, 21), (9, 609, 132, 33, -13)]:
        parts.append(_root(x, y, w, depth, c, p, g, turn))
    mosaic = [
        "M56 215L118 180L179 188L211 225L194 269L130 287L76 263Z",
        "M193 186L253 169L312 188L305 240L253 266L221 222Z",
        "M323 187L378 214L414 259L373 299L316 272L304 240Z",
        "M74 278L129 302L183 280L213 324L188 371L126 379L64 343Z",
        "M211 239L253 280L302 257L332 309L301 354L246 355L212 324Z",
        "M379 318L418 289L439 348L414 404L356 412L318 363L338 318Z",
        "M63 364L120 394L174 383L214 424L193 470L138 484L78 455Z",
        "M201 376L247 370L298 374L334 419L301 466L243 478L211 441Z",
        "M358 427L418 421L421 478L374 521L319 493L313 472Z",
        "M93 478L139 498L196 484L226 528L200 566L136 574L86 540Z",
        "M224 491L266 492L310 484L352 531L321 581L268 591L217 563Z",
        "M149 589L200 582L242 606L251 644H163L127 619Z",
        "M284 608L329 595L380 611L404 644H279Z",
    ]
    mosaic_sides = [
        "M76 263L130 287L194 269L192 275L131 294L75 269Z",
        "M221 222L253 266L305 240L304 247L253 273L219 229Z",
        "M316 272L373 299L414 259L413 266L375 307L317 279Z",
        "M64 343L126 379L188 371L213 324L211 331L190 378L126 386L65 350Z",
        "M212 324L246 355L301 354L332 309L330 316L303 361L245 363L213 331Z",
        "M356 412L414 404L439 348L437 356L416 411L357 419Z",
        "M78 455L138 484L193 470L214 424L213 431L195 478L138 492L79 462Z",
        "M211 441L243 478L301 466L334 419L332 427L303 474L243 486L212 449Z",
        "M319 493L374 521L421 478L420 485L375 529L320 500Z",
        "M86 540L136 574L200 566L226 528L224 535L202 574L136 582L87 547Z",
        "M217 563L268 591L321 581L352 531L350 539L323 589L268 599L218 570Z",
        "M127 619L163 644H251L250 650H164L129 626Z",
        "M279 644H404L402 650H279Z",
    ]
    for index, tile in enumerate(mosaic):
        parts.append(p(mosaic_sides[index], c["deep"], opacity=.17))
        parts.append(p(tile, c["stone"] if index % 3 else c["earth"], c["shade"], 1.05, opacity=.6))
    for d in ["M87 224L119 199L169 206L193 228", "M207 195L253 181L293 198", "M337 203L371 225L396 258",
              "M77 292L128 314L174 297", "M224 257L251 289L295 272", "M73 382L121 408L166 399",
              "M215 391L250 385L290 390L316 421", "M101 496L140 511L187 501", "M236 508L269 507L302 500",
              "M146 602L194 598L227 615", "M292 620L329 609L370 623"]:
        parts.append(p(d, "none", c["light"], 1.6, opacity=.75))
    for d in ["M144 184L151 207L142 223L154 240M151 207L170 207", "M366 219L349 237L356 256L344 273",
              "M91 327L102 337L95 354", "M271 352L278 332L267 317L276 295M278 332L302 325",
              "M166 467L158 451L168 438L159 418", "M357 507L348 490L359 473L351 452",
              "M256 567L243 550L255 536L246 517", "M189 641L184 623L195 613"]:
        parts.append(p(d, "none", c["deep"], .65, opacity=.4))
    moss = [
        "M56 215Q78 209 86 226Q77 245 76 263L68 258Q58 238 56 215Z",
        "M415 260Q413 279 398 282Q391 299 373 299L368 290Q387 279 391 267Z",
        "M64 340Q78 341 86 354Q78 364 66 365Z",
        "M408 404Q393 416 375 413Q365 427 350 431L351 417Q368 402 389 400Z",
        "M83 455Q104 453 111 466Q103 481 94 482L88 475Z",
        "M200 566Q193 580 175 579Q161 590 149 589L152 580Q172 570 184 568Z",
    ]
    for moss_patch in moss:
        parts.append(p(moss_patch, c["shade"], c["deep"], .45, opacity=.67))
    for x, y, rx, ry, turn in [(81, 296, 41, 17, -22), (121, 433, 54, 19, 13), (376, 554, 43, 14, -9)]:
        shadow = [e("ellipse", cx=0, cy=0, rx=rx, ry=ry, fill=c["deep"], opacity=.045)]
        for sx, sy, angle in [(-19, -3, -22), (-2, 4, 13), (17, -2, 31)]:
            shadow.append(g([p("M0 0Q-11 -15 -4 -23Q7 -19 8 -5Q5 2 0 0Z", c["deep"], opacity=.09)], f"translate({sx} {sy}) rotate({angle})"))
        parts.append(g(shadow, f"translate({x} {y}) rotate({turn})"))
    parts.extend(_ancient_tree(c, p, g))
    parts.extend([
        p("M0 651Q41 635 75 650Q111 638 156 652L175 674Q135 672 108 680Q62 667 0 681Z M307 649Q342 635 376 650Q423 639 480 664V690Q434 676 391 683Q352 668 311 672Z", c["earth"], c["shade"], .65),
        p("M39 130L65 120L83 129L73 141L54 144Z M400 145L425 132L442 145L431 158L414 163Z", c["stone"], c["shade"], .6),
    ])
    return parts


def _sanctuary_foreground(c, p, e, g):
    parts = [
        p("M0 0H118Q112 20 87 20Q79 38 57 32Q36 50 18 38L0 54Z M480 0H370Q378 20 402 22Q410 40 431 35Q452 52 480 46Z", c["deep"], c["deep"], .7),
        p("M15 0H96Q82 19 66 15Q45 33 24 17Z M393 0H480V24Q456 36 438 24Q416 25 393 0Z", c["light"], opacity=.36),
        p("M0 164Q11 175 15 196L9 223Q18 246 20 272L12 294Q16 322 16 348L7 371Q16 392 19 417L12 448Q17 471 18 495L6 523Q14 550 18 572L11 601L20 632L0 644Z M480 187Q468 192 463 214L470 241Q462 263 460 290L468 318Q462 340 461 369L472 390Q462 415 461 442L471 463Q463 490 461 516L470 542Q462 569 460 590L469 617L459 635L480 644Z", "url(#bark)", c["bark_dark"], .65),
        p("M5 183Q14 207 7 226Q18 253 12 276M5 396Q16 420 9 446M476 220Q464 247 470 270M475 403Q464 429 471 452M475 550Q464 575 471 597", "none", c["bark_light"], 1.2, opacity=.68),
    ]
    for x, y, w, depth, turn in [(63, 654, 75, 8, -2), (126, 661, 32, 10, 11),
                                (388, 654, 79, 8, 3), (350, 662, 31, 9, -11),
                                (80, 778, 145, 31, -3), (405, 779, 152, 32, 4)]:
        parts.append(_root(x, y, w, depth, c, p, g, turn))
    for x, y, w, h, turn in [(37, 671, 38, 11, -12), (140, 754, 28, 10, 8),
                            (353, 755, 31, 11, -7), (441, 678, 38, 12, 11)]:
        parts.append(_stone(x, y, w, h, c, p, g, turn))
    for x, y, turn in [(91, 672, -12), (364, 670, 18), (38, 758, -17), (447, 756, 13)]:
        parts.append(g([
            p("M-16 3Q-22 -6 -12 -15Q-4 -13 0 -3Q-4 -20 6 -22Q16 -17 10 -3Q22 -12 27 -3Q23 8 9 7Q0 17 -9 8Z", c["shade"], c["deep"], .45),
            p("M-12 -11L-4 2L7 -16M-3 3L21 -3", "none", c["light"], .75, opacity=.66),
        ], f"translate({x} {y}) rotate({turn}) scale(.48)"))
    return parts
