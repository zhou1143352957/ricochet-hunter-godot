# 夜市实体场景制作链路

当前制作链路为本地 GPT 生图 → [Tripo Studio 国际站](https://studio.tripo3d.ai/) → 本机 Blender → Godot。生成图片用于独立资产设计，场景由实体网格、材质和灯光组成。

## 已核对的接入方式

- 当前网页入口为 [国际站生成工作台](https://studio.tripo3d.ai/zh/workspace/generate)。2026-11-28 已实际打开并核实登录状态，页面显示 26,600 积分。
- 国际站网页提供 DCC Bridge 入口；实际页面链接到 [官方 Bridge 指南中心](https://tripo3d.ai/zh/blog/tripo-dcc-bridge-guide-hub)，其中列出 Blender 4.1+ 的安装指南。本次切换没有测试模型导出或 Bridge 传输，权限以国际站实际任务的导出结果为准。
- 历史 CLI 核实：[国内 Tripo CLI 官方说明](https://developers.tripo3d.com/zh/docs/cli)；本机已安装 `tripo-cli 0.11.4`，Node 为 `v23.10.0`，此前登录区域为 `cn`。本次切换是 Studio 网页制作入口变更，后续网页任务使用国际站登录态。
- CLI 使用开发者 API 额度；Studio 网页积分与 API 积分分开。设备登录由用户在官方网页授权，密钥通过 CLI 写入本地，不在聊天或项目文件中保存。
- 后台 Blender `5.3.0` 可运行本地 Python 脚本；当前实时 Blender MCP 插件尚未连接。离线 `.blend` 制作与实时编辑器控制分别记录状态。

## 第一批资产契约

| 资产 | GPT 提示词 | 名义尺寸，宽×深×高 | 交付三角数目标 |
|---|---|---|---|
| 营地门 | `prompts/camp-gate.txt` | 3.4×1.25×3.6 m | 12,000–18,000 |
| 外围店铺 | `prompts/market-shop.txt` | 3.6×2.4×3.2 m | 10,000–16,000 |
| 铜灯笼 | `prompts/bronze-lantern.txt` | 0.44×0.44×0.78 m | 1,500–2,500 |

每张图只包含一个完整物件，采用浅中性背景与柔和照明。实际传入获批的 `open-battle-v4.png` 和 `slot-machine-v1.png` 作为整体风格与铜漆材质参考。查看实际输出后，才进入 Tripo；不将整张战场插画交给图生模型重建。

## 本地 GPT 生图

项目入口已支持明确提示词、版本化文件名、重复参考图参数与尺寸。参考图模式调用原装 imagegen CLI 的图片输入接口；使用现有配置中的凭证，仅通过子进程环境传递。失败直接暴露。

从项目根目录生成营地门：

```sh
uv run --offline --quiet --with openai==3.60.0 --with pillow==13.0.0 \
  python art/source/nightmarket/generate_locked_art.py \
  --prompt-file art/source/nightmarket/environment-v3/prompts/camp-gate.txt \
  --filename camp-gate-v3.png \
  --reference art/direction/slot-redesign-20261127/concepts/open-battle-v4.png \
  --reference art/direction/slot-redesign-20261127/concepts/slot-machine-v1.png \
  --size 1024x1024
```

请求模型为既有 `gpt-image-2.5-flare`。实际尺寸以 Pillow 读取结果为准；bundled CLI 不暴露原始响应，来源记录中的 `response_model` 为不可观察，不把配置值当作供应商响应验证。成功记录追加至 `art/source/nightmarket/generation.json`，不覆盖旧图片或记录。

## Tripo 与 Blender

将已检查的独立参考图提交至国际站生成工作台，按实际页面明确选择模型版本、PBR 与纹理规格，保留 Tripo 原始模型、任务参数和实际费用记录。2026-11-28 打开的国际站工作台默认显示 `H3.5 预览版`；本次只完成入口切换，没有提交新生成任务。

Blender 接收实际生成的 GLB，先核对材质、纹理、网格、轴向、米制尺度与底部原点，再清理和组装。密集原始网格与交付版本分别保留；地形石板、相机和环境灯光由同一作者场景制作。重复店铺和灯笼复用模型。

运行接入按 `art/source/nightmarket/prompts/blender-environment-v2.txt` 的原生 Godot 路径执行，并检查二维角色脚点、接触阴影、暂停和六波混战。当前 `ArenaView.setup()` 仍通过 `Sprite2D` 加载 `plaza.png`，没有现成的三维环境路径；接入时需创建正式的 `SubViewport + Camera3D + GLB` 表现模块，并同步修改运行清单、`prepare_assets.py` 的背景发布和 `verify_assets.py` 的背景检查。图片、单件模型或 Blender 静帧都不能代替整场景运行验收。

## 本阶段状态

本地 CLI 与 GPT 图片输入已经跑通，三件已查看的源图可进入 Tripo：

| 源图 | 实际返回尺寸 | 模式 | 源图检查 |
|---|---|---|---|
| `../raw/camp-gate-v3.png` | 1254×1254 | RGB | 完整门洞、独立柱脚、红漆与铜饰 |
| `../raw/market-shop-v3.png` | 1536×1024 | RGB | 完整单件店铺、侧墙和瓦顶结构 |
| `../raw/bronze-lantern-v4.png` | 1254×1254 | RGB | 浅灰背景、未点亮纸面、完整吊环与灯架 |

灯笼 v3 的黑背景和琥珀光晕不符合源图要求，保留原图并用 `prompts/bronze-lantern-v4.txt` 进行定向修正。修正实际传入两张获批风格图与灯笼 v3，调用成功，耗时 40.9 秒。源图检查和并排预览保存在 `review/source_qa.json` 与 `review/source-kit-v3.png`；这只证明源图已检查，不是模型或运行验收。

三件资产的官方 CLI dry-run 曾通过，显式 API 模型版本为 `v3.1-20260211`，每件预计 40 API 积分；没有创建 API 模型任务。2026-11-27 重新核实，国内开发者账单和 `tripo balance --json --no-open` 均为可用 0、冻结 0；用户确认新注册赠送的 300 积分属于国内 Studio 网页端。官方开发者首页 FAQ 明确两套计费独立。

## 当前国际站状态

2026-11-28 按用户要求切换至 `https://studio.tripo3d.ai/`，实际活动页为 `https://studio.tripo3d.ai/zh/workspace/generate`，账号已登录，积分显示 26,600。网页可以访问图片上传和模型生成设置。本次未生成模型，模型导出和 Bridge 传输权限尚未实测。

后续制作使用国际站；国际站任务单独保存来源和费用，国内任务的域名、积分及模型记录保留原始事实。

## 国内 Studio 历史制作记录

用户已明确授权操作自己的 Tripo 网页，生成完成后导入此项目。网页已用 `../raw/camp-gate-v3.png` 创建一次营地门，选择可见的 `v3.1 – 最高质量`、超清/增强几何、4K 贴图和 PBR，实际扣除 55 积分，余额 300 → 245。原任务已完成，网页观察到 1,922,344 个 Triangle 面和 1,023,996 个顶点；未观察到后端任务 ID 或带日期的模型版本，这些字段保持 `null`。

- 原任务：[营地门](https://studio.tripo3d.com/workspace/generate/55e24768-46b2-4bb0-98be-b952ef3a588f)。沿同一任务下载，不重复提交。
- 实际来源、参数、费用和导出限制：`tripo-studio/camp-gate-v3/metadata.json`。
- 实际三维网页预览：`review/tripo-studio-camp-gate-v3-front.png` 和保留原图后的近裁剪图。

当前账号的 GLB 4K、GLB 512 和 OBJ 512 正常导出按钮均弹出“升级解锁多格式导出，3D 资产即导即用”，没有下载模型文件。格式菜单没有单独的原始下载入口。官方页面将 DCC Bridge 列为付费套餐权益；插件未安装，也未测试实际发送。网页专业版连续包月当时显示首周 ¥33.75、此后自动续费 ¥135/月；未购买任何订阅或充值。店铺与灯笼尚未提交，245 积分保留。

该国内任务因带贴图模型导出权限而无法下载，其阻碍不作为国际站权限结论。后续从国际站取得正式可下载的源模型后，再进行 Blender 清理、统一材质与尺度、组装及最终 Godot 接入。网页截图保留为预览证据。

## Blender 地面源阶段

当前可检查源资产为 `plaza-structure-v9.blend` 与 `plaza-structure-v9.glb`，由 `build_plaza_structure.py` 实际构建。旧 v7/v8 和对应材质、图片、QA 均保留；v7 的美术被用户否定，v8 是法线与苔藓尺度修正前的中间预览。

地面为 935 块实体旧青石，其中 271 块含实际雕刻的分叉细裂纹。铺装沿不均匀采样点的 Delaunay 剖分合并角形板片，保留缺角和少量真实断裂。石板厚度 0.12 m，真实接缝约 0.012–0.020 m；轮廓有小幅侵蚀与圆角，0.008–0.012 m 的上肩使用两段弯曲过渡，石面有毫米级缓慢起伏。按表面角度划分裂纹处的角点法线，圆润肩部保持连续光照。色差、局部磨损与裂纹暗部使用同一 `Weathering` 顶点颜色属性，导出为真实 RGB `COLOR_0`。

石材使用实际 GPT 编辑生成的 `../raw/stone-surface-v5.png`，苔藓使用 `../raw/moss-surface-v5.png`；两张实际返回 1254×1254 RGB，分别以旧 v4 表面为编辑目标，实际传入获批开放混战图和老虎机材质图共三张输入。提示词在 `prompts/stone-surface-v5.txt` 与 `prompts/moss-surface-v5.txt`，来源在 `../generation.json`。请求模型为既有 `gpt-image-2.5-flare`，原装 CLI 不暴露响应模型，因此 `response_model=null`。

法线与粗糙度图从这些实际石质层理、细裂纹和苔藓叶簇中提取，分别与同一底色 UV 对齐；石材重复尺度为 0.88 m，苔藓为 0.36 m，六张图均为内嵌 1254×1254 RGB PNG。粗糙度通过图像绿色通道导出，不再使用一整场相同的常量。全部材质不透明、metallic=0、emission=0，使用同一场景光源。

苔藓直接取全部实际石板轮廓之外的空间，经约束 Delaunay 剖分形成一个连续实体网络，覆盖全部内部接缝与交汇处，删除旧版断续胶囊与交点圆饼。根部 z=-0.028 m，土层顶部 z=-0.026 m，根部埋入 2 mm；苔藓表层在石顶以下 1.5 mm，叶簇细节由对应法线图表达。狭长缝隙的基面保持平面，以避免在瘦长三角形上采样非线性高度导致意外陡面；这不改变真实的填缝体积。

源检查 `review/plaza-geometry-v9-qa.json` 验证：苔藓仅一个连通网格；1,902 条内部缝段的沿边采样与交点共 6,658 个覆盖样本，没有漏填；苔藓全部顶点与面中心共 62,151 个样本，没有被石板覆盖。各网格无非流形边、几何退化、UV 退化或反向角点法线。法线逐角点判断，避免平均值掩盖裂纹尖角的错误。

当前导出为 155,040 个三角形、21,353,336 bytes、三种材质 primitive。`verify_plaza_export.py` 已对实际 v9 GLB 二进制执行检查，结果在 `review/plaza-glb-v9-qa.json`：所有索引、位置、法线、UV、顶点色及六张内嵌贴图连接通过。相机保持 55°、1600×900，1.7 m 人物投影约 82 px；六个锚点最大误差约 0.000145 px，Godot KEEP_HEIGHT size 为 10.70209658 m。

三张审查图由同一作者场景和 Cycles 32 samples 渲染：`review/plaza-structure-v9.png`、`review/stone-moss-closeup-v9.png`、`review/stone-moss-oblique-v9.png`。沿用暖左上主光、冷色环境光和 exposure=0.35；近景与斜视仅改变渲染相机，不保存回作者场景。相机与输出记录在 `review/plaza-render-v9-qa.json`。

可复现当前构建与检查：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 \
  --python art/source/nightmarket/environment-v3/build_plaza_structure.py -- \
  --stone-image art/source/nightmarket/raw/stone-surface-v5.png \
  --moss-image art/source/nightmarket/raw/moss-surface-v5.png

python3 -B art/source/nightmarket/environment-v3/verify_plaza_export.py \
  art/source/nightmarket/environment-v3/plaza-structure-v9.glb \
  --source-qa art/source/nightmarket/environment-v3/review/plaza-geometry-v9-qa.json \
  --report art/source/nightmarket/environment-v3/review/plaza-glb-v9-qa.json

/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python-exit-code 1 \
  --python art/source/nightmarket/environment-v3/render_plaza_reviews.py -- \
  --scene art/source/nightmarket/environment-v3/plaza-structure-v9.blend \
  --output-dir art/source/nightmarket/environment-v3/review
```

地面是源资产审查阶段，完整夜市构图和正式游戏三维背景尚未完成。国内 Tripo 网页生成的营地门尚未下载，v9 还没有 Tripo 建筑，也尚未接入游戏；当前正式游戏仍使用 PNG。后续模型制作入口已切换至国际站。完整模型组装后按原生 `SubViewport + Camera3D + GLB` 一次替换，并同步修改 `arena_view.gd`、`art.json`、`prepare_assets.py` 和 `verify_assets.py`，验证二维角色脚点、接触阴影、六波混战、暂停、重开与帧率。Blender World 不随 GLB 导出，Godot 必须匹配环境光。当前浏览器活动已结束，没有待用户接管请求。
