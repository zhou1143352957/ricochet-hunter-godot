# 回响遗迹背景音乐与音效

全部音频由本项目的 Python 脚本本地作曲与合成，没有下载素材、商业音乐或外部录音。背景音乐使用清楚的旋律、拨弦分解和弦与少量钟琴回应；战斗声采用柔和的木质弹拨、晶体泛音、轻风和低频冲击。

`ruins_music.wav` 是原创曲目 **Echoes Through the Leaves**：48 秒、16 个 4/4 小节、80 BPM、D major，包含笛主旋律、拨弦、柔和低音、暖衬底与钟琴。E-minor 过渡段回到 A 和弦，再接开头的 D 和弦。音符尾音和短房间回声按同一周期回卷，不在循环边界插入静音或淡出。

| 文件 | 对应声音 |
| --- | --- |
| `ruins_music.wav` | 48 秒原创森林遗迹背景音乐 |
| `forest_loop.wav` | 16 秒立体声轻风循环，四个稀疏的柔和音符 |
| `fire_launch.wav` / `fire_hit.wav` | 温暖的火焰掠过和短促冲击 |
| `ice_launch.wav` / `ice_hit.wav` | 清透的冰晶发射和命中 |
| `storm_launch.wav` / `storm_hit.wav` | 柔化的电流发射和脉冲命中 |
| `shatter.wav` | 分散落下的碎冰 |
| `melt.wav` | 冰火融爆的低频汽化声 |
| `explosion.wav` | 木桶破裂和低频爆炸 |
| `bounce.wav` | 轻量木质反弹声 |
| `hurt.wav` | 下行受伤提示 |
| `victory.wav` | 上行胜利和弦 |

音频为 22,050 Hz、16 位 PCM WAV；音乐和环境为立体声，其余为单声道。生成峰值控制为 0.5，运行时再降低音量。音乐文件为 4,233,644 字节，全部 14 个音频文件共 5,953,680 字节。

`GameAudio` 接收规则层的事件。一批事件只选最重要的声音，顺序为胜利、受伤、木桶爆炸、碎冰、融爆、发射、连锁、命中、反弹。碰撞共用 145 毫秒间隔，元素反应间隔为 230 毫秒，最多三个效果声道。较轻的碰撞不会打断正在播放的胜利或元素反应。胜利使用独立冷却，不受前一次受伤提示影响。

## 两个独立音量

`default_bus_layout.tres` 定义 `Music` 和 `SFX`，分别接入 `Master`。背景音乐与低音量森林环境声使用 `Music`；三个战斗声音使用 `SFX`。默认音乐音量为 55%，游戏声音为 80%。`GameAudio.setup(music_volume, sound_volume)` 接收存档值，`set_music_volume(value)` 与 `set_sound_volume(value)` 立即修改实际混音总线。

音乐音量为 0 时静音总线，保留音乐时间线；恢复音量时继续当前曲段。游戏声音为 0 时静音总线并停止现有效果声，后续碰撞不排队。两项互不影响。暂停与音量面板只冻结战斗声音，音乐和森林环境保持播放，因此在面板中滑动音乐音量可立即听到变化。

切换关卡和重新开始时，`reset()` 停止效果声并清空优先级、播放时刻及冷却，保留音乐、环境循环和两项音量，避免上一局暂停的尾音在下一局恢复。

## 成绩与偏好存档

存档统一使用 version 2 的 `records`、`musicVolume` 与 `soundVolume`，没有并行的旧静音状态。为了保留已有试玩成绩，读取 version 1 时执行一次明确迁移：旧 `muted=false` 对应 55%／80%，旧 `muted=true` 对应两项 0。成绩原样保留，迁移立即原子保存为 version 2；保存失败明确报错，原成绩文件保持不变。该迁移用于数据完整性，新运行逻辑只消费 version 2。

读取时检查音量的真实数值类型、有限性与 0–1 范围，并保留既有成绩格式校验。错误不会被默认值吞掉。

## 生成与验证

复现素材：

```sh
/Users/zhoujie/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 art/source/build_audio.py
```

生成脚本使用本机 bundled Python 的 NumPy 合成音乐，其余音效保留原有实现。`assets/audio/manifest.json` 记录作曲参数、真实时长、通道、峰值、均方根和文件大小。脚本 AST 解析和全部 14 个 PCM 文件的采样率、通道、长度、峰值检查通过；音乐为 1,058,400 个立体声帧，量化 RMS 为 0.13598794，循环边界两通道差值为 0.00302133／0.00384533，低于文件内部最大相邻样本差值 0.10168767。

音频检查覆盖真实 Music／SFX 总线、两项即时音量、0 与 100% 端点、事件优先级、重复命中限流、三个声道上限、暂停时音乐持续、关卡重置及退出资源释放。存档专用检查覆盖版本迁移、原有成绩保留、静音偏好保留、错误偏好、真实保存与迁移 I/O 失败：

```sh
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio.gd
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --script tests/test_audio_progress.gd
```

本轮在最小隔离 Godot QA 工程验证这些模块，避免与模型生成并发导入。Godot 4.7.2 无头导入退出 0；音频检查 **47/47**、存档检查 **60/60** 全部通过，均退出 0，导入和最终测试日志没有 ERROR、WARNING 或 FAIL。

暂停检查使用真实效果播放实例：Godot 的暂停播放表现为 `playing=false`、`stream_paused=true`，没有播放的声道不持有暂停流。检查证明音乐与环境持续，效果声暂停且恢复同一实例，暂停中的事件不会耗掉冷却。日志保存在 `art/previews/slingshot-audio-qa-import.log`、`slingshot-audio-test.log` 与 `slingshot-audio-progress-test.log`。整场原生声音面板与试玩由主工程统一验收。
