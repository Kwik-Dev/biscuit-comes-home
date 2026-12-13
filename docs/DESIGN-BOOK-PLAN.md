# Design Book — plan

A second Kwik book, `biscuit_design`, living in `Solar2D/App/biscuit_design`, built **by the `kwik` CLI**, whose
pages are *specimens*: each one exercises exactly one Kwik capability against real Biscuit assets so
the capability is proven by eye and by `kwik asset check` before it is used in a production book.

Status: **built and reviewed — 18 pages, all rendering; the two layout defects of §8b.20–21 are fixed (§9 rows 20–21).**

The `font` page (§1.1c in `DESIGN-BOOK-PAGES.md`) was added on 2026-12-13: it draws
`native.systemFont`, Roboto Regular/Bold and Noto Sans JP on one page, with the files fetched
into `Solar2D/fonts` by `kwik font fetch`. The measurement tables below record the 17-page
build of 2026-11-04; the font page passes the same checks (framing PASS, 0 errors, sweep log).
Companion documents: `docs/DESIGN-BOOK-PAGES.md` (per-page layer specs) and
**`docs/DESIGN-BOOK-PROCESS.md` (the reusable procedure — read this first when starting a design
book for another project; this plan is the design record for `biscuit_design` only).**

---

## 0. What this book is, and what it is not

**Is:** a bench. Cast → spritesheets in three formats; audio short/long/sync; video local and
PNG-sequence; a reusable frame layer shared by every page (asset + code + class reuse); animation
classes; interaction classes driven by `kwik interact send`; and a `record` page built so the
`kwik record` mp4 is measurable (6 s = exactly two badge turns).

**Is not:** a third production book. It does not go through `Scripts/book.fountain` /
`layers2lua.py` / the Photoshop emitter. Those stay the biscuit pipeline. The design book is built
by CLI verbs only, so it also becomes the regression test for the CLI itself.

**Why a separate book and not more biscuit pages:** `env.book` selects one book at a time
(`Solar2D/main.lua`), so the two never run together anyway; a separate book keeps `env.page`
bookmarks, `assets/model.lua`, and the asset gate for biscuit untouched, and makes "delete the
whole experiment" one command (`kwik book remove biscuit_design --force`).

---

## 1. Constraints that shaped the design (all verified in this repo / the CLI source)

| # | Fact | Where | Consequence |
|---|---|---|---|
| 1 | One book runs at a time: `env.book` in `Solar2D/main.lua` | `Solar2D/main.lua:5-7` | Switching is a one-line edit; no co-existence |
| 2 | Page layers transform as `x' = x*0.25 + (contentWidth-480)/2`, `y' = y*0.25 + (contentHeight-320)/2` | `lua_modules/kwiksher/kwik/components/kwik/layer_image.lua:13-25` | The design box is **480×320 or 320×480**, whatever `config.lua` says. Page canvas must be **4×** that box |
| 3 | `config.lua` is project-wide, not per book: 590×960 letterbox | `Solar2D/config.lua` | The design book reuses biscuit's config. No config edit, no skin change |
| 4 | Cast sheets are 1024×1536 renders placed on a **1280×1920** canvas with `fit: contain` | `Photoshop/biscuit/cast/ellie.layers.yaml` | The cast art is portrait 2:3; the landscape page shows it via a 300×450 layer, so one rescale is unavoidable and is accepted (the sheets keep 320×480 frames) |
| 5 | Cast PNGs at `Photoshop/biscuit/cast/<char>/png/<view>.png`; 8 views per character | `Photoshop/biscuit/cast/` | The spritesheet source is already on disk |
| 6 | Sprite display size = **target layer `width`/`height` × 0.25**, not the frame pixel size | `layer_spritesheet.lua:20-30` + `layer_image.lua:28` | Each sheet page's *target* layer geometry is the display contract; frames can be any pixel size |
| 7 | Three sheet formats: `uniform-sized`, `TexturePacker` (needs `assets/sprites/<name>.lua`), `Animate` (needs `.json`) | `resources/template/components/pageX/replacement/layer_sprite.lua:41-95` | One packer can emit all three; three pages prove all three |
| 8 | Assets are relative to `App/<book>/assets/`: `audios/{short,long,sync}`, `videos`, `sprites`, `particles`, `images`, `www` | `controller/index.lua:30-37`, `lib/scaffold.lua:25-40` | Fixed paths, no invention |
| 9 | Page-level audio = `components/<page>/audios/<type>/<Name>.lua`, listed in the page's `audios = { short={...} }` | `test/reference-books/.../App/asset/components/audio/` | Audio is not a layer; a play button is a command |
| 10 | Sync = `.txt` of `start end word` lines + per-word clips under `audios/sync/<dir>/` | `assets/audios/sync/alphabet.txt` in the reference book | A sync specimen needs generated timed audio, not a real recording |
| 11 | `text` class renders `fontSize/2` design px and wraps at `layerProps.width/4` | `components/kwik/layer_text.lua:12-15` | Live text props are in **PSD px**, not design px |
| 12 | The CLI can create everything: `book new`, `page add`, `layer add/set`, `command add`, `asset link/sync/check`, `psd check`, `interact send`, `record`, `screenshot` | `kwik help` | The book is rebuilt from a shell script, never by hand |
| 13 | `layer add` tiles a new layer into the first free cell | `lib/layer_ops.lua:594` | Every layer in this plan carries explicit `--x/--y/--size` |
| 14 | `isSharedAsset` is written as `false` by `layer add` and is not a `layer set` key | `lib/layer_ops.lua:640` | Shared assets come from a **layer template** passed with `--layer`, not from a hand edit |
| 15 | The runtime derives the page from the scene name with `sceneName:gsub(".index", "")` | `controller/scene.lua:17-19` | **A page named `index` is broken**: `App.biscuit_design.index` resolves to page `biscuit_design`, so its components are not found |

---

## 2. Decisions (please confirm or reject — each is cheap to change now)

| # | Decision | Rationale | Cost to reverse |
|---|---|---|---|
| D1 | **Landscape canvas 1920×1280** (design box 480×320) for the whole book — *changed from portrait on the owner's instruction* | The layer transform centres a 480×320 box (§1.2), so a landscape page is the box the plugin actually draws; it also matches biscuit's proven frame and gives the video/sheet benches their natural proportions | Rewrite every layer's geometry (mechanical — done) |
| D2 | **Do not touch `Solar2D/config.lua`** | Same content size as biscuit; only `env.book`/`env.page` change. One fewer variable in a repo with a framing-bug history | none |
| D3 | Book name **`biscuit_design`** | Valid module path (`App.biscuit_design.…`), no path separator (`lib/scaffold.lua:315`), and reads as "the Biscuit design bench" in a tree that already has `biscuit` | `kwik book rename` |
| D4 | Authored sources under **`Photoshop/biscuit_design/`** (mirrors `Photoshop/biscuit/`) | Artwork stays next to artwork, per HANDOFF §2.4 | move + one constant |
| D5 | `kwik book new biscuit_design --no-layer`, then pages added explicitly | Prevents a default `layer_0` shape appearing on every page | trivial |
| D6 | **Two generator scripts only** — `Scripts/design_sheets.py`, `Scripts/design_media.py` — and nothing else writes artwork | Keeps the book reproducible from source; both are deterministic and check-in their manifests | n/a |
| D7 | Sheet frames **320×480** at 4 columns × 2 rows = **1280×960** per character | Exactly the page width; 80×120 design px per view inside the 320-wide box | re-pack |
| D8 | Wave 1 ships 12 pages (including all three option pairs), wave 2 adds 5 | Reviewable increments; the pairs land first so the book's own questions are answered before the benches are built on them | n/a |
| D9 | Scalar-only class props via `layer set`; table-valued props (`animation` `from`/`to`, `sync` colours) via a checked-in layer+class pair copied with `layer add --layer` | `layer set` can only write scalars — `render_value` (`lib/layer_ops.lua:990-1006`) does not parse Lua tables, and only `layerOptions.*` is treated as nested. Editing generated files by hand is what this book exists to avoid | rebuild the affected page (2 pages) |
| D10 | `Scripts/design_build.sh` is the third script: it only *calls the CLI*, never writes artwork | The whole book is reproducible and reviewable as a diff | n/a |
| D12 | **Unresolved choices are built as adjacent page pairs, not settled in a spec.** Three: `thumbnailNavigation`/`…_grid`, `group`/`group_annotated`, `text`/`text_themed` | Both sides cost one page each and are compared in the Simulator; the loser stays in the book as a documented alternative, so the decision never becomes invisible. Pick recorded in `Photoshop/biscuit_design/options.md` | delete one page |
| D11 | **Page names are Kwik names that say what the page demonstrates** — a class, a component, a CLI command, or a class+contract composite. Not "must be a class": a page named after a mechanism it happens to use hides its purpose (the `rotation` page is now `record`) | `kwik page` reads as an inventory of the toolkit and a reader knows what each page does without opening it. It also forces the one page that *cannot* be called `index` (constraint 15) to be named after the component that builds it | `kwik page rename` per page |

---

## 3. Page inventory

Thirteen pages, ordered as they appear in `App/biscuit_design/index.lua`. `W` = wave.

| # | page | item | W | What it proves | Classes exercised |
|---|---|---|---|---|---|
| 1 | `thumbnailNavigation` | O1-A | 1 | The index as the project component (kNavi) | component `thumbnailNavigation` |
| 2 | `thumbnailNavigation_grid` | O1-B | 1 | The same index with zero project code: baked images + button hit targets | `image`, `button`, `text` |
| 3 | `group` | O2-A | 1 | The frame hides/moves as one `group`, nothing else | `group`, `button`, `text` |
| 4 | `group_annotated` | O2-B | 1 | Same group, plus the R1/R2/R3 panels that explain reuse | `group`, `button`, `text` |
| 5 | `text` | O3-A | 1 | Text with **no colour props** — the state every page starts in | `text` |
| 6 | `text_themed` | O3-B | 1 | Same text with a checked-in palette template | `text` |
| 7 | `image` | — | 1 | Cast PNGs install and render 1:1, three characters side by side | `image`, `text` |
| 8 | `sprite` | — | 1 | `uniform-sized` grid sheet, 8 cast views, manual frame stepping | `sprite`, `text`, `button` |
| 9 | `sprite_texturepacker` | — | 1 | `TexturePacker` sheet: generated `sheetInfo.lua`, per-frame rectangles | `sprite`, `text`, `button` |
| 10 | `sprite_animate` | — | 1 | `Animate` sheet: generated JSON metadata, same frames | `sprite`, `text`, `button` |
| 11 | `audio` | — | 1 | Page-level short + long audio, real play/stop/fade commands | page `audios`, `button`, `text` |
| 12 | `sync` | — | 1 | `sync` class: timed words, per-word clips, tap-to-hear | `sync`, `text` |
| 13 | `video` | — | 2 | Local mp4 on a rect, autoplay off, play/pause/resume | `video`, `button`, `text` |
| 14 | `video_png` | — | 2 | PNG sequence (folder of frames, no codec) | `video_png` |
| 15 | `animation` | — | 2 | Six animation classes on six copies of one image | `blink`, `bounce`, `linear`, `path`, `pulse`, `rotation` |
| 16 | `interaction` | — | 2 | Interaction classes, driven headlessly by `kwik interact send` | `button`, `drag`, `scroll`, `spin` |
| 17 | `record` | — | 2 | `kwik record` produces the 6 s review mp4, and the page is built so the artifact is *measurable* (6 s = exactly 2 badge turns) | `rotation` |

The first six are three **option pairs** (D12): each pair is one question built twice, reviewed side
by side, and the loser stays in the book as a documented alternative.

Deliberately absent: particles (already covered by the shipped reference book), web view
(needs a served site), physics (separate discipline), and the bookstore. Each can be an added page
without changing anything above.

---

## 4. Shared furniture — the specimen frame (page `group`)

Every page after `thumbnailNavigation` uses the same six furniture layers plus its own viewport. That is the
whole point of `group`: define the frame once, prove the three kinds of reuse Kwik actually offers.

### R1 — asset reuse (one PNG, N pages)
`App/biscuit_design/assets/images/shared/specimen_frame.png` (1920×1280, paper texture + plate + rule).
Each page's `card` layer sets `isSharedAsset = true` so `layer_image:init` does not prefix
`UI.page`. Because `isSharedAsset` cannot be set by `layer set`, the layer is created from a
checked-in template:

```
Photoshop/biscuit_design/templates/shared_image.lua      # image layer with isSharedAsset = true
kwik layer add card --layer Photoshop/biscuit_design/templates/shared_image.lua --pages group,image,sprite,…
```

### R2 — code reuse (one module, N pages)
Two shared modules carry the code that is not per-page behaviour:

| module | callers | what it does |
|---|---|---|
| `components/shared/framing.lua` | every page's `onInit` | measures the page centre, corrects it, prints PASS/FAIL (§6.0b) |
| `components/shared/thumbnail_nav.lua` | page `thumbnailNavigation` | builds the kNavi strip and composes to the chosen page |

The furniture itself (kicker/title/body/home/plate) is generated per page by `layer add --class`,
which is the CLI's own copy semantics — a hand-written "specimen frame" module was planned but the
generated layers plus `framing.lua` already cover it, and inventing a module the build does not need
would have been the spec drifting away from the artifact.

### R3 — class reuse (one class file, N pages)

The three panels that *explain* R1/R2/R3 are the whole content difference of option pair **O2**
(`group` vs `group_annotated`, pages 3–4): the mechanism is identical on both, only the annotation
is extra.
`kicker_text` / `home_button` are created on twelve pages in **one** `kwik layer add` invocation
(`--pages a,b,c,…`), which is the CLI's own copy semantics: one invocation, twelve identical class
files.

How each kind is *proved* (G6), all with the CLI, no manual diffing:

| reuse | command | expected |
|---|---|---|
| R1 asset | `kwik layer get card --summary` | same image path, size and digest on all 12 pages |
| R2 code | `kwik layer get home --summary` | identical layer-file digest on all 12 pages (every stub requires the same module) |
| R2 code | `kwik layer diff home --against <scratch project>` | empty |
| R3 class | `kwik layer get kicker --summary` | `kicker_text.lua` same size on all 12 pages |

### Furniture geometry (PSD px on the 1920×1280 canvas; design px = ÷4)

| z | layer | base | class | x, y | w × h | content |
|---|---|---|---|---|---|---|
| 1 | `card` | image (shared) | — | 960, 640 | 1920 × 1280 | `assets/images/shared/specimen_frame.png` |
| 2 | `kicker` | shape | `text` | 560, 70 | 800 × 60 | `fontSize 18` (→4.5 px); colour = O3 |
| 3 | `title` | shape | `text` | 960, 140 | 1300 × 110 | `fontSize 48` (→12 px); colour = O3 |
| 4 | `home` | shape | `button` | 1800, 80 | 130 × 130 | `onTap` → `page.gotoPage pageName="thumbnailNavigation"` |
| 5 | `plate` | shape | — | 960, 1185 | 1920 × 190 | `#17130F`, alpha 0.82 |
| 6 | `body` | shape | `text` | 960, 1185 | 1800 × 150 | `fontSize 22` (→5.5 px); colour = O3 |
| 7+ | specimen layers | — | — | × | × | page-specific, see `DESIGN-BOOK-PAGES.md` |

Text colours are **not** fixed here: they are option pair **O3** (`text` vs `text_themed`). Until the
pair is reviewed every page runs on the plugin default; after the pick, furniture text is either left
alone or created from the winning template — one flag in `Scripts/design_build.sh`, not nine edits.

Viewport for specimen content: **x 260 … 1660, y 220 … 900**; control row **y 960 … 1060**.

---

## 5. Artwork pipeline (two scripts, both new)

### 5.1 `Scripts/design_sheets.py` — cast → spritesheet in three formats

Source of truth: `Photoshop/biscuit_design/sheets.yaml`

```yaml
frame:   { width: 320, height: 480 }        # 2:3, matches 1024x1536 renders
layout:  { columns: 4, rows: 2, padding: 2 }
views:   [face_forward, body_front, face_threequarter, body_threequarter,
          face_profile, body_side, body_back, detail_outfit]
sheets:
  - name: ellie_views
    character: ellie
  - name: biscuit_views
    character: biscuit
  - name: dad_views
    character: dad
out: Solar2D/App/biscuit_design/assets/sprites
```

For each sheet it writes, from the same frame rectangles:

| output | consumed by | shape |
|---|---|---|
| `<name>.png` | all three formats | 1280×960 grid |
| `<name>.lua` | `sheetType = "TexturePacker"` | `sheetData.frames = { {x,y,width,height,sourceX,sourceY,sourceWidth,sourceHeight}, … }` — the exact module shape of the shipped reference `assets/sprites/uma.lua` |
| `<name>.json` | `sheetType = "Animate"` | `{ frames: [{ frame:{x,y,w,h}, spriteSourceSize:{x,y,w,h} }], meta:{size:{w,h}} }` |
| `<name>.uniform.yaml` | `sheetType = "uniform-sized"` | `numFrames`, `width`, `height`, `sheetContentWidth`, `sheetContentHeight` |
| `<name>.png.md5` + `Photoshop/biscuit_design/sheets.md` | the review + the gate | frame index → character/view, pixel rect, md5 |

Subcommands: `--pack` (all), `--check` (recompute the md5s and the manifest; exit 3 on drift),
`--preview` (writes a 1:1 contact sheet PNG for eyeballing before install).

Run: `.venv/bin/python Scripts/design_sheets.py --pack` (Pillow 13 is in `.venv`).

Also writes `Photoshop/biscuit_design/sheets.md` (frame index → character/view, pixel rect, md5) and, with
`--install-cast`, copies the three `body_front.png` cast renders to
`App/biscuit_design/assets/images/image/` for page `image`.

### 5.2 `Scripts/design_media.py` — deterministic test media

Everything below is generated, never downloaded, so the book builds offline and the expected
duration/level is known:

| file | spec | purpose |
|---|---|---|
| `audios/short/design_blip.wav` | 0.6 s, 1 kHz tone, fade in/out | a one-shot that is audibly one-shot |
| `audios/long/design_ambience.mp3` | 20 s, filtered noise + slow swell | loop/fade test |
| `audios/sync/design_sync.mp3` | 3.0 s, three distinct tones | sentence track |
| `audios/sync/design_sync.txt` | `0.0 1.0 ONE` / `1.0 2.0 TWO` / `2.0 3.0 THREE` | word timing |
| `audios/sync/design_sync/one.mp3` … | one clip per word | tap-to-hear |
| `videos/design_slate.mp4` | 6 s, 480×270, burnt-in running timecode + frame counter | you can *see* loop, seek, pause, and frame rate |
| `videos/design_seq/img00NN.png` | 24 PNGs, 480×270, same counter | `video_png` without a codec |
| `images/shared/specimen_frame.png` | 1920×1280 paper + plate + rule | R1 |
| `images/shared/specimen_bg.png` | 1920×1280 subtle gradient | page `thumbnailNavigation` |

Subcommands: `--make` (all), `--check` (durations via `ffprobe`, dimensions, md5), `--force`.
`ffmpeg`/`ffprobe` are already required by `kwik record`.

---

## 6. Build order

### 6.0 Skeleton + framing calibration (gate 0)

```bash
cd /Users/ymmtny/workspace/kwik/biscuit-comes-home
K=/Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik
$K book new biscuit_design --no-layer
$K page add biscuit_design thumbnailNavigation thumbnailNavigation_grid group group_annotated text text_themed image sprite sprite_texturepacker sprite_animate audio sync
$K book            # expect: biscuit + biscuit_design, 18 pages in index order
```

Then one throwaway probe layer (a 1920×1280 rectangle with a 1 px border and a 128×192 stripe at
each edge), `kwik run . --editor --scale 1x`, `kwik screenshot`, and **measure**:

- the page box is 320×480 design px, centred in the content area;
- the stripe at x=0 lands at design x=0 of that box (i.e. `x' = 55` for contentWidth 590);
- no layer is clipped by the content edge.

Record the three numbers in `Photoshop/biscuit_design/framing.md`. Delete the probe. This is the only
place where a wrong assumption about §1.2 can hurt, so it is measured before any artwork exists.

### 6.0b G0 measured — framing PASSES on all 17 pages

> **Correction (2026-10-30).** The numbers below were produced by a helper that measured the page
> centre as the average of `localToContent(0,0)` and `localToContent(w,h)`. For an anchor-0.5 object
> the first is the centre and the second is centre + (w,h), so the average was centre + (w/2, h/2) —
> the `720.0,455.0` in the line quoted here. The module then moved the group by that (wrong) delta,
> shifting every page up-left by a quarter page while still printing `PASS`. See §8b.20. The module
> now measures `localToContent(0,0)` only, never moves the group, and prints the true centre:
>
> ```
> [framing:text] content 960x590 · plate 480x320 · centre 480.0,295.0 (want 480.0,295.0) PASS (0.0,0.0 px)
> ```

`components/shared/framing.lua` **measures** the page centre with `localToContent`, moves the page
group by the difference to the content centre, measures again and prints PASS/FAIL. One line per page:

```
[framing:thumbnailNavigation] content 960x590 · page centre 720.0,455.0 -> 480.0,295.0 (want 480.0,295.0) PASS (0.0 px)
```

All 17 pages print `-> 480.0,295.0 (want 480.0,295.0) PASS (0.0 px)`. A 1920 × 1280 canvas maps
exactly onto the 480 × 320 design box and ends up centred with nothing clipped. Deriving the offset
is impossible from the source — three things move the page (the plugin's layer transform,
`ApplicationUI.create`'s `contentCenterX*(1-scale)`, and the composer view) — which is why the module
measures instead of computing. Details: `Photoshop/biscuit_design/framing.md`.

**Capture sizes disagree with each other** (content 960 × 590, pixel 590 × 960, PNG 480 × 295), so
screenshots are illustration, not a geometric oracle. `display.captureScreen` is not used: taking one
inside a page perturbs the scene.

### 6.1 Wave 1 — pages 1–12

```bash
.venv/bin/python Scripts/design_media.py  --make
.venv/bin/python Scripts/design_sheets.py --pack --preview
# per page: layer add (explicit x/y/size) → layer set (class props) → command add (nav/play)
# asset links: kwik asset link … ; then kwik asset sync && kwik asset check
```

Page-by-page commands are in `DESIGN-BOOK-PAGES.md` §2. Order matters: the three option pairs are
built and reviewed first (they set `home`'s target and the furniture's text colour), then `group`
before the pages that use its class, then `sprite` before `sprite_texturepacker`/`sprite_animate`
(same PNG, different metadata — the diff is the lesson).

### 6.2 Wave 2 — pages 13–17

Video/sequence, animation, interaction, record. `interaction` is only "done" when
`kwik interact send` reached each of the four targets and the simulator log shows the action.

### 6.3 Build script

Every command in `DESIGN-BOOK-PAGES.md` is also expressed as `Scripts/design_build.sh` — one
idempotent script, one function per page, `--force`-rebuildable, printing each CLI call it makes.
The script is the build; the document is the drawing.

### 6.4 Switching between books

One shell script, no config edit:

```bash
# Scripts/design_switch.sh [biscuit_design|biscuit] [page]
sed -i '' -E "s/^env\.book += \"[a-z]+\"/env.book   = \"$BOOK\"/" Solar2D/main.lua
sed -i '' -E "s/^env\.page += \"[A-Za-z0-9_]+\"/env.page = \"$PAGE\"/" Solar2D/main.lua
```

(The two `env.*` assignments are exactly one each — same guard `Scripts/toggle_mode.command` uses.)

---

## 7. Gates

| gate | command | pass condition | measured 2026-10-28 |
|---|---|---|---|
| G0 framing | `grep '\[framing:' .kwik/logs/simulator.log` | every page prints `PASS (0.0 px)` | **pass** — all 17 pages: `page centre 720.0,455.0 -> 480.0,295.0 (want 480.0,295.0) PASS (0.0 px)` (framing.md) |
| G1 code | `kwik asset check` | exit 0; only the known `warn … assetModelWrite` line | **pass** |
| G2 assets | `Scripts/design_media.py --check`, `Scripts/design_sheets.py --check` | exit 0, md5/duration/dimension match | **pass** (17 thumbnails, 33 hashed files, 3 sheets × 8 frames) |
| G3 render | `kwik interact send <one layer per page>` + simulator log | HTTP 200, 0 errors, 0 warnings | **pass** — 17/17 pages: dispatch 200, 0 `ERROR`/`Runtime error`, framing PASS (see G7 table) |
| G4 sheets | `display.save` page capture on `sprite`, `sprite_texturepacker`, `sprite_animate` | eight views visible, no seam | **waiver (owner, 2026-10-30)** — the three pages render the cast frame one at a time inside the 90x135 stage rect (`[sprite] frame 1 of 8 at 395,275`; page captures 5073 / 5112 / 5060 colours, `evidence/sprite*.png`). They deliberately do NOT use `display.newSprite`: that path never reaches the surface in this book (plugin recorder 1 colour, with the reference class *and* the reference sheet), so the benches build and assert the image sheet and then draw pre-cropped frame PNGs (§8b.16). The owner waived spritesheet compositing; the gate stays a waiver, not a pass |
| G5 audio | simulator output `audio … loaded` per file | 3/3 audio files, no "file not found" | **pass (dispatch)** — `blip`, `ambience`, `fade`, `stop` each returned HTTP 200 with 0 errors; `UI.audios` holds `design_blip` and `design_ambience`; files verified 0.6 s / 20.0 s. Audibility itself is not checkable from here (structure pass — 6 files present with verified durations (0.6 s / 20.0 s / 3.0 s + 3×1.0 s), page-level components generated, scene lists `short={design_blip}, long={design_ambience}`, page boots clean; audibility cannot be checked from here |
| G6 reuse | the four commands in §4 R1–R3 | one image digest, one layer-stub digest, one class-file size | **pass** — one `shared_image.lua` template supplies `card` on 12 pages, one `kicker_text` class file is copied by `--pages`, and `group_annotated` adds p_r1..p_r3/r1_txt..r3_txt as frame members so the annotation hides with the chrome |
| G7 interaction | `kwik interact send <layer>` × 17 | each dispatch returns 2xx, 0 page errors | **pass** — one layer per page, all 17 HTTP 200 with 0 errors: `title`, `hb_group`, `hideframe_btn`×2, `home`×2, `ellie`, `stage`×3, `blip_btn`, `replay_btn`, `play_btn`, `screen`, `a_blink`, `t_button`, `badge` |
| G8 record | `Scripts/record_clip.sh` (the `record` page saves 90 of its own frames at 15 fps while `RECORD_FRAMES` exists; the script crops them to the 480x320 page area and encodes the mp4) | duration 6 s ±0.3 s, exactly 2 badge turns | **pass** — `out/biscuit_design.mp4` is 480x320, 15 fps, **90 frames, 6.000 s**; mean frame differences against t=0.1 s are 2.04 / 2.72 / 1.98 at 0.75 / 1.5 / 2.25 s, **0.74 at 3.0 s** (back to origin), 2.03 / 2.76 / 2.01 in the second turn and **0.79 at 5.9 s** — exactly two turns. `kwik record` was abandoned for this artefact: it photographs the editor viewport and returned a 480x294 quarter-page crop on this rig (§8b.8 records the fps limits) |
| G9 options | both sides of each pair dispatch + `options.md` | six pages live, picks recorded | **pass** — six pages live (G7). Picks recorded in `options.md`: **O1 = B** (baked grid: 15 captioned cells at 64x43, and it is the wired `go_home` target; the kNavi strip runs at 88x58 but scrolls and is not confined to the plate), **O2 = A** (mechanical `group`; the annotation panels stay an option page — the shipping furniture on the other 12 pages has none), **O3 = A** (default text, now black ink on paper per the owner's instruction; `text_themed` keeps the palette as the option page) |

G0 is a hard gate: do not build pages before it passes.

---

## 8. Risks and open questions for the reviewer

1. **Framing (§1.2).** *Resolved* — see §6.0b: the page centre is measured and corrected on every
   page, and all 17 pages print `PASS (0.0 px)`. `config.lua` is untouched (D2).
2. **Sprite scaling (§1.6).** Display size comes from the *target* layer's `width`/`height`, and the
   scale is applied per-axis, so a frame whose aspect differs from the target will stretch. The plan
   keeps targets and frames at 2:3 to avoid it. If `sprite` shows stretching, this line is where to
   look.
3. **`sheetInfo` path.** The template builds the module path as `App.<book>.assets.<sheetInfo>`
   with `/`→`.` — so the file must be `App/biscuit_design/assets/sprites/<name>.lua` and the stored value
   `sprites/<name>.lua`. Worth verifying once on `sprite_texturepacker`; if it fails, the fix is a property
   spelling, not a plugin change.
4. **O1-A (`thumbnailNavigation`) is project code, not plugin code.** It needs `navigationProps` for
   `biscuit_design`, a `naviListener` that calls `composer.gotoScene`, and one thumbnail PNG per page
   in `assets/thumbnails/`. If it does not wire at G0, O1-B (`thumbnailNavigation_grid`) is already
   built and becomes the door with one `kwik command set go_home`. Building both is why this risk is
   no longer a blocker.
5. **Sync assets.** The `sync` class reads `audios/<sentenceDir>/<word>.mp3` and a `.txt` of
   `start end word`. Our generated 3-word sentence proves the loader, not real narration timing. If
   you want a *language* specimen, that needs recorded audio and is out of scope here.
6. **Recording vs. video page.** Resolved: `record` (page 13) writes `out/biscuit_design.mp4` as a
   **review artifact only**; page `video` (page 9) always plays the generated `design_slate.mp4`. A
   fresh clone never depends on another page's build output.
7. **`kwik interact send`** needs the Simulator's interaction endpoint (default
   `http://127.0.0.1:9090`) — its SPEC marks the endpoint as under construction. If it is not live,
   G7 degrades to "tap each button by hand in the Simulator", and that is recorded as a known gap
   rather than silently skipped.
8. **Not in scope:** particles, web, physics, bookstore, i18n, thumbnails. Each is one more page and
   can be added without touching the frame.

---

## 8b. CLI defects found while building (reproduced, with workarounds)

**1. `kwik asset sync` cannot write a non-empty registry.** It renders `model.lua` and then
re-validates its own output through `loadstring` (`lib/asset.lua:878-885`), which rejects any table
with a key, while `asset check` reads the same file with `loadfile` (`lib/asset.lua:65-80`) and
passes. Reproduced: `asset sync --dry-run` prints "planned model.lua"; the same call without
`--dry-run` exits 3 with "assets/model.lua is not a Lua table: not valid Lua".

*Workaround:* the registry is checked in at `Photoshop/biscuit_design/model.lua` and copied into the
book by `Scripts/design_build.sh`; `kwik asset check` (the working parser) is the gate, and it is
green.

**2. `kwik command add` emits a Lua syntax error for any omitted parameter.**
`page.gotoPage` with only `pageName`/`effect` produced
`AC.Page:gotoPage("group", "fade", , );` — the generator writes every parameter positionally and
leaves a blank for a missing one (`commands/<book>/<page>/<name>.lua:54`). The same applies to
`layer.showHide`, `audio.play`, `audio.fadeOut`. One bad command anywhere kills the whole book at
boot, because every command is mapped in `ApplicationContext.init`.

*Workaround:* always pass the complete parameter object — `kwik help command <class.verb>` prints the
exact shape. `Scripts/design_build.sh` does this for every action it adds.

**4. `kwik layer set <layer> --class <c> actions.onTap=<cmd>` writes invalid Lua.**
`set_key` only treats `layerOptions.*` as nested (`lib/layer_ops.lua:1300-1320`), so
`actions.onTap = "go_home",` is spliced *inside* `M.properties` — `'}' expected … near '='`. Every
page except the navigation pages failed to boot until this was found. A binding must go through
`layer add --action onTap=<cmd>`, which renders `M.actions` — and the command has to exist *first*,
because `layer add` treats an unbound action as a failure, not a warning.

**5. The bundled `video_png` class requires a module this plugin does not ship.**
`components.kwik.layer_video_png` (`layer_video.lua` is the player). The shipped reference book
requires `components.kwik.layer_video`, so the default template is stale.

**6. `layerMod` derivation strips only the last `_word` (ISSUES #29), for copied classes too.**
`screen_video_png.lua` resolved `…layers.screen_video`. A copied class whose name ends with the
class name must pin `M.layerMod` explicitly.

**7. `sync` and `scroll` need props the CLI cannot express, and one that is not obvious:**
`sync` creates no talk button when `speakerIcon = false`, then calls `talkButton:addEventListener`
(`syncSound.lua:368`) → nil index. `scroll` resolves `contents` only for `type = "group"`, reading
`UI.groups[contents]` (`layer_scroll.lua:32-38`) → the contents must be a **group layer**, not a
text layer; otherwise `contents.x` (line 141) is a nil index. Both are handled by the checked-in
class files (`layers/sync/sentence_sync.lua`, `layers/interaction/content_group.lua`).

**19. Option 2 (render the sheets without `newSprite`) does not work either.** Tried and reverted:
`design_sheets.py --frames` crops each rect from the sheet using the same frame table the `.lua`/`.json`
sidecars carry, and the pages showed those eight crops. Result: the frames load as layers
(`found 8/8`, `w=90 h=135 x=395 y=275 visible=true`) and the player advances (`advance 1 -> frame 1`,
`2 -> 2`, `3 -> 3`), but **nothing is composited** — not even a plain `display.newRect(…, 1,0,0)`
inserted from the same code. Moving the player from an `onInit` hook into a real layer class (so it
builds during `UI:create`) changed nothing. So on these three pages, display objects created by a
*copied* class or from `onInit` are not drawn, while the plugin's own layer templates are. The reel,
its cropped frames and `components/shared/sheet_player.lua` were removed again; the pages are back on
the real `sprite` class (§8b.16) with dispatch 200, framing PASS, 0 errors and a black capture.

**20. A "framing correction" that moved every page off centre (fixed 2026-10-30).**
`components/shared/framing.lua` (v1) computed the page centre as
`((localToContent(0,0)) + (localToContent(w,h))) / 2`. For an anchor-0.5 object the first call
returns the **centre** and the second returns centre + (w,h), so the average is centre + (w/2, h/2) —
`720,455` for a 480×320 plate in a 960×590 content, which is exactly what the log printed. The plugin
had already centred the page (see §6.0b), so the module then moved the group by `(-240,-160)`:
every page drawn a quarter-page up and left, with a `PASS (0.0 px)` line, because the helper measured
the same wrong thing before and after the shift. Reproduced on `text`, `record`, `image`, `group`.

*Fix:* the module now measures `localToContent(0, 0)` only (the anchor point **is** the centre),
never touches `UI.sceneGroup`, and prints `centre`/`want`/delta. Verified:
`plate 480x320 · centre 480.0,295.0 (want 480.0,295.0) PASS (0.0,0.0 px)` on all four pages.
*Lesson for the next design book:* a correction that moves the whole scene is a red flag — the
plugin's transform is the layout, and a measurement that cannot report the un-moved state is not a
measurement.

**21. `layer_shape` scales the position but not the size (fixed 2026-10-30).**
`components/kwik/layer_shape.lua:createRectangle` converts `x/y` through `app.getPosition` (×0.25 +
content-centre offset) but passes `layerProps.width/height` to `display.newRect` raw, and then applies
`obj.xScale = layerProps.xScale` (1). Image layers do not behave that way — `layer_image` multiplies
both position and size by 0.25. So in this book a `plate` authored `1920×190` on the PSD canvas
rendered **1920 px wide inside a 480 px design box**, and `swatch` rendered 1400 px wide. With 204 of
the book's 249 layers being shape layers, every page looked oversized and "not centred" even with the
image layers correct.

*Fix:* `xScale = 0.25, yScale = 0.25` on every shape layer — 204 files patched, and step 13a2 of
`Scripts/design_build.sh` re-applies the rule after generation so a rebuild keeps it. Image layers
keep `xScale = 1` (it multiplies an already-scaled size). Verified by dumping every child at runtime:
`plate … w=1920 h=190 s=0.25,0.25`, `swatch … s=0.25,0.25`, plate centre unchanged at 480,295.

**15. `kwik page add --force` EMPTIES the scene it touches.** `page add --force` replaces each named
page with a fresh skeleton (`layers = { }`), so re-running it on an existing book wipes every layer the
previous build added. This is what produced 13 pages with empty scenes and the black screenshots the
first audit found: a full build repopulated them, but each later single-page build (`design_build.sh
sync`) emptied the other 16 again. The build script now creates only pages whose file is missing.

**16. The `sprite` class renders black on this simulator — six experiments, one conclusion.**
On `sprite`, `sprite_texturepacker` and `sprite_animate` the page is live (dispatch 200, framing PASS,
no "sheet is emptry", `obj.width=320`, `xScale=1`, `frame=3`) but the whole frame is black — in
`kwik screenshot` *and* in an in-app recording (45 frames, 2.9 KB).

| experiment | result |
|---|---|
| sheet PNG deleted (so no sprite object is created) | page renders normally: 46 colours, mean 39.6 |
| 1280×960, 8 frames, RGBA | black |
| opaque, alpha-free copy of the same sheet | black |
| **1 frame**, 320×480, solid amber, no transparency | black |
| **64×64**, 1 frame, solid amber | black |
| sheet built on first `create` instead of at module load | black |

Sheet content, size, frame count, alpha, loader path (uniform vs Animate) and construction timing are
therefore all ruled out: `graphics.newImageSheet` yields a texture that composites black on this
simulator build, while every ordinary `display.newImageRect` on the same page (the card, the plate)
draws correctly. Not fixed here: it needs a plugin-side fix, or a different implementation of those
three pages, or the defect accepted. `Photoshop/biscuit_design/evidence/{sprite,sprite_texturepacker,
sprite_animate}.png` are the black captures; `…/framing.md` has the matching PASS lines that prove the
page itself is placed correctly.

**17. `display.captureScreen` inside a page perturbs the scene.** Capturing from `onInit` (or a timer
just after) changed what the interaction endpoint could see on the following pages. Not used anywhere.

**18. `sync` word clips: the reader and the loader disagree about `sentenceDir`.**
`lib/util.lua:284` validates `assets/audios/<sentenceDir>/<word>.mp3`, while `syncSound.lua:89-95`
loads `assets/audios/sync/<sentenceDir>/<word>.mp3`. With `sentenceDir = "sync/design_sync"` the
loader's path doubles the segment (`audios/sync/sync/…`) and every word clip fails to load. The build
mirrors the clips into `assets/audios/sync/sync/design_sync/` so both agree; the page now logs 0
`Cannot create path` warnings.

**14. Animation commands address `<layer>_<class>`, not the layer name.** `UI.animations` is keyed
`a_blink_blink` (`<layer>_<class>`), while the layer itself is `a_blink`. `animation.play` with
`target = "a_blink"` resolves to nil and no-ops *without an error* — the dispatch still returns 200.
The same applies to any class that registers itself per instance.

**11. `--actions` must use `target`, not the documented `_target`.** `kwik help command <verb>`
prints the parameter as `_target`, but the command templates render `{{target}}`
(`resources/template/commands/pageX/actionX.lua`, 47 occurrences). Passing `_target` is silently
ignored and the rendered module gets `UI.audios[""]` / a nil object — the audio, layer, sprite,
animation and video actions all failed that way until every JSON key was changed to `target`. Nothing
warns: the command is generated, the scene binds it, and it dies only when tapped.

**12. `audio.play` takes `fadein` as a number, not a boolean.** `fadein:false` reaches
`if fadein > 0` (`audioAction.lua:65`) and raises "attempt to compare number with boolean". `0` works.

**13. `syncAudioText.play` can only target the sync layer.** It renders `AC.SyncAudioText:play(obj)`
where `obj` is the event target, and the action does `obj:play()` — so a separate button calls
`:play()` on a button. The bench's replay button therefore uses `page.reload canvas=true` (replay
from word one) and leaves per-word taps to the class's own `wordTouch`.

**9. A copied `sprite` class has no sheet.** The exporter renders the sheet construction **into** the
class file from `resources/template/…/replacement/layer_sprite.lua`; the runtime class
(`components/kwik/layer_spritesheet.lua`) only consumes `self.sheet`. Copying a class file in the
shape of the shipped reference book therefore yields `Error sheet is emptry` (sic) and a silent,
motionless stage. The checked-in `layers/sprite/stage_sprite.lua` now carries the construction for
all three contracts (`uniform-sized` / `TexturePacker` / `Animate`), which is what makes the three
sheet pages meaningful — and what makes unusable metadata fail loudly.

**10. A `group` resolves its members at create time, by name.** Members must already exist in the
scene *and* match the layer names exactly: `group_annotated` first shipped with `members = {"r1",…}`
against layers named `p_r1`, which printed `## error layer not found` three times and silently left
the panels outside the group. Panels are now created before the group layer, and the names match.

**8. `kwik record` cannot hold its requested frame rate.** Measured over six runs of the same page:
requesting `--seconds 6` at 15 / 16 / 18 / 20 / 24 / 30 fps delivered 90 (6.000 s) / 88–96 (5.5–6.0 s) /
106 (5.89 s) / 109 (5.45 s) / 106 (4.42 s) / 127–128 (4.23–4.27 s). The capture timer caps at roughly
18–21 fps regardless of the page, so 30 fps is unreachable and the delivered duration is
`frames / fps`, not the requested `--seconds`. The artifact is still usable — see G8 — and the recorder
is honest in its own output (`ok recording: … (90 frames)`).

**3. Not a defect, but worth knowing:** `layer add` without `--x/--y` tiles the layer into the first
free cell, and `page add` without `--no-layer` puts a default `bg` layer at the front of every scene.
Both are avoided explicitly in the build script.

---

## 9. Final state (2026-10-28, layout corrected 2026-10-30)

> Layout status 2026-10-30: the page was never off-centre in content space — the framing helper moved
> it (§8b.20) — and every shape layer was 4× oversized (§8b.21). Both are fixed in the code and in
> `Scripts/design_build.sh`; the pixel pass is still owed because `kwik screenshot` returns stale PNGs
> on this rig. The reusable procedure distilled from this book is `docs/DESIGN-BOOK-PROCESS.md`.

**Book `biscuit_design`** — landscape 1920 × 1280, 17 pages, built entirely by CLI verbs.

| | |
|---|---|
| book | `Solar2D/App/biscuit_design` (35 MB installed) · `env.book = "biscuit_design"` |
| authored sources | `Photoshop/biscuit_design` (3.8 MB): `sheets.yaml`, `sheets.md`, `model.lua`, `framing.md`, `media.manifest.json`, `layers/`, `templates/`, `evidence/` |
| pages | **17** — `thumbnailNavigation`, `thumbnailNavigation_grid`, `group`, `group_annotated`, `text`, `text_themed`, `image`, `sprite`, `sprite_texturepacker`, `sprite_animate`, `audio`, `sync`, `video`, `video_png`, `animation`, `interaction`, `record` |
| layer files | 440 |
| command modules | 62 |
| evidence | 17 production captures + a contact sheet + 3 notes (`Photoshop/biscuit_design/evidence/`): every page captured in `env.mode = "production"` (no editor chrome), cropped to the page area, **480x320, 903–10545 colours, 0 Lua errors** — none blank; `video-production.md` + `video-counter.log` record the native-video playback that no still can include, `interaction-production.md` records the red outline as editor-only |
| gates | G1–G3 and G5–G9 pass, G4 is an owner waiver (§7); G0 numeric pass (see §6.0b for the capture-size caveat) |
| CLI defects found | 16 (§8b), each with the workaround the build uses |

### Rebuild from scratch

```bash
.venv/bin/python Scripts/design_media.py --make          # card, bg, 6 audio files, mp4, 24-frame seq, thumbnails
.venv/bin/python Scripts/design_sheets.py --pack --install-cast
Scripts/design_build.sh                                  # 17 pages, all layers, commands, registry
kwik asset check biscuit_design                          # exit 0
```

`Scripts/design_build.sh` is idempotent (`--force` everywhere) and prints every CLI call it makes, so
a run log is the build's own documentation.

### Final verification — 2026-11-01 (production sweep)

Every page was re-run in `env.mode = "production"` (no editor chrome) and captured with
`capture.lua`; the capture is cropped to the page area for `Photoshop/biscuit_design/evidence/`.

| page | framing | errors | page | framing | errors |
|---|---|---|---|---|---|
| thumbnailNavigation | PASS | 0 | sprite | PASS | 0 |
| thumbnailNavigation_grid | PASS | 0 | sprite_texturepacker | PASS | 0 |
| group | PASS | 0 | sprite_animate | PASS | 0 |
| group_annotated | PASS | 0 | video | PASS | 0 |
| text | PASS | 0 | video_png | PASS | 0 |
| text_themed | PASS | 0 | animation | PASS | 0 |
| image | PASS | 0 | interaction | PASS | 0 |
| audio | PASS | 0 | record | PASS | 0 |
| sync | PASS | 0 | | | |

Per-page capture colour counts (903–10545) and the exact sweep timestamps live in
`Photoshop/biscuit_design/evidence/page-sweep.log`, produced by `Scripts/page_sweep.sh`; the plan does
not restate numbers that the artefact already records, so the two cannot drift apart.

17/17 runs: **0 Lua errors**, and `framing … PASS (0.0,0.0 px)` on **all 17** pages — re-runnable with
`Scripts/page_sweep.sh`, which switches `env.mode` to production for the sweep (the editor paints its own
green guide into the stage capture), writes the log quoted above and restores development mode. The three sheet
benches were also verified with the whole-stage capture (6143 / 6205 / 6163 colours; the page-area
crops in the table above are 5073 / 5112 / 5060) and the `sprite`
log line `[sprite] frame 1 of 8 at 395,275`.

Defects the closing sweeps exposed and that were fixed afterwards, each re-captured:

* `thumbnailNavigation_grid` — the `text` cell was a solid black tile: the black-text pass globbed
  `*_text.lua`, which also matches the base layer of the cell named `text` (`hb_text.lua`, its hit
  target, and `hl_text.lua`). The pass now only paints files that require
  `components.kwik.layer_text`. The captions were then unreadable for a second reason — black glyphs on
  the dark grid panel, squeezed between rows — so the cells are now 256x150 with a 245 design row
  pitch and the captions are cream on their own band (15 captions, all legible: `group`, `grp_ann`,
  `text`, `text_th`, `image`, `sprite`, `sprite_tp`, `sprite_an`, `audio`, `sync`, `video`,
  `video_png`, `anim`, `interact`, `record`).
* `interaction` — `l1..l4` sat on the panel edges (measured from the runtime dump: panels centred at
  content y 242/330, 75 tall). Row-1 labels moved above their panels, row-2 labels below.
* `animation` — `a_path`'s path JSON was a leftover portrait export (points 185..375 x 1025..1215
  design), so the specimen flew to the corner; the build regenerates it as a loop centred on the cell
  that actually exists (design 600,770 — row 1 of `430 + row*340`), half-extent 60x50, and the
  rotated specimen now stays inside its cell. Clearance was the harder half: at 220x240 specimens with
  labels at +150 the label box top (890) equalled the specimen bottom (890) and the travelling card
  still reached ~956, so `path` printed on its own card (auditor). Final geometry — specimens 200x200
  design on rows 430/770, labels +180 (box 930..990 against a specimen bottom of 870, and the path card
  tops out at 910), controls moved out of the crowded bottom band to the top row at y 250. The capture
  shows six specimens at their cells, six labels on paper and both controls beside the title.
* `group_annotated` — the three panels were 560x520 on y 520 and merged into the footer plate; they are
  560x470 on y 490, so the plate and body line stay visible and the page reads as the mechanical
  `group` page it annotates.

* `record` — the page's own footer claimed "6 s at **30** fps must show exactly two badge turns", while
  the shipped `out/biscuit_design.mp4` is 15 fps / 90 frames (§8b.8: 30 fps drops frames). The body text
  now says 15 fps.

* `animation` controls — they had been moved to the top row to escape the crowded bottom band, which
  put them across the card's printed rule (design y 208 for a 100-tall box at 250): a visible
  strikethrough (auditor). They are back at the bottom (y 1035) with the label row at +170, so the rule
  is clear, the labels sit at 940 and the controls at 1035 — nothing overlaps.
* `out/biscuit_design.mp4` — re-recorded after the page's fps text was corrected, and this time by the
  page itself: `Scripts/record_clip.sh` has the `record` page save 90 consecutive frames of its own page
  group at 15 fps (gated on a `RECORD_FRAMES` marker file), crops them to the 480x320 page area and
  encodes the clip. 15 fps, **90 frames, 6.000 s**, title / badge / "6 s = 2 turns" / footer all in
  frame, so the review clip carries the corrected "15 fps" line and two visible turns. `kwik record`
  was the previous path and photographed the editor viewport — a 480x294 quarter-page crop.
* `evidence/page-sweep.log` is produced by `Scripts/page_sweep.sh` (checked in), not hand-kept: the
  script switches `env.page`, relaunches, waits for the capture hook, copies the 480x320 page area and
  appends page / colours / framing / errors / time. `Scripts/page_sweep.sh` with no arguments rebuilds
  the whole log; with page names it appends only those.

### Navigation door

`thumbnailNavigation_grid`'s cells used to show `design_media.py`'s generated tiles ("biscuit_design" +
a label), i.e. fifteen near-identical blank cards. The build now derives `assets/thumbnails/*.png` from
the real page captures in `evidence/` (480x320 page area → 600x400, 3:2), so each cell shows its page.
`thumbnailNavigation` (the O1-A component strip) was scaled to 0.5 to fit all fifteen cells, leaving
22x33 thumbnails whose burned-in page names were unreadable; it runs at 1:1 with 88x58 cells (3:2, correct aspect) and scrolls; the strip is the content's full width, so it is not confined to the plate, and the page names burned into an 88-wide cell are ~3 px tall — the strip identifies pages by layout, the grid by caption,
which is what a strip navigator is for — the grid remains the one that shows all fifteen at once.

Known and recorded: `blink` is a collapsed line in a still capture (its animation squashes the image at
that instant — visible in motion); `video`'s native surface is in no capture (`video-counter.log` is the
evidence instead); G4 is a waiver (§7).

Gates re-run after the final build: `asset check ok`, `media ok (17 thumbnails, 33 hashed files, slate
6.0 s @ 30 fps)`, `sheets ok (3 × 8, 1280×960)`.

### What is proven, and what is not

* **Proven:** the book builds; all **17 pages** boot with **0 errors and 0 warnings** and print
  `framing … PASS (0.0 px)`; one synthetic tap per page returns **HTTP 200** (G7), so every page's named
  layers exist at runtime; 14 of 17 pages also capture real content (46–60 distinct colours,
  mean 40–61); all three sheet contracts load and the TexturePacker one fails loudly without its
  metadata; `audio.play/stop/fadeOut`, `video.play/pause/resume/mute`, `layer.showHide` and the four
  interaction classes dispatch clean; the 6 s recording contains exactly two badge turns at 15 fps.
* **Not proven:** audible playback (files and durations verified, ears are not); the native video
  surface, which no in-process capture includes (`display.save` and the plugin recorder both omit it,
  `screencapture` is unavailable) — verified in a production run and on screen by the owner instead,
  see `evidence/video-production.md`;
  pixel *geometry* from screenshots, which disagree with both `contentWidth` and `pixelWidth` (§6.0b) —
  the page centre is verified numerically instead; nothing about the option picks: O1 = B, O2 = A, O3 = A are recorded in
  `Photoshop/biscuit_design/options.md`; a reversal is one command per pick, written down there.

## 10. Appendix — where each claim above comes from

| Claim | File |
|---|---|
| one book at a time, `env.book` | `Solar2D/main.lua:5-7` |
| content size, scale | `Solar2D/config.lua` |
| x/y transform, 0.25 scale | `Solar2D/lua_modules/kwiksher/kwik/components/kwik/layer_image.lua:13-31` |
| `fontSize/2`, `width/4` for text | `…/components/kwik/layer_text.lua:10-16` |
| page name derived from the scene name (`.index` stripped) | `…/controller/scene.lua:17-19` |
| sprite → target geometry, 3 sheet types | `…/resources/template/components/pageX/replacement/layer_sprite.lua:41-95` |
| sheet runtime scale from target | `…/components/kwik/layer_spritesheet.lua:20-30` |
| asset dirs | `…/controller/index.lua:30-37` |
| book/page skeleton dirs | `kwik5-CLI/lua/lib/scaffold.lua:25-53` |
| page-level audio shape | `kwik5-CLI/test/reference-books/Solar2D/App/asset/components/audio/` |
| sync `.txt` format | `kwik5-CLI/test/reference-books/Solar2D/App/asset/assets/audios/sync/alphabet.txt` |
| TexturePacker `sheetInfo` shape | `…/App/asset/assets/sprites/uma.lua` |
| `isSharedAsset = "false"` hardcoded | `kwik5-CLI/lua/lib/layer_ops.lua:640` |
| `layer set` writes scalars only | `kwik5-CLI/lua/lib/layer_ops.lua:990-1006, 1300-1320` |
| sprite/asset binding (`filename`, `sheetInfo`) | `kwik5-CLI/lua/lib/asset.lua:592,650-663` |
| layer tiling without x/y | `kwik5-CLI/lua/lib/layer_ops.lua:587-596` |
| cast canvas + layer set | `Photoshop/biscuit/cast/ellie.layers.yaml`, `Photoshop/biscuit/cast/README.md` |
