# 《弹射猎人 · 回响遗迹》界面美术

界面与 `art/CARTOON_DIRECTION.md` 的原创森林回响遗迹方向统一：暖橙主动作、青灰局部轮廓、温润浅色能力卡片，以及手工绘制的元素与工具图形。参考图只用于理解立体感和清晰度，界面内容由本项目独立设计。标题、结果数字和按钮使用 Noto Sans SC Semibold，正文使用同系列 Regular；与场景标签共用既有字体资源。

| 用途 | 主色 | 辅助色 |
| --- | --- | --- |
| 主动作 | `#E89A4E` | 暖亮面 `#F8C482`、浅厚度暗面 `#B65F3C` |
| 面板与次操作 | `#F2F2E3`、`#F0F1E2` | 青灰收边与灰绿投影 |
| 正文、局部轮廓 | `#304B54` | 副文案 `#526D70`、米白亮边 `#F7F4E5` |
| 火、冰、雷图形 | `#F59B56`、`#7DCEDD`、`#A99BDD` | 橙金、浅冰青与米白亮核 |
| 选关数字、暂停与返回图形 | 青灰 `#578B8C`、`#668C94` | 苔青亮面与冷暗面 |

火、冰、雷为透明背景的原创矢量插画。火焰用不对称的上扬火舌、暖暗面和两层浅亮核心表现流动；冰图形用三块不对称晶簇、长内面与亮核表现冻结；雷电用软化的折点、淡紫主面、米白内核和两处短放电点呼应连锁。形状在实际 46 像素区域内成立，保留清楚的青灰轮廓，不使用圆形厚徽章或多圈边框。

红心采用暖红受光和有限暗面；奖励星的内面呼应遗迹晶状核心。音量图形使用温暖木铜色的声筒与两道声波，暂停与返回图形使用与守卫石甲一致的青灰倒角。首页纹饰仅保留两片叶与一颗暖金弹丸，说明森林探索和弹射主题。各图形以手工路径和宽色面绘制，细节顺着体积和用途组织，不堆随机点、划痕或外部截图贴片。

按钮与面板使用原创 `surface_*.svg` 九宫格皮肤。一层正面和一层浅厚度构成体积，正面以平滑宽色带、短角部受光和有限暗面表达涂色收边；主动作是暖橙，浅面板与能力卡片为灰绿、米白和对应元素的轻色差。没有长条透明高光、多层厚底或厚黑描边。标准控件圆角 16 像素、九宫格边距 18 像素；模态面板圆角 20 像素、边距 24 像素。普通、悬停、按下使用对应资源，禁用状态共用灰绿皮肤。按下时正面、原生按钮文字与内嵌图形统一下沉 3 设计像素，点击矩形保持固定；键盘焦点保留淡苔绿外环。

首页大标题与顶部关卡为米白粗体、1 像素局部轮廓；大标题保留 2 像素短阴影。暖橙主动作改用深青灰文字与浅色细边，避免浅暖色面上的白字发虚。关卡提示、首页副标题、操作说明与选关入口保留已有的深色填充和浅色细边修复，不能随场景重画退回低对比白字。模态面板不透明，由独立遮罩将场景压暗 52%。元素副文案仍位于 `(56, 25)` 的 82 × 15 区域，续命说明仍位于 `(14, 31)` 的 314 × 16 区域，均保持在按钮正面内。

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

本轮手绘 UI 子任务已执行以下过程检查，均退出 0：

```sh
python3 art/source/build_ui_assets.py
python3 -m py_compile art/source/build_ui_assets.py
```

另用 Python XML 解析器读取全部 39 份 SVG，全部成功。对照 `art/reference/before-hand-painted/scripts/game_ui.gd` 审查差异，修改涉及美术色值、文字样式、九宫格与焦点参数；公共方法、信号、动作名、点击矩形和按压逻辑保持。顶部关卡提示改为 12 像素半粗浅字与青灰细边，改善跨越林地和石框时的辨识度。字体资源与 `art/source/check_ui.gd` 本轮没有改动。

`art/previews/ui-elements.png` 已从新版 SVG 更新，展示 128 像素与实际 46 像素图形；`ui-components.png` 按 18 / 24 像素九宫格边距展示实际控件尺寸、主操作状态、能力卡片、生命条和浅色面板。两个矢量预览均已实际查看。预览中的文字排布用于素材联系图，原生排版以 Godot 480 × 800 为准。

整合后已统一导入本轮素材，并实际运行界面检查：Headless 256 项、Native 捕获 264 项，全部零失败、退出 0。原生整场检查为 83 项零失败；新版 `ui-*.png` 与 `game-*.png` 已重新捕获并查看，覆盖首页、三元素战斗、岩王、暂停、失败、结算与选关。说明文字位于按钮光面内，关卡提示和元素图标在 480 × 800 画面中可辨认。正常窗口试玩和完整日志见 `VERIFICATION.md`。
