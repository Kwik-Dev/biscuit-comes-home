# HANDOFF — background art style + per-page settings

**Date:** 2026-11-03 · **Branch:** `feat/cropped-book` · **Pane of record:** `w8:p8`
**State:** work in progress, everything uncommitted. `fountain2pages.py --check` is currently **green**.

Read this before touching `Scripts/fountain2pages.py`, `Scripts/render_pages.py` or `Scripts/book.fountain`.

---

## 1. What was wrong

Two separate complaints, both traced to the same place — the *prompt*, not the renderer:

1. **"Not vivid enough."** The baked plates were grainy, flat and painterly. Measured: laplacian
   13.6, tonal std 40.4, versus 10.0 / 55.6 on the clean pages.
2. **"p1–p4 backgrounds are almost the same."** Every scene tagged `@farmhouse`, one environment
   entry, so every plate was the same cottage/garden re-rendered — and p6–p8 (kitchen, bedroom)
   were being handed an *exterior*.

## 2. What was measured (do not re-litigate these)

Experiments on p4, same model/style/size (`zimage-turbo` / `artistic` / 1536×1024 / guidance 0):

| variant | laplacian | saturation | tonal std |
|---|---|---|---|
| p3 raw — cast-free prompt | 10.03 | 71.6 | 55.6 |
| p4 raw — cast described, `subject_ids=[15,16]` | 13.62 | 93.2 | 40.4 |
| F — p4 prompt, `subject_ids=[]` | 13.62 | 93.2 | 40.4 |
| G — p4 prompt + "flat illustrated, no brush texture" + negatives | 13.46 | 91.1 | 40.5 |

Conclusions:

- **The cast LoRA ids are inert.** F was **byte-identical** (`md5 e3bb984b…`) to the render with
  ids. Characters come from the prompt text only. Do not "fix" style by dropping `subject_ids`.
- **Style instructions are ignored** while figures are in the prompt (G moved texture by 0.16).
- **The style flips on figures-vs-no-figures.** The only clean plates are the cast-free ones
  (`Empty setting: no characters, no people, no animals, no figures`).
- **Renders are deterministic.** Same prompt → byte-identical image. Two pages sharing a setting
  without a per-page `View:` line come back as the same picture (p2/p3 did exactly this).
- **The Oct 26 plate's render settings were identical to today's**: batch
  `ImageBatch_10-26-2026_053924_060`, `zimage-turbo` / `artistic` / 1536×1024 / auto_enhance off /
  guidance 0.0, and its `display_name` was the `Hand-painted…` art-direction clause. Style was
  never the variable.

## 3. What was changed (all uncommitted)

### `Scripts/paths.py`, `Scripts/fountain2pages.py`

- **Placement now comes from `page.layers.yaml`** (`placement_for(page)`): any layer whose name is a
  cast character and whose image is `_sprites/<name>.png` marks the page *layered*. The old
  `PLACEMENT` dict is only a bootstrap for pages with no YAML. Verified idempotent — add/remove a
  sprite layer and the page flips between `layered` and `baked` with no Python edit.
- **`## Plate Prompt`** emitted for layered pages: `ART_DIRECTION` + `Setting` + *"Empty setting: no
  characters, no people, no animals, no figures anywhere in the frame"* + `FULL_BLEED` + `COLOUR` +
  `View:`.
- **`FULL_BLEED`** ("runs to every edge — no border, no margin, no frame, no vignette") and
  **`COLOUR`** ("rich, well-saturated gouache… not washed out, not pastel") are shared by the baked
  and plate prompts.
- **Nine environments** instead of one `@farmhouse`: `meadow`, `porch`, `doorstep`, `chalk_path`,
  `kitchen_sink`, `kitchen_table`, `bedroom_night`, `dusk_path` (+ `farmhouse` retained).
- `subject_id` / `trigger` are now **optional** for environments (they have no LoRA) — this is what
  used to crash the generator with `KeyError: 'subject_id'`.

### `Scripts/render_pages.py`

- `parse_model()` prefers `## Plate Prompt` when present, and then sends **`subject_ids: []`** plus
  extra negatives (`people, person, characters, figures, crowd, child, animal`).
- Regex for the plate block tolerates the HTML comment: `## Plate Prompt\n+\s*(?:<!--.*?-->\n+)?` +
  fenced text. (First attempt required a blank line after the comment and silently fell through to
  the full prompt — check this if plate prompts ever stop taking effect.)

### `Scripts/book.fountain`

- Every page retagged to its own setting; p5–p8 got an explicit `Setting: @<tag>.` line because
  their prose never named one.
- Every page marker gained `| plate: <camera/framing>` — **this is what makes two pages in the same
  location differ.** Keep it when adding pages.
- Carries the earlier vividness clauses in the action lines (pre-existing edit, not this task).

## 4. Current art state

| page | setting | plate | composite state |
|---|---|---|---|
| p1 | meadow | re-rendered 19:09, cast-free | PSD/Lua **stale** |
| p2 | porch | 19:11, cast-free | PSD/Lua **stale** |
| p3 | porch (door head-on) | 19:12, cast-free | PSD/Lua **stale** |
| p4 | chalk_path | 19:13, cast-free | PSD/Lua built at 18:54 for the *previous* plate — **stale** |
| p5 | doorstep | 18:03, baked (painterly) | — |
| p6 | scullery | 18:04, baked | — |
| p7 | kitchen | 18:06, baked | — |
| p8 | bedroom | 18:07, baked | — |
| cover/back | meadow / dusk_path | unchanged | — |

p1–p4 plates are md5-distinct and share the flat illustrative style. Comparison sheets:
`/tmp/vidbook/p1-p4-backgrounds.jpg`, `/tmp/vidbook/p4-layered-vs-baked.jpg`,
`/tmp/vidbook/p3-oct26-vs-platefix.jpg` (these live in `/tmp` — copy out if they matter).

## 5. Open decisions / next steps

1. **Placements for p4 are still provisional guesses**: `ellie 1300,700,480×900` and
   `biscuit 640,960,420×420`. In the composite Ellie reads too large and hovers (her sprite has a
   baked grey shadow pad that lands mid-meadow). Decide real boxes, then rebuild.
2. **Rebuild p1–p4 composites**: `upscale_plates.py p1 p2 p3 p4` →
   `create_layered_psd.py Photoshop/biscuit/<page>/page.layers.yaml` → `layers2lua.py p1 p2 p3 p4`.
   Only p1–p3 have placements in their YAML today; p2/p3 need theirs written (p3's old values were
   `dad 700,700,520×940`, `ellie 1120,800,420×860`, `biscuit 1440,1000,360×360`).
3. **p5–p8 are still baked**, so they keep the painterly style. For book-wide consistency they must
   become layered (add `_sprites` layers to their `page.layers.yaml` — no Python edit needed) and
   their plates re-rendered cast-free.
4. **p2 vs p3 are the closest pair** (both the porch). Suggest widening p2 to a garden-side view with
   flowers/fence in the foreground.
5. **p3's door renders closed** though the story has Dad in the open doorway. Reword its `plate:`
   to "the front door standing wide open onto a dark hallway" and re-render just p3.
6. **`overscan_check.py --all` fails on p5–p8** ("bleed column(s) are not the source column"). That
   is pre-existing to this work — their `bg-large.png` came from `upscale_plates.py` rather than a
   plain crop. It will bite on the next full build.

## 6. Commands that work

```bash
# regenerate models + YAML from the fountain, then check
.venv/bin/python Scripts/fountain2pages.py
.venv/bin/python Scripts/fountain2pages.py --check

# render plates (cast-free for layered pages, automatically)
.venv/bin/python Scripts/render_pages.py p1 p2 p3 p4 --force

# inspect what a page will actually send
.venv/bin/python -c "import sys;sys.path.insert(0,'Scripts');import render_pages as r;print(r.parse_model('p4'))"

# assemble after art changes
.venv/bin/python Scripts/upscale_plates.py p4
.venv/bin/python Scripts/create_layered_psd.py Photoshop/biscuit/p4/page.layers.yaml
.venv/bin/python Scripts/layers2lua.py p4
```

Renders go through the local Guaardvark backend (`http://127.0.0.1:5055`). Batch metadata and
originals land in `~/GitHub/guaardvark/data/uploads/Images/ImageBatch_<stamp>/images/` — useful for
recovering an earlier plate (`git show HEAD:Photoshop/biscuit/<page>/art/bg.png` also works).

## 7. Not done / not verified

- Nothing committed anywhere. `git status` is ~42 entries.
- No full `build_book.sh --check` run since the art changes; `layers2lua --check p1..p4` was green
  before the last re-render and is stale now.
- The template repo (`~/GitHub/kwik5-project-template`) has a parallel port of this pipeline with a
  `book.yaml` config seam; the `placement_from_yaml` idea here is the same mechanism and should be
  reconciled there once this reference repo settles.
