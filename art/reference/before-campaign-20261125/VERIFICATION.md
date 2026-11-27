# 验证记录

验证日期：2026-11-25。环境为 macOS、Apple M4、Godot 4.7.2、GL Compatibility，游戏与原生捕获尺寸为 480×800。本记录对应本轮河流与枝叶更新。

## 本轮实现

河流从左侧林缘延伸至庭院前方，木桥跨水连接场地与下方小路。河岸明暗、桥板木纹、树干和叶脉已重新绘制。水面、固定木桥、左右枝叶与远冠拆成独立图层；19 组枝叶、芦草和草簇使用各自支点、风动材质和相位。

流水反光按河道中心线推进，水面 alpha 固定岸线；桥面保持静态。水流、叶群、角色与战斗特效使用主控的表现时钟，暂停、规则和音量面板使动画同步冻结，恢复后从原相位继续。环境节点和材质在切关、重开及返回首页时复用。

运行包为 27 张原创插画 PNG 加一张河流 RGB 坐标图，共 28 张、1,381,664 字节，来源为 `code-drawn, no image model`。插画按 3× 栅格化；石障碍和坐标图保留 1×。桥面从全幅作者母稿裁剪为 1175×392，清单保留作者原点和裁剪前后边界。作者依赖使用 `art/.venv`。

## 自动验证

以下检查均在本轮实际执行，最终全部退出 0、零失败。规则、输入、音频和存档的独立模块沿用现有实现；本轮通过完整游戏链路复验。

| 脚本 | 模式 | 通过检查数 | 日志 |
| --- | --- | ---: | --- |
| `tests/test_arena_material_lifecycle.gd` | Headless | 418 | [Arena](art/previews/river-wind-arena.log) |
| `tests/test_effects.gd` | Headless | 21 | [Effects](art/previews/river-wind-effects.log) |
| `art/source/check_ui.gd` | Headless | 306 | [UI](art/previews/river-wind-ui.log) |
| `art/source/check_ui.gd -- --capture` | Native | 317 | [UI Native](art/previews/river-wind-ui-native.log) |
| `tests/test_runtime.gd` | Headless | 141 | [Runtime Headless](art/previews/river-wind-runtime-headless.log) |
| `tests/test_runtime.gd -- --capture` | Native | 155 | [Runtime Native](art/previews/river-wind-runtime-native.log) |
| `art/source/check_environment_motion.gd` | Native | 125 | [Water and Wind](art/previews/river-wind-motion.log) |

`art/.venv/bin/python art/source/storybook/rasterize.py` 实际导出 27 张插画和一张河流坐标图，同时检查 Python AST、SVG XML、画布、透明边界及河流／前景战场透明；[源契约记录](art/previews/storybook-source-qa.json) 为 `pass`。[环境组合检查](art/previews/river-forest-source-qa.json) 对每组枝叶扫描 33 个摆角并结合 Shader 最大位移，战场和完整人物区域均零侵入，脚点落在桥面；可见水面约 39,989 逻辑像素。

`/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import` 退出 0。[导入日志](art/previews/river-wind-import.log)、七项最终检查和[正常窗口日志](art/previews/river-wind-native-playtest.log)共九份，均无 `ERROR`、`WARNING` 或退出泄漏。完整命令见 [README](README.md#验证命令)。

场景检查覆盖真实河流、固定桥面、主要枝叶图层、作者支点、独立材质、零 delta 保持、恢复和节点复用。整场检查从 Viewport 输入经过规则、表现、界面、音频和存档，覆盖鼠标／空格蓄力、三关满生命三星通关、元素反应、飞行中暂停、独立音量、失败、续命、选关和返回首页；使用隔离的 `user://qa/` 存档。

## 原生动画证据

[动态预览](art/previews/river-wind-native.gif)由 96 帧实际 Godot 生产画面打包，尺寸 480×800，时长约 7.84 秒。帧使用同一 256 色色板，未添加抖色；原始 PNG 保存在 `art/previews/river-wind-frames/`。[捕获记录](art/previews/river-wind-native-motion.json)保存实际帧时钟及各区域像素测量，[预览记录](art/previews/river-wind-preview.json)保存帧数、时长与输出信息。

原生检查分别取桥两侧水面、左右主枝叶和两侧芦草，排除人物及界面的运动干扰。运动时六个区域均发生可见像素变化；暂停后七个区域全部为零变化；恢复后流水与叶群继续变化。桥板在运动、暂停和恢复阶段均为零变化。

## 正常窗口试玩

通过 [Play.command](Play.command)重启正常游戏，实际点击开始并确认规则。在第一关向设计坐标 `(83,556)` 按住鼠标 1.1 秒后释放火焰，飞行中按 Esc 暂停；从暂停页打开声音设置，检查音乐 55% 与音效 80%，完成后回到暂停，再恢复同一发攻击。

实际观察到水纹推进、左右树叶摆动、桥面与脚下接触点保持稳定。该发结束时为 17 连击、剩余一怪和三点生命。随后从暂停页返回首页，窗口保留第一关初始五个敌人和三点生命，可直接开始挑战。

## 画面与性能样本

Native 整场保存并查看了 14 张本轮正式画面，覆盖首页、蓄力、瞄准、三元素、岩王、规则、声音、暂停、失败、通关和选关；见 [原生画面联系表](art/previews/river-wind-native-contact-sheet.png)。

[原始渲染采样](art/previews/native-runtime.json)包含 3,835 个弹丸飞行期间样本，统计见 [采样汇总](art/previews/river-wind-performance-summary.json)，P95 使用排序后的最近秩法。

| 指标 | 中位数 | P95 | 最大值 |
| --- | ---: | ---: | ---: |
| process 帧间隔 | 16.666 ms | 16.667 ms | 37.441 ms |
| Draw calls | 95 | 120 | 272 |
| Primitives | 3,134 | 5,098 | 21,728 |

滚动 FPS 中位数为 60，样本范围 59–61。采样包含原生 PNG 捕获开销，process delta 不代表 GPU 耗时或输入延迟；手机帧率、显存与温升尚未真机测量。

当前交付为本机 Godot 原生三关 Demo。100 关、抖音激励广告、平台适配及手机安装包尚未制作。
