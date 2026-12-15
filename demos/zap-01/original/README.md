# ZAP! 01 · 开罐开跳

这是零糖柑橘味气泡能量饮的 30 秒横版概念广告。成片为 1920 × 1080、60 fps、Rec.709、48 kHz 立体声。音乐为 120 BPM，15 个小节。每拍 30 帧。

## 剪辑表

| 时间 | 画面 | 声音 |
| --- | --- | --- |
| 0–2 秒 | 唱片从封套下露出，唱针落下。推近唱片圆心，接上银色罐顶。 | 唱针触碰、底噪、鼓组入拍 |
| 2–7 秒 | 罐顶拉远，整罐在唱片上转过 360°，正面回到镜头前。 | 切分贝斯和铜管 |
| 7–12 秒 | 罐身图形接橙片，展示柑橘味和零糖。 | 撕纸、切分和刮碟 |
| 12–16 秒 | 拉环抬起，气泡迸出。镜头沿液柱向下追至冰杯。 | 拉环声、泄气声、液体和冰块 |
| 16–20 秒 | 杯罐全景，剪贴嘴型接「开罐 开跳」。 | 鼓组回归 |
| 20–26 秒 | 复古音箱、橙片喇叭、柑橘环绕、三罐定拍、字标特写。 | 重拍、贝斯轮奏与加花 |
| 26–30 秒 | 唱片减速停稳，唱臂抬起，封套回场。最后 2.5 秒交给品牌和完整产品名。 | 黑胶减速，最后一拍延音收尾 |

## 工程分工

- **ZAP-01-30-Studio.blend** 存放罐体、带完整背标的包装、冷凝水、开合拉环、产品灯光和 12 组相机动画。时间线第 730、910、1030 帧分别是新增的整罐旋转、仰拍以及杯罐同框的罐体镜头。打开可按时间线标记跳转。
- **ZAP-01-Studio.blend** 保留首版 9 组原始产品镜头，负责新版沿用的素材。两版贴图各自嵌入工程。
- **ZAP-01-Pour.blend** 是独立的冰饮场景。第 1–57 帧为倒饮料，第 58–102 帧为冰杯。液面、液柱和气泡以形态键存储。饮料和冰块运动由程序设计，按 30 fps 出底片，在 60 fps 合成中配合连续运镜。
- **edit.py、newshots.py、press.py** 分别负责总剪辑、新增镜头与图层合成。完整的横版文字、贴纸和转场在合成阶段生成。
- **art/ZAP-30.wav** 是完整原创混音。sound.py 可生成鼓组、贝斯、铜管、刮碟、冰块及倒饮料声。封装时整体衰减 1.1 dB。
- **art** 存放罐标、图形、唱片机、纸纹和剪贴图集。scraps.png 是生成式图像工具制作的四格杂志剪贴素材。包装和字标是为本片创作的概念设计。需要重绘时可参考 identity.py、backlabel.py、paper.py、deck.py。这些脚本依赖 Windows 字体，重制视频可直接用包内图形。

## 复现成片

制作环境为 Blender 5.2 LTS、NVIDIA OptiX、Python 3.14、FFmpeg 8.1 和 OpenGL 3.3 以上。以下命令从解压目录运行，假设终端可调用 blender、ffmpeg 和 python。

压缩包保留模型、相机动画、素材、音乐和合成脚本，省略约 7.3 GB 的中间帧。重渲会覆盖同名中间文件和导出文件。

~~~powershell
python -m pip install -r requirements.txt
blender -b "ZAP-01-Studio.blend" --python-exit-code 7 --python reel.py -- plates
blender -b "ZAP-01-30-Studio.blend" --python-exit-code 7 --python reel.py -- plates turn serve spiral
blender -b "ZAP-01-Pour.blend" --python-exit-code 7 --python ice_plates.py
python finish.py
~~~

如果本地已有全部中间帧，只改剪辑时执行最后一条命令即可。修改声音时先运行 python sound.py。原工作目录中沿用镜头的中间帧存放于上级 plates 目录。导出的母版、分享版和海报位于 film 目录。

## 验收

运行 python check/verify.py ZAP-01-30-Master ZAP-01-30 可对两版输出进行全片逐帧解码、时间戳和音频偏移检查。验收脚本使用 art/ZAP-30.wav 作为声音对齐基准。
