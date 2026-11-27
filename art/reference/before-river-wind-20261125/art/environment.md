# 回响遗迹 · 2D 森林庭院

环境由手工设计的 SVG 曲线、色面、叶组与石痕构成，来源为 `code-drawn, no image model`。完整绘本背景与透明前景使用同一套森林、纸色和青灰轮廓，中心留给敌人、弹道与数字。

## 生产素材

| SVG／PNG | 作者画布 | 正式 PNG | 用途 |
| --- | --- | --- | --- |
| `arena` | 480×800 | 1440×2400 | 整幅森林庭院、远景、场地石框和入口 |
| `canopy` | 480×800 | 1440×2400 | 透明侧缘植被与前景叶层 |
| `sprig` | 48×64 | 144×192 | 六处可轻摆的草簇，锚点 (24,58) |
| `drifting_leaf` | 24×16 | 72×48 | 侧缘飘叶，锚点 (12,8) |

母稿与作者脚本位于 [storybook](source/storybook/)，正式 PNG 位于 [assets/illustration](../assets/illustration/)。[manifest.json](../assets/illustration/manifest.json) 记录源文件、运行路径、尺寸、栅格倍率及草簇位置。四张环境 PNG 按 3× 栅格化，运行时按 1/3 缩放并使用线性过滤。

## 场地对齐

逻辑画面为 480×800。反弹矩形为 x=36..444、y=156..624，边缘石框与该矩形对齐。远处森林与遗迹位于 y<156，前景叶层在反弹矩形内保持全透明。入口位于 x=190..290、y=624..729，沿庭院底边延伸到主角脚下；主角身体锚点为 (240,678)。

`arena.png` 覆盖整个画面，不带文字、按钮或假角色。疏落石痕、苔藓与弧形草地表达旧庭院，装饰不创建额外碰撞物；真实墙体仍由关卡矩形驱动。`canopy.png` 保留战场与控件的可读性。

## 2D 图层与动画

[ArenaView](../scripts/arena_view.gd) 创建 `IllustratedStage`，背景 z=-20、接触阴影 z=-6、石障碍 z=-4、角色 z=1、前景 z=6、草簇 z=7、瞄准与飘叶 z=8；战斗特效在 z=10，界面使用独立 `CanvasLayer`。

背景与前景为左上对齐的 `Sprite2D`。六处草簇使用小幅旋转，五片飘叶沿侧缘运动；角色脚下绘制半透明接触阴影，命中事件可触发整体震屏。场景受光与材质明暗已画入 SVG，背景画作本身保持静态。

环境时钟只随主控传入的表现 delta 前进。暂停、规则、音量等面板使 delta 为零，草簇、飘叶和角色动作冻结；界面过渡继续运行。

## 重建与记录

使用已安装 Pillow 与 resvg-py 的 Python，先重绘母稿，再统一栅格化：

```sh
art/.venv/bin/python art/source/storybook/paint_arena.py
art/.venv/bin/python art/source/storybook/rasterize.py
```

`rasterize.py` 会读取整套 20 张 SVG，因此其他作者母稿也须存在。源契约检查见 [storybook-source-qa.json](previews/storybook-source-qa.json)，运行验收、截图与性能以 [VERIFICATION.md](../VERIFICATION.md) 的实际记录为准。环境 PNG 文件大小不代表运行显存或手机帧率。
