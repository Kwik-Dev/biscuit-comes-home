# V1 archive — the proof build (2026-10-23 → 10-26)

Frozen snapshot of the first end-to-end proof, taken before the pipeline was rebuilt on the
Fountain → model → YAML → PSD/Lua design (`docs/PAGE-GENERATION-PLAN.md`).

## What V1 is

| | |
|---|---|
| Repo commit at freeze | `fffbbb1` (plus untracked generated tree, preserved here) |
| Book | `biscuit`, pages `p1 p2 p3` |
| Cast | 15 Ellie · 16 Biscuit · 17 Dad · 18 Farmhouse Meadow |
| LoRAs | `Ellie_v1` (local, 480 steps, ~31 min) · `Biscuit_v1` (local, 480 steps, ~31 min) · `Dad` = `subject_17_imported_v1` (RunPod job `5ee4d260…`, 507 s, imported with trigger `dadfarm_v1`) |
| Triggers | `ellie_v1`, `biscuit_v1`, `dadfarm_v1` |
| Page art | `zimage-turbo`, style `artistic`, `auto_enhance: false`; p1 `[15]` seed 771 · p2 `[15,16]` seed 772 · p3 `[15,16,17]` seed 1187 (rendered 1024×768, stored 1920×1200) |
| Verdict | characters consistent across all three pages; assets wired; `kwik asset check` exit 0; three pages load with **0 Lua errors** |
| Known defect | page art drew ~2× and off-centre, each page showing a crop |

## Contents

```
Solar2D/App/biscuit/     the whole generated book: index.lua, p{1,2,3}.lua,
                         models/p{N}/, components/p{N}/layers/bg.lua,
                         assets/images/p{N}/bg.png (+ p1 bg@2x.png)
docs/evidence/           book_art_3pages.png  (consistency proof)
                         anchors_{ellie,biscuit,dad}.png  (LoRA training refs)
                         final_p{1,2,3}.png   (Simulator screenshots)
                         book_3pages.png      (the defect, side by side)
                         control_stock_template_page.png  (upstream control)
STATUS.md                status as of freeze, incl. the 10 failed prop permutations
PIPELINE.md              pipeline notes + the (later corrected) calibration claim
BOOK-BIBLE.md            cast, art direction, page captions — still the live source
main.lua                 Solar2D entry at freeze (env.book="biscuit", httpServer=true)
```

## Frozen layer state (this matters — the three pages were NOT in the same configuration)

| page | `width × height` | `x, y` | `xScale` | `@2x` sibling | drawn size | effective |
|---|---|---|---|---|---|---|
| p1 | 960 × 640 | 960, 640 | 2 | present (1920×1280) | 480 × 300 | 2× |
| p2 | 1920 × 1200 | 960, 640 | 1 | absent | 480 × 300 | 2× |
| p3 | 1920 × 1200 | 960, 640 | 1 | absent | 480 × 300 | 2× |

All three drew the same 480 × 300 design units despite different props — which is why ten
permutations produced one symptom. Root cause is documented in the plan (§C): `layerProps` are
Photoshop pixels in a **4×** space (`setProps` multiplies by `scale`, clamped to 0.25), the page design
space is **480 × 320**, and `layerProps` must never carry `xScale`.

## Restore

```bash
cd /Users/ymmtny/workspace/kwik/biscuit-comes-home
mv archive/V1/Solar2D/App/biscuit Solar2D/App/biscuit
mv archive/V1/docs/evidence docs/evidence
mv archive/V1/STATUS.md archive/V1/PIPELINE.md .
```
`Solar2D/main.lua` at freeze is `archive/V1/main.lua`; the live one has since been re-pointed by the
V2 scaffold.

## Why it was frozen

The proof answered its question (consistency, pipeline, zero errors) and the remaining defect was traced
to geometry, not to the art. The rebuild replaces hand-written `layerProps` with generated PSD + Lua from
one YAML, and adds the cast-sheet stage so future LoRA sets are controlled rather than ad-hoc.
The V1 art is still valid and is reused as-is by V2 phase 0 (`fit: cover` into the new canvas sizes) —
**no re-render needed for p1–p3**.
