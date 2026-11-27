# 回响遗迹 · 2D 色彩、状态与特效

明暗、轮廓、衣褶、木纹、叶脉与石痕由 SVG 路径手工绘制，来源为 `code-drawn, no image model`。正式画稿进入 `assets/illustration/*.png`，通过 Godot 2D 纹理显示；角色、环境与界面使用同一套青灰、森林绿、纸色和琥珀色。

## 纹理与角色状态

[manifest.json](../assets/illustration/manifest.json) 是正式纹理、画布、锚点与栅格倍率的唯一清单。完整素材包包含 27 张插画 PNG 和一张河流坐标 PNG，共 28 张、1,381,664 字节。背景和角色采用线性过滤，3× 插画按作者尺寸显示；石障碍保留 1× 九宫格端帽。桥面按 alpha 绘制范围裁剪，清单分别保留作者画布、运行尺寸和裁剪前后边界。插画的透明边缘用于叠加和退场，静态受光直接画入素材。

每个角色 `Sprite2D` 使用独立的 [sprite_state.gdshader](../assets/illustration/sprite_state.gdshader)，类型为 `canvas_item`、模式为 `unshaded`。Shader 采样 PNG 后叠加冰封、灼烧、命中闪亮与岩王核心色，最后乘角色 tint；PNG alpha 与 tint alpha 保留。角色状态互不串色，清场时释放对应表现节点。

状态参数为 `frozen`、`burning`、`hit_flash`、`core_charge`。冰封呈冰蓝，灼烧呈暖红，受击呈奶油亮色；核心局部按蓄力变金。角色姿态、眨眼、压缩与死亡由 [ArenaView](../scripts/arena_view.gd) 的 2D 变换驱动。

正式场景使用新的 2D 表现；历史模型、材质和特效位于 [retired_runtime](reference/before-storybook-2d-20261125/retired_runtime/)，不参与生产资源扫描或运行。

## 水面与风动材质

[river_flow.gdshader](../assets/illustration/river_flow.gdshader) 使用独立河流画稿、反光笔触和河道坐标图。`river_coordinates.png` 为 480×800 的 1× RGB 数据，RG 存储 16 位沿河距离，B 存储横向位置；坐标采样保持数据值。`water_flow.png` 为 768×288 的反光笔触，沿实际河道推进并叠加缓慢水纹变化。最终 alpha 始终来自静态 `river.png`，河岸轮廓保持固定。桥面使用独立静态纹理，在水面上方保留木纹与接触阴影。

[leaf_wind.gdshader](../assets/illustration/leaf_wind.gdshader) 使用 `source_size`、`root_uv` 和 `wind_phase`，从固定枝根向叶端增加弯曲与轻颤。左右枝叶、远处树冠、芦草和草簇共 19 组，分别拥有独立材质与相位；节点同时绕作者支点小幅摆动。水流与风动接收 [ArenaView](../scripts/arena_view.gd) 的显式 `motion_time`，暂停和模态面板使共享表现时钟停止，恢复后继续原相位。

环境材质、河流、桥面与叶群只在场景初始化时创建，切关或重开继续复用。环境尺寸、图层、支点与河道数据见 [environment.md](environment.md)。

## 元素画稿与绘制

| 正式图案 | 作者画布／PNG | 内容 |
| --- | --- | --- |
| `fx_fire` | 96×96／288×288 | 弯曲橙金火舌、奶油内核 |
| `fx_ice` | 96×96／288×288 | 不对称冰晶、明确亮暗切面 |
| `fx_storm` | 96×96／288×288 | 淡紫闪电、纸色亮核与短放电点 |
| `fx_spark` | 96×96／288×288 | 细长星芒和浅亮中心 |

母稿由 [paint_effects.py](source/storybook/paint_effects.py) 编写，PNG 由 `rasterize.py` 导出。火、冰、雷的 UI 图标使用同一 SVG 路径。

[CombatEffects](../scripts/combat_effects.gd) 为 `Node2D`，通过 `_draw()` 绘制 PNG 粒子、拖尾折线、双层雷链、扩张圆环、薄尘、冰封覆盖和弹丸光晕；伤害文字使用原 Noto 字体 Label。光晕是局部绘图，不创建实时光源。

固定上限为弹丸 8、stroke 40、文字 18、冰晶片 64；粒子池上限为 ember 96、crystal 80、spark 64、dust 48。拖尾保留 0.16 秒，粒子按生命周期消退。模态面板将表现 delta 设为零，角色、粒子、拖尾与文字时钟同步冻结，UI 过渡继续运行。

## 重建与验收

```sh
art/.venv/bin/python art/source/storybook/paint_effects.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/rasterize.py
```

原生环境动画检查与预览打包：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

源检查核对 SVG 尺寸、节点、PNG 倍率与透明覆盖；原生动画检查分别测量流水、叶群和固定桥板的像素变化及暂停保持。状态独立性、特效容量、暂停以及实际原生截图的执行结果统一见 [VERIFICATION.md](../VERIFICATION.md)。压缩 PNG 大小与绘制预算不代表已测得手机性能。
