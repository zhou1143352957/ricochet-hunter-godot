# 回弹猎人 · 夜市守营

横屏手绘 2.5D 自由混战试玩。拉动青铜命运机抽取打手与法术，在左侧自由召唤，打手主动寻敌、追击和交战；通过持续增援与范围技能守住营地，清除六波怪潮获胜。

双击 [Play.command](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/Play.command) 运行，或用 Godot 打开 [project.godot](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/project.godot) 后运行主场景。本机使用 Godot 4.7.2，启动脚本调用 `/Applications/Godot.app/Contents/MacOS/Godot`。

## 操作与抽取

- 点击开始，或在待开始画面按空格。开始后空格或拉杆按钮进行抽取。
- 每抽花费 4 筹码，三个转轴各给一张卡，至少包含一名打手。开局 8 筹码，每 4 秒收入 1 筹码，每击杀 6 只怪物奖励 1 筹码。
- 点击卡片再点击场地使用，也可直接拖入场地。打手召唤在左侧玉绿区域，法术对战场内指定圆形范围生效；召唤与施法只消耗卡片。
- 开奖卡下方的「收牌」按钮将卡收入六格手牌。数字键 1–6 选择对应手牌；手牌满时可直接使用转轴卡，或先使用、出售旧牌。
- 右键卡片出售，返还 1 筹码；右键场地取消选择。下次拉杆自动出售未取走的转轴卡，提示显示售回数量，并将售回收入计入本次费用。
- Esc 暂停或继续，暂停菜单支持重开；切出窗口自动暂停。右上声音按钮统一切换音乐与音效。

拉杆和出牌时战斗持续。友军可以反复抽取和召唤，存活单位参加后续波次；近战主动追击，远程在敌人贴近时后撤，营地附近出现威胁时友军回援。营地生命归零失败。

## 打手与法术

| 打手 | 作用 |
| --- | --- |
| 铜甲卫 | 高生命与护甲，持盾迎敌 |
| 红缨枪 | 快速追击，近身刺杀 |
| 火铳客 | 远程射击，弹丸最多回弹两次，不重复命中同一目标 |
| 狐符师 | 远程符咒，减速敌人 |
| 爆竹匠 | 向怪群投掷范围爆竹 |

| 法术 | 作用 |
| --- | --- |
| 霜封 | 范围冻结 2.3 秒，打断当前攻击 |
| 天雷 | 范围落雷，基础伤害 62 |
| 烈焰 | 范围爆炸，基础伤害 44，并产生击退 |
| 回春 | 范围治疗 45 点生命，可治疗营地 |
| 护符 | 友军获得 48 点护盾，持续 6 秒，重复施放不累加额度 |
| 逐邪 | 将范围内敌人立即向右推离营地 |

敌人包含面具杂兵、赤鬼快怪、重甲鬼、敌方符师、持盾鬼、爆破鬼与首领。后半程整批怪潮入场，战线随补兵、阵亡、冻结和击退移动。费用、演员数值、技能范围与波次只在 [combat_tuning.gd](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/scripts/combat_tuning.gd) 定义。

## 统一美术与动作

整体基准为 [开放混战主图](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/direction/slot-redesign-20261127/concepts/open-battle-v4.png)，命运机使用 [第二张老虎机](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/direction/slot-redesign-20261127/concepts/slot-machine-v1.png) 的青铜兽首、旧红漆木和暖纸卷。机器与纸卷卡框直接整理这张图的材质；新增角色、场景、界面和模型沿用 [STYLE_GUIDE.md](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/STYLE_GUIDE.md) 与现有母稿，接入前同时检查完整阵容、材质、比例、光照及实际战场尺寸。

广场、十二种角色母稿和六种法术图标通过已配置的 Image Studio 通道生成，实际返回模型为 `gpt-image-2.5-flare`。原始广场为 1672×941，角色原图为 1448×1086，法术原图为 3840×2160；请求尺寸与实际返回尺寸分别记录。该通道接收文本提示词，参考图经作者查看和整理，未作为图像输入附加到生成调用。提示词、原图与来源保存在 [generation.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/generation.json) 和 [provenance.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/provenance.json)。

运行广场为 1600×900，机器为 480×320。十二种角色均为 256×256 透明母稿，脚点统一为 `[128,232]`，显示高度由 [art.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/assets/nightmarket/art.json) 逐角色定义。五名友军与六种法术共用十一张卡面图。角色和图标经过色键透明整理及预乘 alpha 面积缩小，机器三个转轴窗口为真实透明。

Blender 作者场景将同一批母稿绑定到 UV 网格与骨骼，导出待机、跑动、攻击、受击和死亡动作。Godot 读取 [rigs.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/assets/nightmarket/rigs.json)，用 `Skeleton2D` 与 `Polygon2D` 变形，保留母稿身份、服装和材质。动作与战斗共用暂停时钟，重开清除演员和特效。作者场景为 [nightmarket-cast.blend](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/blender/nightmarket-cast.blend)。

音频是原创合成的青铜铃、木击、机械转轴音与 24 秒五声音阶循环，共九个 WAV；作者脚本为 [create_audio.py](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/create_audio.py)。中文使用 Noto Sans SC / Serif SC，完整源字体、许可证及根据实际文案生成的子集均随工程保留。

## 工程与验证

运行层使用 Godot 4.7.2 的 Mobile 渲染器与 macOS Metal，设计画布为 1600×900，窗口按 `canvas_items` 缩放。VSync 开启，渲染跟随本机 75 Hz 显示器，不设置额外帧率上限；战斗规则保持 60 Hz。单局状态与随机源由主场景独占；相同种子及命令可以重放相同结果，表现层读取规则状态与事件。

战场为 `Rect2(210,200,1340,460)`，召唤区为 `Rect2(250,230,520,390)`。移动按角色半径约束脚点，首领的最小脚点 y 为 243，入场脚点 y 不低于 248，为头部和武器留出顶栏空间。

- [main.gd](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/scripts/main.gd)：输入、局面、音频和表现整合。
- [combat_rules.gd](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/scripts/combat_rules.gd)：抽取、移动、攻击、技能、收入与胜负。
- [arena_view.gd](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/scripts/arena_view.gd)、[game_ui.gd](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/scripts/game_ui.gd)：场景、骨骼动作、特效和操作界面。
- `assets/nightmarket/`：当前图片、动作清单与音频；`art/source/nightmarket/`：生成记录、图像整理、Blender 与字体作者工具。
- `tests/`：规则测试及真实主场景输入、截图、六波战斗检查；`art/previews/nightmarket-native/`：运行截图与报告。

在项目目录运行：

```sh
python3 art/source/nightmarket/verify_assets.py
/Applications/Blender.app/Contents/MacOS/Blender --background art/source/nightmarket/blender/nightmarket-cast.blend --python-exit-code 1 --python art/source/nightmarket/verify_blender_rigs.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --editor --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_rules.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/nightmarket/check_fonts.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_runtime.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script tests/test_runtime.gd -- --capture --stress
```

最终规则 385 项、Headless 输入 77 项与原生六波 348 项检查均通过。本机第四波与第六波正常速度短时采样平均为 75 FPS，整局敌人峰值 40、友军峰值 35。实际结果、战场截图和采样范围见 [VERIFICATION.md](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/VERIFICATION.md)。素材检查只核对路径、尺寸、透明与锚点，不计算文件哈希。`art/.gdignore`、`output/.gdignore` 排除作者资料与验证产物的运行导入。

当前交付为本机 Godot 试玩工程。旧弹射版本保存在 `art/reference/before-slot-freebattle-20261127/`，已有用户存档未修改；本版战局在内存中运行。手机安装包、网页发布和商业化接口尚未制作。
