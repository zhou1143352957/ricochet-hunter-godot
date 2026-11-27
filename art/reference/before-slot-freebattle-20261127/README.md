# Godot 手绘弹射小游戏 · 100 关

Godot 原生 2D、100 关试玩工程。背景、主角、芽灵、苔石守卫与森林岩王采用同一套青灰线稿、玉绿与暖琥珀色的卡通插画。素材由 SVG 曲线逐笔绘制，再导出高清 PNG；来源为 `code-drawn, no image model`，可编辑母稿随工程保留。

双击 `Play.command` 即可在本机试玩，或在 Godot 打开 `project.godot` 后运行主场景。本机使用 Godot 4.7.2，启动脚本调用 `/Applications/Godot.app/Contents/MacOS/Godot`。

## 操作

- 首次开始挑战弹出规则；战场只显示必要的生命、战斗数据与技能。
- 按住场地瞄准并蓄力，松手发射。力度从 25% 开始，约 0.9 秒蓄满；低力度飞得近，满力度能够多次反弹。
- 底部火、冰、雷按钮切换元素。冰封能够打断岩王蓄力；火接冰触发融爆，雷接冰触发碎冰，木桶能够引爆。
- 键盘左右调整角度；按住空格蓄力，松开发射；数字 1／2／3 切换元素，Esc 暂停或继续。
- 点击右上声音按钮，独立调整背景音乐与游戏音效，设置即时生效并保存。打开设置暂停战斗，关闭后返回原状态。
- 一发包含五枚弹丸。清除全部敌人通关，生命耗尽失败；试玩续命每局一次，恢复两点生命，续命后的通关最多一星。

## 美术与运行

战场使用 480×800 设计坐标，实际范围为 `(22,96)..(458,644)`，面积比前版增加 25.13%。100 关分为十章，每十关更换独立绘制的环境；章末有 Boss。森林、竹林、花草地、苔藓遗迹、秋林、峡谷、月夜湿地、晶洞、雪林与古树圣域采用各自的场景构图与地表。前景河流连接两岸，桥面与主角脚点保持固定；枝叶、芦草和草簇分别绕作者支点风动，可见种类由章节决定。人物有待机、半拉、满拉和释放四个姿态，怪物有呼吸、眨眼、受击与元素状态。

正式表现层为 `Node2D`／`Sprite2D`，与规则共用设计坐标。各章背景与透明前景按 2× 导出，只持有当前章的两张地图纹理；角色、独立道具、枝叶和技能按 3× 导出。透明前景绘制各自的河岸、根系或岩面，保留原稿色彩，并让战场及主角区域保持透明。环境道具复用固定 Sprite 池，切章时更新位置、造型和色彩；场景节点及水风材质继续复用。每个真实石障碍由石帽、数排错落碎石和底座组成，绘制外沿对应碰撞矩形。当前运行插画包包含 54 张静态插画、3 张动画图集与 1 张河流坐标图，共 58 张 PNG、6,162,916 字节；完整运行资源、数量、字节与倍率以 `assets/illustration/manifest.json` 为准。

火、冰、雷飞行弹体各使用 12 帧手绘循环，以 18 fps 播放，弹体本身和尾部逐帧变化。每帧源画布为 128×80、锚点为 (96,40)，3× 图集按 0.75 显示比例绘制，并随生产弹丸的真实速度方向旋转。各弹丸以独立表现年龄选择帧，按 ID×5 帧错相；暂停时冻结，反弹只改变方向，动画年龄继续。静态 `fx_fire`／`fx_ice`／`fx_storm` 保留给图标或粒子；此前三张静态尾巴已归档。反弹与命中显示扩散冲击，雷技能按真实命中事件绘制雷链，轨迹拖尾保留 0.30 秒，粒子、轨迹和文字有数量上限。水流和叶群 Shader 使用显式 `motion_time`；暂停、规则和音量面板使环境与战斗动画同步冻结，返回后继续原相位。48 秒原创森林遗迹音乐与原创 WAV 音效沿用 Music／SFX 独立总线。中文字体使用 Noto，许可证保存在 `assets/fonts/`。

帧率上限 60，确定性模拟步长 120 Hz。原生运行截图、实际检查结果及性能采样见 [VERIFICATION.md](VERIFICATION.md)。手机帧率和温升仍需真机测量。

## 工程结构

- `scripts/main.gd`：界面、输入、规则、存档、音频与表现整合。
- `scripts/combat_rules.gd`、`game_geometry.gd`：确定性弹射与元素规则。
- `scripts/arena_view.gd`：2D 背景、流动河流、固定桥面、风动叶群、角色姿态、石障碍、阴影及瞄准路径。
- `scripts/combat_effects.gd`：2D 弹丸帧动画、粒子、雷链、冲击环与伤害文字。
- `scripts/game_ui.gd`、`game_audio.gd`：界面与独立音量控制。
- `assets/illustration/`：唯一的运行插画包与素材清单；`assets/ui/`：对应界面图案；`assets/levels.json`：100 关与十章主题数据。
- `art/source/storybook/`：背景、人物、怪物、特效和界面的可编辑母稿与绘制脚本。
- `art/previews/`：源检查、正式运行截图与验证日志；`tests/`：规则、输入、存档、音频、表现与整场检查。

`art/.gdignore` 与 `output/.gdignore` 将作者源档、历史实验和验证图片排除出运行资源扫描。此前的 3D 素材和表现代码保存在 `art/reference/before-storybook-2d-20261125/`，不参与当前运行。本机试玩成绩使用独立的 `user://ricochet-progress.json`；测试使用隔离的 `user://qa/` 存档。

## 重建素材

作者工具使用独立 Python 环境。首次配置：

```sh
python3.14 -m venv art/.venv
art/.venv/bin/python -m pip install -r art/source/storybook/requirements.txt
```

重新绘制及栅格化：

```sh
art/.venv/bin/python art/source/storybook/paint_arena.py
art/.venv/bin/python art/source/storybook/paint_water_motion.py
art/.venv/bin/python art/source/storybook/paint_hero.py
art/.venv/bin/python art/source/storybook/paint_creatures.py
art/.venv/bin/python art/source/storybook/paint_effects.py
art/.venv/bin/python art/source/storybook/paint_flight_animation.py
art/.venv/bin/python art/source/storybook/paint_stones.py
art/.venv/bin/python art/source/storybook/paint_ui.py
art/.venv/bin/python art/source/storybook/check_environment_source.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
```

`check_environment_source.py` 合成十章环境源，检查战场与完整人物区域的遮挡、枝叶摆动范围、桥面脚点和下游可见水面，输出 `art/previews/campaign-map-source-qa.json`。`paint_flight_animation.py` 绘制三元素帧稿并写入 `flight_animation.json`；`rasterize.py` 核对画布、锚点、透明边缘及弹体帧间变化，导出三张动画图集、素材清单和 `art/previews/storybook-source-qa.json`，并烘焙河流坐标图。运行层只读取 `manifest.flight_animations` 的路径、帧尺寸、锚点、帧数、帧率与显示比例。`manifest.environment` 记录十章背景与前景、各章可见叶群、独立道具、河道、桥面裁剪原点、叶群母稿与摆动位置；插画记录分别保存作者画布、运行尺寸、原始及运行 alpha 边界。

## 验证命令

```sh
art/.venv/bin/python art/source/storybook/check_environment_source.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_rules.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/check_campaign.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_input_progress.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio_progress.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_effects.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_arena_material_lifecycle.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/check_ui.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_ui.gd -- --capture
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_runtime.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script tests/test_runtime.gd -- --capture
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_environment_motion.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_flight_animation.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_campaign_visuals.gd
art/.venv/bin/python art/source/build_flight_animation_preview.py
art/.venv/bin/python art/source/storybook/build_motion_preview.py
art/.venv/bin/python art/source/build_campaign_previews.py
```

整场检查从真实 Viewport 输入经过主控、规则、表现、界面与存档。`check_flight_animation.gd` 使用生产弹体绘制，在固定位置排除轨迹与粒子，原生捕获全部帧并核对弹体像素变化、循环和暂停；报告为 `art/previews/flight-animation-native/report.json`。`check_campaign_visuals.gd` 继续从真实主场景输入捕获十章与技能飞行，核对生产弹丸和图集帧状态。环境动画检查使用原生渲染，单独比较水面、树叶、芦草与桥板的实际像素变化，并检查暂停和恢复；通过后运行打包脚本生成 `art/previews/river-wind-native.gif`。实际执行结果见 [VERIFICATION.md](VERIFICATION.md)。

当前交付为本机 Godot 100 关试玩工程。关卡作者工具以实际 Viewport 指针位置派生发射角，直接使用生产规则求解与回放；路线证据位于 `art/previews/campaign-solutions.json`。抖音激励广告、平台适配及手机安装包尚未制作。

字体原稿保存在 `art/source/font-cache/`，只重建字体时运行：

```sh
art/.venv/bin/python art/source/build_fonts.py --font-cache art/source/font-cache
```
