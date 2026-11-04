# HANDOFF — background art style + per-page settings

**Date:** 2026-11-03 (evening pass) · **Branch:** `feat/cropped-book`
**State:** all eight spreads are **layered** (cast-free plate + one sprite per character).
`Scripts/build_book.sh --check` is **green end to end** (steps 1–9, including overscan and the
video track).

Read this before touching `Scripts/fountain2pages.py`, `Scripts/render_pages.py` or `Scripts/book.fountain`.

---

## 1. What was wrong (the original two complaints)

Both traced to the *prompt*, not the renderer:

1. **"Not vivid enough."** The baked plates were grainy, flat and painterly. Measured: laplacian
   13.6, tonal std 40.4, versus 10.0 / 55.6 on the clean pages.
2. **"p1–p4 backgrounds are almost the same."** Every scene tagged `@farmhouse`, one environment
   entry, so every plate was the same cottage/garden re-rendered — and p6–p8 (kitchen, bedroom)
   were being handed an *exterior*.

Then a third one surfaced when the baked interiors were inspected: **p8 had two Ellies and two
biscuits**, p7 two biscuits, p5 a fourth small figure. A baked plate plus sprites duplicates the
cast, and the model invents extra copies of it freely.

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

Current plate metrics (all eight, after this pass) — the family is consistent:

| page | laplacian | saturation | tonal std |
|---|---|---|---|
| p1 | 14.67 | 88.8 | 52.4 |
| p2 | 16.51 | 84.1 | 52.0 |
| p3 | 16.89 | 85.3 | 52.5 |
| p4 | 15.71 | 92.5 | 47.9 |
| p5 | 13.57 | 83.3 | 52.1 |
| p6 | 20.35 | 86.1 | 41.8 |
| p7 | 20.84 | 93.1 | 42.0 |
| p8 | 14.90 | 104.5 | 43.2 |

## 3. The mechanism (how a page becomes layered)

- **Placement comes from `page.layers.yaml`** (`fountain2pages.placement_for(page)`): any layer
  whose name is a cast character and whose image is `_sprites/<name>.png` marks the page *layered*.
  The old `PLACEMENT` dict is only a bootstrap for pages with no YAML. Verified idempotent —
  add/remove a sprite layer and the page flips between `layered` and `baked` with no Python edit,
  and `fountain2pages.py` **rewrites the same YAML back** (it reads placement from it).
- **`## Plate Prompt`** is emitted for layered pages: `ART_DIRECTION` + `Setting` + *"Empty
  setting: no characters, no people, no animals, no figures anywhere in the frame"* + `FULL_BLEED` +
  `COLOUR` + `View:`. `render_pages.parse_model()` prefers it and sends **`subject_ids: []`** plus
  extra negatives (`people, person, characters, figures, crowd, child, animal`).
- **Nine environments** instead of one `@farmhouse`: `meadow`, `porch`, `doorstep`, `chalk_path`,
  `kitchen_sink`, `kitchen_table`, `bedroom_night`, `dusk_path` (+ `farmhouse` retained).
  `subject_id` / `trigger` are **optional** for environments (they have no LoRA).
- **Every page marker carries `| plate: <camera/framing>`** — this is what makes two pages in the
  same location differ. Keep it when adding pages.
- **Sprite boxes are derived, not guessed.** `/tmp/place.py` (throwaway) converts *(character,
  content-centre X, feet Y, content height)* into the YAML box, using the measured content
  fractions of the keyed sprites (ellie feet at 0.947 of box height, etc.). Layer sizes must be
  **even** — `create_layered_psd.py --check` rejects odd ones (bilinear).
- **A page names one still per character, and that choice sticks.** Poses and motion belong to
  the video tracks (`biscuit-video*`); a book page is always a still. The book currently uses one
  static PNG per character (`_sprites/<name>.png`, the only static character art in the repo) on
  every page, and `placement_for()` now carries the layer's **image path** through instead of
  assuming it, so pointing a page at a different still under `_sprites/` survives
  `fountain2pages.py`:

  ```yaml
  - name: ellie                              # must stay the character name
    image: Photoshop/biscuit/_sprites/ellie/standing.png   # any still under _sprites/
    x: 975   y: 708   width: 540   height: 720   fit: contain
    transparent_color: auto   transparent_tolerance: 40
  ```

  (Before this the generator rewrote every sprite path back to `_sprites/<name>.png` and silently
  undid the swap.) The model records the resolved file per page under `## Characters → Sprite:`.

| page | stills used |
|---|---|
| p1 | ellie |
| p2 | ellie, biscuit |
| p3 | dad, ellie, biscuit |
| p4 | ellie, biscuit |
| p5 | dad, biscuit, ellie |
| p6 | ellie, biscuit, dad |
| p7 | dad, ellie, biscuit |
| p8 | ellie, biscuit |
| cover | baked group (no stills) |
| back | none |

## 4. Current art state

| page | setting | plate | composite |
|---|---|---|---|
| cover | meadow | baked (cast in the art, deliberate) | built |
| p1 | meadow | layered, cast-free | built |
| p2 | porch from the garden, flowers/fence in the near foreground | layered, cast-free | built |
| p3 | porch head-on, **door now open** onto a dark hall | layered, cast-free | built |
| p4 | chalk_path | layered, cast-free | built |
| p5 | doorstep (ground level) | layered, cast-free | built |
| p6 | scullery, sink centred, floor in the bottom third | layered, cast-free | built |
| p7 | kitchen table, floor in the bottom third, stove right | layered, cast-free | built |
| p8 | bedroom night, empty | layered, cast-free | built |
| back | dusk_path | baked, no characters by design | built |

Contact sheet: `docs/evidence/pages-contact-sheet.jpg` (regenerated by the same recipe as
`docs/evidence/final_<page>.png`). Per-page page proofs: `docs/evidence/final_p*.png` and
`frame_p*.png`.

## 5. Composition constraints worth knowing before you re-stage

- **The caption scrim owns the bottom 280 px** of the 1920×1280 canvas (transparent at y=1000,
  fully opaque by y≈1078). Feet must therefore land at **y ≤ ~1030** or they vanish under it.
  That single number drives every placement.
- **Sprite layers draw over the plate**, so a character "behind" a table is drawn in front of it.
  Interior plates need the floor in the bottom third and the furniture out of the walking line;
  that is why p6 and p7 were re-rendered rather than re-staged.
- **The sprites are standing poses with a pale pencil shadow pad.** They cannot sit, kneel or
  sleep. p5's "Dad kneels", p7's "asleep under the table" and p8's "curled asleep" are staged as
  standing neighbours on the same ground line. Re-rendering sprites in other poses is the fix, not
  moving boxes.
- **A page's `View:` line beats the environment description.** p3's door only opened once the door
  was named in the *View*, not in the `porch` environment text.
- **Environment names leak into the plate.** `bedroom_night` was called *"Ellie's Bedroom"* and the
  empty-setting render drew a girl; renaming it *Farmhouse Bedroom at Night* removed her. Name
  settings after places, never after characters.
- **Interiors need a ceiling clause**, or the model paints sky above the wall (p6/p7 did on the
  first attempt) and sometimes a rounded postcard frame (p7). Both are now spelled out in the
  environment text and the `View`.

## 6. Commands that work

```bash
# regenerate models + YAML from the fountain, then check
.venv/bin/python Scripts/fountain2pages.py
.venv/bin/python Scripts/fountain2pages.py --check

# render plates (cast-free for layered pages, automatically)
.venv/bin/python Scripts/render_pages.py p2 p3 p5 p6 p7 p8 --force

# inspect what a page will actually send
.venv/bin/python -c "import sys;sys.path.insert(0,'Scripts');import render_pages as r;print(r.parse_model('p4'))"

# assemble after art changes
.venv/bin/python Scripts/upscale_plates.py p4
.venv/bin/python Scripts/create_layered_psd.py Photoshop/biscuit/p4/page.layers.yaml
.venv/bin/python Scripts/layers2lua.py p4

# the whole gate
Scripts/build_book.sh --check
```

Renders go through the local Guaardvark backend (`http://127.0.0.1:5055`), ~85 s/page. Batch
metadata and originals land in
`~/GitHub/guaardvark/data/uploads/Images/ImageBatch_<stamp>/images/` — useful for recovering an
earlier plate (`git show HEAD:Photoshop/biscuit/<page>/art/bg.png` also works).

## 7. Fixed in this pass beyond the art

- **`Scripts/video_stories.py` crashed** with `KeyError: 'subject_id'` the moment the fountain was
  the source again: it assumed every cast tag has a LoRA id, which stopped being true when
  environments lost theirs. Now filters on `CAST.get(t, {}).get("subject_id")` — the same guard
  `render_pages.parse_model()` uses for the ids it sends.
- **overscan_check.py on p5–p8** ("bleed column(s) are not the source column") was stale
  `bg-large.png` left over from the baked era, not a real reflection. Regenerating the large source
  after the re-render fixes it; the check is green for all ten pages.

## 8. Not done / open

- **The sprite set is one still per character, and that is the decision, not a gap.** Anything
  the prose asks a body to do (kneel, sleep, run, crouch) is currently faked by placement, because
  the book stages one standing still per character. Poses and motion are developed in the video
  tracks; if the book ever wants a real pose it is a new still under `_sprites/` plus a one-line
  image path on the pages that use it — no Python edit (see §3).
- **The p4 gate renders closed** though the brief says open; p4's `View:` does name it, the model
  ignored it. Same class of problem as p3's door — worth one retry with the gate described in the
  environment text instead.
- **The cover is still baked** with the cast in the art (deliberate: it is the one spread that
  wants a painted group). If the book goes fully layered, the cover needs a plate plus the two
  sprites.
- **Nothing committed yet** in this pass — `git status` is ~87 entries (76 modified, 11 new
  `components/p5..p8/layers/*.lua`). The `components/` Lua for p5–p8 is new and must be added.
- **The template repo** (`~/GitHub/kwik5-project-template`) has a parallel port of this pipeline
  with a `book.yaml` config seam; the `placement_from_yaml` idea here is the same mechanism and
  should be reconciled there once this reference repo settles.
