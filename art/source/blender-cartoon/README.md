# Blender 卡通森林研究样本

Blender 5.3.0 与本机 MCP 已实际跑通建模、材质、保存和渲染流程。本目录保留可编辑的作者工程和四视图，状态为研究样本，尚未接入游戏，也未通过最终美术验收。

| 产物 | 用途 |
| --- | --- |
| [forest-study.png](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/forest-study.png) | 960 × 1600 正式尺寸森林静帧，Cycles 40 samples |
| [forest-study.blend](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/forest-study.blend) | 起伏地面、小路、河岸、桥、树木和植被作者工程 |
| [tree-turnaround-contact.png](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/tree-turnaround-contact.png) | 1092 × 1276 同一真实树模型的四视图联系图 |
| [tree-turnaround.blend](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/tree-turnaround.blend) | 分离的 GrandOakLeft 树模型与四台正交相机 |
| [tree-turnaround.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/tree-turnaround.json) | 各视角、模型几何边界、地台高度与来源记录 |
| [forest-study-qa.json](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/forest-study-qa.json) | 实际验证、统计口径与已知美术问题 |

参考图片通过配置中的 `gpt-image-2.5-flare` 图像服务生成。四个生成画面都偏正面，不能作为一致的工程三视图；只借用左上图的叶簇、树皮与根部造型。模型采用 Blender 几何和颜料材质节点，没有照片贴图或图像纹理节点。树工程中的唯一图像数据块是空的 `Render Result` 查看器。

四张树视图来自同一份模型，仅改变相机。正面、侧面、背面依次为 -Y、+X、+Y，均带 10° 俯角；三分之四视角为 +X/-Y、20° 俯角。树包含 202 个对象，实际评估几何（含曲线转网格）为 15,820 个三角形。首次地台使用曲线包围盒造成树根悬空，已改为实际网格最低点，重渲染后目视确认接地。

森林源工程重新打开后有 2,420 个对象、2,001 个网格对象和 30 个使用中的材质数据块。构建记录的 34 个材质数据块包含生成阶段的未使用材质。MCP 报告的 201,922 个三角形不作为完整移动端导出预算；本研究稿尚未执行模型合并、曲线转网格预算或 Godot 接入。

木桥板材、河岸、水面、蕨类与叶片可以清楚辨认，但中央地面细节偏少，远林过于简化，叶冠偏平，树皮背面细节不足。这些仍需美术迭代。该样本只验证静帧与可编辑模型，没有制作水流、风动、人物、技能或音频。

作者脚本为 [build_forest_study.py](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/build_forest_study.py)、[render_oak_turnaround.py](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/render_oak_turnaround.py) 和 [assemble_tree_sheet.py](/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon/assemble_tree_sheet.py)。本轮通过 Blender MCP 执行；以下是等价复现命令：

```sh
STUDY_DIR=/Volumes/zhoujie/zhouJieWork/game/ricochet-hunter-godot/art/source/blender-cartoon
STUDY_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$STUDY_BLENDER" --background --python "$STUDY_DIR/build_forest_study.py"
"$STUDY_BLENDER" --background "$STUDY_DIR/forest-study.blend" --python-expr "import bpy; bpy.context.scene.render.filepath = '$STUDY_DIR/forest-study.png'; bpy.ops.render.render(write_still=True)"
"$STUDY_BLENDER" --background "$STUDY_DIR/forest-study.blend" --python "$STUDY_DIR/render_oak_turnaround.py"
python3 "$STUDY_DIR/assemble_tree_sheet.py"
```
