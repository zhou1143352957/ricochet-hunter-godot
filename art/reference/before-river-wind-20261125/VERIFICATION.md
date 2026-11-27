# 验证记录

验证日期：2026-11-25。环境为 macOS、Apple M4、Godot 4.7.2、GL Compatibility，游戏设计与捕获尺寸为 480×800。

## 本轮实现

正式表现层已改为 Godot 原生 2D。整幅森林庭院、前景枝叶、旅人四姿态、芽灵、苔石守卫、森林岩王、木桶、石障碍和技能图案采用同一套原创 SVG 线稿与色板。场景、角色和特效共 20 张生产 PNG，合计 1,000,757 字节；界面另有 49 张 SVG。来源为 `code-drawn, no image model`。

背景、角色与特效按 3× 栅格化，石障碍按 1× 输出并保留九宫格端帽。所有作者母稿和脚本均保存在 [storybook](art/source/storybook/)，作者依赖安装在 `art/.venv`。本轮未调用出图模型或引入外部图片。

战场插画与真实反弹边界 `(36,156)..(444,624)` 对齐，前景在这一矩形内完全透明。主角四姿态共用 `(80,174)` 脚点；半拉、满拉和释放的弹弓叉点中点均为 `(80,108)`，皮筋回拉距离为 17／31／0 作者像素。怪物拥有呼吸、眨眼、独立元素染色、受击和退场；场景侧缘草簇与飘叶随表现时钟运动。

此前 3D 资源与表现代码保存在 [改造前副本](art/reference/before-storybook-2d-20261125/)，由 `art/.gdignore` 排除出运行扫描。静态审查确认规则、弹速、几何、输入、存档和音频模块与改造前副本一致；正式脚本与场景使用单一 2D 表现路径。

## 自动验证

以下检查在本轮均已实际执行，全部退出 0、零失败。最终角色修订与暂停图案冻结后，重新栅格化并复验特效、场景、Headless／Native 界面与整场流程。

| 脚本 | 模式 | 通过检查数 | 日志 |
| --- | --- | ---: | --- |
| `tests/test_rules.gd` | Headless | 262 | [Rules](art/previews/storybook-test_rules.log) |
| `tests/test_input_progress.gd` | Headless | 153 | [Input / Progress](art/previews/storybook-test_input_progress.log) |
| `tests/test_audio.gd` | Headless | 47 | [Audio](art/previews/storybook-test_audio.log) |
| `tests/test_audio_progress.gd` | Headless | 60 | [Audio Progress](art/previews/storybook-test_audio_progress.log) |
| `tests/test_effects.gd` | 最终 Headless | 21 | [Effects](art/previews/storybook-test_effects.log) |
| `tests/test_arena_material_lifecycle.gd` | 最终 Headless | 203 | [Illustrated Arena](art/previews/storybook-test_arena_material_lifecycle.log) |
| `art/source/check_ui.gd` | 最终 Headless | 306 | [UI](art/previews/storybook-ui.log) |
| `art/source/check_ui.gd -- --capture` | 最终 Native | 317 | [UI Native](art/previews/storybook-ui-native.log) |
| `tests/test_runtime.gd` | 最终 Headless | 119 | [Runtime Headless](art/previews/storybook-runtime-headless.log) |
| `tests/test_runtime.gd -- --capture` | 最终 Native | 133 | [Runtime Native](art/previews/storybook-runtime-native.log) |

`art/.venv/bin/python art/source/storybook/rasterize.py` 导出 20 张 PNG，并检查 Python AST、SVG XML、画布、透明边缘与前景遮挡；[源检查记录](art/previews/storybook-source-qa.json) 状态为 `pass`。49 张 UI SVG 的画布与生产副本逐项核对通过。

`/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import` 退出 0。[导入日志](art/previews/storybook-import.log)、本轮各项检查及正常试玩日志共 12 份，未出现 `ERROR`、`WARNING`、资源空引用或退出泄漏。完整运行命令见 [README](README.md#验证命令)。

场景检查覆盖真实碰撞坐标、角色锚点、独立材质、固定脚点、力度姿态、岩王心核、暂停、死亡、重开与切关。整场检查从 Viewport 输入经过主控、规则、音频、表现、界面与存档，覆盖鼠标和空格蓄力、三关通关、元素反应、飞行中暂停、两路音量、失败、一次续命、选关和返回首页；检查存档位于隔离的 `user://qa/`。

## 正常窗口键鼠试玩

通过 [Play.command](Play.command) 启动正常游戏窗口，并实际使用鼠标、方向键、数字键与空格操作，未修改战斗状态。三关均满生命、三星通关：

| 关卡 | 实际操作路线 | 发数 | 最高连击 | 剩余生命 | 星级 |
| --- | --- | ---: | ---: | ---: | ---: |
| 01 反弹清场 | 火焰；鼠标瞄准设计坐标 `(83,556)`，随后 `(368,274)` | 2 | 17 | 3 | 3 |
| 02 元素连锁 | 冰冻向右 4 次；雷电向左 7 次 | 2 | 32 | 3 | 3 |
| 03 岩王决战 | 冰冻依次向右 2 次、向右 16 次、向左 35 次；原角度改火焰 | 4 | 31 | 3 | 3 |

每发按住鼠标或空格 1.1 秒，松手后等待当前弹丸结束。第一关飞行中按 Esc 暂停，再从暂停页打开声音设置，关闭后返回暂停并恢复同一发攻击。整场检查复验暂停期间规则坐标、寿命和表现时钟冻结。

首次开始实际显示规则弹窗。正常窗口中将背景音乐从 55% 拖至 35%、游戏声音从 80% 拖至 60%，确认两者独立，再恢复原值 55%／80%；从暂停页再次打开设置时显示已恢复的值。试玩观察到火苗、冰晶、雷链、冰封、碎冰、融爆、伤害文字与敌人退场。

最后经选关页重新进入第一关，再返回首页。窗口已留在第一关首页，生命为 3、敌人为初始状态，供用户直接开始挑战。[正常窗口日志](art/previews/storybook-native-playtest.log) 无错误。

## 最终画面与性能样本

最终 Native 整场保存了 14 张正式场景截图，均为当前 2D 版本。首页、蓄力、瞄准、三元素、Boss、规则、声音、暂停、失败、通关和选关画面均已查看；合并预览见 [原生画面联系表](art/previews/storybook-native-contact-sheet.png)。

[原始渲染采样](art/previews/native-runtime.json) 标记为 `presentation: illustrated-2d`，包含 3,836 个弹丸飞行期间的样本。统计见 [本轮采样汇总](art/previews/storybook-performance-summary.json)，P95 使用排序后的最近秩法。

| 指标 | 中位数 | P95 | 最大值 |
| --- | ---: | ---: | ---: |
| process 帧间隔 | 16.666 ms | 16.667 ms | 20.629 ms |
| Draw calls | 75 | 101 | 252 |
| Primitives | 3,108 | 5,080 | 21,702 |

FPS 中位数为 60，样本范围为 29–60；一个滚动 FPS 样本低于 60，一个 process 帧间隔超过 16.667 ms。采样含 PNG 捕获开销，process delta 并非 GPU 耗时，也不表示输入延迟。手机帧率、显存与温升仍需真机测量。

## 交付范围

当前交付为可直接本机试玩的 Godot 原生三关 Demo，包含 2D 作者母稿、运行资源、原创音频、字体许可证和验证记录。100 关、抖音激励广告、平台适配与手机安装包尚未制作。
