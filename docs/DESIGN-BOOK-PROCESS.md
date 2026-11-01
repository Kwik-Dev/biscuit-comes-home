# Design book — process (reusable, any project)

How to build a **design book**: a Solar2D/Kwik book whose pages are not a story but a catalogue of
the plugin's own mechanisms — sprite sheets, audio, video, animation, interaction, recording — so
each mechanism can be looked at, tested and re-used in a real book.

`docs/DESIGN-BOOK-PLAN.md` is the design record for *this* book (`biscuit_design`).
`docs/DESIGN-BOOK-PAGES.md` is its page inventory. **This file is the reusable procedure** — the
thing to copy when the next project needs its own design book.

The book in this repo is the worked example. Every number below was measured here; every trap was
paid for here (see §9).

---

## 0. What a design book is for

| it is | it is not |
| a place where each Kwik component class appears once, on purpose, at a known size | a story book with a plot |
| a test bench with evidence attached to each page | a demo reel |
| the place where plugin defects are found and written down | a place to hide a workaround |

The value of the artefact is not the pictures. It is that **every page states what it proves** and
leaves an artifact (screenshot, dispatch result, log line, mp4) that can be re-checked later.

The corollary, learned the hard way in this book: **the person who built the pages cannot be the
only person who judges them.** Every page here was "green" in the builder's own captures while
three of them were black on the screen a human was looking at. File one review issue per page —
current capture, what the page must show, known defects, a done-when list — and close it only on
evidence the builder did not produce alone (§8, §10).

---

## 1. Decide the four contracts before the first page

These are the only numbers that must never drift. Put them in one place per project (this book:
`Scripts/design_build.sh` and §1 of the plan) and never type them twice.

| contract | value used here | what breaks if it changes |
| **page frame** | 1920×1280 (1.5:1) | every layer coordinate; every PSD; every thumbnail |
| **design box** | 480×320 (page frame ÷ 4) | the plugin's page plate, the framing expectations |
| **content size** | 960×590 (editor landscape skin) | the centre offset; capture expectations |
| **scale chain** | PSD px → ×0.25 → content-centre offset | every layer's position *and* size |

Why 1920×1280 and not 1280×1920: the design book is a landscape artefact, and the plugin's
landscape editor skin declares a 960×590 window. Portrait books in the same repo keep 480×320@2×
and are unaffected.

**The scale chain, precisely** (this is the part that is easy to get wrong):

```lua
-- components/kwik/layer_image.lua, executed once at module load
local scale = kwikGlobal.scale            -- nil in a normal book → 0.25
self.imageWidth  = layerProps.width  * scale
self.imageHeight = layerProps.height * scale
mX = layerProps.x * scale + (display.contentWidth  - 480) / 2
mY = layerProps.y * scale + (display.contentHeight - 320) / 2
```

With content 960×590 and a layer authored at `x=960, y=640` that gives `mX=480, mY=295` — the
content centre. A 1920×1280 plate becomes 480×320 and sits exactly in the middle.
**That is the whole layout.** Nothing else should move the page (see §5).

---

## 2. Choose the page inventory from the plugin, not from imagination

List the component classes the plugin ships (`kwik help classes --json`), then assign one page per
class you want to prove, plus one page per design question you cannot decide in prose.

Rules that survived review here:

- **Page name = the mechanism.** `sprite`, `audio`, `video_png`, `interaction`, `record`.
  A name that describes a *story* beat (`rotation`) rots; a name that describes the *class* does not.
- **A name may be kwik-flavoured rather than a class name** (`group_annotated`, `text_themed`) when
  it says more than the class does. Prefer the reader's comprehension over the taxonomy.
- **Option pairs instead of prose decisions.** When two implementations are both defensible, ship
  both as adjacent pages (`group` / `group_annotated`, `text` / `text_themed`,
  `thumbnailNavigation` / `thumbnailNavigation_grid`) and record the pick in
  `Photoshop/<book>/options.md`. A decision that lives only in a sentence gets re-litigated.
- **One page per class is the minimum.** Two pages per class is worth it when the class has a
  second calling convention (uniform sheets vs TexturePacker vs Animate).

---

## 3. Skeleton, then gate 0

```bash
kwik book new <book>                      # or reuse the repo's scaffolding
kwik page add <book> <p1> <p2> … --no-layer
kwik layer add <layer> --x --y --width --height …
kwik layer set <layer> --class … --prop …
```

Gate 0 (do not build pages before it passes): **one page, full-bleed plate, measured centre.**

- the plate must be `480×320` in content space,
- its centre must be `display.contentWidth/2, display.contentHeight/2`,
- tolerance 2 px, measured at runtime and printed to the simulator log,
- and the claim must come from a measurement, not from reading the transform code,
- **and the page must be seen on the surface the Simulator shows** — record one second with
  `kwik record` and check the colour count of a frame; a page that is "correct" by measurement and
  black on screen is not passing gate 0.

This book's gate 0 printed the wrong number for a day because the measuring helper was wrong
(§9, defect 20). Assert the *centre*, not a corner, and print the want/actual pair.

**Keep a control.** Before trusting any capture path, run one page of the reference book
(`kwik5-sample-books`) through it on the same rig. If the control is green and yours is black, the
difference is in your book; if the control is black too, the capture path is lying. This single
experiment ended a two-day argument about a sprite sheet that had never been at fault.

---

## 4. Layer classes: the two scale traps

The plugin has two layer modules and they do **not** agree about scale.

| class | position | size | what to do |
| `components.kwik.layer_image` | ×0.25 + centre offset | ×0.25 | nothing — author in PSD px |
| `components.kwik.layer_shape` (`layer_shape.createRectangle`) | ×0.25 + offset via `app.getPosition` | **raw** | set `xScale = 0.25, yScale = 0.25` on the layer |
| generated text layers (same shape path) | ×0.25 + offset | **raw** | same |

Consequence if you don't: a `plate` authored `1920×190` renders 1920 px wide inside a 480 px design
box — four times too big, anchored at the right place, so the page looks "not centred" and
"oversized" at once. In this book **204 of 249 layers were shape layers**, so the book looked
uniformly wrong while every image layer was perfect.

The build script applies the fix after generation, so a rebuild keeps it:

```bash
python3 - <<'PY'
import glob, io
for f in glob.glob("Solar2D/App/<book>/components/*/layers/*.lua"):
    s = io.open(f, encoding="utf-8").read()
    if "layer_shape" not in s or "xScale = 1," not in s:
        continue
    s = s.replace("  xScale = 1,", "  xScale = 0.25,").replace("  yScale = 1,", "  yScale = 0.25,")
    io.open(f, "w", encoding="utf-8").write(s)
PY
```

Keep the `xScale = 1` on **image** layers: there it is a multiplier on an already-scaled size.

---

## 4a. Build-order traps: what draws last wins

Geometry was not the only thing that made pages look wrong. Four of the fixes in this book were
**ordering**, not coordinates, and none of them showed up in a per-layer review:

| trap | symptom | fix |
| every generated scene list ends with `{ bg = {} }` | the full-page background is created **last** and paints over every other layer; the page is one flat rectangle that captures "fine" | `obj:toBack()` in the background layer's `create` **and** `didShow` — the plugin does not read `layerAsBg` |
| `--class button` hit targets are filled opaque grey | 15 grey tiles cover the artwork they belong to; the page looks half-built | the build makes every layer that has a sibling `_button.lua` transparent (`fill.a = 0`, `isVisible` stays true so it still takes touches) |
| a checked-in class template is copied **after** generation | the template carries `contents = ""`, so it erases the text the CLI just wrote; layers are right, captions are blank | copy the generated `contents` into the template copy, or copy before generation |
| a fixed-geometry brief that does not fit the design box | "3 × 5 grid of 300×220 cells" is 1020×1340 on a 480×320 page; the page cannot be built as specified | compute the grid against the design box first (this book shipped 5 × 3 at 256×171) and write the arithmetic into the plan |

Rule: **assert draw order, not just coordinates.** A dump of `sceneGroup` children in order, with
`name / x / y / w / h / alpha / isVisible`, answers "what is on top" in one line and should be part
of the same gate as the centre measurement.

---

## 5. Never move the scene group — and never hide the layer you replace

The plugin already centres the page (`ApplicationUI.create` sets the group's scale and offset;
`layer_image` adds the content-centre offset to every layer). A "framing correction" that shifts
`UI.sceneGroup` after `onInit` is therefore always a second correction of a problem that does not
exist.

**The one-line defect that cost three rounds.** A `sprite`/`spritesheet` class that hides its own
`target` — `target.alpha = 0` — blacked out the **entire Simulator surface** in this book. Not the
sprite, the whole page: furniture, text, buttons, everything. The same class with that line removed
recorded **703 colours** instead of **1**. The plugin's own `layer_spritesheet` never hides its
target; that is the only structural difference from the reference book, and it survived four
rewrites because it looked like ordinary housekeeping.

Rules that follow:

- **Do not hide or move the base layer a runtime class replaces.** Put the runtime object in front
  of it instead.
- An offscreen capture can succeed while the on-screen surface is black: `display.save(group) `
  renders the group, not the surface. A black surface with a valid group capture means "something is
  suppressing the surface", not "the capture path is broken".
- When a page is black but its object dump is correct, suspect an alpha/visibility line before you
  suspect the asset, the class, the config or the plugin. Bisect by deleting one assignment at a
  time and re-reading the recorder colour count.

If you want a guarantee of position, **measure and print — do not move**:

```lua
-- (0,0) of a display object whose anchor is 0.5 IS its centre in content space
local cx, cy = plate:localToContent(0, 0)
local want_x, want_y = display.contentWidth/2, display.contentHeight/2
print(("[framing:%s] centre %.1f,%.1f (want %.1f,%.1f) %s"):format(
  UI.page, cx, cy, want_x, want_y, (math.abs(cx-want_x) <= 2 and math.abs(cy-want_y) <= 2) and "PASS" or "FAIL"))
```

Do **not** average `localToContent(0,0)` with `localToContent(w,h)` — for an anchor-0.5 object the
first is the centre and the second is centre + (w,h), so the average is centre + (w/2, h/2). That
single mistake shifted every page up-left by a quarter page and still printed `PASS`, because the
helper measured the same wrong thing before and after the shift.

---

## 6. The benches

| bench | what it must show | how to prove it |
| sprite / sprite_texturepacker / sprite_animate | the sheet contract actually composites | recorder colour count **and** a page-group capture — **§6a** |
| audio / sync | one-shot, loop, fade; word timing | dispatch 200 + `UI.audios` entries + file durations |
| video / video_png | playback controls; frame player | `video`: a human in a production build; `video_png`: recorder + page capture — **§6b** |
| image / group / text | asset reuse, frame membership, palette | capture + member lists from the log |
| animation / interaction | six classes move; one action per dispatch | simulator log lines, one per dispatch |
| record | the recorder holds its duration | `ffprobe` duration ±0.3 s and frame differencing for the expected turns |

Media is generated, never downloaded ad hoc: one script for images/sheets, one for audio/video, both
with a `--check` mode and pinned hashes, so "the artifact is current" is a command, not an opinion.

**Capture after the fade, not after the load.** A capture at 700 ms photographs the page before a
class that delays itself has drawn: this book's `sync` row fades in over 1000 ms after a 1000 ms
delay, so the capture looked like "the word row is missing" when it was simply early. Give the page
1600 ms, and if a bench animates itself, capture a frame you can predict.

The two benches that fail, and fail in ways that are not obvious, have sections of their own:
**§6a spritesheets** (the construction that works, the five ways the first implementation got
it wrong, and the fallback) and **§6b video** (the mp4 bench and the PNG-sequence bench are
different mechanisms and must not share an implementation). Do not improvise either.

---

## 6a. The spritesheet bench — the construction that works, and the five ways it failed

This bench looks like the simplest one and was the only one that had to be rebuilt four times. The
first implementation failed in exactly five ways; read them before writing a line.

**What the first attempt did (all wrong)**

1. It **hand-wrote a runtime class** that created its own `display.newGroup`, inserted it into
   `sceneGroup`, keyed it as `"<target>_sheet"`, and hid the base layer with `target.alpha = 0`.
   The `alpha = 0` line blacked out the **entire page surface** — furniture, text, buttons — while a
   page-group capture still rendered at 6153 colours. Removing only that line gave **703 colours**.
2. It **delegated the `video_png` bench to the mp4 player**, which crashed in production on
   `layer_video.lua:6: attempt to get length of field 'singleNames' (a nil value)` — this plugin
   build ships neither `layer_video_png` nor `movieclip_player` (see §6b).
3. It closed issues on **one capture path** (the offscreen group capture), which is the one path that
   succeeds when the screen is broken (§8).
4. It **re-implemented** what the plugin already ships (`components.kwik.layer_spritesheet`), so
   every later diff against the reference book was comparing the wrong halves.
5. It trusted the page brief's geometry (a 3 × 5 grid of 300 × 220 cells = 1020 × 1340 on a 480 × 320
   page) instead of computing against the design box.

**The construction to copy — the reference book's layer, verbatim**

`~/GitHub/kwik5-sample-books/Solar2D/App/replacement/components/sprite/layers/ellipse_0_sprite.lua`:

```lua
-- 1. build `options` at MODULE LOAD, one branch per contract
if sheetType == "TexturePacker" then
  options = { frames = require("App."..book..".assets."..sheetInfo):gsub("/", ".") }
elseif sheetType == "Animate" then
  -- decode the JSON and map frame/spriteSourceSize into the eight keys below
else
  options = { width = w, height = h, numFrames = n,
              sheetContentWidth = sw, sheetContentHeight = sh }
end

-- 2. one sheet, resource-relative
M.sheet = graphics.newImageSheet("App/"..M.book.."/assets/"..properties.filename,
                                 system.ResourceDirectory, options)

-- 3. let the plugin do the rest: newSprite, position from `target`, scale, play, insert
return require("components.kwik.layer_spritesheet").set(M)
```

What the plugin's class then relies on, and what your generated layer must therefore provide:

- **the target layer exists in `sceneGroup` before the class runs**, named exactly as `properties.target`;
- **`layerProps.imageWidth` / `imageHeight` are set statically** (design px), so the sprite is scaled
  to the stage rect — this book: a 320 × 480 frame drawn at **90 × 135**;
- **`sequenceData`** is a list of `{ name, start, count, time, loopCount, loopDirection }` or
  `{ name, frames = {…}, time, … }`;
- the frame table carries all eight keys — `x, y, width, height, sourceX, sourceY, sourceWidth,
  sourceHeight`. A uniform grid needs no table, just `width/height/numFrames/sheetContent*`.

**Never** create a group around the sprite, hide the target, key the sheet in `sceneGroup`, or
re-position it with a timer. If your pages need a position the plugin does not give you, fix the
*generated layer's* `mX/mY`/`imageWidth` — not the runtime.

**If `display.newSprite` still does not surface in that book** (it did not here, even with the
reference class, the reference sheet and the reference config — while the reference *page* in its own
book drew fine): draw the frames as images and keep the contract **asserted**, not assumed:

- crop each frame to a PNG at build time from the same frame table (`design_sheets.py --frames`);
- play them with `display.newImageRect` + a timer (1200 ms/frame), `play` / `pause` / `setFrame`,
  registering the player as `sceneGroup["<target>_sprite"]` so the page's commands still work;
- print the contract you read: `[sprite:uniform-sized] contract … frames=8 sheet=1280x960`;
- say so on the page: *"frames drawn as images: display.newSprite does not surface (recorder 1 colour
  vs 463 on this path)"*.

**Verification, in this order** (a pass is two independent paths, §8):

1. `kwik record` 1 s, colour count of frame 4 — **≥ 400** on each of the three benches
   (703 / 715 / 692 here). `1 colour` means the surface is black, whatever the page group says.
2. `display.save(UI.sceneGroup)` — the frame is visible inside the stage rect.
3. dispatch a view button, confirm the frame index changes (log or dump), not just "200 OK".
4. `0` Lua errors and `framing … PASS (0.0,0.0 px)`.

---

## 6b. The two video benches are different mechanisms — never one implementation

| | `video` | `video_png` |
| what plays | an mp4 through the plugin's native video component | a numbered PNG sequence through a frame player |
| asset | `assets/videos/<name>.mp4` | `assets/videos/<seq>/img0001..NNNN.png` |
| visible in the editor | **no** — `turnOffNativeVideo = true` by design | yes |
| visible in any capture | **no** — the video surface does not composite into `display.save` or `kwik record` on this rig (the reference book behaves identically) | yes |
| how it can be judged | a human, in a **production** build (`env.mode = "production"`, `turnOffNativeVideo = false`) | recorder colour count + a page-group capture showing a frame |

**Do not delegate one to the other.** Doing so produced the only production-mode crash in this book
(`singleNames` nil, above). If the plugin in that repo has no `layer_video_png`, write the frame
player in the book's own class — 30 lines, and it is testable.

**`video_png`, concretely** (this is the version that works):

- frames are `img0001.png …` zero-padded to 4, count taken **from the folder**, not from a constant;
- each frame is 480 × 270 (design box × 4 at 1920 × 1280 / 480 × 320), drawn into a **240 × 135** box;
- timer at 12 fps → the 24-frame slate runs 2 s; `UI.videos[name]` registers the player;
- the screen layer publishes `imageWidth/imageHeight` so the player knows its rect;
- the mp4 and the PNG sequence must show the same thing (this book: a burnt-in timecode slate), so a
  reviewer can tell which mechanism they are looking at.

**Media rules that save a debugging round**

- mp4: h264, `yuv420p`, **even** width/height, `-movflags +faststart`; match the reference's container
  and codec before touching any page (`ffprobe -show_streams`). A missing audio track is not a
  blocker; a black frame or an odd size is.
- durations come from `ffprobe`, never from the manifest, and the catalogue (`kwik asset html`,
  §10.6) shows them all on one page.
- the sequence must exist **before** the page is built: the player derives its frame count from
  `#files`, so a half-copied folder yields a player that silently plays one frame.

**Verification for `video`** is a sentence, not a number: *"played in a production build on
<date>, <duration> s, controls responded"* — recorded in the issue by the person who watched it.
Claiming a pass from a grey rectangle is how a page ships broken.

---

## 7. Gates as a table, written before the work

This book used G0–G9. The shape is reusable even if the contents change:

| gate | condition | why it is a gate |
| G0 | plate centred, 480×320, measured | everything downstream depends on the design box |
| G1 | gate 0 plus the first real page boots with 0 errors | proves the pipeline, not just the plugin |
| G2 | artwork regenerated at the new sizes, hashes pinned | stops "it looked fine at the old size" |
| G3 | every page dispatches, 0 errors | proves the scene graph exists |
| G4 | the sprite/asset class actually composites **on the surface the Simulator shows** | the one that usually fails; a group capture is not a pass (§8) |
| G5 | audio loads, no `file not found` | catches path doubling |
| G6 | one asset / one module / one class reused N times | proves reuse, not repetition |
| G7 | one interaction per page returns 2xx | proves input wiring |
| G8 | recorder artifact has the promised duration | proves the artifact, not the button |
| G9 | option pairs live, picks recorded | prevents decisions from evaporating |

**Write the number into the gate row, and update the row when the answer changes.** A gate table
that says `pass` while the evidence says otherwise is the defect that an external audit will find
first.

---

## 8. Evidence that is actually evidence

Four levels, weakest first — and each one lies in its own way.

1. **Dispatch** — `kwik interact send <layer>` returns 2xx and the log shows one action. Proves the
   object exists and is wired. Proves nothing about pixels.
2. **`kwik screenshot` / `kwik record` of the window** — in editor mode this photographs the Kwik
   **editor viewport** (card gradient + the green box), not the page; it also returned a
   **byte-identical PNG across a restart and a 204-layer change**, and the reference book's own page
   records 61 colours with its sprite visible only in another path. Treat it as illustration.
3. **`display.save(UI.sceneGroup)`** — renders the group **offscreen**. It succeeds precisely when
   the on-screen surface is broken: this book's sprite pages captured 6153 colours here while the
   Simulator showed black. Useful for "is the object correct", useless for "is the page visible".
4. **`display.save(display.getCurrentStage())` + a recorder frame** — the surface the user sees. These
   two agreeing is the closest a machine gets. Neither shows native video, and the group capture
   above is not evidence against them.

**The rule that matters:** an issue closes on **two independent paths**, and a human eye outranks
both. "Recorder says 1 colour, group capture says 6153" is a finding, not a contradiction: it names
the layer of the stack that is broken. Write the colour count and the path in every claim;
`1 colour, mean 0.0` is a fact, "looks black" is not.

Record per page: dispatch result, framing line, colour count **with its capture path**, and — where
the page matters — the recorded clip. A table of colour counts from one path is how three black
pages got closed as fixed.

---

## 9. Defect register to carry into the next project

Reproduced here; each has a workaround in the build. Check them first when a new design book
misbehaves.

| # | defect | symptom | workaround |
| 22 | every generated scene list ends `{ bg = {} }` | the background is created last and paints over the page; it captures "fine" and is empty | `obj:toBack()` in `create` and `didShow` |
| 23 | `--class button` hit targets are opaque grey | 15 grey tiles over the artwork; page looks half-built | make layers with a sibling `_button.lua` fill-alpha 0 (55 of them here) |
| 24 | a checked-in class template is copied after generation | the template's `contents = ""` erases the text; layers right, captions blank | carry the generated `contents` across, or copy before generation |
| 25 | a runtime class hides its own target (`target.alpha = 0`) | the **whole surface** goes black — furniture, text, buttons — while a group capture still renders (6153 colours) | never hide the layer being replaced; put the runtime object in front |
| 26 | a frame layer in design px feeds a class that divides by two (`target.x - target.width/2`) | objects lay out from a negative coordinate: `sync` words started at x = −220 | author such frames in content px (350×75, not 1400×300) |
| 27 | capture fires before a delayed/faded class draws | "the row is missing" when it was simply early | capture at ≥1600 ms, or after the page's own delay |
| 20 | a framing helper that averages origin with (w,h) | every page shifted up-left by a quarter page, log still says PASS | measure `localToContent(0,0)` only; never move the group |
| 21 | `layer_shape` scales position but not size | every rectangle 4× too big; page looks oversized and off-centre | `xScale/yScale = 0.25` on shape layers |
| 16 | `display.newSprite` / `graphics.newImageSheet` does not surface in this book | page live (dispatch 200, framing PASS, group capture fine) but the screen is black | draw the frames as images, keep the sheet contract asserted (§6) |
| 19 | hiding a base layer to "replace" it | copied-class / `onInit` objects were not composited either | see 25 — the real cause was the hide |
| — | `kwik page add --force` replaces every named page | other pages become `layers = { }` and capture black | create only missing pages |
| — | `syncSound` doubles the `sync/` segment | `Cannot create path …/sync/sync/…`, no audio | mirror the clips where the loader looks |
| — | `kwik record` cannot hold >~20 fps | delivered duration = frames/fps, not `--seconds` | record at 15 fps and assert the duration |
| — | a `group` resolves members by name at create time | `## error layer not found`, panels silently outside | create members first; match names exactly |
| — | `kwik screenshot` / `record` photograph the editor viewport | captures do not match what the Simulator shows | capture the stage in-app (`§8`), or fix the tool |
| — | `lib.shell.available` probes `<name> --version` | `ffmpeg`/`ffprobe` false negatives, durations silently dropped | `lib.shell.which(name)` (fixed in the CLI, 2026-10-30) |

**Rule:** when a defect is found, it goes in the plan's §8b *with the experiments that ruled out
the alternatives*, and the gate row that depended on it is downgraded the same day. The next
project inherits the list and starts from the workarounds, not from the discovery.

---

## 10. Porting to a new project — checklist

1. Copy the two scripts (`design_build.sh`, `design_media.py` / `design_sheets.py`) and change the
   book name, page list and asset roots. Do not copy `Photoshop/<book>` wholesale.
2. Re-derive the page frame for the new project (landscape or portrait) and **recompute** the
   design box and content size. Do not inherit 1920×1280 by habit.
3. Re-read the plugin's `layer_image` and `layer_shape` in *that* repo before trusting the scale
   chain; these modules are not versioned together.
4. Run gate 0 on one page: plate size, centre, 0.0 px — **and one recorder frame with more than a
   handful of colours**.
5. Apply the shape-layer scale rule and confirm with a dump (`name, x, y, w, h, scale`), not by eye.
6. Run `kwik asset html <book>` and read the catalogue: a sheet that is not the size you think, a
   PNG with one colour or an audio file of the wrong duration shows up there before any page does.
7. Write the gate table with numbers first, then build the pages.
8. Build one bench end to end (dispatch → stage capture → recorder frame) **and put the same page
   from the reference book through the same three steps as a control** before building seventeen.
9. When a bench misbehaves, substitute the reference book's own asset for yours *first*: if the
   symptom survives, the asset is innocent and the page is at fault (this cost three rounds over a
   sprite sheet that was never wrong).
10. Only then generate option pairs, media and the recorder artifact — and file the per-page
    review issues as you go, not at the end.

---

## 11. What this cost (for planning the next one)

| | |
| goal duration | 1 h 48 m active, 4.4 M tokens, 10/10 tasks |
| after the goal | ~40 min for the two layout defects (§9 rows 20–21); ~3 h for the review campaign that followed |
| review campaign | **18 issues, 18 closed** — every page reviewed with measured before/after; `video` verified on screen in a production run (`evidence/video-production.md`), the `interaction` red outline shown to be editor chrome only (`evidence/interaction-production.md`) |
| pages | 17 across 8 component classes + 3 option pairs |
| layers | 249 (45 image, 204 shape) |
| the expensive part | not the pages — the evidence pipeline, the two scale traps, and one `alpha = 0` |

Plan for the traps, not for the pages. The pages are generated; the traps are where the days go. And
budget for the review: the builder's own captures agreed with each other and were wrong three times
in a row, while one control page from the reference book settled it in minutes.
