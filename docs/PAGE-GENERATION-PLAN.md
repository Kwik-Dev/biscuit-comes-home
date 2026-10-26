# Biscuit Comes Home — revised page generation design

Status: plan. Supersedes the "one flat PNG per page" approach used for the p1–p3 proof.
References: `kwik-visual-code-doc-ai/fountain2app/{1_fountain2model.md,2_model2yaml.md,3_comfyui_*.md, wokflow_image_generation_from_fountain.md}`,
the live docs at `/ai/fountain2model/` and `/ai/model2yaml/`.

## A. What changes

| | current (proof) | revised |
|---|---|---|
| source of truth | prompts in `BOOK-BIBLE.md`, hand-run batches | `Scripts/book.fountain` — the whole book as a screenplay |
| per-page spec | prose in the bible | `Photoshop/biscuit/<page>.model.md` (technical model) → `Photoshop/biscuit/<page>.layers.yaml` + `Photoshop/biscuit/<page>.audios.yaml` |
| page composition | one flattened PNG, all characters baked in | layered PSD: `bg` + one layer per character + caption text |
| delivery to Kwik | `kwik layer add bg --image` with hand-written `layerProps` | **our own emitter** writes `components/<page>/layers/*.lua` from the same YAML the PSD is built from |
| Photoshop / UXP | none | `.psd` shipped per page; a human may refine it and *optionally* re-publish with the UXP exporter |
| audio | none | one narration file per page, TTS-generated from the caption |
| fix for the 2× frame defect | 10 failed prop permutations | PSD authored at the exporter's native canvas (D), so `setProps` lands exactly |

The PSD route is not tidiness — it makes the page **reproducible from text**. And because the PSD and the Lua
are both generated from one YAML, the two tracks cannot drift: the human's Photoshop edits are the
only hand work, and re-running the emitter restores the build artifact deterministically.

## B. The chain — two outputs, one source

```
Scripts/book.fountain                 8 pages + covers, screenplay form
        |  (model extraction, per scene)
        v
Photoshop/biscuit/<page>/page.model.md            technical model: backgrounds, characters, states, assets
        |  (layout + asset decisions)
        v
Photoshop/biscuit/<page>/page.layers.yaml         name/x/y/width/height/image|color/text/opacity/fit
Photoshop/biscuit/<page>/page.audios.yaml         name/description  (narration, sfx)
        |
        +-- Scripts/create_layered_psd.py  ----------> Photoshop/biscuit/<page>/page.psd  + png/<layer>.png
        |                                                   |  (human refines in Photoshop)
        |                                                   +-> UXP exporter, OPTIONAL
        |
        +-- Scripts/layers2lua.py  ----------------------> Solar2D/App/biscuit/components/<page>/layers/*.lua
            (writes layerProps = PSD px, x/y = centres)          |
                                                                  v
                                              kwik run --http-server -> kwik screenshot
```

The tree root is `Photoshop/biscuit` and it is named once, in `Scripts/paths.py`
(`BISCUIT_PAGES_DIR` overrides it). It sits beside `Photoshop/book/`, the Kwik
template, because the pages *are* artwork; `Photoshop/book/` is never written by
this pipeline.

Track 1 (PSD + PNG) is the **deliverable for a human**: open in Photoshop, adjust placement, typography,
art. Track 2 (Lua) is the **build artifact**: headless, deterministic, and what the Simulator runs.
Neither is generated from the other, so a Photoshop round-trip can never silently change framing;
and the diff between a UXP-published page and our emitted page is a regression test for §C.

## C. Geometry contract (this is the bug fix, not a workaround)

Two different sizes, from `/get_started/screen_size_orientation/`:

| role | size | ×0.25 → design units |
|---|---|---|
| **Page canvas / safe area** (every layer authored inside this) | **1920 × 1280** | 480 × 320 — exactly the plugin's page frame |
| **Background layer** (overscan, larger than the safe area) | **2776 × 1440** landscape · 1440 × 2776 portrait | 694 × 360 |

A background is deliberately larger than the page so no device aspect leaves a bare edge: 2776/1920 = 1.446
(44.6 % extra width), 1440/1280 = 1.125 (12.5 % extra height), layer aspect 1.928. In design units the
background bleeds 107 units left/right and 20 units top/bottom beyond the 480 × 320 frame — **that bleed is
correct and must not be "fixed"**. Both dimensions are even (required for bilinear interpolation).

The stock models prove the pairing exactly (`Solar2D/App/book/models/`):
`landscape/background.json` = 2776 × 1440 at (960, 640); `portrait/bg.json` = 1440 × 2776 at (960, 640);
`landscape/bg.json` group = 1920 × 1280 at (960, 640). Centre (960, 640) ⇒ canvas 1920 × 1280.

Read from the plugin source at `~/GitHub/kwik5-plugin/kwik/components/kwik/layer_image.lua`:

```lua
local scale = kwikGlobal.scale                       -- = env.props.scale, clamps to 0.25 when <=0 or >=1
self.imageWidth  = layerProps.width  * scale
self.imageHeight = layerProps.height * scale
self.mX = layerProps.x * scale + (display.contentWidth  - 480*scale/0.25)/2
self.mY = layerProps.y * scale + (display.contentHeight - 320*scale/0.25)/2
```

Consequences, all mandatory for generated pages:

1. **`layerProps` are Photoshop pixels in a 4× space.** A layer drawn at PSD pixel size `w×h` occupies
   `w/4 × h/4` design units. The plugin's design space is hardcoded **480 × 320**.
2. **The page PSD canvas is 1920 × 1280** (= 480 × 320 design units at 4×), not 2280 × 1440 and not
   1920 × 1200. Coordinates are layer **centres** (anchor 0.5), so a full-bleed safe-area layer is
   `x=960, y=640, w=1920, h=1280` and the **background** layer is `x=960, y=640, w=2776, h=1440`
   (bounds start at −428, −80 — a layer larger than the canvas is normal and expected).
3. **Never emit `xScale`/`yScale`** in `layerProps`, and never pass `scale` ≠ 0.25 via `env.props.scale`;
   the guard silently clamps 1 → 0.25, which is what made ten prop permutations render identically
   (p1 `960/4×2`, p2 `1920/4×1`, p3 `1920/4×1` all draw the same 480 × 300).
4. **Safe-area art is 1.5:1 (1920 × 1280); background art is 1.928:1 (2776 × 1440).** The existing p1–p3
   pages are one flat 1.6:1 image (1920 × 1200) doing both jobs. Re-emit each as: `bg` = 2776 × 1440
   overscan (from the same art, `fit: cover`, crop to 1.928) and keep the composition inside the central
   1920 × 1280. No new render needed for the proof pages.
5. **Editor skin is misnamed upstream.** `Scripts/kwikEditorLandscape*.lua` are *portrait* windows
   (590 × 960, 1180 × 1920) and `Scripts/kwikEditorPortrait*.lua` are *landscape* (960 × 590). A portrait
   window over a landscape page makes `display.contentWidth` smaller than `contentHeight`, which also
   flips the plugin's `if display.contentWidth < display.contentHeight then w,h = 320,480` branch in
   `setAttachToEdge`. The landscape page must run under the **960 × 590** skin. Fix once, verify once.
6. **`config.lua` disagrees with upstream.** Ours ships `width = 320, height = 480, scale = "adaptive"`;
   the screen-size doc prescribes `scale = "letterBox"`, and warns that `config.lua` is *always* authored
   assuming portrait. `letterBox` is the mode that makes a 2776 × 1440 background do its job (content
   area fixed at 1.5:1, background overscan hidden behind it). Test `letterBox` **after** phase 0, one
   variable at a time — and note `display.contentWidth/Height` feed `setProps`' offsets, so this is
   geometry, not cosmetics.

## D. Fountain design

One Fountain **scene per page turn**. Fountain is used for structure only; the page caption is a
parenthetical-free custom note so it survives round-tripping.

```fountain
Title: Biscuit Comes Home
Author: ...
Credit: A picture book in eight spreads
Draft date: ...

INT. FARMHOUSE MEADOW - DAY

<!-- page: p1 | spread: 1 | caption: Ellie loved summer mornings at the farmhouse. -->

@ellie walks through the wildflower meadow below @farmhouse, picking flowers, happy smile.

INT. FARMHOUSE PORCH - DAY

<!-- page: p2 | spread: 2 | caption: Then the grass rustled, and a little golden puppy came bounding out. -->

@ellie stands before @farmhouse, excited; @biscuit bounds toward her, tail wagging.
```

Rules:

- `@tag` = a Cast subject (15 Ellie, 16 Biscuit, 17 Dad, 18 Farmhouse Meadow). Tags are the *only* place
  identity is expressed; the model step maps tags → `subject_ids` → LoRA triggers. Triggers are never
  typed into prompts by hand.
- The action line of each scene is the **illustration brief** and must state: who, doing what, where,
   and the emotional beat. Nothing else is required; camera language is ignored downstream.
- Dialogue is optional. Book pages have **no burned-in text** — captions live in the HTML comment and
  become a separate PSD text layer, so the art stays text-free (§0 of the bible).
- `SFX:` / `MUSIC:` lines become `page.audios.yaml` entries (proof pages: narration only).
- A scene ends at the page turn; `FADE OUT.` only at the end of the book.

Page map to author (8 spreads + 2 covers): p1 meadow/Ellie, p2 puppy arrives, p3 Dad on the porch,
p4 the pair run to the gate, p5 Dad sets down the basket, p6 bath in the stone sink, p7 supper by the
stove, p8 Biscuit asleep on Ellie's bed (finale: wildflowers on the windowsill), plus front cover
(title lockup) and back cover (empty path with paw prints).

## D2. Cast reference sheets — the LoRA training-set PSD

A character LoRA needs a controlled set of views of **one** character, not six unrelated pictures. So the
cast step produces, per character, a single PSD whose **layers are the views**: `face_forward`,
`body_front`, and so on. Each layer is later exported as its own PNG +
caption, and that directory is the LoRA training set.

### D2.1 Canvas and placement (same 4× rule as pages)

- Canvas **1280 × 1920** = 4 × the plugin's portrait design space (320 × 480), even dimensions, 2:3.
  One geometry rule for the whole project: `psd px ÷ 4 = design units`.
- **Every view layer is full-canvas**: `x = 640, y = 960, width = 1280, height = 1920`. Layers overlap on
  purpose — you toggle visibility in Photoshop to inspect one view, and the exporter writes one PNG per
  layer. No grid, no per-view offsets, nothing to misplace.
- Figure scale is identical in every view: total figure height ≈ **83 % of canvas** (≈ 1600 px), feet on a
  shared baseline `y = 1840`, vertical centre axis at `x = 640`, headroom ≈ 80 px.
- Face views are crops of the *same* head at the same scale: chin at `y = 1500` for faces (they fill the
  upper 60 %), so `face_forward` and `body_front` are pixel-comparable.

### D2.2 Mandatory views (order = layer order, front first)

| # | layer name | what it must show |
|---|---|---|
| 1 | `face_forward` | head-on face, neutral, both eyes visible, no tilt, shoulders cropped |
| 2 | `body_front` | full body, facing camera, relaxed A-pose, arms clear of the torso silhouette |
| 3 | `face_threequarter` | 3/4 face, same light direction, same expression |
| 4 | `body_threequarter` | 3/4 body, full outfit readable |
| 5 | `face_profile` | true side profile (nose line silhouette) |
| 6 | `body_side` | full-body profile |
| 7 | `body_back` | back view — hair mass, outfit back, no face |
| 8 | `detail_outfit` | crop of the signature accessories (Ellie: ribbon + glasses; Biscuit: bandana + white ear; Dad: cap + patched elbows) |
| 9 | `expr_happy` | face, same framing as `face_forward`, smiling |
| 10 | `expr_worried` | face, same framing, worried — only if the book needs the emotion |

1–2 are required, 3–8 strongly recommended, 9–10 per story. Fewer than 6 views under-trains identity;
the existing anchors (6 per character, `docs/evidence/anchors_*.png`) map 1:1 onto 1–6 and are the
bootstrap set for v1.

### D2.3 Invariants (a violation is a poisoned training set, not a style choice)

- **One outfit, one hairstyle, one palette, one light direction, one medium** across all views. Any drift
  teaches the LoRA that the character varies.
- **No scene background.** The layer's own alpha/backdrop must be a flat neutral (transparent, or a single
  flat keyable colour). A meadow behind a character trains the meadow into the character.
- **No text, no lettering, no watermark, no frame.** No props the character does not own.
- Same canvas, same baseline, same scale — a rescale between layers becomes a scale prior in the LoRA.
- Even pixel dimensions everywhere (bilinear, per `/get_started/screen_size_orientation/`).

### D2.4 Bootstrap loop (why this is not circular)

1. **v1**: views are generated from the written anchor prompt + the environment-free art-direction block,
   one batch, one seed family, same style/`auto_enhance: false`. No `subject_ids` (no LoRA yet).
2. Approve the sheet — this is the only human taste gate in the cast step.
3. Export layers → `datasets/<character>/` → train → register `Ellie_v1` etc. (Ellie, Biscuit and Dad are
   already done: 480/480 steps local, Dad on RunPod.)
4. **v2 (optional)**: regenerate the same sheet with `subject_ids: [<id>]` to *tighten* identity, re-export,
   retrain. The view list and layout never change, so v1 and v2 sets are directly comparable.

### D2.5 Sheet YAML and export

```yaml
canvas: { width: 1280, height: 1920, scale: 0.25 }
character: ellie
subject_id: 15          # filled after training; empty for the v1 bootstrap
layers:
  - { name: face_forward,   image: cast/ellie/png/face_forward.png,   x: 640, y: 960, width: 1280, height: 1920 }
  - { name: body_front,     image: cast/ellie/png/body_front.png,     x: 640, y: 960, width: 1280, height: 1920 }
  - { name: face_threequarter, image: cast/ellie/png/face_threequarter.png, x: 640, y: 960, width: 1280, height: 1920 }
  # ... one entry per view, in D2.2 order
```

Export contract (`--dataset` mode, §G):

```
datasets/ellie_v1/
  face_forward.png      face_forward.txt
  body_front.png        body_front.txt
  ...
```

Caption template per PNG, written by the exporter, never by hand:

```
{{trigger}}, <stable descriptors from BOOK-BIBLE §1>, <view name>, plain background
```

`{{trigger}}` is substituted from the Cast registration (`ellie_v1`, `biscuit_v1`, `dadfarm_v1`) — triggers
are assigned by Guaardvark and must not be typed into any prompt or caption by a human.

## D4. The bg provenance block (required in every `page.model.md`)

A reviewer must be able to prove the plate in the Simulator is the one that came
from the render, so `fountain2pages.py` writes a measured block per page:

```
- bg provenance (one plate, three artefacts):
  - `Photoshop/biscuit/p1/art/bg.png` — 1920x1280, 3269585 bytes, md5 842f559c…
  - `Photoshop/biscuit/p1/png/bg.png` — 2776x1440, 5930167 bytes, md5 12995657…
    — produced from art/bg.png by `fit: cover` to the 1920x1280 canvas then
    `extend: mirror` overscan to 2776x1440;
    this is the plate both the PSD `bg` layer and `bg.lua` carry
    (the `Solar2D/App/biscuit/assets/images/p1/bg.png` the Simulator loads).
  - `Scripts/asset_gate.py` proves the chain: the PSD bg layer and the
    installed PNG must both hash to png/bg.png.
```

The md5s are measured at generation time, never typed; `build_book.sh` re-runs
the model pass after the plates are written so a clean build settles in one go.

## E. Model schema (`Photoshop/biscuit/<page>/page.model.md`)

Mirrors `sample_scene.model.md`, with book-specific additions marked ★.

```markdown
# p1 — Meadow — Technical Model
## Scene Information
- Page: p1 · Spread: 1 · Source: book.fountain "INT. FARMHOUSE MEADOW - DAY"
## Backgrounds
### bg
- Description: wildflower meadow below the stone cottage, gouache
- Size: 2776x1440 (overscan) · Safe composition: 1920x1280 · Aspect: 1.928 / 1.5
## Characters
### ellie
- Cast: 15 · Trigger: ellie_v1 · Mode: baked | sprite
- State: happy, walking
- Placement: centre-left, 62% of frame height
## Assets
- images/p1/bg.png
## Page Text ★
- Caption: "Ellie loved summer mornings at the farmhouse."
- Layer: caption (text, bottom 12%, cream on 40% scrim)
## Audio ★
- narration_p1: read the caption, warm, slow
## Generation ★
- model: zimage-turbo · style: artistic · auto_enhance: false
- subject_ids: [15] · seed: 771 · size: 1024x683 → upscale 1920x1280
```

## F. YAML schemas

`page.layers.yaml` (order = paint order, first = back):

```yaml
canvas: { width: 1920, height: 1280, scale: 0.25 }   # safe area, NOT the background size
layers:
  - name: bg
    image: Photoshop/biscuit/p1/png/bg.png        # 2776 x 1440 overscan (fit: cover from page art)
    x: 960   # centre of the 1920x1280 canvas, PSD px
    y: 640
    width: 2776
    height: 1440
    fit: cover          # cover | contain | stretch
  - name: ellie
    image: Photoshop/biscuit/p1/png/ellie.png     # inside the 1920x1280 safe area
    x: 720
    y: 660
    width: 640
    height: 900
    transparent_color: auto
    transparent_tolerance: 40
  - name: caption
    x: 960
    y: 1150
    width: 1600
    height: 160
    text: "Ellie loved summer mornings at the farmhouse."
    font_size: 64
    text_color: "#FFF8EC"
```

`page.audios.yaml`:

```yaml
- name: narration_p1.wav
  description: "Ellie loved summer mornings at the farmhouse."
```

## F2. Lua emission contract (`Scripts/layers2lua.py`)

Verified against `kwik/components/kwik/layer_image.lua` (source now linked) and the working
`components/p2/layers/bg.lua`. One file per layer, one layer type:

```lua
-- $weight=<N>                      -- paint order, 0 = front (matches models/<page>/index.json)
local M = require("components.kwik.layer_image").new()
local layerProps = {
  blendMode = "normal",
  height    = <yaml height>,        -- PSD px, NOT scaled
  width     = <yaml width>,
  kind      = "pixel",
  name      = "<layer name>",
  type      = "png",
  x         = <yaml x>,             -- centre of the layer in PSD px
  y         = <yaml y>,
  alpha     = <opacity or 1>,
  anchorX = 0.5, anchorY = 0.5, rotation = 0, shapedWith = "",
  -- NO xScale / yScale fields: setProps already multiplies by 0.25
}
M:setProps(layerProps)
```

Rules the emitter enforces:

1. `layerProps` values are **PSD pixels verbatim** — `setProps` applies `×0.25` and the centre offset.
   The emitter never divides, never emits `xScale`, and fails if the YAML contains one.
2. Asset path is `assets/images/<page>/<layer>.png` (name = layer name, `type = "png"`); the emitter
   copies/renames from `Photoshop/biscuit/<page>/png/` so Kwik's own loader resolves it. Hand-written
   `display.newImageRect` was proven not to resolve paths — do not reintroduce it.
3. **Captions are image layers, not live text.** The stock template's `hello` "text" layer is emitted as
   `layer_image` with `kind` unquoted (= nil), i.e. text is baked to a PNG by the artist. `layer_text.lua`
   exists but does its own `fontSize/2`, `width/4` fiddling and needs a same-named target object — avoid
   for books. Caption PNGs come out of the PSD step.
4. Idempotent: `--force` overwrites `components/<page>/layers/*.lua`, `--check` diffs without writing.
5. To verify once against a real project: whether layer order needs `models/<page>/index.json`
   (the stock template has one; our `biscuit` pages do not). Emit it if `$weight` alone proves
   insufficient — that is a one-run check, not a design question.

## G. Script work required

`Scripts/create_layered_psd.py` is an older version of the documented script: it hardcodes a
**1920 × 1080** canvas and supports only `color`/`text` layers — **no `image:` layers**. Patches, in order:

1. Read `canvas:` from the YAML (default 1920 × 1280); drop the hardcoded 1080.
2. Add `image:` layers with `fit: cover|contain|stretch`, honouring `x`/`y` as **centres** (current script
   treats them as top-left; the plugin uses centres — this is the single most important patch).
3. `transparent_color: auto` (key the dominant border colour) + `transparent_tolerance`, `opacity`.
4. Emit `png/<layer>.png` per layer (already partly there) so the same YAML also feeds Solar2D.
5. Optional `--check` mode: assert every `image:` path exists and every layer rect is inside the canvas
   (background excluded — it is meant to bleed, §C).
6. New `Scripts/layers2lua.py` per §F2 — the headless replacement for the UXP publish step.
7. `--dataset` mode per §D2.5: for a cast sheet, write `datasets/<name>/<layer>.png` + `<layer>.txt`
   (caption from the template, `{{trigger}}` substituted), and record the view order in a
   `dataset.yaml` so the training job is reproducible from the sheet alone.

Note: `x`/`y` as centres means a 2776 × 1440 background at (960, 640) has PSD bounds starting at
(−428, −80). The script must place layers with negative offsets rather than clamping.

Prerequisite: `pip install psd-tools pillow pyyaml` in a venv (**not installed** on this machine;
`python3 -c "import psd_tools"` currently fails). Nothing in phase 1 needs it — geometry and Fountain
can be authored first.

## H. Art generation contract

- **Two sizes per page.** Safe area 1920 × 1280 (1.5:1) — everything readable must live here. Background
  2776 × 1440 (1.928:1) — overscan, may be cropped by any device. Render the background at 1388 × 720 and
  upscale 2× (or generate directly at 1.928:1); never render 1024 × 768 and crop, that changes composition.
- **How the bleed is made, when the art is only 1920 × 1280.** Never synthesise it.
  `Scripts/upscale_plates.py` enlarges the approved 1920 × 1280 plate once, to
  **2776 × 1852** (1.4458× — a near-lossless resample that adds no detail), and
  both plates are **centre crops of that one source**:

  | plate | crop of 2776 × 1852 | use |
  | page plate | centre 1920 × 1280 | the frame the reader always sees |
  | bleed plate | centre 2776 × 1440 | `bg` in the PSD and `bg.lua` |

  Because the crops are concentric, the frame is pixel-for-pixel the middle of the
  bleed, and every pixel in the bleed is a real pixel of the approved art. No
  reflection, no repetition, no join to hide. `overscan: crop-from-larger-source`
  is recorded per page in `page.model.md`.
  `Scripts/overscan_check.py` enforces it: it verifies the plate is exactly that
  centre crop, that the crop is centred, that **every bleed column is the source
  column at the same coordinate** (a reflection would break this), and that the
  seam delta is interior-like. The GAN upscaler path exists
  (`--engine guaardvark`) for boxes with a usable GPU; on this one the service is
  CPU-only, so Lanczos is the default and the choice is logged in the model.
- **`extend: mirror|edge|transparent` still exists but is not used by the book.**
  If a page ever has no larger source, the emitter refuses to invent one: it fails
  and tells you to run `upscale_plates.py`. Historical note: `extend: mirror` used
  to mirror-*tile* (reflect the opposite edge), which put a flipped copy of the
  scene's far end into the bleed — the "second cottage" defect of 2026-10-26.
- **Thumbnail-first** (`wokflow_image_generation_from_fountain.md` §5.1): 3–4 seeds at 512 × 341, pick one,
  then one full-size render with that seed. Cost guard: one full render per page.
- **Two modes**, declared per page in the model:
  - `baked` — bg layer contains the characters. Simplest, matches what p1–p3 already are. One layer.
  - `layered` — `bg` is the environment with **no characters**; each character is its own sprite
    (flat magenta backdrop, `transparent_color: auto` at assembly). Identity is then pinned by one
    sprite per character reused across pages, and placement is editable in the PSD.
  Recommendation: `baked` for p1–p3 (already rendered, re-frame only), `layered` from p4 onward, where
  Dad/Biscuit repetition starts to matter and the PSD earns its keep.
- Prompts are composed from the model: art-direction block (bible §0) + `@tag` descriptions (§1) +
  the scene's action line + the named state. No new prompt language.

## I. Audio

Narration per page from the caption via eSpeak-ng TTS (`Misc/espeak_ng/create_wav_mp3.py` upstream;
`espeak-ng` is **not installed** here). Phase 3, non-blocking: pages render fine with a silent audio
layer. Names must match `page.audios.yaml` so `kwik asset check` stays at exit 0.

## J. Phase plan

| phase | work | acceptance | GPU |
|---|---|---|---|
| -1 | Cast sheets (§D2): one 1280 × 1920 PSD per character, 8 layers, `--dataset` export | each layer opens as a clean PNG with no background; figure baseline and height identical across views; caption files carry the registered trigger | 8 renders per character (only for new cast — Ellie/Biscuit/Dad LoRAs already exist) |
| 0 | Fix geometry: patch `create_layered_psd.py` (§G 1–5) + write `layers2lua.py` (§F2), emit p1–p3 PSDs **and** Lua from existing art (safe area 1920 × 1280, `bg` overscan 2776 × 1440 via `fit: cover`), install the 960 × 590 skin | all three pages render **inside** the page frame from *our* Lua; `final_p*.png` recaptured; no `xScale` in any `layerProps`; background bleed equals 107/20 design units; PSD opens in Photoshop | none |
| 1 | Author `Scripts/book.fountain` (8 spreads + 2 covers) → `Photoshop/biscuit/*/page.model.md` | every scene has a page id, tags from the Cast, a caption, and a 1.5:1 asset list | none |
| 2 | Generate YAMLs → PSDs → Lua → publish; render art for p4–p8 + covers | 10 pages, 0 Lua errors, `kwik asset check` exit 0, consistency spot-check vs `book_art_3pages.png` | 6 renders |
| 2b | Hand the PSDs to a human: refine in Photoshop, then optionally re-publish one page via UXP and diff against our emitted Lua | diff is empty except cosmetic fields — proves §C against the upstream writer | none |
| 3 | Narration TTS, caption typography via `kwik font fetch`, front/back cover lockup | book reads end-to-end in the Simulator; captions legible at 480 × 320 design units | none |
| 4 | Ship: `kwik build` for the target device, archive PSDs + YAMLs + Fountain as the reproducible source | single command reproduces `components/` from source files | none |

## K. Risks

- **The UXP exporter is not on the critical path.** We emit Lua ourselves, so a failure there costs nothing.
  The human round-trip (PSD → Photoshop → optional UXP publish) is a *verification* track in phase 2b:
  if the exporter disagrees with our emitter, the diff is the ground truth and we adjust the emitter.
- **Chroma-keying gouache** is lossy on soft edges. Mitigation: `baked` mode remains a supported
  fallback; `layered` is opt-in per page.
- **Cast-sheet leakage.** A scene background, a second character, or a changed outfit in one layer is the
  most expensive mistake in this pipeline: it is invisible until the LoRA is trained and every page is
  subtly wrong. Run `--dataset --check` before training and eyeball all layers on a flat background.
- **`psd-tools` writing layered PSDs** produces documents that Photoshop reads but that are not
  bit-identical to Photoshop's own; the UXP exporter is the real consumer, so verify in phase 0.
- **Do not** reintroduce `xScale`, alternate canvases, or `@2x` siblings. Those are the four variables
  that made the proof un-debuggable.

---

## L. Final state (2026-10-26)

What this design became once it was built and proved. Kept separate from §A–§K so the
original intent stays readable; where the two disagree, this section wins.

### L.1 What actually shipped

| area | planned | shipped |
|---|---|---|
| page tree | `pages/<page>/` at the repo root | **`Photoshop/biscuit/<page>/`** — the page tree *is* artwork and lives beside the other authored Photoshop material. Root decided once in `Scripts/paths.py`, overridable with `BISCUIT_PAGES_DIR`; no script types the path twice. |
| bleed (overscan) | 2776×1440 via `fit: cover` + `extend: mirror` from the 1920×1280 plate | **crop of a larger source**: `art/bg-large.png` at **2776×1852** = `ceil(1280 × 2776 / 1920)`, the smallest enlargement whose centred 2776×1440 still contains the whole frame. Page plate = centre 1920×1280; bleed = centre 2776×1440. Nothing is reflected or invented. |
| enlargement engine | assumed GPU upscaler | **Pillow Lanczos 1.4458×** by default. Guaardvark's upscaling service is CPU-only here (`gpu: N/A`): HAT-L 4× on a 1920×1280 plate held a core for minutes without finishing, Real-ESRGAN did not complete a single 480×320 tile in three. `--engine guaardvark` is kept for GPU boxes. |
| layer structure | one `bg` layer | **4–6 layers per page**: `bg`, `ellie`/`biscuit`/`dad` as keyed sprite layers from `_sprites/`, `caption_scrim`, `caption`. |
| audio | narration + sfx declared in `page.audios.yaml` | **narrations generated** (`Solar2D/App/biscuit/assets/audios/narration_p1..p8.wav`); **sfx still declared only** — the YAML lists them, no files exist. Do not describe sfx as delivered. |
| asset install | copy after each page build | copy **plus a gate**: `Scripts/asset_gate.py` compares md5 of every installed `assets/images/<page>/<layer>.png` against its source and exits non-zero on drift. |
| verification | manual | `Scripts/build_book.sh --check` runs the whole chain read-only and exits non-zero on any difference; `overscan_check.py` proves the bleed is a crop (0 mirrored columns) and the seam is interior-like; `frame_proof.py` renders the frame geometry proof. |

### L.2 The defect this section exists to stop

The first shipped bleed was mirror-*tiled*: `extend: mirror` reflected the **opposite** edge,
so every page's left/right band contained a flipped copy of the far side of the scene — the
"second cottage". Measured on p1: the right band equalled `art[:, 0:428]` flipped exactly
(mean diff 0.0), and the column delta across the seam was **42.9** against **2.7** for ordinary
neighbours. It was in the PSD as well as the app, because the PSD's `bg` layer is that same file
at offset (−428, −80).

Two rules that follow, and that any future change must keep:

1. **A bleed must be a crop, not a synthesis.** `overscan_check.py` asserts that every bleed
   column is the source column at the same x and that **zero** columns are a mirrored source
   column. Continuity alone is not proof — the broken build was continuous *and* duplicated.
2. **The model text, the emitter and the artefact must describe the same method.** The original
   `page.model.md` claimed `extend: mirror` while the pipeline had moved on; the mismatch is what
   let the defect survive review. `fountain2pages --check` now fails if they disagree.

### L.3 Known gaps at completion

- `Scripts/asset_gate.py` covers installed-asset vs `png/`, not the `art/bg-large.png` →
  `png/bg.png` leg. Extend before trusting it on a clean tree.
- The bleed source is a Lanczos resample, so it carries no invented detail — correct for a
  428 px band nobody sees, soft if the page itself is ever enlarged.
- sfx files are declared but ungenerated (see L.1).
- The completion auditor for this goal hung at "Final decision" four times (no client timeout),
  and twice returned a one-line stub. The goal was accepted by the human on the evidence in
  `docs/evidence/verification.md` instead. Fix the audit request's timeout before relying on it.

### L.4 Reproduce

```bash
Scripts/build_book.sh            # rebuild everything from Scripts/book.fountain
Scripts/build_book.sh --check    # verify only; non-zero exit on any drift
Scripts/asset_gate.py            # installed assets vs sources (md5)
Scripts/overscan_check.py        # bleed is a crop, no reflection, seam interior-like
kwik asset check                 # Kwik's own asset graph
```
