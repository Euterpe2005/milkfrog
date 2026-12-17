# 云游 · Horizon

项目根目录有三份主要交付物。

- Horizon-4K.mp4 是正片，3840 × 2160，48 fps，38 秒，共 1824 帧，H.264 和 AAC 立体声。
- Horizon-Models.mp4 是 17 秒的独立模型展示，1920 × 1080，48 fps，静音。按顺序展示步态、日纹古门、楼阁和巨鲸。楼阁采用与山城相同的构建函数，另外加了展台底座。
- Horizon.blend 是 Blender 5.3 工程，保留了原始模型、绑定、权重、动作、巨鲸的 16 组游动形态键、八个机位和打包的混音。最终材质、云雾、光晕、流动的水纹和景深由独立的 GPU 渲染程序计算。直接在 Blender 内渲染的光影不同。

## 分镜

| 帧区间 | 场面 |
| --- | --- |
| 1–312 | 跟随金色飞蛾走进灯笼照亮的洞穴 |
| 313–405 | 飞蛾从铜环飞到日纹 |
| 406–497 | 抬手推门 |
| 498–737 | 笛声响起，山城在门后显现 |
| 738–980 | 镜头越过肩头，掠过谷底雾气和廊桥 |
| 981–1344 | 贴近在殿阁间游动的巨鲸 |
| 1345–1608 | 回到崖边，看见角色与巨鲸的尺度差 |
| 1609–1824 | 正脸、眨眼、飞蛾与安静的凝视 |

## 声音

选用用户提供的六三四 Musashi《ヒナタvsネジ》约 00:40.15 到 01:18.15 的片段，保留原速度，混入脚步、铜环、木门、水声与鲸鸣。Horizon/Sky.wav 是已混合的立体声音轨。

## 工作文件与复现

以下命令在 milkfrog 文件夹内运行，会重新生成同名文件。运行前如有自行修改请另存副本。保留 UHD/tools、UHD/cache 和 Horizon/cache 内的静态网格、纹理及动作数据。

1. 当前模型的角色逐帧临时缓存约 8.9 GB。需要重建时，在 PowerShell 运行 `& 'D:\App\Blender\blender.exe' -b '.\Horizon.blend' -t 8 --python-exit-code 1 -P Horizon\bake.py`。这一步读取角色及机位并生成缓存，依赖原有对象名、骨骼、顶点数和镜头时序。
2. 在同一目录运行 `python Horizon/render.py 1280 58 335 743 960 1227 1518 1725` 可在 Horizon/check 中查看指定帧。运行 `python Horizon/render.py 3840 film` 重新输出正片，`python Horizon/studio.py` 重新输出模型展示。
3. `python Horizon/verify.py` 从正片解码、统计帧数并生成预览图。`validate.py` 在 Blender 内检查机位和音轨。
4. 角色权重和动作由 extract.py、weights.py 和 walk.py 建立。walk.py 以 RiverOfLight.blend 为输入，重建中间工程 cache/Walk.blend。final.py 读取中间工程并装入新模型，重建 Horizon.blend。生成脚本会替换对应输出。
5. 城楼、石灯、门雕、巨鲸和枫树的几何构建脚本为 atelier.py、city.py、gilding.py、whale.py、trees.py。flight.py 负责游动路径和飞蛾轨迹。recam.py 提供调整后的机位。GPU 走独立的几何缓存，修改静态建筑时须一并更新生成脚本和对应缓存。
6. 本机使用 Python 3.13、NumPy、SciPy、Pillow、ModernGL、FFmpeg 和 NVENC。视频以原生 4K 逐帧绘制。
