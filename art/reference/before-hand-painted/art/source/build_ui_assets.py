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


INK = "#35454D"


def make_surface(name, palette, pressed=False, height=64, radius=14):
    face, _, depth, edge = palette
    front_y = 5 if pressed else 2
    front_height = height - 9
    width = 160
    body = f"""
<rect x="2" y="7" width="156" height="{front_height}" rx="{radius}" fill="{depth}"/>
<rect x="2" y="{front_y}" width="156" height="{front_height}" rx="{radius}" fill="{face}" stroke="{edge}" stroke-width="1.5"/>
"""
    write_svg(name, body, width, height)


def build_surfaces():
    palettes = {
        "primary": ("#218ED8", "#35A0E7", "#1763A8", "#196AA9"),
        "secondary": ("#F7FBFD", "#FFFFFF", "#B7CBD7", "#B8C8D2"),
        "icon": ("#F4FAFE", "#FFFFFF", "#A9C4D5", "#96B3C6"),
        "row": ("#F7FBFD", "#FFFFFF", "#C8D7E0", "#C0CFD8"),
        "row_selected": ("#DDEFFC", "#E8F6FF", "#94BFDD", "#72B2DA"),
        "fire": ("#FFF0E3", "#FFF7EE", "#EBC4A4", "#DDB99A"),
        "ice": ("#E5F5FC", "#F2FCFF", "#A5CFDF", "#95C6DA"),
        "storm": ("#F2ECFC", "#FAF6FF", "#CEBFDF", "#BDACD5"),
    }
    disabled = ("#DFE7EC", "#DFE7EC", "#BBC9D2", "#B2C0C8")
    for name, palette in palettes.items():
        make_surface(f"surface_{name}", palette)
        make_surface(f"surface_{name}_pressed", palette, pressed=True)
        make_surface(f"surface_{name}_hover", (palette[1], palette[1], palette[2], palette[3]))
    make_surface("surface_disabled", disabled)
    make_surface("surface_panel", ("#F7FBFD", "#FFFFFF", "#D5E1E7", "#B9C9D1"), height=160, radius=20)
    make_surface("surface_hud", ("#F4FAFE", "#FFFFFF", "#B7CBD7", "#AFC2CD"))
    make_surface("surface_number", ("#218ED8", "#35A0E7", "#1763A8", "#196AA9"))


def build_icons():
    write_svg("fire", """
<path d="M68 9C76 30 105 43 105 75C105 99 87 117 63 117C38 117 19 99 19 75C19 55 34 42 44 28C42 44 47 52 54 57C68 44 72 27 68 9Z" fill="#FF9346" stroke="#C76C3D" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M68 9C72 27 68 44 54 57C47 52 42 44 44 28C34 42 19 55 19 75C19 93 28 106 42 112C35 97 37 83 49 72C69 54 79 40 68 9Z" fill="#FFB65B"/>
<path d="M95 55C106 74 101 100 80 111L63 117L62 104C82 91 93 70 95 55Z" fill="#E87538"/>
<path d="M65 60C69 70 83 78 83 93C83 108 71 117 58 113C45 110 37 102 39 91C40 82 49 75 54 68C51 80 53 86 58 89C65 80 68 71 65 60Z" fill="#FFF2BD"/>
""")
    write_svg("ice", """
<path d="M65 8L107 37L102 88L64 119L22 87L23 37Z" fill="#68D9EE" stroke="#438EA8" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M65 8L59 59L23 37Z" fill="#E6FAFF"/>
<path d="M65 8L107 37L59 59Z" fill="#BBF3FC"/>
<path d="M107 37L102 88L59 59Z" fill="#49B7D1"/>
<path d="M59 59L102 88L64 119Z" fill="#8EE5F4"/>
<path d="M59 59L64 119L22 87Z" fill="#319ABD"/>
<path d="M59 59L22 87L23 37Z" fill="#79DBEE"/>
""")
    write_svg("storm", """
<path d="M75 8L24 71H54L41 120L108 55H76L92 8Z" fill="#BB9AF2" stroke="#8666B8" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M75 8L24 71H54L41 120L73 63H48L87 8Z" fill="#F1E9FF"/>
<path d="M76 55H108L41 120L73 63Z" fill="#A184DA"/>
""")
    write_svg("heart", """
<path d="M64 115L20 77C4 63 7 36 25 25C42 15 57 24 64 38C72 24 87 15 103 25C122 37 124 61 107 78Z" fill="#F76168" stroke="#AD4A51" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M25 25C42 15 57 24 64 38L57 53C44 39 25 35 10 52C11 40 16 31 25 25Z" fill="#FF9691"/>
<path d="M116 46C126 66 98 89 64 115L40 94C66 92 91 70 98 42Z" fill="#D94455"/>
""")
    write_svg("star", """
<path d="M64 8L81 41L117 47L91 73L96 110L64 94L31 110L37 74L10 47L47 41Z" fill="#F3B84B" stroke="#A67C35" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M64 8V65L31 110L37 74L10 47L47 41Z" fill="#FFDC83"/>
<path d="M64 65L96 110L91 73L117 47Z" fill="#DA9B36"/>
""")
    speaker = f'<path d="M18 46H38L69 20V108L38 81H18Z" fill="#218ED8" stroke="{INK}" stroke-opacity=".45" stroke-width="2.5" stroke-linejoin="round"/><path d="M38 81H18V69H42L69 93V108Z" fill="#1763A8"/>'
    sound_paths = '<path d="M82 42C100 54 100 73 82 86M98 25C125 47 125 81 98 103" fill="none" stroke="#218ED8" stroke-width="8" stroke-linecap="round"/>'
    write_svg("sound", speaker + sound_paths)
    mute_path = '<path d="M86 48L112 81M112 48L86 81" fill="none" stroke="#657F90" stroke-width="8" stroke-linecap="round"/>'
    write_svg("mute", speaker + mute_path)
    pause = f'<rect x="30" y="19" width="24" height="90" rx="6" fill="#218ED8" stroke="{INK}" stroke-opacity=".4" stroke-width="2.5"/><rect x="74" y="19" width="24" height="90" rx="6" fill="#218ED8" stroke="{INK}" stroke-opacity=".4" stroke-width="2.5"/><path d="M30 90H54V103Q54 109 48 109H36Q30 109 30 103ZM74 90H98V103Q98 109 92 109H80Q74 109 74 103Z" fill="#1763A8"/>'
    write_svg("pause", pause)
    write_svg("emblem", pause)
    write_svg("back", f'<path d="M71 18L26 64L71 109L84 96L60 74H111V54H60L84 31Z" fill="#218ED8" stroke="{INK}" stroke-opacity=".4" stroke-width="2.5" stroke-linejoin="round"/>')
    write_svg("flourish", """
<path d="M160 16H213M267 16H320" fill="none" stroke="#FFFFFF" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/>
<path d="M240 8L248 16L240 24L232 16Z" fill="#84D2FF"/>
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
