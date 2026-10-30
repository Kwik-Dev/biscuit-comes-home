# Kwik CLI — real commands from this project

The Kwik CLI drives the Solar2D side: scaffold, book and page structure, layers, the Simulator, screenshots, and the asset gate. 104 operational calls were made across four sessions; these are the ones worth keeping.

Every block below is a command that was actually executed in this project, with the output it actually produced (ANSI stripped, long output truncated). Paths are as they were at the time.

Shell aliases used in the sessions: `$K` = `kwik5-CLI/kwik`, `$G` = `~/.local/bin/guaardvark`, and the backend is always `-s http://localhost:5055`.

---

## Setup — `kwik version`, `kwik doctor`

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

## Scaffold a project — `kwik new`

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

## Create the book and its pages — `kwik book new`

_(no captured run)_

## Add and remove layers — `kwik layer add` / `kwik layer remove`

_(no captured run)_

## Run the Simulator — `kwik run`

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

## Capture the screen — `kwik screenshot`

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

## Verify the asset graph — `kwik asset check`

Exit 0 is one of the completion criteria. `warn ... assetModelWrite` is expected and harmless in this project.

```console
$ cd /Users/ymmtny/workspace/kwik/biscuit-comes-home && /Users/ymmtny/GitHub/kwik5-CLI/kwik asset check 2>&1 | tail -20
==> checking ./Solar2D/App/biscuit/assets/model.lua
warn the editor can still write model.lua: set env.props.assetModelWrite = false (SPEC.md §23.10)
 ok model.lua is consistent with the code and the files
```

## Inspect pages — `kwik page`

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
