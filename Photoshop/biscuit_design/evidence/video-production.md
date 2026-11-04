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
* `play` after the end restarts the clip: `pause() -> seek(0) -> play()`. Measured, because a bare
  `play()` and even `seek(0)+play()` left the counter at 6/6 on this build; the working sequence is in
  the build's injected `didShow` and the transcript is `video-counter.log`.
* the asset itself is a valid 6.0 s h264 file: `design_media.py --check` → `slate 6.0 s @ 30 fps`.

The operator confirmed playback on screen in a production run on 2026-11-01 (issue #14), which is the
only verification available for a native surface.

## Counter transcript (`video-counter.log`)

The native player exposes `currentTime`/`totalTime` (no `duration`, no `isPlaying`), so playback,
pause, resume and restart were measured from the counter itself rather than from pixels:

```
[vcounter] created   t=0/6              vis=false      <- poster mode, video object created
[vcounter] playing   t=1.200098334/6    vis=true       <- go_vplay: playing and revealed
[vcounter] paused    t=1.200838584/6    vis=true       <- go_vpause: frozen for 900 ms
[vcounter] resumed   t=2.403062917/6    vis=true       <- go_vresume: playing again
[vcounter] ended     t=0.341576125/6    vis=true       <- 6.5 s later: at the end, restarted from 0
[vcounter] restarted t=1.57953275/6     vis=true       <- still playing 1.2 s after the restart
```

`go_vmute` was dispatched between resume and end (no error). 0 Lua errors across the run.
