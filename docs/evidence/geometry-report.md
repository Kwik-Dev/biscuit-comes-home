# Geometry report — where the 2× framing defect went

Measured on the running Simulator with a temporary diagnostic printed from
`Solar2D/main.lua` (removed after the run), then reproduced deterministically by
`Scripts/frame_proof.py`.

## The measurement

```
DIAG content=960.0x590.0 center=480.0,295.0 scale=1 pw=960 ph=590 orient=landscapeRight
DIAG layer bg            x=480.0 y=295.0 w=694.0 h=360.0 sx=1.00 sy=1.00
DIAG layer caption_scrim x=480.0 y=427.5 w=480.0 h=55.0  sx=1.00 sy=1.00
DIAG layer caption       x=480.0 y=427.5 w=400.0 h=45.0  sx=1.00 sy=1.00
```

`content = 960 × 590` is the landscape editor skin; the page frame is
`480 × 320` centred at `(480, 295)`.

## The arithmetic

`layerProps` for the background are `x=960, y=640, w=2776, h=1440` — PSD pixels.
`layer_image.lua` multiplies by `scale` (0.25):

```
imageWidth  = 2776 × 0.25 = 694          frame width  = 480   → 347 − 240 = 107 bleed each side
imageHeight = 1440 × 0.25 = 360          frame height = 320   → 180 − 160 =  20 bleed top/bottom
mX = 960 × 0.25 + (960 − 480)/2 = 240 + 240 = 480   (frame centre)
mY = 640 × 0.25 + (590 − 320)/2 = 160 + 135 = 295   (frame centre)
```

The background is centred on the frame and bleeds exactly 107/20 design units —
the numbers §C.2 predicts (2776/1920 = 1.446, 1440/1280 = 1.125).

A safe-area layer (`x=960, y=640, w=1920, h=1280`) becomes `480 × 320` at the
frame centre: exactly the page frame, no overflow.

## What was wrong in V1

`layerProps` carried `xScale`/`yScale`. `setProps` computes `imageWidth` itself
and the extra `xScale` applies a *second* scale, while `env.props.scale = 1`
clamped to 0.25 made every prop permutation converge on the same drawn size.
V1's three pages also used three different prop sets (960×640 + `@2x` + xScale 2,
1920×1200 + xScale 1 twice), which is why ten permutations produced one symptom.

The V2 emitter never writes `xScale`, and `layers2lua.py --check` fails the
build if any emitted layer file contains it.

## Why the config had to change

`display.contentWidth/Height` were a portrait `590 × 960` stage even though the
window/framebuffer was landscape — `config.lua` is authored portrait and gets
rotated. Authoring `590 × 960` with `scale = "letterbox"` yields a `960 × 590`
content space, so the plugin's `(contentWidth − 480)/2` offset lands the frame
in the middle of the window instead of the corner.
