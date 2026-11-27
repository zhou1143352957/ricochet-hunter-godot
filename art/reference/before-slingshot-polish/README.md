# 弹射猎人 · 回响遗迹

Godot 原生 3D 三关试玩工程。玩法沿用已确认的弹射猎人 Demo，美术采用原创手绘 3D 卡通：森林遗迹、橙帽探险者、芽灵与苔石守卫，使用有结构的手绘纹理、柔和倒角、暖日光和清楚投影。参考图只用于理解卡通材质与立体感。

本机双击 `Play.command` 即可试玩，或在 Godot 中打开 `project.godot` 后运行主场景。当前使用本机 Godot 4.7.2；启动脚本调用 `/Applications/Godot.app/Contents/MacOS/Godot`。

## 操作

- 按住场地瞄准，松手发射；瞄准点须在猎人前方。
- 点击底部火、冰、雷按钮切换元素。
- 键盘左右调整角度，空格发射，数字 1／2／3 切换元素，Esc 暂停或继续。
- 每次发射是一组五枚弹丸。敌人全部清除后通关，三点生命耗尽后失败。
- 冰冻延缓推进与岩王蓄力；火接冰触发融爆，雷接冰触发碎冰；雷电能够连锁，木桶能够引爆。
- 试玩续命每局一次，恢复两点生命并后退敌人；使用续命后的通关最多一星。

## 当前内容

三关分别是反弹清场、元素连锁与岩王决战。猎人、芽灵、石像、岩王、木桶、石障碍和竞技场均为原创 Blender 模型，使用 UV 图集绘制木纹、衣褶、石材亮边、刻痕和叶脉。古石板场地、低矮石框、断柱与叶簇保留遗迹身份；地面采用同层共边网格，避免叠层闪烁。角色按命名部位实现待机、出手、受击、冰封与退场动作；本轮没有骨骼动画。

火焰和雷电使用原创分层绘制的橙金火苗、淡紫闪电；冰晶保留真实切面几何，轨迹与雷链配有浅色核心。特效使用有数量上限的 MultiMesh 批次与合并轨迹网格。音效为原创合成 WAV；技能图标、红心、暖橙主按钮和浅色能力卡片为原创 SVG。中文字体使用 Noto，许可证随素材保存在 `assets/fonts/`。

帧率上限 60，模拟步长 120 Hz。使用 GL Compatibility、4× MSAA、1024 阴影贴图和单一阴影日光；效果数量固定有界。真实手机帧率、输入延迟与温升仍需真机验证。

## 工程位置

- `scripts/main.gd`：原生界面、输入、规则、存档与表现整合。
- `scripts/combat_rules.gd`、`game_geometry.gd`：确定性弹射与元素规则。
- `scripts/arena_view.gd`：场景、相机、角色与瞄准路径。
- `scripts/art_materials.gd`、`assets/shaders/`：卡通材质、轮廓和逐角色状态染色。
- `scripts/combat_effects.gd`：批次特效、雷链与伤害文字。
- `assets/effects/`、`art/source/build_effects_art.py`：原创特效图案与绘制源。
- `scripts/game_ui.gd`、`game_audio.gd`：界面与音频。
- `assets/levels.json`：三关数据；`assets/models/`：运行时 GLB。
- `art/source/`：Blender 源工程与可复现素材脚本；`art/previews/`：素材和原生渲染截图。
- `art/CARTOON_DIRECTION.md`、`art/materials.md`：统一卡通标准与材质契约。
- `tests/`：规则、输入、存档、特效、音频与整场运行验证。

`art/.gdignore` 将编辑源文件和验证截图排除出运行时资源扫描。生产模型从 `assets/models/*.glb` 导入。浏览器 Demo 的存档独立保留；本工程使用 Godot 的 `user://ricochet-progress.json` 记录最高星级、最好发数与静音偏好。

## 验证命令

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_rules.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_input_progress.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_effects.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_arena_material_lifecycle.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/check_ui.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_runtime.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script tests/test_runtime.gd -- --capture
```

整场测试通过真实 Viewport 输入经过界面与主控，使用隔离的测试存档；原生捕获模式额外保存画面与渲染采样。人工试玩记录见 [验证记录](VERIFICATION.md)。

当前交付为本机可运行的 Godot 工程。100 关、抖音激励广告和抖音端适配尚未制作，也未做手机包导出。
