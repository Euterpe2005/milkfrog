# 门后云海 · Mistfall

[完整影片](../Mistfall-Cinema.mp4)　[分镜预览](../preview/Mistfall-Cinema-Contact.jpg)　[Blender 工程](../Mistfall.blend)

影片共 9,288 帧，193.5 秒。画面为 3840 × 2160、48 fps 逐行扫描、H.264 High、BT.709，音轨为 AAC 立体声、48 kHz。MP4 已将索引置于文件开头。分镜表来自正片解码，时间码的最后一组数字表示帧，取值 00 至 47。

## 跟随配乐看画面

| 章节起点 | 内容 |
|---|---|
| 00:00.000 | 入洞。飞蛾把奶蛙带向铜环。 |
| 00:08.438 | 推门。前臂、手和门环依次受力，镜头跟随人物走向光源。 |
| 00:17.229 | 双瀑与日轮门。第一头鲸持续游过山谷，镜头沿水幕转向桥下船帆。 |
| 00:38.417 | 莲城全景。越过莲花主塔，斜向俯瞰河道与两岸。 |
| 00:50.000 | 湖上浑天仪。红帆、绳索和铜环的转轴逐步显露，随后拉远看船阵。 |
| 01:18.000 | 灯市。穿桥、靠近纸灯，再升至街巷上方。 |
| 01:42.000 | 荷塘月色。由水面的倒影移向花蕊、豆娘和露珠，再掠过花枝。 |
| 01:58.000 | 锦鲤与月门。三尾锦鲤在浮灯与花瓣之间穿行。 |
| 02:07.000 | 云阶山寺。从台阶移向瀑口，回到山门，再沿悬桥和屋脊升高。 |
| 02:35.000 | 云海鲸群。跟随鲸群冲出云层，绕向斜俯视，再迎光下潜。 |
| 02:55.917 | 归来。镜头和鲸的姿态连续转到门前山谷，鲸腹掠过，奶蛙回眸。 |

沿用项目内六三四 Musashi《ヒナタvsネジ》的全长配乐，保持原速。原曲有 9,287,680 个立体声采样帧，末尾补齐 320 个采样帧，与 48 fps 的画面逐帧对齐。`music.py` 混入脚步、门轴、水声、风声、鹤翼和鲸的呼吸。`River.wav` 为最终混音，Blender 工程也打包了这条音轨。

## 镜头与场景

- Blender 时间线上的 44 个标记包含同一段运镜中的构图变化。16 处换景使用两台持续运动的相机，叠化长 15 至 49 帧。每个角度独立计算投影、焦点、快门和光照。片头推门、瀑口、荷塘和云海都有单独的镜头轨迹。
- `director.py`、`cut.py` 和 `release.py` 控制运镜与转场。正片每帧取三个快门时刻，每次曝光采用四重多重采样抗锯齿。前 2,400 帧和最后 844 帧由 `render.py` 绘制，片尾局部帧号加 6,044 得到全片帧号。中间五段由 `outer.py` 绘制。帧号从 1 开始。
- `ocean.py` 和 `pelagic.py` 控制鲸的推进、摆尾和胸鳍。第 8,445 至 8,493 帧切换环境时，同一头鲸在两组相机中保持位置和动作相位一致。斜俯拍保留远山、云层和建筑的高度差。
- `cascades.py`、`vertex.glsl`、`fragment.glsl` 与 `mist.glsl` 共同生成瀑口、水束、泡沫和飞沫。重力轨迹、流动纹理和粒子共同表现水流。采用程序化近似，未做全场流体求解。
- `forest.py` 用岩面三角形上的重心坐标固定树根。`garden.py` 和 `koi.py` 提供荷花、花灯和鱼群。`indirect.py` 计算静态几何的间接光。`cones.comp` 是实际使用的计算着色器。

## 工程与重建

主工程可编辑角色绑定、手部形变、门环、相机、布景、鲸群和锦鲤。正片使用独立的 OpenGL 渲染器和后期合成。Blender 的 F12 预览在水雾、光照、飞沫、景深和叠化上与成片有差异。对 Blender 文件的手动修改不会自动回写渲染数组。

直接播放或打开工程无需重建。原始音乐和绑定底稿分别在 `Tide/cache/song.wav` 与 `Tide/cache/Pose.blend`。保留 `source`、`Milkfrog.blend`、`Horizon.blend` 及 Horizon、UHD、Opal、Pearl 和 Tide 下的源文件。重建依赖项目自带的网格、纹理、骨架采样、相机轨迹及烘焙光照。

在项目根目录用 PowerShell 运行以下任意一条命令。本机环境使用 Python 3.13、NumPy、SciPy、Pillow、Blender 5.3、UHD/tools 内的 OpenGL 库、NVIDIA 显卡，以及 `finish.py` 指定的 FFmpeg。完整重建建议预留 20 GB 临时空间。

```powershell
python -B Mistfall/rebuild.py check
python -B Mistfall/rebuild.py film
python -B Mistfall/rebuild.py project
python -B Mistfall/rebuild.py all
```

| 参数 | 结果 |
|---|---|
| `check` | 检查本机输入、混音、主片封装、章节、时长及文件指纹。默认使用此模式。 |
| `film` | 重建需要的缓存，按 5、6、4、3、2、1、0 顺序渲染，合成到 `Mistfall/check/Mistfall-Cinema.mp4` 并检查成片。 |
| `project` | 在根目录另存 `Mistfall-Edit.blend` 并重新打开验证。 |
| `all` | 依次重建影片和工程。 |

重建会更新同名缓存和检查文件。根目录现有的 `Mistfall-Cinema.mp4` 和 `Mistfall.blend` 保持原样。重建后的候选文件可先单独查看。`rebake.py` 从绑定工程恢复角色顶点，`touch.py` 恢复握环缓存，天空贴图在首次渲染时生成。

仅在修改布景生成代码后才需要重新制作对应网格。每个场景各自启动一次 Python 进程以固定随机序列。重算山体后要再次运行 `forest.py`，并更新相应间接光。

```powershell
python Mistfall/understory.py
python Mistfall/cascades.py
foreach ($set in 'sky','lake','mountain','market','pond') {
  python Mistfall/world.py $set
  if ($LASTEXITCODE) { throw "Failed to build $set" }
}
python Mistfall/harbour.py
python Mistfall/soundings.py
python Mistfall/forest.py
python Mistfall/koi.py
$b = 'D:\App\Blender\blender.exe'
& $b --factory-startup -noaudio -t 1 -b --python-exit-code 1 -P Mistfall/gpu.py -- indirect 96 lake garden market cliff clouds lotus
& $b --factory-startup -noaudio -t 1 -b --python-exit-code 1 -P Mistfall/gpu.py -- indirect 72 cave
& $b --factory-startup -noaudio -t 1 -b --python-exit-code 1 -P Mistfall/gpu.py -- indirect 48 door
& $b --factory-startup -noaudio -t 1 -b --python-exit-code 1 -P Mistfall/gpu.py -- indirect 64 pass
```

## 复查记录

- [封装与章节](check/container.txt)、[全片解码与配乐同步](check/filmtest.txt) 和 [软件解码与音量](check/playback.txt) 记录文件指纹、章节、视频帧数、显示时间戳、重复帧及片头、中段和片尾的混音比对。
- [画面连续性](check/continuity.txt)、[分区闪色检查](check/tiles.txt) 和 [局部运动](check/tracking.txt) 记录从实际视频逐帧采样的结果。相邻帧平均通道变化用于定位突然变色，局部运动用于定位不自然的停顿。这些数值不能代替观感判断。
- [鲸鱼接景](check/registration.txt)、[布景与视角](check/geometry.txt) 和 [相机路线](check/routes.txt) 记录几何检查。布景检测包含树根落点、推门前景遮挡和锦鲤水位。
- [Blender 回读](check/validation.txt) 和 [工程内嵌动画](check/embedded.txt) 记录工程重新打开后的相机、角色、鲸群和门环检查。[角色复算](check/poses.txt) 和 [握环复算](check/grip-check.txt) 记录绑定工程与临时缓存的逐帧比对。

在清理了逐帧缓存的情况下，也可以直接验证主工程。下面的命令从 Blender 文件中读取 92 个握环形态键，并逐帧检查手和门环的接触。

```powershell
& 'D:\App\Blender\blender.exe' --factory-startup -noaudio -t 1 -b Mistfall.blend --python-exit-code 1 -P Mistfall/validate.py -- --embedded
```
