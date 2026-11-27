# 回响遗迹 · 绘本界面

界面使用纸色面板、翡翠主动作、琥珀旋钮与青灰文字，与森林、主角和怪物的 SVG 画稿保持一致。生产图形由 [paint_ui.py](source/storybook/paint_ui.py) 手工设计路径，来源为 `code-drawn, no image model`；可编辑 SVG 位于 [storybook/ui](source/storybook/ui/)，运行副本位于 [assets/ui](../assets/ui/)。

## 色板与控件

| 用途 | 正面／暗面／边线 |
| --- | --- |
| 主动作 | `#6b9276`／`#496e5b`／`#354f49` |
| 面板 | `#f2e9d1`／`#bec7aa`／`#758f79` |
| HUD | `#f0e7cd`／`#cbd0ae`／`#789077` |
| 火焰 | `#e1b281`／`#c28d65`／`#977353` |
| 冰冻 | `#b7d6cd`／`#80b1b3`／`#678f95` |
| 雷电 | `#d1c4dc`／`#ad97bd`／`#8b7399` |
| 正文／副文案／浅字 | `#354f49`／`#748374`／`#fff4d7` |

`surface_*.svg` 使用 256×128 作者画布，以 `StyleBoxTexture` 九宫格展示。普通控件边距 18 像素，模态面板 24 像素；按下状态改变正面位置，原生文字与内嵌图形同步下沉 3 设计像素，点击矩形保持固定。键盘焦点使用浅绿外环。

火、冰、雷图标直接复用这轮元素 SVG 的路径，与战斗 PNG 图案同源。红心、星、声音、静音、暂停、返回、标题装饰和旋钮使用相同曲线与色阶。模态面板上移并淡入，遮罩压暗场景 52%。

## 画面与输入

[GameUI](../scripts/game_ui.gd) 为 `CanvasLayer`，逻辑画面 480×800。战场输入控件位于 (0,90)，尺寸 480×630；鼠标与原生触摸事件转换为设计坐标后交给主控。右上声音与暂停按钮均为 48×48，底部元素按钮为 142×58，元素图形显示为 46×46。

首页和战斗均去除游戏名称及关卡名称；战斗仅保留生命、发数、剩余敌人数、连击与元素按钮，不常驻显示关卡标题和规则说明。首次开始显示规则面板，确认后进入战斗；重试与下一关在本次运行中不重复规则。蓄力时顶部 (195,20) 显示 150×48 力度条，松手或离开战斗后隐藏。

声音设置分别提供背景音乐和游戏声音滑杆，范围 0..1、步长 0.01，拖动即时更新百分比与音量并保存。首页、战斗和暂停可打开设置，关闭返回原界面。两条音量均为零时显示静音图形。规则、音量、暂停、失败、通关与选关面板阻断战场输入。

失败页保留每局一次的试玩续命，续命后通关最多一星；结算和选关展示真实星级与历史成绩。100 关分五页，每页四列五行，共 20 个数字格；Boss 关显示小徽章，翻页和选择走主控状态。续命和元素规则由主控决定，UI 只呈现传入状态。

## 字体与公共接口

继续使用 `assets/fonts/NotoSansSC-Regular.ttf`、`NotoSansSC-Semibold.ttf` 与 `NotoSansSC-OFL.txt`。正文为 Regular，标题、数字与按钮为 Semibold；许可为 SIL Open Font License 1.1，官方来源为 [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc)。

UI 发出 `action_requested`、`level_selected`、`element_selected`、`field_input` 与 `audio_settings_changed`。主控负责界面模式、输入、音量与存档，`update_state` 只呈现状态；`set_aim_power` 只呈现力度。原创背景音乐和游戏 WAV 继续由 `GameAudio` 的独立 Music/SFX 总线播放。

## 重建与记录

先存在元素 SVG 母稿，再重建界面：

```sh
art/.venv/bin/python art/source/storybook/paint_effects.py
art/.venv/bin/python art/source/storybook/paint_ui.py
```

UI SVG 由 Godot 导入；场景、角色与战斗 PNG 由 `rasterize.py` 维护。字体由 `art/source/build_fonts.py` 从许可原稿单独重建，包含所有实际界面文字。源尺寸检查与本轮原生规则、音量、暂停及排版验证统一记录在 [VERIFICATION.md](../VERIFICATION.md)。
