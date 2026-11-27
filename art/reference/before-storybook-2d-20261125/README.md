# 弹射猎人 · 回响遗迹

Godot 原生 3D 三关试玩工程。美术采用项目内人工绘制的卡通素材：鼠尾草色石板与苔缝、层叠青绿树林、两侧水道、暖日光和树影，配有橙帽探险者、芽灵与苔石守卫。环境画稿按实际战场尺寸与相机视角绘制，参考图用于光影和层次方向。

本机双击 `Play.command` 即可试玩，或在 Godot 中打开 `project.godot` 后运行主场景。当前使用本机 Godot 4.7.2；启动脚本调用 `/Applications/Godot.app/Contents/MacOS/Godot`。

## 操作

- 首次开始挑战显示游戏规则；战场不常驻显示关卡名和操作说明。
- 按住场地瞄准并蓄力，松手发射；瞄准点须在猎人前方。力度从 25% 开始，约 0.9 秒蓄满；低力度飞得近，满力度可以多次反弹。
- 点击底部火、冰、雷按钮切换元素。
- 键盘左右调整角度，按住空格蓄力、松开发射，数字 1／2／3 切换元素，Esc 暂停或继续。
- 点击右上声音按钮，分别滑动调整背景音乐和游戏声音。设置即时生效并保存；弹窗打开时暂停战斗，关闭后恢复原来的首页、战斗或暂停页。
- 每次发射是一组五枚弹丸。敌人全部清除后通关，三点生命耗尽后失败。
- 冰冻延缓推进与岩王蓄力；火接冰触发融爆，雷接冰触发碎冰；雷电能够连锁，木桶能够引爆。
- 试玩续命每局一次，恢复两点生命并后退敌人；使用续命后的通关最多一星。

## 当前内容

三关分别是反弹清场、元素连锁与岩王决战。猎人、芽灵、石像、岩王、木桶、石障碍和竞技场均为原创 Blender 模型，使用 UV 图集绘制木纹、衣褶、石材亮边、刻痕和叶脉。石板、入口和远林分别由可编辑 SVG 中的作者曲线与笔触绘制，源文件位于 `art/source/handpaint/`。地面画稿按 408×468 设计像素排布，入口使用一张连续画稿延伸到猎人脚下，远林按顶部 480×161 画面绘制；图集使用整幅画稿，不再裁切或重复拼接入口。

猎人的待机、拉弓和释放由 Blender 导出的 `idle`／`draw`／`release` 关键帧驱动，手臂、弹弓皮筋、披风与挂饰随动作变化；运行时使用实际力度选择姿态。敌人保留受击、冰封、灼烧与退场反馈。地面保持单层，斜光和水流时钟随战斗暂停。

火焰和雷电使用原创分层绘制的橙金火苗、淡紫闪电；冰晶保留真实切面几何，轨迹与雷链配有浅色核心。特效使用有数量上限的 MultiMesh 批次与合并轨迹网格。音乐与音效为原创合成 WAV，48 秒森林遗迹旋律循环播放，Music／SFX 使用独立总线；暂停只冻结战斗声音。技能图标、红心和木铜按钮为原创 SVG。中文字体使用 Noto，许可证随素材保存在 `assets/fonts/`。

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
- `art/source/`：Blender 源工程与可复现素材脚本；`art/source/handpaint/`：人工绘制的 SVG 母稿和 PNG；`art/previews/`：素材和原生渲染截图。
- `art/CARTOON_DIRECTION.md`、`art/materials.md`：统一卡通标准与材质契约。
- `tests/`：规则、输入、存档、特效、音频与整场运行验证。

`art/.gdignore` 与 `output/.gdignore` 将编辑源文件和验证截图排除出运行时资源扫描。生产模型从 `assets/models/*.glb` 导入。浏览器 Demo 的存档独立保留；本工程使用 Godot 的 `user://ricochet-progress.json` 记录最高星级、最好发数、音乐音量和游戏声音音量。存档升级至 v2 时保留旧成绩与静音选择。

## 验证命令

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_rules.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_input_progress.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_effects.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio_progress.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_arena_material_lifecycle.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/check_ui.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script art/source/check_ui.gd -- --capture
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_runtime.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script tests/test_runtime.gd -- --capture
```

整场测试通过真实 Viewport 输入经过界面与主控，使用隔离的测试存档；原生捕获模式额外保存画面与渲染采样。人工试玩记录见 [验证记录](VERIFICATION.md)。

当前交付为本机可运行的 Godot 工程。100 关、抖音激励广告和抖音端适配尚未制作，也未做手机包导出。
