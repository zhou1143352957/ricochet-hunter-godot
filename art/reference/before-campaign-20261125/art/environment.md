# 回响遗迹 · 2D 森林庭院

环境由手工设计的 SVG 曲线、色面、叶组与石痕构成，来源为 `code-drawn, no image model`。森林庭院、连续河道、木桥和独立枝叶使用同一套纸色、玉绿与青灰轮廓，中心留给敌人、弹道与数字。河岸明暗、桥板木纹、叶脉与远近树林按结构绘制。

## 生产素材

| SVG／PNG | 作者画布 | 正式 PNG | 用途 |
| --- | --- | --- | --- |
| `arena` | 480×800 | 1440×2400 | 整幅森林庭院、河岸、远景、场地石框和入口 |
| `canopy` | 480×800 | 1440×2400 | 固定侧缘树干与遮挡层 |
| `river` | 480×800 | 1440×2400 | 独立透明水面，固定河岸 alpha |
| `bridge` | 480×800 | 1175×392 | 按绘制范围裁剪的固定木桥与桥影 |
| `bough_left`／`bough_right` | 216×144 | 648×432 | 左右树枝叶群，支点分别为 (12,126)／(204,126) |
| `crown_far` | 480×156 | 1440×468 | 远处树冠，支点 (240,144) |
| `reed_clump` | 64×112 | 192×336 | 12 组芦草使用的母稿，支点 (32,103) |
| `sprig` | 48×64 | 144×192 | 4 组草簇使用的母稿，支点 (24,58) |
| `drifting_leaf` | 24×16 | 72×48 | 侧缘飘叶，锚点 (12,8) |
| `water_flow` | 256×96 | 768×288 | 可重复采样的手绘反光与水纹笔触 |
| `river_coordinates` | 480×800 数据图 | 480×800 | 沿河距离与横向位置的 1× RGB 数据 |

母稿与作者脚本位于 [storybook](source/storybook/)，正式 PNG 位于 [assets/illustration](../assets/illustration/)。完整运行包包含 27 张插画 PNG 与一张河流坐标 PNG，共 28 张、1,381,664 字节。[manifest.json](../assets/illustration/manifest.json) 记录源文件、运行路径、作者画布、运行尺寸、栅格倍率和裁剪前后的 alpha 边界；`environment` 记录河道中心线、桥面、叶群母稿与位置。环境插画按 3× 栅格化，运行时按作者尺寸显示并使用线性过滤；坐标图保留 1×。

## 场地对齐

逻辑画面为 480×800。反弹矩形为 x=36..444、y=156..624，边缘石框与该矩形对齐。远处森林与遗迹位于 y<156；水面、固定树干与摆动枝叶保持战场可读性。河道从左侧林缘进入，转弯后横穿庭院前方，木桥从庭院底边跨水连接下方小路；主角身体锚点为 (240,678)，固定脚点落在桥面。

河道中心线包含 261 个点，总长约 1175.18 作者像素。桥的 480×800 作者母稿只导出实际绘制范围，正式 PNG 为 1175×392，左上原点为作者坐标约 (47.667,623.333)；运行时读取这一原点，裁剪后仍与河岸和人物对齐。

`arena.png` 覆盖整个画面，不带文字、按钮或假角色。疏落石痕、苔藓与弧形草地表达旧庭院，装饰不创建额外碰撞物；真实墙体仍由关卡矩形驱动。源动画遮挡检查对每组叶群扫描 33 个摆角，并结合 Shader 最大位移检查战场与完整人物区域；记录见 [river-forest-source-qa.json](previews/river-forest-source-qa.json)。

## 2D 图层与动画

[ArenaView](../scripts/arena_view.gd) 创建 `IllustratedStage`，背景 z=-20、河流 z=-19、固定木桥 z=-18、远处树冠 z=-14、接触阴影 z=-6、石障碍 z=-4、角色 z=1、固定侧缘与左右枝叶 z=6、芦草和草簇 z=7、瞄准与飘叶 z=8；战斗特效在 z=10，界面使用独立 `CanvasLayer`。

背景、河流和固定侧缘为左上对齐的 `Sprite2D`。河流材质读取坐标图：RG 编码 16 位沿河距离，B 编码河岸之间的横向位置；手绘反光笔触按约 18 作者像素／秒沿河流动，原始水面 alpha 固定河岸。木桥使用独立静态图层。19 组风动层由左右枝叶、远冠、12 组芦草和 4 组草簇组成，各自绕作者支点旋转，同时用 Shader 进行根部固定的局部弯曲与轻颤；五片飘叶沿侧缘运动。

河流、桥面与全部叶群只在场景初始化时创建，切关和重开继续复用。角色脚下绘制半透明接触阴影，命中事件可触发同一 `IllustratedStage` 的整体震屏，河流与桥面保持相对位置。

环境时钟只随主控传入的表现 delta 前进。水流与叶群 Shader 均接收显式 `motion_time`。主控在首页与战斗状态推进时钟；暂停、规则、音量等面板使 delta 为零，水纹、枝叶、飘叶和角色动作同步冻结，返回后从原相位继续；界面过渡保持响应。

## 重建与记录

使用已安装 Pillow 与 resvg-py 的 Python，先重绘母稿，再统一栅格化：

```sh
art/.venv/bin/python art/source/storybook/paint_arena.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/rasterize.py
```

`rasterize.py` 会读取整套 27 张 SVG，因此其他作者母稿也须存在；随后依据河道中心线烘焙坐标 PNG。源契约检查见 [storybook-source-qa.json](previews/storybook-source-qa.json)。

导入后进行原生动画捕获，再打包动态预览：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

原生检查单独比较两侧水面、左右树叶、芦草与桥板在运动、暂停和恢复后的像素变化，保存 96 帧生产画面与 `river-wind-native-motion.json`。通过后，打包脚本使用固定色板与捕获时间生成 `river-wind-native.gif`。运行验收、截图与性能以 [VERIFICATION.md](../VERIFICATION.md) 的实际记录为准。环境 PNG 文件大小不代表运行显存或手机帧率。
