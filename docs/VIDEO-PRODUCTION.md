# Video with Guaardvark — transparency, the chroma workaround, and the ten-story track

Answer first, then the contract, then the runbook.

---

## 1. No. Guaardvark cannot write a video with a transparent background.

Not "hard", not "needs a flag" — the encoder graph has no alpha output at all.

| evidence | where |
|---|---|
| every video workflow ends in `VHS_VideoCombine` with `format: video/h264-mp4` and `pix_fmt: yuv420p` — **13 of 13** workflow builders | `backend/services/comfyui_video_workflows.py` (lines 104, 267-269, 435-437, 654-656, 847-849, …) |
| not one occurrence of `prores`, `libvpx`, `vp9`, `yuva*`, or an alpha option anywhere in the video service tree | `rg -n "prores\|libvpx\|yuva" backend/services/` → no matches |
| the upscaler re-encodes to `yuv420p` / `yuv420p10le` only | `plugins/upscaling/service/video_pipeline.py:139-144` |
| the API exposes no alpha/codec/container knob — `width`, `height`, `fps`, `duration_frames`, `interpolation_multiplier`, `upscale`; nothing else | `backend/api/batch_video_generation_api.py:170-267` |

`yuv420p` has no alpha channel by construction; `h264-mp4` has no standard alpha
profile that a browser, Solar2D or QuickTime will play. So a generated clip always
arrives with a filled background, whatever the prompt asked for.

**What *can* carry alpha in this stack:** the image side (RGBA PNG renders, and the
`remove background` tool at `backend/tools/image_tools.py:2518`), and anything you
key yourself. Which is exactly what this repo already does for stills — the
character sprites are rendered on a flat backdrop and knocked out by
`transparent_color: auto` in `Scripts/create_layered_psd.py:261`.

---

## 2. The workaround: render on a flat chroma field, key it once

Two routes. Route B is the default for this book; route A is the one that needs
transparency at all.

### Route A — chroma-field clip → alpha (`Scripts/chroma_key.py`)

The clip is generated with the character alone, full body, on one flat colour, and
keyed to a real alpha channel. This is the video equivalent of the sprite pipeline,
with the same three-step discipline: **probe → key → verify**.

```bash
# 1. gate: did the render actually produce a keyable field?  (exit 1 = reject)
python3 Scripts/chroma_key.py probe clip.mp4 --color '#00B140'

# 2. key to something that carries alpha
python3 Scripts/chroma_key.py key clip.mp4 -o biscuit.webm --format webm     # VP9 + alpha
python3 Scripts/chroma_key.py key clip.mp4 -o biscuit.mov  --format prores   # ProRes 4444, 12-bit alpha

# 3. prove the alpha survived the encode (runs automatically inside `key`)
python3 Scripts/chroma_key.py verify biscuit.webm
```

**Why green `#00B140`, not the pure white the stills use.** A video codec at CRF 19
smears a large white field into Ellie's cream shirt, her tights and the highlights
on Dad's cap — the stills tolerate it because they are 8-bit PNG and keyed at
tolerance 40 on a single frame. Saturated green stays far from every colour in the
cast palette (sage pinafore, terracotta puppy, rust jumper). Blue would also work
and is the fallback if a scene has green foliage inside the cut-out.

**The prompt contract** (enforced by `Scripts/video_stories.py`, `chroma_prompt`):
full body head to toe, nothing cropped, one perfectly flat unshaded `#00B140`
background, no gradient, no vignette, no floor plane, no cast shadow, no rim
light, no green on the character.

**Decoder gotcha that fakes success.** VP9 keeps alpha in a side plane that
ffmpeg's *native* decoder silently drops — `ffprobe` reports `yuv420p`, a decoded
frame is 100% opaque, and the asset looks "keyed but black". Only
`-c:v libvpx-vp9` applies the alpha plane. `verify` uses the right decoder per
container for exactly this reason; browsers and Solar2D read VP9 alpha correctly.

| output | format | carries alpha | use |
|---|---|---|---|
| `.mov` | ProRes 4444 (`yuva444p12le`) | yes, 12-bit | compositing master, no generational loss |
| `.webm` | VP9 (`yuva420p`, libvpx) | yes | Solar2D / Kwik / browser overlay |
| PNG seq | RGBA PNG | yes | Nuke / AE / an ffmpeg `overlay` graph |

Never re-encode a keyed asset through `yuv420p`; that flattens alpha to black.

#### Run 8, the chroma path end to end

Reference frame = the approved keyed sprites (`Photoshop/biscuit/_sprites/*.png`)
composited onto flat `#00B140` at authored fractional positions, then i2v. Identity
is free — the plate already *is* the character the book ships.

```
frames/chroma_cover_pair.png   green plate from the sprites
  → i2v, 4 steps, 35 s          out/chroma_cover_green.mp4      (border purity 1.00)
  → probe                       9/9 samples ≥ 0.90 → ok
  → key                          out/chroma_cover_alpha.webm    VP9+alpha, 85.9% transparent
                                 out/chroma_cover_alpha.mov     ProRes 4444, 12-bit alpha
  → verify                      alpha_range [0,255] on both
```

**ffmpeg cannot do this to an already-rendered clip.** `chromakey`/`colorkey`
remove a flat colour that is already in the frame; the plate version of the cover
has a painted meadow, and removing it is rotoscoping, not a filter. A flat field
has to be there at render time — which is why the plate is built before the render,
not after it.

**Plate caveat.** A composite needs a character-free background, and only the
layered pages have one (`p1`–`p3`; `page.model.md` → `Mode: layered`). The cover,
`p4`–`p8` and `back` are single renders with the cast baked in, so
`out/chroma_cover_composite_demo.mp4` shows the alpha working *and* a double image:
proof of the key, not a shot. For a real composite, either render those pages
layered first, or composite only over `p1`–`p3` plates / a new backdrop.

### Route B — don't key at all: animate the approved frame

For a picture book there is almost never a reason to cut a character out of a
*generated* clip, because the characters are already cut out. `Photoshop/biscuit/`
holds each page as a 16:9-safe background plate plus keyed sprite PNGs. So the
default route is **image-to-video from the page's own approved frame**: the clip
opens on the exact illustration the reader already has and animates out of it. No
keying, no identity drift, no re-composition — and the ten stories below are built
this way (`keying: none`).

---

## 3. Production spec — what exactly gets rendered

| | |
|---|---|
| master | **1920×1080 / 48 fps**, H.264 CRF 16, `+faststart` |
| render canvas | **1280×720 / 24 fps**, then ×1.5 Lanczos + `unsharp` |
| model | `wan22-5b` (TI2V-5B) — installed and `is_ready` on this box |
| frames | 4n+1, hard ceiling **121** → 5.042 s per clip |
| total | **10 clips, 48.42 s** |

Three constraints produced those numbers, all measured rather than assumed:

1. **16:9, not the page's 3:2.** Every installed model declares `16:9 / 9:16 / 1:1`,
   and `video_render_limits.clamp_aspect_ratio` reshapes a request to the nearest
   declared ratio when it is more than 6% away (`ASPECT_TOLERANCE`, `backend/services/video_render_limits.py:64`).
   3:2 is 15.6% from 16:9 — a 1920×1280 request comes back 16:9 with the sides
   cropped whether or not you asked. So the master is 16:9 and the reference frame
   is *re-composed* on the page's 2776×1440 bleed plate (1.928 ≈ 16:9), which is
   what that plate exists for: every layer stays at its authored PSD coordinate
   shifted by the plate offset (+428, +80). Nothing is cropped, nothing is redrawn.
2. **1280×720 render, because 1,000,000 px is the cap.** `max_pixel_area` for
   `wan22-5b` is 1,000,000; 1280×720 = 921,600 and upscales to the master by
   exactly 1.5×. 1920×1080 would be clamped down.
3. **Lanczos, not the GPU upscaler.** Guaardvark's upscaling service is CPU-only on
   this machine (HANDOFF §2.5): HAT-L and Real-ESRGAN both failed to finish. 1.5× is
   inside Lanczos' comfortable range, so the upscaler buys nothing but wall time.
   `metadata.upscale` stays `false` for that reason; flip it on a CUDA box.

Captions are **not** baked into the frames: `png/caption*.png` layers are skipped
when the reference frame is built, so the printed text becomes a subtitle track
(ASS) that can be re-timed, translated or removed without re-rendering a clip.

---

## 4. The ten stories

Authored in `Scripts/book.video.yaml`, derived from `Scripts/book.fountain` — the
Fountain owns story/caption/cast, the video file owns only beat, motion, camera and
duration. Ten pages, ten clips, in reading order:

| # | id | beat | len | camera |
|---|---|---|---|---|
| 1 | `cover` | Ellie and Biscuit, together at last | 5.04 s | very slow push in |
| 2 | `p1` | Ellie gathers wildflowers | 5.04 s | lateral track right |
| 3 | `p2` | the puppy bounds out of the grass | 4.04 s | locked off |
| 4 | `p3` | Dad appears in the doorway | 5.04 s | slow push toward the door |
| 5 | `p4` | the chase along the chalk path | 5.04 s | lateral track with Ellie |
| 6 | `p5` | the muddy stranger is examined | 5.04 s | tilt down to the paws |
| 7 | `p6` | the bath | 5.04 s | handheld, comedic |
| 8 | `p7` | bread and honey, a tired puppy | 5.04 s | slow dolly back |
| 9 | `p8` | asleep at the foot of the bed | 5.04 s | locked off, no move |
| 10 | `back` | the empty path at dusk | 4.04 s | slow crane up and back |

Three optional **chroma shots** exist for the places where a character has to move
independently of the plate (`chroma_biscuit_bound`, `chroma_biscuit_shake`,
`chroma_ellie_run`) — route A, generated on `#00B140` with the character's Cast
LoRA (`subject_ids`) locked in.

Everything derived:

```
Photoshop/biscuit/video/stories.yaml        the ten stories, prompts resolved
Photoshop/biscuit/video/plan.json           order, timing, assembly commands
Photoshop/biscuit/video/requests/<id>.json ready-to-POST batch-video bodies
Photoshop/biscuit/video/frames/<id>.png     1280x720 reference frame for i2v
```

```bash
python3 Scripts/video_stories.py --frames   # rebuild the derived tree + frames
python3 Scripts/video_stories.py --check    # exit 1 if stale (step 9/9 of build_book.sh)
```

---

## 4b. Measured on this box — 5B is broken on MPS, 14B works (2026-11-01)

Everything below was run for real through Guaardvark on an M5 Pro (16-core GPU,
51 GB unified memory), ComfyUI 0.32.0, PyTorch 2.14.1, `pix_fmt yuv420p`.

| # | model | canvas | frames | steps | sampling | wall | verdict |
|---|---|---|---|---|---|---|---|
| 1 | `wan22-5b` | 1280×720 | 97 (→193 RIFE) | 30 | 79 m 38 s (159 s/step) | **83 m 25 s** | **black**, mean 0.2/255 — `error_kind: blank_output` |
| 2 | `wan22-5b` | 512×288 | 25 | 20 | 26 s (1.3 s/step) | 70 s | **noise** (horizontal smear) |
| 3 | `wan22-5b` | 512×288 | 25 | 20 | 70 s | 70 s | **noise** — same graph, `VAEDecodeTiled` instead |
| 4 | `wan22-5b` | 512×288 | 25 | 20 | 70 s | 70 s | **noise** — text-to-video, no image input |
| 5 | `wan22-14b-i2v` | 512×288 | 25 | 10 | 5 m 29 s (33 s/step) | 11 m 22 s | **real frame** ✓ |
| 6 | `wan22-14b-i2v` + Lightning | 512×288 | 25 | 4 (2+2) | **35 s** | **101 s** | real, but the burned-in title was re-synthesised ✗ |
| 7 | `wan22-14b-i2v` + Lightning | 512×288 | 25 | 4 (2+2) | **35 s** | **98 s** | **real, clean** ✓ — `out/cover_512x288_25f_lightning.mp4` |
| 8 | `wan22-14b-i2v` + Lightning, **chroma plate** | 512×288 | 25 | 4 (2+2) | **35 s** | **104 s** | **real, flat `#00B140`** ✓ — key purity **1.00**, 85.9% of the frame keys out (`out/chroma_cover_green.mp4` → `chroma_cover_alpha.{webm,mov}`) |

Evidence: `docs/evidence/mps_wan22_14b_probe.png` (the good one, shot 2 of clip 5)
and `docs/evidence/mps_wan22_5b_broken.png` (what 5B produces).

**Verdict: `wan22-5b` cannot be used on this machine.** Not black-only — noise,
in every configuration tried: plain decode, tiled decode, i2v, and t2v with no
image conditioning at all. Conditioning and sampler are both fine at that point,
so it is the 5B fp16 UNET itself under MPS. No prompt, step or canvas tuning fixes
it; the 83-minute run is recorded here so nobody repeats it.

**`wan22-14b-i2v` does work**, and produces a frame that keeps the composition,
the cast and the gouache look. That is the only local path — and with the 14B
**Lightning** LoRAs installed (`wan22-i2v-lightx2v-high/-low`, 1.14 GB each from
the registry, ~37 MB/s) it is 9.4× cheaper: 4 steps at CFG 1 instead of 10 at CFG 5
and its doubled batch.

Run 6 caught a real defect in the reference-frame builder: the cover's `title`
layer was composited into the frame, so the model faithfully *re-synthesised*
"Biscuit Comes Home" as lettering inside the art — exactly what a picture-book
plate must not carry. `video_stories.py` now skips **any** layer with a `text:`
key, not just `caption`/`caption_scrim`. Text belongs to a subtitle track that can
be re-timed or translated; it must never enter a render.

### What it costs (extrapolated, one measured anchor)

A power-law fit over runs 1–2 gives **time ∝ tokens^1.51** (24.2× fewer tokens ran
115× faster). Anchored on run 5, 14B at 10 steps:

| canvas | frames | steps | s/step | min/clip | 10 clips |
|---|---|---|---|---|---|
| 512×288 | 25 | 4 | 8.8 | **1.6** | **16 min** ← measured (98–101 s wall) |
| 512×288 | 81 | 4 | 48 | 3.2 | 32 min |
| 512×288 | 81 | 10 | 194 | 32 | 5.4 h |
| 832×480 | 81 | 4 | 233 | 15.5 | 2.6 h |
| 832×480 | 81 | 10 | 869 | 145 | 24 h |
| 960×544 | 81 | 10 | 1302 | 217 | 36 h |
| 1280×704 | 81 | 10 | 2964 | 494 | 82 h |

Add ~6 min per clip of model reload — ComfyUI runs with `--disable-smart-memory
--cache-none`, so the 21 GB 14B UNET is re-read for every prompt.

The fit reproduces run 5 exactly (5.5 min predicted, 5:29 measured), but the three
larger rows are **extrapolations, not measurements**.

**With Lightning, local is workable — at preview resolution.** 288p × 25 frames is
**98 s** per clip (≈16 min for all ten), and 288p × 81 frames (5.06 s, the full
beat length) is ~3.2 min/clip (~32 min). At 480p it is still 15.5 min/clip
(2.6 h), and at delivery resolution it is a day or more. So: local renders the
animatic, CUDA renders the master.

The 8.8 s/step anchor is measured; the rows above it are the same power-law
extrapolation and are not.

For reference, the image path on MPS is healthy: ZImage renders a 1920×1280 page
plate in ~72 s. It is video specifically that does not scale here.

## 5. Runbook

```bash
B=http://localhost:5055
# 1. queue one clip (the body below is requests/p2.json verbatim)
curl -s -X POST $B/api/batch-video/generate/image \
     -H 'Content-Type: application/json' -d @Photoshop/biscuit/video/requests/p2.json
# 2. poll — never claim a clip is done until this says completed
guaardvark -s $B videos status <batch_id>
# 3. download, then assemble
ffmpeg -f concat -safe 0 -i order.txt -c copy silent.mp4
ffmpeg -i silent.mp4 -vf "scale=1920:1080:flags=lanczos+accurate_rnd,unsharp=5:5:0.35:5:5:0.0" \
       -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart master.mp4
```

**Cost before the first render.** No video batch has ever run on this box: the
`videos list` history holds only FFmpeg editor renders, so there is no measured
minutes-per-clip figure to quote. The machine is an M5 Pro (16-core GPU, unified
memory) and the code does have an MPS fallback
(`backend/services/comfyui_video_generator.py:962-972`), but "the path exists" is
not "this clip will finish". **Render one clip first, time it, then queue the
nine.** If it is unusable, the same ten request bodies go to a 16 GB-class NVIDIA
box unchanged (RunPod), and only `master.model` needs revisiting.

GPU is exclusive: video evicts the chat model while it renders.

---

## 5b. Playing it in Solar2D: `plugin.movie` + Ogg Theora

The plugin the book's app should use for video-as-a-display-object is
[`ANSH3LL/plugin_movie`](https://github.com/ANSH3LL/plugin_movie). It decodes
Ogg Theora into a `CoronaExternalTexture`, so a clip can fill an `ImageRect` /
`Shape` and be moved, masked, tinted and layered like any other object — instead
of the native full-screen player. macOS/iOS builds are credited to @kwiksher;
the repo ships `win32/` (VS2022) and `android/` only, so macOS has to be built.

### What the decoder dictates (not a style choice)

| constraint | source |
|---|---|
| Theora in Ogg, **`yuv420p` only** | theoraplay maps only `TH_PF_420` — README caveat |
| **no alpha channel** | Theora has no alpha plane |
| **≤ 2 audio channels** | the plugin mixes into one Solar2D audio channel |
| video fps well below `config.lua`'s `fps` | playback advances one frame per `enterFrame` |
| even dimensions | 4:2:0 chroma; odd sizes fail or mis-decode |

`Scripts/to_ogv.py` encodes with the plugin author's own recipe and then *checks
the file against every row above* before it will call the encode good:

```bash
python3 Scripts/to_ogv.py encode out/chroma_cover_green.mp4 -o out/chroma_cover_green.ogv
python3 Scripts/to_ogv.py verify out/chroma_cover_green.ogv
python3 Scripts/to_ogv.py encode clip.mp4 --install     # + Solar2D/App/biscuit/assets/videos/
python3 Scripts/to_ogv.py all                           # every out/*.mp4
```

**ffmpeg gotcha, measured here.** The stock Homebrew `ffmpeg` 9.0.2 has the
Theora *decoder* and **no Theora encoder** (`-h encoder=theora` → "no encoders for
it are available"); `libtheora` isn't even installed. `ffmpeg-full` in
`/opt/homebrew/Cellar/ffmpeg-full/*/bin/` has `libtheora` + `libvorbis` and is what
the script auto-selects (`$FFMPEG_THEORA` overrides). Encoding with the stock
binary is the reason "my .ogv won't load" happens.

Recipe, from the plugin's README and unchanged:

```
ffmpeg -i in.mp4 -c:v libtheora -q:v 7 -c:a libvorbis -q:a 5 -pix_fmt yuv420p out.ogv
```

**Verified result** — `out/chroma_cover_green.ogv`: theora / yuv420p / 512×288 /
16 fps / 1.56 s / no audio, frame decoded with std 74.3 (not blank).

**Theora keeps the key flat.** Measured with `Scripts/chroma_key.py probe` on the
`.ogv` — 9/9 samples at **key purity 1.00**, tolerance 61.9. So the chroma clip
survives the 4:2:0 round trip intact and can be keyed at runtime.

### Transparency in the engine, not in the file

Since Theora has no alpha, a "transparent video" is: **green clip → runtime key**.

1. `Scripts/video_stories.py --frames` builds `frames/chroma_<shot>.png` on `#00B140`
2. render it (run 8 above), encode the **green** clip to `.ogv`
3. in Solar2D key it on the `ImageRect` holding the MovieTexture — the runtime
   ships `kernel_filter_chromaKey_gl` (effect id `filter.chromaKey`; Kwiksher's
   filter reference lists it as `filter.chroma-key`), so no custom shader is
   needed to start

Do **not** key to `.webm` for Solar2D — VP9+alpha plays in a browser, not in this
plugin. `chroma_key.py` also writes `.mov`/`.webm`; those are for Premiere/Nuke/web,
not for the app.

### The video book — `Solar2D/App/biscuit-video/` (a Kwik book)

Not a standalone Solar2D app: no `config.lua`, no `main.lua`, no `build.settings`
of its own. Those belong to the enclosing project at `Solar2D/`. This is a **Kwik
book**, in the same shape as `App/biscuit` and `App/biscuit_design`:

```
Solar2D/App/biscuit-video/
  index.lua                              scene order (cover, p1…p8, back)
  cover.lua … back.lua                   one scene model per page turn
  components/<page>/layers/<page>_video.lua       base layer: geometry, z-order
  components/<page>/layers/<page>_video_ogv.lua   class instance: what to play
  assets/images/<page>/<page>_video.png           poster / fallback
  assets/videos/<page>.ogv                        the clip
  assets/audios/narration_<page>.wav              narration
```

Run it by pointing the project at the book (in `env.lua`, next to
`env.book = "biscuit_design"`), then launch `Solar2D`. All of it is generated:

```
Scripts/video_stories.py --app
```

`--check` compares **every** generated `.lua` byte-for-byte (step 9/9 of
`build_book.sh`), so the book cannot drift from the video plan.

### The class: `Solar2D/custom/components/ogv.lua`

A Kwik custom component, attached to a layer exactly like `text` or `button`:

```lua
layers = { { cover_video = { class = { "ogv" } } } },
```

and the per-layer instance file supplies the properties:

```lua
M.class = "ogv"
M.properties = {
  name = "cover_video", video = "assets/videos/cover.ogv",
  still = "assets/images/cover/cover_video.png",
  autoplay = true, loop = false, channel = 3, volume = 1,
  narration = "assets/audios/narration_cover.wav",
}
return require("custom.components.ogv").set(M)
```

What it does, and why each part exists:

| | |
|---|---|
| texture swap, not layout | it reads the display object the **base layer** already built (`UI.sceneGroup[name]`) and puts the MovieRect at the same x/y/w/h — layout stays owned by the PSD pipeline, never duplicated in Lua |
| `plugin.movie` optional | `pcall(require, "plugin.movie")` at load; no plugin → the layer keeps its still and prints why, once |
| buffering | `play()` deferred 500 ms (the plugin README asks for ~0.5 s) |
| `loop`/`autoplay` | on the `stopped` event, replays when `loop` is set |
| teardown | `stop()` + `removeSelf()` in `destroy` — a MovieRect holds its decoder and frame buffers, so skipping this leaks once per page turn |
| narration | played from `properties.narration` (the clips are silent by design, so the track can be re-recorded) |
| chroma | `chromaEffect` (e.g. `"filter.chromaKey"`) is applied under `pcall`; the key colour is bound per that filter's own uniforms, which is why it is not hard-coded here |

**Theora has no alpha**, so a "transparent video" in Solar2D is a green clip plus
a runtime key — `chromaEffect` on the class. Do not hand it the `.webm` from
`chroma_key.py`; VP9+alpha plays in a browser, not in this plugin.

**Plugin availability is the one thing this machine cannot prove.** The repo ships
`win32/` (VS2022) and `android/`; there is no macOS binary here, and its
`Corona Simulator.app` has no readable plugin resources to test against. So the
class degrades to stills with a printed reason rather than erroring. Build the
macOS target from the plugin's sources before claiming the video path works there.

## 6. Failure modes, and the gate that catches each

| symptom | cause | gate |
|---|---|---|
| clip comes back 16:9 with the sides cut | 3:2 request reshaped to a declared ratio | reference frames are pre-composed at 16:9 (`video_stories.py --check`) |
| `probe` purity < 0.90 | "flat green" is really a gradient / lit cyc / shadowed floor | `chroma_key.py probe`, exit 1 |
| keyed asset decodes 100% opaque | VP9 alpha read by ffmpeg's native decoder | `chroma_key.py verify` (uses libvpx) |
| green fringe on fur and hair after resize | keyed then scaled | `--despill mixed`, `--erode 0-1`, key **before** `--scale-to` |
| second puppy, extra ear, drifting face | prompt let the model re-invent instead of animate | negative prompt + `high_consistency` + i2v from the approved frame |
| caption cut off / re-typed by the model | text baked into the motion | caption layers excluded from every reference frame |
| clip is 5 s when 6 s was asked | 121-frame ceiling on `wan22-5b` | `clamped_to_model_max` in `stories.yaml` |

## 7. What this does not do

- It does not give Guaardvark an alpha video output. Route A is a key; a key needs a
  flat field, a well-lit cut-out, and despill. It will never be as clean as a real
  alpha render for wispy hair, fine fur or motion blur.
- It does not preserve 3:2. The video is 16:9 by model contract; the book page is
  3:2. Anything that needs the page's exact frame (a Solar2D page transition, the
  PSD round-trip) still uses the page pipeline, not this one.
- It does not re-render the approved art. An i2v clip starts from the plate and
  animates *it*; a re-render would change composition and invalidate every md5 in
  `page.model.md` (HANDOFF §3).


## 8. Plugin fix: `stop()` rewinds instead of freeing the decoder

The class needed two identical copies of every clip (`<slug>.ogv` and
`<slug>_b.ogv`) because `plugin.movie` could not reopen a path and its `stop()`
destroyed the texture. That is fixed in `~/GitHub/plugin_movie`, branch
`feature/macos-ios`, commit *"stop() rewinds in place instead of freeing the
decoder"*: `stop()` frees the decoded frames, stops the decode thread, reopens the
same path and starts decoding again with `elapsed = 0`.

Measured through the C API on the Simulator:

```
t=1.0s   currentTime=1.00  isPlaying=true
stop()   currentTime=0.00  isActive=true
play()   currentTime=0.00  isPlaying=true     (no crash)
+0.8s    currentTime=0.80  isActive=true
```

`currentTime` is media time — the running sum of the deltas passed to `update()`.
It reads like a wall clock only when `update()` is driven from two places at once
(`newMovieRect` installs its own updater; a client adding a second one doubles it).

Consequences for this repo: the `_b` duplicates are gone from `out/` and from the
book's assets, `ogv.lua`'s `restart()` is `stop()` + `play()`, and
`Solar2D/build.settings` no longer declares `plugin.movie` while developing —
declaring it downloads the marketplace build over the fixed one.
