# Remotion Gallery

**Single-file HTML animation showcase**

[中文](README.md) · **English**

![Remotion Gallery](preview.png)

▶ **Live gallery (plays in the browser)** — <https://mlf631666711-cloud.github.io/remotion-gallery/>

A collection of HTML animations we build. Every piece is a **zero-dependency single-file HTML** — double-click to play, no build step, readable source. Pieces with an audio track also ship a rendered MP4.

## Demos

| # | Demo | Length | Watch | Source |
|---|---|---|---|---|
| 01 | 科技七雄 · 十年市值赛跑<br /><sub>Magnificent 7 · Market Cap Race</sub> | 10.4s | [▶ Play](https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/) | [Folder](demos/mag7-market-cap-race/) |
| 02 | Pulse · 29 秒 MG 宣传片<br /><sub>Pulse · A 29-second MG Promo</sub> | 29s | [▶ Plays on open](https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/) | [Folder](demos/pulse-mg-promo/) |

## Repository layout

```
.
├── index.html                      # Gallery home (card wall)
├── preview.png                     # Repo cover / social preview
├── favicon.svg
├── README.md  README.en.md  LICENSE
└── demos/
    ├── mag7-market-cap-race/       # Demo 01
    │   ├── index.html              # Detail page (player + entry points)
    │   ├── effects.html            # Main file: double-click to play
    │   ├── effects.render.html     # Export build: frame-seekable
    │   ├── mag7_1920x1080.mp4      # Rendered video
    │   ├── preview.png             # 1920×1080 end-card still
    │   └── thumb.png               # 960px card thumbnail
    └── pulse-mg-promo/             # Demo 02
        ├── index.html              # Detail page (animation embedded, plays on open)
        ├── pulse-mg-promo.html     # Main file: double-click to play
        ├── pulse-mg-promo.render.html   # Export build: frame-seekable
        ├── preview.png             # 1920×1080 still
        └── thumb.png               # 960px card thumbnail
```

## Adding a new demo

**1. Create a folder** — one demo per folder; never pile files into the root:

```
demos/<slug>/            # kebab-case slug, e.g. spring-launch-teaser
  ├── index.html         # detail page (copy demo 01 and adapt)
  ├── <main>.html        # zero-dependency, double-click to play
  ├── <main>.render.html # exposes window.__seek(t) / window.__duration
  ├── <slug>_1920x1080.mp4 # rendered video (drop the line if there isn't one — don't fake a silent mp4)
  ├── preview.png        # 1920×1080 end-card still
  └── thumb.png          # card thumbnail
```

**2. Make a card thumbnail** (don't hang a 1080p still on the home page):

```bash
ffmpeg -y -i preview.png -vf scale=960:-1 thumb.png
```

**3. Add it to the home page** — copy one whole `<article class="card">` inside `.grid` in the root `index.html`, then update the cover path, title, description, tags, the three links and the index number.

**4. Register it** — add a row to the Demos table above, then:

```bash
git add -A && git commit -m "add: <demo name>" && git push
```

## House rules every demo follows

- **Zero dependency** — no CDN, no packages. One HTML file dropped into a browser just runs.
- **Two builds per demo** — the main file is for watching; the `.render.html` file is for exporting. It exposes `window.__seek(t)` and `window.__duration`, with all CSS animation and accumulated state stripped out, so the same `t` renders byte-identically every run.
- **Detail page plays** — every `demos/<slug>/index.html` plays the video on open and links back to the gallery.
- **Video naming** — `<slug>_1920x1080.mp4`, 1920×1080 / 30fps / H.264. If the audio is synthesized live with Web Audio, ship the HTML only — don't bolt on a silent mp4 just to match the pattern.

---

## Demo 01 · Magnificent 7 · A Decade of Market Cap Race

**科技七雄 · 十年市值赛跑（2014 → 2024）**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/>

A zero-dependency, single-file HTML data animation: seven tech giants race bar-by-bar through ten years of market cap. The title card pops in letter by letter under a light sweep, the bars grow from real year-end market-cap values while their ranking eases into place, and the end card calls out NVIDIA's roughly **300×** decade.

> All file names below live in `demos/mag7-market-cap-race/`.

### Files

| File | Description |
|---|---|
| `effects.html` | **Original build.** Self-contained single file (zero external dependencies) — double-click to play. Driven by CSS `@keyframes` + `requestAnimationFrame`. |
| `effects.render.html` | **Frame-render build.** Exposes `window.__seek(t)` / `window.__duration`. All CSS animation and accumulated state removed (particles replay deterministically), so any `t` resolves independently — required for stable frame-by-frame export. |
| `mag7_1920x1080.mp4` | Rendered video: 1920×1080 / 30 fps / 10.4 s / 1.6 MB |
| `preview.png` | Still frame from the end card (the detail-page cover) |

### Turning the HTML into an MP4

```
1. Open effects.render.html with Playwright / Puppeteer
2. For each t (t = i/30, i = 0..N-1): call window.__seek(t), then screenshot
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

To supersample, screenshot with `deviceScaleFactor: 2` (renders at 3840×2160) and downsample while encoding with `-vf scale=1920:1080`.

### Two implementation gotchas

- **Bar width is clamped**: `pct = clamp(v / dynMax * 100, 2, 94)`. So the shortest bar (Tesla) looks longer than a strictly linear scale would suggest — that is the intentional 2% floor, not a bug.
- **`effects.html` does not satisfy the frame-seek contract**: it relies on CSS animation plus rAF accumulated state, so the same `t` can render differently across two runs. Use `effects.render.html` for export.

---

## Demo 02 · Pulse · A 29-second MG Promo

**Pulse · 29 秒 MG 宣传片**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/>

A 29-second product promo: notifications everywhere → one inbox catches them → drag a card on the board → one sentence turns into a weekly report → the numbers collapse into a wordmark. **Not a single asset file**: the whole film is drawn frame by frame on one canvas, and the sound effects and score are synthesized live with Web Audio. The picture is a pure function of the frame number, so dragging the scrubber reproduces any moment instantly.

> Every file name below lives in `demos/pulse-mg-promo/`.

### Files

| File | Description |
|---|---|
| `pulse-mg-promo.html` | **Main file.** Self-contained single file (zero external dependencies) — double-click to play. Ships its own control bar (play / pause, scrub, sound toggle). |
| `pulse-mg-promo.render.html` | **Export build.** No rAF auto-run, no audio. Exposes `window.__seek(t)` / `window.__duration` / `window.__frame(f)`; the same `t` renders identically every run. |
| `preview.png` | Still frame (detail-page cover) |

No mp4: the audio is synthesized live, so a silent render would be pointless — a real export means recording the audio track separately first.

### Turning it into frames

```
1. Open pulse-mg-promo.render.html with Playwright / Puppeteer (viewport 1920×1080)
2. For each t (t = i/30, i = 0…869): call window.__seek(t), then screenshot
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### One implementation gotcha

- **No accumulated state inside `draw()`** — arbitrary seeking only works because the picture depends on the frame number alone. The moment you write `x += dt`, the same frame renders differently on two runs and the scrubber drifts.

## License

Code is free to study and remix. Data in each demo is compiled from public sources — credits are listed in the demo section.
