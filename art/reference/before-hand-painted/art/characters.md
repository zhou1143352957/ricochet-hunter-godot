# 低多边形角色与道具资产

本轮依据 `art/reference/mobile-style-reference.png` 和统一美术标准，使用 Blender 5.1.1 原创重做为 Stylized Low-poly 3D 欧美休闲手游造型。主体采用明确切面和单阶倒角，材质由形状与日光描述体积。角色构造中删除旧版球团、厚软倒角、密集缝线、苔叶小嵌件和细碎金属镶饰。

蓝衣探险者保留弹弓、披风、腰包和独立手臂，使用橙金帽饰、八向帽檐和十二向头部切面。芽灵使用单一有变化的十向主体、三片自然叶冠、眼睛和口形。石像采用浅石甲、灰色连接处、暖核心与红色阵营标记；岩王另有独立肩冠、宽拳足、红色头冠和腰部标记。木桶使用十二块桶板、宽铁箍、桶盖拼缝、火纹标识和引线。石障碍使用浅石色底座、单阶倒角、顶盖、深接缝和一条克制的裂痕。

六种模型均按原创构造生成有限切面，没有整模型减面处理。模型路径、1 米标准宽度、底面原点、朝向、部位与旋转轴契约保持；高度和主体中心使用当前真实模型数据。

## UV、色彩与材质

每种模型共同使用一张 albedo atlas：Hunter 和 Boss 为 512²，其余四种为 256²。纹理包含纯色与少量宽缓色差，木材增加少量顺向宽木纹；没有照片、高频噪点或密集笔触。烘焙仅使用漫反射颜色通道，不包含预览灯光或影棚阴影。

每个 surface 保留 `NORMAL`、`TEXCOORD_0` 和 `COLOR_0`。运行时顶点色为纯白，所有 albedo factor 为纯白，底色由 UV atlas 提供。原始绘色保存在 Blender 的 `PaintSource` 属性，不导出 `COLOR_1`。PNG 和 GLB 内嵌图片使用 sRGB。材质后缀保持可读，暖核心包含 `AmberCore`，眼睛与细节使用 `EyeSurface` / `DetailInk`，供原生 Godot 保留逐 surface 的动态材质。

## 实际交付数据

| 模型 | 三角数 | surface 数 | 材质数 | atlas | center_y（米） | 高度（米） | GLB 字节数 |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| `hunter.glb` | 1,872 | 17 | 7 | 512² | 0.876439 | 1.730295 | 251,904 |
| `slime.glb` | 464 | 4 | 3 | 256² | 0.430108 | 1.081328 | 57,984 |
| `golem.glb` | 1,200 | 13 | 5 | 256² | 0.496447 | 1.041624 | 151,652 |
| `boss.glb` | 1,552 | 14 | 5 | 512² | 0.527213 | 1.019130 | 211,240 |
| `barrel.glb` | 814 | 5 | 5 | 256² | 0.446429 | 1.151099 | 110,392 |
| `pillar.glb` | 248 | 2 | 2 | 256² | 0.240000 | 0.470000 | 31,532 |

总计 6,150 个三角、55 个 surface、六张 atlas 和 814,704 字节 GLB，满足不超过 30,000 三角的模型预算。六张 RGBA 底图约 3 MiB，完整 mip 链约 4 MiB；实际 GPU 内存由 Godot 导入格式决定。每个可动画部位合并几何，保留材质 surface。

材质清单：

- `Hunter`：`Hunter_DetailInk`、`Hunter_EyeSurface`、`Hunter_FaceSkin`、`Hunter_ToonFabric`、`Hunter_ToonLeather`、`Hunter_ToonMetal`、`Hunter_ToonWood`。
- `Slime`：`Slime_DetailInk`、`Slime_EyeSurface`、`Slime_ToonLeaf`。
- `Golem`：`Golem_AmberCore`、`Golem_DetailInk`、`Golem_EyeSurface`、`Golem_ToonFabric`、`Golem_ToonStone`。
- `Boss`：`Boss_AmberCore`、`Boss_DetailInk`、`Boss_EyeSurface`、`Boss_ToonFabric`、`Boss_ToonStone`。
- `Barrel`：`Barrel_AmberCore`、`Barrel_DetailInk`、`Barrel_ToonFabric`、`Barrel_ToonMetal`、`Barrel_ToonWood`。
- `Pillar`：`Pillar_DetailInk`、`Pillar_ToonStone`。

## 坐标与动画部位

GLB 使用 Godot Y 向上、正脸朝 +Z、底面原点。Blender 源文件使用 Z 向上、正脸朝 −Y，由标准 glTF 导出完成坐标转换。每模型 X 方向实际宽度为 1 米；石障碍底面为 1 × 1 米。`assets/models/manifest.json` 记录真实边界、`center_y`、高度、三角数、surface 数、材质名、atlas 尺寸与字节数。

Hunter 保留 `Body`、`Head`、`Cape`、`LeftArm`、`RightArm`、`Charm`；Slime 保留 `Body`、`Head`、`Crown`；Golem / Boss 保留 `Body`、`Head`、`LeftArm`、`RightArm`、`LeftShoulder`、`RightShoulder`；Barrel / Pillar 保留 `Body`。原旋转中心随标准宽度归一化后写入对应节点。模型没有脚本、物理对象、骨骼或烘焙动作，玩法碰撞继续由模拟数据提供。

## 已完成验证

实际运行原创建模、UV 烘焙、六个 GLB 导出和模型预览渲染，退出 0。直接读取六个 GLB，检查容器长度、根节点与全部部位、索引三角数和 surface 数、`NORMAL` / `TEXCOORD_0` / `COLOR_0`、每个顶点颜色分量为白色、无 `COLOR_1`、纯白 albedo factor、每模型一张内嵌 atlas、独立 PNG 尺寸和三角／纹理预算，检查通过。

六个 GLB 均在本机 Blender 回读，实际计算世界坐标尺寸，确认 1 米宽、底面原点、manifest 高度、部位、mesh node 数和纹理节点一致，退出 0。已查看 [最终模型合集](previews/characters-contact.png) 和 [低多边形主角近景](previews/characters-hunter-low-poly.png)，并修正帽檐形状与头部切面。预览为独立影棚场景，原生 Godot 的曝光、光照、轮廓与实际手机尺寸验收由运行时整合完成。

复现命令：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python art/source/build_characters.py
```

脚本生成六个 GLB、六张 albedo PNG、manifest、可编辑的 `art/source/characters.blend`、模型合集与主角近景。源材质按 `bl_idname` 创建和读取，适用于本机中文 Blender。GLB 使用 Godot 当前的标准 glTF 资产契约。
