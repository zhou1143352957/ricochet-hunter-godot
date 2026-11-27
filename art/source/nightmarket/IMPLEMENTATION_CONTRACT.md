# 开放混战实施契约

本轮已经获得用户开发授权。整体视觉以 `art/direction/slot-redesign-20261127/concepts/open-battle-v4.png` 为准，老虎机材质以 `slot-machine-v1.png` 为准。角色主动移动和厮杀，无固定路线或部署格。旧弹射运行文件已保存到作者归档。

## 文件归属

- 主 agent：`scripts/main.gd`、`scripts/combat_rules.gd`、`scripts/combat_tuning.gd`、`scripts/game_audio.gd`、`project.godot`、Blender 骨骼导出与最终整合。
- 美术 agent：`assets/nightmarket/` 的图片与美术清单、`art/source/nightmarket/` 的生图和图像整理脚本、`STYLE_GUIDE.md`；不修改运行脚本，不覆盖本契约和主 agent 的 Blender 脚本。
- 表现 agent：`scripts/arena_view.gd`、`scripts/game_ui.gd`；不修改规则或美术源文件。
- 测试 agent：`tests/`；测试真实规则与真实主场景输入，不修改生产代码。

## 设计坐标

```gdscript
const CANVAS_SIZE := Vector2(1600, 900)
const FIELD := Rect2(210, 200, 1340, 460)
const SUMMON_AREA := Rect2(250, 230, 520, 390)
const CAMP_POSITION := Vector2(185, 385)
const PULL_COST := 4
const MAX_WAVES := 6
```

这些值只在 `combat_tuning.gd` 中定义。表现和界面直接读取它。场地上边界为最高角色和血条留出顶部 HUD 空间：首领移动时按 43 像素半径限制，最小脚点为 y=243；真实波次从 y=248 或更低位置入场。底部操作区约在 y=685..900，老虎机兽首可略高于操作区；召唤和技能的合法落点以规则为准。

## 规则接口

```gdscript
static func create_run(seed_value: int = 1) -> Dictionary
static func start_run(state: Dictionary) -> Dictionary
static func step(state: Dictionary, delta: float) -> Dictionary
static func pull(state: Dictionary) -> Dictionary
static func use_card(state: Dictionary, source: String, index: int, point: Vector2) -> Dictionary
static func store_card(state: Dictionary, reel_index: int) -> Dictionary
static func sell_card(state: Dictionary, source: String, index: int) -> Dictionary
static func pause_run(state: Dictionary) -> Dictionary
static func resume_run(state: Dictionary) -> Dictionary
```

命令返回 `{state, events, ok, error}`；`step` 返回 `{state, events}`。单个 run 的可变状态由主场景独占；所有生成随机数都使用 run 内保存的种子状态。重放不读取全局随机源。

```gdscript
state = {
    "status": "ready", # ready, playing, paused, won, lost
    "time": 0.0,
    "camp_hp": 100.0,
    "camp_max_hp": 100.0,
    "chips": 8,
    "wave": 0,
    "kills": 0,
    "drawing": false,
    "draw_progress": 0.0,
    "reels": [{}, {}, {}],
    "hand": [{}, {}, {}, {}, {}, {}],
    "actors": [],
    "projectiles": [],
}
card = {"uid": 1, "kind": "guard", "category": "fighter"}
actor = {
    "id": 1, "side": "ally", "kind": "guard",
    "p": Vector2.ZERO, "v": Vector2.ZERO,
    "health": 100.0, "max_health": 100.0,
    "radius": 18.0, "facing": 1.0,
    "action": "idle", "action_age": 0.0,
    "hit_flash": 0.0, "shield": 0.0,
    "frozen_until": 0.0,
}
projectile = {"id": 1, "p": Vector2.ZERO, "v": Vector2.ZERO, "kind": "bullet", "side": "ally"}
```

角色种类：友方 `guard, spear, gunner, fox, bomber`；敌方 `raider, imp, brute, shaman, bulwark, sapper, boss`。技能卡：`ice, lightning, blast, heal, barrier, repel`。卡片名称和角色数值只在 Tuning 中定义。

事件使用 `kind`；常见事件为 `draw_started, draw_complete, summon, attack, hit, death, projectile_hit, spell, camp_hit, wave, victory, defeat, sale, stored`。战斗事件包含 `p`，命中包含 `target_id`，技能包含 `spell` 与 `radius`。表现只读事件，伤害与命中由规则负责。

## 主场景与 UI

```gdscript
# ArenaView
func setup() -> void
func present(state: Dictionary, selection: Dictionary, pointer: Vector2) -> void
func play_events(events: Array) -> void
func advance_visual(delta: float) -> void

# GameUI
signal action_requested(action: String)
signal card_selected(source: String, index: int)
signal card_dropped(source: String, index: int, point: Vector2)
signal card_stashed(reel_index: int)
signal card_sold(source: String, index: int)
signal field_input(event: InputEvent, point: Vector2)
func present(state: Dictionary, selection: Dictionary) -> void
func show_message(message: String) -> void
```

主场景 `_state` 为权威状态，`_selection` 保存 `{source, index}`，无选中为 `{}`。点击卡片可选中，再点击场地使用；也支持直接拖入场地。开奖卡可放入手牌，右键可出售。手牌满不会弹窗覆盖战场。空格拉杆，Esc 暂停，数字键 1..6 选手牌；菜单按钮不得传递场地操作。

## 美术清单

美术 agent 输出 `assets/nightmarket/art.json`，主 agent 的骨骼导出另输出 `assets/nightmarket/rigs.json`，两者职责不同。运行时必须实际读取图片和骨骼，无占位图或静默替代。

```json
{
  "background": {"path": "res://assets/nightmarket/plaza.png"},
  "machine": {
    "path": "res://assets/nightmarket/machine_frame.png",
    "size": [480, 320],
    "reels": [[96, 150, 71, 76], [179, 150, 71, 76], [262, 150, 71, 76]],
    "lever": [415, 133, 50, 144],
    "ledger": [104, 268, 218, 25]
  },
  "card_frame": {"path": "res://assets/nightmarket/card_frame.png"},
  "portraits": {"guard": "res://assets/nightmarket/portraits/guard.png"},
  "actors": {
    "guard": {"path": "res://assets/nightmarket/masters/guard.png", "size": [256, 256], "anchor": [128, 232], "display_height": 100}
  },
  "palette": {"ink": "231c29", "lacquer": "783427", "gold": "c49753", "paper": "f1dfb7", "jade": "7fc6a0"}
}
```

机器精确尺寸和转轴矩形由美术 agent 根据实际图片填写，运行 UI 读取此数据。角色母稿透明、脚点统一，`actors` 中包含全部十二种角色；五种友军和六种技能的 `portraits` 必须齐全。

Blender 导出的 `rigs.json` 每种角色提供 `bones`、`vertices`、`uvs`、`triangles`、`weights`、`clips`。`vertices` 为图片坐标减脚点，`uvs` 保持原图像素坐标；骨骼位置相对父骨骼，根骨骼相对脚点。`clips` 提供 idle/run/attack/hurt/death 的相对静止姿态角度关键帧，单位为弧度，`offset` 为骨骼整体像素位移。运行角色统一使用已接入的 `Skeleton2D + Polygon2D`，武器与身体使用连续焊接网格；不得加入图片缺失时的替代形状或旧素材。

## 验证

核心测试覆盖随机重放、开奖和筹码结算、卡片消耗、开放二维移动、攻击范围、死亡重选目标、技能、营地伤害与暂停。原生测试从主场景的 Viewport 输入抽牌、召唤、存牌、施法和重开；截图必须来自实际运行。最后检查密集怪潮下帧率、节点数量、透明边缘与角色动作。

全程禁止文件 hash、SHA、CRC 或类似文件校验处理。
