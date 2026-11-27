# 手绘卡通角色与遗迹道具

本轮按“回响遗迹”的原创森林遗迹设定重做美术，使用圆润、清楚的 3D 体积和顺着结构设计的手绘纹理。探险者回到橙帽、蓝衣、披风、腰包和弹弓；芽灵保留绿色软体、自然叶冠和清楚表情；守卫与岩王使用苔青石甲、宽刻痕和暖金核心，岩王另有肩冠和粗拳足。木桶包含桶板木纹、端面、铁箍、火纹与引线；石障碍包含磨亮石边、凹槽、裂隙和古纹。

造型保留圆润的脸、手足与倒角，帽檐和弹弓上沿为表情留出空间。小眼部几何按实际显示大小控制分段，主体没有整模型减面。运行时仍只有六个生产 GLB，路径、1 米标准宽度、底面原点、正脸朝向和可动画部位契约保持。

## 原创纹理与色彩

`art/source/character_paint/` 交付八套可编辑 SVG 笔触母稿与对应 PNG 色调蒙版：布料大褶皱、磨亮石边、顺向木纹、木材端面、叶脉、皮革收边、软体明暗和发束。图形由明确设计的曲线和色块构成，没有照片、随机噪点、密集划痕或周期波纹。颜色来自统一的橙帽、蓝衣、苔青石甲、草绿与暖金色板；结构笔触和源绘色共同烘焙为带色 albedo atlas。

Hunter 和 Boss 各用一张 512² atlas，其余各用一张 256² atlas。烘焙仅保留漫反射颜色，实时日光继续描述体积；预览灯光和阴影不会被烘入底图。SVG/PNG 母稿和 `build_characters.py` 保留编辑来源，`characters.blend` 保留模型、最终 atlas 和 `PaintSource` 绘色。

每个导出 surface 保留 `NORMAL`、`TEXCOORD_0`、`COLOR_0`。烘焙完成后移除作者用 UV 层，仅保留 `AtlasUV` 并设为唯一 active/render 层，因此每个 `baseColorTexture.texCoord` 都是 0，生产 Shader 可直接采样 `UV`。运行时顶点色逐分量为白色，albedo factor 为白色，无 `COLOR_1`；PNG 和 GLB 内嵌底图使用 sRGB。暖核心材质包含 `AmberCore`，眼睛与局部线条使用 `EyeSurface` / `DetailInk` 后缀，供 Godot 按 surface 管理动态材质。

## 实际资产数据

| 模型 | 三角数 | surface 数 | 材质数 | atlas | center_y（米） | 高度（米） | GLB 字节数 |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| `hunter.glb` | 11,912 | 19 | 9 | 512² | 0.812039 | 1.718155 | 690,296 |
| `slime.glb` | 3,540 | 6 | 5 | 256² | 0.371938 | 1.034879 | 198,924 |
| `golem.glb` | 3,556 | 17 | 7 | 256² | 0.466061 | 1.018642 | 252,152 |
| `boss.glb` | 5,324 | 18 | 6 | 512² | 0.480225 | 0.964296 | 432,296 |
| `barrel.glb` | 3,008 | 6 | 6 | 256² | 0.434272 | 1.108042 | 208,736 |
| `pillar.glb` | 1,260 | 5 | 5 | 256² | 0.260000 | 0.560124 | 96,204 |

总计 **28,600 三角、71 个 surface、六张 atlas、1,878,608 字节 GLB**，满足 30,000 三角预算。六张 RGBA 底图共约 3 MiB，完整 mip 链约 4 MiB；实际 GPU 内存取决于 Godot 的导入格式。每个可动画部位已合并几何，材质 surface 保留。

## 坐标与部位

GLB 使用 Godot Y 向上、正脸朝 +Z、底面原点。Blender 源文件使用 Z 向上、正脸朝 −Y，经标准 glTF 导出转换。六种模型 X 方向实际宽度均为 1 米；石障碍底面为 1 × 1 米。`assets/models/manifest.json` 保存最终边界、主体 `center_y`、高度、三角数、surface 数、材质名、atlas 尺寸和字节数。

Hunter 保留 `Body`、`Head`、`Cape`、`LeftArm`、`RightArm`、`Charm`；Slime 保留 `Body`、`Head`、`Crown`；Golem / Boss 保留 `Body`、`Head`、`LeftArm`、`RightArm`、`LeftShoulder`、`RightShoulder`；Barrel / Pillar 保留 `Body`。部位旋转中心随宽度归一化后写入节点。模型没有脚本、物理对象、骨骼或烘焙动作，玩法碰撞继续由模拟数据提供。

Hunter 的最终主体中心为 **0.812038571798917 米**，高度为 **1.7181547971797877 米**；脚下台阶应使用最终数据对齐。

## 验证与预览

实际运行 Blender 原创建模、八套笔触母稿、六张 UV atlas、六个 GLB 导出和预览渲染，退出 0。直接解析全部 GLB，检查容器长度、根与部位、索引三角数和 surface 数、唯一 `TEXCOORD_0`、每材质 `texCoord=0`、有限 UV/法线、全白顶点色与 factor、每模型一张内嵌 PNG、底图尺寸及纹理／三角预算，全部通过。

六个 GLB 在本机 Blender 回读，按实际世界坐标确认 1 米宽、底面原点、manifest 高度、部位名、mesh node 数和纹理节点，退出 0。已实际查看 [模型合集](previews/characters-contact.png)、[探险者近景](previews/characters-hunter-hand-painted.png)、[游戏仰角 50px/m 联系图](previews/characters-game-scale.png)，以及芽灵、岩王、木桶与石障碍近景。统一导入后已查看真实 Godot 原生画面，确认 UV0 手绘底色、局部轮廓与冰封／灼烧状态正确；材质生命周期 251 项及原生整场 83 项检查全部零失败。正常窗口试玩与本轮完整验证见 `VERIFICATION.md`。

复现命令：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --threads 4 --python art/source/build_characters.py
```

脚本生成生产 GLB、atlas、manifest、可编辑模型源和 SVG/PNG 笔触母稿，并用有限 CPU 线程生成近景与实际游戏角度预览。源材质按 `bl_idname` 创建和读取，适用于本机中文 Blender。全部素材为原创，无第三方美术授权依赖。
