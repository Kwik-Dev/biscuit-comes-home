# Evidence — page generation, V2

Everything here is produced by the text pipeline, not by hand:

```bash
Scripts/build_book.sh                 # Fountain -> model -> YAML -> PSD + Lua
.venv/bin/python Scripts/frame_proof.py --all
```

## Geometry (the defect this rebuild exists to fix)

`docs/PAGE-GENERATION-PLAN.md` §C. The plugin
(`Solar2D/lua_modules/kwiksher/kwik/components/kwik/layer_image.lua`) does:

```lua
scale       = 0.25                    -- env.props.scale clamps to it
imageWidth  = layerProps.width  * scale
imageHeight = layerProps.height * scale
mX = layerProps.x * scale + (display.contentWidth  - 480) / 2
mY = layerProps.y * scale + (display.contentHeight - 320) / 2
```

so `layerProps` are **Photoshop pixels in a 4× space** and `x`/`y` are layer
**centres**. With `display.contentWidth/Height = 960×590`:

| quantity | value |
|---|---|
| page frame | 480 × 320 design units, centred at (480, 295) |
| safe area authored in the PSD | 1920 × 1280 at centre (960, 640) |
| background layer | 2776 × 1440 at centre (960, 640) → PSD bounds (−428, −80) |
| background bleed past the frame | **107 units left/right, 20 top/bottom** |
| `xScale` / `yScale` in any `layerProps` | **none** (`layers2lua.py` rejects them; the audit greps every emitted file) |

`Scripts/frame_proof.py` re-implements that formula, renders each page from
`Photoshop/biscuit/<page>/png/*.png` at the drawn position, asserts the numbers above, and
fails if a layer carries `xScale`.

## The asset gate (md5 proof, not a screenshot)

`Scripts/asset_gate.py` runs as the last step of `build_book.sh` and answers the
one question a screenshot cannot: *is the file the Simulator loads the file this
build produced?*

```
== 6/6 asset gate (installed PNGs vs sources, PSD bg)
ok: 10/10 pages, 33/33 layer images match
```

It md5s every `Solar2D/App/biscuit/assets/images/<page>/<layer>.png` against
`Photoshop/biscuit/<page>/png/<layer>.png`, then hashes each PSD's `bg` layer by
decoded RGBA against that same source. A stale install or a PSD re-emitted after
the install both fail, with the offender named. Recorded here because the PNGs
above are only as trustworthy as that match.

## Re-runnable proof

`verification.md` lists every done criterion next to the exact command that
proves it, with the observed output. The raw Simulator log from the ten-page run
is kept verbatim as `simulator-run.log` — ten page requests, zero error lines,
so the "zero Lua errors" claim can be checked by grep rather than trusted.

## Files

| file | what it shows |
|---|---|
| `frame_p1.png` … `frame_p*.png` | the editor stage at 960 × 590: the 480 × 320 page frame (green) with every layer at the position the plugin computes, and the background bleeding 107/20 units past it |
| `final_<page>.png` | the page frame itself at native 1920 × 1280 — `page.psd` composited, i.e. exactly what the reader sees |
| `sim_raw_<page>.png` | live `kwik screenshot` of the running Simulator for all 10 pages (`cover`, `p1`–`p8`, `back`), captured with `env.props.httpServer = true`; the log has **0 page Lua errors** across all ten, and `p1`–`p3` show their separate character layers (no sprite boxes). Capture with a ~2 s pause between pages: driving `--page` back-to-back trips the editor's own panels mid-render (`selectLayerFilter.lua:92`, `layerTable.lua:136`) — a capture race, never a page component |
| `book_10pages.png` | all ten `final_*.png` on one sheet |
| `book_art_3pages.png`, `anchors_*.png`, `final_p{1,2,3}.png` | V1 art and LoRA anchors, carried over unchanged (p1–p3 reuse the V1 art; no re-render) |
| `control_stock_template_page.png` | V1 control: the untouched stock template page, for comparison |
| `geometry-report.md` | the measured `display` values and the arithmetic behind the table above |

Narration is not in this folder — the files live where the book loads them:
`Solar2D/App/biscuit/assets/audios/narration_p{1..8}.wav`, generated through
Guaardvark Audio Foundry (Kokoro `af_heart`). `python3 Scripts/render_audio.py
--check` verifies them against `Photoshop/biscuit/*/page.audios.yaml`; the SFX/music entries
are declared-but-not-generated and are marked as placeholders in `page.model.md`.

## A note on the raw Simulator captures

`kwik screenshot` returns `display.captureScreen` from the Simulator. On this
machine the Simulator window is scaled by macOS to fit the display, so the
capture comes back smaller than `display.contentWidth/Height` (for example
480 × 295 for a 960 × 590 stage) and the editor's own canvas sits at the window
origin rather than centred. The captures are therefore useful as *proof that
every page loads with zero Lua errors* and as a visual sanity check — the
authoritative geometry evidence is `frame_*.png`, which is computed from the
plugin's own formula and asserted, not eyeballed.

## Config that makes the frame land (§C.5/§C.6)

`Solar2D/config.lua` is authored **portrait** and gets rotated into landscape,
so the two numbers are swapped on purpose:

```lua
content = { width = 590, height = 960, scale = "letterbox" }  -- → 960 × 590
```

with the landscape editor skin (960 × 590). Under the stock
`width = 320, height = 480, scale = "adaptive"` the content came back as a
portrait 590 × 960 stage — the reason ten prop permutations in V1 produced one
symptom. Keep `env.props.scale = 1` (`--scale 1x`); `layer_image.lua` clamps it
to 0.25, and any other value silently changes the drawn size.
