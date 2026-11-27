# 回响遗迹 · 2D 色彩、状态与特效

明暗、轮廓、衣褶、木纹、叶脉与石痕由 SVG 路径手工绘制，来源为 `code-drawn, no image model`。正式画稿进入 `assets/illustration/*.png`，通过 Godot 2D 纹理显示；角色、环境与界面使用同一套青灰、森林绿、纸色和琥珀色。

## 纹理与角色状态

[manifest.json](../assets/illustration/manifest.json) 是正式纹理、画布、锚点与栅格倍率的唯一清单。当前运行插画包包含 54 张静态插画、3 张动画图集与 1 张河流坐标图，共 58 张 PNG、6,162,916 字节，资源明细以此清单为准。十章背景与各自的透明前景采用 2× 画稿，其余插画采用 3×，以线性过滤按作者尺寸显示。章节前景保留独立绘制的色彩，不使用统一植被色覆盖岩岸或雪地。桥面及石材排按 alpha 绘制边界裁剪，清单分别保留作者画布、运行尺寸和裁剪前后边界。插画透明边缘用于叠加和退场，静态受光直接画入素材。

每个角色 `Sprite2D` 使用独立的 [sprite_state.gdshader](../assets/illustration/sprite_state.gdshader)，类型为 `canvas_item`、模式为 `unshaded`。Shader 采样 PNG 后叠加冰封、灼烧、命中闪亮与岩王核心色，最后乘角色 tint；PNG alpha 与 tint alpha 保留。角色状态互不串色，清场时释放对应表现节点。

状态参数为 `frozen`、`burning`、`hit_flash`、`core_charge`。冰封呈冰蓝，灼烧呈暖红，受击呈奶油亮色；核心局部按蓄力变金。角色姿态、眨眼、压缩与死亡由 [ArenaView](../scripts/arena_view.gd) 的 2D 变换驱动。

正式场景使用新的 2D 表现；历史模型、材质和特效位于 [retired_runtime](reference/before-storybook-2d-20261125/retired_runtime/)，不参与生产资源扫描或运行。

## 水面与风动材质

[river_flow.gdshader](../assets/illustration/river_flow.gdshader) 使用独立河流画稿、反光笔触和河道坐标图。`river_coordinates.png` 为 480×800 的 1× RGB 数据，RG 存储 16 位沿河距离，B 存储横向位置；坐标采样保持数据值。`water_flow.png` 为 768×288 的反光笔触，沿实际河道推进并叠加缓慢水纹变化。最终 alpha 始终来自静态 `river.png`，河岸轮廓保持固定。桥面使用独立静态纹理，在水面上方保留木纹与接触阴影。水、植被、石材和桥分别接收章节目标色，同时保留源画稿明暗及 alpha；`paint_tint.gdshader` 只用于静态颜色，不推进或变形。

[leaf_wind.gdshader](../assets/illustration/leaf_wind.gdshader) 使用 `source_size`、`root_uv` 和 `wind_phase`，从固定枝根向叶端增加弯曲与轻颤。左右枝叶、芦草和草簇分别拥有独立材质与相位；节点同时绕作者支点小幅摆动。每章通过 `foliage_kinds` 指定可见叶群，数量与位置由作者清单记录；有树枝的场景才显示飘落树叶。水流与风动接收 [ArenaView](../scripts/arena_view.gd) 的显式 `motion_time`，暂停和模态面板使共享表现时钟停止，恢复后继续原相位。

环境材质、河流、桥面、前景与叶群节点只在场景初始化时创建，切关或重开继续复用；背景和前景纹理随当前章节更新。环境尺寸、图层、支点与河道数据见 [environment.md](environment.md)。

## 元素画稿与绘制

| 正式图案 | 作者画布／PNG | 内容 |
| --- | --- | --- |
| `fx_fire` | 96×96／288×288 | 弯曲橙金火舌、奶油内核 |
| `fx_ice` | 96×96／288×288 | 不对称冰晶、明确亮暗切面 |
| `fx_storm` | 96×96／288×288 | 淡紫闪电、纸色亮核与短放电点 |
| `fx_spark` | 96×96／288×288 | 细长星芒和浅亮中心 |

静态元素母稿由 [paint_effects.py](source/storybook/paint_effects.py) 编写，PNG 由 `rasterize.py` 导出。火、冰、雷的 UI 图标使用同一 SVG 路径；火与冰画稿也用于粒子或状态碎片。此前三张静态尾巴已归档，正式飞行使用独立帧动画。

三种飞行图集分别为 `flight_fire.png`、`flight_ice.png`、`flight_storm.png`，每种 12 帧、18 fps。固定源画布为 128×80，锚点为 (96,40)；每帧按 3× 栅格化为 384×240，在四列三行的 1536×720 图集中保留透明边距。0.75 显示比例对应基础画布 96×60，所有帧共用锚点。帧稿由 `paint_flight_animation.py` 编写，作者规格为 `flight_animation.json`；`rasterize.py` 合成图集并发布唯一运行契约 `manifest.flight_animations`。三张图集的 PNG 文件字节分别为火 152,552、冰 173,167、雷 336,902，共 662,621 字节，明细以运行清单为准。

[CombatEffects](../scripts/combat_effects.gd) 为 `Node2D`，由真实速度角旋转图集帧，并按速度轻微调整沿飞行方向的拉伸。每枚弹丸的表现年龄随 delta 推进，帧选择为 `(floor(age×fps)+ID×5)%frame_count`；暂停冻结年龄与帧，反弹改变方向但不重置年龄。三张图集在初始化时加载，重开与切关继续复用。弹体与尾部须逐帧改变形状和明暗，不能仅靠整张静图位移或外围粒子表现动画。

命中与反弹显示 `fx_impact`。`_draw()` 同时绘制 PNG 粒子、拖尾折线、双层雷链、扩张圆环、薄尘与冰封碎片；伤害文字使用原 Noto 字体 Label，特效不创建实时光源。

固定上限为弹丸 8、stroke 40、文字 18、冰晶片 64；粒子池上限为 ember 96、crystal 80、spark 64、dust 48。每条拖尾最多 36 点、保留 0.30 秒，粒子按生命周期消退。模态面板将表现 delta 设为零，角色、弹体帧动画、粒子、拖尾与文字时钟同步冻结，UI 过渡继续运行。

## 重建与验收

```sh
art/.venv/bin/python art/source/storybook/paint_effects.py
art/.venv/bin/python art/source/storybook/paint_flight_animation.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_effects.gd
```

原生主体动画、主场景与环境检查串行执行：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_flight_animation.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_campaign_visuals.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

源检查核对 SVG 尺寸、节点、固定锚点、PNG 倍率、透明边距，以及相邻帧和循环接缝处的完整弹体与核心像素变化。`check_flight_animation.gd` 在固定位置原生绘制生产弹体，排除轨迹和粒子，检查十二帧独立输出、循环、暂停和恢复；报告为 `art/previews/flight-animation-native/report.json`。真实输入与主场景仍由 `check_campaign_visuals.gd` 验证。环境动画检查分别测量流水、叶群和固定桥板的像素变化及暂停保持。状态独立性、特效容量、暂停以及实际原生截图的执行结果统一见 [VERIFICATION.md](../VERIFICATION.md)。压缩 PNG 大小与绘制预算不代表已测得手机性能。
