# 卡通角色与道具资产

本轮使用 Blender 5.1.1 重做六种真实三维资产：明亮橙衣、蓝披风与大眼探险者，薄荷绿芽灵，圆润蓝灰石像和独立肩甲角冠岩王，以及鼓起木桶和低矮石障碍。形状、表情、厚度与材质同时修改，没有引用照片、外部模型或随机高频噪点。

主角拥有立体帽檐、独立弯曲发束、眉鼻嘴、大眼睛、短身比例、闭合厚披风、弯曲缝线、扣件和木弹弓。芽灵使用三瓣变化的饱满身体、独立小手、清楚眉眼、厚叶冠与叶脉。石像采用大倒角岩块、深接缝、苔叶和暖琥珀核心；岩王另有宽厚肩甲、肩顶石盖、角冠、粗拳足、侧甲和额顶裂痕。木桶包含十六块鼓起的桶板、宽厚铁箍、铆钉、木盖拼缝、火纹标记和引线。石障碍采用蓝灰底座、厚顶盖、顶边框与刻纹。

## 纹理与运行时材质

每种模型的可动画部件共同使用一张原创 albedo atlas。木纹由少量顺向弯曲数学曲线设计；布料和石头用宽色块变化；缝线、叶脉、裂纹和刻纹由真实几何表达。所有底色在 Blender 中以仅颜色的漫反射通道烘焙，没有把影棚阴影或灯光烘焙进纹理。纹理源码和烘焙流程位于 `art/source/build_characters.py`，独立 PNG 位于 `assets/textures/characters/`，GLB 同时内嵌图片。

运行时 `TEXCOORD_0` 对应 atlas，`COLOR_0` 为纯白乘数，所有材质的 albedo factor 为纯白，避免贴图与顶点底色重复乘暗。原始绘色保存于 Blender 的 `PaintSource` 属性，并且不导出为第二组运行时顶点色。图像文件使用 sRGB；材质保留各自粗糙度和核心发光参数，供 Godot 统一卡通明暗和逐 surface 的冰封／受击处理。

`FaceSkin` 单独表达面部和皮肤材质，并保留主体轮廓；`EyeSurface` 和 `DetailInk` 表达眼睛与细节，运行时不为这些小表面增加轮廓壳。主体和服饰采用闭合体块，表面法线在建模时统一。

## 交付数据

| 模型 | 三角数 | 材质数 | albedo atlas | GLB 字节数 | 高度（米） |
| --- | ---: | ---: | --- | ---: | ---: |
| `hunter.glb` | 17,784 | 8 | 1024 × 1024 | 1,065,296 | 1.7355 |
| `slime.glb` | 5,260 | 4 | 512 × 512 | 290,128 | 1.0360 |
| `golem.glb` | 7,876 | 7 | 512 × 512 | 448,992 | 1.0186 |
| `boss.glb` | 13,228 | 6 | 1024 × 1024 | 898,812 | 0.9643 |
| `barrel.glb` | 3,864 | 5 | 512 × 512 | 353,000 | 1.1080 |
| `pillar.glb` | 2,828 | 5 | 512 × 512 | 171,704 | 0.5601 |

六模型总计 50,840 个三角、3,227,932 字节 GLB，低于 65,000 三角预算。Hunter 和 Boss 使用 1024² atlas，其余四个使用 512²，共六张纹理。六张无压缩 RGBA 底图约 12 MiB，完整 mip 链约 16 MiB；最终 GPU 内存取决于 Godot 导入压缩设置。每资产按可动画部位合并几何，保留逐材质 surface。

材质名清单：

- `Hunter`：`Hunter_DetailInk`、`Hunter_EyeSurface`、`Hunter_FaceSkin`、`Hunter_ToonFabric`、`Hunter_ToonLeaf`、`Hunter_ToonLeather`、`Hunter_ToonMetal`、`Hunter_ToonWood`。
- `Slime`：`Slime_DetailInk`、`Slime_EyeSurface`、`Slime_ToonLeaf`、`Slime_ToonMetal`。
- `Golem`：`Golem_AmberCore`、`Golem_DetailInk`、`Golem_EyeSurface`、`Golem_ToonFabric`、`Golem_ToonLeaf`、`Golem_ToonMetal`、`Golem_ToonStone`。
- `Boss`：`Boss_AmberCore`、`Boss_DetailInk`、`Boss_EyeSurface`、`Boss_ToonLeaf`、`Boss_ToonMetal`、`Boss_ToonStone`。
- `Barrel`：`Barrel_AmberCore`、`Barrel_DetailInk`、`Barrel_ToonLeaf`、`Barrel_ToonMetal`、`Barrel_ToonWood`。
- `Pillar`：`Pillar_DetailInk`、`Pillar_ToonFabric`、`Pillar_ToonLeaf`、`Pillar_ToonMetal`、`Pillar_ToonStone`。

## 坐标与部位契约

GLB 使用 Godot Y 向上、正脸朝 +Z、底面原点；实际 X 方向宽度归一化为 1 米。Blender 源文件使用 Z 向上、正脸朝 −Y，标准 glTF 导出完成坐标转换。`manifest.json` 记录当前真实边界、主体中心高度、三角数、纹理尺寸、部位名、材质名和字节数。

Hunter 保留 `Body`、`Head`、`Cape`、`LeftArm`、`RightArm`、`Charm`；Slime 保留 `Body`、`Head`、`Crown`；Golem 和 Boss 保留 `Body`、`Head`、`LeftArm`、`RightArm`、`LeftShoulder`、`RightShoulder`；Barrel 和 Pillar 保留 `Body`。这些节点继续提供原有旋转中心。没有加入脚本、骨骼、物理对象或预烘焙动作，玩法碰撞由原模拟数据负责。

## 已完成验证

实际运行 Blender 原创构造、UV 烘焙、六个 GLB 导出与两张预览渲染，退出 0。直接读取每个 GLB，检查容器长度、根节点和全部部位、导出索引三角数、`NORMAL`／`TEXCOORD_0`／`COLOR_0`、每个颜色分量为白色、没有 `COLOR_1`、纯白 albedo factor、单张内嵌 atlas 和独立 PNG 尺寸，检查通过。

六个 GLB 另在本机 Blender 回读，实际计算世界坐标尺寸，确认 1 米宽、底面原点、manifest 高度、可动画部位、mesh node 数量和纹理节点一致，退出 0。已查看 [模型合集](previews/characters-contact.png) 和 [主角近景](previews/characters-hunter-cartoon.png)，并修正帽檐与发束交叠及预览过曝。这些预览使用独立影棚场景，原生 Godot 的统一轮廓、卡通 Shader 与实际手机尺寸验收由运行时整合完成。

重新生成命令：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python art/source/build_characters.py
```

脚本一次生成六个 GLB、六张 PNG atlas、manifest、`art/source/characters.blend`、模型合集和主角近景。轮廓壳由 Godot 统一实现，没有写入交付 GLB。
