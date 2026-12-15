# ZAP! 01 · 开罐开跳

![作品封面](assets/cover.webp)

零糖柑橘气泡饮 · 黑胶拼贴 · 30 秒 · 60 fps · 48 kHz 立体声

[演示页](index.html) · [制作提示词](PROMPTS.md) · [三维模型](examples/ZAP-01.glb) · [原片工程说明](original/README.md)

## 观看与编辑

直接用浏览器打开 index.html，并让 film.mp4 与它位于同一目录。放映版播放按原时间轴转码的影片。点击「3D 实验室」体验罐身朝前、拉环开合。拖动旋转，滚轮缩放，双击复位。点缩略图定位至代表帧。空格键播放或暂停，左右键逐帧移动，Shift 加方向键跳一秒，M 静音，L 循环，F 全屏。

直接从 30 秒版 Blender 工程提取罐体、包装 UV、拉环和冷凝水。以拉环支点驱动开罐，前后罐标均可绕看。唱片、冰饮液体和杂志剪贴保留在放映版。

GLB 只保留静态模型、当前几何姿态与近似材质。相机视角、线框、音轨、布景和后期在项目中单独处理。WebGL 2 实时模式使用演示用的灯光、动作与材质。完整成片请看「原片放映」。

## 重新构建网页

在本目录使用 Node.js 24 和 npm。第一次安装开发依赖需联网，成品 HTML 可离线运行。

~~~sh
npm ci
npm run build
~~~

构建输出包括 ZAP-01-Demo.html（内嵌原片和模型）、ZAP-01-Study.html（内嵌音轨和实时产品演示，不含视频）以及 index.html（静态托管版）。project.json 定义片名、帧率、片长、章节与缩略图取样点。src/app.js 负责播放器，src/viewer.js 负责材料、场景、动作和 GLB 导出。assets 中包含封面、镜头条和演示版音轨。

## 影片工程及模型转换

网页使用 30 秒扩展版。保留 art 中的生成式剪贴画标注。

[主要入口](original/ZAP-01-30-Studio.blend) 位于 original。工程依赖和重新生成影片的条件见原项目说明。模型已预生成，网页构建无需安装离线渲染环境。若修改了模型并希望更新网页，可安装所需的 Python、NumPy、Pillow、FFmpeg 和对应原片依赖，从本目录执行以下命令。请在可重建的副本中运行。

~~~sh
blender -b --disable-autoexec "original/ZAP-01-30-Studio.blend" --python-exit-code 1 -P tools/extract_blend.py -- parts.npz
python tools/bake_model.py . parts.npz
npm run build
~~~

原片和实时演示分别构建，修改模型不会自动改写 film.mp4。若需更新影片，须从原片工程再导出，更新影片、缩略图及音轨。


## 画廊与许可

[所有作品](../../README.md) · [制作提示词](PROMPTS.md) · [代码许可](../../LICENSE) · [Three.js 声明](THREE-LICENSE.txt)

网页源文件位于 src，原片工程在 original。构建后 index.html 和 film.mp4 一起用于画廊展示，独立分享请使用生成的 ZAP-01-Demo.html。第三方素材仍遵循各自许可。
