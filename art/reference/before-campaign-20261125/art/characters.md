# 回响遗迹 · 绘本角色与弹弓姿态

主角、芽灵、苔石守卫、岩王、木桶与石障碍均由 SVG 路径手工绘制，来源为 `code-drawn, no image model`。主角保留橘色帽兜、青蓝外衣、披风和挎包；怪物分别以叶耳芽冠、苔石甲、树冠与琥珀心核表达身份。木纹、石痕与衣褶直接进入画稿。

## 画布与锚点

| 素材 | 作者画布 | 锚点 | 正式 PNG／姿态 |
| --- | --- | --- | --- |
| 主角 | 160×192 | (80,108)，脚点 (80,174) | 480×576；idle、draw_half、draw、release |
| 芽灵 | 128×128 | (64,64) | 384×384；idle、blink |
| 苔石守卫 | 128×128 | (64,64) | 384×384；idle、blink |
| 岩王 | 128×128 | (64,64) | 384×384；idle、blink |
| 木桶 | 128×128 | (64,64) | 384×384；idle |
| 石障碍 | 64×128 | 由墙矩形定位 | 64×128；1× 九宫格 |

角色 SVG 与作者脚本位于 [storybook](source/storybook/)；正式帧、锚点及缩放由 [manifest.json](../assets/illustration/manifest.json) 定义。主角显示倍率为 0.55，画布约 88×106 设计像素；普通怪与岩王由规则半径决定显示大小。PNG 的 3× 像素不会改变逻辑锚点。

## 姿态与状态

[ArenaView](../scripts/arena_view.gd) 为每个角色创建 `holder → Pose → PaintedBody(Sprite2D)`。身体围绕固定 pivot 定位，呼吸、轻摆和受击由 2D 变换表达；主角脚点补偿保持落脚位置。

首页主角使用 `idle`。蓄力时，力度低于 0.58 使用 `draw_half`，达到 0.58 使用 `draw`；发射后的 0.36 秒使用 `release`。四张画稿保持相同锚点和脚点，手臂、皮兜与两条皮筋随姿态改变。输入层仍负责蓄力和松手发射，画稿切换不改变伤害或弹道。

芽灵、守卫与岩王的 `blink` 只改变眼睑，保持身体对齐。冰封时停止呼吸与眨眼，灼烧、冰封、命中闪亮和岩王核心状态通过独立 2D 状态材质呈现。受击压缩持续 0.14 秒；死亡在 0.3 秒内缩小、上飘、淡出后释放角色节点。生命和状态文字使用项目内原 Noto 字体。

暂停和模态面板将表现 delta 设为零，姿态时钟、死亡动画及相关特效同步冻结。角色位置和碰撞来自规则数据。

## 石障碍九宫格

`pillar.png` 必须保持 1×，运行节点为 `NinePatchRect`，位置与尺寸直接取关卡墙矩形。左右边距各 8 像素、上下边距各 12 像素，完整保留上下端帽，中段随墙高度伸展。这个倍率是端帽与作者坐标的契约，不随其他精灵改为 3×。

## 重建与验收

```sh
art/.venv/bin/python art/source/storybook/paint_hero.py
art/.venv/bin/python art/source/storybook/paint_creatures.py
art/.venv/bin/python art/source/storybook/rasterize.py
```

作者母稿、PNG 尺寸与出处见 manifest；姿态接触点、实际游戏尺寸和状态表现由原生画面核对。当前检查与试玩记录统一见 [VERIFICATION.md](../VERIFICATION.md)。
