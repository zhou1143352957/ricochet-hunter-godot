# 卡通森林遗迹场地

场地改为薄荷浅灰石板、蓝灰厚边框、圆润树冠、厚叶丛、苔藓岩石和少量花朵。25 块石板采用不同宽度、错缝、轻微弯折的接缝、真实倒角和角部磨损；少量石板带受控冷色变化。石面只保留缓和色带和 8 处设计过走向的短裂纹，整齐斜条与铜金细线已移除。

两侧植物以连续曲面和厚实体叶片组成。树冠的外轮廓有宽缓起伏，线性顶点色表达三阶体积；叶片有中央叶脉、斜向支脉和 0.047 米厚度。岩石采用蓝灰矿物色、少量折线刻痕和单块绿色苔藓盖，花朵使用清楚的五瓣与琥珀花心。

## 资源与来源

| 资源 | 用途 |
| --- | --- |
| `art/source/build_environment.py` | 原创几何、Blender 材质设计、贴图烘焙、合并、导出与预览脚本 |
| `art/source/environment.blend` | Blender 5.1.1 可编辑源场景，保留标准纵向预览相机 |
| `art/source/environment_atlas.png` | 2048 × 2048 原创材质 atlas，包含石面、木纹、叶脉和岩石 |
| `assets/models/environment.glb` | Godot 原生 glTF 2.0 资源，atlas 内嵌 |
| `art/previews/environment.png` | 480 × 800 环境构图预览 |
| `art/previews/environment-detail.png` | 960 × 720 石板倒角、厚叶、岩石与树冠体积近景 |

几何、纹理与颜色均为本项目原创。贴图通过 Blender 材质节点设计，再以 DIFFUSE 的 COLOR pass 烘焙成单张 atlas；没有照片、外部图片生成或高频颗粒纹理。

## 资源预算

| 项目 | 最终数量 |
| --- | ---: |
| GLB 文件 | 2,581,604 字节 |
| 三角面 | 32,376 |
| 维护组网格 | 7 |
| 基础材质面 | 21 |
| 共享材质 | 15 |
| 内嵌图片 | 1 张，2048 × 2048 |
| 图片绑定 | 5 个，均引用同一张图片 |
| 静态石板 | 25 块 |
| 风动根节点 | 3 个 |

基础场地每次绘制有 21 个材质面，阴影和运行时轮廓增加的绘制由 Godot 实机统计。RGBA8 解码贴图约 16 MiB，含完整 mipmap 约 21.3 MiB。

| 网格组 | 内容与基础材质面 |
| --- | --- |
| `PaintedArenaFloor` | 石板顶面、倒角、侧面；3 面 |
| `ArenaThickFrame` | 蓝灰反弹边框、浅色边缘、少量边缝苔藓；3 面 |
| `ArenaFoundation` | 平台厚侧壁、石缝底与猎人台阶；5 面 |
| `ForestRootsAndRocks` | 树干、岩石、苔藓与植被底座；3 面 |
| `RoundedCedarCrown` | 连续曲面树冠与圆润灌丛；1 面 |
| `RoundedFern` | 大块厚叶丛；1 面 |
| `RoundedFlower` | 花茎、叶片、奶油花瓣、珊瑚花瓣与花心；5 面 |

三个风动网格分别挂在 `Wind_CedarCrown`、`Wind_Fern`、`Wind_Flower` 下。其余为静态组，不包含相机、灯光、骨骼、脚本或物理碰撞。导出总根节点保持 `EchoRuinsEnvironment`。

## 材质与运行时契约

共享 atlas 使用 sRGB。所有有贴图的材质都明确连接 `UVMap`，导出使用 `TEXCOORD_0`；白色或明确颜色的 PBR albedo 与线性 `COLOR_0` 一起表达纹理和色阶。树冠材质保持白色 albedo，其 `Pigment` 顶点色保留体积层次。

| 材质前缀 | 用途 |
| --- | --- |
| `ENV_Stone_` | 石板、浅色倒角与石质侧面 |
| `ENV_Frame_` | 蓝灰边框和薄荷边缘 |
| `ENV_Foliage_` | 树冠、叶脉 atlas 与柔软苔藓 |
| `ENV_Bark_` | 有方向的暖棕木纹 |
| `ENV_Rock_` | 蓝灰矿物面与少量刻痕 |
| `ENV_Flower_` | 花瓣和花心 |
| `ENV_Foundation_` / `ENV_Recess_` | 平台厚度与克制的石缝底色 |

运行时三阶光照和深蓝灰轮廓由主工程统一应用。几何中的线性 `COLOR_0` 直接参与材质计算，不因 Godot 导入材质的 `vertex_color_use_as_albedo` 标记关闭而丢弃树冠颜色；当前 GL Compatibility 的色域处理见 [材质说明](materials.md)。地面石板以自身倒角、浅色接缝和刻痕呈现边界；边框、植物和岩石适合约 1 设计像素的轮廓。素材没有内置重复轮廓网格。角色材质的独立性与退场释放顺序保持主工程现有契约。

## 坐标与空间

玩法继续使用 480 × 800 逻辑坐标和 `x=36..444`、`y=156..624` 反弹边界。每米 50 逻辑像素，正交相机仍位于 `(0, 14, 12)`，保持纵向 16 米。

```gdscript
const PITCH_LENGTH = 18.439088914585774
const SIN_PITCH = 14.0 / PITCH_LENGTH
const COS_PITCH = 12.0 / PITCH_LENGTH

static func game_to_world(point: Vector2, height: float = 0.0) -> Vector3:
    return Vector3((point.x - 240.0) / 50.0, height,
        (point.y - 400.0) / (50.0 * SIN_PITCH) + height * COS_PITCH / SIN_PITCH)
```

Blender 坐标对应 `(Godot X, -Godot Z, Godot Y)`。石板顶面保持高度 0；厚边框和角块放在反弹区域外。猎人台阶继续读取 `manifest.json` 的主体中心高度，沿用逻辑点 `(240, 678)` 的投影补偿。中间标题、猎人和操作区保留空白，前景植被仅位于外侧。

## 重建与验证

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python art/source/build_environment.py
/Applications/Godot.app/Contents/MacOS/Godot --headless --editor --path . --import --quit
```

Blender 命令依次烘焙 atlas、生成模型、保存源场景、导出 GLB，并输出纵向与近景预览。Godot 导入以完整工程统一执行，之后检查新的角色、界面和统一材质。

本轮已检查 7 个源网格、32,376 三角面、3 个风动根节点和 7,498 处贴图 UV；全部位于各自 atlas 分区。将植物三角形按实际相机投影裁剪至玩法矩形，交叠数为 0。GLB 重新导入 Blender 后仍为 7 个网格和 32,376 三角面，所有有贴图的导出材质面均含 `NORMAL`、`COLOR_0` 和 `TEXCOORD_0`。

两个 Blender 预览已在输出尺寸下查看，用于检查构图、几何与纹理。最终颜色、轮廓、光照、反弹预览和整场输入以 Godot 统一导入后的原生运行截图及测试为准。
