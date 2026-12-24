# ECHO｜回响

从字标里跳出的一颗红球，引起 30 秒的几何变形。可以看完整短片，也可以在任何一帧停下，转动一个三维物体，改它的形状和材质，再导出模型。

![ECHO 分镜](assets/stills.jpg)

**30 秒 · 128 BPM · 64 拍 · Three.js / WebGL 2 / GLSL**

## 先看 Demo

下载源码后直接打开 [index.html](index.html)，保持 [film.mp4](film.mp4) 与网页在同一文件夹。网页不需要后端或外部 CDN。若浏览器限制本地文件，可以在项目根目录执行 `python -m http.server 8000 --bind 127.0.0.1`，然后打开 [本地演示](http://127.0.0.1:8000/)。

- **原片放映** 播放 720p60 的 H.264 分享版，音乐和音效来自原片。适合优先看镜头衔接与节拍。
- **3D 实验室** 根据相同时间轴重新计算曲面。点「金属结」或「花轮」试试，拖动画面旋转，滚轮缩放，双击画面复位视角。侧栏可以调整体量、形变与材质，打开线框或自转。重置按钮会同时恢复视角和造型参数。
- **制作提示词** 在网页中复制或保存。也可以直接阅读 [PROMPTS.md](PROMPTS.md)，其中保留人工提示词和一份含成片复现、网页移植方法的拆解提示词。

空格播放或暂停，左右方向键逐帧移动，按住 Shift 再按方向键前后跳一秒。M 控制静音，L 控制循环，F 切换全屏。键盘调整参数时，方向键由该控件使用。

## 导出静态模型

「导出模型 · GLB」读取当前帧 GPU 顶点变形后的结果。GLB 保存模型的顶点、法线、基础颜色和近似的金属 / 非金属材质。相机视角、显示缩放、自转和线框属于查看工具。动画、镜面环境、屏幕字形、背景、声音和后期保留在网页工程内。导入其他渲染器时可为镀铬材质添加环境光。球阵包含大量几何，建议在桌面浏览器导出。

| 样例 | 时刻 | 三角面 |
| --- | --- | --- |
| [金属结](examples/ECHO_05_654.glb) | 10.900 秒 | 73,728 |
| [花轮](examples/ECHO_09_1390.glb) | 23.167 秒 | 138,240 |

## 开发和打包

在根目录执行以下命令。测试使用 Node.js 24。首次安装依赖需要网络。

```sh
npm ci
npm run build
```

构建输出如下。

| 输出 | 分享场景 |
| --- | --- |
| `ECHO-Demo.html` | 单文件，含影片、编辑器与提示词。适合直接发给朋友。 |
| `ECHO-Realtime.html` | 单文件，无视频轨，内嵌音乐和 Three.js。放映与编辑均为实时渲染。 |
| 作品目录 | 静态站点，HTML 与视频分开加载。适合托管。 |

实时模式需要 WebGL 2。帧率取决于设备。实时版为控制渲染成本降低了网格细分和采样数，细边抗锯齿、运动模糊和近景反射与离线原片有所差异。若设备不支持 WebGL 2，请选择含视频的放映版本。

## 修改作品

| 入口 | 负责内容 |
| --- | --- |
| `original/common.glsl`、`original/bg.glsl` | 主色、运动缓动、字标、纸面和片尾 |
| `original/mesh.glsl` | 球、波纹、管带和倒角方框的参数曲面 |
| `original/light.glsl`、`post.glsl`、`finish.glsl` | 棚灯反射、遮挡、辉光和颗粒 |
| `src/scene.js` | 将原片 GLSL 适配到 Three.js。含网页控件对几何的修改 |
| `src/export.js` | 用变换反馈读回三维顶点，生成 GLB |
| `src/app.js`、`src/page.html`、`src/style.css` | 播放和时间轴、界面、交互、提示词 |
| `original/render.py`、`original/score.py` | 离线渲染器、合成器与音效 |
| `build.mjs` | 打包脚本。页面资源在构建时注入 |

实时与离线共用 GLSL。若修改着色器中被网页适配器引用的语句，请同步更新 `src/scene.js` 的替换点。编辑实时几何后，重新构建即可看到变化。原片放映使用已压制的视频，若希望它也同步变化，请重新渲染并替换 `film.mp4`。轻量版音轨来自 `assets/score.mp3`。封面和镜头条来自 `assets/cover.webp`、`assets/reel.webp`。

## 重新渲染原片

可选步骤。需要 Python、OpenGL 4.3、带 libx264 和 AAC 编码器的 FFmpeg。随附依赖版本对应制作时使用的 Windows 和 Python 3.14 环境。建议在独立虚拟环境内安装。

```sh
python -m pip install -r original/requirements.txt
python original/make.py --quick
```

预览输出为 `original/ECHO_preview.mp4`。去掉 `--quick` 后生成 4K60 和 1080p60 两版，随后检查时长、音轨和首尾帧。生成的音频与中间文件在 `original/work/`，再次执行会覆盖同名输出。原始 4K 大文件未纳入网页仓库。


## 画廊与许可

[所有作品](../../README.md) · [制作提示词](PROMPTS.md) · [代码许可](../../LICENSE) · [Three.js 声明](THREE-LICENSE.txt)

网页源文件位于 src，原片工程在 original。构建后 index.html 和 film.mp4 一起用于画廊展示，独立分享请使用生成的 ECHO-Demo.html。第三方素材仍遵循各自许可。
