# PRISM 01 · 信号之内

![作品封面](assets/cover.webp)

便携蓝牙解码器 · 机械解构 · 16 秒 · 60 fps · 48 kHz 立体声

[演示页](index.html) · [制作提示词](PROMPTS.md) · [三维模型](examples/PRISM-01.glb) · [原片工程说明](original/README.md)

## 观看与编辑

直接用浏览器打开 index.html，并让 film.mp4 与它位于同一目录。放映版播放按原时间轴转码的影片。点击「3D 实验室」体验分层装配与旋钮。拖动旋转，滚轮缩放，双击复位。点缩略图定位至代表帧。空格键播放或暂停，左右键逐帧移动，Shift 加方向键跳一秒，M 静音，L 循环，F 全屏。

使用原渲染缓存 scene.npz 的顶点、索引和分组，保留前后壳、线圈、电路板与旋钮，按组控制轴向间距。允许暂停、手动分层与旋转。用简化透明材质和代表性点阵替代离线折射与整段频谱。

GLB 只保留静态模型、当前几何姿态与近似材质。相机视角、线框、音轨、布景和后期在项目中单独处理。WebGL 2 实时模式使用演示用的灯光、动作与材质。完整成片请看「原片放映」。

## 重新构建网页

在本目录使用 Node.js 24 和 npm。第一次安装开发依赖需联网，成品 HTML 可离线运行。

~~~sh
npm ci
npm run build
~~~

构建输出包括 PRISM-01-Demo.html（内嵌原片和模型）、PRISM-01-Study.html（内嵌音轨和实时产品演示，不含视频）以及 index.html（静态托管版）。project.json 定义片名、帧率、片长、章节与缩略图取样点。src/app.js 负责播放器，src/viewer.js 负责材料、场景、动作和 GLB 导出。assets 中包含封面、镜头条和演示版音轨。

## 影片工程及模型转换

可编辑 Blender 装配工程与成片渲染器分别保留，后者负责插孔过渡、动光和字标。

[主要入口](original/src/sequence.py) 位于 original。工程依赖和重新生成影片的条件见原项目说明。模型已预生成，网页构建无需安装离线渲染环境。若修改了模型并希望更新网页，可安装所需的 Python、NumPy、Pillow、FFmpeg 和对应原片依赖，从本目录执行以下命令。请在可重建的副本中运行。

~~~sh
python tools/bake_model.py .
npm run build
~~~

原片和实时演示分别构建，修改模型不会自动改写 film.mp4。若需更新影片，须从原片工程再导出，更新影片、缩略图及音轨。


## 画廊与许可

[所有作品](../../README.md) · [制作提示词](PROMPTS.md) · [代码许可](../../LICENSE) · [Three.js 声明](THREE-LICENSE.txt)

网页源文件位于 src，原片工程在 original。构建后 index.html 和 film.mp4 一起用于画廊展示，独立分享请使用生成的 PRISM-01-Demo.html。第三方素材仍遵循各自许可。
