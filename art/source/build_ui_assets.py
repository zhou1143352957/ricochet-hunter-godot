"""Build original UI illustrations and subset the licensed Noto fonts."""

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "assets/ui"
FONTS = ROOT / "assets/fonts"


def write_svg(name, body, width=128, height=128):
    source = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n'
    (UI / f"{name}.svg").write_text(source, encoding="utf-8")


INK = "#423429"


def make_surface(name, palette, pressed=False, height=64, radius=16):
    face, light, shade, depth, edge = palette
    front_y = 5 if pressed else 2
    front_height = height - 9
    width = 160
    body = f"""
<defs>
 <linearGradient id="paint" gradientUnits="userSpaceOnUse" x1="0" y1="{front_y}" x2="0" y2="{front_y + front_height}">
  <stop stop-color="{light}"/><stop offset=".38" stop-color="{face}"/><stop offset="1" stop-color="{shade}"/>
 </linearGradient>
</defs>
<rect x="2" y="7" width="156" height="{front_height}" rx="{radius}" fill="{depth}"/>
<rect x="2" y="{front_y}" width="156" height="{front_height}" rx="{radius}" fill="url(#paint)" stroke="{edge}" stroke-width="1.75"/>
<rect x="6" y="{front_y + 4}" width="148" height="{front_height - 8}" rx="{radius - 4}" fill="none" stroke="{light}" stroke-width="1.7" opacity=".65"/>
<path d="M20 {front_y + front_height - 5}H140" fill="none" stroke="{depth}" stroke-width="2.6" stroke-linecap="round" opacity=".6"/>
<path d="M23 {front_y + 9}Q43 {front_y + 5} 60 {front_y + 9}M102 {front_y + 9}Q121 {front_y + 6} 139 {front_y + 11}" fill="none" stroke="{light}" stroke-width="2.1" stroke-linecap="round" opacity=".6"/>
<path d="M7 {front_y + 22}Q5 {front_y + 13} 12 {front_y + 8}L16 {front_y + 6}Q10 {front_y + 13} 11 {front_y + 23}Z" fill="{light}"/>
<path d="M149 {front_y + front_height - 8}Q154 {front_y + front_height - 12} 155 {front_y + front_height - 19}L155 {front_y + front_height - 10}L151 {front_y + front_height - 6}Z" fill="{shade}"/>
"""
    write_svg(name, body, width, height)


def build_surfaces():
    palettes = {
        "primary": ("#C9823E", "#F1C77E", "#9B582F", "#5B3825", "#61472F"),
        "secondary": ("#E9DDB8", "#FFF0CE", "#CEBD96", "#806847", "#82704F"),
        "icon": ("#CFB982", "#F7DFA5", "#A98B59", "#604B34", "#655137"),
        "row": ("#E6DFC4", "#FFF1D4", "#CCC8A7", "#7F8660", "#7A7B58"),
        "row_selected": ("#DCE4BD", "#F7F3CC", "#AAB58C", "#5F745B", "#5D7152"),
        "fire": ("#A95A31", "#DA9E59", "#794527", "#4C342A", "#D4AF6C"),
        "ice": ("#4D98B0", "#A1DAD9", "#316878", "#34474D", "#BBDACA"),
        "storm": ("#76659C", "#B9A9D3", "#4B4269", "#40384B", "#DDD0AE"),
    }
    disabled = ("#C6D2CC", "#E0E5D7", "#ADBDB7", "#80958C", "#7A938D")
    for name, palette in palettes.items():
        make_surface(f"surface_{name}", palette)
        make_surface(f"surface_{name}_pressed", palette, pressed=True)
        hover = (palette[1], palette[1], palette[0], palette[3], palette[4])
        make_surface(f"surface_{name}_hover", hover)
    make_surface("surface_disabled", disabled)
    for name, palette in {
        "fire": ("#BD9973", "#E5C7A0", "#977E61", "#705940", "#AA9978"),
        "ice": ("#80ABB2", "#C3D8CA", "#65878F", "#4F686C", "#A5C0AC"),
        "storm": ("#9A90AA", "#D8CECE", "#746D89", "#5B566B", "#B8ABAF"),
    }.items():
        make_surface(f"surface_{name}_quiet", palette)
    make_surface(
        "surface_panel",
        ("#F0E6C9", "#FFF4D8", "#D5CFAB", "#7C805B", "#8D8A65"),
        height=160,
        radius=20,
    )
    make_surface("surface_hud", ("#765339", "#A88355", "#573D2D", "#3C2B22", "#D2AB70"))
    make_surface("surface_number", ("#597568", "#AAC29A", "#3F5C50", "#2E473D", INK))


def build_icons():
    write_svg("fire", f"""
<path d="M69 7C78 21 75 30 83 42C88 38 91 31 92 25C110 42 109 60 110 74C111 98 91 119 65 120C37 120 16 103 16 78C16 60 30 51 33 34C45 39 50 48 48 59C62 50 69 32 69 7Z" fill="#F59B56" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M33 34C45 39 50 48 48 59C36 74 30 90 40 108C25 100 20 91 20 78C20 61 31 52 33 34Z" fill="#FFC781"/>
<path d="M92 25C110 43 109 61 110 74C111 98 91 119 65 120L62 112C84 99 95 84 96 65C96 49 94 37 92 25Z" fill="#C97548"/>
<path d="M69 7C78 21 75 30 83 42C87 51 86 57 81 63C78 40 72 31 68 26Z" fill="#FBB674"/>
<path d="M66 57C70 73 88 81 86 97C84 110 73 119 60 115C45 112 35 102 38 89C41 78 50 73 54 66C51 78 53 86 60 91C67 81 69 68 66 57Z" fill="#FFE7A5"/>
<path d="M65 86C67 95 76 98 73 107C71 114 63 118 55 113C48 110 46 102 50 96C52 102 55 105 60 105C65 99 66 92 65 86Z" fill="#FFF5D1"/>
<path d="M28 77C27 87 31 96 39 101" fill="none" stroke="#FFD8A0" stroke-width="3.5" stroke-linecap="round"/>
""")
    write_svg("ice", f"""
<path d="M22 55L40 31L58 54L49 102L27 89Z" fill="#69ABBA" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M40 31L43 63L22 55Z" fill="#B7E2E1"/>
<path d="M43 63L49 102L27 89Z" fill="#518C9E"/>
<path d="M83 48L104 36L116 64L107 102L77 102Z" fill="#77BCCC" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M83 48L104 36L98 64Z" fill="#D2EFE7"/>
<path d="M98 64L116 64L107 102L86 98Z" fill="#5595AA"/>
<path d="M67 8L94 27L99 89L69 118L41 97L38 43Z" fill="#7DCEDD" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M67 8L94 27L65 47L38 43Z" fill="#D5F3EC"/>
<path d="M38 43L65 47L69 118L41 97Z" fill="#61AEBF"/>
<path d="M94 27L99 89L84 103L80 51Z" fill="#4C94AB"/>
<path d="M67 23L82 39L76 89L68 105L56 87L56 51Z" fill="#E9FCF2"/>
<path d="M67 23L64 57L56 87L56 51Z" fill="#A8E7E6"/>
<path d="M46 54L48 78" fill="none" stroke="#BAE8E4" stroke-width="3" stroke-linecap="round"/>
""")
    write_svg("storm", f"""
<path d="M81 8L29 65Q25 71 31 74L55 79L39 114Q37 121 43 118L108 58Q114 53 108 50L78 48L95 12Q98 7 90 8Z" fill="#A99BDD" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M81 8L29 65Q25 71 31 74L55 79L39 114L68 72L45 69L88 8Z" fill="#D9D2ED"/>
<path d="M78 48L108 50Q114 53 108 58L43 118L68 72L64 65L90 51Z" fill="#8274B4"/>
<path d="M78 22L49 62L61 66L55 74L66 76L51 102L91 60L69 57L82 37L65 49Z" fill="#FFF2CE"/>
<path d="M15 31L19 37L25 39L19 42L15 48L12 42L6 39L12 37Z" fill="#E5B75D" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M112 83L115 88L122 91L115 94L112 100L109 94L103 91L109 88Z" fill="#DDD7EC" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
""")
    write_svg("heart", f"""
<path d="M64 112L21 77C7 66 7 45 15 33C29 14 50 19 64 37C76 19 98 15 112 33C123 49 119 66 107 78Z" fill="#E77D73" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M112 33C123 49 119 66 107 78L64 112L41 94C67 97 94 71 101 50Z" fill="#B95152"/>
<path d="M21 34C29 23 44 25 51 34C43 33 30 36 23 45C18 47 17 40 21 34Z" fill="#F7C4A2"/>
<path d="M67 50C75 35 91 31 100 36C92 33 79 44 72 55Z" fill="#E99A86"/>
""")
    write_svg("star", f"""
<path d="M62 11Q64 7 67 11L82 41L114 46Q119 47 115 51L92 75L97 107Q98 113 92 110L64 95L34 110Q29 113 30 107L36 76L12 52Q8 47 14 46L47 41Z" fill="#E5B75D" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M64 9L64 65L31 110L36 76L11 48L47 41Z" fill="#F5D58B"/>
<path d="M64 65L97 111L92 75L117 48Z" fill="#B98642"/>
<path d="M64 38L80 62L64 84L48 62Z" fill="#F8DD9F"/>
<path d="M64 38L64 84L48 62Z" fill="#DEAC59"/>
""")
    speaker = f"""
<path d="M17 49H40L73 25Q80 20 80 28V102Q80 109 73 104L40 82H17Q12 82 12 76V55Q12 49 17 49Z" fill="#DCA95B" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M48 52L73 35V94L48 77Z" fill="#FFE0A1"/>
<path d="M12 69H40L80 95V102Q80 109 73 104L40 82H17Q12 82 12 76Z" fill="#A57547"/>
"""
    sound_paths = '<path d="M92 46C110 57 110 73 92 85M108 31C130 49 130 81 108 99" fill="none" stroke="#4D7D86" stroke-width="6.5" stroke-linecap="round"/>'
    write_svg("sound", speaker + sound_paths)
    mute_path = '<path d="M94 51L117 80M117 51L94 80" fill="none" stroke="#6D827E" stroke-width="7" stroke-linecap="round"/>'
    write_svg("mute", speaker + mute_path)
    pause_bar = f"""
<path d="M32 20H48L54 26V102L48 108H32L26 102V26Z" fill="#5F9294" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M32 20H48L54 26L49 33H31L26 26Z" fill="#AACABB"/>
<path d="M48 20L54 26V102L48 108V33Z" fill="#3D6D7A"/>
<path d="M30 36H37V92H30Z" fill="#83B0AC"/>
"""
    pause = pause_bar + f'<g transform="translate(48 0)">{pause_bar}</g>'
    write_svg("pause", pause)
    write_svg("emblem", pause)
    write_svg("back", f"""
<path d="M75 22Q79 19 82 23L88 31L63 55H108Q113 55 113 60V70Q113 75 108 75H63L88 99L80 109L27 68Q22 64 27 60Z" fill="#668C94" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M75 22L82 23L34 63L52 65L88 99L80 109L27 68Q22 64 27 60Z" fill="#A6C7B9"/>
<path d="M63 68H111V74H63L86 98L80 105L53 70Z" fill="#426A76"/>
""")
    write_svg("flourish", f"""
<path d="M170 25C178 7 196 3 213 8C204 22 190 31 170 25Z" fill="#B7D879" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M267 8C284 3 302 7 310 25C290 31 276 22 267 8Z" fill="#9DC47E" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M175 23L201 12M279 12L304 23" fill="none" stroke="#638B6F" stroke-width="2.5" stroke-linecap="round"/>
<circle cx="240" cy="16" r="7" fill="#E5B75D" stroke="{INK}" stroke-width="2.5"/>
<path d="M236 13Q240 8 244 13Q241 17 236 17Z" fill="#FFF0BB"/>
""", 480, 32)
    write_svg("slider_knob", f"""
<circle cx="14" cy="16" r="11" fill="#5F4B31"/>
<circle cx="14" cy="13" r="11" fill="#D9AD65" stroke="{INK}" stroke-width="1.5"/>
<circle cx="14" cy="13" r="7.5" fill="#F1D49A"/>
<path d="M8 11Q12 5 18 8" fill="none" stroke="#FFF0BF" stroke-width="2.3" stroke-linecap="round"/>
<path d="M18 18Q20 17 21 13" fill="none" stroke="#AA7B44" stroke-width="2" stroke-linecap="round"/>
""", 28, 28)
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
