# 森林绘本美术标准

正式 Godot 表现层采用 2D 插画；玩法、伤害、弹射、关卡布局和蓄力由现有确定性规则驱动。素材由人工编写 SVG 曲线绘制，来源记录为 `code-drawn, no image model`，不使用照片、生成风景图或随机噪点。当前环境将河流、固定木桥和树叶拆成独立画稿，分别控制流水与风动。

## 共同造型

柔和的森林童话插画，干净的曲线、少量明确的色块阴影、细腻但克制的装饰。角色有表情和身份，避免圆球加眼睛、立方块堆砌、硬塑料高光。环境形状不抢占角色的可读性。所有光从左上方来，深色外轮廓统一青灰，角色轮廓在游戏里约 1.3–1.8 px，环境轮廓更轻。

共同色板：outline `#354f49`、deep `#395e55`、jade `#5c9276`、sage `#90b58e`、mint `#c3d7ae`、paper `#f2e9cc`、cream `#fff4d7`、stone `#bbc3a6`、stoneShadow `#879d8f`、teal `#668f99`、tealShade `#426d79`、amber `#e9b66d`、terracotta `#c97853`、rust `#925445`。不同素材可增加同一色相的明暗色。

## 场景坐标

逻辑画面 480×800。实际反弹边界 x=36/444，y=156/624；场地中心必须柔和、干净，不能画假碰撞物。背景顶端森林与废墟在 y<156，近景植被在 x<36 或 x>444。青蓝河道从左侧林缘进入，在庭院前方转弯横穿画面；固定木桥连接庭院底边与下方小路。猎人身体锚点为 (240,678)，脚点落在桥面。界面顶端 y=20..68，底部技能 y=729..790；首页标题与开始按钮按当前 `GameUI` 布局保留清晰背景。素材不得自带文字、按钮或假角色。

背景、固定侧缘、河流与桥面作者 SVG 均为 480×800。底层 `arena.svg` 整幅覆盖；`river.svg` 只绘水面，透明 alpha 定义固定岸线；`bridge.svg` 绘制木板、栏杆与桥影，运行 PNG 按实际 alpha 范围裁剪，并在清单记录原点。河岸通过宽缓明暗与浅亮边缘表现水面深度，桥板木纹顺着木材结构绘制。自然弧形草地、疏落石痕和苔藓形成旧庭院，四周石框必须贴合碰撞边界。

独立风动母稿：`bough_left.svg`／`bough_right.svg` 为 216×144，支点 (12,126)／(204,126)；`crown_far.svg` 为 480×156，支点 (240,144)；`reed_clump.svg` 为 64×112，支点 (32,103)；`sprig.svg` 为 48×64，支点 (24,58)。当前 19 组位置为左右枝叶、远处树冠、12 组芦草和 4 组草簇，全部配置在 `environment_layers.json`，并发布到 `manifest.environment`。

`water_flow.svg` 为 256×96 的可重复手绘反光笔触，由 `paint_water_motion.py` 生成。`rasterize.py` 根据 261 点河道中心线烘焙 480×800 的 RGB 坐标图：RG 编码 16 位沿河距离，B 编码横向位置。流水材质沿坐标推进反光笔触，保持原始岸线 alpha；木桥单独保持静态。风动材质根部固定，节点围绕作者支点旋转，叶端增加局部弯曲与轻颤。两种 Shader 均接收显式 `motion_time`，随共享表现时钟暂停和恢复。

## 角色坐标

主角：160×192 SVG，身体锚点 (80,108)，脚点 (80,174)。运行时约 88×106 画布，暖橘帽兜、青蓝外衣、奶油面颊、红棕皮革挎包、木质弹弓。`idle`／`draw_half`／`draw`／`release` 四张都保留固定锚点和足底，胳膊与皮筋姿态真实变化，人物轮廓一致。

怪物：128×128 SVG，锚点 (64,64)，主体围绕锚点，身体约 88–94 px 宽，外轮廓留下至少 6 px 透明边。普通怪运行时画布约 65–72 px，Boss 约 129 px。slime 是有叶耳、芽冠和表情的森林芽灵；golem 是圆润不规则的苔石守卫，琥珀眼和自然刻痕；boss 是树冠、石甲和琥珀心核组成的古老森林守护者。barrel 是蜂蜜色木桶，完整木纹、木箍、刻印和引线。blink 同画布、同锚点，只改变眼睑。

pillar.svg 64×128，圆润遗迹石障碍，顶部和底部各 12 px 保留完整端帽，中段可由 NinePatchRect 延伸；没有重复尖菱形符号。碰撞外沿和绘画外沿一致。

## 文件与检查

SVG 母稿位于 `art/source/storybook/`；运行 PNG 位于 `assets/illustration/`。当前完整素材包为 27 张插画 PNG 加一张河流坐标图，共 28 张、1,381,664 字节。插画按 3× 导出，石障碍与河流坐标图保持 1×；桥面保留作者原点并裁剪生产 PNG。清单分别记录作者画布、运行尺寸、原始与运行 alpha 边界。SVG 根 width/height 等于整数 viewBox；不用 text、image、外部引用、噪声滤镜或 CSS transform。主代理统一栅格化和 Godot 导入，子任务只生成自己的 SVG 和作者脚本，不启动 Godot，也不修改 scripts/、tests/、project.godot。

重绘环境、反光笔触和栅格化的命令：

```sh
art/.venv/bin/python art/source/storybook/paint_arena.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
```

每套素材先看游戏尺寸下的预览，再核对明暗背景、轮廓、锚点、动作接触点与正式运行截图。环境源检查扫描 33 个摆角，并结合最大 Shader 作者位移 3.7×0.42 像素检查完整战场和人物范围。数值检查验证文件契约，审美由实际画面复核。

原生动画检查分别测量水面、叶群、芦草与固定桥板的像素变化，以及暂停／恢复效果；检查通过后按捕获时间打包动态预览：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

动态输出为 `art/previews/river-wind-native.gif`，实际执行结果统一记录在 `VERIFICATION.md`。
