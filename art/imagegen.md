# 历史出图实验来源

2026-11-25 曾使用用户配置的 `gpt-image-2.5-flare` 服务，通过 `imagegen` 技能附带 CLI 生成石板与远林画稿。这两张实验稿已退出正式美术，保留用于追溯来源：

| 实验稿 | 尺寸 |
| --- | --- |
| [courtyard-stones-v1.png](../output/imagegen/courtyard-stones-v1.png) | 1024×1536 |
| [distant-forest-v1.png](../output/imagegen/distant-forest-v1.png) | 1536×1024 |

原提示词与批次输入保存在 [prompts](source/prompts/)。实验图片、历史模型及制作记录由 `.gdignore` 排除，正式运行脚本不读取这些图片。

当前背景、主角、全部怪物和元素画稿来自 [storybook](source/storybook/) 的 SVG 路径手工绘制，来源声明为 `code-drawn, no image model`。运行清单为 [assets/illustration/manifest.json](../assets/illustration/manifest.json)，当前素材与使用约定见 [美术标准](CARTOON_DIRECTION.md)、[环境](environment.md) 和 [角色](characters.md)。
