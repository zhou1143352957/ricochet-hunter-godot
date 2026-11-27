# 《弹射猎人 · 回响遗迹》界面美术

界面与 `art/CARTOON_DIRECTION.md` 的低多边形 3D 休闲手游方向统一：蓝色主动作、浅白与浅蓝面板、有限明暗面和局部细轮廓。标题、结果数字和按钮使用 Noto Sans SC Semibold，正文使用同系列 Regular；与场景标签共用既有字体资源。

| 用途 | 主色 | 辅助色 |
| --- | --- | --- |
| 主按钮、选关数字、工具图标 | `#218ED8` | 浅厚度暗面 `#1763A8` |
| 面板与次操作 | `#F7FBFD` | 细边 `#B9C9D1`、浅投影 `#D5E1E7` |
| 正文、局部轮廓 | `#35454D` | 副文案 `#637985` |
| 火、冰、雷能力卡片 | `#FFF0E3`、`#E5F5FC`、`#F2ECFC` | 对应元素的浅色边与短阴影 |

火、冰、雷为透明背景的原创矢量图形，分别使用大火焰、切面冰晶和折线闪电；保留少量明暗面与浅色核心。在实际 46 像素图标区域内直接用形状辨认元素，去掉此前的圆形厚徽章和多圈边框。红心、金色星级与工具图标沿用相同的宽色面和细轮廓。暂停面板使用简洁蓝色暂停图形；首页叶片改为短线和小菱形分隔标记。

按钮与面板使用原创 `surface_*.svg` 九宫格皮肤，一层正面和一层浅厚度构成体积，移除长光条、渐变和多层深色底。标准控件圆角 14 像素，九宫格边距 16 像素；模态面板圆角 20 像素，边距 24 像素。普通、悬停、按下分别使用对应资源，禁用状态共用灰蓝皮肤。按下时正面、原生按钮文字与内嵌图形统一下沉 3 设计像素，点击矩形保持固定；键盘焦点保留浅蓝外环。

首页大标题为白色粗体、1 像素局部轮廓和 2 像素短阴影。顶部关卡和主按钮保留白色文字；横跨浅墙或砂路的关卡提示、首页副标题、操作说明与选关入口改用深灰填色和浅色细边。模态面板不透明，由独立遮罩将场景压暗 52%；正文保持深色。元素副文案和试玩续命说明保留已校准的位置，置于浅色正面内。

## 资源和来源

| 资源 | 用途 | 来源 |
| --- | --- | --- |
| `assets/ui/*.svg` | 元素图形、HUD 图标、按钮与面板皮肤 | 本项目原创矢量；可编辑源为 `art/source/build_ui_assets.py` |
| `assets/fonts/NotoSansSC-Regular.ttf` | 正文、场景标签、特效文字 | Google Fonts 的 Noto Sans SC 字体子集，字重 400 |
| `assets/fonts/NotoSansSC-Semibold.ttf` | 游戏标题、结果、数字、按钮和强调状态 | 同上，字重 600 |
| `assets/fonts/*-OFL.txt` | 字体分发许可 | SIL Open Font License 1.1，保留源许可证 |

官方字体源：

- [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc)

字体生成器收集全部 `scripts/*.gd` 生产脚本、关卡数据、场景状态、特效、错误消息和常用数字标点所需字符。字符清单位于 `assets/fonts/subset-characters.txt`。新增中文内容后应重新生成子集，避免缺字。当前 UI 只加载两份 Noto Sans SC 子集，不依赖系统字体。本轮没有新增运行文案，也没有重建字体。所有图标和控件直接编辑 SVG 源形状，未使用照片、图片生成服务或截图贴图。

## 交互与布局

基准为 480 × 800；战场输入控件位于 `(0, 145)`，尺寸 480 × 570，输入事件统一换算为设计坐标。顶部音量与暂停控件为 48 × 48，元素按钮为 142 × 58。进入战斗后标题和首页主操作退场，仅保留边缘生命、关卡状态和底部元素。暂停、失败、通关和选关面板独占输入，战场按下释放按钮键盘焦点。

失败页保留一次明确的免费试玩续命，已使用后移除入口，不模拟广告播放。选关页提供全部三关和历史最好成绩，较差成绩展示逻辑由主游戏状态层处理。

续命后的通关页显示本局最多 1 星；正常通关页显示真实星级与获得 3 星的条件。结算等待阶段按真实 `complete` / `failed` 状态显示“清场成功”或“再来一发”，并禁用暂停；瞄准与射击状态恢复暂停。错误页使用独立的 `error` 状态，停止战场输入，错误文字可滚动和复制，退出操作发出 `quit`。

公共接口如下；`update_state` 只呈现主游戏传入的状态，不切换界面模式。

```gdscript
signal action_requested(action: String)
signal level_selected(index: int)
signal element_selected(element: String)
signal field_input(event: InputEvent, point: Vector2)

func show_home(level: Dictionary) -> void
func show_playing() -> void
func show_error(message: String) -> void
func show_pause(level: Dictionary) -> void
func show_levels(levels: Array, selected: int, records: Dictionary) -> void
func show_complete(level: Dictionary, state: Dictionary, last: bool, stars: int) -> void
func show_failure(state: Dictionary) -> void
func update_state(level: Dictionary, state: Dictionary, muted: bool) -> void
```

`action_requested` 使用 `start`、`levels`、`mute`、`pause`、`resume`、`retry`、`home`、`continue`、`next` 和 `quit`。选关页左上角明确发出 `home` 返回首页；选择关卡发出从 0 开始的 `level_selected` 索引。战场鼠标和原生触摸的 `point` 已是 480 × 800 设计坐标，主游戏直接传给 `AimInput`。

## 重建与验证

默认命令只重建原创 SVG。需要重建字体时，将官方字体源文件放入工具缓存并保留文件名 `noto-sans-sc.ttf`、`sans-OFL.txt`，再显式传入 `--font-cache`。字体重建使用 Python 的 `fonttools`，实例化 400 / 600 字重、收集字符并保留版权信息。

```sh
python3 art/source/build_ui_assets.py
python3 art/source/build_ui_assets.py --font-cache /path/to/noto-cache
Godot --headless --path . --import
Godot --headless --path . --script art/source/check_ui.gd
Godot --path . --script art/source/check_ui.gd -- --capture
```

`art/.gdignore` 将 Blender 源文件、生成脚本和预览与生产资源导入分离；运行素材只从 `assets/` 导入。UI 验证脚本仍可通过上述显式命令执行。

本轮 UI 子任务已执行以下过程检查，均退出 0：

```sh
python3 art/source/build_ui_assets.py
python3 -m py_compile art/source/build_ui_assets.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/check_ui.gd
```

Godot 4.7.2 界面检查通过 256 项断言、0 失败，输出没有脚本或资源错误。检查覆盖 Viewport 鼠标与原生触摸路由、输入坐标、暂停和错误阻断、键盘焦点、所有模式、按钮与图形尺寸、一次续命、续命星级及运行文案字形。原有检查同时验证首页、顶部 HUD、元素、选关和结算的点击矩形；按下图形下沉、松开复位，仍只发出一次元素选择信号。检查脚本本轮没有改动。

`art/previews/ui-elements.png` 已从新版 SVG 更新，展示 128 像素和实际 46 像素的图形；`ui-components.png` 按九宫格边距预览实际控件尺寸、主操作状态、能力卡片、生命条与浅色面板。两个矢量预览均已实际查看；其文字排布是预览，原生排版以 Godot 480 × 800 为准。

以上无窗口检查使用引擎已有的导入缓存，证明新 GDScript 的交互契约仍然有效；新版 SVG 的最终原生视觉尚待模型、环境与 UI 停止写入后统一导入和截帧。本轮 UI 子任务没有执行 import、打开原生窗口或更新测试日志。最终验收需重新检查首页、三元素战斗、岩王及全部主要面板，查看副文案、遮挡与对比度，并以整场 `game-*.png` 和正常窗口试玩结果记录。
