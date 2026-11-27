# 夜市守营验证记录

验证日期：2026-11-27。当前项目为老虎机召唤与范围法术驱动的六波自由混战，环境为 macOS、Apple M4、Godot 4.7.2 Mobile 渲染器与 macOS Metal，设计画布与原生截图为 1600×900。VSync 开启，渲染跟随本机 75 Hz 显示器，规则模拟保持 60 Hz。

本记录只对应当前夜市运行层。旧 100 关森林版本的文档与日志保存在作者归档中。

## 已完成检查

| 检查 | 实际结果 | 证据 |
| --- | --- | --- |
| 规则测试 | 385 checks，退出 0 | [rules.log](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/rules.log) |
| Headless 主场景输入 | 77 checks，退出 0，无错误或退出警告 | [runtime-headless.log](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/runtime-headless.log) |
| 最终 Native 六波与截图 | 348 checks，退出 0，无失败、错误或退出警告；Mobile / Metal，全部六波 | [runtime-native.log](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/runtime-native.log) 与 [runtime-report.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/runtime-report.json) |
| Blender 全动作网格 | 2,484 姿态，零有色三角翻转、零重复 UV 顶点，退出 0 | [rig_qa.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/rig_qa.json) |
| 运行素材 | 十二种角色、十一张卡面，尺寸与透明检查通过 | [asset_qa.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/asset_qa.json) |
| 机器窗口 | 三个转轴窗口的最大 alpha 均为 0 | 同一素材报告 |
| 透明色键 | 角色、卡面与机器可见色键像素为 0 | 同一素材报告 |
| 中文字体源与子集 | 三个字体 `missing_runtime_glyphs=0` | [font-report.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/font-report.json) |
| Godot 字体导入与运行字形 | Editor 导入退出 0；三个字体 `FontFile.has_char()` 检查缺失均为空，退出 0 | 实际 Godot 命令输出与 [check_fonts.gd](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/nightmarket/check_fonts.gd) |

规则覆盖生命周期、确定性抽取与重放、收入及售回支付边界、卡片归属和消耗、满手牌、斜向追击、实际攻击范围、目标死亡后的重选、远程后撤、六种法术、营地伤害与完整暂停。护盾额度及到期、冻结打断、营地治疗和击退均沿生产模拟检查。规则日志已核对本轮真实参数：收入 `1/4.0s`、击杀奖励间隔 6、批次数量 `[[4,4,4],[6,6,6],[24],[32],[38],[40,7]]`，总敌人数 171。

主场景测试从真实输入进入按钮、卡片与场地，覆盖开始、付费拉杆、转轴期间禁用、拖放召唤、点击出牌、收牌、右键出售、数字选牌、技能、实际寻敌交战、声音、暂停、重开和菜单输入隔离。Native 拖放测试同步操作系统鼠标位置，再向 `Input` 注入鼠标事件，使用 Godot 原生拖放路线。测试不修改生产输入逻辑。

最终原生报告保存十一张真实截图，覆盖开始、转轴、拖放、召唤、法术、交战、暂停、重开、密集怪潮、首领与结算。完整复验使用刷新后的字体、材质、动作、主控呈现调度与当前战场边界。

已目视复核当前 [怪潮截图](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/dense-battle.png) 与 [首领截图](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/boss-battle.png)：首领头部、武器和血条位于顶栏下方，角色保留母稿颜色，关节与武器轮廓连续，透明边缘与中文文案正常。受击时的暖白闪光属于实际战斗状态效果。

## 动作与完整战斗结果

当前 Blender 导出包含十二名演员，每名七根骨骼与待机、跑动、攻击、受击、死亡五个动作，共 6,664 顶点、11,810 三角。`verify_blender_rigs.py` 通过真实 Blender 场景求值，覆盖全部 60 Hz 动作采样及关键帧，共 2,484 个姿态，有色三角翻转与重复 UV 顶点均为零。

Godot 角色材质已修正重复乘纹理的根因：`fragment COLOR` 已含纹理采样，当前直接使用该颜色后处理受击和冻结。三个 Noto 字体已重新执行 Editor 导入，再由 Godot 读取正式资源逐字检查，缺失均为空。

战场已改为 `Rect2(210,200,1340,460)`，召唤区为 `Rect2(250,230,520,390)`，移动按角色半径约束脚点。首领半径 43，因此最小脚点 y 为 243，入场脚点 y 不低于 248；角色头部与装备在顶栏下方保留空间。

当前 Mobile / Metal 配置的真实输入战局以 177.87 秒、171 击杀获胜；营地生命与最低生命均为 100，累计召唤 42 名友军、阵亡 7 名，敌人同时存活峰值 40、友军峰值 35。六种法术均实际使用：霜封 3 次、天雷 1 次、烈焰 4 次、回春 2 次、护符 5 次、逐邪 3 次。此结果来自一次正常输入战局，不作为多策略难度评估。

压力测试使用正常拉杆和出牌输入推进战斗，不注入演员、筹码或波次。测试加速时同步调整模拟频率与 `time_scale`，保留生产的 1/60 秒模拟步长；截图与帧率采样恢复正常速度。报告记录真实六波、十二类角色的带纹理骨骼、峰值人数、结果和 151 条正常速度采样。

## 正常速度性能

主控已删除规则和 UI 刷新中的额外场景呈现，每个渲染帧只更新一次演员骨骼与场景。生产使用单一 Mobile / Metal 渲染路径，VSync 开启，已删除 `Engine.max_fps=60`，渲染跟随本机 75 Hz 显示器；战斗模拟仍为 60 Hz。

真实六波性能以当前原生配置、正常速度的采样为准。恢复正常速度后预热 1,250 ms，再采样 1,000 ms，截图写入在采样后进行；采样记录 `time_scale=1`、`physics_hz=60`。Engine FPS 是引擎缓存统计，实际帧间隔使用墙钟测量。

真实原生配置记录为 Mobile / Metal、`vsync=1`、`max_fps=0`、显示器 75 Hz。第四波与第六波的短时正常速度采样平均帧间隔均为约 13.33 ms，平均 Engine FPS 为 75。

| 阶段 | 样本 | 敌人 / 友军 | 平均帧间隔 | 平均 Engine FPS |
| --- | ---: | --- | ---: | ---: |
| 第四波 | 76 | 14–19 / 20 | 13.3293 ms | 75.00 |
| 第六波 | 75 | 11–20 / 30–31 | 13.3303 ms | 75.00 |

以上为本机真实六波中的短时实测，采样人数与整局峰值分别记录；不代表所有设备或整个战局均保持 75 FPS。独立 64 演员诊断夹具仅用于定位渲染耗时，其结果不作为真实六波表现。

[性能诊断报告](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/previews/nightmarket-native/performance-diagnostics/diagnosis.json) 保留原始测量、夹具代码与日志，记录 OpenGL 骨骼更新及帧率上限与 VSync 的调度成本，并附当前正式配置的真实六波结果。

## 复现命令

在项目根目录运行：

```sh
python3 art/source/nightmarket/verify_assets.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --editor --path . --import
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script art/source/nightmarket/check_fonts.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_rules.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_runtime.gd
/Applications/Godot.app/Contents/MacOS/Godot --path . --script tests/test_runtime.gd -- --capture --stress
```

作者 Blender 场景的重建命令为：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python art/source/nightmarket/build_blender_rigs.py
/Applications/Blender.app/Contents/MacOS/Blender --background art/source/nightmarket/blender/nightmarket-cast.blend --python-exit-code 1 --python art/source/nightmarket/verify_blender_rigs.py
```

最终交付仍为本机试玩；移动设备的性能、触控体验和温升尚未实测。
