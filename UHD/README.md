# 山门之后 · River of Light

直接观看项目根目录的 RiverOfLight-4K.mp4。片长 18 秒，3840 × 2160，48 fps，H.264，立体声。CloudSea 是上一版，保留用于比较。

## 镜头

| 帧范围 | 画面 |
| --- | --- |
| 1–216 | 跟随角色进入山洞 |
| 217–302 | 手触碰铜环，木门开启 |
| 303–462 | 跨过门槛走向悬崖 |
| 463–680 | 越过角色，展现群山、瀑布、廊桥和塔群 |
| 681–864 | 切回正脸，推近，眨眼后安静凝望 |

## 工程

RiverOfLight.blend 保留模型、材质基础色、骨骼、形态键、动作、镜头和打包的音乐及环境声。最终画面的云层、雾气、光影、岩石、木纹、水流和景深在本目录的 GLSL 着色器中实现。Blender 直接渲染的材质和灯光会与成片不同。

## 本机重渲染

从 milkfrog 目录运行。下列步骤会重新生成同名输出，先保留需要的版本。

- 使用现有缓存输出预览可运行 `python UHD/render.py 1280 50 275 450 680 864`。预览位于 UHD/check。
- 完整渲染使用 `python UHD/render.py 3840 film`。检查成片使用 `python UHD/verify.py`。
- 如果删除了约 4.2 GB 的 UHD/cache/actor.bin，或修改了角色动作及摄影机，用 `& 'D:\App\Blender\blender.exe' -b '.\RiverOfLight.blend' -t 8 --python-exit-code 1 -P UHD\bake.py` 重建角色及摄影机缓存。保留其余缓存。动画导出依赖现有对象名、帧数与拓扑。
- 完整制作顺序为 score.py、从 CloudSea.blend 运行 motion.py、bake.py、terrain.py、detail.py、从 UHD/cache/Motion.blend 运行 set.py、从新生成的 RiverOfLight.blend 运行一次 widen.py、pattern.py、render.py 和 verify.py。widen.py 只对重建的工程运行一次。天空缓存 sky.bin 来自 sky.glsl。
- 本机环境为 Blender 5.3、Python 3.13、NumPy、SciPy、Pillow、UHD/tools 里的 ModernGL 和 glcontext，以及 render.py 中指定的 FFmpeg 和 NVENC。
