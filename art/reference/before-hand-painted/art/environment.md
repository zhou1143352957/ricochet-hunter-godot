# 低多边形森林哨站场地

本轮将铺满战场的浅色石板网格替换为连续明绿草地、自然弯曲的浅砂路、低矮浅石墙和一块猎人落脚石区。外围采用切面针叶树、层叠浅岩壁、少量厚草叶与奶油色野花，右下角加入原创蓝瓦木石哨站。比例与材质关系参考用户提供的休闲手游截图，几何、纹理和建筑均为本项目原创。

地表使用宽缓色差；针叶树和岩壁通过有限切面、干净法线与运行时日光表达体积。没有照片、高频噪点、密集刻纹、预烘光照或重复轮廓壳。

## 资源与预算

| 资源 | 内容 |
| --- | --- |
| [build_environment.py](source/build_environment.py) | 原创几何、共边地表、Blender atlas 烘焙、合并、导出与预览 |
| [environment.blend](source/environment.blend) | Blender 5.1.1 可编辑场景，保存标准纵向预览相机 |
| [environment_atlas.png](source/environment_atlas.png) | 单张 1024 × 1024 中性材质调制 atlas |
| [environment.glb](../assets/models/environment.glb) | Godot 使用的 glTF 2.0 资源，PNG atlas 内嵌 |
| [environment.png](previews/environment.png) | 480 × 800 构图预览 |
| [environment-detail.png](previews/environment-detail.png) | 960 × 720 蓝瓦、木石结构和地面近景 |

| 项目 | 最终数量 |
| --- | ---: |
| GLB 文件 | 609,256 字节 |
| 三角面 | 7,032 |
| 维护组网格 | 10 |
| 基础材质面 | 18 |
| 共享材质 | 16 |
| 内嵌图片 | 1 张，1024 × 1024 |
| 图片绑定 | 16 个，均引用同一张图片 |
| 针叶树 | 8 棵，24 层切面树冠 |
| 岩壁 | 6 组，18 层浅石台地 |
| 蓝瓦哨站 | 1 座，36 块实体瓦片与一条屋脊 |
| 风动根节点 | 3 个 |

RGBA8 解码贴图约 4 MiB，含完整 mipmap 约 5.33 MiB。实际纹理格式、阴影和轮廓绘制成本由 Godot 导入与原生采样确定。

| 网格组 | 三角面 | 基础材质面 | 内容 |
| --- | ---: | ---: | --- |
| ArenaMeadowAndTrail | 1,624 | 3 | 共边草地、砂路和猎人石区 |
| ArenaShallowFrame | 1,496 | 2 | 完整低矮浅石反弹边墙与小型金属角饰 |
| ArenaGroundSides | 12 | 1 | 薄暖土色地面侧壁 |
| PaleRockTerraces | 1,152 | 1 | 六组有限倒角的分层浅岩壁 |
| ForestPineTrunks | 192 | 1 | 八棵低面数暖棕树干 |
| WatchHutArchitecture | 572 | 4 | 木石哨站、蓝色门窗、木柱与门扣 |
| WatchHutBlueRoof | 776 | 1 | 实体瓦片、双坡屋面和屋脊 |
| FacetedEvergreenCrowns | 336 | 1 | 七至九边的三层针叶树冠 |
| MeadowGrassTufts | 480 | 1 | 外围十二簇厚草叶 |
| CreamWildflowers | 392 | 3 | 四簇短茎五瓣花与金色花心 |

导出总根保持 EchoRuinsEnvironment。FacetedEvergreenCrowns、MeadowGrassTufts、CreamWildflowers 分别挂在 Wind_CedarCrown、Wind_Fern、Wind_Flower 下；其网格名称不重复使用 Wind_ 前缀，避免运行时风动同时命中根和子网格。其余七组静态网格不包含相机、灯光、脚本、骨骼或碰撞。

## 地表拓扑与落脚位置

草地、砂路、猎人石区是同一张高度为 0 的地表网格。砂路左右边界、石区四边都使用真实共享顶点；通过分割邻接多边形建立材质区域，未叠放独立平面或石阶实体。

砂路宽度约 1.08–1.18 米，以宽缓数学曲线穿过场地，占玩法矩形面积的 14.17%。草色通过低频平滑函数在主色与少量相近颜色间变化，不叠加颗粒纹理。

猎人石区宽 1.85 米、深 0.74 米，面积为 1.369 平方米。当前 manifest 中心高度为 0.8764389225839357 米，乘运行时 model_scale 0.95 后为 0.8326169764547389 米；由逻辑点 (240, 678) 计算地面锚点 z=8.036624148753841。石区表面与角色真实足底同为高度 0。

石区材质使用 ENV_Ground_StoneThreshold，独立于低墙的 ENV_Frame_ShallowStone，避免建筑轮廓筛选给地表添加额外绘制。

## 材质与色彩

| 用途 | 主色 | 材质 |
| --- | --- | --- |
| 草地 | #25B57A | ENV_Grass_Surface |
| 砂路 | #EDD8B7 | ENV_Sand_Trail |
| 浅石墙与岩壁 | #CBC7B4 | ENV_Frame_ShallowStone / ENV_Rock_Terrace |
| 猎人石区 | #D6CEB9 | ENV_Ground_StoneThreshold |
| 木头 | #AC7145，局部 #754B37 | ENV_Architecture_WarmWood / ENV_Foliage_WarmTrunk |
| 蓝瓦 | #2B86D5 | ENV_Roof_BlueTiles |
| 金属 | #F3B84B | ENV_Architecture_GoldFittings |

所有基础材质均引用同一张 sRGB atlas，并显式绑定 UVMap。atlas 草地与纯色区接近白色；砂、石、木、瓦区仅有少量中性色带和宽木纹，实际色板储存在 Pigment 线性顶点色中。Blender 预览为 atlas × Pigment，导出的 baseColorFactor 保持白色，Shader 直接消费线性 COLOR_0；材质不重复染深，也不包含固定光照色阶。

GLB 的 COLOR_0 以归一化 UNSIGNED_SHORT 保存。实际草地绿色线性分量范围为 0.463233–0.468299，已验证为线性数据。所有 18 个导出材质面都有 NORMAL、TEXCOORD_0、COLOR_0 和 UV0 纹理。

ENV_Frame、ENV_Architecture、ENV_Building、ENV_Roof 前缀供主工程选择局部建筑轮廓；草地、砂路、猎人石区、岩壁和树冠依靠几何与投影表达。日光、阴影和宽缓漫反射由主工程原生画面标定，参见 [材质说明](materials.md)。

## 坐标与构图

玩法保持 480 × 800 逻辑坐标，完整反弹边界为 x=36..444、y=156..624。每米 50 设计像素，相机仍为 (0, 14, 12)，纵向正交跨度 16 米。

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

连续地表覆盖 y116..720，外围装饰留在玩法区外；顶部界面、章名和下方技能区保持清楚。右下蓝瓦屋实际投影为 x365.5..436.5、y661.728..715.878，避开猎人与元素按钮。

## 重建与验证

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 --python art/source/build_environment.py
```

本轮实际完成以下检查：

- Python 语法解析通过；Blender 烘焙、导出和两张预览输出成功，日志没有 Traceback 或 AssertionError。
- 地面共有 125 条草/砂共享边、10 条石区与草/砂共享边；内部开口边为 0，所有地表顶点高度为 0，石区面积与完整矩形占地一致。
- 所有 14,616 处源材质 UV 位于对应 atlas 分区，图集为单张 1024²。
- 所有树干、树冠、草叶、花、岩层和建筑三角形按实际相机投影裁剪到玩法矩形，交叠为 0；扩大四个设计像素后仍为 0，覆盖当前实际风动与相机运动余量。
- GLB 结构为 10 网格、7,032 三角、18 材质面、16 材质、1 图片；全部表面保留法线、UV0、线性顶点色和纹理，baseColorFactor 全白。
- GLB 重新导入 Blender 后仍为 10 网格、7,032 三角面。
- 两张预览已按输出尺寸实际查看，石区的共面黑块已消除，主场与右下建筑可辨。

数值验证输出位于本机 /tmp/echo-low-poly-environment-validation.json；验证脚本 /tmp/echo-low-poly-environment-verify.py 只读取源场景与 GLB。Godot 导入、材质生命周期、原生日光和整场试玩由主工程统一进行，本环境任务未启动 Godot。

