# 卡片展播

[在线体验](https://mlf631666711-cloud.github.io/remotion-gallery/templates/prompt-cards/) · [展播提示词](PROMPTS.md) · [下载源码](https://mlf631666711-cloud.github.io/remotion-gallery/downloads/prompt-cards.zip)

八张卡片依次抽出提示词与影片摘录，最后合拢为 Remotion Gallery 标识。横屏向右抽页，竖屏向下展开。使用方向键、手指滑动或下方圆点切换，回车抽卡，空格暂停或继续。默认静音，点击扬声器开启配乐。

顶部「展播提示词」提供模板的创作需求和制作拆解。下方「查看提示词」显示当前短片的两版提示词，阅读窗口里的「作品源码」指向对应产品动画。右下角「模板源码」下载整套展播工程。

## 本地运行

解压 ZIP 后直接打开「提示词展播.html」，无需联网。仓库中的 index.html 按需加载媒体，可在仓库根目录执行 python -m http.server 8000 后访问 http://localhost:8000/templates/prompt-cards/ 。下载按钮与返回画廊的链接需要联网。

## 编辑

在 src/briefs.json 编辑八部作品的标题、风格、人工提示词和拆解稿。保留 slug，数组顺序决定出场顺序。src/project.py 定义素材编号。卡面使用 art/objXX.png 透明主图，site/0.mp4 至 site/7.mp4 是网页片段，snips 下保存高码率片段。替换时保持新旧素材时长一致。修改动效请编辑 motion.js，交互在 player.js，纸张排版在 design.js。stage.html 控制播放界面。

在 src 目录运行以下命令。重新绘制卡面需要 Chrome、Playwright、微软雅黑和 Noto Sans SC，字体替换可能改变换行。只改播放交互时可跳过前两条命令。

~~~sh
python -m pip install playwright
python paint.py
python assemble.py
python assemble.py --web
~~~

前一条组装命令输出离线单文件，带 --web 的命令更新拆分加载的 index.html。请用 Python 3.10 或更高版本。

## 导出视频

先完成上面的 paint.py 步骤以生成高清纹理。安装 Node.js、FFmpeg 和支持 OpenGL 3.3 的驱动，在 src 中运行下列命令。每张卡 6 秒，收尾 4 秒，共 52 秒。

~~~sh
python -m pip install moderngl pillow numpy opencv-python
python render.py --x264 --samples 14
python render.py --x264 --portrait --width 1080 --samples 14 --name out/vertical.mp4
ffmpeg -i out/silent.mp4 -i out/score.mp3 -c copy -t 52 -movflags +faststart ../landscape.mp4
ffmpeg -i out/vertical.mp4 -i out/score.mp3 -c copy -t 52 -movflags +faststart ../portrait.mp4
~~~

仓库自有代码采用 [MIT](LICENSE) 许可。示例内容来自 [Remotion Gallery 作品目录](https://github.com/mlf631666711-cloud/remotion-gallery/tree/main/demos)。示例配乐在 src/out/score.mp3。演示画面及标识保留各自归属。
