# 回响遗迹 · 手绘 3D 森林遗迹

场景使用暖灰青石板、苔痕、木纹、宽叶蕨丛与层叠远林。顶部两侧各由三个大小、高低不同的叶簇构成，暖黄绿亮面和青绿暗面之间绘有成组叶形笔触，边缘保留明确叶片轮廓。战场仍由真实 3D 地面、石框和角色构成；参考图用于决定颜色、材质细节与空间层次。远林画稿只占顶部远景带，中央石板画稿进入正式地面 UV 材质。

## 原创画稿与生产文件

| 文件 | 内容 |
| --- | --- |
| [courtyard-stones-v1.png](../output/imagegen/courtyard-stones-v1.png) | 1024 × 1536 原创石板母稿，水粉色面、磨边与苔缝 |
| [distant-forest-v1.png](../output/imagegen/distant-forest-v1.png) | 1536 × 1024 原创层叠远林母稿 |
| [slingshot-courtyard.txt](source/prompts/slingshot-courtyard.txt) | 石板生成提示词 |
| [slingshot-distant-forest.txt](source/prompts/slingshot-distant-forest.txt) | 远林生成提示词 |
| [build_environment.py](source/build_environment.py) | 母稿裁切、图集组装、共边地面、3D 装饰、导出与预览 |
| [environment.blend](source/environment.blend) | Blender 5.1.1 编辑源及 480 × 800 纵向构图相机 |
| [environment_atlas.png](source/environment_atlas.png) | 唯一 2048 × 2048 sRGB 图集，16 个画稿分区 |
| [environment.glb](../assets/models/environment.glb) | Godot 正式环境，图集 PNG 内嵌 |
| [environment.png](previews/environment.png) | Blender 480 × 800 构图预览 |
| [environment-detail.png](previews/environment-detail.png) | Blender 960 × 720 材质近景 |
| [environment-canopy-comparison.png](previews/environment-canopy-comparison.png) | 原顶部冠层与新增叶簇的 480 像素构图对照 |

两张母稿由本机配置的 `gpt-image-2.5-flare` 生成并经过视觉检查，其余材质用可编辑的明确笔触和色块绘制。所有素材均为本项目原创。地面生成器直接使用石板母稿，已移除原来的程序化石板绘制路径；地面与入口采用同一母稿的不同区域。

## 资源与结构

| 项目 | 实测结果 |
| --- | ---: |
| GLB | 5,365,792 字节 |
| 三角面 | 19,954 |
| 合并网格 | 14 |
| 材质 surface | 22 |
| 共享源材质 | 17 |
| 内嵌图片 | 1 张，2048 × 2048 |
| 图集分区 | 16 |
| 地面拓扑分区 | 18 |
| 树木 | 8 组，30 个冠层体；顶部另有 12 片轮廓叶 |
| 苔石 / 蕨丛 / 蘑菇 | 10 / 12 / 12 |
| 断柱 / 小花 | 4 / 6 |
| 风动根节点 | 3 |

18 表示共边地面的作者拓扑分区，画稿中石块数量由母稿决定。图集按 RGBA8 解码约 16 MiB，完整 mip 链约 21.33 MiB；实际显存与阴影成本由 Godot 导入和运行时测量确定。生成器限制为 20,000 三角、14 网格及 24 个 surface，本轮三角面余量为 46。

新增顶部叶簇只使用原图集底部空白的 `canopy=(1264,1920,2032,2032)` 分区。原 15 个分区及其顺序均保留，地面母稿、远林母稿与水道 UV 不变；`water=(624,1472,912,1888)` 的实际内缩 UV 范围为 u=625/2048..911/2048、v=161/2048..575/2048。顶部叶簇和轮廓叶继续合并在原树冠网格内。

| 网格 | 用途 |
| --- | --- |
| `EchoRuinsSharedGround` | 石板、林地、入口与猎人落脚区的同层共边地面 |
| `RuinLowStoneFrame` | 倒角低石框与中央入口 |
| `BrokenForestColumns` | 四根断柱、磨边与苔色 |
| `ForestWarmWood` | 加粗树干、枝杈、外露渐细树根和旧木 |
| `ForestPaintedCrowns` | 24 个侧树冠、6 个顶部叶簇与 12 片轮廓叶，共 6,216 三角和 3 个 surface |
| `MossBoundaryRocks` | 十块苔石 |
| `FernLeafClusters` | 十二丛有主脉的宽叶和细分蕨叶 |
| `FlowerHeads` | 六朵奶油色野花 |
| `WoodlandMushrooms` | 十二株蘑菇 |
| `ForestSideWater` | 两条真实窄水道，运行时使用水流 Shader |
| `ForestSlantLight` | 单个低透明暖斜光面 |
| `DistantForestPainting` | 朝向相机的顶部远景画稿，屏幕 y=-10..151 |
| `OverheadCanopyShadowLeaves` | 二十片只投影叶面，在 Godot 设置为 `SHADOWS_ONLY` |
| `ForestEdgeSoil` | 地面外围侧壁 |

总根为 `EchoRuinsEnvironment`。树冠、蕨叶与花分别由三个 `Wind_` Empty 控制轻风。水与斜光只读显式 `flow_clock`，与游戏时钟共同暂停。远林使用同一图集的不受光材质；斜光使用本地 0..1 UV 渐隐。其余画稿通过唯一运行 `UVMap` 读取图集，所有 GLB surface 只导出 `TEXCOORD_0`。

Godot 日光采用暖色、较低能量和斑驳叶影；保留 `shadow_bias=0.1`、`shadow_normal_bias=1.0`，避免地表自阴影纹。动态角色仍使用独立材质与同步释放记录的生命周期管理。

## 地表、落脚与构图

所有地表顶点高度为 0。相邻矩形边插入共同角点，再由统一顶点字典连接三角扇，战场、林地、入口与猎人石区为一个共享拓扑圆盘。石缝来自画稿，没有第二层地面或独立石阶。

玩法矩形保持 x=36..444、y=156..624，每米 50 设计像素。外侧地面覆盖 x=±6.4 米、屏幕 y=-10..824。猎人落脚区 2.10 × 1.10 米，经入口接到战场；最终 Hunter `center_y=0.8275567034262324`，乘模型比例 0.95 后为 0.7861788682549208 米，地面锚点 z=7.99682005601114。落脚区与 manifest 和逻辑位置 (240, 678) 一致。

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

在项目根目录执行：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --threads 4 --python-exit-code 1 --python art/source/build_environment.py -- --ground-art output/imagegen/courtyard-stones-v1.png --distant-art output/imagegen/distant-forest-v1.png
```

可用 `--ground-art` 与 `--distant-art` 指定作者母稿；默认输入就是上表两张正式图片。本轮命令显式传入原两张母稿。图集组装由本机 bundled Python 与 Pillow 执行，生产模型、可编辑源与两张预览均已成功生成，Blender 退出 0。日志见 [environment-canopy-build.log](previews/environment-canopy-build.log)。

本轮环境源检查确认地面为 84 顶点、158 面、241 条边，其中 233 条内部共享边、8 条外边；顶点同高、没有内部开口，完整覆盖面积约 281.20137 平方米。断柱、木头、树冠、苔石、蕨叶、花与蘑菇在玩法矩形和扩展 4 像素矩形内交叠面积均为 0；石框地上可见部分没有进入玩法矩形。新增顶部叶簇的投影范围为 y=31.42069..92.97456，中央标题矩形内交叠面积为 0；远林仅覆盖顶部 y=-10..151。六个新增叶簇各有 120 三角，十二片轮廓叶各有 10 三角；图集 UV 均留在对应画稿分区，斜光单独保留其作者 0..1 UV。

本轮环境源检查结果见 [environment-canopy-source-qa.json](previews/environment-canopy-source-qa.json) 与 [environment-canopy-source-qa.log](previews/environment-canopy-source-qa.log)，只读 Blender 检查退出 0。原角色与地表综合记录仍见 [slingshot-source-qa.json](previews/slingshot-source-qa.json)。

独立 GLB 与像素检查均退出 0，见 [GLB QA](previews/environment-canopy-independent-glb-qa.json)、[GLB 日志](previews/environment-canopy-independent-glb-qa.log)、[图集 QA](previews/environment-canopy-independent-atlas-qa.json) 和 [图集日志](previews/environment-canopy-independent-atlas-qa.log)。非改造树冠的 13 个网格、19 个 surface 的全部顶点属性与保持绕向的三角内容精确一致，18 个节点的变换和层级一致；花蕊 surface 只有三角记录行顺序重排，原三角索引集合完全一致。地面、水道和远林连原始索引顺序都一致。新增画稿改变 86,016 个像素，全部位于 `canopy` 分区，旧 15 区和区外像素差异为 0；GLB 内嵌 PNG 与当前图集也完全一致。原始 glTF 的 V 以图片顶部为原点，水道 UV 范围为 (0.30517578125,0.71923828125)..(0.44482421875,0.92138671875)，与上文 Blender V 互为翻转，导出前后水道数据均保留。

Blender 预览用于核对几何、画稿映射和构图，最终颜色、轮廓与运行时表现须由主流程的 Godot 原生画面验收；原生验收记录以 `VERIFICATION.md` 为准。
