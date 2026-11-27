# 《弹射猎人 · 回响遗迹》界面美术

界面采用森林冒险卡通语言：深蓝灰轮廓 `#25384E`、清爽的浅绿白面板、橙红主按钮，以及红、蓝、紫三个能力徽章。标题、结果数字和按钮统一使用粗体无衬线 Noto Sans SC Semibold，正文使用同系列 Regular；与场景的中文血量、元素和状态标签共用字体资源。

火、冰、雷徽章为原创透明矢量插画：圆形厚边、明确的上方光面与下沿阴影，中心以大火焰、冰晶和闪电占据主体。在实际 46 像素尺寸下仍以轮廓与明暗块辨认，不依靠细碎电弧或金线。红心、琥珀星级、音量、暂停、返回和暂停徽记沿用同一套深蓝轮廓与大块受光。首页仅保留一组宽叶与弹丸小装饰，弹框不再使用上下花纹。

按钮与面板使用原创 `surface_*.svg` 九宫格皮肤。光面、色面、厚底和深蓝外轮廓都在同一张矢量资源中；主按钮、次按钮、顶部图标、元素按钮和选关卡片各有明确配色。普通、悬停、按下使用独立面色与前面位置，禁用状态共用一张灰蓝皮肤。按下时前面、文字与内嵌图标下沉 3 设计像素，点击矩形保持固定；键盘焦点使用浅青外环。面板保持不透明，游戏背景由独立深蓝遮罩压暗。

## 资源和来源

| 资源 | 用途 | 来源 |
| --- | --- | --- |
| `assets/ui/*.svg` | 元素徽章、HUD 图标、按钮与面板皮肤 | 本项目原创矢量；可编辑源为 `art/source/build_ui_assets.py` |
| `assets/fonts/NotoSansSC-Regular.ttf` | 正文、场景标签、特效文字 | Google Fonts 的 Noto Sans SC 字体子集，字重 400 |
| `assets/fonts/NotoSansSC-Semibold.ttf` | 游戏标题、结果、数字、按钮和强调状态 | 同上，字重 600 |
| `assets/fonts/*-OFL.txt` | 字体分发许可 | SIL Open Font License 1.1，保留源许可证 |

官方字体源：

- [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc)

字体生成器收集全部 `scripts/*.gd` 生产脚本、关卡数据、场景状态、特效、错误消息和常用数字标点所需字符。字符清单位于 `assets/fonts/subset-characters.txt`。新增中文内容后应重新生成子集，避免缺字。当前 UI 只加载两份 Noto Sans SC 子集，不依赖系统字体。所有图标和控件直接编辑 SVG 源形状，未使用照片、图片生成服务或截图贴图。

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

本轮 Godot 4.7.2 无窗口检查通过 256 项断言，退出 0，输出没有脚本或资源错误。检查覆盖真实 Viewport 鼠标和原生触摸路由、输入坐标、暂停/错误阻断、声音按钮后的键盘焦点、所有状态、按钮和插画显示尺寸、一次续命、续命星级，以及全部当前运行文案的中文字形。新增检查验证：首页、顶部 HUD、元素、选关和结算按钮保持原始点击矩形；真实按下使徽章下沉，松开复位，仍只发出一次元素选择信号。

本轮已更新 `art/previews/ui-elements.png`，同时展示 128 像素和实际 46 像素的元素徽章；`ui-components.png` 展示按钮面色与图标，两个矢量预览均已实际查看。独立原生截帧命令会输出 `ui-home.png`、`ui-playing.png`、`ui-levels.png`、`ui-pause.png`、`ui-complete.png`、`ui-complete-continued.png`、`ui-failure.png` 和 `ui-error.png`。

模型、环境和统一材质已在整场原生运行中共同验收，最终截图为 `art/previews/game-*.png`。原生尺寸复核发现元素说明和续命限制落在按钮厚底上；两处文字已上移至光面内，保留原点击矩形和动作，并重新通过 256 项界面检查与 83 项整场检查。首页、三种元素、岩王、暂停、通关、失败和选关面板均已检查。
