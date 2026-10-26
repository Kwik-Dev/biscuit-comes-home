# Page generation process — general procedure

How to build a Kwik / Solar2D picture-book whose pages are generated from text sources, with
photoshop-track artefacts and a Lua build that cannot silently drift. This is the reusable
procedure; `docs/PAGE-GENERATION-PLAN.md` is the design record for *this* book and
`docs/PIPELINE.md` is its implementation history.

The point of the whole thing: **`Scripts/book.fountain` is the source of truth.** Everything
else — models, YAML, PSDs, PNGs, Lua, installed assets — is derived, and `--check` modes prove
the derivation is current.

## 0. Decide the three contracts first

| contract | value in this book | why it must be decided before code |
|---|---|---|
| **page frame** | 1920×1280 (1.5:1) | every layer coordinate is in these pixels; changing it invalidates every PSD |
| **device plate** | 2776×1440 (1.928:1) | the Simulator/canvas aspect; the bleed exists only to cover the difference |
| **design space** | 480×320 at 2× (`setProps` applies ×0.25 + content-centre offset) | the Lua layer props are PSD pixels; the plugin scales them |

Write them in one place (`Scripts/paths.py` for paths, the plan doc for numbers) and never type
them twice.

## 1. Author the text sources

```
Scripts/book.fountain          # scenes, cast tags, captions, audio cues
```

`fountain2pages.py` turns it into, per page:

```
Photoshop/<book>/<page>/page.model.md      technical model: prompts, subject_ids, provenance
Photoshop/<book>/<page>/page.layers.yaml   the layer stack: name/x/y/width/height/image|color/text
Photoshop/<book>/<page>/page.audios.yaml   narration + sfx cues (names only)
```

Rules that keep this honest:

- **`page.model.md` records provenance, not intent.** For the background: source path, md5,
  pixel size, and which crop produced which plate. If a reviewer cannot reproduce the plate from
  the model, the model is wrong.
- **`subject_ids` carry identity; triggers never appear in prompts.** The backend applies the
  Cast LoRA; a prompt containing `ellie_v1` means someone is bypassing the Cast.
- **Audio is either generated or marked ungenerated.** Declaring `narration_p3.wav` in YAML while
  no such file exists is a lie the build will happily ship.

## 2. Render the art, then enlarge once

```
render_pages.py <page...>        # one still per page at the frame size (1920×1280)
upscale_plates.py --all          # art/bg-large.png at 2776×1852
```

The enlargement exists so the bleed can be a **crop**: both the page plate (centre 1920×1280)
and the bleed plate (centre 2776×1440) come out of the same larger file, concentrically. Nothing
is reflected, tiled or outpainted.

- Prefer a real upscaler on a GPU box (`--engine guaardvark`). On CPU it is unusable: HAT-L 4×
  on 1920×1280 held a core for minutes without finishing; Real-ESRGAN did not complete a single
  480×320 tile in three minutes. Pillow Lanczos at ~1.45× is the honest default — it invents
  nothing, which is exactly what a bleed needs.
- **Never** `extend: mirror`, `extend: tile`, or any other synthesis to fill a bleed. Reflection
  duplicates the picture by definition; mirror-*tiling* reflects the **opposite** edge, so the
  band shows a flipped copy of the far side of the scene. Both are visible in the PSD.

## 3. Build the Photoshop track

```
create_layered_psd.py <page.layers.yaml>          # -> page.psd + png/<layer>.png
```

- `layerProps` are **PSD pixels verbatim**; `x`/`y` are layer *centres*.
- **No `xScale` / `yScale`, ever.** Per-axis scale is the single field that made the geometry
  un-debuggable; the plugin's `setProps` already applies the content scale.
- Emit one PNG per layer, so the same YAML feeds both tracks (PSD and Lua) and neither can drift
  from the other.

## 4. Emit the Lua build

```
layers2lua.py --all       # -> Solar2D/App/<book>/components/<page>/layers/*.lua
```

- One Lua file per layer, loaded in PSD z-order.
- A character must be its own layer (`ellie`, `biscuit`, `dad` …) sourced from `_sprites/`, not
  baked into `bg` — otherwise there is no layer structure to inspect or re-compose.
- Keep the emitted header honest: which YAML produced it, that props are PSD pixels, that no
  scale fields exist.

## 5. Install, then gate

```
cp png/<layer>.png  Solar2D/App/<book>/assets/images/<page>/<layer>.png
asset_gate.py            # md5 of every installed layer vs its source
```

The gate is not optional. Copy-then-forget is how the app ships last week's image while the tree
looks correct. It must exit non-zero and name the drift: `page/layer: installed <md5> != source
<md5>`.

## 6. Prove it, in two independent ways

```
frame_proof.py --all        # geometry: every layer inside the frame, composite written to docs/evidence
kwik run . --skin <landscape skin>   # the actual app
kwik asset check            # Kwik's own asset graph, exit 0
```

- Screenshot every page and **look at it**. Layout, caption legibility and z-order are only
  judgeable visually; the numeric checks cannot see a caption clipped by its plate.
- Beware `kwik screenshot`'s viewport: the crop it captures is not necessarily the page frame.
  When a screenshot disagrees with the app, believe the app and the editor.
- Keep the evidence: `docs/evidence/frame_*.png`, `sim_raw_*.png`, `simulator-run.log` with the
  error-line count.

## 7. One command, and a check mode

```
Scripts/build_book.sh              # rebuild everything from the Fountain source
Scripts/build_book.sh --check      # verify only; non-zero exit on drift
```

A pipeline without `--check` is a pipeline that silently rots. `--check` must run the whole chain
read-only — sources, PSDs, Lua, assets, geometry proof — and fail on the first difference.

## Failure modes seen in practice

| symptom | cause | fix |
|---|---|---|
| a second cottage appears in the bleed, PSD included | `extend: mirror` reflecting the opposite edge | crop from a larger source; assert 0 mirrored columns |
| seam delta 40+ vs interior 3 | same | same |
| `page.model.md` says one method, artefacts show another | provenance written by hand, not by the emitter | emitter writes the provenance block; `--check` compares |
| app shows an old image, tree is correct | install step skipped | `asset_gate.py` in the build |
| every page flattened into one `bg` | layers declared but never emitted as separate images | one PNG per layer + one Lua per layer |
| caption cut top and bottom | text larger than its plate (1600×180 | raise plate height or shrink type; verify on a frame |
| geometry "proven" then unexplained | `xScale` reintroduced | forbid per-axis scale in `layerProps` |
| narration "delivered" but silent | YAML declares a file nobody generated | generate it, or mark it ungenerated in the model |

## Invariants, as a checklist

- [ ] `layerProps` contain no `xScale`/`yScale`
- [ ] every layer has a `png/<layer>.png` and a `components/<page>/layers/<layer>.lua`
- [ ] bleed is a crop of `art/bg-large.png`; 0 columns are a mirrored source column
- [ ] installed assets md5-match their sources
- [ ] `build_book.sh --check` exit 0, `kwik asset check` exit 0
- [ ] every page screenshotted and visually inspected
- [ ] audio: each declared file either exists or is marked ungenerated
