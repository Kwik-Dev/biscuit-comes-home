# Design Book `biscuit_design` — page designs

Per-page specification for book `biscuit_design` (`Solar2D/App/biscuit_design`).
Read `docs/DESIGN-BOOK-PLAN.md` first: it holds the constraints, the decisions, the artwork
pipeline and the gates. This document is the drawing.

Status: **built and reviewed** — all 17 pages implemented and captured (`Photoshop/biscuit_design/evidence/`); review issues #2–#18 closed.

---

## 0. Naming rule

**Book:** `biscuit_design` → `Solar2D/App/biscuit_design`, module root `App.biscuit_design`,
`env.book = "biscuit_design"`.

**Page names are Kwik names that say what the page demonstrates.** A class, a component, a CLI
command, or a composite of them — the test is whether someone reading `kwik page biscuit_design`
knows what each page does without opening it. Kwik vocabulary is preferred because it maps a page
straight onto a feature (`sync`, `video_png`, `group`), and the shipped reference book uses the same
convention (`test/reference-books/Solar2D/App/asset`: `audio`, `video`, `video_png`, `particles`,
`sprite`, `sync`, `web`, `image`, `thumbnails`).

The rule is deliberately **not** "must be a class name". A page named after a mechanism it happens
to use hides what it is for — `rotation` was that mistake: it named the transform on the badge and
told you nothing about the recording the page exists to test. It is now `record`.

How the seventeen apply it:

| style | pages | why |
|---|---|---|
| class | `group`, `image`, `sprite`, `video`, `video_png`, `sync`, `text` | the class *is* the thing being demonstrated |
| class + contract | `sprite_texturepacker`, `sprite_animate` | one class, three sheet contracts; the prefix keeps them adjacent |
| class + option | `thumbnailNavigation_grid`, `group_annotated`, `text_themed` | the **B** side of an option pair — same class, second implementation |
| component group | `animation`, `interaction` | the group is the unit that ships (blink/bounce/…, button/drag/…) |
| component | `thumbnailNavigation` | the page's content is that component |
| CLI command | `record` | no class exists for "the recorder works"; the page's subject is the command |

### 0.1 Option pages

Three implementation questions are answered **in the book, not in a spec**: each is built as an
adjacent pair, and the pair is reviewed side by side in the Simulator before the rest of the book
commits to one.

| item | A (plain) | B (variant) | question |
|---|---|---|---|
| O1 navigation | `thumbnailNavigation` | `thumbnailNavigation_grid` | component-driven grid vs baked image+button grid |
| O2 frame scope | `group` | `group_annotated` | mechanical (toggle only) vs panels explaining R1/R2/R3 |
| O3 text colour | `text` | `text_themed` | plugin default colours vs checked-in palette templates |

The pair is the deliverable. Whichever side wins, the loser stays in the book as a documented
alternative — deleting it is what would make the decision invisible next time. The pick is recorded
once in `Photoshop/biscuit_design/options.md` and is what the rest of the book follows
(`home` target, furniture colours, thumbnail mechanism).

### 0.2 Hard constraints on any name

1. **No page may be called `index`.** `controller/scene.lua:17` does
   `sceneName:gsub(".index", "")` to derive the page name, so `App.biscuit_design.index` resolves
   to page `biscuit_design` and the page's components cannot be found. Verified by replaying the
   pattern; this is why the nav pages are `thumbnailNavigation…`.
2. A page name must be a valid module segment: `[A-Za-z0-9_]`, no dots (the runtime takes the last
   dot-separated segment as the page). `kwik book new` enforces only "no path separator"
   (`lib/scaffold.lua:315`), so the rest is our rule.
3. The page name and the class used on it are independent: page `sprite` has layer `stage` with
   class `sprite`, giving `components/sprite/layers/stage_sprite.lua`. No collision.

---

## 1. Conventions

### 1.1 Coordinates
All geometry is in **PSD pixels on a 1920 × 1280 landscape canvas**, origin top-left, layer `x`/`y` are
the **centre** of the layer. Design pixels = PSD pixels ÷ 4 (design box 480 × 320).

| region | x range (PSD) | y range (PSD) | design px |
|---|---|---|---|
| header (`kicker` / `title` / `home`) | 60 … 1860 | 40 … 210 | 15 … 52 |
| **specimen viewport** | **260 … 1660** | **220 … 900** | 65 … 415 × 55 … 225 |
| control row | 380 … 1540 | 960 … 1060 | 95 … 385 × 240 … 265 |
| body plate | 0 … 1920 | 1090 … 1280 | 0 … 480 × 272 … 320 |

### 1.1b Landscape slots

Every page is assembled from this grid — `Scripts/design_build.sh` carries the same constants, so the
document and the build cannot drift:

| slot | x, y | w × h | notes |
|---|---|---|---|
| `card` (shared frame) | 960, 640 | 1920 × 1280 | `assets/images/shared/specimen_frame.png` |
| `bg` (nav pages) | 960, 640 | 1920 × 1280 | `assets/images/shared/specimen_bg.png` |
| `kicker` | 560, 70 | 800 × 60 | `fontSize 18`, left of the `home` button |
| `title` | 960, 140 | 1300 × 110 | `fontSize 48` |
| `home` | 1800, 80 | 130 × 130 | `button`, `onTap → go_home` |
| `plate` | 960, 1185 | 1920 × 190 | `#17130F` |
| `body` | 960, 1185 | 1800 × 150 | `fontSize 22`, on the plate |
| control 0…3 | 510 / 810 / 1110 / 1410, 1010 | 260 × 100 | `<ctrl>_btn` + `<ctrl>_lbl` |
| `nav` strip (O1-A) | left edge | thumbW+20 × full height | kNavi, `direction = "left"` |
| `nav` grid (O1-B) | 388 + 286·c, 305 + 211·r | 256 × 171 | 5 columns × 3 rows = 15 |

### 1.1c Specimen geometry per page (landscape, PSD px)

Furniture comes from §1.1b; this is everything page-specific. `Scripts/design_build.sh` carries the
same numbers — it is the executable truth.

| page | specimen layers |
|---|---|
| `thumbnailNavigation` | `title` 960,150 1300×110 fs48 · `subtitle` 960,265 1300×80 fs20 · kNavi strip (left, `direction=left`) |
| `thumbnailNavigation_grid` | `title` 960,120 1300×110 fs44 · 15 cells 256×171 at x=388+286·c, y=305+211·r, each `th_<page>` image + `hb_<page>` button + `hl_<page>` label |
| `group` | `frame` 960,640 1920×1280 · `probe` 760,900 180×180 (`pulse`) · `hideframe` control 0 |
| `group_annotated` | as `group`, plus `p_r1` 400,520 / `p_r2` 960,520 / `p_r3` 1520,520, each 560×520, and `r1..r3_txt` 520×480 fs18 |
| `text` | `swatch` 960,520 1400×420 · `swatch_txt` 960,520 1340×380 fs30 |
| `text_themed` | as `text`, class files from `layers/text/` |
| `font` | labels `f_*_lbl` 480×70 fs16 at x=420, y=330/480/630/780 · specimens `f_system`/`f_roboto`/`f_roboto_bold`/`f_noto` 980×110 at x=1180, same rows, fs 40/40/40/30 · `fonts/` fetched by `kwik font fetch` |
| `image` | `ellie`/`biscuit`/`dad` 300×450 at x=480/960/1440, y=560 · labels 300×80 at y=880 fs20 |
| `sprite`, `sprite_texturepacker`, `sprite_animate` | `stage` 620,560 360×540 (target) · `legend` 1450,560 900×600 fs16 · controls 0–3 |
| `audio` | `meter` 960,470 700×200 · `info` 960,720 1400×220 fs18 · controls 0–3 |
| `sync` | `sentence` 960,540 1400×300 · `replay` control 0 |
| `video` | `screen` 960,540 960×540 · controls 0–3 |
| `video_png` | `screen` 960,540 960×540 · no controls |
| `animation` | 6 cells 260×320 at x=480+480·c, y=430+340·r, one class each · `lbl_*` 260×60 at y+180 fs16 · controls 0–1 |
| `interaction` | `t_button` 620,430 / `t_drag` 1300,430 / `t_scroll` 620,780 / `t_spin` 1300,780, each 440×300 · `t_flash` 960,300 150×150 · `t_scroll_txt` 620,780 420×280 · labels 440×60 |
| `record` | `badge` 960,560 300×450 (`rotation`) · `counter` 960,900 800×100 fs24 |

### 1.2 Layer order
The page's `index.lua` component list is draw order, back → front. Every page repeats the furniture
first, then specimen layers, then controls, then labels.

### 1.3 Which mechanism builds which class
| class group | props in the plugin default? | built with |
|---|---|---|
| `text`, `button`, `sprite`, `video`, `video_png`, `image`, `shape` | scalars only | `kwik layer add <l> --class <c>` then `kwik layer set <l> --class <c> k=v …` |
| `animation` (`from`/`to` tables), `sync` (`color` tables), `group` (`members` list), `sprite` (`sequenceData`) | **tables** | copied whole from `Photoshop/biscuit_design/layers/<spec>/` with `kwik layer add <l> --layer <file> --pages <p>` |

Reason: `layer set` can only write scalar keys (`lib/layer_ops.lua:990-1006 render_value`); a table
value would be written as a string, and only `layerOptions.*` is treated as nested. This is recorded
as a CLI limitation, not worked around by hand-editing generated files.

### 1.4 Control row convention
Every control is a pair:

| layer | base | class | geometry | note |
|---|---|---|---|---|
| `<ctrl>_btn` | shape, `#3A3126` | `button` | 260 × 100 at `x = 510 + 300·i`, `y = 1010` | `actions.onTap = <command name>` |
| `<ctrl>_lbl` | shape (invisible, same rect) | `text` | same rect | `fontSize 16` |

Four controls fit: x = 510, 810, 1110, 1410 (spans 380 … 1540).

### 1.5 Furniture (identical on every page except the two nav pages and `text*`)

| z | layer | base | class | x, y | w × h | props |
|---|---|---|---|---|---|---|
| 1 | `card` | image, `isSharedAsset = true` | — | 960, 640 | 1920 × 1280 | `assets/images/shared/specimen_frame.png` |
| 2 | `kicker` | shape | `text` | 560, 70 | 800 × 60 | `fontSize 18`, `alignment center` |
| 3 | `title` | shape | `text` | 960, 140 | 1300 × 110 | `fontSize 48`, `alignment center` |
| 4 | `home` | shape | `button` | 1800, 80 | 130 × 130 | `onTap → go_home` |
| 5 | `plate` | shape `#17130F` α0.82 | — | 960, 1185 | 1920 × 190 | |
| 6 | `body` | shape | `text` | 960, 1185 | 1800 × 150 | `fontSize 22`, `alignment center` |

`card` is created from `Photoshop/biscuit_design/templates/shared_image.lua` (the only layer file
checked in as a *template*, because `isSharedAsset` is not settable by `layer set`).

Text colours are **not** set here: they are the subject of the `text` / `text_themed` pair (O3).
Until that pair is reviewed, every page runs on the plugin default; after the pick, furniture text
either keeps the default or is created from the winning template — a one-line change in
`Scripts/design_build.sh`, not a per-page edit.

Furniture command (once per page, `$P` = page name):

```bash
K=~/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik
$K layer add card   --layer Photoshop/biscuit_design/templates/shared_image.lua --pages $P --x 960 --y 640 --size 1920x1280
$K layer add kicker --pages $P --x 560  --y 70   --size 800x60   --class text
$K layer add title  --pages $P --x 960  --y 140  --size 1300x110 --class text
$K layer add home   --pages $P --x 1800 --y 80   --size 130x130  --class button
$K layer add plate  --pages $P --x 960  --y 1185 --size 1920x190 --color '#17130F'
$K layer add body   --pages $P --x 960  --y 1185 --size 1800x150 --class text
$K layer set kicker --class text --pages $P fontSize=18  alignment=center
$K layer set title  --class text --pages $P fontSize=48  alignment=center
$K layer set body   --class text --pages $P fontSize=22  alignment=center
$K layer set home   --class button --pages $P actions.onTap=go_home
$K command add go_home --pages $P --actions '[{"command":"page.gotoPage","params":{"pageName":"thumbnailNavigation_grid","effect":"fade"}}]'
```

(`--class` must be on `layer add`: `layer set --class` only edits an existing class file and refuses
with "no class file … add the class first" when it is absent — `lib/layer_ops.lua:1290-1293`.)

> **`home` target.** `go_home` points at whichever nav page wins O1. **O1 = B is applied**: the build's
> two `goto_page … go_home` lines target `thumbnailNavigation_grid`, so all 15 `go_home` commands (and
> their models) do. Reversing it is the same one-liner with `thumbnailNavigation`:
> `kwik command set go_home --pages <all> --actions '[{"command":"page.gotoPage","params":{"pageName":"thumbnailNavigation"}}]'`,
> followed by changing the two build lines so a rebuild keeps it.

---

## 2. Pages

> Coordinates in the tables below are the **landscape** ones, matching `Scripts/design_build.sh`
> (which is the executable truth: any disagreement there is a build bug, not a doc bug). The grid in
> §1.1b is authoritative for the furniture; the tables give the page-specific specimen layers.


Wave 1 (12): the three option pairs, then the cast and sheet benches.
Wave 2 (5): video, sequence, animation, interaction, record.

| # | page | item | wave |
|---|---|---|---|
| 1 | `thumbnailNavigation` | O1-A | 1 |
| 2 | `thumbnailNavigation_grid` | O1-B | 1 |
| 3 | `group` | O2-A | 1 |
| 4 | `group_annotated` | O2-B | 1 |
| 5 | `text` | O3-A | 1 |
| 6 | `text_themed` | O3-B | 1 |
| 7 | `image` | — | 1 |
| 8 | `sprite` | — | 1 |
| 9 | `sprite_texturepacker` | — | 1 |
| 10 | `sprite_animate` | — | 1 |
| 11 | `audio` | — | 1 |
| 12 | `sync` | — | 1 |
| 13 | `video` | — | 2 |
| 14 | `video_png` | — | 2 |
| 15 | `animation` | — | 2 |
| 16 | `interaction` | — | 2 |
| 17 | `record` | — | 2 |

---

## 2.1 Option pair O1 — `thumbnailNavigation` / `thumbnailNavigation_grid`

### 2.1a `thumbnailNavigation` — the component (O1-A, wave 1)

**Purpose** the book's door, built from the project's own
`Solar2D/custom/components/thumbnailNavigation.lua` (kNavi): one thumbnail per page, tap to
navigate. Content is a **component**, not hand-placed layers.

| z | layer | base | class | props |
|---|---|---|---|---|
| 1 | `bg` | image shared | — | `assets/images/shared/specimen_bg.png` |
| 2 | `title` | shape | `text` | `"biscuit_design"`, `fontSize 56` |
| 3 | `subtitle` | shape | `text` | `"cast · sheets · audio · video · reuse · motion"`, `fontSize 20` |
| — | `thumbnav` | **component** (not a layer) | — | `custom.components.thumbnailNavigation` |

Wiring — this is the page's real specification:

1. add `biscuit_design` to `navigationProps`: `thumbnailWidth = 1280/4`,
   `thumbnailHeight = 1920/4`, `direction = "vertical"`,
   `exclude = { "thumbnailNavigation", "thumbnailNavigation_grid" }`;
2. replace the stub `naviListener` with
   `function(page) composer.gotoScene("App.biscuit_design."..page, {effect = "fade"}) end`;
3. require it from `components/thumbnailNavigation/index.lua`.

Thumbnails are `assets/thumbnails/<page>.png`, produced by the gate walk itself (G3 visits every page
and `kwik screenshot assets/thumbnails/<page>.png`), so a stale thumbnail is a failed gate rather
than a cosmetic bug.

**Status (built, 2026-10-28):** boots clean — `[thumbnailNavigation] kNavi created: 17 scenes` in
`/.kwik/logs/simulator.log`, 0 Lua errors. Wiring lives in
`App/biscuit_design/components/shared/thumbnail_nav.lua` and is applied to the page's `onInit` by
`Scripts/design_build.sh` (patching the scene file after the layers exist, because `layer add`
regenerates it).

**Acceptance** 15 thumbnails (17 minus the two nav pages); tapping one lands on that page. Tapping
also makes the shipped navigator call `app:showView("components.<page>.index")`, which is the
editor's router name and prints an "ERROR showView … not found" block after our navigation has
already run — noise, not failure.

### 2.1b `thumbnailNavigation_grid` — the baked grid (O1-B, wave 1)

**Purpose** the same navigation with zero project code: 15 `image` thumbnails at fixed positions,
each covered by a `button` hit target, each bound to its own `page.gotoPage` command. If O1-A's
component misbehaves, this page is the working door — and it is the reference for what "baked"
costs.

| z | layer | base | class |
|---|---|---|---|
| 1 | `bg` | image shared | — |
| 2 | `title` | shape + `text` | |
| 3…17 | `th_<page>` | image | — |
| 18…32 | `hb_<page>` | shape (transparent) | `button` |
| 33…47 | `hl_<page>` | shape + `text` | |

3 columns × 5 rows = 15 cells; each cell 300 × 220 with 60 px gutters (x spans 130 … 1150, y spans
410 … 1750). Row 5 sits over the plate area — the plate is omitted on this page for that reason.

47 layers (15 images + 15 hit targets + 15 labels, plus `bg` and `title`), generated in a loop.
**Acceptance** 15 thumbnails, every hit target navigates, and the layer count next to O1-A's
three-layer-plus-one-component build is the trade being compared.

### 2.1c The O1 review

Side by side in the Simulator: both must land on the same page for the same tap. Then decide, and
write it in `Photoshop/biscuit_design/options.md`:

- **O1-A wins** → `home` keeps `thumbnailNavigation`; `thumbnailNavigation_grid` stays as the
  documented fallback.
- **O1-B wins** → re-point `go_home` to `thumbnailNavigation_grid` with one `kwik command set`;
  keep O1-A as the documented component experiment.

---

## 2.2 Option pair O2 — `group` / `group_annotated`

### 2.2a `group` — mechanical (O2-A, wave 1)

**Purpose** the frame *is* a `group`, so one command moves or hides the whole chrome. Nothing else
on the page: this is the "does grouping actually work" half.

| z | layer | base | class | props |
|---|---|---|---|---|
| 1…6 | furniture | | | §1.5 |
| 7 | `frame` | shape (transparent) | `group` | `members = {card, kicker, title, plate, body}`, `isLuaTable = false` |
| 8 | `probe` | shape `#C8A24A` | `animation` (pulse) | sits **outside** `frame` on purpose |
| 9 / 10 | `hideframe_btn` / `hideframe_lbl` | shape | `button` / `text` | `"hide frame"` |

`frame`'s `members` is a table → checked-in pair
`Photoshop/biscuit_design/layers/group/frame_group.lua` (D9). Command:

```json
[{"command":"layer.showHide","params":{"_target":"frame","toggle":true,"time":300}}]
```

**Acceptance** one tap hides card + kicker + title + plate + body together while `probe` keeps
pulsing and `home` stays tappable.

### 2.2b `group_annotated` — with the reuse panels (O2-B, wave 1)

**Purpose** the same group, plus three panels naming and explaining the three reuse mechanisms, so
the page doubles as the book's own documentation of **R1/R2/R3** (plan §4). This is the "is the
explanation worth 7 extra layers" half.

| z | layer | base | class | props |
|---|---|---|---|---|
| 1…10 | identical to `group` | | | |
| 11 | `frame` **gains** `r1,r2,r3` as members | | | members = `{card, kicker, title, plate, body, r1, r2, r3}` |
| 12 | `r1` | shape `#241F18` | — | panel |
| 13 | `r2` | shape `#241F18` | — | panel |
| 14 | `r3` | shape `#241F18` | — | panel |
| 15 | `r1_txt` | shape | `text` | **R1 asset**: one PNG used by all 17 pages |
| 16 | `r2_txt` | shape | `text` | **R2 code**: one module required by every page |
| 17 | `r3_txt` | shape | `text` | **R3 class**: one class file copied by `layer add --pages` |

**Acceptance** both pages hide the same chrome in one tap; on this page the panels hide with it,
which is the point (they belong to the frame). The extra 7 layers are the cost being compared.

**Measured 2026-10-28:** both pages boot with 0 errors and 0 warnings; `group_annotated` carries
`p_r1..p_r3` and `r1_txt..r3_txt` as frame members, so the annotation hides and moves with the
chrome (an earlier build had the wrong member names — 3 × `## error layer not found`, DESIGN-BOOK-PLAN
§8b.10). Captures: `Photoshop/biscuit_design/evidence/group{.png,_annotated.png}`.

### 2.2c The O2 review

Which page would you rather have in the book? The annotation is one-time teaching; the mechanical
page is a cleaner group test. **There is no technical difference** — the pick is purely
documentation style, which is exactly why it is a page pair rather than a debate.

---

## 2.3 Option pair O3 — `text` / `text_themed`

### 2.3a `text` — plugin default colours (O3-A, wave 1)

**Purpose** show what the `text` class looks like with **no colour props set at all** — the state
every page starts in. Same three roles and sizes as the furniture, on the same paper card, so the
comparison is honest.

| z | layer | base | class | props |
|---|---|---|---|---|
| 1 | `card` | image shared | — | `assets/images/shared/specimen_frame.png` |
| 2 | `kicker` | shape | `text` | `fontSize 18` — **no colour** |
| 8 | `home` | shape | `button` | `onTap → go_home` (`action` only, no colour) |
| 3 | `title` | shape | `text` | `fontSize 56` — **no colour** |
| 4 | `plate` | shape `#17130F` α0.82 | — | |
| 5 | `body` | shape | `text` | `fontSize 24` — **no colour** |
| 6 | `swatch` | shape `#EDE3D2` | — | the paper the text must survive |
| 7 | `swatch_txt` | shape | `text` | `"default colour on paper"`, `fontSize 32` — **no colour** |

**Acceptance** all three sizes render; legibility against the paper swatch is judged as-is. If the
default is already legible, **the default wins and `text_themed` is unnecessary** — a legitimate and
cheap outcome.

### 2.3b `text_themed` — checked-in palette (O3-B, wave 1)

**Purpose** the same page with colours supplied by a checked-in class template, which is the only
CLI-compatible way to write a `{r,g,b,a}` table (D9).

Templates in `Photoshop/biscuit_design/layers/text/`:

| template | `color` | used for |
|---|---|---|
| `kicker_text.lua` | `{0.54, 0.48, 0.37, 1}` (`#8A7A5E`) | kicker |
| `title_text.lua` | `{0.17, 0.14, 0.11, 1}` (`#2B241B`) | title on paper |
| `body_text.lua` | `{0.95, 0.92, 0.86, 1}` (`#F3EADB`) | body on the dark plate |

| z | layer | base | class | props |
|---|---|---|---|---|
| 1…8 | identical layout to `text`, including `home` | | | |
| 2 / 3 / 5 / 7 | created with `--layer Photoshop/biscuit_design/layers/text/<role>_text.lua` | | | |

Build line per role:

```bash
$K layer add title --layer Photoshop/biscuit_design/layers/text/title_text.lua --pages text_themed \
   --x 960 --y 140 --size 1300x110
```

**Acceptance** identical geometry, identical copy, different colour; the pair is compared on one
screen (two Simulator screenshots, or the `page` switch). If O3-B wins, every page's furniture text
is created from those templates by `Scripts/design_build.sh` — one flag, no per-page edits.

**Measured 2026-10-28:** both pages boot clean. `text` renders the plugin default
`color = {0,1,1,1}` (cyan) on the paper swatch; `text_themed` renders `{0.54,0.48,0.37}` /
`{0.17,0.14,0.11}` / `{0.95,0.92,0.86}` from the checked-in class files. Captures:
`Photoshop/biscuit_design/evidence/text.png` and `…/text_themed.png`.

---

**Measured 2026-10-28:** 0 errors; the three cast PNGs (1024×1536, 2:3) sit in 300×450 layers — the
same ratio, so no distortion and one baseline. Capture: `evidence/image.png`.

## 2.4 `image` — cast art, 1:1 (wave 1)

**Purpose** the `image` class against the real cast renders: three characters installed at the size
their source sheet was authored for.

| z | layer | base | class | asset |
|---|---|---|---|---|
| 7 | `ellie` | image | — | cast `ellie/png/body_front.png` |
| 8 | `biscuit` | image | — | cast `biscuit/png/body_front.png` |
| 9 | `dad` | image | — | cast `dad/png/body_front.png` |
| 10 | `n_ellie` | shape | `text` | `"Ellie"`, `fontSize 22` |
| 11 | `n_biscuit` | shape | `text` | `"Biscuit"` |
| 12 | `n_dad` | shape | `text` | `"Dad"` |

Sources are **copied**, not linked: cast PNGs stay in `Photoshop/biscuit/cast/` and are installed to
`App/biscuit_design/assets/images/image/<layer>.png` by `Scripts/design_sheets.py --install-cast`.

**Acceptance** three figures on the same baseline (their feet line up because `body_front` is
full-canvas in the source), no upscaling blur, `kwik screenshot` matches.

---

**Measured 2026-10-28 — loads, but does not draw on this simulator.** All three pages build a real
`graphics.newImageSheet` (0 errors, no `sheet is emptry`), dispatch 200 on `stage`, and print
`framing … PASS`. `sprite_texturepacker` failed loudly when its `sheetInfo.lua` was replaced with
`error("SHEETINFO-READ")`, then recovered once restored — the discrimination the trio exists for.
**But the frame renders black**: with the sheet PNG deleted the page draws normally (46 colours), with
it present the capture *and* an in-app recording are black, and an opaque (alpha-free) sheet copy
changes nothing — so the `display.newSprite` object blackens the frame. Reproduced on both the
uniform and the Animate loader paths; recorded as defect 16 in DESIGN-BOOK-PLAN §8b. This is the one
page group whose visual output is not demonstrated.

## 2.5 `sprite` — `uniform-sized` grid (wave 1)

**Purpose** the simplest sheet contract: N equal frames in a grid, no metadata file at all.

| z | layer | base | class | props |
|---|---|---|---|---|
| 7 | `stage` | shape `#0E0C09` | `sprite` | **target**; display size becomes 100 × 150 design px |
| 8 | `legend` | shape | `text` | the frame order, one line per view |
| 9 / 10 | `b_views_btn` / `b_views_lbl` | shape | `button` / `text` | `"views"` |
| 11 / 12 | `b_pairs_btn` / `b_pairs_lbl` | shape | `button` / `text` | `"pairs"` |
| 13 / 14 | `b_pause_btn` / `b_pause_lbl` | shape | `button` / `text` | `"pause"` |
| 15 / 16 | `b_play_btn` / `b_play_lbl` | shape | `button` / `text` | `"play"` |

`sprite` class props on `stage`:

```
target             = stage        (self)
filename           = sprites/ellie_views.png
sheetType          = uniform-sized
sheetContentWidth  = 1280
sheetContentHeight = 960
numFrames          = 8
width              = 320
height             = 480
```

`sequenceData` (checked-in pair `Photoshop/biscuit_design/layers/sprite/stage_sprite.lua`, D9):

```
views : start 1, count 8, time 1200, loopCount 0, forward
pairs : frames {1,3,5,7}, time 800, loopCount 0, forward
```

**Acceptance** G4: all eight views cycle in the legend's order; `pause`/`play` stop and resume; no
seam between frames. A wrong `sheetContentWidth` shows the neighbouring frame's edge at the right —
that specific failure is what this page exists to catch.

---

## 2.6 `sprite_texturepacker` — `TexturePacker` metadata (wave 1)

**Purpose** same PNG, different contract: per-frame rectangles read from a Lua module. This is the
contract that survives frames of *different* sizes, and the one the shipped reference book uses.

Identical layer layout to `sprite`, changed props:

```
sheetType = TexturePacker
sheetInfo = sprites/ellie_views.lua
```

(the template resolves it as `App.biscuit_design.assets.sprites.ellie_views` —
`layer_sprite.lua:41-48`).

Controls: `views`, `faces` (`frames {1,2,3,4}`), `pause`, `play`.

**Acceptance** as `sprite`, plus: the frames really come from `<name>.lua` — move the file aside, the
page must fail loudly, put it back.

---

## 2.7 `sprite_animate` — Adobe Animate JSON (wave 1)

**Purpose** the third contract: JSON metadata parsed at runtime (`layer_sprite.lua:49-88`), with
`spriteSourceSize` offsets — the format an artist is most likely to hand over.

Identical layout, changed props:

```
sheetType = Animate
sheetInfo = sprites/ellie_views.json
```

**Acceptance** as `sprite_texturepacker`. If that page passes and this one fails, the JSON shape is
wrong, not the PNG — which is exactly the discrimination the trio buys.

---

**Measured 2026-10-28:** `blip_btn`, `ambience_btn`, `fade_btn`, `stop_btn` each returned HTTP 200
with 0 page errors; `UI.audios` contains `design_blip` and `design_ambience`. 0 errors, no
`file not found`. Six files present with verified durations
(0.6 s / 20.0 s / 3.0 s and three 1.0 s word clips); the scene lists
`audios = { long = {"design_ambience"}, short = {"design_blip"} }` and the components exist under
`components/audio/audios/`. Audibility itself is not verifiable from an agent session.

## 2.8 `audio` — short and long page audio (wave 1)

**Purpose** page-level audio is a *component*, not a layer; play/stop/fade work on both the `short`
and `long` bucket.

Page-level audios (page component list):

```lua
audios = { short = { "design_blip" }, long = { "design_ambience" } }
```

created with `kwik asset link audios/short/design_blip.wav --class audio --page audio` (page-level
form, `lib/asset.lua:594`), once per file.

| z | layer | base | class | props |
|---|---|---|---|---|
| 7 | `meter` | shape `#C8A24A` | — | the bar the fade should audibly match |
| 8 | `info` | shape | `text` | file names, buckets, channels |
| 9…16 | four control pairs | shape | `button` / `text` | see below |

| control | command | actions |
|---|---|---|
| `blip` | `go_blip` | `audio.play` `_target="design_blip"` channel 1 volume 8 |
| `ambience` | `go_amb` | `audio.play` `_target="design_ambience"` channel 2 loops -1 volume 5 |
| `stop` | `go_stop` | `audio.stop` `_target="design_ambience"` |
| `fade` | `go_fade` | `audio.fadeOut` `_target="design_ambience"` duration 2000 |

**Acceptance** G5: `blip` is audibly 0.6 s and one-shot; `ambience` loops past 20 s; `fade` tapers
over ~2 s and stops; three `audio … loaded` lines and no "file not found" in the log.

---

**Measured 2026-10-28:** `replay_btn` and a tap on `sentence` both returned HTTP 200 with 0 page
errors. The replay button uses `page.reload canvas=true`, because `syncAudioText.play` calls
`obj:play()` on the *event target* and therefore only works when the sync layer itself is tapped
(plan §8b.13); per-word taps are the class's own `wordTouch`. 0 errors after `speakerIcon = true` (a false value left `talkButton` nil and
`syncSound.lua:368` raised — DESIGN-BOOK-PLAN §8b.7). The `.txt` is byte-exact per the media gate, so
`readSyncText` receives three timed words.

## 2.9 `sync` — timed text over audio (wave 1)

**Purpose** the `sync` class: a sentence where each word lights on its own timing and can be tapped
to hear just that word.

Checked-in pair (tables: `backgroundRectColor`, `fontColor`, `fontColorHi`):

```
Photoshop/biscuit_design/layers/sync/sentence.lua
Photoshop/biscuit_design/layers/sync/sentence_sync.lua
```

| z | layer | base | class |
|---|---|---|---|
| 7 | `sentence` | shape `#0E0C09` | `sync` |
| 8 / 9 | `replay_btn` / `replay_lbl` | shape | `button` / `text` |
| 10 / 11 | `wordtouch_btn` / `wordtouch_lbl` | shape | `button` / `text` |

Key props:

```
audioProps.filename   = "sync/design_sync.mp3"
textProps.sentenceDir = "sync/design_sync"
textProps.fontSize    = 40
properties.wordTouch  = true
```

Source text `App/biscuit_design/assets/audios/sync/design_sync.txt`:

```
0.0 1.0 ONE
1.0 2.0 TWO
2.0 3.0 THREE
```

Per-word clips: `audios/sync/design_sync/one.mp3`, `…/two.mp3`, `…/three.mp3`.

**Acceptance** words highlight in order over 3 s; tapping a word replays that word only; `replay`
restarts from word one. If all words light at once, the `.txt` column order is wrong — the one thing
this page is for.

---

**Measured 2026-10-28:** `play`, `pause`, `resume`, `mute` each returned HTTP 200 with 0 page errors;
no `video … not found`; `design_slate.mp4` is 6.000 s, 480×270, 30 fps, h264 (media gate). Capture:
`evidence/video.png`.

## 2.10 `video` — local mp4 (wave 2)

**Purpose** a real file on a target rect, with play/pause/resume/mute as commands.

| z | layer | base | class | props |
|---|---|---|---|---|
| 7 | `screen` | shape `#000000` | `video` | `url = videos/design_slate.mp4`, `autoPlay = false`, `loop = true`, `isLocal = true`, `keepImage = true` |
| 8…15 | four control pairs: `play`, `pause`, `resume`, `mute` | shape | `button` / `text` | |

`design_slate.mp4` carries a burnt-in timecode and frame counter, so "is it playing, is it looping,
did it resume at the right point" is answered by looking, not by trusting a log.

**Acceptance** first frame visible before play (no black gap); `pause` freezes the counter; `resume`
continues from the same frame; the loop returns to 00:00.000 at ~6 s; no `video … not found` in the
log.

---

**Measured 2026-10-28:** 0 errors, 24 frames present. The bundled default for this class is unusable
in this build (it requires `components.kwik.layer_video_png`, which does not ship), so the page uses a
checked-in class that requires `components.kwik.layer_video` — DESIGN-BOOK-PLAN §8b.5/§8b.6.

## 2.11 `video_png` — PNG sequence, no codec (wave 2)

**Purpose** the same idea without a container: a folder of numbered PNGs.

| z | layer | base | class | props |
|---|---|---|---|---|
| 7 | `screen` | shape `#000000` | `video_png` | `url = videos/design_seq`, `prefix = img`, `startIndex = "0001"`, `numOfImages = 24` |

No controls: the `video_png` player has no command surface (only `video.*` exists —
`kwik help commands`). Autoplay is the specimen; interactivity here is out of scope and recorded as
a gap in the plan's §8.

**Acceptance** the counter advances 0001 → 0024 and holds/loops per `numOfImages`. One wrong digit in
`numOfImages` shows as a stall at a specific number, which is the diagnostic.

---

## 2.12 `animation` — six animation classes (wave 2)

**Purpose** six animation classes moving at once on the same source image, so easing and duration
differences are comparable by eye.

Grid 3 × 2 of 300 × 360 cells at x = 280 / 640 / 1000, y = 680 / 1120. Each cell: one `image` layer
(`cast/ellie`, 300 × 360) + one animation class + one label.

| cell | layer | animation class | the visible difference |
|---|---|---|---|
| 1 | `a_blink` | `blink` | yScale collapses to 0.1 and back, 3 loops |
| 2 | `a_bounce` | `bounce` | translate + ease-out loop |
| 3 | `a_linear` | `linear` | x 0 → 120 px over 2 s, `inOutQuad`, reverse |
| 4 | `a_path` | `path` | follows `a_path_Path_open.json` (the CLI writes a dummy curve) |
| 5 | `a_pulse` | `pulse` | scale 1 → 1.25 → 1 |
| 6 | `a_rotation` | `rotation` | 360° loop, 3 s |
| 7+ | six control pairs: one per cell + `all` | | `animation.play` / `animation.pause` with `_target` |

**Measured 2026-10-28:** `play_btn` and `pause_btn` each returned HTTP 200 with 0 page errors, and
the generated commands resolve to real instances — `UI.animations["a_blink_blink"]` and so on, the
`<layer>_<class>` key (an earlier build passed `target = "a_blink"` and silently resolved to nil;
DESIGN-BOOK-PLAN §8b.14). Per-cell pause is bound to each cell's own tap (`go_pause_<layer>`), since
the control row only has four slots.

**Known limit:** the six classes run their **finite default loops** (blink ×3, pulse ×5, rotation ×1,
…) and then hold their end state, so after ~3 s the grid is static. `loop = 0` did not make them
continuous in this build, so the bench is a "does each class start and can it be paused" test, not a
perpetual-motion display. Left as a documented limitation rather than a guess at the loop semantics.

**Acceptance** all six move on `all`; each stops on its own `pause`; `path` actually follows a curve
(if it moves linearly the JSON was not written — which is why `a_path` gets its own `layer add
--class path`).

---

## 2.13 `interaction` — interaction classes + headless dispatch (wave 2)

**Purpose** interactive targets a machine can drive: `kwik interact send <layer>` must produce the
same behaviour as a finger.

2 × 2 grid of 440 × 340 cells at x = 400 / 880, y = 760 / 1180.

| cell | layer | class | what to try | feedback |
|---|---|---|---|---|
| 1 | `t_button` | `button` | tap | `audio.play` tick + a 1-frame flash layer |
| 2 | `t_drag` | `drag` | drag 100 px, release | `backToOrigin = true` snaps home |
| 3 | `t_scroll` | `scroll` | drag vertically over the cell | contents (a long `text` layer) scrolls, clipped |
| 4 | `t_spin` | `spin` | drag in a circle | rotation follows the finger (`maxAngle 0` = free) |

`parallax`, `pinch`, `shake`, `swipe` are one `layer add --class` each if wave 2 has room.

**Measured 2026-10-28:** `t_button`, `t_drag`, `t_scroll`, `t_spin` all returned
`ok dispatched (HTTP 200, scene:dispatchEvent:tap)` with the page booting clean.

**Acceptance** G7: `kwik interact send t_button --channel tap` returns 2xx and the tick plays;
`kwik interact sequence --file Photoshop/biscuit_design/interact/interaction.json` drives all four in
order with one action per dispatch in the simulator log. If the endpoint is not live (its SPEC says
it is under construction), the gate degrades to hand-tapping and the gap is written down, not
skipped.

---

## 2.14 `record` — the recording fixture (wave 2)

**Purpose** prove `kwik record` produces a usable mp4, from a page built to make the result
*measurable* rather than merely visible. The class on the badge is `rotation`; the page is named
after the capability it tests (§0), not after the mechanism that happens to provide the motion.

The fixture is designed so the artifact answers its own question:

- the badge turns **360° every 3000 ms**, looping — so a correct 6 s recording shows **exactly two
  full turns**;
- at 30 fps that is 30 frames per 90° — a dropped-frame stutter is visible against the paper
  background, which is why the badge is dark and the card is light;
- the rotation is continuous (no pause at the seam), so a stitched or truncated recording shows as a
  jump.

| z | layer | base | class | props |
|---|---|---|---|---|
| 7 | `badge` | image `image/biscuit` | `rotation` | 360° / 3000 ms, loop |
| 8 | `counter` | shape | `text` | `"6 s = 2 turns"`, `fontSize 26` |

Recipe (goes into `docs/DESIGN-BOOK-PLAYBOOK.md` when the page exists):

```bash
kwik run . --editor --scale 1x --http-server &
sleep 8
kwik record out/biscuit_design.mp4 --book biscuit_design --page record --seconds 6 --fps 15
ffprobe -v error -show_entries format=duration -of csv=p=0 out/biscuit_design.mp4   # ≈ 6.0
```

The mp4 is a **review artifact**, not an in-book asset: page `video` keeps playing
`design_slate.mp4`, so a fresh clone never depends on build output (plan §8 risk 6).

**Acceptance** G8: `ffprobe` duration 6.0 s ±0.3, **and** exactly two badge revolutions in the
artifact (one turn ⇒ ~3 s of frames were dropped; three turns ⇒ the page ran fast). `out/` is
git-ignored.

**Measured 2026-10-28 — it passes at 15 fps, not at 30.** `--seconds 6 --fps 15` gave **90 frames /
6.000 s**; asking for 16–30 fps delivers 88–128 frames (5.5 s down to 4.23 s) because the simulator's
capture timer caps at ~18–21 fps (DESIGN-BOOK-PLAN.md §8b.8). The two-turn fixture was then verified
on the artifact: mean |difference| from the t=0 frame is **2.2 / 2.8 / 2.1** at 0.75 / 1.5 / 2.25 s,
**0.5 at 3.0 s** (back to the starting orientation after exactly one 3000 ms turn) and **2.3 / 2.8**
during the second turn — exactly two turns in 6 s. Badge props: `duration = 3000`, `loop = 0`.

**Why `record` and not `capture`:** the CLI verb is `record` (`kwik help`); the still-capture verb is
`screenshot`. `capture` is neither, and would make the page name ambiguous about which artifact it
produces.

---

## 3. Build script — `Scripts/design_build.sh`

One idempotent script that runs §1.5 + every page's commands in order, so the book is reproducible
and reviewable as a diff.

```bash
BOOK=biscuit_design
PAGES=(thumbnailNavigation thumbnailNavigation_grid \
       group group_annotated text text_themed \
       image sprite sprite_texturepacker sprite_animate audio sync \
       video video_png animation interaction record)

$K book new $BOOK --no-layer
$K page add $BOOK "${PAGES[@]}"
furniture()     { … }        # §1.5, skipped by the nav + text pages
build_group()   { … }        # … one function per page, named after the page
for p in "${PAGES[@]}"; do "build_$p"; done
$K asset sync && $K asset check
```

Rules:
- every `layer add` passes `--x --y --size` (never rely on auto-tiling, `lib/layer_ops.lua:594`);
- the 45-cell grid on `thumbnailNavigation_grid` and the 6-cell grids on `animation`/`interaction`
  are **loops in the script**, not 45 hand-written commands;
- every page is rebuildable with `--force`; nothing is edited by hand except the checked-in
  `Photoshop/biscuit_design/` sources;
- the script prints each CLI call it runs, so its transcript is the documentation;
- the O3 decision is one variable at the top: `TEXT_TEMPLATES=on|off`, consumed by `furniture()`.

---

## 4. What is left to decide

**Settled by the owner:**

- book name `biscuit_design`;
- page naming — Kwik names, not strictly class names (§0); `sprite_texturepacker`,
  `animation`, `interaction`, `record` all stand;
- `record` vs `capture` — `record`, because that is the CLI verb;
- **O1, O2, O3 are decided by reviewing the page pairs**, not by argument. Nothing is deleted
  either way (`§0.1`).

**Operational, not design:**

1. **G0** — measure the framing (§1.1) and confirm which O1 side actually renders. `go_home` follows.
2. **Review the three pairs** and fill `Photoshop/biscuit_design/options.md`:

```markdown
| item | A | B | pick | why |
|---|---|---|---|---|
| O1 navigation | thumbnailNavigation | thumbnailNavigation_grid |  |  |
| O2 frame scope | group | group_annotated |  |  |
| O3 text colour | text | text_themed |  |  |
```

3. **Wave 2 scope** — `interaction` is specified with 4 classes; adding `parallax`/`pinch`/`shake`/
   `swipe` is four more `layer add` lines in the same grid.
