# 验证记录

验证日期：2026-11-26。环境为 macOS、Apple M4、Godot 4.7.2、GL Compatibility，设计坐标与原生捕获均为 480×800。本记录对应 100 关、十章环境、碎石柱、三技能与水风动画更新。

## 交付范围

100 关按每十关一章切换森林、竹林、花坡、苔藓遗迹、秋林、峡谷、湿地、晶洞、雪林与古树圣域。各章拥有独立背景和透明前景，地貌、地表、远景和装饰随章节变化；章末有 Boss。实际战场为 `(22,96)..(458,644)`，比前版增加 25.13%。主角身体锚点为 `(240,684)`，脚点为 `(240,720.3)`，落在跨河木桥上。首页、战斗与结算不展示游戏标题或关卡名字，规则在首次开始时弹出。

正式画面仍采用 Godot 2D。素材由 SVG 曲线、色面和结构笔触绘制，来源为 `code-drawn, no image model`。运行插画包为 57 张插画加一张河流坐标数据图，共 58 张 PNG、5,537,386 字节，清单记录与实际文件一致。十张背景及十张前景按 2× 导出，角色、物件、技能和枝叶按 3×，坐标数据图为 1×；桥面和石柱部件保留实际绘制范围及作者原点。

背景与前景各复用一个 Sprite，只持有当前章地图纹理。独立物件采用容量为十的固定池，18 个风动节点按章选择可见种类；晶洞不显示植物风层。水流、桥面、风动和颜料材质在切关、重开和返回首页时复用。碰撞石柱由多列、多层的石帽、碎石和底座拼成，绘制范围对应真实墙体矩形。

火、冰、雷分别具有蓄力、发射、弹体、0.30 秒拖尾、反弹和命中反馈，并使用对应粒子与数量预算。技能视觉跟随生产弹体和事件。水纹、植物、角色与特效由同一表现时钟推进；规则、暂停和声音面板使动画同步冻结，恢复后继续原相位。背景音乐和音效使用独立总线及音量滑杆。

## 自动验证

下表记录各脚本在本轮实际执行的最终通过结果，退出状态均为 0。完整命令见 [README](README.md#验证命令)，日志保留原始输出。

| 脚本 | 模式 | 通过检查数 | 日志 |
| --- | --- | ---: | --- |
| `tests/test_rules.gd` | Headless | 458 | [Rules](art/previews/campaign-rules-final.log) |
| `tests/test_input_progress.gd` | Headless | 153 | [Input / Progress](art/previews/campaign-input-final.log) |
| `tests/test_audio.gd` | Headless | 47 | [Audio](art/previews/campaign-audio-final.log) |
| `tests/test_audio_progress.gd` | Headless | 60 | [Audio Progress](art/previews/campaign-audio-progress-final.log) |
| `tests/test_effects.gd` | Headless | 32 | [Effects](art/previews/campaign-effects-final.log) |
| `tests/test_arena_material_lifecycle.gd` | Headless | 1,584 | [Arena](art/previews/campaign-arena-final.log) |
| `art/source/check_ui.gd` | Headless | 922 | [UI](art/previews/campaign-ui-headless.log) |
| `art/source/check_ui.gd -- --capture` | Native | 935 | [UI Native](art/previews/campaign-ui-native.log) |
| `tests/test_runtime.gd` | Headless | 665 | [Runtime Headless](art/previews/campaign-runtime-headless-final.log) |
| `tests/test_runtime.gd -- --capture` | Native | 682 | [Runtime Native](art/previews/campaign-runtime-native-final.log) |
| `art/source/check_campaign_visuals.gd` | Native | 1,141 | [Ten Chapters / Skills](art/previews/campaign-native-visuals-final.log) |
| `art/source/check_environment_motion.gd` | Native | 125 | [Water and Wind](art/previews/campaign-native-motion-final.log) |

`art/source/check_campaign.gd` 用真实 Viewport 指针位置派生发射角，并按生产规则和 1/120 秒步长回放全部 100 关，无续命；[回放日志](art/previews/campaign-replay.log)为 100/100，[路线记录](art/previews/campaign-solutions.json)为 `verified`。整场测试通过实际输入通关第 1、2、10、11、100 关，验证分页选关、章节切换、失败与一次续命、成绩和音量持久化；第 100 关以六发和三点生命完成。自动测试均使用隔离的 `user://qa/` 存档。

原生整场测试首次在截图后切章时提前读取了旧画面：`process_frame` 在节点 `_process` 前触发。三处主题观察已改为节点处理后的零秒 SceneTreeTimer，再以原生渲染完整复验通过；未改生产换章逻辑或添加重试。十章 JSON 报告保存 1,139 项内容检查，控制台的 1,141 项额外包含两次报告写入检查。

`art/.venv/bin/python art/source/storybook/check_environment_source.py` 与 `rasterize.py` 均退出 0。[十章源组合报告](art/previews/campaign-map-source-qa.json)和[栅格素材报告](art/previews/storybook-source-qa.json)均为 `pass`。组合检查扫描每组植物 33 个摆角，并结合 Shader 最大位移；战场与完整人物区域最大遮挡 alpha 为 0，主角脚点在桥上，十章下游可见河面均超过 24,000 逻辑像素，最小为 24,057.75。

`/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import` 退出 0，见[正式导入日志](art/previews/campaign-import-final.log)。最终导入、场景、原生动画与整场日志均无 `ERROR` 或 `WARNING`；正常窗口运行日志截至试玩结束亦无错误。三个 Python QA／预览脚本 AST 检查及受影响 GDScript 解析检查通过。

## 正式画面与动画证据

[十章联系图](art/previews/campaign-native-contact.png)由真实主场景的第 1、11、21、31、41、51、61、71、81、91 关截图组成。已目视核对地貌、河流、桥与脚点、敌人、石柱和 UI；[捕获记录](art/previews/campaign-native-visuals.json)证明各章背景、前景、物件、可见植物与对应配置一致，环境实例未重建。原始画面保存在 `art/previews/campaign-native/`。

三种技能通过实际按钮选择、按住蓄力至满值和松手发射，各捕获 16 帧生产弹体与拖尾，见 [火焰](art/previews/campaign-fire-native.gif)、[冰冻](art/previews/campaign-ice-native.gif)、[雷电](art/previews/campaign-storm-native.gif)。时长分别为 0.89、0.89、0.85 秒，是可重复播放的飞行片段，未宣称首尾无缝；[打包记录](art/previews/campaign-native-preview.json)保存帧数、时间和文件信息。原生整场另保存 17 张正式画面，覆盖首页、规则、蓄力、暂停、声音、三元素、Boss、切章、通关、失败和选关。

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

通过 [Play.command](Play.command)启动正常窗口，实际点击开始和规则确认。第一关在设计坐标 `(83,556)` 按住鼠标 1.1 秒后释放火焰，随即按 Esc 暂停；从暂停页打开声音设置，确认音乐 55% 与游戏声音 80%，点击完成回到暂停，再恢复同一发攻击。

实际看到火弹沿石柱反弹、留下定向火尾，水纹推进、树叶轻摆，桥板与人物脚点保持稳定。随后暂停并返回首页，窗口保留第一关初始五怪与三点生命，可直接试玩。运行日志见 [Native Playtest](art/previews/campaign-native-playtest-final.log)。

## 性能采样与限制

[原始采样](art/previews/native-runtime.json)包含 6,457 个原生弹丸飞行期间样本，[汇总](art/previews/campaign-performance-summary.json)使用排序后的最近秩法计算 P95。采样期间未并行运行其他测试或预览打包任务。

| 指标 | 中位数 | P95 | 最大值 |
| --- | ---: | ---: | ---: |
| process 帧间隔 | 16.666 ms | 16.667 ms | 49.271 ms |
| Draw calls | 122 | 148 | 357 |
| Primitives | 4,118 | 5,930 | 22,408 |

滚动 FPS 中位数为 60，样本范围 57–60。采样包含 PNG 捕获开销，process delta 不代表 GPU 耗时或输入延迟；手机帧率、显存与温升尚未真机测量。

本机 Blender MCP 已确认 Blender 5.3.0，可编辑森林和同一大树模型的四视图见 [Blender 制作说明](art/BLENDER_PRODUCTION_BRIEF.md)与[研究样本](art/source/blender-cartoon/README.md)。这些验证建模、材质、保存和渲染流程；树冠、地表和树皮仍需细化，尚未接入正式游戏，也未通过最终美术验收。当前交付为本机 Godot 2D 的 100 关试玩工程；抖音激励广告、平台适配和手机安装包尚未制作。
