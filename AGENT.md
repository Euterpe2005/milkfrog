# 奶蛙 · milkfrog 项目交接

更新于 2026-12-17。请从本文件开始。工作目录是 `D:\code\milkfrog`，不要把本项目文件放到别的目录。

## 先看当前进度

- **当前版本 Mistfall《门后云海》**，已完成交付。先看 [正片](Mistfall-Cinema.mp4)、[分镜与时间码](preview/Mistfall-Cinema-Contact.jpg)、[Blender 工程](Mistfall.blend)，再读 [Mistfall/README.md](Mistfall/README.md)（制作说明、章节表、重建命令）。根目录 [README.md](README.md) 是面向用户的观看入口。
- 正片 9,288 帧、193.5 秒，3840 × 2160、48 fps、H.264 High、AAC 立体声 48 kHz，含 11 个章节标记。配乐是六三四 Musashi《ヒナタvsネジ》全长原速，混音为 `Mistfall/River.wav`，工程内也打包了音轨。
- 2026-12-17 起，`Mistfall-Cinema.mp4` 是**加了内嵌封面的版本**：音视频数据与渲染原片完全相同（MD5 一致），只用 FFmpeg 复制流的方式多写入一张封面 `preview/Mistfall-Cover.jpg`（第 9036 帧：奶蛙背影、日轮门、天鲸、双瀑）。无封面的原片已删除。`rebuild.py film` 产出的候选片不带封面，需要的话用同样的方法补上（`-map 0:v:0 -map 0:a:0 -map 1:0 -c copy -disposition:v:1 attached_pic -map_chapters 0 -movflags +faststart`）。
- 手机相册和微信不读内嵌封面，缩略图取第一帧；正片是从全黑淡入的，所以在手机上缩略图是黑的。用户已决定不为此改片头、不重新渲染。
- 上一个会话（GPT）完成 Mistfall 后额度用尽，用户对成片的反馈**尚未记录**。继续迭代前先问用户看片意见，新版本另起目录和文件名，不要覆盖 `Mistfall-Cinema.mp4` 和 `Mistfall.blend`。
- 旧版 Tide、Opal、Horizon、River of Light、CloudSea 的成片和 .blend（Tide.blend、Opal.blend、各 *-4K.mp4、RiverOfLight.*、final_frames、archive 等）**已从本机删除**。它们的脚本目录仍在，因为 Mistfall 依赖其中的数据。旧版 README 里引用这些文件的命令已不能直接运行。

## 版本沿革

| 版本 | 目录 | 状态 |
| --- | --- | --- |
| CloudSea / River of Light | `UHD/` | 早期 18 秒短片。`UHD/cache` 的门、洞穴、噪声和 `UHD/tools` 的 ModernGL 仍被 Mistfall 使用 |
| Horizon | `Horizon/`、`Horizon.blend` | 38 秒。`Horizon.blend` 是角色建模源头，`Horizon/cache` 的门饰、雕刻、枫树仍被引用 |
| Opal | `Opal/` | 38 秒风格化版。`Opal/performance.py` 与 `Opal/cache/camera.npy` 被 `Mistfall/actor.py` 读取 |
| Pearl | `Pearl/` | 握环试样。`contact.py`、`grip.py`、`frame1.npy`、`origin458.npy` 被 Mistfall 读取 |
| Tide | `Tide/` | 56 秒，握环 + 无人机长镜头。`Tide/cache/Pose.blend`（绑定底稿）和 `song.wav`（原曲）是 Mistfall 的输入 |
| **Mistfall** | `Mistfall/` | 当前版，193.5 秒，扩展出湖上浑天仪、灯市、荷塘、锦鲤月门、山寺、云海鲸群等段落 |

## 目录骨架

```text
milkfrog/
├── AGENT.md                     本交接文件
├── README.md                    Mistfall 观看入口（GitHub 首页显示）
├── Mistfall-Cinema.mp4          当前正片（约 850 MB）
├── Mistfall.blend               当前工程（约 1.1 GB）：角色绑定、92 个握环形态键、相机、布景、鲸群、锦鲤、音轨
├── Horizon.blend                角色建模源头，Pearl/Opal/Tide 链条的起点，不可删
├── Milkfrog.blend               早期单角色工程
├── Beyond.wav / CloudSea.wav    早期音频
├── preview/                     Mistfall-Cinema-Contact.jpg 分镜总览
├── source/                      reference.jpg（用户三视图：侧、正、背）与最初的短片脚本
├── Mistfall/                    当前版全部源码，见下节
├── Tide/ Opal/ Pearl/ Horizon/ UHD/   前代源码与被引用的数据
```

### Mistfall/ 脚本分组

| 用途 | 文件 |
| --- | --- |
| 总控 | `rebuild.py`（check / film / project / all）、`finish.py`（逐帧拼装主片，定义 FFmpeg 路径） |
| 运镜与转场 | `director.py`、`cut.py`、`release.py`、`voyage.py`、`drone.py`、`optics.py` |
| 角色与握环 | `actor.py`、`rebake.py`、`build_hand.py`、`export.py`、`touch.py`、`hinge.py`、`hoop.py` |
| 布景 | `world.py`（五个场景）、`city.py`、`harbour.py`、`quays.py`、`craft.py`、`sailing.py`、`orrery.py`、`monuments.py`、`grove.py`、`distance.py`、`soundings.py`、`atelier.py`、`prepare.py` |
| 植被与生物 | `forest.py`、`sylvan.py`、`understory.py`、`botany.py`、`autumn.py`、`garden.py`、`koi.py`、`cranes.py`、`aurelia.py`、`ocean.py`、`pelagic.py`、`flight.py` |
| 水、雾、光 | `cascades.py`、`spindrift.py`、`billows.py`、`tiling.py`、`indirect.py`、`bounce.py`、`gpu.py`、`*.glsl`、`cones.comp`、`light.comp` |
| 渲染 | `render.py`（前 2,400 帧与最后 844 帧）、`outer.py`（中间五段） |
| 声音 | `music.py` → `River.wav` |
| Blender 工程 | `final.py`（组装）、`native.py`（GPU 动画的 Blender 对应物）、`validate.py` |
| 质检 | `verify.py`、`container_check.py`、`continuity.py`、`temporal.py`、`flicker.py`、`tracking.py`、`encoding.py`、`registration.py`、`scene_checks.py`、`clearance.py`、`checksets.py`、`contact.py`、`gallery.py`、`hand_review.py`；结果在 `Mistfall/check/*.txt` |

### 跨目录依赖

`rebuild.py check` 会逐项检查以下输入，缺一个就报错：

- `Tide/cache/Pose.blend`、`Tide/cache/song.wav`（重建角色时还会生成约 9 GB 的 `Tide/cache/actor.bin`）
- `Pearl/contact.py`、`Pearl/frame1.npy`（握环还读 `Pearl/grip.py`、`origin458.npy`）
- `Horizon/cache/carving.npz`、`inlay.npz`（另读 `maples.npz`）
- `UHD/cache/door.npz`、`noise.bin`、`vapor.bin`（另读 `cave.npz`、`wild.npz`），以及 `UHD/tools`
- `Opal/performance.py`、`Opal/cache/camera.npy`（`actor.py` 和草稿渲染）
- `Mistfall/cache/` 下的 actor、closed、whale、grip、billow、bounce、shots/voyage/longshots 等

多个目录虽然叫 cache，里面是实际输入资产，**不可整目录清空**。

## 常用命令

在项目根目录用 PowerShell。环境：Python 3.13（`rebuild.py` 会强制检查版本）、NumPy、SciPy、Pillow、Blender 5.3（`D:\App\Blender\blender.exe`）、`UHD/tools` 里的 ModernGL、NVIDIA 显卡（本机 RTX 4070 Laptop）、带 NVENC 的 FFmpeg（路径写在 `Mistfall/finish.py`）。换机器要改这两个路径。

```powershell
python -B Mistfall/rebuild.py check      # 只检查输入、混音、封装、章节、指纹，默认先跑这个
python -B Mistfall/rebuild.py film       # 重建缓存并渲染，输出 Mistfall/check/Mistfall-Cinema.mp4，不覆盖根目录正片
python -B Mistfall/rebuild.py project    # 另存 Mistfall-Edit.blend 并回读验证
& 'D:\App\Blender\blender.exe' --factory-startup -noaudio -t 1 -b Mistfall.blend --python-exit-code 1 -P Mistfall/validate.py -- --embedded
```

完整重建预留约 20 GB 临时空间。修改布景生成代码后才需要重做网格，顺序见 Mistfall/README.md 的“工程与重建”一节（重算山体后要再跑 `forest.py` 和对应间接光）。

## 角色与故事约定

1. 正面为连续的圆润梨形轮廓，黄色身体、奶白腹部、绿色眼睛、深棕手。肩背圆滑，双臂靠近身体，手指并拢略内弯，拇指和指尖间有窄弧形缺口。不要把手掌翻向镜头或做成人类张开的五指。
2. 步态参考人类的移重、屈膝、脚跟着地和双臂反向摆动。用户曾觉得膝盖僵硬，要看完整动作，不能只凭静帧判断。
3. 开门方式已定为**握环推门**：抬起前臂，手指从上绕住门环下沿，拇指从近侧托住，推门后松手。用户否定过指尖触门（像断手），也提过腕根鼓包，改手部时要连看接触与松手。
4. 故事：进山洞，金色飞蛾引到古门，推门后看到云谷、楼阁、瀑布和天鲸，结尾回到门前、奶蛙回眸。保持安静好奇的表情，不要大笑和笑声。
5. 用户想要电影感和写实材质，保留建筑、飞瀑、巨鲸的尺度感。避免鲸身被灰雾盖住、建筑平涂、瀑布像整块白布。

## 注意事项

- 成片的天空、水面、瀑布、雾、投影、景深和调色来自自定义 GLSL 渲染器。Blender 里按 F12 与成片不同；改 .blend 不会写回渲染用的数组。动手前先确认要改的是 Blender 工程还是生成源文件。
- 改天空着色器时须先移走对应的天空缓存（首次渲染时重新生成）。
- `validate.py` 的握环检查只针对环主体，数值检查不能替代对形状和动作的目视复核。
- 重新生成同名缓存前先保留需要的版本。

## GitHub 同步

远端为 https://github.com/Euterpe2005/milkfrog（**公开仓库**），只同步源码和文档，规则见 `.gitignore`：

- 同步：`*.py`、`*.glsl`、`*.comp`、各 README、`AGENT.md`、根目录 `README.md`、`Mistfall/check/*.txt`、`preview/*.jpg`、`source/reference.jpg` 等小文件。
- 不同步：`*.blend`、`*.mp4`（超过 GitHub 100 MB 单文件上限）；所有 `*.wav`（含受版权保护的原曲选段，仓库公开）；`cache/` 目录及 `*.npz`、`*.npy`、`*.bin` 数据（体积大，约 1 GB）；`UHD/tools`（第三方 ModernGL，可用 pip 安装）；`__pycache__`。
- 因此克隆仓库**不能直接重建影片**，大文件和缓存只在本机 `D:\code\milkfrog`。需要异地备份时用网盘或私有存储，不要推到公开仓库。
