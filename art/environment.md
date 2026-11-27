# 绘本战场与环境动画

环境素材由原创 SVG 曲线、色面和顺应物体结构的笔触绘制，来源为 `code-drawn, no image model`。正式表现使用 Godot 2D。地图母稿、河道数据与独立物件放在 [storybook](source/storybook/)，运行清单为 [manifest.json](../assets/illustration/manifest.json)。

## 战役与场景约定

战役共 100 关，每 10 关一个环境主题。主题顺序由 [levels.json](../assets/levels.json) 的 `theme` 决定；第 10、20 等章末关保留各自的 Boss 与障碍布局。切章更换背景与透明前景，应用对应水面、枝叶、桥面、石材色板，按主题选择风动植物并重新布置独立环境物件。

| 关卡 | 主题标识 |
| --- | --- |
| 1–10 | `forest` |
| 11–20 | `bamboo` |
| 21–30 | `meadow` |
| 31–40 | `ruins` |
| 41–50 | `autumn` |
| 51–60 | `canyon` |
| 61–70 | `marsh` |
| 71–80 | `cavern` |
| 81–90 | `snow` |
| 91–100 | `sanctuary` |

重绘约定：十张背景应各自形成完整地貌，远景、地面形状和地标共同区分主题。用河岸、林缘、地形转折组织战场，不能靠矩形石框圈出一块空地。场地中心使用宽缓明暗与适量材质笔触，保持敌人、血量、弹道和命中反馈清晰；装饰不得画成游戏里不存在的碰撞物。

逻辑视口为 480×800，真实反弹边界为 x=22..458、y=96..644；相较此前 36..444、156..624 的场地，面积增加约 25.13%。发射点为 (240,684)，主角身体锚点与发射点重合，固定脚点为 (240,720.3)。上方和左右边缘承担远景与近景，河道在场地之外流动，固定木桥连接庭院入口和下方小路。关卡碰撞由 [combat_tuning.gd](../scripts/combat_tuning.gd) 与规则数据计算，背景不另建碰撞。

## 素材与数据

| 素材 | 作者画布 | 栅格倍率 | 运行用途 |
| --- | --- | --- | --- |
| `arena_<theme>` | 480×800 | 2× | 当前章完整背景，960×1600 PNG |
| 各章 `foreground` | 480×800 | 2× | 当前章透明近景，960×1600 PNG；自然岸石、树根、苔藓等 |
| `river` | 480×800 | 3× | 独立透明水面 |
| `bridge` | 480×800 | 3×，按 alpha 裁剪 | 固定木桥、木纹与桥影 |
| `bough_left`／`bough_right` | 216×144 | 3× | 左右独立枝叶，支点 (12,126)／(204,126) |
| `reed_clump` | 64×112 | 3× | 芦草母稿，支点 (32,103) |
| `sprig` | 48×64 | 3× | 草簇母稿，支点 (24,58) |
| `stone_cluster` | 72×48 | 3× | 装饰碎石，支点 (36,43) |
| `flower_clump`／`fern`／`mushroom` | 64×64 | 3× | 花簇、蕨叶、蘑菇，支点 (32,60) |
| `crystal`／`lantern` | 64×80 | 3× | 晶簇、灯笼，支点 (32,76) |
| `drifting_leaf` | 24×16 | 3× | 侧缘飘叶，锚点 (12,8) |
| `water_flow` | 256×96 | 3× | 可重复采样的手绘反光笔触 |
| `river_coordinates` | 480×800 数据图 | 1× | 沿河距离和横向位置的 RGB 数据 |

独立物件有自己的 `Sprite2D`、支点、尺寸、旋转、层级和主题位置；数量与布置以 `environment_layers.json` 为准。`manifest.environment` 发布这些配置，`manifest.assets` 记录每份素材的作者画布、运行尺寸、倍率、alpha 边界和压缩字节数。当前插画包含 54 张静态插画、3 张技能动画图集与 1 张河流坐标数据图，共 58 张 PNG、6,162,916 字节；其中包括十张背景和十张透明前景。导出明细以清单及 [VERIFICATION.md](../VERIFICATION.md) 为准。

每章显式提供 `foreground`、`foreground_raster_scale: 2` 和 `foliage_kinds`。`foreground` 指向该章自己的透明画稿，地形与树根等形状随场景变化；`foliage_kinds` 列出该章需要显示的风动母稿种类。所有母稿尺寸、支点与位置由 `foliage_assets` 和 `foliage` 定义，切章只切换已建节点的可见性。没有左右树枝的主题不显示侧缘飘叶。

桥面和石柱部件只导出实际绘制范围，裁剪原点与边界保留在清单中。桥面按作者原点放置，河道与主角脚点因此仍能准确对齐。石柱为真实关卡墙体的表现，由 `cap`、`course`、`base` 多块小石料拼成；宽度分列，中段分层并交错翻转，绘画外沿对齐墙体矩形。`stone_cluster` 是装饰物件，不参与碰撞。

## 图层、复用与动画

[arena_view.gd](../scripts/arena_view.gd) 创建 `IllustratedStage`：背景 z=-20，流水 z=-19，桥面 z=-18，接触阴影 z=-6，石障碍 z=-4，角色 z=1，主角 z=3，章节透明前景 z=6，瞄准与飘叶 z=8；环境物件和风动枝叶使用各自配置的 `z_index`。战斗特效位于 z=10，界面位于独立 `CanvasLayer`。

场景只持有当前章背景和前景纹理，背景与透明前景各使用一个复用的 `Sprite2D`。河流、桥、风动节点、材质与环境物件池在初始化时创建，切关和重开复用；物件池容量取十章配置的最大数量，切章替换纹理与位置并隐藏多余节点。前景保留该章原画配色；章节水色、叶色、石色与木色由对应色板设置，不另建一套场景。

河道中心线有 261 个点。RG 通道编码 16 位沿河距离，B 通道编码河岸之间的横向位置；流水材质沿坐标推进手绘反光笔触，原始水面 alpha 保持固定岸线。木桥是独立静态层，流水不会把桥纹一起拖动。左右枝叶、芦草与草簇绕作者支点轻摆，再由根部固定的 Shader 增加局部弯曲与叶端轻颤；飘叶沿侧缘移动。

水流和风动 Shader 接收显式 `motion_time`，只随主控的表现 delta 前进。首页和战斗推进环境时钟；暂停、规则和音量面板将表现 delta 置零，水纹、植物、飘叶和角色动作同步冻结，返回后从原相位继续。震屏作用于共同的 `IllustratedStage`，河流、桥与角色保持相对位置。

## 重建与验收

先重绘环境母稿和流水笔触，再统一栅格化与导入：

```sh
art/.venv/bin/python art/source/storybook/paint_arena.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/check_environment_source.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
```

`check_environment_source.py` 合成十章环境源，结合各组枝叶的摆动范围与 Shader 位移验证角色和战场留白，同时检查主角脚点在桥上及下游可见水面；报告为 `art/previews/campaign-map-source-qa.json`。`rasterize.py` 读取完整插画清单，检查作者尺寸、允许的 SVG 节点、运行尺寸、背景全覆盖以及前景和流水的战场透明区域，再烘焙河流坐标图并输出 `art/previews/storybook-source-qa.json`。源 QA 只能证明素材契约与遮挡边界，地貌、材质和可读性仍须用正式游戏尺寸核对。

原生验收串行捕获十章画面、三技能飞行以及流水和风动：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_campaign_visuals.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

检查输出保存在 `art/previews/`。流水和风动检查分别比较水面、枝叶、芦草与固定桥板在运动、暂停及恢复后的像素变化；动态预览由真实捕获帧打包。已执行命令、结果、截图与性能统一记录在 [VERIFICATION.md](../VERIFICATION.md)，手机帧率与温升需要目标设备实测。
