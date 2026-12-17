# 云游 · Opal

## 成片和动作对照

- Opal-4K.mp4 为 38 秒正片。3840 × 2160，48 fps，1824 帧。采用原有的 Horizon/Sky.wav 混音，含用户提供的六三四 Musashi《ヒナタvsネジ》选段和环境拟音。
- Opal-Walk.mp4 为独立白底步态检查，7 秒、1920 × 1080、48 fps、无声。三台正交相机同步跟随主角。首尾各停留 12 帧。
- Opal/check/Views1.png 为同一角色的三视图。侧面、正面、背面的顺序与 source/reference.jpg 一致。
- Opal.blend 为 Blender 5.3 工程。保留可编辑的角色、手腕骨骼、动作、巨鲸形态键、8 个机位和打包音轨。请另存副本后修改。

## 画面

第 1–312 帧看肩背、步态和手型。第 406–497 帧为手掌推门。第 738–980 帧看楼群、飞瀑和云谷。第 981–1344 帧看巨鲸。第 1609–1824 帧切回主角面部。

角色和机位逐帧求值于 Blender，场景使用程序生成的三维网格。正片由 Opal/render.py 和同目录的 GLSL 着色器在本地显卡上绘制。Blender 工程使用对应的预览材质，直接渲染的光影、雾气、飞沫和景深会有差异。瀑布由分流网格、动态纹理和飞沫形成，没有做流体模拟。自定义渲染器读静态场景缓存，修改 Blender 中的布景不会自动同步到这些缓存。

## 复现

在 milkfrog 内使用 PowerShell。保留 UHD/tools、UHD/cache、Horizon 及 Opal 的源码、混音和场景数据。命令会重写同名输出，复现前请先保存另一个副本。

1. 如需重新制作角色缓存，依次运行以下命令。约需 9 GB 临时空间。第二条完成后再运行渲染。
   
   ```powershell
   & 'D:\App\Blender\blender.exe' -b '.\Opal.blend' -t 8 --python-exit-code 1 -P Opal\bake.py -- init
   & 'D:\App\Blender\blender.exe' -b '.\Opal.blend' -t 8 --python-exit-code 1 -P Opal\bake.py -- 1 1824
   ```

2. `python Opal\views.py 1` 输出静态三视图，`python Opal\walk_reel.py` 输出步态，`python Opal\render.py 1280 109 456 923 1203 1762` 用于看试帧。
3. `python Opal\render.py 3840 film` 输出 4K 正片，`python Opal\verify.py` 完整解码检查正片并输出镜头索引。渲染使用本机 FFmpeg 与 NVENC。
4. 从上版工程重建时，hands.py 以 Horizon.blend 为输入，performance.py 以生成的 Soft.blend 为输入，city.py 和 cascades.py 生成新版布景，final.py 在 Pose.blend 中装入布景并另存 Opal.blend。
