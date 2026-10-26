# Status — biscuit-comes-home, V2 pipeline

Supersedes `archive/V1/STATUS.md`. The plan is `docs/PAGE-GENERATION-PLAN.md`;
how to run it is `docs/PIPELINE.md`.

## What is done

| Stage | Result |
|---|---|
| Emitter | `Scripts/layers2lua.py` writes one Lua file per declared layer, in YAML (paint) order, with `layerProps` = PSD pixels verbatim and `x`/`y` as centres. It **rejects** `xScale`/`yScale` and greps every emitted layer file for them (`--check` fails the build). |
| PSD builder | `Scripts/create_layered_psd.py` reads `canvas:`, supports `image:` layers with `fit: cover\|contain\|stretch`, `fit_to: canvas` + `extend: edge\|mirror\|transparent`, `crop:`, `transparent_color: auto` + tolerance + opacity, negative offsets; `--check` and `--dataset` modes. |
| Text chain | `Scripts/fountain2pages.py` turns `Scripts/book.fountain` into `Photoshop/biscuit/<page>/{page.model.md,page.layers.yaml,page.audios.yaml}` for all ten pages (cover, p1–p8, back). |
| Build | `Scripts/build_book.sh` reproduces `Photoshop/biscuit/*/png`, `Photoshop/biscuit/*/page.psd` and `Solar2D/App/biscuit/{components,assets,index.lua}` from the Fountain; `--check` is the regression gate. |
| Geometry | `Scripts/frame_proof.py` re-implements `layer_image.lua`, asserts frame 480×320 and bg bleed 107/20 design units, and writes `docs/evidence/{frame,final}_<page>.png`. |
| Layered pages | `p1`–`p3` are layered: `bg` plate with no characters + one image layer per character (`Photoshop/biscuit/_sprites/<character>.png`, chroma-keyed from the flat sprite) + scrim + caption. `p4`–`p8`, `cover`, `back` are baked + scrim + caption. |
| Art | `p1`–`p3` plates and all three character sprites re-rendered (clean, no characters in the plates); `p4`–`p8`, `cover`, `back` rendered from the Fountain prompts with Cast `subject_ids`. No LoRA was trained or modified. |
| Audio | Narration for p1–p8 generated through Guaardvark Audio Foundry (Kokoro `af_heart`) at the exact declared names: `Solar2D/App/biscuit/assets/audios/narration_p<n>.wav`. SFX/music are **declared, not generated** (the Foundry FX/music backends are CUDA-only here) and every such entry is marked as a placeholder in `page.model.md`. |
| Paths | The page tree root is named once, in `Scripts/paths.py` (`Photoshop/biscuit`, override `BISCUIT_PAGES_DIR`); all six scripts and `build_book.sh` import it. Moved from `pages/` on 2026-10-26. |
| Asset gate | `Scripts/asset_gate.py` (step 6/6 of `build_book.sh`) md5s every installed layer PNG against its processed source and hashes each PSD's `bg` layer against the same source: `ok: 10/10 pages, 33/33 layer images match`. |
| Provenance | Every `page.model.md` carries the bg chain with measured md5s and sizes: `art/bg.png` 1920×1280 → `png/bg.png` 2776×1440 (`fit: cover` + `extend: mirror`) → PSD `bg` + `bg.lua` + installed PNG, plus the `overscan:` line naming the method. |
| Overscan | The bleed is not synthesised. `Scripts/upscale_plates.py` (step 1/8) enlarges the approved 1920×1280 plate once to 2776×1852; `bg` is the centre 2776×1440 crop and the page plate the centre 1920×1280 crop of that one source. `Scripts/overscan_check.py` (step 8/8) proves it: 856/856 bleed columns are the source column at the same coordinate, 0 are seam reflections, seam delta interior-like (3–8). |
| Simulator | All ten pages load; `kwik screenshot` of each; **0 Lua errors**; `kwik asset check` exit 0. |

## Evidence

`docs/evidence/` — `frame_*.png` (editor stage with the page frame), `final_*.png`
(the page at 1920×1280), `sim_raw_*.png` (live Simulator), `book_10pages.png`,
`geometry-report.md`, `README.md`.

## Decisions

* **The page tree lives at `Photoshop/biscuit/`, not `pages/`.** It is artwork and
  belongs with the other Photoshop material; `Photoshop/book/` (the Kwik
  template) stays untouched. The root is named once in `Scripts/paths.py` so the
  emitter and the builder cannot drift. Nothing under the old `pages/` was ever
  git-tracked — PSDs and layer PNGs are build artifacts.
* **The asset gate is part of the build, not a separate chore.** A rebuild that
  leaves a stale install is the one failure mode that looks green everywhere
  else, so `build_book.sh` cannot exit 0 with a mismatch.
* **`page.model.md` records measured provenance.** md5 + byte size for the render
  and the overscan plate; never a typed constant.

* **The bleed is a crop, never a reflection.** Two defects led here: `extend:
  mirror` used to mirror *tile* (a flipped copy of the scene's far side — the
  "second cottage", seam delta 31–44 against an interior of ~4), and the first fix
  was still synthesis (adjacent reflection: continuous join, but 428 px of the
  scene repeated on each side). Now the approved plate is enlarged once to
  2776 × 1852 and both plates are centre crops of it, so every bleed pixel is a
  real pixel at its true coordinate; `overscan_check.py` asserts exactly that and
  fails on any reflected column. `extend:` remains available but is unused by the
  book, and the emitter refuses to invent a bleed when the larger source is
  missing.

## Known issues / not done

* **p8 art**: the render puts a second puppy in the frame (one asleep on the
  pillow, one on the floor). Charming but wrong; needs a re-render or a hand fix
  in the PSD.
* **SFX and music**: not generated (backend unavailable on Apple Silicon). The
  pages render silently; the scene model's `audios = { }` is intentional so that
  missing files cannot break the build.
* **Audio playback** is not wired into the scene model yet — the WAVs exist at
  the declared paths but phase 3 (playback + caption typography) is outstanding.
* **Cast sheets**: eight §D2 views per character, canvas 1280×1920, one
  full-canvas layer per view at (640, 960), exported as `datasets/<trigger>/`
  with trigger-bearing captions and a `dataset.yaml`. Identity is consistent
  across each sheet, but the *face* views often came back as full-body renders
  rather than the close-ups §D2.2 asks for, and `body_back` is sometimes a 3/4
  back — a v2 sheet needs those views re-rolled or cropped. Nothing was
  retrained; the sheets are inputs for a future training run.
* **Editor-panel tracebacks while navigating.** Driving `kwik screenshot --page`
  back-to-back with no pause can trip the editor's own panels
  (`selectLayerFilter.lua:92`, `layerTable.lua:136`) — their layer store is
  mid-render. It is a capture race, not a page-render fault: with a 2 s pause
  between pages the same run logs zero tracebacks, and no page's components
  appear in any traceback.
* The Simulator window is scaled by macOS to fit the display, so
  `display.captureScreen` returns a smaller surface than `display.contentWidth/Height`
  and the editor canvas sits at the window origin. The authoritative geometry
  evidence is `frame_*.png`, computed from the plugin's own formula.
