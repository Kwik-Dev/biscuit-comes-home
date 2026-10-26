# How this book was built (pipeline notes)

Reference workflow: neolemon.com *How to Illustrate a Children's Book with AI* (farmhouse example).
Tools: `kwik` (Kwik 5 / Solar2D CLI) for the book, `guaardvark` (local backend, Apple Silicon MPS)
for characters, LoRAs and page art.

## 1. Book scaffold (kwik)

```bash
kwik new biscuit-comes-home --dir ~/workspace/kwik/biscuit-comes-home
kwik book new biscuit p1 p2 p3 --select
```

Each page gets one full-bleed image layer named `bg`:

```bash
kwik layer remove bg --pages p1          # drop the template shape layer
kwik layer add bg --image --pages p1     # image layer: pixels from assets/images/<page>/
```

**Page art convention (calibrated against the running Simulator).** The page is 1.6:1. Store a
single `assets/images/<page>/bg.png` at **1920x1200** (no `@2x`/`@4x` siblings — their presence
changes what Solar2D picks and doubles the drawn size), and set in
`components/<page>/layers/bg.lua`:

```lua
width  = 1920, height = 1200,
x = 960, y = 640,        -- design-space centre
xScale = 1, yScale = 1,
```

Verified with a calibration image (red border = art edge, blue centre lines): the art is drawn
across 236x147 px of the 240x160 editor page frame, i.e. a full-bleed fit, not a crop.

> **Correction (2026-10-24):** the calibration result above was real but does not generalise. A
> synthetic 1920x1200 calibration PNG fits the frame; the real 1920x1200 page photos do **not** —
> they render ~2x and off-centre. An untouched stock template page renders broken the same way, so
> the framing defect is upstream in the editor/viewer, not in these settings. Current state on disk:
> p2/p3 are `1920x1200`, no `@2x`, `xScale = 1`; **p1 is still an outlier** (`960x640`,
> `bg@2x.png` present, `xScale = 2`). Normalise p1 before diffing anything. See `STATUS.md`
> § "NEXT ACTION".

**Gotchas found the hard way:**

- `kwik layer set` writes `<layer>_properties.lua`. That file is editor/generator input — it is
  **not** what the Simulator runs. To change runtime placement, edit `layers/bg.lua` itself (or
  regenerate it).
- `kwik page add --help` *creates a page* named `page1`; the command does not implement `--help`.
  Remove it with `kwik page remove page1 --force`.
- `kwik screenshot` only works while the project runs with `env.props.httpServer = true`
  (`kwik run --http-server`), and that server is started by the **editor** module — production
  mode (`env.mode = "production"`) renders the page but exposes no screenshot endpoint.
- `screencapture` of the whole screen is blocked in this environment; the in-app screenshot is the
  only visual channel.
- Solar2D caches textures under `~/Library/Application Support/Corona Simulator/Solar2D-*`;
  after changing an image, clear those folders or a stale texture makes the page look cropped.
- Screenshots are the editor canvas, so the visible frame (green outline) is the page boundary.
  Wait ~15 s after launch before capturing, or the frame is still empty.

## 2. Cast characters (guaardvark)

The Cast "plan" step invents a bible and shot list with an LLM. Two things bit us:

1. `cast plan` calls the character-generator LLM, which is hardcoded to `gemma4:12b`. That tag was
   not installed and the configured cloud provider (`deepseek-v4-flash` on ollama.com) now returns
   **410 Gone**, so planning failed with `bible generation failed (error)`. Fixed without a 17 GB
   download: `ollama cp gemma4:26b-mlx gemma4:12b` (aliases the installed model, shares blobs).
2. The auto planner writes **photographic** prompts ("a photo of ellie_v1, woman. close-up, lush
   garden greenery") and the prompt composer hardcodes the `a photo of` prefix. The sheet it
   produced was photoreal — wrong for a picture book, and wrong as a LoRA anchor
   (full-body/white-background rule).

So the reference sheets are **curated**, not planner output, and deliberately **not** the
Neolemon/Pixar look (the first pass reproduced that style far too closely — an IP risk, so the cast
and the medium were redesigned):

- **Medium:** hand-painted gouache + coloured pencil on textured paper — muted mustard / terracotta
  / sage / cream, flat shapes with visible brush edges, paper grain. No 3D, no photorealism.
- **Cast (original):** Ellie — seven, warm brown skin, short springy dark curls with a
  mustard ribbon, round gold-rimmed glasses, sage pinafore over a cream shirt, cream tights, red
  boots. Biscuit — small scruffy terracotta puppy, one white ear, knotted teal bandana. Dad — tall
  lean farmer, short grey beard, green flat cap, rust jumper with patched elbows, corduroy trousers.
- 6 renders per character from fixed prose: description → pose/framing → art-direction tail
  ("Hand-painted children's picture-book illustration in gouache and coloured pencil on textured
  paper … plain off-white paper background, no props, no text, not a 3D render, not photorealistic").
- `guaardvark images generate -f <chars>.txt -m zimage-turbo -W 768 -H 768 --style artistic --no-auto-enhance`

**Use `--no-auto-enhance`.** Without it every render runs a prompt-rewrite through the configured
cloud LLM; that endpoint returns 410 Gone, the backend falls back to a 17.6 GB local model, RAM
drops to ~3 GB free and ComfyUI's Z-Image renders start timing out. With the flag a 768² still lands
in ~30-60 s; without it, in minutes or not at all.

Triggers: `ellie_v1`, `biscuit_v1`, `dadfarm_v1` (suffixed so they never collide with real words).
Refs are replaced per design change: `DELETE /subjects/<id>/refs/0` in a loop, then re-upload.
Training: `guaardvark cast train <id> --yes --backend local` (lora_trainer plugin, enabled locally;
the RunPod alternative is disabled, so nothing is billed). 6 refs → 480 steps at rank 16 / res 512,
≈ 4 s/step on M5 Pro MPS.

## 3. Page art

Scene prompts live in `/tmp/scenes/p1..p3.txt` and are also in `BOOK-BIBLE.md`; each render passes
`subject_ids` for the characters on that page (the LoRA trigger is applied by the system, never
typed by hand). Page 1: Ellie. Page 2: Ellie + Biscuit. Page 3: Ellie + Biscuit + Dad.

## 4. Verification

- `kwik book` / `kwik page` — book `biscuit`, pages p1 p2 p3, all in `index.lua`.
- `kwik asset check` — no broken/dangling/unlinked entries.
- `kwik run --http-server` + `kwik screenshot` per page → `.kwik/logs/screenshot.png`.
- Simulator log clean of Lua errors (`grep -i error .kwik/logs/simulator.log`).
