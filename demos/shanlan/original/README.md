# 山岚 · SHANLAN

30 秒 · 3840 × 2160 · 30 fps · 48 kHz 立体声

## 剪辑

解压整个文件夹后，用 Blender 5.2 打开 [SHANLAN.blend](project/SHANLAN.blend)。保留 project 与 audio 的相对位置。工程停在片尾落款处，按 Shift + 左方向键可从片头开始。 

- 第 1 至 3 轨是琴音、流水和风声。每条轨道使用相同的总增益，另附合成后的 [24 位混音](audio/SHANLAN-mix.wav)。
- 第 4、5 轨共用 [4K 无题字底片](project/SHANLAN-clean.mp4)，保留器身上的山形标记。六个镜头已切开。
- 第 6 轨是带透明通道的题字和落款，可调时长、透明度和位置。修改字样与印章请编辑 [art.py](src/art.py)，再运行下方字版命令。

| 时间 | 镜头 |
| --- | --- |
| 0.0 至 4.8 秒 | 风过疏窗，焦点落到瓷口 |
| 4.8 至 9.6 秒 | 从斜上方绕向正面，窗影映在瓷面 |
| 9.6 至 13.6 秒 | 山纹与器足特写，灯环渐亮 |
| 13.6 至 18.8 秒 | 雾从瓷口升起 |
| 18.8 至 23.6 秒 | 水纹向远山散开，题字「一缕成岚」 |
| 23.6 至 30.0 秒 | 回到窗前，品牌与品名落款 |

## 制作源文件

外观与山形标记为本片原创概念设计。灯环和水面是概念镜头。琴声由弦振动、触弦瞬态和琴体共鸣合成，流水与风声为程序声场。母版使用 OpenGL 独立渲染，Blender 工程用于分轨剪辑。重导时的编码与字版渐显曲线可能略有差异。

[scene.py](src/scene.py) 保存器身曲线、机位和时间轴。[light.glsl](src/light.glsl) 控制投影、釉色和反射。[air.glsl](src/air.glsl) 控制景深、山影和雾。[finish.glsl](src/finish.glsl) 控制色调与颗粒。布光沿用 PL15 窗棂投影与 PL05 侧向掠射的思路，主光从左上进入，台面与器身共用投射坐标。

以下命令在工程根目录使用，需 Python、NumPy、SciPy、Pillow、OpenCV、ModernGL、OpenGL 4.3 及 FFmpeg。重新渲染时会读取本机思源宋体、Baskerville 或 [字体备选项](src/scene.py)。剪辑版已附渲染好的题字，无需另装字体。

~~~powershell
python src/plates.py
python src/render.py --size 3840 --ms 4 --movie SHANLAN-new.mp4 --audio audio/SHANLAN-mix.wav
~~~

要生成一版没有题字和落款的画面，请给第二条命令加上 --clean。只调声音可修改 [score.py](src/score.py)，重新运行后将新的合成结果整体降低 1.8 dB。

~~~powershell
python src/score.py
ffmpeg -y -i audio/SHANLAN.wav -af volume=-1.8dB -c:a pcm_s24le audio/SHANLAN-mix.wav
~~~
