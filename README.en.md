# Remotion Gallery

**Single-file HTML animation showcase**

[中文](README.md) · **English**

![Remotion Gallery](preview.png)

▶ **Live gallery, plays in the browser**: <https://mlf631666711-cloud.github.io/remotion-gallery/>

We build HTML animations. Each one is a single zero-dependency file: double-click and it plays, no build step, the source stays readable. Where a rendered video exists we ship the MP4; where the audio is synthesized live, we ship the HTML and say so.

## Demos

| # | Demo | Length | Watch | Source |
|---|---|---|---|---|
| 01 | 科技七雄 · 十年市值赛跑<br /><sub>Magnificent 7 · Market Cap Race</sub> | 10.4s | [▶ Play](https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/) | [Folder](demos/mag7-market-cap-race/) |
| 02 | Pulse · 29 秒 MG 宣传片<br /><sub>Pulse · A 29-second MG Promo</sub> | 29s | [▶ Plays on open](https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/) | [Folder](demos/pulse-mg-promo/) |
| 03 | MG 宣传片——语音转动画<br /><sub>Voice to Animation · A 52-second MG Promo</sub> | 52s | [▶ Plays on open](https://mlf631666711-cloud.github.io/remotion-gallery/demos/voice-to-animation/) | [Folder](demos/voice-to-animation/) |
| 04 | MG动画-动效库宣传<br /><sub>Motion Library Promo · A 40-second Canvas Film</sub> | 40.56s | [▶ Plays on open](https://mlf631666711-cloud.github.io/remotion-gallery/demos/motion-library-promo/) | [Folder](demos/motion-library-promo/) |
| 05 | MG 宣传片——Halo WebStage<br /><sub>Halo WebStage · A 34-second Product Film</sub> | 34s | [▶ Plays on open](https://mlf631666711-cloud.github.io/remotion-gallery/demos/halo-webstage-promo/) | [Folder](demos/halo-webstage-promo/) |
| 06 | MG产品介绍<br /><sub>Landian L01 · A 29-second Product Intro</sub> | 29.63s | [▶ Plays on open](https://mlf631666711-cloud.github.io/remotion-gallery/demos/mg-product-intro/) | [Folder](demos/mg-product-intro/) |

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
    ├── pulse-mg-promo/             # Demo 02
    │   ├── index.html              # Detail page (animation embedded, plays on open)
    │   ├── pulse-mg-promo.html     # Main file: double-click to play
    │   ├── pulse-mg-promo.render.html   # Export build: frame-seekable
    │   ├── preview.png             # 1920×1080 still
    │   └── thumb.png               # 960px card thumbnail
    ├── voice-to-animation/         # Demo 03
    │   ├── index.html              # Detail page
    │   ├── voice-to-animation.html # Main file: double-click to play, own control bar
    │   ├── voice-to-animation.render.html   # Export build: frame-seekable
    │   ├── preview.png             # 1920×1080 still
    │   └── thumb.png               # 960px card thumbnail
    ├── motion-library-promo/       # Demo 04
    │   ├── index.html              # Detail page
    │   ├── motion-library-promo.html # Main file: shot list / speed / audio switches
    │   ├── motion-library-promo.render.html   # Export build: frame-seekable
    │   ├── preview.png             # 1920×1080 still
    │   └── thumb.png               # 960px card thumbnail
    ├── halo-webstage-promo/        # Demo 05
    │   ├── index.html              # Detail page (iframe uses ?embed=1)
    │   ├── halo-webstage-promo.html # Main file: captures and sfx inlined, 2.3MB
    │   ├── halo-webstage-promo.render.html   # Export build: audio stripped, 6 captures kept
    │   ├── preview.png             # 1920×1080 still (t=8.0, modules mid-drop)
    │   └── thumb.png               # 960px card thumbnail
    └── mg-product-intro/           # Demo 06
        ├── index.html              # Detail page (iframe uses ?embed=1)
        ├── mg-product-intro.html   # Main file: 113 images, fonts, score all inlined, 22MB
        ├── mg-product-intro.render.html   # Export build: score and player stripped
        ├── preview.png             # 1920×1080 still (t=13.0, feature card)
        └── thumb.png               # 960px card thumbnail
```

## House rules every demo follows

- **No dependencies.** No CDN, no packages. Drop one HTML file into a browser and it runs.
- **Two builds per demo.** The `.html` is for watching; the `.render.html` is for exporting. The export build exposes `window.__seek(t)` and `window.__duration`, with CSS animation and accumulated state stripped out, so the same `t` renders identically every run.
- **Detail pages play.** Every `demos/<slug>/index.html` plays on open and links back to the gallery.
- **Video naming.** `<slug>_1920x1080.mp4`, 1920×1080 / 30fps / H.264. If the audio comes from Web Audio, skip the MP4. A silent render of a piece built on sound isn't the piece.

---

## Demo 01 · Magnificent 7 · A Decade of Market Cap Race

**科技七雄 · 十年市值赛跑（2014 → 2024）**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/mag7-market-cap-race/>

Seven tech giants racing bar by bar through ten years of market cap. The title pops in letter by letter under a light sweep; the bars grow from real year-end values while the ranking eases into place; the end card calls out NVIDIA's roughly **300×** decade.

> All file names below live in `demos/mag7-market-cap-race/`.

### Files

| File | Description |
|---|---|
| `effects.html` | **Original build.** Self-contained single file (zero external dependencies), double-click to play. Driven by CSS `@keyframes` + `requestAnimationFrame`. |
| `effects.render.html` | **Frame-render build.** Exposes `window.__seek(t)` / `window.__duration`. All CSS animation and accumulated state removed (particles replay deterministically), so any `t` resolves on its own. That's what stable frame-by-frame export needs. |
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

- **Bar width is clamped**: `pct = clamp(v / dynMax * 100, 2, 94)`. The shortest bar (Tesla) therefore looks longer than a strictly linear scale would allow; that's the intentional 2% floor, not a bug.
- **`effects.html` does not satisfy the frame-seek contract**: it relies on CSS animation plus rAF accumulated state, so the same `t` can render differently across two runs. Use `effects.render.html` for export.

---

## Demo 02 · Pulse · A 29-second MG Promo

**Pulse · 29 秒 MG 宣传片**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/pulse-mg-promo/>

A 29-second product promo: notifications everywhere, one inbox catches them, drag a card on the board, one sentence turns into a weekly report, the numbers collapse into a wordmark. Not a single asset file. The whole film is drawn frame by frame on one canvas, and the sound effects and score are synthesized live with Web Audio. The picture is a pure function of the frame number, so dragging the scrubber reproduces any moment instantly.

> Every file name below lives in `demos/pulse-mg-promo/`.

### Files

| File | Description |
|---|---|
| `pulse-mg-promo.html` | **Main file.** Self-contained single file (zero external dependencies), double-click to play. Ships its own control bar (play / pause, scrub, sound toggle). |
| `pulse-mg-promo.render.html` | **Export build.** No rAF auto-run, no audio. Exposes `window.__seek(t)` / `window.__duration` / `window.__frame(f)`; the same `t` renders identically every run. |
| `preview.png` | Still frame (detail-page cover) |

No mp4: the audio is synthesized live, so a silent render would be missing the point. A real export means recording the audio track separately first.

### Turning it into frames

```
1. Open pulse-mg-promo.render.html with Playwright / Puppeteer (viewport 1920×1080)
2. For each t (t = i/30, i = 0…869): call window.__seek(t), then screenshot
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### One implementation gotcha

- **No accumulated state inside `draw()`.** Arbitrary seeking only works because the picture depends on the frame number alone. Write `x += dt` and the same frame renders differently on two runs; the scrubber drifts.

---

## Demo 03 · MG 宣传片——语音转动画

**Voice to animation · 52-second MG promo**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/voice-to-animation/>

A promo for a speech-to-animation tool. The character for "speak" gets wiped open on a diagonal, sound-wave bars rise out of it, and the line "turn one voice note into a whole film" lands character by character. That line is then swallowed by an input capsule; one click bursts it into five feature coins and a workbench grows out of one of them. Four cards cover the four stages, a render gate takes three stamps, and a wall of six thumbnails shatters into 40 tiles. Then the client asks, "could the colours be a little livelier?" The poster changes palette on the spot, picks up a few stickers, the type scales up, and the film exports.

13 shots in 52 seconds, all drawn on one canvas: every image painted, every sound computed, not a single image or audio file in the repo. The score runs at 120 BPM and every cut lands on the bar line, 30 ms early. Sound effects and drums are oscillators and noise, synthesized on the spot.

> All file names below live in `demos/voice-to-animation/`.

### Files

| File | Description |
|---|---|
| `voice-to-animation.html` | **Main file.** Self-contained single file (zero external dependencies), double-click to play. Ships its own control bar (play / pause, scrub, sound toggle). |
| `voice-to-animation.render.html` | **Export build.** No rAF auto-run, no audio. Exposes `window.__seek(t)` / `window.__duration` / `window.__frame(f)`. |
| `preview.png` | Still frame (the title card at t=4.0, detail-page cover) |

No mp4: the score is baked once through `OfflineAudioContext` for the full 52 seconds, so a silent render would be pointless.

### Turning it into frames

```
1. Open voice-to-animation.render.html with Playwright / Puppeteer (viewport 1920×1080)
2. For each t (t = i/30, i = 0…1559): call window.__seek(t), then screenshot
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### Four implementation gotchas

- **It needs a click before it makes sound.** An `AudioContext` only resumes after a user gesture, so the page opens paused behind an overlay. That's the browser, not a bug.
- **The canvas draws at 1.5×.** Logical coordinates are 1280×720; after `ctx.setTransform(S,0,0,S,0,0)` you're drawing on 1920×1080. Move things in logical units, not export pixels.
- **Cuts land 30 ms early.** `const sh = s ? .03 : 0` in `add()` pulls each segment's start back by 0.03 s. It sounds right; timing code against the on-screen seconds will be off by exactly that.
- **The score bakes as soon as the page opens.** `makeSong()` renders offline, so it needs no gesture: the 52-second buffer starts rendering on load. Click after it finishes and playback starts in about 0.1 s. Click right away and you'll see "配乐生成中…" for a few seconds, depending on the machine.

---

## Demo 04 · MG动画-动效库宣传

**Motion library promo · 40.56 seconds**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/motion-library-promo/>

A promo for a motion library. It opens on "next shot: how do we play it?", hands the question to a search box, and fans out twelve effect cards side by side. The camera pushes through the hero card; its input field unfolds into a workbench, and the same cards get shown from a few more angles: depth relay, card cuts, window re-layout. The middle stretch is type: optical push-in, defocus tracking, baseline roll, one card turning into twelve text effects. In the back half the HTML is copied and sent to an Agent, a specimen page gets built, thirty-six effects spread into a wall, and it settles on the 动效库 wordmark.

40.56 seconds, all drawn on one canvas. The cards are projected textures: each is split into triangles on a grid and affine-mapped, so they stay sharp at an angle. No CSS 3D, no pre-rendered frames. Music and sound effects run on separate buses, each with its own switch.

> All file names below live in `demos/motion-library-promo/`.

### Files

| File | Description |
|---|---|
| `motion-library-promo.html` | **Main file.** Self-contained single file (zero external dependencies), double-click to play. Ships its own bar (shot list / speed / music / sfx / fullscreen). |
| `motion-library-promo.render.html` | **Export build.** rAF and audio stripped. Exposes `window.__seek(t)` / `window.__duration` / `window.__frame(f)`. |
| `preview.png` | Still frame (the library window at t=3.0, detail-page cover) |

No mp4: the score and sound effects are synthesized live with Web Audio, so a silent render would be pointless.

### Turning it into frames

```
1. Open motion-library-promo.render.html with Playwright / Puppeteer (viewport 1920×1080)
2. For each t (t = i/30, i = 0…1216): call window.__seek(t), then screenshot
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

### Three implementation gotchas

- **The runtime is computed.** `DURATION = +(OUT + 31 - previous.outroStart).toFixed(2)` lands on 40.56. Change the length of any act and this line has to move with it, or the scrubber, the audio and the shot list drift apart.
- **The cards aren't DOM.** Each one is split into triangles on a grid and affine-mapped (`triangle()` + `project()`), which is why they stay sharp when tilted. To move the camera, change the `cam` values; there is no card element in the page to grab.
- **The export build drops the player.** `window.render(t)` draws from seconds alone, and the same t gives the same pixels twice. Speed control, shot jumping and the two audio buses live in the main file and are absent from the export build.

## Demo 05 · MG 宣传片——Halo WebStage

**Halo WebStage · 34.00 seconds**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/halo-webstage-promo/>

A product film for a product that makes these films. It opens on an empty input box, a URL gets typed in, the page is captured, and thirteen modules drop one by one into a finished layout before a light sweeps across it. Then the effect wall: five of the twenty-five push-in hover styles play in sequence with a blueprint scan slipped in between. The back half swaps in a second URL, captures again, and draws a freehand highlight box with a 2× crop preview synced live. The last shot is the export panel, where a 4K 60fps progress bar actually runs, then a two-second loop back.

Twelve shots and eleven cuts in 34 seconds. Hit A and the screen labels which cut style each transition uses.

Six of the images on that canvas are real captures: three Bilibili video pages, each a 2880-wide full-page shot plus a phone hero. The original project keeps 44 files and 24MB in `captures/`; this film uses six of them.

> All file names below live in `demos/halo-webstage-promo/`.

### Files

| File | Description |
|---|---|
| `halo-webstage-promo.html` | **Main file.** 15 CC0 foley clips and 6 captures both inlined as data URIs. One 2.3MB file, double-click to play. |
| `halo-webstage-promo.render.html` | **Export build.** Audio, audit panel and player stripped. Exposes `window.__seek(t)` / `window.__duration` / `window.__frame(f)` / `window.__fps`. |
| `preview.png` | Still frame (t=8.0, modules landed, sweep halfway) |

No mp4: the score is a 14-bar Web Audio master at 120 BPM with the foley dropped onto the beat marks. A silent render would not be the piece.

### Turning it into frames

```
1. Open halo-webstage-promo.render.html with Playwright / Puppeteer (viewport 1920×1080)
2. For each t (t = i/60, i = 0…2039): call window.__seek(t), then screenshot
3. ffmpeg -framerate 60 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

The audio is a separate pass: open the main file, switch sound on, record the whole run, then mux with the frames.

### Three implementation gotchas

- **The original file does not travel.** It pulls 15 foley clips with `fetch('sfx/*.mp3')` and six page captures out of `captures/`. Copy the HTML alone and the page opens black with fifteen 404s. The fix is to inline both: the foley goes to base64 as is, the captures get resized to 1920 wide and re-encoded as WebP first. Roughly 10MB becomes 1.3MB.
- **The export build has to wait for image decode.** `loadCaptureImg` is async, so `__seek(0)` firing too early grabs a frame with no captures in it, and it reads as "the film opens blank". Hence `window.__imgReady()`; the export build only lands after `Promise.all([fonts.ready, __imgReady()])`.
- **The detail page embeds with `?embed=1`.** The file is a workbench on its own: page heading, control bar, transition nav, audit report. Embedded, the query flag folds away the heading and both panels. The control bar wraps to three or four rows on a narrow window, so the detail page measures instead of guessing: stage height = canvas 16:9 + `bar.offsetHeight` + padding.

## Demo 06 · MG产品介绍

**Landian L01 · 29.63 seconds**

▶ <https://mlf631666711-cloud.github.io/remotion-gallery/demos/mg-product-intro/>

A product intro for a magnetic portable lamp. It opens by slamming the wordmark onto a blue field while the lamp rises and turns on a pedestal. Then a four-part teardown: soft light head, warm diffusion, rotary dimmer, magnetic base, each callout lighting in turn. Five lamps fan out, stack into a staircase, and three feature lines land.

The middle stretch is five feature cards flipping one at a time: how the light is shaped, how the magnet grabs, how the dial turns. Then the same five stack back into a pile and fan out again, a close-up lands on the magnetic base, the lamp flips twice, and it drops into place. The wordmark closes it.

29.63 seconds, 889 frames, 30fps.

> All file names below live in `demos/mg-product-intro/`.

### Files

| File | What it is |
|---|---|
| `mg-product-intro.html` | **Main file.** 113 images, two fonts and the score all inlined as data URIs. One 22MB file, double-click to play. |
| `mg-product-intro.render.html` | **Export build.** Score and control bar stripped. Exposes `window.__seek(t)` / `window.__duration` / `window.__frame(f)` / `window.__fps`. |
| `preview.png` | Still frame (t=13.0, the "small body, easy to carry" feature card) |

The original was already a single file, so there was no dependency surgery this time: the images are rendered slices, the cards and wordmarks are drawn, and the score is an inlined M4A.

### Turning it into frames

```
1. Open mg-product-intro.render.html with Playwright / Puppeteer (viewport 1920×1080)
2. For each t (t = i/30, i = 0…888): call window.__seek(t), then screenshot
3. ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
```

The score is a separate pass: decode the `window.landianAudio` base64 into an `.m4a` and mux it in.

### Three implementation gotchas

- **22MB is its real size, not a missing compression pass.** Seventy-six WebP, thirty-five JPEG and two PNG slices come to nineteen megabytes, with the widest image 1920 and the largest 550KB. That is already a sane range. Making it smaller means lowering image quality, which is a different decision; do not quietly change the picture to save bytes.
- **It could already seek by frame.** The author left `window.renderFrame(f)` in place and wired `?t=` plus `?scale=2` as export modes (bare canvas, no control bar). The export build just wraps that in `__seek`; no drawing code was touched. `?scale=2` yields 3840×2160.
- **The same `t` differs by four pixels.** Comparing the frame at 14.5s across two screenshots, four pixels differ by at most 2 levels, all on glyph edges. That is subpixel text antialiasing, not leaked state: come back a frame later and it is the same four pixels.

## License

Code is free to study and remix. Data in each demo comes from public sources; credits sit in the demo section.
