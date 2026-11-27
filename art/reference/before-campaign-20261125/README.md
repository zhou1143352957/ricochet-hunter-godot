# 弹射猎人 · 回响遗迹

Godot 原生 2D 三关试玩工程。背景、主角、芽灵、苔石守卫与森林岩王采用同一套青灰线稿、玉绿与暖琥珀色的卡通插画。素材由 SVG 曲线逐笔绘制，再导出高清 PNG；来源为 `code-drawn, no image model`，可编辑母稿随工程保留。

双击 `Play.command` 即可在本机试玩，或在 Godot 打开 `project.godot` 后运行主场景。本机使用 Godot 4.7.2，启动脚本调用 `/Applications/Godot.app/Contents/MacOS/Godot`。

## 操作

- 首次开始挑战弹出规则；战场只显示必要的生命、战斗数据与技能。
- 按住场地瞄准并蓄力，松手发射。力度从 25% 开始，约 0.9 秒蓄满；低力度飞得近，满力度能够多次反弹。
- 底部火、冰、雷按钮切换元素。冰封能够打断岩王蓄力；火接冰触发融爆，雷接冰触发碎冰，木桶能够引爆。
- 键盘左右调整角度；按住空格蓄力，松开发射；数字 1／2／3 切换元素，Esc 暂停或继续。
- 点击右上声音按钮，独立调整背景音乐与游戏音效，设置即时生效并保存。打开设置暂停战斗，关闭后返回原状态。
- 一发包含五枚弹丸。清除全部敌人通关，生命耗尽失败；试玩续命每局一次，恢复两点生命，续命后的通关最多一星。

## 美术与运行

场地使用整幅 480×800 设计坐标的森林庭院插画。青蓝河道从左侧林缘延伸到庭院前方，木桥跨过河流连接入口与主角脚下；河岸明暗、桥板木纹和树林层次由独立画稿构成。左右枝叶、远处树冠、芦草和草簇共 19 组独立风动层，围绕各自枝根轻摆。主角拥有待机、半拉、满拉和释放四个姿态，动作围绕固定脚点变化。敌人有呼吸、眨眼、受击、冰封、灼烧与退场反馈，岩王心核响应真实蓄力状态。

正式表现层为 `Node2D`／`Sprite2D`，与规则共用屏幕坐标；背景、角色、障碍和技能轨迹直接对齐。27 张原创插画 PNG 加一张河流坐标 PNG，共 28 张、1,381,664 字节。插画采用 3× 栅格化，细长石障碍保留独立 1× 九宫格贴图；桥面按实际绘制范围裁剪并保留作者位置。480×800 的 1× RGB 坐标图记录沿河距离与横向位置，驱动反光笔触沿真实河道推进，河岸与桥面保持固定。逐角色的 CanvasItem Shader 保留原始插画底色与透明边缘。

火苗、冰晶、雷电、轨迹和冲击环使用对应的 2D 图案与绘制批次。粒子、轨迹、伤害文字均有数量上限。水流与叶群 Shader 使用表现时钟传入的 `motion_time`；暂停、规则和音量面板使环境与战斗动画同步冻结，返回后从原相位继续。48 秒原创森林遗迹音乐与原创 WAV 音效沿用 Music／SFX 独立总线。中文字体使用 Noto，许可证保存在 `assets/fonts/`。

帧率上限 60，确定性模拟步长 120 Hz。原生运行截图、实际检查结果及性能采样见 [VERIFICATION.md](VERIFICATION.md)。手机帧率和温升仍需真机测量。

## 工程结构

- `scripts/main.gd`：界面、输入、规则、存档、音频与表现整合。
- `scripts/combat_rules.gd`、`game_geometry.gd`：确定性弹射与元素规则。
- `scripts/arena_view.gd`：2D 背景、流动河流、固定桥面、风动叶群、角色姿态、石障碍、阴影及瞄准路径。
- `scripts/combat_effects.gd`：2D 弹丸、粒子、雷链、冲击环与伤害文字。
- `scripts/game_ui.gd`、`game_audio.gd`：界面与独立音量控制。
- `assets/illustration/`：唯一的运行插画包与素材清单；`assets/ui/`：对应界面图案；`assets/levels.json`：三关数据。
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
art/.venv/bin/python art/source/storybook/paint_ui.py
art/.venv/bin/python art/source/storybook/rasterize.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
```

栅格化脚本导出素材清单和源检查记录，核对画布、锚点、前景遮挡与透明边缘，并烘焙河流坐标图。`manifest.environment` 记录河道、桥面裁剪原点、叶群母稿与 19 组摆动位置；插画记录分别保存作者画布、运行尺寸、原始及运行 alpha 边界。

## 验证命令

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_rules.gd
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
art/.venv/bin/python art/source/storybook/build_motion_preview.py
```

整场检查从真实 Viewport 输入经过主控、规则、表现、界面与存档。原生捕获额外保存正式场景画面和弹丸飞行期间的渲染采样。环境动画检查使用原生渲染，单独比较水面、树叶、芦草与桥板的实际像素变化，并检查暂停和恢复；通过后运行打包脚本生成 `art/previews/river-wind-native.gif`。实际执行结果见 [VERIFICATION.md](VERIFICATION.md)。

当前交付为本机三关 Demo。100 关、抖音激励广告、平台适配及手机安装包尚未制作。
