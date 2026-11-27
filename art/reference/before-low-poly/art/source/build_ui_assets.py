"""Build original UI illustrations and subset the licensed Noto fonts."""

from pathlib import Path
import argparse
import shutil

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "assets/ui"
FONTS = ROOT / "assets/fonts"


def write_svg(name, body, width=128, height=128):
    source = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n'
    (UI / f"{name}.svg").write_text(source, encoding="utf-8")


INK = "#25384E"


def make_badge(name, palette, figure):
    light, face, shade = palette
    body = f"""
<defs>
 <linearGradient id="rim" x1="0" y1="0" x2="0.25" y2="1"><stop stop-color="{light}"/><stop offset=".45" stop-color="{face}"/><stop offset="1" stop-color="{shade}"/></linearGradient>
 <linearGradient id="field" x1="0" y1="0" x2="0.5" y2="1"><stop stop-color="{face}"/><stop offset="1" stop-color="{shade}"/></linearGradient>
</defs>
<circle cx="64" cy="68" r="54" fill="{shade}" stroke="{INK}" stroke-width="7"/>
<circle cx="64" cy="60" r="54" fill="url(#rim)" stroke="{INK}" stroke-width="7"/>
<circle cx="64" cy="61" r="42" fill="url(#field)"/>
<path d="M24 42C30 28 40 21 54 19" fill="none" stroke="{light}" stroke-width="6" stroke-linecap="round"/>
{figure}
"""
    write_svg(name, body)


def make_surface(name, palette, pressed=False, height=64, radius=20):
    face, light, shade, depth = palette
    front_y = 5 if pressed else 2
    front_height = height - 13
    width = 160
    top = front_y + 8
    body = f"""
<defs>
 <linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{light}"/><stop offset=".28" stop-color="{face}"/><stop offset=".76" stop-color="{face}"/><stop offset="1" stop-color="{shade}"/></linearGradient>
</defs>
<rect x="3" y="9" width="154" height="{front_height}" rx="{radius}" fill="{depth}" stroke="{INK}" stroke-width="4"/>
<rect x="3" y="{front_y}" width="154" height="{front_height}" rx="{radius}" fill="url(#face)" stroke="{INK}" stroke-width="4"/>
<path d="M18 {top + 7}Q20 {top} 31 {top}H128" fill="none" stroke="{light}" stroke-width="4" stroke-linecap="round"/>
"""
    write_svg(name, body, width, height)


def build_surfaces():
    palettes = {
        "primary": ("#F18058", "#FFCB97", "#DC5A50", "#A9434C"),
        "secondary": ("#DFEFE9", "#F9FCEE", "#BBD9D6", "#7799AD"),
        "icon": ("#5186AA", "#9FDADB", "#365E86", "#29455F"),
        "row": ("#E8F2ED", "#FCFDF0", "#CADFDB", "#96B0B9"),
        "row_selected": ("#BEE9D5", "#E9F8D9", "#8AC9C0", "#598D9E"),
        "fire": ("#FFE5D2", "#FFF4DE", "#F8C49F", "#B57169"),
        "ice": ("#D6F3EE", "#F1FFEC", "#9BDDDC", "#6A97AB"),
        "storm": ("#EAE0FF", "#FFF3FF", "#C9B8EB", "#80719F"),
    }
    disabled = ("#C7D8DE", "#E4ECE7", "#B1C4D0", "#7B94A8")
    for name, palette in palettes.items():
        make_surface(f"surface_{name}", palette)
        make_surface(f"surface_{name}_pressed", palette, pressed=True)
        make_surface(f"surface_{name}_hover", (palette[1], "#FFFFFF", palette[0], palette[3]))
    make_surface("surface_disabled", disabled)
    make_surface("surface_panel", ("#EFF6E9", "#FCFDED", "#DAE9E0", "#728D9F"), height=160, radius=26)
    make_surface("surface_hud", ("#E3F2E8", "#FCFDEC", "#BEDBD9", "#7195A8"), radius=20)
    make_surface("surface_number", ("#5D9BC4", "#A7E2E4", "#3B759F", "#294D71"), radius=20)


def build_icons():
    make_badge("fire", ("#FFBB7B", "#F77553", "#BB3C50"), """
<path d="M67 23C73 39 94 44 94 66C94 85 81 100 62 100C42 100 28 87 28 68C28 53 38 44 47 35C46 47 49 53 55 57C62 48 67 38 67 23Z" fill="#FFBE64" stroke="#25384E" stroke-width="6" stroke-linejoin="round"/>
<path d="M90 58C94 78 82 95 64 97C51 96 39 91 34 79C48 85 61 84 67 76C75 70 80 62 81 51Z" fill="#F18442"/>
<path d="M67 53C72 64 82 69 81 81C80 92 72 98 62 98C51 97 43 90 43 80C43 71 49 66 55 61C54 69 56 74 61 76C66 69 69 62 67 53Z" fill="#FFF1B2"/>
<path d="M39 57C34 64 34 73 37 79" fill="none" stroke="#FFE3A0" stroke-width="5" stroke-linecap="round"/>
""")
    make_badge("ice", ("#B6F6F0", "#62D9EB", "#2D87B8"), """
<path d="M64 22L91 46L89 79L65 104L37 80L38 45Z" fill="#B6F8F3" stroke="#25384E" stroke-width="6" stroke-linejoin="round"/>
<path d="M64 22L60 56L38 45Z" fill="#F2FFF0"/>
<path d="M64 22L91 46L60 56Z" fill="#D1FFF4"/>
<path d="M91 46L89 79L60 56Z" fill="#5DBEDC"/>
<path d="M60 56L89 79L65 104Z" fill="#8CDFF0"/>
<path d="M60 56L65 104L37 80Z" fill="#4BA6CC"/>
<path d="M60 56L37 80L38 45Z" fill="#83D9E4"/>
<path d="M47 43L58 32" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>
""")
    make_badge("storm", ("#DFCAFF", "#B298F1", "#6E51B5"), """
<path d="M77 23L39 66L58 68L48 105L94 54L71 52Z" fill="#F4E9FF" stroke="#25384E" stroke-width="6" stroke-linejoin="round"/>
<path d="M77 23L52 61L66 63L48 105L77 61L64 59Z" fill="#FFFFFF"/>
<path d="M71 52L94 54L48 105L77 61Z" fill="#CCB9F0"/>
<path d="M39 66L58 68L48 105L63 70Z" fill="#B79ED8"/>
""")
    write_svg("heart", """
<defs><linearGradient id="heart" x1="0" y1="0" x2=".35" y2="1"><stop stop-color="#FF8C85"/><stop offset=".5" stop-color="#F75461"/><stop offset="1" stop-color="#CD344C"/></linearGradient></defs>
<path d="M64 115L20 78C2 60 6 33 25 24C41 15 57 24 64 38C72 23 87 16 103 24C124 35 124 61 107 78Z" fill="url(#heart)" stroke="#25384E" stroke-width="7" stroke-linejoin="round"/>
<path d="M115 52C112 70 88 93 64 111L41 92C66 94 88 70 96 48Z" fill="#D93551"/>
<path d="M23 46C26 33 38 29 48 36" fill="none" stroke="#FFDCD0" stroke-width="9" stroke-linecap="round"/>
""")
    write_svg("star", """
<path d="M64 8L81 41L117 47L91 73L96 110L64 94L31 110L37 74L10 47L47 41Z" fill="#FFCC69" stroke="#25384E" stroke-width="7" stroke-linejoin="round"/>
<path d="M64 8L64 69L31 110L37 74L10 47L47 41Z" fill="#FFE7A1"/>
<path d="M64 69L96 110L91 73L117 47Z" fill="#E8A44D"/>
<path d="M54 44L63 25" fill="none" stroke="#FFF7D2" stroke-width="5" stroke-linecap="round"/>
""")
    speaker = '<path d="M24 48H42L67 27V101L42 80H24Z" fill="#F6FCEB" stroke="#25384E" stroke-width="7" stroke-linejoin="round"/><path d="M45 53L61 41V91L45 77Z" fill="#ACD9DF"/>'
    sound_paths = '<path d="M82 45C99 57 99 72 82 84M99 29C126 48 126 79 99 99" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
    write_svg("sound", speaker + sound_paths.format(color=INK, width=16) + sound_paths.format(color="#F6FCEB", width=8))
    mute_path = '<path d="M84 48L109 81M109 48L84 81" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
    write_svg("mute", speaker + mute_path.format(color=INK, width=16) + mute_path.format(color="#FFC597", width=8))
    write_svg("pause", '<rect x="34" y="24" width="22" height="78" rx="7" fill="#F6FCEB" stroke="#25384E" stroke-width="7"/><rect x="74" y="24" width="22" height="78" rx="7" fill="#F6FCEB" stroke="#25384E" stroke-width="7"/><path d="M38 83H52V95H38ZM78 83H92V95H78Z" fill="#ABD2DC"/>')
    arrow = '<path d="M79 27L39 64L79 101M43 64H106" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
    write_svg("back", arrow.format(color=INK, width=22) + arrow.format(color="#F6FCEB", width=12))
    write_svg("emblem", """
<circle cx="64" cy="69" r="51" fill="#315B84" stroke="#25384E" stroke-width="6"/>
<circle cx="64" cy="61" r="51" fill="#81C8D7" stroke="#25384E" stroke-width="6"/>
<path d="M64 24L77 48L104 52L85 73L89 101L64 87L39 101L44 73L24 52L51 48Z" fill="#FFCB68" stroke="#25384E" stroke-width="6" stroke-linejoin="round"/>
<path d="M64 24V65L39 101L44 73L24 52L51 48Z" fill="#FFE49B"/>
<path d="M64 65L89 101L85 73L104 52Z" fill="#E5A34F"/>
<path d="M23 102C30 87 43 88 50 106C38 113 29 115 23 102ZM78 106C87 89 101 88 108 101C102 113 91 114 78 106Z" fill="#70C397" stroke="#25384E" stroke-width="5" stroke-linejoin="round"/>
""")
    write_svg("flourish", """
<path d="M154 20C167 1 191 2 199 12C187 25 165 28 154 20ZM281 12C291 1 313 1 326 20C315 28 293 25 281 12Z" fill="#A7DAA0" stroke="#25384E" stroke-width="4" stroke-linejoin="round"/>
<circle cx="240" cy="13" r="7" fill="#FFB97B" stroke="#25384E" stroke-width="3"/>
""", 480, 32)
    build_surfaces()


def build_fonts(cache):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    source = "".join(
        path.read_text(encoding="utf-8")
        for path in sorted((ROOT / "scripts").glob("*.gd"))
    )
    source += (ROOT / "assets/levels.json").read_text(encoding="utf-8")
    source += "".join(chr(i) for i in range(32, 127))
    source += "★☆♥·…—×回响遗迹冰封灼烧蓄力暴怒碎冰!融爆!连锁!连击保存失败出错退出试玩续命"
    for source_name, output_name, weight in [
        ("noto-sans-sc.ttf", "NotoSansSC-Regular.ttf", 400),
        ("noto-sans-sc.ttf", "NotoSansSC-Semibold.ttf", 600),
    ]:
        font = TTFont(cache / source_name)
        instance = instantiateVariableFont(font, {"wght": weight}, inplace=True)
        options = subset.Options()
        options.hinting = False
        options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
        sub = subset.Subsetter(options=options)
        sub.populate(text=source)
        sub.subset(instance)
        instance.save(FONTS / output_name)
        print(output_name, (FONTS / output_name).stat().st_size)
    shutil.copyfile(cache / "sans-OFL.txt", FONTS / "NotoSansSC-OFL.txt")
    (FONTS / "subset-characters.txt").write_text("".join(sorted(set(source))), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--font-cache", type=Path)
    args = parser.parse_args()
    UI.mkdir(parents=True, exist_ok=True)
    FONTS.mkdir(parents=True, exist_ok=True)
    build_icons()
    if args.font_cache is not None:
        build_fonts(args.font_cache)
    print("Original UI assets built.")


if __name__ == "__main__":
    main()
