# Kwik CLI — real commands from this project

The Kwik CLI drives the Solar2D side: scaffold, book and page structure, layers, the Simulator, screenshots, and the asset gate. 104 operational calls were made across four sessions; these are the ones worth keeping.

Every block below is a command that was actually executed in this project, with the output it actually produced (ANSI stripped, long output truncated). Paths are as they were at the time.

Shell aliases used in the sessions: `$K` = `kwik5-CLI/kwik`, `$G` = `~/.local/bin/guaardvark`, and the backend is always `-s http://localhost:5055`.

---

### Setup — `kwik version`, `kwik doctor`

Confirms the binary, the bundled Lua host and whether the PSD python packages are importable. Run this first in any new checkout; the PSD packages are required by `create_layered_psd.py`.

```console
$ cd /Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI && ./kwik version 2>&1 | head -10; echo "=== doctor"; ./kwik doctor 2>&1 | tail -20
kwik 0.1.0
    lua: Lua 5.1
    host: darwin/arm64
    outside a kwik project
=== doctor
==> environment
 ok git is available
 ok python3 is available (kwik psd new)
warn python3 is present but the PSD packages are not importable
    install them: pip3 install psd-tools pillow pyyaml numpy
 ok Solar2D Simulator: /Applications/Corona/Corona Simulator.app/Contents/MacOS/Corona Simulator (default)
 ok curl is available
==> project
warn . is not a kwik project (no .kwik/project.json)
    create one with: kwik new <name>
==> release channel
 ok latest release 20260518-1743 publishes kwik5-plugin.tgz

… (truncated)
```

### Scaffold a project — `kwik new`

Creates the Kwik project, removes the bits we do not want (`.git`, sample images, the bundled exporter) and downloads the plugin release.

```console
$ cd /Users/ymmtny/workspace/kwik && /Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik new biscuit-comes-home --dir /Users/ymmtny/workspace/kwik/biscuit-comes-home 2>&1 | tail -25
 ok removed .github, img, UXP/kwik-exporter, .git
==> installing modules (downloads the latest plugin release)
    installing without a prompt: kwik new is the request
==> downloading kwik5-plugin.tgz
  plugin.tgz  10.0/13.0 MiB (76%)  plugin.tgz  10.2/13.0 MiB (78%)  plugin.tgz  10.7/13.0 MiB (81%)  plugin.tgz  11.0/13.0 MiB (84%)  plugin.tgz  11.2/13.0 MiB (86%)  plugin.tgz  11.4/13.0 MiB (87%)  plugin.tgz  11.5/13.0 MiB (88%)  plugin.tgz  11.7/13.0 MiB (89%)  plugin.tgz  11.8/13.0 MiB (90%)  plugin.tgz  12.0/13.0 MiB (92%)  plugin.tgz  12.1/13.0 MiB (93%)  plugin.tgz  12.3/13.0 MiB (94%)  plugin.tgz  12.4/13.0 MiB (94%)  plugin.tgz  12.5/13.0 MiB (95%)  plugin.tgz  12.5/13.0 MiB (96%)  plugin.tgz  12.6/13.0 MiB (96%)  plugin.tgz  12.7/13.0 MiB (97%)  plugin.tgz  12.7/13.0 MiB (97%)  plugin.tgz  12.7/13.0 MiB (97%)  plugin.tgz  12.8/13.0 MiB (97%)  plugin.tgz  12.8/13.0 MiB (98%)  plugin.tgz  12.8/13.0 MiB (98%)  plugin.tgz  12.9/13.0 MiB (98%)  plugin.tgz  12.9/13.0 MiB (98%)  plugin.tgz  12.9/13.0 MiB (98%)  plugin.tgz  12.9/13.0 MiB (99%)  plugin.tgz  13.0/13.0 MiB (99%)  plugin.tgz  13.0/13.0 MiB (99%)  plugin.tgz  13.0/13.0 MiB (99%)  plugin.tgz  13.0/13.0 MiB (100%)  plugin.tgz  13.0/13.0 MiB (100%)
 ok kwik5-plugin.tgz (13682918 bytes, sha256 953388ba6bac)
==> downloading the release source tarball
  source.tgz  7.5 MiB  source.tgz  13.0 MiB  source.tgz  19.7 MiB  source.tgz  28.4 MiB
==> installing the plugin into /Users/ymmtny/workspace/kwik/biscuit-comes-home/Solar2D/lua_modules/kwiksher
 ok 1089 file(s) in place
==> copying lua_modules
 ok 39 module(s): Callbacks.lua, Deferred.lua, align.lua, btween.lua, checks.lua, colorPicker.lua, com, convertcolor.lua, dmc_gesture.lua, dmc_multitouch.lua, dmc_touch.lua, dmc_touchmanager.lua, dmc_utils.lua, dragitemscrollview.lua, formatter.lua, gtween.lua, iap_badger.lua, index.lua, inspect.lua, kNavi.lua, lunatest.lua, lustache, lustache.lua, materialui, metalua, metalua.lua, nanostores, pprint.lua, pretty, robotlegs, sg, shapes.lua, slider.lua, spyric, syncSound.lua, transition2.lua, transition2lib, transitionfilter.lua, wildcard.lua
… (truncated)
```

### Create the book and its pages — `kwik book new`

`biscuit` is the book id; `p1 p2 p3` are page ids. `book` / `page` with no subcommand list what exists.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && cat > STATUS.md <<'MD'
# Biscuit Comes Home — build status

## Done

| Stage | Tool | Result |
|---|---|---|
| Book scaffold | `kwik new` + `kwik book new biscuit p1 p2 p3` | book `biscuit`, pages p1–p3, in `index.lua` |
| Page layers | `kwik layer add bg --image` + 1920×1200 art | each page has one `bg` image layer reading `assets/images/<page>/bg.png` |
| Cast subjects | guaardvark Cast | 15 Ellie, 16 Biscuit, 17 Dad (characters), 18 Farmhouse Meadow (environment) |
| Reference anchors | Z-Image Turbo, `--style artistic --no-auto-enhance` | 6 gouache anchors per character, uploaded as refs |
| LoRAs | guaardvark `lora_trainer` / RunPod | Ellie `Ellie_v1.safetensors` (local, 480 steps, ~31 min); Biscuit `Biscuit_v1.safetensors` (local, 480 steps, ~31 min); Dad `subject_17_imported_v1.safetensors` (RunPod job `5ee4d260…`, 507 s, imported) |
| Page art | batch image + `subject_ids` | p1 `[15]`, p2 `[15,16]`, p3 `[15,16,17]`, model `zimage-turbo`, seeds 771/772/1187 |
| Asset wiring | `kwik asset link`/`asset check` | `model.lua` consistent, exit 0 |
| Simulator | `kwik run --http-server` + `kwik screenshot` | all 3 pages load, **0 Lua errors** |

Triggers: `ellie_v1`, `biscuit_v1`, `dadfarm_v1` (applied automatically via `subject_ids`).

## Consistency verdict

- **Ellie** — identical across p1, p2, p3: dark springy curls, mustard ribbon, round gold-rimmed
  glasses, sage pinafore over cream shirt, cream tights, red boots. Pose and scale change; identity
  does not.
- **Biscuit** — identical across p2 and p3: scruffy terracotta coat, floppy ears, knotted teal
  bandana. p1 correctly has no puppy.
- **Dad** — p3 only (by design), matches his anchor: green flat cap, short grey beard, rust jumper
  with patched elbows, corduroy trousers.
- **Style** — one medium throughout (gouache + coloured pencil on textured paper); p3 is slightly
  grainier than p1/p2.

## Open defect (unresolved)

In the Simulator the page art is drawn at roughly **2× and off-centre**: each page screenshot shows
the lower-right portion of its illustration instead of the whole page. The art files themselves are
correct (1920×1200, full composition — see the three `bg.png` files), and `kwik asset check` is
clean, so this is a layer-geometry/scale problem in the Kwik page, not an asset problem.

What was tried, all still rendering 2×: `width/height` 960×640 vs 1920×1200, `xScale` 0.5 / 0.707 /
1 / 2, `x,y` (0,0) vs (480,320) vs (960,640), `layerAsBg`, `@2x`/`@4x` siblings present vs removed,
clearing the Corona sandbox cache, `kwik run --scale 1x`, and a calibration image (red border = art
edge, blue centre cross) which *did* render full-frame at the same settings.

Next thing to try (needs the Kwik editor/Photoshop exporter rather than the CLI): open the project in
the Kwik editor, drop the image on the page there, and read back the `bg.lua` the editor generates —
its `layerProps` are the authority for this canvas, and comparing them with ours should expose the
missing factor.

## To reach 8 pages + covers

1. Render guide scenes 2, 3, 6 and the wildflower finale (all Ellie + Biscuit + Dad as needed), same
   prompts/seed convention, `subject_ids` per page.
2. Front cover: scene render + title lockup; back cover: empty path with paw prints. Both need a
   composed page (title text), best done in the Kwik editor or with `kwik psd`.
3. Resolve the 2× framing defect above before shipping — every page needs the same fix once.
4. `kwik font fetch` for a picture-book face if page text is added; page captions exist in
   `BOOK-BIBLE.md` §3.
MD
K=/Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik; $K asset check 2>&1 | tail -2; echo "---"; $K page p1 --json 2>/dev/null | head -c 300
warn the editor can still write model.lua: set env.props.assetModelWrite = false (SPEC.md §23.10)
 ok model.lua is consistent with the code and the files
---
{"book":"p1","pages":{}}
```

### Add and remove layers — `kwik layer add` / `kwik layer remove`

Used only while probing the geometry; once `layers2lua.py` existed, layers were emitted from YAML instead.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && cat > STATUS.md <<'MD'
# Biscuit Comes Home — build status

## Done

| Stage | Tool | Result |
|---|---|---|
| Book scaffold | `kwik new` + `kwik book new biscuit p1 p2 p3` | book `biscuit`, pages p1–p3, in `index.lua` |
| Page layers | `kwik layer add bg --image` + 1920×1200 art | each page has one `bg` image layer reading `assets/images/<page>/bg.png` |
| Cast subjects | guaardvark Cast | 15 Ellie, 16 Biscuit, 17 Dad (characters), 18 Farmhouse Meadow (environment) |
| Reference anchors | Z-Image Turbo, `--style artistic --no-auto-enhance` | 6 gouache anchors per character, uploaded as refs |
| LoRAs | guaardvark `lora_trainer` / RunPod | Ellie `Ellie_v1.safetensors` (local, 480 steps, ~31 min); Biscuit `Biscuit_v1.safetensors` (local, 480 steps, ~31 min); Dad `subject_17_imported_v1.safetensors` (RunPod job `5ee4d260…`, 507 s, imported) |
| Page art | batch image + `subject_ids` | p1 `[15]`, p2 `[15,16]`, p3 `[15,16,17]`, model `zimage-turbo`, seeds 771/772/1187 |
| Asset wiring | `kwik asset link`/`asset check` | `model.lua` consistent, exit 0 |
| Simulator | `kwik run --http-server` + `kwik screenshot` | all 3 pages load, **0 Lua errors** |

Triggers: `ellie_v1`, `biscuit_v1`, `dadfarm_v1` (applied automatically via `subject_ids`).

## Consistency verdict

- **Ellie** — identical across p1, p2, p3: dark springy curls, mustard ribbon, round gold-rimmed
  glasses, sage pinafore over cream shirt, cream tights, red boots. Pose and scale change; identity
  does not.
- **Biscuit** — identical across p2 and p3: scruffy terracotta coat, floppy ears, knotted teal
  bandana. p1 correctly has no puppy.
- **Dad** — p3 only (by design), matches his anchor: green flat cap, short grey beard, rust jumper
  with patched elbows, corduroy trousers.
- **Style** — one medium throughout (gouache + coloured pencil on textured paper); p3 is slightly
  grainier than p1/p2.

## Open defect (unresolved)

In the Simulator the page art is drawn at roughly **2× and off-centre**: each page screenshot shows
the lower-right portion of its illustration instead of the whole page. The art files themselves are
correct (1920×1200, full composition — see the three `bg.png` files), and `kwik asset check` is
clean, so this is a layer-geometry/scale problem in the Kwik page, not an asset problem.

What was tried, all still rendering 2×: `width/height` 960×640 vs 1920×1200, `xScale` 0.5 / 0.707 /
1 / 2, `x,y` (0,0) vs (480,320) vs (960,640), `layerAsBg`, `@2x`/`@4x` siblings present vs removed,
clearing the Corona sandbox cache, `kwik run --scale 1x`, and a calibration image (red border = art
edge, blue centre cross) which *did* render full-frame at the same settings.

Next thing to try (needs the Kwik editor/Photoshop exporter rather than the CLI): open the project in
the Kwik editor, drop the image on the page there, and read back the `bg.lua` the editor generates —
its `layerProps` are the authority for this canvas, and comparing them with ours should expose the
missing factor.

## To reach 8 pages + covers

1. Render guide scenes 2, 3, 6 and the wildflower finale (all Ellie + Biscuit + Dad as needed), same
   prompts/seed convention, `subject_ids` per page.
2. Front cover: scene render + title lockup; back cover: empty path with paw prints. Both need a
   composed page (title text), best done in the Kwik editor or with `kwik psd`.
3. Resolve the 2× framing defect above before shipping — every page needs the same fix once.
4. `kwik font fetch` for a picture-book face if page text is added; page captions exist in
   `BOOK-BIBLE.md` §3.
MD
K=/Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik; $K asset check 2>&1 | tail -2; echo "---"; $K page p1 --json 2>/dev/null | head -c 300
warn the editor can still write model.lua: set env.props.assetModelWrite = false (SPEC.md §23.10)
 ok model.lua is consistent with the code and the files
---
{"book":"p1","pages":{}}
```

### Run the Simulator — `kwik run`

`--editor` opens the editor view, `--scale 1x` pins the render scale (one of the attempts at the framing bug), `--http-server` enables the screenshot endpoint, `--skin` selects the editor skin.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && /Users/ymmtny/GitHub/kwik5-CLI/kwik run . --editor --scale 1x --http-server --skin KwikEditorPortrait 2>&1 | tail -20
    HTTP server already enabled in Solar2D/main.lua
warn --skin KwikEditorPortrait overrides the skin implied by --scale 1x
 ok relaunch-on-refresh set to on (machine-wide)
    scale already 1x in Solar2D/main.lua
==> launching /Applications/Corona/Corona Simulator.app/Contents/MacOS/Corona Simulator
    simulator from: manifest
    skin: KwikEditorPortrait
 ok simulator started (pid 64313)
 ok log: ./.kwik/logs/simulator.log
    watch it with: tail -f ./.kwik/logs/simulator.log
    or re-run attached: kwik run . --follow
    could not activate the Simulator window (harmless)
```

### Capture the screen — `kwik screenshot`

Writes `.kwik/logs/screenshot.png`. This is the ground truth the whole pipeline is checked against; the 2x crop and the clipped caption were both found here.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && /Users/ymmtny/GitHub/kwik5-CLI/kwik screenshot 2>&1 | tail -5 && ls -la .kwik/logs/
 ok screenshot: ./.kwik/logs/screenshot.png (132241 bytes)
total 272
drwxr-xr-x@ 4 ymmtny  staff     128 Oct 23 16:27 .
drwxr-xr-x@ 4 ymmtny  staff     128 Oct 23 16:27 ..
-rw-r--r--@ 1 ymmtny  staff  132241 Oct 26 13:26 screenshot.png
-rw-r--r--@ 1 ymmtny  staff    1505 Oct 26 13:26 simulator.log
```

### Verify the asset graph — `kwik asset check`

Exit 0 is one of the completion criteria. `warn ... assetModelWrite` is expected and harmless in this project.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && /Users/ymmtny/GitHub/kwik5-CLI/kwik asset check 2>&1 | tail -20
==> checking ./Solar2D/App/biscuit/assets/model.lua
warn the editor can still write model.lua: set env.props.assetModelWrite = false (SPEC.md §23.10)
 ok model.lua is consistent with the code and the files
```

### Inspect pages — `kwik page`

Bare `page` / `book` list what the project contains.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && /Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik book 2>&1 | head -20; echo "=== page"; /Users/ymmtny/workspace/kwik/kwik-visual-code-CLI/kwik5-CLI/kwik page 2>&1 | head -20
==> book
      landscape
      portrait
      shape
=== page
==> book
      landscape
      portrait
… (truncated)
```

---

Screenshots land in `.kwik/logs/screenshot.png`; the Simulator log is `.kwik/logs/simulator.log`.
The framing rules that make these numbers meaningful are in `docs/PAGE-GENERATION-PLAN.md` §C and §L.
