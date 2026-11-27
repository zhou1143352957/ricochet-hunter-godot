# 绘本战役作者约定

正式表现为 Godot 2D。关卡、伤害、弹射、蓄力与输入使用现有确定性规则；画稿只承担视觉表现。素材由人工编写 SVG 曲线绘制，来源为 `code-drawn, no image model`，不使用照片、生成风景图和随机高频噪点。

## 共同造型

用干净曲线、宽缓明暗和顺应物体结构的细节表现绘本材质。角色有表情与身份；木纹、叶脉、衣褶和石缝依附形体，避免圆球加眼睛、规则块堆叠和硬塑料高光。共同光向来自左上方，深色外轮廓为青灰；角色轮廓在游戏中约 1.3–1.8 px，环境轮廓更轻。中心场地保持弹体、敌人和数值可读。

基准色板：outline `#354f49`、deep `#395e55`、jade `#5c9276`、sage `#90b58e`、mint `#c3d7ae`、paper `#f2e9cc`、cream `#fff4d7`、stone `#bbc3a6`、stoneShadow `#879d8f`、teal `#668f99`、tealShade `#426d79`、amber `#e9b66d`、terracotta `#c97853`、rust `#925445`。环境可使用章节色板，角色与界面保持统一。

## 场景与坐标

逻辑画面 480×800；真实反弹矩形 x=22..458、y=96..644。发射点与猎人身体锚点为 (240,684)，固定脚点为 (240,720.3)。主角站在木桥上，河道位于战场外，桥面跨水连接场地入口与下方小路。界面上方 y=20..68，数据栏 y=72..94，底部技能 y=729..790；蓄力面板位于顶部 (195,20)、150×48，输入区域为 (0,90)、480×630。素材不自带文字、按钮或假角色。

战役共 100 关，每章 10 关，按 `forest`、`bamboo`、`meadow`、`ruins`、`autumn`、`canyon`、`marsh`、`cavern`、`snow`、`sanctuary` 更换环境。每张 `arena_<theme>.svg` 为完整 480×800 场景。重绘时为各章设计不同远景轮廓、地标、地面形状与材质，保留河流、桥和实际战场几何；删除矩形围框，不能用单一矩形填色冒充地貌。近、中、远景按尺寸与明暗区分，地面细节与河岸、林缘和入口有结构联系。装饰不得画成规则中不存在的障碍。

背景全幅覆盖。每章另画一张 480×800 透明前景，按该章地形组织自然岸石、树根、苔藓等，避开战场和完整主角。主题显式提供 `foreground` 路径与 `foreground_raster_scale: 2`；运行层只加载当前章纹理并复用同一个前景 `Sprite2D`，保留该章原画配色。`river.svg` 为独立透明水面，原始 alpha 定义固定岸线；`bridge.svg` 包含桥板、栏杆和桥影，PNG 按实际绘制范围裁剪并记录原点。岸线用宽缓亮暗表达深度，桥板木纹沿木材走向绘制。河道中心线有 261 个点，`rasterize.py` 将其烘焙为 480×800 RGB 数据：RG 保存 16 位沿河距离，B 保存横向位置；`water_flow.svg` 为 256×96 的手绘反光笔触。

独立风动母稿包括 `bough_left`／`bough_right` 216×144，支点 (12,126)／(204,126)；`reed_clump` 64×112，支点 (32,103)；`sprig` 48×64，支点 (24,58)。母稿和位置统一来自 `environment_layers.json` 的 `foliage_assets`、`foliage`，数量由配置决定。各章显式配置 `foliage_kinds`，只显示适合该章的已建风动节点；使用左右树枝的主题才显示侧缘飘叶。根部固定，节点围绕支点轻摆，Shader 增加局部弯曲和叶端轻颤。水面与风动材质使用显式 `motion_time`，暂停后恢复原相位。

环境物件母稿为 `stone_cluster` 72×48、支点 (36,43)；`flower_clump`／`fern`／`mushroom` 64×64、支点 (32,60)；`crystal`／`lantern` 64×80、支点 (32,76)。每章布置有独立的比例、旋转、层级和 tint；运行时复用固定 Sprite 池。物件必须在正式尺寸下有清晰形状，并留出战场与完整主角的活动范围。

## 角色、石材与元素

主角母稿为 160×192，身体锚点 (80,108)，脚点 (80,174)，运行显示比例 0.55，画布约 88×106。暖橘帽兜、青蓝外衣、奶油面颊、红棕皮革挎包与木弹弓保持一致；`idle`／`draw_half`／`draw`／`release` 四姿态具有相同锚点和脚点，胳膊与皮筋随真实力度变化。

怪物母稿为 128×128，锚点 (64,64)，主体围绕锚点，外轮廓保留至少 6 px 透明边。芽灵 `slime` 有叶耳、芽冠与表情；苔石守卫 `golem` 有琥珀眼和自然石痕；岩王 `boss` 有树冠、石甲与琥珀心核；`barrel` 保留木纹、木箍、刻印和引线。眨眼稿同画布、同锚点，只改变眼睑。

石柱由 `stone_cap`、`stone_course`、`stone_base` 拼成，使用多块不规则小石料、明确接缝、磨边与苔痕。作者稿留透明边，正式 PNG 裁到实际 alpha；生产层将柱宽分列、中段分层并交错翻转，外沿对齐真实墙体矩形。碎屑 `stone_chip` 母稿为 48×32，锚点 (24,16)。装饰 `stone_cluster` 与碰撞柱用途分开。

三技能使用各自的十二帧手绘飞行循环：火焰核心配定向火尾，冰晶配冷色霜尾，雷球配电弧；弹体本身与尾部均须逐帧变化。统一源画布为 128×80、锚点为 (96,40)，18 fps、3× 栅格化，四列三行图集按 0.75 显示比例绘制。所有帧保留透明边距，不裁剪或移动锚点。作者脚本为 `paint_flight_animation.py`，帧清单为 `flight_animation.json`；`rasterize.py` 发布 `manifest.flight_animations`，生产层只读取此契约。

动画帧随每枚弹丸的表现年龄推进，按 ID×5 帧错相；暂停冻结年龄，反弹只更新真实速度方向，不重启动画。碰撞和命中使用独立 `fx_impact`，`fx_fire`／`fx_ice`／`fx_storm` 静态画稿继续用于图标或粒子，此前三张静态尾巴已归档。特效随生产弹体位置、速度和事件更新，不能通过改变物理或另造弹道伪装表现。UI 技能图标与对应元素画稿保持一致。

## 输出与检查

SVG 与作者脚本位于 `art/source/storybook/`，正式 PNG 位于 `assets/illustration/`。章节背景和透明前景按 2× 栅格化，其余插画及飞行帧按 3×；河流坐标图保持 1×。桥面和石柱部件裁边后记录原点与 alpha 边界，飞行帧保留完整固定画布。当前运行插画包包含 54 张静态插画、3 张动画图集与 1 张河流坐标图，共 58 张 PNG、6,162,916 字节。十章背景和十章透明前景沿用现有契约，资源数量、字节、运行尺寸和导出明细以最终 `manifest.json` 为准。

SVG 根 `width`／`height` 为整数并与 `viewBox` 一致；不用 `text`、`image`、外部引用、噪声滤镜或 CSS transform。素材作者只修改分配给自己的 SVG 和作者脚本，生产栅格化、Godot 导入、核心运行代码和最终验收由主代理统一执行。

环境重建与导入：

```sh
art/.venv/bin/python art/source/storybook/paint_arena.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/check_environment_source.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
```

技能动画重建后统一栅格化与导入：

```sh
art/.venv/bin/python art/source/storybook/paint_effects.py
art/.venv/bin/python art/source/storybook/paint_flight_animation.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_effects.gd
```

先核对游戏尺寸下的母稿组合，再检查明暗背景、锚点、接触点与正式运行截图。`check_environment_source.py` 扫描枝叶摆动范围并结合 Shader 位移，确认战场和完整人物区域不被遮挡，同时核对桥面脚点与下游可见水面；报告为 `art/previews/campaign-map-source-qa.json`。`rasterize.py` 另输出栅格素材契约报告 `art/previews/storybook-source-qa.json`。数值检查验证素材契约，不能代替地貌、质感和视觉协调性的人工审查。

原生验收串行执行：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_flight_animation.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_campaign_visuals.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

`check_flight_animation.gd` 在固定位置隔离绘制生产弹体，核对十二帧的主体像素变化、循环、暂停和恢复，排除轨迹或粒子掩盖静态弹体；报告为 `art/previews/flight-animation-native/report.json`。真实主场景的十章和技能飞行仍由 `check_campaign_visuals.gd` 捕获。技能帧与水风动态预览必须来自实际生产绘制。运行结果统一记录在 `VERIFICATION.md`，未经目标设备实测不填写手机帧率或温升结论。
