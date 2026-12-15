# tiko. S–08 口袋鼓机

30 秒原创概念产品动画。包含程序化建模、镜头曲线、矢量字标、实时材质、鼓垫节奏表与立体声配乐。

## 在本机重建

在 Windows PowerShell 中进入工程目录。使用带 OpenGL 4.3 支持的显卡和含 libx264 的 FFmpeg。制作环境为 Python 3.14、NumPy 2.5.1、SciPy 1.18.1、ModernGL 5.13.0 和 Pillow 12.3.0。

```powershell
python -m pip install numpy scipy moderngl pillow
python score.py
python output.py movie 2160 8 0 1800 "TIKO-S08_4K60.mp4"
```

原机使用 Windows 的 Arial Bold，以及用户字体目录中的 HarmonyOS_Sans_SC_Black.ttf、HarmonyOS_Sans_SC_Medium.ttf、SourceHanSansCN-Heavy#1.otf、DIN-Black-2.otf。压缩包没有打包字体，换机时可在 design.py 的 font 函数调整映射。

## 修改和预览

- model.py 生成机身、鼓垫、旋钮、接缝与接口的三维网格。
- design.py 绘制标识、丝印、鼓垫符号和中文字形。
- score.py 中的 drumchart 同时驱动配乐、鼓垫位移与灯光。修改音符后重新运行 score.py。
- timeline.py 控制 30 秒的运镜、字效和转场。着色器文件实现材质、波形、光效和图形动画。
- output.py 使用多重采样、快门时间和焦深参数输出视频。movie 后依次填写高度、采样数、起始帧、结束帧（不含）及目标文件。
- 运行 `python review.py 216` 生成分镜预览。运行 `python output.py still 1080 8 4.2 20.4 27.4` 渲染三张静帧。

成片为每秒 60 帧，立体声音轨为 48 kHz。项目使用自定义三维模型和合成音源，不依赖外部模型库或音频素材。
