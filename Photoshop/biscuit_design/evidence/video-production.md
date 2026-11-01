# Video page — what can and cannot be captured

`video` (`App/biscuit_design/components/video`) plays `assets/videos/design_slate.mp4` through the
plugin's `components.kwik.layer_video`, i.e. a **native video object** (`native.newVideo`).

## Why there is no picture of the slate here

A native video is not part of the Corona display tree, so none of the in-process capture paths include
it:

| path | result |
|---|---|
| `display.save(display.getCurrentStage())` | page renders (1008 colours), video region is a flat grey surface (89 colours) |
| plugin recorder (`/api/recording/start`, the path that DID expose the sprite bug) | page renders (692 colours), video region absent |
| macOS `screencapture` | unavailable in this environment — `could not create image from display` |

`evidence/video.png` is therefore the page without the native surface. That is a capture limitation,
not a page defect — the same limitation the editor acknowledges by switching the object off by default
(`layer_video.lua:40`, `turnOffNativeVideo = true` in the development block).

## What was verified instead, in production mode

`env.mode = "production"` (`editor = false`, `turnOffNativeVideo = false`), page `video`, 0 Lua errors:

```
[probe-vid] obj=table: 0xaee150840  x=480 y=270  w=240 h=135  vis=false   <- at create (poster mode)
[probe-vid] after tap               vis=true    w=240 h=135                <- go_vplay ran
native object exposes: duration=nil totalTime=6 currentTime=0 isMuted=false
go_vplay ok=true   go_vpause ok=true   go_vresume ok=true   go_vmute ok=true
```

* the object is sized to the `screen` rect (240x135 at 480,270 — it was 960x540 before `fe8688b`),
* `play` flips `isVisible` to true (`keepImage` poster mode),
* `resume` now routes to `AC.Video:play` because `videoAction` has no `resume` method (`316650c`),
* `play` after the end seeks to 0 using `totalTime`/`currentTime` (`316650c`),
* the asset itself is a valid 6.0 s h264 file: `design_media.py --check` → `slate 6.0 s @ 30 fps`.

The operator confirmed playback on screen in a production run on 2026-11-01 (issue #14), which is the
only verification available for a native surface.
