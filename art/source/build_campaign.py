"""Author the 100-stage woodland campaign and its physical layout contracts."""

import json
import math
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[2]
THEMES = [
    "forest", "bamboo", "meadow", "ruins", "autumn",
    "canyon", "marsh", "cavern", "snow", "sanctuary",
]
CHAPTER_NAMES = [
    "林间河谷", "竹影溪流", "繁花草甸", "苔痕遗迹", "枫叶山谷",
    "琥珀峡谷", "月光湿地", "晶石洞窟", "白雪森林", "古树圣域",
]
BOUNDS = {"left": 22, "right": 458, "top": 96, "danger_y": 644}

# Each encounter changes the aiming problem: split lanes, chain clusters,
# staggered cover, gates, siege rows, or a guarded boss.
PATTERNS = [
    {
        "name": "分流试射",
        "points": [(136, 354), (344, 354), (108, 234), (372, 234), (192, 168)],
        "walls": [(225, 258, 30, 150)],
    },
    {
        "name": "元素连锁",
        "points": [(158, 382), (282, 382), (112, 274), (356, 274), (174, 172), (296, 172)],
        "walls": [(24, 328, 28, 98), (428, 328, 28, 98)],
        "barrel": (232, 295),
    },
    {
        "name": "双翼夹击",
        "points": [(112, 402), (368, 402), (160, 282), (320, 282), (190, 158)],
        "walls": [(224, 274, 32, 110)],
    },
    {
        "name": "石门回响",
        "points": [(112, 438), (368, 438), (96, 286), (384, 286), (124, 184), (352, 184)],
        "walls": [(164, 324, 28, 84), (288, 324, 28, 84)],
        "barrel": (240, 254),
    },
    {
        "name": "交错石阵",
        "points": [(106, 438), (252, 444), (372, 382), (120, 282), (340, 254), (132, 166), (304, 154)],
        "walls": [(212, 300, 56, 28), (172, 384, 28, 68)],
    },
    {
        "name": "环阵余波",
        "points": [(186, 164), (140, 244), (340, 244), (102, 350), (378, 350), (172, 446), (308, 446)],
        "walls": [(219, 262, 42, 30)],
        "barrel": (240, 362),
    },
    {
        "name": "四路攻势",
        "points": [(88, 184), (212, 184), (268, 184), (392, 184), (88, 370), (212, 370), (268, 370), (392, 370)],
        "walls": [(128, 274, 44, 32), (308, 274, 44, 32)],
    },
    {
        "name": "九叶阵列",
        "points": [(112, 156), (240, 160), (368, 156), (110, 278), (240, 282), (370, 278), (114, 438), (240, 442), (366, 438)],
        "walls": [(174, 340, 26, 68), (280, 340, 26, 68)],
    },
    {
        "name": "斜角包围",
        "points": [(112, 156), (240, 168), (370, 154), (84, 280), (222, 290), (342, 294), (122, 418), (266, 430), (390, 406)],
        "walls": [(152, 338, 34, 24), (284, 220, 38, 30)],
    },
    {
        "name": "守护者决战",
        "points": [(110, 302), (370, 302), (156, 430), (324, 430)],
        "walls": [(52, 242, 24, 102), (404, 242, 24, 102)],
        "boss": (240, 180),
    },
]


def circle_rectangle_gap(point: tuple[float, float], wall: tuple[float, float, float, float]) -> float:
    x, y = point
    left, top, width, height = wall
    closest_x = min(max(x, left), left + width)
    closest_y = min(max(y, top), top + height)
    return math.hypot(x - closest_x, y - closest_y)


def is_clear(point: tuple[float, float], radius: int, enemies: list[dict], walls: list[tuple]) -> bool:
    x, y = point
    if not (BOUNDS["left"] + radius + 5 <= x <= BOUNDS["right"] - radius - 5):
        return False
    if not (BOUNDS["top"] + radius + 5 <= y <= BOUNDS["danger_y"] - radius - 65):
        return False
    if any(math.hypot(x - enemy["x"], y - enemy["y"]) < radius + enemy["radius"] + 8 for enemy in enemies):
        return False
    for wall in walls:
        if circle_rectangle_gap(point, wall) < radius + 8:
            return False
        horizontal_gap = max(wall[0] - x, x - wall[0] - wall[2], 0)
        if y - radius <= wall[1] + wall[3] and horizontal_gap < radius + 8:
            return False
    return True


def encounter(chapter: int, stage: int) -> dict:
    index = (chapter - 1) * 10 + stage
    pattern = PATTERNS[stage - 1]
    mirror = chapter % 2 == 0
    x_shift = ((chapter - 1) % 3 - 1) * 5
    y_shift = ((chapter - 1) % 4) * 4

    def transform(point: tuple[int, int]) -> tuple[int, int]:
        x, y = point
        return (480 - x if mirror else x) + x_shift, y + y_shift

    walls = []
    for left, top, width, height in pattern["walls"]:
        x = 480 - left - width if mirror else left
        # Side-attached stones use the actual field edge; inner cover shifts.
        if left in (24, 428):
            x = BOUNDS["left"] if x < 240 else BOUNDS["right"] - width
        else:
            x += x_shift
        walls.append((x, top + y_shift, width, height))

    enemies = []
    regular_hp = 4 + (chapter - 1) + stage // 3
    for serial, point in enumerate(pattern["points"]):
        kind = "golem" if (serial + stage + chapter) % 3 == 0 else "slime"
        radius = 24 if kind == "golem" else 22
        x, y = transform(point)
        assert is_clear((x, y), radius, enemies, walls), (index, serial, x, y)
        enemies.append({"id": f"l{index:03d}-{kind}-{serial}", "kind": kind,
                        "x": x, "y": y, "radius": radius,
                        "hp": regular_hp + (2 if kind == "golem" else 0)})

    if "barrel" in pattern:
        x, y = transform(pattern["barrel"])
        assert is_clear((x, y), 20, enemies, walls), (index, "barrel")
        enemies.append({"id": f"l{index:03d}-barrel", "kind": "barrel",
                        "x": x, "y": y, "radius": 20, "hp": 3 + (chapter - 1) // 4})

    if "boss" in pattern:
        x, y = transform(pattern["boss"])
        assert is_clear((x, y), 42, enemies, walls), (index, "boss")
        enemies.insert(0, {"id": f"l{index:03d}-boss", "kind": "boss",
                           "x": x, "y": y, "radius": 42, "hp": 38 + (chapter - 1) * 4})

    additions = min(2, (chapter - 1) // 3)
    reserve = [(70, 145), (410, 145), (240, 126), (74, 486), (406, 486), (240, 492)]
    for serial, point in enumerate(reserve):
        if additions == 0 or len(enemies) >= 10:
            break
        x, y = transform(point)
        if not is_clear((x, y), 21, enemies, walls):
            continue
        enemies.append({"id": f"l{index:03d}-flank-{serial}", "kind": "slime",
                        "x": x, "y": y, "radius": 21, "hp": regular_hp})
        additions -= 1

    return {
        "id": index, "chapter": chapter, "theme": THEMES[chapter - 1],
        "name": pattern["name"],
        "description": CHAPTER_NAMES[chapter - 1] + "中的第" + str(stage) + "场挑战。",
        "hint": "观察石堆两侧的反弹路线；冰封后衔接火焰或雷电。",
        "parShots": (6 + (chapter - 1) // 2) if stage == 10 else (3 + (chapter - 1) // 3 + stage // 4),
        "advance": 13 + (chapter - 1) + stage,
        "enemies": enemies,
        "walls": [{"id": f"l{index:03d}-stone-{serial}", "x": wall[0], "y": wall[1],
                   "width": wall[2], "height": wall[3]} for serial, wall in enumerate(walls)],
    }


def build() -> None:
    levels = [encounter(chapter, stage) for chapter in range(1, 11) for stage in range(1, 11)]
    assert len(levels) == 100
    for level in levels:
        for wall in level["walls"]:
            assert BOUNDS["left"] <= wall["x"] < wall["x"] + wall["width"] <= BOUNDS["right"]
            assert BOUNDS["top"] <= wall["y"] < wall["y"] + wall["height"] < BOUNDS["danger_y"] - 90
    output = PROJECT / "assets/levels.json"
    output.write_text(json.dumps(levels, ensure_ascii=False, indent=2) + "\n")
    profile = [{"id": level["id"], "theme": level["theme"],
                "monster_count": sum(enemy["kind"] != "barrel" for enemy in level["enemies"]),
                "total_hp": sum(enemy["hp"] for enemy in level["enemies"] if enemy["kind"] != "barrel"),
                "advance": level["advance"], "wall_count": len(level["walls"]),
                "par_shots": level["parShots"]} for level in levels]
    (PROJECT / "art/previews/campaign-layout-profile.json").write_text(
        json.dumps({"status": "authored", "bounds": BOUNDS, "themes": THEMES, "levels": profile}, indent=2) + "\n"
    )
    print("Authored 100 distinct encounters across 10 themed chapters.")


if __name__ == "__main__":
    build()
