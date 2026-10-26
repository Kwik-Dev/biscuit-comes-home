# Working handoff — V2 page pipeline

Append 3–5 lines after every step. If a session dies, this file is the resume point.
The long-form project status lives in `docs/STATUS.md`; the plan is
`docs/PAGE-GENERATION-PLAN.md`; how to run it is `docs/PIPELINE.md`.

## Log

### 2026-10-26 19:47 — caption/scrim drift closed
- `build_book.sh --check` was failing on 8 pages: the 240 px caption plate and the
  0.86 scrim were in the YAML but had never been re-emitted (`caption_scrim.lua`
  stale on p2–p8, p1 scrim PNG stale). Full `build_book.sh` run fixed it; `--check`
  is now clean (`ok: 0 written, 43 unchanged`).
- Verified: `Photoshop/biscuit/p*/png/caption.png` = installed `assets/images/p*/caption.png`
  (md5 identical), PSD p1 has `caption 1600x240 @ 160,1030`, scrim alpha ramp ends
  at 219/255 (= 0.86).
- Simulator restarted (pid 88950), all ten pages screenshotted to
  `docs/evidence/sim_raw_{cover,p1..p8,back}.png`; zero Lua errors in
  `.kwik/logs/simulator.log`.
- Next: build the md5 asset gate, then move `pages/` → `Photoshop/biscuit/`.

### 2026-10-26 20:0x — single path constant, tree moved, md5 gate added
- `Scripts/paths.py` is now the only place the page tree is named (`PAGES_DIR`,
  `SPRITE_DIR`, `ASSETS_DIR`, `COMPONENTS_DIR`); all six scripts import it and
  `BISCUIT_PAGES_DIR` overrides it. `build_book.sh` exports the same root.
- `pages/` → `Photoshop/biscuit/` (nothing under it was git-tracked; PSD/PNG
  ignores moved in `.gitignore`). `Photoshop/book/` untouched.
- New `Scripts/asset_gate.py`: md5 of every installed layer PNG vs
  `Photoshop/biscuit/<page>/png/<layer>.png`, plus the PSD `bg` layer by decoded
  RGBA hash. Runs as step 6/6 of `build_book.sh`. Passes:
  `ok: 10/10 pages, 33/33 layer images match`; perturbing one PNG makes it exit 1
  with `p2/caption: installed … != source …` (tested, then restored).
- `page.model.md` now carries measured bg provenance (1920x1280 art → 2776x1440
  cover+mirror plate) with byte counts and md5s; `2b/6` re-runs the model pass so
  a clean build settles in one go.
- Next: restart the Simulator on the moved tree, re-shoot all ten pages, then
  update the docs (`PAGE-GENERATION-PLAN.md`, `PIPELINE.md`, `Photoshop/biscuit/README.md`).

### 2026-10-26 20:3x — post-move verification, docs, provenance
- Full rebuild on the moved tree, then `build_book.sh --check` → exit 0
  (`ok: sources and generated files agree`, gate `33/33`).
- Simulator restarted (fresh pid) on `Photoshop/biscuit` tree: all 10 pages shot
  with a 2 s pause (`docs/evidence/sim_raw_*.png`), 0 new tracebacks. Back-to-back
  `--page` navigation without a pause trips the *editor's* panels
  (`selectLayerFilter.lua:92`, `layerTable.lua:136`) — a capture race, documented
  in `docs/STATUS.md`; with the pause it does not reproduce.
- Goal criteria re-proved: `kwik asset check` exit 0; every non-bg layer of all
  10 pages inside 0..1920 × 0..1280 (scripted box check, none outside); no
  `xScale`/`yScale` in any YAML or emitted Lua; cast PSDs 1280x1920 with the 8 §D2
  views full-canvas at (0,0)→centre (640,960); `datasets/*_v1` 8+8 PNG/txt with
  trigger-bearing captions.
- Docs updated: `PAGE-GENERATION-PLAN.md` (tree decision + new §D4 provenance),
  `PIPELINE.md` (paths module + gate step), `Photoshop/biscuit/README.md`,
  `docs/STATUS.md` (Paths/Asset gate/Provenance rows + Decisions + capture-race
  note), `docs/evidence/README.md` (asset-gate section). `.gitignore` follows the
  move and now ignores `__pycache__/`.
- Nothing committed; worktree carries the change for review.

### 2026-10-26 — completion audit round
- Auditor returned no findings (its report was a single preamble line), so every
  criterion was re-proved independently and recorded in
  `docs/evidence/verification.md` (nine sections, each with the command and its
  observed output).
- Fresh Simulator run, all ten pages, 2 s pause between navigations; the log is
  kept verbatim as `docs/evidence/simulator-run.log`:
  `grep -c 'GET.*/biscuit/'` = 10, `grep -c 'Runtime error\|stack traceback'` = 0.
- Exercised `create_layered_psd.py` end to end on a throwaway spec: `canvas:`
  honoured (800x533), bg written at (-50,-34) 900x600, `fit: stretch` and
  `fit: contain` both produce the declared boxes, `transparent_color: auto`
  keys corners to alpha 0, `--check` agrees, `--dataset` exported
  `datasets/test_v1/*.png|txt` with the trigger in every caption (removed after).
- `layers2lua.check_layer` rejects `xScale`; all ten YAMLs declare one canvas
  1920x1280 and a 2776x1440 `fit: cover` + `extend: mirror` bg; no `@2x` files
  anywhere under `Photoshop/biscuit` or `Solar2D/App/biscuit`; p1 art md5
  unchanged (842f559c…), so no p1-p3 art was re-rendered.

### 2026-10-26 — overscan join defect (human report) fixed
- Root cause: `create_layered_psd.py`'s `extend: mirror` mirror-*tiled* — each band
  was a flipped copy of the scene's opposite edge, so p1 showed a second mirrored
  cottage on the right (and a far-side repeat on the left). Measured seam delta
  43.8/31.4 against an interior of 3.77; right band matched `flip(art)` at offset
  1492, i.e. the far side.
- Fix: reflect the **adjacent** band (option 2 of the three offered — option 1
  would re-render 11 plates, which the objective forbids for p1–p3; option 3 would
  drop the declared 107/20 bleed the geometry contract depends on).
- New `Scripts/overscan_check.py`, wired in as step 7/7: seam delta vs interior,
  plus band-offset proof of which slice was reflected. All ten pages now
  `seam 0.0 (interior 3.5–7.9)`, band L off=1492 (=1920−428, adjacent), R off=0.
- Rebuilt all 10 pages: PSDs, Lua, installed PNGs; `asset_gate` 33/33,
  `kwik asset check` exit 0, fresh Simulator run (docs/evidence/simulator-run.log:
  10 page GETs, 0 error lines), fresh `docs/evidence/frame_*.png`.
- `page.model.md` records `overscan: edge-mirror (adjacent reflection, …)`;
  `docs/evidence/verification.md` §10 has the before/after numbers. `build_book.sh
  --check` exit 0.

### 2026-10-26 — route A: the bleed is a crop of a larger source
- New `Scripts/upscale_plates.py` (step 1/8): approved 1920x1280 plate -> 2776x1852
  once (`art/bg-large.png`, ~6 MB/page, git-ignored, 17 s for all ten).
- `bg_layer()` now emits `image: art/bg-large.png`, `width/height: 2776x1440`,
  `crop: {top: 206, bottom: 206}` — no `fit_to`, no `extend`. The page plate is the
  centre 1920x1280 of the same file, so the two crops are concentric and every
  bleed pixel is a real pixel at its true coordinate. The emitter now FAILS if
  bg-large is missing rather than inventing a bleed.
- `Scripts/overscan_check.py` rewritten for the crop method with the direct
  assertion the old one lacked: all 856 bleed columns must equal the source column
  at the same coordinate, and none may be a seam reflection. All ten pages:
  856/856 identity, 0 mirrored, seam 3.3-8.3 vs interior 2.7-8.2.
- Proved the check is not vacuous: a plate rebuilt the old mirror-tiled way fails
  three assertions (not the declared crop, 856 bad columns, seam 52.5/18.9).
- Engine note: the Guaardvark upscaler is CPU-only here (`gpu: N/A`); HAT-L 4x on
  1920x1280 ran a full core for minutes, Real-ESRGAN did not finish a 480x320 tile
  in 3 min. Default is Lanczos; `--engine guaardvark` kept for GPU boxes.
- Rebuilt all ten pages (PSD + Lua + installed PNGs), `asset_gate` 33/33,
  `kwik asset check` exit 0, Simulator restarted, ten pages shot with a 2 s pause,
  `docs/evidence/simulator-run.log` = 10 page GETs / 0 error lines, fresh
  `frame_*.png`. `build_book.sh --check` exit 0.
- Model text corrected: `page.model.md` no longer claims `extend: mirror`; it now
  states that both sizes are centre crops of `art/bg-large.png`. Emitter and
  artefact finally describe the same method (that mismatch is what let defect 1
  hide). `fountain2pages --check`, `build_book.sh --check` exit 0.
