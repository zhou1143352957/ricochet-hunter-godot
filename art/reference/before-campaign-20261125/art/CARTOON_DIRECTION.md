# 回响遗迹 · 森林绘本 2D 美术标准

正式表现层为 Godot 2D：全幅森林插画、透明前景、主角与怪物精灵、矢量界面和绘制特效。背景、人物、怪物及元素图案均由 SVG 路径手工设计，来源声明为 `code-drawn, no image model`。统一作者约定见 [ART_BRIEF.md](source/storybook/ART_BRIEF.md)，运行素材以 [manifest.json](../assets/illustration/manifest.json) 为准。

## 造型与色板

森林绘本采用流畅曲线、宽缓明暗、克制的材质笔触和明确表情。主角保留暖橘帽兜、青蓝外衣、披风、挎包与木弹弓；芽灵有叶耳与芽冠，苔石守卫有自然石痕，岩王有树冠与琥珀心核。木桶与桥板使用顺向木纹，河岸通过亮暗边缘分出水面与草地；叶脉顺着叶片形状绘制，远近树冠有色层变化。遗迹石障碍使用磨边与苔痕。光影直接绘入 SVG，共同受光方向为左上方。

| 用途 | 颜色 |
| --- | --- |
| 轮廓／正文 | 青灰 `#354f49`，深绿 `#395e55` |
| 森林／植被 | 翡翠 `#5c9276`，鼠尾草 `#90b58e`，浅叶 `#c3d7ae` |
| 纸面／亮边 | 纸色 `#f2e9cc`，奶油 `#fff4d7` |
| 石材／布料 | 石色 `#bbc3a6`，石暗面 `#879d8f`，青蓝 `#668f99` |
| 暖饰／木材 | 琥珀 `#e9b66d`，陶红 `#c97853`，红棕 `#925445` |

外轮廓帮助识别角色，环境边缘更轻；细节顺着衣褶、桶板、叶脉和石块结构分布。素材不使用照片、随机噪点、生成风景图或内嵌文字。

## 坐标与素材

逻辑画面为 480×800，反弹边界为 x=36/444、y=156/624。远景位于战场上方，近景植被留在左右侧缘。青蓝河流从左侧林缘进入，转弯后横穿庭院前景，木桥跨过河道连接场地入口与下方小路，主角脚点固定在桥面。碰撞与伤害由规则数据计算，插画不新增碰撞物。

[storybook](source/storybook/) 保存可编辑 SVG 与作者脚本；[illustration](../assets/illustration/) 保存 27 张插画 PNG 与一张河流坐标 PNG，共 28 张，总压缩大小为 1,381,664 字节。背景、固定前景和河流各为 1440×2400，主角姿态各为 480×576，怪物各为 384×384，元素图案各为 288×288；桥面按绘制范围裁剪为 1175×392，并记录作者原点。插画采用 3× 栅格化，`pillar.png` 保持 64×128 的 1× 九宫格；`river_coordinates.png` 保持 480×800 的 1× RGB 数据。

`manifest.environment` 集中记录河道中心线、桥面原点、叶群画布、支点和 19 组风动位置。RG 编码沿河距离，B 编码河岸之间的横向位置；反光画稿沿河道推进，水面原始 alpha 固定岸线。左右枝叶、远处树冠、12 组芦草与 4 组草簇分别复用对应作者母稿。

每个角色使用固定画布和锚点，替换姿态或眨眼时保持身体对齐。主角四张姿态为 `idle`、`draw_half`、`draw`、`release`；表现层按实际力度选择拉弓姿态。怪物具有独立受击、冰封、灼烧与退场表现。

## 正式运行结构

[main.gd](../scripts/main.gd)、[arena_view.gd](../scripts/arena_view.gd) 与 [combat_effects.gd](../scripts/combat_effects.gd) 使用 `Node2D`，界面使用 `CanvasLayer`。场景通过 `Sprite2D` 展示 PNG，石障碍使用 `NinePatchRect`；角色状态由独立 `canvas_item` 状态着色器处理。河流、固定桥面与枝叶分层，19 组叶群拥有独立风动材质与相位，围绕枝根旋转并局部弯曲；接触阴影由半透明椭圆绘制。

水流和风动 Shader 均接收显式 `motion_time`，随主控的表现 delta 前进。暂停、规则和音量面板同时冻结水纹、叶片与战斗反馈；返回游戏后从原相位继续。环境节点与材质在切关和重开时复用。

正式运行只有这一套 2D 表现。旧模型、材质及特效已存放于 [retired_runtime](reference/before-storybook-2d-20261125/retired_runtime/)，由 `art/.gdignore` 排除；运行脚本不读取出图实验或旧表现层。三关、元素组合、蓄力输入、独立音量与存档继续使用现有游戏规则。

## 界面与验收

界面沿用纸色、翡翠与琥珀色：常驻战场不显示关卡标题和规则说明，首次开始弹出规则，力度条仅在蓄力时显示。音乐和音效使用独立滑块；原 Noto 中文字体、字体许可与原创 WAV 继续使用。

重建顺序为场景、流水笔触、主角、怪物、元素、界面 SVG，然后执行 `rasterize.py`。流水笔触由 `paint_water_motion.py` 生成；栅格化脚本检查 SVG 尺寸、允许的绘图节点、PNG 尺寸、背景全覆盖和河流／前景战场透明，并烘焙河流坐标图。源组合检查对每组叶群扫描 33 个摆角，结合 Shader 位移检查战场与完整人物范围。

实际游戏尺寸下的材质、锚点、边界与界面需要通过原生画面核对。动画证据使用以下命令捕获并打包：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

检查分别比较流水、树叶、芦草和桥板在运动、暂停及恢复后的像素，通过后生成 `art/previews/river-wind-native.gif`；实际执行结果与试玩记录统一见 [VERIFICATION.md](../VERIFICATION.md)。
