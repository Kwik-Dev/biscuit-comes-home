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

## 4b. Measured on this box — MPS does not work for Wan 2.2 (2026-11-01)

Two real runs, both submitted through `requests/p2.json`'s body:

| run | canvas | frames | steps | sampling time | wall | result |
|---|---|---|---|---|---|---|
| `VideoBatch_…_045026_001` | 1280×720 | 97 (+RIFE → 193) | 30 | 79 m 38 s (159 s/step) | **83 m 25 s** | **black** (mean luminance 0.2/255) |
| `VideoBatch_…_061424_002` | 512×288 | 25 | 20 | 26 s (1.3 s/step) | 1 m 00 s | **corrupted** (horizontal smear, not a puppy) |

Verdict: **Wan 2.2 TI2V-5B is not usable on this machine's MPS backend.** At
1280×720 it produces NaN → black; at 512×288 it produces streaked garbage. Neither
is a request-shaping problem, so no amount of prompt, step or canvas tuning fixes
it — the numbers are recorded here so nobody repeats the 83-minute experiment.

Two lessons that outlive the box:

- **Cost is brutally superlinear.** 24× fewer tokens ran 115× faster (159 s/step →
  1.3 s/step). At 1280×720×97 frames the working set exceeded what MPS could hold
  once VAE weights were resident, which is where the NaNs come from.
- **Guaardvark's blank-output validator is necessary but not sufficient.** Run 1
  was caught (`error_kind: blank_output`); run 2 "passed" with a mean of 163/255
  while being pure corruption. Always look at a frame.

Still works on MPS here: the **image** path (ZImage stills, ~72 s per 9-step
1920×1280 render — that is how every page plate was made).

**Consequence for the ten clips:** locally this is ~14 h of GPU for ten blank
videos. Render them on CUDA instead — the ten `requests/*.json` bodies are
unchanged, only `master.model` (`wan22-5b` is the everyday default on a 16 GB
NVIDIA card) and the canvas need revisiting there (a 4090-class card will take the
real 1280×720 / 97 frames directly, so `--scale-to` on the frames is not needed).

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
