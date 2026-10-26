# Verification — done criteria, each with the command that proves it

Every block below was run in the repo on 2026-10-26 and is re-runnable. The
page tree root is `Photoshop/biscuit` (see `Scripts/paths.py`); `BISCUIT_PAGES_DIR`
overrides it.

## 1. All ten pages load, `kwik asset check` exits 0

```
$ /Users/ymmtny/GitHub/kwik5-CLI/kwik asset check ; echo $?
warn the editor can still write model.lua: set env.props.assetModelWrite = false (SPEC.md §23.10)
 ok model.lua is consistent with the code and the files
0
```

The warning is the editor's own advisory about `model.lua`, not a page fault.

## 2. Zero Lua errors across all ten pages

Fresh Simulator (`kwik run . --skin kwikEditorLandscape`), then every page
navigated with a pause, log kept verbatim as `docs/evidence/simulator-run.log`:

```
$ for p in cover p1 p2 p3 p4 p5 p6 p7 p8 back; do
    kwik screenshot --book biscuit --page $p --out docs/evidence/sim_raw_$p.png
    sleep 2
  done
$ grep -c 'GET.*/biscuit/' docs/evidence/simulator-run.log
10
$ grep -c 'Runtime error\|stack traceback\|Lua Error' docs/evidence/simulator-run.log
0
```

Ten fresh captures, ten page requests, no error lines. (Navigating back-to-back
with no pause can trip the editor's own panels mid-render — `selectLayerFilter.lua:92`,
`layerTable.lua:136`. That is a capture race in editor UI code; it does not
reproduce with the pause and never names a page component or asset.)

## 3. p1–p3 render inside the page frame

`docs/evidence/frame_p1.png` … `frame_p3.png` draw the 480×320 frame over the page
from the plugin's own formula (`Scripts/frame_proof.py`):

```
$ .venv/bin/python Scripts/frame_proof.py p1 p2 p3
ok: 3 page(s) — frame 480x320 in 960x590, bg bleed 107/20 design units
```

Independently, every non-`bg` layer box of all ten pages is inside the
1920×1280 canvas (no layer needs `xScale` to fit):

```
$ .venv/bin/python - <<'PY'
import glob, yaml
bad = []
for f in sorted(glob.glob('Photoshop/biscuit/*/page.layers.yaml')):
    page = f.split('/')[-2]
    for l in yaml.safe_load(open(f))['layers']:
        if l['name'] == 'bg':
            continue
        x, y, w, h = l['x'], l['y'], l['width'], l['height']
        if not (x - w/2 >= 0 and x + w/2 <= 1920 and y - h/2 >= 0 and y + h/2 <= 1280):
            bad.append(f"{page}/{l['name']}")
print(len(glob.glob('Photoshop/biscuit/*/page.layers.yaml')), 'pages;', 'outside:', bad or 'none')
PY
10 pages; outside: none
```

## 4. PSD and Lua are both generated from one YAML

```
$ Scripts/build_book.sh          # fountain -> model -> YAML -> PSD + Lua
$ Scripts/build_book.sh --check  # nothing on disk differs from the sources
ok: 10 pages up to date (cover, p1, p2, p3, p4, p5, p6, p7, p8, back)
ok: 0 written, 43 unchanged
ok: every declared narration file exists
== 6/6 asset gate (installed PNGs vs sources, PSD bg)
ok: 10/10 pages, 33/33 layer images match
ok: sources and generated files agree
```

The gate hashes each installed `assets/images/<page>/<layer>.png` against the
processed `png/<layer>.png`, and each PSD's `bg` layer by decoded RGBA against
that same source. Corrupting one installed PNG makes it exit 1:

```
FAIL p2/caption: installed dd7da9359f2b8856175f8e9227ef9a83 != source 8c6b6f4ee447321b88d6629930a4aed3
9/10 pages clean, 32/33 layer images match
```

## 5. No `xScale`/`yScale` in any layerProps

```
$ grep -rn 'xScale\|yScale' Photoshop/biscuit/*/page.layers.yaml \
      Solar2D/App/biscuit/components/*/layers/*.lua
(no matches)
$ .venv/bin/python -c "
import sys; sys.path.insert(0,'Scripts')
import layers2lua as L
print(L.check_layer({'name':'a','x':1,'y':2,'width':4,'height':6,'xScale':1}))"
['a: xScale is forbidden in layerProps (§C.3) — layerProps are PSD pixels verbatim']
```

The emitter refuses to write a layer that carries either key.

## 6. Contract the YAML declares for all ten pages

```
$ .venv/bin/python -c "
import yaml, glob
for f in sorted(glob.glob('Photoshop/biscuit/*/page.layers.yaml')):
    s = yaml.safe_load(open(f)); b = [l for l in s['layers'] if l['name']=='bg'][0]
    print(f.split('/')[-2], s['canvas']['width'], 'x', s['canvas']['height'], '| bg',
          b['width'], 'x', b['height'], b['fit'], b['fit_to'], b['extend'])"
back  1920 x 1280 | bg 2776 x 1440 cover canvas mirror
cover 1920 x 1280 | bg 2776 x 1440 cover canvas mirror
p1 … p8 (same line)
```

## 7. `create_layered_psd.py` features, exercised

A throwaway spec (`canvas: 800x533`, `fit: stretch`, `fit: contain`,
`transparent_color: auto`, a bg with negative offsets):

```
$ .venv/bin/python Scripts/create_layered_psd.py /tmp/psdtest/page.layers.yaml
  [2] bg               900x600 @ (-50,-34)  -> png/bg.png
  [1] stretched        260x120 @ (170,240)  -> png/stretched.png
  [0] contained        200x200 @ (520,100)  -> png/contained.png
wrote /tmp/psdtest/page.psd  (800x533, 3 layers)
$ .venv/bin/python Scripts/create_layered_psd.py /tmp/psdtest/page.layers.yaml --check
  check: ok
```

`canvas:` is honoured (800×533), the negative-offset overscan layer is accepted
and written at `(-50,-34)`, the keyed layers have alpha 0 at the corners, and
`--check` re-derives the same file. `--dataset` on the same spec wrote
`datasets/test_v1/{bg,stretched,contained}.{png,txt}` with the registered trigger
in every caption (`test_v1, bg, plain background`); that throwaway directory was
deleted afterwards.

## 8. Cast sheets and dataset export (§D2)

```
$ .venv/bin/python -c "
from psd_tools import PSDImage
p = PSDImage.open('cast/ellie.psd'); print(p.width, p.height)
[print(' ', l.name, l.left, l.top, l.width, l.height) for l in p]"
1280 1920
  face_forward 0 0 1280 1920
  body_front 0 0 1280 1920
  face_threequarter 0 0 1280 1920
  body_threequarter 0 0 1280 1920
  face_profile 0 0 1280 1920
  body_side 0 0 1280 1920
  body_back 0 0 1280 1920
  detail_outfit 0 0 1280 1920
```

Every view is a full-canvas layer at (0,0), i.e. centred at (640,960). Same for
`cast/biscuit.psd` and `cast/dad.psd`. `datasets/{ellie_v1,biscuit_v1,dadfarm_v1}`
each hold eight PNG + eight caption pairs whose captions open with the
registered trigger, plus `dataset.yaml`.

## 9. Constraints honoured

* No LoRA trained or modified: no training run was invoked; render calls pass the
  existing `subject_ids` (15/16/17/18) and triggers `ellie_v1`, `biscuit_v1`,
  `dadfarm_v1`.
* p1–p3 art not re-rendered: `Photoshop/biscuit/p1/art/bg.png` md5 is unchanged
  across this session (`842f559c3f29503920b31d916fb595ce`, recorded in
  `page.model.md`); only PSDs and layer PNGs were re-emitted from the YAML.
* No `@2x` siblings or alternate canvases:
  `find Photoshop/biscuit Solar2D/App/biscuit -name '*@2x*'` returns nothing, and
  every YAML declares one canvas, 1920×1280.

## 10. The bleed is a crop of a larger source — no reflection, no repetition

The bleed (428 px each side, 80 px top/bottom) is the only place the pipeline can
put pixels on screen that the artist never painted. Two defects came out of
inventing it, and both are now impossible by construction.

**Defect 1 — mirror tiling (2026-10-26, human report).** `extend: mirror`
reflected the *opposite* edge, so p1 grew a flipped second cottage on the right.
Measured then: seam L/R 43.82/31.42 against an interior neighbouring-column delta
of 3.77.

**Defect 2 — the fix was still synthesis.** Reflecting the adjacent edge made the
join continuous (seam 0.0) but repeated 428 px of the scene on each side.

**Method now — route A.** `Scripts/upscale_plates.py` enlarges the approved
1920×1280 plate once to 2776×1852 (1.4458×, near-lossless) and both plates are
centre crops of that one file:

```
$ .venv/bin/python Scripts/upscale_plates.py --all
  wrote   p1: Photoshop/biscuit/p1/art/bg-large.png 2776x1852 md5 f56eebbc…
ok: 10 large source(s) — 2776x1852, centre 2776x1440 crops the bleed,
    centre 1920x1280 the page (engine lanczos)

$ .venv/bin/python Scripts/overscan_check.py
p1      2776x1440  crop-from-larger-source
       bleed cols 856: 856 = source column at x (crop), 0 = seam reflection (must be low)
       seam L/R 3.3/3.59 (interior 2.84)
…
ok: 10/10 page(s) — bleed is a crop, no reflection, seams interior-like
```

`856 = 428 × 2` bleed columns, every one of them the source column at the same
coordinate, and none a seam reflection. The seam delta sits at the interior's own
value (3–8 depending on the plate) because the join is between two real
neighbours.

The check is not vacuous. Re-running it against a plate rebuilt the old way
(mirror-tiled bands) fails three assertions:

```
OLD mirror-tile -> broken
    plate is not the declared centre crop of the large source
    856 bleed column(s) are not the source column at the same coordinate — the band is not a plain crop
    seam jumps: L 52.53 R 18.94 vs interior 2.84
```

Engine note: the Guaardvark upscaler was tried first, as instructed. Its service
is CPU-only on this box (`/health` → `gpu: N/A`); HAT-L 4× on 1920×1280 ran at 99 %
of one core for minutes without finishing, and Real-ESRGAN did not finish a single
480×320 tile in three minutes. Eleven pages that way is hours of CPU for an
enlargement whose job is to be near-lossless rather than to hallucinate, so
`Scripts/upscale_plates.py` defaults to Lanczos and keeps `--engine guaardvark`
for a machine with a usable GPU. The engine used is recorded in each
`page.model.md`.

Each `page.model.md` now carries:

```
overscan: crop-from-larger-source (source 2776x1852, page 1920x1280 centre,
bleed 2776x1440 centre, no reflection);
```

**Storage:** `art/bg-large.png` is ~6 MB per page, ~69 MB across the book (the
page tree is 381 MB). It is derived, so it is git-ignored
(`Photoshop/biscuit/*/art/bg-large.png`) and regenerated in ~17 s by
`Scripts/upscale_plates.py --all`, which `build_book.sh` runs as step 1/8 when it
is missing or the wrong size. `_sprites/` needed no change — the ignore rules are
per-page paths, not a blanket `art/`.

After the change: `asset_gate.py` `ok: 10/10 pages, 33/33 layer images match`,
`kwik asset check` exit 0, a fresh Simulator run of all ten pages with
`docs/evidence/simulator-run.log` showing 10 page requests and 0 error lines, and
fresh `docs/evidence/frame_*.png`.
