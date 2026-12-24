# 一张卡片，六种用法

直接打开 index.html 即可播放。浏览器若限制本地媒体读取，请打开同目录的单文件 HTML（如尚未生成，请运行 python build.py）。视频与卡面已保存在本地，返回画廊与下载链接需要网络。

- 选任意一段，或按 1 到 6 跳转。空格播放与暂停。右侧的「复制动效提示词」会复制当前这段动效的需求。
- 点「改写提示词」，选「做动画短片」或「做卡片动效」。选定示例后可以切换简短需求与详细制作参考。改动只保留在本页，刷新前请先复制。这里编辑的是要发给模型的文字，预览仍然播放原素材。
- 第 5 段可以拖动画面比较同一帧的黑白预览和原片色彩。浏览器仅对左边去色，没有使用未经调色的原始素材。
- 展开“换成自己的素材试播”选择一张竖版封面、一段横版短片，再改角标标题和副标题。网页不上传素材，刷新恢复示例。音频使用独立的示例配乐，视频本身静音。
- 网页里的临时替换仅供试播。制作自己的可分享文件，请修改下列源文件，再运行 build.py。

## 长期替换

| 文件 | 修改内容 |
| --- | --- |
| media/moka.mp4 | 换成自己的横屏 H.264 MP4，保持原文件名。示例为 24 秒。 |
| media/card-2.webp | 主卡，推荐 500 × 670 或同比例高清 WebP。示例卡面已包含标题和图像，请替换整张。 |
| media/card-0.webp 至 card-7.webp | 其余扇形卡片和资料袋中的封面，按需更换。 |
| config.js | 角标、三章标题、三张分镜名称、片尾文案与地址。shotsAt 依次选三张章节图和三张分镜图，数值按 24 秒参考轴等比例映射。 |
| motion.js | 开场、章节、角标、分镜、对比和资料袋的绘制逻辑。videoAt 函数指定原片与样片的时间关系。 |
| player.js | 播放、暂停、替换素材与复制。调整 videoAt 时间曲线时也要同步更新播放速率。 |
| prompts.js | PRODUCT_TESTS 保存 8 条动画短片需求，DIRECTIONS 保存原版抽卡和六种变体。短片的 prompt 为人工提示词，reference 为拆解提示词。 |
| media/music.mp3 | 30 秒配乐。换曲时注意清理原片音轨，避免重叠。 |

开始前也可把素材文件夹备份一份。开场与收尾均使用预先排好的封面，修改角标文案不会改写图片中的文字。编辑品牌时一并检查 config.js、index.html 的顶栏和 motion.js 中的 mark 绘制函数。

## 生成单文件与视频

在此目录执行。打包网页只用 Python 3.10 或更高版本的标准库。

~~~sh
python build.py
~~~

导出视频还需 Chrome、Playwright 和带 libx264 的 FFmpeg。默认 1920×1080、30 fps、30 秒，分段点落在每 5 秒。第二条导出命令省略上方教程标注，保留属于画面内容的角标、分镜及片尾资料信息。脚本会在本目录生成同名输出文件。

~~~sh
python -m pip install playwright
python render.py
python render.py --clean
~~~

## 来源

示例采用 [Remotion Gallery](https://github.com/mlf631666711-cloud/remotion-gallery) 的八张作品封面与 [MOKA-MINI](https://github.com/mlf631666711-cloud/remotion-gallery/tree/main/demos/moka-mini) 的画面。视频摘用画面时移除了原片音轨。本模板用 Canvas 2D 与原生 JavaScript 实现，示例配乐已存为 media/music.mp3。代码附仓库 MIT 许可文本，演示画面与标识保留各自归属。

## 提示词与分享

[在线体验](https://mlf631666711-cloud.github.io/remotion-gallery/templates/card-motion/) · [整套与六段提示词](PROMPTS.md) · [ZIP 源码包](https://mlf631666711-cloud.github.io/remotion-gallery/downloads/card-motion.zip)

在网址后添加 ?scene=1 至 ?scene=6，可从指定动效开始播放。点击顶部「整套提示词」获取全部设计要求。点击「改写提示词」可逐段修改和复制。
