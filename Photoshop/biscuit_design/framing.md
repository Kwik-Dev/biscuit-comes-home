# Framing measurement — biscuit_design (landscape)

Measured 2026-10-28 on all 17 pages, `kwik run . --editor --scale 1x --http-server`,
skin `KwikEditorLandscape`. Every page prints one line from
`components/shared/framing.lua`; the numbers below are that line.

## Method

`framing.lua` does not compute an offset, it **measures** one:

1. take the page plate (`card`, or the largest sized child — the `group` class re-parents its members),
2. ask the compositor for its centre with `localToContent` on both corners,
3. move the page group by the difference to the content centre,
4. measure again and print `PASS` if the residual is ≤ 2 px.

Deriving the offset is not possible from the source: three things move the page — the plugin's layer
transform (`(contentWidth-480)/2`), `ApplicationUI.create` (`sceneGroup.x = contentCenterX*(1-scale)`),
and the composer view.

## Result

```
[framing:thumbnailNavigation] content 960x590 · page centre 720.0,455.0 -> 480.0,295.0 (want 480.0,295.0) PASS (0.0 px)
```

The same line shape — `before 720.0,455.0 → after 480.0,295.0, want 480.0,295.0, PASS (0.0 px)` — is
printed by **all 17 pages** (`grep -c 'PASS (0.0 px)' .kwik/logs/simulator.log` = 1 per page run).

So: a 1920 × 1280 canvas maps exactly onto the plugin's 480 × 320 design box (×0.25), and after the
correction it is **centred** in a 960 × 590 content with 240 px and 135 px of margin on each side —
nothing is clipped.

## Capture sizes (why screenshots are not the oracle)

| reading | value |
|---|---|
| `display.contentWidth` × `contentHeight` | 960 × 590 |
| `display.pixelWidth` × `pixelHeight` | 590 × 960 |
| `display.actualContentWidth` × `actualContentHeight` | 960 × 590 |
| `kwik screenshot` / `display.captureScreen` | 480 × 295 |

Three different sizes for one surface. Screenshots are therefore used as *illustration* (16 of 17
pages show real content: 46–60 distinct colours, mean 40–61), not as a geometric oracle; the numbers
above are the gate. `display.captureScreen` is **not** used at all: taking one inside a page on this
rig perturbs the scene.

## Reproduce

```bash
killall "Corona Simulator"
kwik run . --editor --scale 1x --http-server --skin KwikEditorLandscape
sleep 10
grep -oE "\[framing:[a-zA-Z]+\][^\\]*" .kwik/logs/simulator.log
```
