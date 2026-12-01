# Handoff — finish the video book

**Goal:** render the nine remaining pages and get them playing in the
`biscuit-video` Kwik book, at the same quality as the cover.

**State when this was written:** one clip is finished and playing end-to-end
(`biscuit-comes-home`). Nine pages have their scene, layers, background plate and
poster generated, and show their art as a still. Nothing is committed — the tree
is `feat/panel-thumbnails`, and commits go through `but` (see AGENTS.md).

---

## 1. The one command that does a page

```bash
cd ~/workspace/kwik/biscuit-comes-home
Scripts/render_local.py --list                      # what's done / pending
Scripts/render_local.py --page bath-time            # render + encode one page
Scripts/render_local.py --all-pending                # the other nine
python3 Scripts/video_stories.py --app                # regenerate the book
```

`render_local.py` queues the job, waits, copies the take into
`out/<slug>/raw/<stamp>.mp4`, promotes it to `out/<slug>/clip.mp4`, writes
`meta.json`, then encodes `clip.ogv`.

**Order matters and the tooling enforces it.** `video_stories.py --app` refuses
to run when `clip.ogv` is older than `clip.mp4`. Do not skip the encode step; that
exact mistake shipped a stale clip twice during the last session.

Then relaunch the Simulator (§5) and look at the page.

---

## 2. Render profile that works on this machine

`scripts/video_stories.py` emits request bodies for **delivery** (wan22-5b,
1280×720, 97 frames, 30 steps). Those are wrong here. `render_local.py` overrides
them with the measured-good MPS profile:

| | |
|---|---|
| model | `wan22-14b-i2v` (**not** `wan22-5b`) |
| canvas | 512 × 288 (16:9) |
| frames | 25 @ 16 fps = 1.56 s |
| steps | 4, `speed_profile: lightx2v-4` |
| time | ~100 s per clip (35 s sampling + model reload) |

**Why not wan22-5b:** on this box it produces black frames at 1280×720 and noise
at 512×288 — plain decode, tiled decode, i2v and t2v all fail. Evidence and
numbers: `docs/VIDEO-PRODUCTION.md` §4b. The 14B i2v works and is what every
successful clip so far used. Its Lightning LoRAs (`wan22-i2v-lightx2v-high/-low`)
are installed.

If you want longer clips, 81 frames is the 14B ceiling (5.06 s at 16 fps ≈ 3.2 min
per clip). 25 frames is deliberate: it is the cheap iteration size.

---

## 3. Folder contract

```
out/<slug>/
  raw/<stamp>.mp4        every take, verbatim, never overwritten
  clip.mp4               the chosen take  (render_local.py promotes it)
  clip.ogv               what the book plays
  alpha/clip.{webm,mov}  keyed deliverables, only for chroma takes
  meta.json              batch id, model, steps, canvas, frames, keyed colour

Solar2D/App/biscuit-video/          (all generated; never hand-edit)
  <slug>.lua                        one scene per page turn
  components/<slug>/layers/<slug>_bg.lua, <slug>_video.lua, <slug>_video_ogv.lua
  assets/images/<slug>/<slug>_bg@4x.png       1920×1280 plate (+@2x,+1x)
  assets/images/<slug>/<slug>_video.png       960×540 poster (RGBA if keyed)
  assets/videos/<slug>.ogv
  index.lua                         reading order
```

Page **ids stay `p1`…`p8`/`back`** in `book.fountain` — they are load-bearing for
the *other* pipeline (`Photoshop/biscuit/p1/`, PSD YAMLs, md5 provenance,
`build_book.sh`). The slug is added beside the id in `Scripts/book.video.yaml`:

```yaml
  - id: p2
    name: biscuit-bounds-out
```

| id | slug |
|---|---|
| cover | `biscuit-comes-home` |
| p1 | `ellie-picks-wildflowers` |
| p2 | `biscuit-bounds-out` |
| p3 | `dad-in-the-doorway` |
| p4 | `chalk-path-chase` |
| p5 | `muddy-little-stranger` |
| p6 | `bath-time` |
| p7 | `bread-and-honey` |
| p8 | `asleep-at-the-foot` |
| back | `the-empty-path` |

---

## 4. Keying: only where it earns its keep

Default is a **plate-based take** (image-to-video from the page's own frame): the
art is inside the clip, nothing needs keying, and the poster matches.

A **chroma take** (`--chroma`) is only needed when the cast must composite over a
plate that moves separately. Then:

1. add the page to `keyed_clips:` in `book.video.yaml` →
   ```yaml
   keyed_clips:
     biscuit-comes-home: "#00B140"
     ellie-picks-wildflowers: "#00B140"     # example
   ```
2. `video_stories.py --app` reads that to emit `chromaEffect`/`chromaColor`/
   `chromaTolerance` on the class instance **and** to key the poster from the
   clip's own first frame.

Note the built-in `filter.chromaKey` is useless here: it exposes no `vertexData`
and uniforms are "forthcoming" in Solar2D, so it keys whole frames out with its
own defaults. `custom/components/ogv.lua` therefore defines its own
`filter.custom.ogvChromaKey` kernel (4 scalars through `CoronaVertexUserData`,
soft edge, despill). Do not swap it back.

Pages `p1`–`p3` are the only ones with a **character-free plate**
(`Mode: layered` in `page.model.md`); `cover`, `p4`–`p8`, `back` are single
renders, so their backdrop is their own art (or cream paper when the page has a
clip and no plate).

---

## 5. Verifying without screen recording

Screen capture is blocked on this machine (`screencapture` → "could not create
image from display"), so verify with `display.save`, which writes a PNG the agent
can read:

- temporarily add to the generated class instance:
  ```lua
  debug    = true,
  capture  = "check.png",
  ```
  (`--app` drops both; they are debug-only properties)
- launch: `/Applications/Corona/Corona Simulator.app/Contents/MacOS/Corona Simulator "$PWD/Solar2D"`
- the PNG lands in
  `~/Library/Application Support/Corona Simulator/Solar2D-25A024ACB0E7C931BC3D57FD948681E7/Documents/`
- `custom/components/ogv.lua` also appends to `/tmp/ogv.log` when `debug = true`.

**Console output has no log file.** The only way to see Lua errors is to hook
them yourself; this is what found every real bug last session:

```lua
Runtime:addEventListener("unhandledError", function(e)
  local f = io.open("/tmp/kwik_probe.log", "a")
  if f then f:write(tostring(e.errorMessage or e) .. "\n") f:close() end
end)
```

Put it at the top of `Solar2D/main.lua`, run, read `/tmp/kwik_probe.log`, then
remove it.

Run mode: `env.mode = "development"` shows the Kwik editor UI + the page (what
you want to look at); `"production"` is page-only. `env.book = "biscuit-video"`,
`env.page = "<slug>"` in `Solar2D/main.lua`.

---

## 6. plugin.movie facts that cost hours — do not re-derive

| fact | consequence |
|---|---|
| writes `yuv420p` H.264 only, **no alpha** | transparency = chroma take + runtime key |
| wants a **resource-relative** filename | passing an absolute path fails with `attempt to index a nil value` |
| `stop()` **rewinds in place** (after the fix) | `stop()` + `play()` is a rewind; no duplicate file, no teardown. On the *marketplace* build `stop()` still frees the decoder and `play()` afterwards crashes — check which dylib is installed (below) |
| `currentTime` **is** media time (sum of the `update()` deltas) | it only looks like a wall clock if `update()` is driven from two places at once — watch for that when using `newMovieRect`, which installs its own updater |
| `update()` decodes **one frame per call** | pace it to `1000/fps` or the clip runs ~4× fast |
| `newMovieRect()` returned an inert object (nil `.texture`, no parent) inside a Kwik layer | observed while the plugin wasn't actually loaded; the class still uses the DIY path (`newMovieTexture()` + its own `display.newImageRect`) because that is what is proven to work |
| the Simulator needs the `build.settings` declaration | **false** (Simulator 3.0.0 / build 2026.3736, measured 2026-12-01). Four states, same book: no dylib → `require` fails; a **770,584 B** dylib → `require` fails too; a **822,432 B** dylib → works, **declaration or not**; declared → the Simulator installs `901,136 B`/2022-05-08 and `require` works. The declaration is a way to get a binary installed, not the thing that makes it load — and the binary it installs is the broken one. The *"plugin.movie is not configured in build.settings"* warning appears in every one of those states, including the working ones, so it diagnoses nothing |

The class also keeps `trace()` **above** `buildControls()` — it was a nil global
inside the tap listener, which silently broke every button.

**Which plugin binary the book uses.** `Solar2D/build.settings` **does not** declare
`plugin.movie`, deliberately: declaring it makes the Simulator install the
marketplace build over whatever is there (`901136 B`, dated `2022-05-08`) — the one
without `1b506d1 stop() rewinds in place`, so the rewind buttons crash. Install the
fixed binary by hand instead:

```bash
cp ~/GitHub/plugin_movie/dist/mac/plugin_movie.dylib \
   "$HOME/Library/Application Support/Corona/Simulator/Plugins/"
stat -f '%z %Sm' "$HOME/Library/Application Support/Corona/Simulator/Plugins/plugin_movie.dylib"
# want: 822432 … 2026-11-25     broken: 901136 … 2022-05-08     does not load: 770584
```

That dylib alone is enough — the `plugin.movie/` directory beside it (the plugin's
`data.tgz`) is optional, also measured. A machine that has never had the binary gets
`[ogv] ERROR: plugin.movie is NOT loaded … no transport bar` once per run instead of
a silent poster.

Publishing the fixed plugin is still the real close: until then every machine that
clones the book needs the `cp` above.


---

## 7. Gates before you call it done

```bash
python3 Scripts/video_stories.py --check     # generated tree matches the sources
Scripts/build_book.sh --check                # whole page pipeline still green
Scripts/render_local.py --list               # 10/10 done
```

Then look at the book: all ten pages should play, the transport bar should react
(restart, pause, stop, rewind), and no page should show green.

Before blaming the class for anything, confirm which plugin binary is in play —
the marketplace build behaves differently:

```bash
stat -f '%z %Sm' "$HOME/Library/Application Support/Corona/Simulator/Plugins/plugin_movie.dylib"
#   822,432 bytes  = the fixed local build (§6)
#   901,136 bytes  = the 2022 marketplace build (crashes on rewind)
```

## 8. Known gaps, in the order I would take them

1. **Nine renders.** ~100 s each ⇒ ~15 min, plus encoding (~2 s each).
2. **`to_ogv.py` still keys off flat `out/*.mp4`** for its `all` subcommand;
   `render_local.py` calls it per page so this doesn't block, but tidying `all`
   is a 5-line change.
3. **The cover clip is 512×288 shown at 480×270** — downscaled, so it's soft.
   A 960×544 render (~4× the sampling time) is the fix if it matters.
4. **This repo is uncommitted.** `Scripts/{book.video.yaml,to_ogv.py,
   video_stories.py,render_local.py}`, `Solar2D/custom/components/ogv.lua`,
   `Solar2D/App/biscuit-video/**`, `Solar2D/main.lua`, `Solar2D/build.settings`,
   `docs/VIDEO-*.md` are new or modified; commits go through `but`.
   The plugin fix **is** committed and pushed, on `feature/macos-ios` of
   `~/GitHub/plugin_movie` (`1b506d1`), with `main` merged locally but unpushed
   (direct push to `main` is blocked in this harness).
5. **Upstream plugin issues worth filing**: no `seek()` (only a full rewind), and
   `newMovieTexture()` returning nil for a path already opened. The `stop()` /
   replay bug is fixed locally — see §6 and the `feature/macos-ios` branch of
   `~/GitHub/plugin_movie` (commit "stop() rewinds in place").

## 9. Where the reasoning lives

- `docs/VIDEO-PRODUCTION.md` — why there is no alpha, the chroma contract, the
  measured render numbers (§4b), the Solar2D/plugin.movie integration (§5b).
- `Scripts/book.video.yaml` — the ten beats, camera moves, chroma config,
  `keyed_clips`, model/canvas defaults.
- `Solar2D/custom/components/ogv.lua` — the class: path resolution, chroma
  kernel, paced decoder, transport bar, teardown.
- `~/GitHub/plugin_movie` (`feature/macos-ios`) — the plugin itself. The `stop()`
  rewinds fix is `1b506d1`; build with `./mac/build.sh`, which also copies the
  dylib into the Simulator's `Plugins/`.

---

## 11. Splitting a page into one layer per character

`bath-time` (p6) ships as a *test page* that stacks three keyed clips instead of
one, to prove a page can be cut by character:

| layer | shot | sprite placement on the 512×288 plate | encoded size |
|---|---|---|---|
| `bath-biscuit` | `chroma_bath_biscuit` | x 0.52, y 0.68, h 0.26 | 96 × 84 |
| `bath-ellie` | `chroma_bath_ellie` | x 0.18, y 0.50, h 0.55 | 100 × 158 |
| `bath-dad` | `chroma_bath_dad` | x 0.76, y 0.52, h 0.60 | 110 × 236 |

The three placements are copied from `chroma_bath_splash`, so the layers
reconstruct that frame exactly — but each character now has its own clip, so it
can be timed, scaled or muted independently. The compositions are authored in
`Scripts/book.video.yaml`:

* `chroma_shots` holds the three shots, each with **one** sprite. The `out_slug`
  key sends a shot to its own `out/<out_slug>/`, so a split take can never
  overwrite the page take it was cut from (`Scripts/render_local.py`).
* `test_pages` declares the page that stacks them; `Scripts/video_stories.py`
  emits `<page>.lua` with one `ogv` layer per entry, plus a poster and a keyed
  class file for each, and copies `out/<slug>/clip.ogv` to
  `assets/videos/<slug>.ogv`.

```bash
Scripts/video_stories.py --frames        # builds frames/chroma_bath_*.png
Scripts/render_local.py --shot chroma_bath_biscuit --promote   # ×3
Scripts/chroma_key.py probe out/bath-biscuit/clip.mp4 --color '#00B140'
Scripts/video_stories.py --app
```

Verified in the Simulator at `env.page = "bath-time-test"`: three separate
`plugin.movie` textures, all keyed, on the page backdrop —
`docs/evidence/video-book/bath-time-test-three-layers.png`. Purity `1.000` on
all three takes; the three gates stay green.

### Why the layers are cropped (and why not for file size)

A character occupies 3–13 % of the 512×288 chroma canvas, so each layer shipped
590 KB of nearly-empty texture. `crop: {x, y, w, h}` on a shot (in the clip's
own pixels, ≥10 px green margin, even origin/size for 4:2:0) makes
`render_local.py --shot … --promote` encode `clip.ogv` down to that box.
`clip.mp4` stays full canvas, so `--shot … --reencode` re-crops with no render.

| | three layers, full canvas | cropped | |
|---|---|---|---|
| texture memory | 1.69 MB | 195 KB | 8.9× |
| pixels composited/frame | 442,368 | 49,824 | 8.9× |
| texture upload @16 fps | 27.0 MB/s | 3.0 MB/s | 8.9× |
| file bytes | 101 KB | 111 KB | **+10 %** |

So the crop buys memory and per-frame upload, **not** file size: the flat field
is the cheapest thing in a Theora frame, and cropping it raises bits per
remaining pixel. Do not crop for size — drop `--video-q` from 7 to 5 instead.

Consequences worth knowing:

* The page layer is no longer 16:9. `ogv.lua` grows an `aspect` property
  (default 16:9, unchanged for page takes) and the generated layer carries
  `aspect` + its own `width`/`height`/`x`/`y`.
* The ogv class takes its geometry from the *poster object*, so the cropped
  poster layer is positioned too (`px, py = display.contentCenterX + dx, …`);
  centre-positioning stacked all three layers on one spot (verified).

Worth knowing: the class's transport bar renders once per video layer, so a
stacked page shows three of them, one under each character. `buildControls`
sizes one row of four buttons, and it used to let that row overflow a narrow
layer: on a 480-wide page take it always fit, but on a ~100-wide cropped layer
the glyphs were drawn outside the plate — the single touch target — so buttons 1
and 4 were visible and dead, and on a stacked page one layer's plate covered its
neighbour's. The bar now shrinks to fit the layer's box (17.8–20.4 units here
instead of 26), so every glyph sits inside its own hit area and the three bars
no longer overlap.

### The cropped book: `biscuit-video-cropped`

`biscuit-video` stays the full-canvas build (one take per page). The split work
also emits a second Kwik book of the same pages, each page a stack of
per-character layers encoded down to that character's box:

```
Solar2D/App/biscuit-video-cropped/
  index.lua                      9 pages (the-empty-path has no cast → no layers)
  <page>.lua                     bg + one layer per character in the page
  components/<page>/layers/<slug>_video_ogv.lua   geometry + aspect per layer
  assets/videos/<slug>.ogv       one .ogv per layer
  assets/images/<slug>/<slug>_video.png           keyed poster at the crop aspect
```

Run it the same way as the other book — only `env.book` changes:

```lua
env.book = "biscuit-video-cropped"
env.page = "bath-time"          -- any page from its index.lua
env.mode = "production"
```

```bash
Scripts/video_stories.py --app           # emits BOTH books
"$HOME/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik" run .   # Simulator
```

Captures: `docs/evidence/video-book/cropped/*.jpg`.
Layers, geometry and controls follow §11: `aspect` is the crop's own w/h, the
movie takes its box from the poster layer, and **every layer carries its own
four-button transport bar** (emitted with `compactControls = true`, so the plate
hugs the button row instead of spanning the layer). Under `controls: per_page`
only the first layer carries one, with `stackSync = true`, and the rest are
emitted with `controls = false`.

**Texture memory, measured (`w*h*4` per layer):**

| page | layers | cropped | vs one 512×288 take (0.56 MB) |
|---|---|---|---|
| ellie-picks-wildflowers | 1 | 0.041 MB | 14× less |
| asleep-at-the-foot | 2 | 0.088 MB | 6× less |
| bath-time | 3 | 0.190 MB | 3× less |
| biscuit-comes-home | 2 | 0.332 MB | 1.7× less |
| biscuit-bounds-out | 2 | 0.375 MB | 1.5× less |
| bread-and-honey | 3 | 0.452 MB | 1.2× less |
| dad-in-the-doorway | 3 | 0.690 MB | 1.2× **more** |
| chalk-path-chase | 2 | 0.735 MB | 1.3× **more** |
| muddy-little-stranger | 3 | 1.246 MB | 2.2× **more** |

Book total **4.15 MB** against **1.69 MB** for three full-canvas 512×288 layers
(2.46×). The crop only pays where the characters are small and far apart; when
three characters each cover most of the canvas (muddy-little-stranger), three
crops cost more than three full frames. Crop for independence — different timing,
scale or mute per character — not for memory.

**Known defects in this build (reported, not papered over):**

* `bread-and-honey`: the per-character takes re-invented siblings. The biscuit
  take draws two or three puppies and the ellie take draws an extra man, so the
  page shows duplicated cast (`docs/evidence/video-book/cropped/bread-and-honey.jpg`).
  Purity is 1.000 — the field is clean — the *content* is wrong. Fix by
  re-rendering `chroma_split_bread-and-honey_{biscuit,dad,ellie}` (the duplicate
  clause is already in `negative_prompt`); do not ship this page as is.
* Three takes sit under the purity gate on `purity_min` while their median is
  1.000: `split-dad-in-the-doorway-ellie` 0.823, `split-muddy-little-stranger-ellie`
  0.875, `split-muddy-little-stranger-biscuit` 0.740. Cause is geometric, not a
  green fringe: those characters fill their crop, and the probe samples an 8 px
  border band which then lands on the character (and, for the biscuit take, on a
  small stray fragment the model painted at the right edge). Re-measuring with a
  larger margin, a dense-motion box and a seed+grow box all failed to clear 0.90
  without cutting into the character. The remaining 18 of 21 layers are 1.000/1.000.
* `split-asleep-at-the-foot_ellie` was missing from the 18-shot batch (no FAILED
  line — it simply never queued) and was rendered separately.

#### Running it: `kwik run` does not load `plugin.movie`

`kwik run .` launches the Simulator as

```
Corona Simulator  -no-console YES  ./Solar2D/main.lua
```

— a *file* argument, not the project directory. Under that launch the flat
`~/Library/Application Support/Corona/Simulator/Plugins/plugin_movie.dylib` is not
picked up, so `require("plugin.movie")` fails and every page falls back to its
still:

```
init.lua:941  WARNING: plugin.movie is not configured in build.settings
```

Launching the same project the documented way does load it:

```bash
"/Applications/Corona/Corona Simulator.app/Contents/MacOS/Corona Simulator" "$PWD/Solar2D"
```

Measured on `biscuit-video-cropped` (production, three pages):

| launch | `plugin=` | texture | currentTime |
|---|---|---|---|
| `kwik run .` | false | none (still shown) | — |
| Simulator on `Solar2D/` | true | `_spawnVideo OK` | 1.488–1.55 |

The `Cannot create path for resource file 'assets/videos/<slug>.ogv'` warnings in
the same log are `resolveAsset`'s first candidate (the bare path); the
`App/<book>/…` candidate resolves and the video plays. They are noise, not a
missing file — `video_stories.py --app` copies every layer's `.ogv`, and a check
of every `video`/`still` path referenced by the cropped book finds zero missing.

Fix if you need `kwik run` specifically: declare `plugin.movie` in
`Solar2D/build.settings` — but read §6 first, because declaring it makes the
Simulator install the 2022 marketplace build over the fixed local one, which
crashes on rewind.

#### One transport per page, driving the whole stack *(superseded by `per_layer`)*

A stacked page builds the transport bar on its first layer only; layers 2..n are
emitted with `controls = false`. That is deliberate — three bars on one page sit
under three characters and read as three unrelated players — but it used to mean
the bar only drove *its own* clip: pressing pause stopped the puppy while the girl
and dad kept playing (`play`/`pause`/`stop`/`restart` only touched `self.movie`).

Instances now register by page in `didShow` (`UI.page`) and every transport call
is applied to the whole stack through self-only variants (`_playSelf`, `_pauseSelf`,
`_restartSelf`, `_stopSelf`). Measured on `bath-time` (3 layers), tapping the
plate's own handler:

```
before-pause   biscuit playing=true  dad playing=true  ellie playing=true
tap pause      biscuit playing=false dad playing=false ellie playing=false
tap play       biscuit playing=true  dad playing=true  ellie playing=true
tap restart    biscuit ct=1.116      dad ct=1.116      ellie ct=1.116
tap stop       biscuit ct=0.000      dad ct=0.000      ellie ct=0.000
```

Log: `docs/evidence/video-book/cropped/stack-transport.log`.

**This is no longer the default** — `cropped_book.controls` in
`Scripts/book.video.yaml` selects the scheme, and it now ships `per_layer` (one
bar per character, each driving only its own clip). Opt back into the page-wide
behaviour above by setting `controls: per_page`, which re-emits the stack with
`stackSync = true` so that one bar fans out across the page's siblings. The stale
instruction that used to live here (`controls=(i == 0)` → `controls=True` in
`_cropped_book_files()`) described the now-superseded emitter and is gone.

#### Transport: one bar per character is the default

`cropped_book.controls` in `Scripts/book.video.yaml` picks the scheme:

| value | bars per page | behaviour |
|---|---|---|
| `per_layer` (default) | one per layer | each bar drives only its own clip |
| `per_page` | one, on the first layer | that bar drives every layer on the page (`stackSync = true`) |

`per_layer` bars are emitted with `compactControls = true`, so the plate is the
button row (~141–192 units) rather than the whole layer: two full-width plates on
one page sat on top of each other. `_bar_layout()` in `video_stories.py` then
mirrors the class's own geometry and pushes any bar that would collide down one
bar height at a time — measured, 0 overlapping pairs across all 9 pages.

```
page                    bars   plate      overlaps
bath-time                3    141x18        0
biscuit-bounds-out       2    141x26        0
dad-in-the-doorway       3    172x32        0
muddy-little-stranger    3    192x36        0
...                     (9 pages, 21 bars, 0 overlaps)
```

Each bar is independent. Measured on `bath-time`, tapping each bar's own plate:

```
start          biscuit playing=true   dad playing=true   ellie playing=true
pause biscuit  biscuit playing=false  dad playing=true   ellie playing=true
pause dad      biscuit playing=false  dad playing=false  ellie playing=true
restart ellie  biscuit ct=1.612       dad ct=1.612       ellie ct=0.868 playing=true
```

Log: `docs/evidence/video-book/cropped/per-layer-transport.log`; capture:
`docs/evidence/video-book/cropped/bath-time-per-layer-bars.jpg`.

One consequence worth knowing: with independent bars the characters can drift out
of sync (pause one, the others keep running). Switch to `per_page` when the page
should play as one beat.

#### The transport bar has four buttons

```
|◀    ▶/||    ■    ◉̸
 1      2     3     4
```

| # | glyph | action | rewind? | plays after? |
|---|---|---|---|---|
| 1 | `|◀` | restart | to frame 0 | yes |
| 2 | `▶` / `||` | play / pause | no | toggles |
| 3 | `■` | stop | to frame 0 | no (stays paused) |
| 4 | `◉` / `◉̸` | visibility | no | unchanged |

Both schemes use this same four-button bar: under `per_layer` each bar drives its
own clip, under `per_page` the one bar drives every layer on the page
(`stackSync`). Nothing in the row changes between them — only the fan-out does.

There *were* five. Button 1 and button 4 (a second rewind glyph) ran the same
`restart()` — two buttons, one action — so the duplicate is gone and the eye moved
from slot 5 to slot 4. Pause and stop are genuinely different: pause freezes where
the clip is, stop returns it to the first frame and leaves it paused (restart is
that plus play).

Measured on `bath-time`, one layer, tapping each button in turn:

```
start     ct=1.612 playing=true
button 2  ct=1.612 playing=false   pause: frozen in place
button 2  ct=1.612 playing=true    play: resumed
button 3  ct=0.000 playing=false   stop: rewound, still paused
button 1  ct=0.620 playing=true    restart: rewound and playing
button 4  visible=false            hide: playback untouched
button 4  visible=true             show
```

Log: `docs/evidence/video-book/cropped/four-buttons.log`; bar: `four-buttons.jpg`.
Button 4 hides the layer's clip **and** its poster, so the character leaves the
page; the bar itself stays visible so it can be brought back.

Four buttons also restore the original row width (4 x button + 3 x 0.35 =
5.05 x button), which is what `_bar_layout()` in `video_stories.py` mirrors: 21
bars over 9 pages, 0 overlapping pairs.
### Identity: a take is only usable if its cast is the cast

The split takes are i2v from an approved sprite on a flat field, and the model uses
that freedom to invent people: `split-chalk-path-chase-biscuit` draws a redheaded
girl beside the puppy, `split-muddy-little-stranger-biscuit` draws two men in
modern clothes at the frame edges, `split-bread-and-honey-biscuit` draws two or
three puppies. The chroma probe cannot see any of it — the field is clean, the
*content* is wrong.

`Scripts/identity_check.py` compares each take with the plate it was rendered from
(`chroma.json` → `reference_frame`), over nine decoded frames:

| signal | what it catches |
|---|---|
| `2nd` — biggest other connected blob, relative to the character | two puppies drawn side by side (0.51) |
| `far` — same, for a blob standing away from the body (≥0.30 of the width) | an invented person at the frame edge (0.81–0.98) |
| `fill` — bbox fill ratio against the plate | a pose or species that is not the plate's |
| `colour` — 4×4×4 RGB histogram against the plate | the wrong character entirely |

A detached hand or boot is ~0.20 of the body and hugs it, so it passes; a second
character of 0.35 or more fails even when adjacent. Verdicts: `ok`, `extra-cast`,
`shape-drift`, `colour-drift`, `empty`, `no-clip`.

```bash
.venv/bin/python Scripts/identity_check.py          # table, exit 1 if anything fails
.venv/bin/python Scripts/identity_check.py --json   # {"takes": [...], "bad": [...]}
```

### The cause was the prompt, not the model

All nine rejected takes shared one thing: their `motion` text had been copied from
the together-take, so it described the *other* characters —

```
Scene: Only the ellie is in frame; no other character is present. the girl laughs
and lifts the puppy a little closer to her chest ... the puppy's ears and tail flick
```

— and the model drew what the prompt described. Rewriting every `chroma_split_*`
motion so it describes only its own subject (and nothing else) fixed all of them:
re-rendering the 12 flagged shots took identity_check from **9 ok / 12 rejected** to
**21 ok / 0 rejected**, with `second` and `far` at 0.00 on every take:

```
split-biscuit-comes-home-ellie   2nd 0.22 far 0.00  ->  0.00 / 0.00   (the white puppy is gone)
split-dad-in-the-doorway-dad     2nd 0.20 far 0.00  ->  0.00 / 0.00   (the pale creature is gone)
split-dad-in-the-doorway-ellie   2nd 0.41 far 0.41  ->  0.00 / 0.00
split-chalk-path-chase-biscuit   2nd 0.92 far 0.92  ->  0.00 / 0.00   (the redheaded girl is gone)
split-muddy-little-stranger-*    0.49-0.93          ->  0.00-0.01 / 0.00
split-bread-and-honey-*          0.51-0.53          ->  0.00 / 0.00
```

The cropped book is back to **9 pages, 21 layers**; `bread-and-honey` shows Ellie,
Dad and Biscuit again (`docs/evidence/video-book/cropped/bread-and-honey-restored.jpg`)
and the re-rendered takes are in `rerendered-takes.jpg`. Re-rendering is ~110 s a
shot; the twelve took 24 minutes.

Rule for any future split shot: **the motion text names only the character in the
take.** A sibling mentioned in the prose is a sibling drawn in the frame.

The source takes are not deleted — `out/<slug>/` still holds every one, so a
re-render replaces them rather than adding to them.
