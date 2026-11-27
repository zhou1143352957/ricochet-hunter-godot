# 回响遗迹 · 手绘 3D 环境

环境采用本项目原创的森林遗迹：低矮青灰石框围住 18 块错缝大石板，上下外角与两侧分组种植圆润叶团树，外围保留断柱、苔石、旧木、宽叶与少量奶油色野花。中央的大色面与细石缝保持清楚，裂隙、磨亮边和苔痕集中在少量边缘石板。

几何是真正的 3D 模型，颜色来自可编辑的原创手绘 UV 图集；实时光照由 Godot 表达。没有照片、随机颗粒、密集波纹、透明碎叶、重复轮廓壳或旧版砂路与蓝瓦屋。

## 文件与资源预算

| 文件 | 内容 |
| --- | --- |
| [build_environment.py](source/build_environment.py) | 14 个手绘画布、共边地面、原创几何、合并、GLB 导出与预览 |
| [environment.blend](source/environment.blend) | Blender 5.1.1 编辑源，保存 480 × 800 纵向构图相机 |
| [environment_atlas.png](source/environment_atlas.png) | 单张 1024 × 1024 sRGB 手绘 atlas |
| [environment.glb](../assets/models/environment.glb) | Godot 使用的唯一生产环境，PNG 图集内嵌 |
| [environment.png](previews/environment.png) | 480 × 800 环境构图预览 |
| [environment-detail.png](previews/environment-detail.png) | 960 × 720 石板、树冠、断柱与花叶近景 |

| 项目 | 实测结果 |
| --- | ---: |
| GLB | 899,440 字节 |
| 三角面 | 11,290 |
| 维护网格 | 9 |
| 基础材质面 | 14 |
| 共享材质 | 12 |
| 内嵌图片 | 1 张，1024 × 1024 |
| 手绘画布分区 | 14 |
| 战场大石板 | 18 块 |
| 叶团树 | 8 组，24 个真实叶团体 |
| 断柱 | 4 根 |
| 风动根节点 | 3 个 |

贴图按 RGBA8 解码约 4 MiB，含完整 mipmap 约 5.33 MiB。运行时实际格式、日光阴影与局部轮廓成本由 Godot 导入和原生测试确定。

| 网格 | 内容 |
| --- | --- |
| EchoRuinsSharedGround | 真正共边的石板、林地、入口石条与猎人石区 |
| RuinLowStoneFrame | 低矮实体石框、柔和双段倒角与中央入口 |
| BrokenForestColumns | 宽缓石材刻痕、磨边与不同断面的四根断柱 |
| ForestWarmWood | 树干、枝杈和两段旧木，顺向木纹与端面 |
| ForestPaintedCrowns | 圆润叶团、平滑法线与少量宽色区 |
| MossBoundaryRocks | 六块苔石与安静的材质明暗 |
| FernLeafClusters | 六簇厚实宽叶与简单叶脉 |
| FlowerHeads | 六朵五瓣花、短茎与金色花心 |
| ForestEdgeSoil | 地面外围侧面，不增加第二层顶面 |

总根为 EchoRuinsEnvironment。ForestPaintedCrowns、FernLeafClusters、FlowerHeads 分别位于 Wind_CedarCrown、Wind_Fern、Wind_Flower 下；仅三个 Empty 使用 Wind_ 前缀，子网格不会重复命中风动。GLB 不包含相机、灯光、脚本、骨骼或碰撞。

## 手绘材质

| 用途 | 主色与辅助色 |
| --- | --- |
| 林地 | #3A7D72、#244F50、#779E68 |
| 古石板 | #AABBB0、#718B86、#D5D9BD |
| 石框与断柱 | #668C94、#375A69、#7DAB68 |
| 木材 | #A66B46、#674B41、#DBAF76 |
| 小花与金属 | #EEE5C9、#E5B75D |

石材采用宽缓冷暖笔触、短而宽的裂隙、局部磨亮边和角部苔痕；安静变体没有裂隙、苔斑或重复的亮条。石缝由低对比的手绘边缘表现，不用几何缝隙或叠放暗线。叶团的宽色区顺着球面展开，木材有少量顺向木纹和端面圆纹，叶片有清楚的主脉。

图集承担主色，所有材质的 baseColorFactor 与 Pigment 线性顶点色均为白色，避免重复染暗。每个网格只有一层运行 UVMap，图片节点显式绑定该层；所有 14 个 GLB primitive 都包含 NORMAL、TEXCOORD_0、COLOR_0 与纹理，baseColorTexture.texCoord 为 0。

ENV_Frame 与 ENV_Architecture 前缀保留给局部石框和木石结构轮廓。地面、猎人石区、苔石、叶团与花叶使用独立的非建筑材质前缀，依靠体积、材质和实时光影辨认。

## 地表、落脚与构图

所有地表顶点高度为 0。矩形分区的角点会插入相邻边界，再以统一顶点字典和三角扇连接，错缝石板、林地、入口石条与猎人石区形成真正共享的拓扑，没有 T 接缝、内部开口、重叠顶面或独立石阶实体。

猎人石区为 2.10 × 1.10 米，面积 2.31 平方米，入口石条将它接到战场下缘。最终 Hunter 的 center_y 为 0.812038571798917 米，乘 model_scale 0.95 后为 0.7714366432089711 米；由逻辑位置 (240, 678) 得到地面锚点 z=7.9841838631146125。石区顶面与真实足底同为 0，几何中心与 manifest 保持一致。

玩法矩形保持 x=36..444、y=156..624，每米 50 设计像素。外侧地面覆盖 x=±6.4 米、屏幕 y=-10..824，四周在界面下连续铺底。树冠重点放在上下外角，侧边植被、断柱与苔石按疏密分组排列；中央留给敌人、弹道和数值。

```python
SIN_PITCH = 14 / math.sqrt(340)
COS_PITCH = 12 / math.sqrt(340)

def world_location(x, z, height=0.0):
    return (x, -z, height)

def z_for_screen(screen_y, height=0.0):
    return ((screen_y - 400) / (50 * SIN_PITCH)
            + height * COS_PITCH / SIN_PITCH)

def project_blender_vertex(point):
    return (240 + 50 * point.x,
            400 + 50 * (-point.y * SIN_PITCH - point.z * COS_PITCH))
```

## 重建与验证

脚本先用本机已验证的 bundled Python 与 Pillow 绘制图集，再由 Blender 建模、打包纹理和导出。编辑源与预览均位于被 .gdignore 排除的 art/，运行时只有一套生产环境。

在项目根目录执行：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --python-exit-code 1 --python art/source/build_environment.py
```

已确认脚本语法正确，Blender 导出及两张预览均成功，退出状态为 0；已实际查看两张输出。GLB 的命名、预算、唯一 UV0、法线、白色顶点乘色和单图集结构已通过只读检查。

独立只读验收已通过，Blender 退出状态为 0：

- 源地面为 84 顶点、158 面、233 条共享边、8 条外边；所有顶点高度为 0，内部开口和重叠三角为 0，完整矩形覆盖面积约 281.20137 平方米。
- 猎人石区面积约 2.31 平方米，入口连接石条约 3.22072 平方米；将角色最终中心高度代入实际相机后，石区投影中心 y=677.999997，符合逻辑位置 y=678。
- 断柱、木头、树冠、苔石、宽叶与花的全部三角在玩法矩形和扩展 4 个设计像素的矩形内，面积交叠均为 0。
- 石框位于地面上的可见部分与玩法矩形交叠为 0。原始封闭框体有约 1151.73 平方像素的二维交叠，全部来自 Z≤0、被地面遮住的地下底面；验收按真实可见部分裁剪。
- 所有源 UV 均位于对应手绘画布分区，图集只绑定运行 UV0。源文件、GLB 和重新导入 Blender 后均为 11,290 三角、9 网格、14 个基础材质面。

本机只读脚本为 /tmp/echo-handpaint-environment-verify.py，完整结果为 /tmp/echo-handpaint-environment-verify-report.json。

整合后已在 Godot 4.7.2 GL Compatibility 统一导入本轮模型，退出 0。最终 `game-*.png` 来自真实原生渲染：日光、手绘石板、猎人落脚、树冠边界与动态角色状态均已查看；没有地面叠层闪烁或装饰遮挡战场。材质生命周期 251 项、原生整场 83 项检查全部零失败。Blender 预览用于核对几何、材质与构图；原生检查和正常窗口试玩记录见 `VERIFICATION.md`。

