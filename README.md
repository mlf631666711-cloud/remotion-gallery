# Remotion Gallery

**单文件 HTML 动画作品集 · Single-file HTML animation showcase**

**中文** · [English](README.en.md)

![Remotion Gallery](preview.png)

▶ **在线直接看（点开即播）**：<https://mlf631666711-cloud.github.io/remotion-gallery/>

这里放我们做的 HTML 动画：每个作品都是一份**零依赖的单文件 HTML**，双击即播、不需要构建、源码可读；有音轨的另附渲染好的 MP4 成片。

## 作品

| # | 作品 | 时长 | 在线看 | 源码 |
|---|---|---|---|---|
| 01 | 科技七雄 · 十年市值赛跑<br /><sub>Magnificent 7 · Market Cap Race</sub> | 10.4s | [▶ 播放](https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/) | [目录](demos/mag7-market-cap-race/) |
| 02 | Pulse · 29 秒 MG 宣传片<br /><sub>Pulse · A 29-second MG Promo</sub> | 29s | [▶ 即点即看](https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/) | [目录](demos/pulse-mg-promo/) |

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
    └── pulse-mg-promo/             # 作品 02
        ├── index.html              # 详情页（内嵌动画，打开即在播）
        ├── pulse-mg-promo.html     # 主文件：双击即播
        ├── pulse-mg-promo.render.html   # 出片用：可逐帧 seek
        ├── preview.png             # 1920×1080 静帧
        └── thumb.png               # 960 宽卡片缩略图
```

## 加一个新作品

**1. 建目录** —— 一个作品一个目录，别往根目录堆：

```
demos/<slug>/            # slug 用短横线命名，如 spring-launch-teaser
  ├── index.html         # 详情页（可复制作品 01 的改）
  ├── <主文件>.html       # 零依赖，双击即播
  ├── <主文件>.render.html# 暴露 window.__seek(t) / window.__duration
  ├── <slug>_1920x1080.mp4 # 成片（没有就整行不要，别硬造一个静音的）
  ├── preview.png        # 1920×1080 落版静帧
  └── thumb.png          # 卡片缩略图
```

**2. 压一张卡片缩略图**（首页别直接挂 1080p 原图）：

```bash
ffmpeg -y -i preview.png -vf scale=960:-1 thumb.png
```

**3. 上首页** —— 在根 `index.html` 的 `.grid` 里复制一整段 `<article class="card">`，改封面路径、标题、描述、标签、三个链接、左上角序号。

**4. 登记** —— 在上面那张「作品」表里加一行，然后：

```bash
git add -A && git commit -m "add: <作品名>" && git push
```

## 所有作品共同遵守的约定

- **零依赖**：不引 CDN、不装包。一份 HTML 丢进浏览器就能跑。
- **一作品两版本**：主文件负责"好看好播"，`.render.html` 负责"可出片"——暴露 `window.__seek(t)` 与 `window.__duration`，剥离 CSS 动画与一切累积状态，保证同一个 `t` 反复渲染结果完全一致。
- **详情页可播**：每个 `demos/<slug>/index.html` 打开就能看片，并带返回画廊的入口。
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
| `effects.render.html` | **逐帧渲染版**。暴露 `window.__seek(t)` / `window.__duration`，剥离全部 CSS 动画与累积状态（粒子改确定性重放），任意 t 可独立求解 —— 用于稳定逐帧出片 |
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

## 许可

代码可自由参考 / remix。各作品的数据为公开来源整理，署名见作品小节。
