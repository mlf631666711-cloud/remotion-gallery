# Remotion Gallery

**单文件 HTML 动画作品集 · Single-file HTML animation showcase**

**中文** · [English](README.en.md)

![Remotion Gallery](preview.png)

▶ **在线直接看（点开即播）**：<https://mlf631666711-cloud.github.io/remotion-gallery/>

这里放我们做的 HTML 动画。每个作品都是一份零依赖的单文件 HTML：双击就播，不用构建，源码能读。有现成成片的附 MP4；音轨是现场合成的，就只交 HTML。

## 作品

| # | 作品 | 时长 | 在线看 | 源码 |
|---|---|---|---|---|
| 01 | 科技七雄 · 十年市值赛跑<br /><sub>Magnificent 7 · Market Cap Race</sub> | 10.4s | [▶ 播放](https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/) | [目录](demos/mag7-market-cap-race/) |
| 02 | Pulse · 29 秒 MG 宣传片<br /><sub>Pulse · A 29-second MG Promo</sub> | 29s | [▶ 即点即看](https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/) | [目录](demos/pulse-mg-promo/) |
| 03 | MG 宣传片——语音转动画<br /><sub>Voice to Animation · A 52-second MG Promo</sub> | 52s | [▶ 即点即看](https://mlf631666711-cloud.github.io/remotion-gallery/demos/voice-to-animation/) | [目录](demos/voice-to-animation/) |
| 04 | MG动画-动效库宣传<br /><sub>Motion Library Promo · A 40-second Canvas Film</sub> | 40.56s | [▶ 即点即看](https://mlf631666711-cloud.github.io/remotion-gallery/demos/motion-library-promo/) | [目录](demos/motion-library-promo/) |
| 05 | MG 宣传片——Halo WebStage<br /><sub>Halo WebStage · A 34-second Product Film</sub> | 34s | [▶ 即点即看](https://mlf631666711-cloud.github.io/remotion-gallery/demos/halo-webstage-promo/) | [目录](demos/halo-webstage-promo/) |
| 06 | MG产品介绍<br /><sub>Landian L01 · A 29-second Product Intro</sub> | 29.63s | [▶ 即点即看](https://mlf631666711-cloud.github.io/remotion-gallery/demos/mg-product-intro/) | [目录](demos/mg-product-intro/) |

## 目录结构

```
.
├── index.html                      # 画廊首页（卡片墙）
├── preview.png                     # 仓库封面 / 社交分享图
├── favicon.svg
├── README.md  README.en.md  LICENSE
└── demos/
    ├── mag7-market-cap-race/       # 作品 01
    │   ├── index.html              # 详情页（在线播放 + 入口）
    │   ├── effects.html            # 主文件：双击即播
    │   ├── effects.render.html     # 出片用：可逐帧 seek
    │   ├── mag7_1920x1080.mp4      # 成片
    │   ├── preview.png             # 1920×1080 落版静帧
    │   └── thumb.png               # 960 宽卡片缩略图
    ├── pulse-mg-promo/             # 作品 02
    │   ├── index.html              # 详情页（内嵌动画，打开即在播）
    │   ├── pulse-mg-promo.html     # 主文件：双击即播
    │   ├── pulse-mg-promo.render.html   # 出片用：可逐帧 seek
    │   ├── preview.png             # 1920×1080 静帧
    │   └── thumb.png               # 960 宽卡片缩略图
    ├── voice-to-animation/         # 作品 03
    │   ├── index.html              # 详情页
    │   ├── voice-to-animation.html # 主文件：双击即播，自带播放条
    │   ├── voice-to-animation.render.html   # 出片用：可逐帧 seek
    │   ├── preview.png             # 1920×1080 静帧
    │   └── thumb.png               # 960 宽卡片缩略图
    ├── motion-library-promo/       # 作品 04
    │   ├── index.html              # 详情页
    │   ├── motion-library-promo.html # 主文件：自带分镜 / 倍速 / 音轨开关
    │   ├── motion-library-promo.render.html   # 出片用：可逐帧 seek
    │   ├── preview.png             # 1920×1080 静帧
    │   └── thumb.png               # 960 宽卡片缩略图
    ├── halo-webstage-promo/        # 作品 05
    │   ├── index.html              # 详情页（iframe 用 ?embed=1）
    │   ├── halo-webstage-promo.html # 主文件：截图与音效都已内联，2.3MB
    │   ├── halo-webstage-promo.render.html   # 出片用：剥掉音频，留 6 张截图
    │   ├── preview.png             # 1920×1080 静帧（t=8.0 模块下落拼页）
    │   └── thumb.png               # 960 宽卡片缩略图
    └── mg-product-intro/           # 作品 06
        ├── index.html              # 详情页（iframe 用 ?embed=1）
        ├── mg-product-intro.html   # 主文件：113 张图 + 字体 + 配乐全内联，22MB
        ├── mg-product-intro.render.html   # 出片用：切掉配乐与播放条
        ├── preview.png             # 1920×1080 静帧（t=13.0 功能卡）
        └── thumb.png               # 960 宽卡片缩略图
```

## 所有作品共同遵守的约定

- **零依赖**：不引 CDN、不装包。一份 HTML 丢进浏览器就能跑。
- **一作品两版本**：`.html` 给你看，`.render.html` 给出片用。后者暴露 `window.__seek(t)` 与 `window.__duration`，剥掉 CSS 动画和累积状态，保证同一个 `t` 反复渲染结果一致。
- **详情页可播**：每个 `demos/<slug>/index.html` 都能直接播，并带返回画廊的入口。
- **成片命名**：`<slug>_1920x1080.mp4`，1920×1080 / 30fps / H.264。声音如果是 Web Audio 现场合成的，就只交 HTML，不用为了凑格式补一个静音 mp4。

---

## 作品 01 · 科技七雄 · 十年市值赛跑

**Magnificent 7 · A Decade of Market Cap（2014 → 2024）**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/>

七家科技巨头十年市值条形赛跑。片头逐字弹入 + 扫光，条形按真实市值逐年插值增长、名次实时换位，落版突出英伟达十年约 300 倍。

> 以下提到的文件名都在 `demos/mag7-market-cap-race/` 目录下。

### 文件

| 文件 | 说明 |
|---|---|
| `effects.html` | **原始版**。自包含单文件（零外部依赖），双击即播。由 CSS `@keyframes` + `requestAnimationFrame` 驱动 |
| `effects.render.html` | **逐帧渲染版**。暴露 `window.__seek(t)` / `window.__duration`，剥离全部 CSS 动画与累积状态（粒子改确定性重放），任意 t 可独立求解，出片时不会两帧一个样 |
| `mag7_1920x1080.mp4` | 成片：1920×1080 / 30fps / 10.4s / 1.6MB |
| `preview.png` | 落版静帧（详情页封面） |

### 逐帧渲染成片（如何从 HTML 得到 mp4）

```
1. 用 Playwright/Puppeteer 打开 effects.render.html
2. 逐 t（t = i/30，i = 0..N-1）执行 window.__seek(t)，截图
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

若要高倍超采样：截图时用 `deviceScaleFactor: 2`（渲染 3840×2160），编码时 `-vf scale=1920:1080` 降采样。

### 两个实现细节（改的时候别踩）

- **条宽有夹取**：`pct = clamp(v / dynMax * 100, 2, 94)`。所以最小值那根（特斯拉）看起来比线性比例长，这是设计下限 2%，不是 bug。
- **`effects.html` 不满足逐帧 seek 契约**：它用 CSS 动画 + rAF 累积状态，同一 t 两次渲染结果可能不同。要出片请用 `effects.render.html`。

---

## 作品 02 · Pulse · 29 秒 MG 宣传片

**Pulse · A 29-second MG Promo**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/>

29 秒产品宣传片：消息满天飞 → 一个入口接住 → 看板拖一下 → 一句话生成周报 → 数据收束到字标。全片**没有一个素材文件**：画面由一个 canvas 逐帧画出来，音效和配乐由 Web Audio 现场合成；画面是帧号的纯函数，任意拖动进度条都能立刻重现。

> 以下提到的文件名都在 `demos/pulse-mg-promo/` 目录下。

### 文件

| 文件 | 说明 |
|---|---|
| `pulse-mg-promo.html` | **主文件**。自包含单文件（零外部依赖），双击即播，自带播放条（播放 / 暂停、拖动进度、声音开关） |
| `pulse-mg-promo.render.html` | **出片版**。不自跑 rAF、不出声，暴露 `window.__seek(t)` / `window.__duration` / `window.__frame(f)`，同一个 t 反复取结果一致 |
| `preview.png` | 静帧（详情页封面） |

没有 mp4：音效与配乐是实时合成的，静音成片没有意义；要成片得先把音轨单独录一遍。

### 逐帧渲染成片

```
1. 用 Playwright/Puppeteer 打开 pulse-mg-promo.render.html（视口 1920×1080）
2. 逐 t（t = i/30，i = 0…869）执行 window.__seek(t)，截图
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### 一个实现细节（改的时候别踩）

- **别在 `draw()` 里放累积状态**：这个作品能任意 seek，全靠画面只由帧号决定。一旦写 `x += dt` 这种，同一帧两次渲染就不一样了，进度条会漂。

---

## 作品 03 · MG 宣传片——语音转动画

**Voice to animation · 52 秒 MG 宣传片**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/voice-to-animation/>

一支语音转动画的宣传片。开场「说」字被斜着擦开，声波柱跟着起来，接着整句「把一段口播，变成一支片子」逐字到位；这句话被吸进输入胶囊，点一下，五枚功能币炸开，工作台从一枚调色币里长出来。后面是四张卡对应四个环节、出片口盖三次章、六张画面墙碎成 40 片；结尾客户抛来一句「如果颜色再活泼一点？」，海报当场换个配色、再补几笔贴纸、把字号放大，然后导出落版。

13 段、52 秒。画面只有一块 canvas，图是画出来的，声音是算出来的，仓库里没有一张图或一段音频。配乐 120 BPM，每个切点压在小节线上、提前 30 毫秒切；音效和鼓点用振荡器加噪声现场合成。

> 以下提到的文件名都在 `demos/voice-to-animation/` 目录下。

### 文件

| 文件 | 说明 |
|---|---|
| `voice-to-animation.html` | **主文件**。自包含单文件（零外部依赖），双击即播，自带播放条（播放 / 暂停、拖动进度、声音开关） |
| `voice-to-animation.render.html` | **出片版**。不自跑 rAF、不出声，暴露 `window.__seek(t)` / `window.__duration` / `window.__frame(f)` |
| `preview.png` | 静帧（t=4.0 的标题卡，详情页封面） |

没有 mp4：配乐是 OfflineAudioContext 一次烘出 52 秒，静音成片没有意义。

### 逐帧渲染成片

```
1. 用 Playwright/Puppeteer 打开 voice-to-animation.render.html（视口 1920×1080）
2. 逐 t（t = i/30，i = 0…1559）执行 window.__seek(t)，截图
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### 四个实现细节（改的时候别踩）

- **得点一下才出声**：`AudioContext` 要用户手势才能 `resume()`。页面打开时是暂停加一层遮罩，这是浏览器的规矩，不是坏了。
- **画布是 1.5 倍**：逻辑坐标按 1280×720 写，`ctx.setTransform(S,0,0,S,0,0)` 之后落在 1920×1080 上。改位置按逻辑值算，别按导出像素算。
- **切点提前 30 毫秒**：`add()` 里 `const sh = s ? .03 : 0`，每段起点减 0.03 秒。听感是对的，但拿代码里的秒数去对时间轴，会差这一点。
- **配乐在页面打开时就开烘**：`makeSong()` 走的是离线上下文，不需要用户手势，所以一进来就开始烘这 52 秒。烘完再点，0.1 秒内就开播；刚打开立刻点，会先看到「配乐生成中…」，几秒取决机器。

---

## 作品 04 · MG动画-动效库宣传

**Motion library promo · 40.56 秒**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/motion-library-promo/>

一支动效库的宣传片。开场一句「下一镜 怎么演」，问句被交给搜索框，边搜边展开，十二张动效卡并列摆开。然后穿进主卡，输入框展开成工作台，这组卡再换几个角度看：景深接力、切牌、横竖窗重排。中段是文字：光学推近、失焦显影、基线卷入，一张卡变出十二种文字效果。后半段把 HTML 复制出来发给 Agent，生成一个「字形现场」页面，最后三十六种动效铺成墙，收成「动效库」字标。

40.56 秒，画面全部由一块 canvas 画出来。卡片是投影贴图：每张按网格切成三角形做仿射映射，侧过来也不糊，没有 CSS 3D，也没有预渲染帧。配乐和音效走两条独立总线，各自能关。

> 以下提到的文件名都在 `demos/motion-library-promo/` 目录下。

### 文件

| 文件 | 说明 |
|---|---|
| `motion-library-promo.html` | **主文件**。自包含单文件（零外部依赖），双击即播，自带播放条（分镜 / 倍速 / 配乐 / 音效 / 全屏） |
| `motion-library-promo.render.html` | **出片版**。剥掉 rAF 与音频，只暴露 `window.__seek(t)` / `window.__duration` / `window.__frame(f)` |
| `preview.png` | 静帧（t=3.0 的动效库窗口，详情页封面） |

没有 mp4：配乐与音效是 Web Audio 现场合成的，静音成片没有意义。

### 逐帧渲染成片

```
1. 用 Playwright/Puppeteer 打开 motion-library-promo.render.html（视口 1920×1080）
2. 逐 t（t = i/30，i = 0…1216）执行 window.__seek(t)，截图
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### 三个实现细节（改的时候别踩）

- **片长是算出来的**：`DURATION = +(OUT + 31 - previous.outroStart).toFixed(2)`，得 40.56。改任何一段的长度，这行要跟着动，不然进度条、音轨和分镜表会互相错位。
- **卡片不是 DOM**：每张卡按网格切成三角形做仿射映射（`triangle()` + `project()`），所以斜着摆也不糊。想改相机就改 `cam` 那几个参数，别去页面里找卡片元素。
- **出片版不吃播放器**：`window.render(t)` 只按秒数画，同一个 t 两次像素一致。倍速、分镜跳转、两条音轨都在主文件里，出片版一律不留。

## 作品 05 · MG 宣传片——Halo WebStage

**Halo WebStage · 34.00 秒**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/halo-webstage-promo/>

给一个产品拍的产品片。开场一个空输入框，敲进一个链接；页面被采下来，十三个模块逐块下落拼成整页，再扫一遍光。接着是动效墙：二十五种推进悬停里挑五种连着演，中间插一张蓝图扫描。后半段换链接、再采一次，用一个自由框选的高光区域把重点圈住，两倍裁切预览实时同步。最后一镜是导出面板，4K 60fps 的进度条真的在跑，落版两秒闭环。

34 秒里十二个镜头、十一刀转场。转场标注可以随时打开（按 A），屏幕上会标出这一刀是哪一式。

这块画布上有六张真的网页截图：三个 B 站视频页，桌面 2880 宽的长图加手机首屏。原工程把素材散在 `captures/` 里，四十四个文件二十四兆，这个片子只用其中六张。

> 以下提到的文件名都在 `demos/halo-webstage-promo/` 目录下。

### 文件

| 文件 | 说明 |
|---|---|
| `halo-webstage-promo.html` | **主文件**。15 段 CC0 拟音和 6 张截图都已内联成 data URI，2.3MB 单文件，双击即播 |
| `halo-webstage-promo.render.html` | **出片版**。切掉音频、审计面板和播放器，只暴露 `window.__seek(t)` / `window.__duration` / `window.__frame(f)` / `window.__fps` |
| `preview.png` | 静帧（t=8.0，模块下落拼完页、扫光扫到一半） |

没有 mp4：配乐是 120 BPM 十四小节的 Web Audio 合成母带，音效按拍点排进去，静音成片也说不清楚。

### 逐帧渲染成片

```
1. 用 Playwright/Puppeteer 打开 halo-webstage-promo.render.html（视口 1920×1080）
2. 逐 t（t = i/60，i = 0…2039）执行 window.__seek(t)，截图
3. ffmpeg -framerate 60 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

音轨另走一遍：主文件里把声音打开、整段录下来，再和帧序列合。

### 三个实现细节（改的时候别踩）

- **原文件搬不过来，得先补两处依赖**：它 `fetch('sfx/*.mp3')` 拉十五段拟音，又从 `captures/` 拉网页截图。直接拷 HTML 过去，进页面就是一片黑加十五条 404。做法是把音效原样转 base64，截图压到 1920 宽 webp 再转 base64，两边都塞回文件里，脚本跑一遍就复现。
- **出片版必须等图解码完**：`loadCaptureImg` 是异步的，`__seek(0)` 跑得太早会抽到一个没有截图的空帧，而且看起来像"片子第一帧就是空的"。所以给它加了一个 `window.__imgReady()`，出片版在 `Promise.all([fonts.ready, __imgReady()])` 之后才落位。
- **详情页内嵌走 `?embed=1`**：这个文件本身是一个工作台（页内大标题、播放条、转场导航、验收报告四块）。内嵌时加个查询参数把标题和两个折叠面板收起，只留画面和播放条。播放条在窄窗口会折成三到四行，写死比例总在某些宽度上裁掉它，所以详情页改成量出来：`stage` 高度 = 画布 16:9 + `bar.offsetHeight` + 内边距。

## 作品 06 · MG产品介绍

**Landian L01 · 29.63 秒**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/mg-product-intro/>

一盏磁吸随行灯的产品介绍。开场先把字标砸在蓝底上，灯体从产品台上转着升起来；接着是「四件结构」拆解，柔光灯头、暖光扩散、旋转旋钮、磁吸底座四个标注逐个亮；然后五台灯扇形排开、叠成阶梯，把三个功能词说完。

中段是五张功能卡片，一张一张翻：光型怎么调、磁吸怎么吸、旋钮怎么拧。翻完之后这五张叠回一摞，再重新摊开，给磁吸底座一个特写，灯体上下翻两次，「一放，归位」。最后落版回到字标。

29.63 秒，889 帧，30fps。

> 以下提到的文件名都在 `demos/mg-product-intro/` 目录下。

### 文件

| 文件 | 说明 |
|---|---|
| `mg-product-intro.html` | **主文件**。113 张图、两套字体、一段配乐全部内联成 data URI，22MB 单文件，双击即播 |
| `mg-product-intro.render.html` | **出片版**。切掉配乐与播放条，只暴露 `window.__seek(t)` / `window.__duration` / `window.__frame(f)` / `window.__fps` |
| `preview.png` | 静帧（t=13.0，「小巧灯身，轻松带走」那张功能卡） |

原文件本身已经是一个单文件，这次没有拆依赖这一步：图是一组渲染切片，功能卡和字标是画出来的，配乐是一段内联 M4A。

### 逐帧渲染成片

```
1. 用 Playwright/Puppeteer 打开 mg-product-intro.render.html（视口 1920×1080）
2. 逐 t（t = i/30，i = 0…888）执行 window.__seek(t)，截图
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

配乐另走一遍：从主文件里把 `window.landianAudio` 这段 base64 解出来写成 `.m4a`，直接混进音轨。

### 三个实现细节（改的时候别踩）

- **22MB 是它的真实体积，不是没压**：七十六张 webp 加三十五张 jpeg 再加两张 png，单张最宽 1920、最大 550KB，加起来十九兆，已经在合理区间。想变小只能降画质，那是另一件事，不要为了体积偷偷改画面。
- **它本来就能逐帧 seek**：原作者留了 `window.renderFrame(f)`，并把 `?t=` 和 `?scale=2` 做成导出模式（裸画布、无播放条）。出片版只是在它上面套一层 `__seek`，没有动任何绘制代码。`?scale=2` 可以出 3840×2160。
- **同 t 两次渲染差四个像素**：拿 14.5 秒那帧对拍，两次截图有 4 个像素灰度差不超过 2 级，位置在文字边缘。这是字形亚像素抗锯齿的抖动，不是状态泄漏。隔一帧再回来，差值还是那 4 个像素。

## 许可

代码可自由参考 / remix。各作品的数据为公开来源整理，署名见作品小节。
