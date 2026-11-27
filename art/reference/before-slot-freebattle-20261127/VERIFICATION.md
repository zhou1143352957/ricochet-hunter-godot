# 验证记录

验证日期：2026-11-26。环境为 macOS、Apple M4、Godot 4.7.2、GL Compatibility，设计坐标与主场景原生捕获均为 480×800。本轮修复发射技能主体为静图的问题，沿用已有 100 关、十章环境、碎石柱与水风动画。

## 交付范围

100 关按每十关一章切换森林、竹林、花坡、苔藓遗迹、秋林、峡谷、湿地、晶洞、雪林与古树圣域。各章拥有独立背景和透明前景，地貌、地表、远景和装饰随章节变化；章末有 Boss。实际战场为 `(22,96)..(458,644)`，比前版增加 25.13%。主角身体锚点为 `(240,684)`，脚点为 `(240,720.3)`，落在跨河木桥上。首页、战斗与结算不展示游戏标题或关卡名字，规则在首次开始时弹出。

正式画面仍采用 Godot 2D。素材由 SVG 曲线、色面和结构笔触绘制，来源为 `code-drawn, no image model`。运行包为 54 张静态插画、3 张技能动画图集和一张河流坐标数据图，共 58 张 PNG、6,162,916 字节；逐条核对清单路径及实际文件大小一致。三张图集共 662,621 字节。十张背景及十张前景按 2× 导出，角色、物件、技能和枝叶按 3×，坐标数据图为 1×；桥面和石柱部件保留实际绘制范围及作者原点。

背景与前景各复用一个 Sprite，只持有当前章地图纹理。独立物件采用容量为十的固定池，18 个风动节点按章选择可见种类；晶洞不显示植物风层。水流、桥面、风动和颜料材质在切关、重开和返回首页时复用。碰撞石柱由多列、多层的石帽、碎石和底座拼成，绘制范围对应真实墙体矩形。

火、冰、雷分别重绘十二帧飞行循环，以 18 fps 播放：火焰轮廓、亮焰和余烬变化；冰晶围绕飞行轴转动，切面明暗与霜尾变化；雷球轮廓、内部电流和放电分支变化。每帧源画布为 128×80、锚点为 (96,40)，3× 图集为 1536×720，基础显示为 96×60。每枚弹丸独立积累表现年龄，按 ID×5 帧错相；反弹更新真实速度方向而不重置年龄。旧静态尾巴已完整归档，运行层只从唯一 `manifest.flight_animations` 加载三张图集。蓄力、速度、伤害、碰撞和关卡规则未修改。

技能沿用 0.30 秒轨迹、命中反馈与粒子预算，飞行粒子从弹体后方生成并沿速度方向散开。水纹、植物、角色与特效由同一表现时钟推进；规则、暂停和声音面板使动画同步冻结，恢复后继续原相位。背景音乐和音效使用独立总线及音量滑杆。

## 自动验证

本次重新运行特效单测、固定位置主体捕获、真实主场景捕获和原生整场回归，退出状态均为 0。其余行保留前次完成的关卡、环境、输入和音频基线，本次未重复这些独立测试。完整命令见 [README](README.md#验证命令)，日志保留原始输出。

| 脚本 | 模式 | 通过检查数 | 日志 |
| --- | --- | ---: | --- |
| `tests/test_rules.gd` | Headless | 458 | [Rules](art/previews/campaign-rules-final.log) |
| `tests/test_input_progress.gd` | Headless | 153 | [Input / Progress](art/previews/campaign-input-final.log) |
| `tests/test_audio.gd` | Headless | 47 | [Audio](art/previews/campaign-audio-final.log) |
| `tests/test_audio_progress.gd` | Headless | 60 | [Audio Progress](art/previews/campaign-audio-progress-final.log) |
| `tests/test_effects.gd` | Headless，本次 | 204 | [Effects](art/previews/flight-animation-effects.log) |
| `art/source/check_flight_animation.gd` | Native，本次 | 354 | [Skill Body Animation](art/previews/flight-animation-native.log) |
| `tests/test_arena_material_lifecycle.gd` | Headless | 1,584 | [Arena](art/previews/campaign-arena-final.log) |
| `art/source/check_ui.gd` | Headless | 922 | [UI](art/previews/campaign-ui-headless.log) |
| `art/source/check_ui.gd -- --capture` | Native | 935 | [UI Native](art/previews/campaign-ui-native.log) |
| `tests/test_runtime.gd` | Headless | 665 | [Runtime Headless](art/previews/campaign-runtime-headless-final.log) |
| `tests/test_runtime.gd -- --capture` | Native，本次 | 682 | [Runtime Native](art/previews/flight-animation-runtime-native.log) |
| `art/source/check_campaign_visuals.gd` | Native，本次 | 2,089 | [Ten Chapters / Skills](art/previews/flight-animation-campaign-native.log) |
| `art/source/check_environment_motion.gd` | Native | 125 | [Water and Wind](art/previews/campaign-native-motion-final.log) |

`art/source/check_campaign.gd` 用真实 Viewport 指针位置派生发射角，并按生产规则和 1/120 秒步长回放全部 100 关，无续命；[回放日志](art/previews/campaign-replay.log)为 100/100，[路线记录](art/previews/campaign-solutions.json)为 `verified`。整场测试通过实际输入通关第 1、2、10、11、100 关，验证分页选关、章节切换、失败与一次续命、成绩和音量持久化；第 100 关以六发和三点生命完成。自动测试均使用隔离的 `user://qa/` 存档。

前次原生整场测试已将三处主题观察改为节点处理后的零秒 SceneTreeTimer，本次继续使用该观察时机。新主场景检查首次直接比较物理浮点数组和 Godot `Vector2` 绘制坐标，29 处差异均低于 0.00002 像素；改为同一 `Vector2` 坐标契约后完整复验通过，未修改生产位置、添加容差或重试。初次失败证据保存在 [Initial Capture](art/previews/flight-animation-campaign-native-initial.log)。最终十章 JSON 报告保存 2,087 项检查，控制台的 2,089 项包含两次报告写入检查。

本次 `rasterize.py` 退出 0，[栅格素材报告](art/previews/storybook-source-qa.json)为 `pass`，核对三图集的固定画布、锚点、透明边与相邻帧及循环接缝的主体像素变化。前次完成的 [十章源组合报告](art/previews/campaign-map-source-qa.json)继续保留：组合检查扫描每组植物 33 个摆角，并结合 Shader 最大位移；战场与完整人物区域最大遮挡 alpha 为 0，主角脚点在桥上，十章下游可见河面均超过 24,000 逻辑像素，最小为 24,057.75。本次未修改环境源稿或几何。

`/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import` 退出 0，见[正式导入日志](art/previews/flight-animation-import.log)。本次最终导入、特效、主体捕获、主场景捕获与整场回归日志均无 `ERROR` 或 `WARNING`。五个受影响 Python 作者／预览脚本 AST 检查通过，主场景捕获脚本的 GDScript 解析检查退出 0。

## 正式画面与动画证据

[十章联系图](art/previews/campaign-native-contact.png)由真实主场景的第 1、11、21、31、41、51、61、71、81、91 关截图组成。已目视核对地貌、河流、桥与脚点、敌人、石柱和 UI；[捕获记录](art/previews/campaign-native-visuals.json)证明各章背景、前景、物件、可见植物与对应配置一致，环境实例未重建。原始画面保存在 `art/previews/campaign-native/`。

三种技能通过实际按钮选择、按住蓄力至满值和松手发射，各捕获 16 帧生产弹体与拖尾，见 [火焰](art/previews/campaign-fire-native.gif)、[冰冻](art/previews/campaign-ice-native.gif)、[雷电](art/previews/campaign-storm-native.gif)。时长分别为 0.95、1.06、1.09 秒，是可重复播放的飞行片段；捕获分别观察到单枚弹体的 12、11、10 个不同主体帧及真实反弹。报告记录实际动画年龄、帧索引、图集、位置和速度方向，不能只靠位置变化判定动画。[打包记录](art/previews/campaign-native-preview.json)保存帧数、时间和文件信息。原生整场另保存 17 张正式画面，覆盖首页、规则、蓄力、暂停、声音、三元素、Boss、切章、通关、失败和选关。

[固定位置主体动画](art/previews/flight-animation-native.gif)使用生产 `CombatEffects` 的初始化、状态更新和弹体绘制；探针仅排除轨迹与粒子，固定坐标，不进行游戏模拟。每元素捕获十三张 96×60 原生帧，覆盖完整十二帧周期；所有帧内容不同，周期末回到相同首帧，暂停像素保持不变，恢复继续换帧，图集实例继续复用。[原始报告](art/previews/flight-animation-native/report.json)保存完整测量；GIF 将原生帧放大 2× 便于观察，循环时长 0.67 秒，不作为运行资源。

| 技能主体 | 相邻帧变化像素范围 | 暂停变化像素 |
| --- | ---: | ---: |
| 火焰 | 726–891 | 0 |
| 冰晶 | 620–739 | 0 |
| 雷电 | 858–998 | 0 |

[流水与风动预览](art/previews/river-wind-native.gif)由 96 帧真实游戏画面组成，480×800，7.86 秒；[原始记录](art/previews/river-wind-native-motion.json)保存时钟与像素测量，[预览记录](art/previews/river-wind-preview.json)保存打包信息。两类 GIF 使用同一组帧的固定 256 色色板，未添加抖色，不作为运行时资源。

| 区域 | 运动时变化像素 | 暂停时变化像素 | 恢复后变化像素 |
| --- | ---: | ---: | ---: |
| 左侧河面 | 1,148 | 0 | 1,032 |
| 右侧河面 | 1,778 | 0 | 1,661 |
| 左侧枝叶 | 422 | 0 | 371 |
| 右侧枝叶 | 297 | 0 | 262 |
| 左侧芦草 | 178 | 0 | 174 |
| 右侧芦草 | 206 | 0 | 189 |
| 桥板 | 0 | 0 | 0 |

## 正常窗口试玩

通过 [Play.command](Play.command)启动更新后的正常窗口，实际点击开始和规则确认。第一关在设计坐标 `(83,556)` 按住鼠标 1.1 秒后释放火焰，随即按 Esc 暂停，再按 Esc 恢复同一发攻击；观察到火焰主体、定向尾焰与火星随弹体飞行，桥板和人物脚点保持稳定。

随后通过暂停页重开，并用数字 2 选择冰技能。用户接着操作游戏切到了 Boss 场景，停止 UI 操作并保留用户当前试玩状态。正常窗口操作日志见 [Native Playtest](art/previews/flight-animation-playtest.log)；三种技能的完整真实按钮、蓄力、发射与反弹验证由上述主场景原生捕获完成。

## 性能采样与限制

[本次原始采样](art/previews/native-runtime.json)包含 6,465 个原生弹丸飞行期间样本，[汇总](art/previews/campaign-performance-summary.json)使用排序后的最近秩法计算 P95。整场回归耗时 130.68 秒；采样期间未并行运行其他测试或预览打包任务。

| 指标 | 中位数 | P95 | 最大值 |
| --- | ---: | ---: | ---: |
| process 帧间隔 | 16.667 ms | 16.667 ms | 54.560 ms |
| Draw calls | 103 | 131 | 329 |
| Primitives | 3,192 | 4,922 | 22,408 |

滚动 FPS 中位数为 60，样本范围 57–60。采样包含 PNG 捕获开销，process delta 不代表 GPU 耗时或输入延迟；手机帧率、显存与温升尚未真机测量。

本机 Blender MCP 已确认 Blender 5.3.0，可编辑森林和同一大树模型的四视图见 [Blender 制作说明](art/BLENDER_PRODUCTION_BRIEF.md)与[研究样本](art/source/blender-cartoon/README.md)。这些验证建模、材质、保存和渲染流程；树冠、地表和树皮仍需细化，尚未接入正式游戏，也未通过最终美术验收。当前交付为本机 Godot 2D 的 100 关试玩工程；抖音激励广告、平台适配和手机安装包尚未制作。
