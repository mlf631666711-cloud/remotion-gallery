# 动效模板

[在线选择模板](https://mlf631666711-cloud.github.io/remotion-gallery/?view=templates) · [卡片展播工程](prompt-cards/) · [六种卡片动效工程](card-motion/)

两套模板都能独立运行，使用浏览器内置的图形与媒体接口。下载 ZIP 并完整解压，打开其中的中文单文件 HTML 即可离线体验。每个工程目录的 README 说明了素材替换和视频导出方法。

## 维护画廊

- catalog.json 的前两项是两套模板的标题、简介、创作需求和制作拆解。其余六项按场景时间排序。每段时长 5 秒。
- tools.html 定义播放器内的整套提示词窗口。修改源文件后执行下方脚本，自动同步两套播放器、Markdown 文档和画廊数据。
- prompt-cards/src/stage.html 是展播网页源文件，index.html 由组装脚本生成。调整卡面文字后先按展播说明重新绘制卡面。
- card-motion/index.html 是六种动效的页面入口，其中 TOOLS 标记后的提示词窗口由脚本更新。prompts.js 的 DIRECTIONS 数组由 catalog.json 生成，PRODUCT_TESTS 保存八个短片示例。
- 预览封面为各工程的 cover.webp，六个分段缩略图为 scene-1.webp 至 scene-6.webp。

在仓库根目录用 Python 3.10 或更高版本执行以下命令。打包脚本仅使用标准库。

~~~sh
python templates/build.py
python -m http.server 8000
~~~

在浏览器访问 http://localhost:8000/?view=templates 。提交变更前检查 gallery/templates.js 和 downloads 中的两个 ZIP 是否同步更新。ZIP 包含单文件、可编辑代码、提示词和示例媒体。只将需要公开的工程文件放入这两个模板目录。
