# Biscuit Comes Home

A three-page children's book about a puppy, generated from text — and the pipeline that makes
it reproducible. Ten pages (cover, eight spreads, back) are built from a single Fountain
screenplay: Cast LoRAs from Guaardvark render the art, and a YAML layer spec drives **both** a
layered Photoshop document and the Solar2D Lua that the app runs.

The point of the repo is not the book. It is that every pixel is *derived* from text and every
step can be re-run and checked.

```
Scripts/book.fountain                       the only authored source
  → Photoshop/biscuit/<page>/page.model.md   technical model: prompts, subject_ids, provenance
  → Photoshop/biscuit/<page>/page.layers.yaml  the layer stack, in PSD pixels
  → Photoshop/biscuit/<page>/page.audios.yaml  narration / sfx cues
  → page.psd + png/<layer>.png               Photoshop track
  → Solar2D/App/biscuit/components/<page>/layers/*.lua   build artefact
  → Solar2D/App/biscuit/assets/images/       installed assets, md5-gated
```

## Build

```bash
uv venv .venv && uv pip install --python .venv/bin/python pyyaml pillow psd-tools

Scripts/build_book.sh            # rebuild everything from Scripts/book.fountain
Scripts/build_book.sh --check    # verify only; non-zero exit on any drift
```

Art generation needs a running Guaardvark (`http://127.0.0.1:5055`) with the Cast subjects
15/16/17/18 trained; everything after that is deterministic.

## Gates

| command | proves |
|---|---|
| `Scripts/build_book.sh --check` | the whole chain still matches the sources |
| `Scripts/asset_gate.py` | every installed layer image md5-matches its source |
| `Scripts/overscan_check.py` | the bleed is a crop of a larger source — **zero** mirrored columns |
| `Scripts/frame_proof.py` | layers sit inside the 1920×1280 page frame |
| `kwik asset check` | Kwik's own asset graph is consistent |

## What is not in git

`page.psd`, `png/`, `art/bg-large.png`, the emitted Solar2D assets, `.venv/` and the cast
sheets are all derived — `Scripts/build_book.sh` regenerates them. The journey videos and
PDFs live on disk only.

## Video track

The same Fountain also drives a ten-clip animated adaptation — no separate story
source, no re-rendered art:

```
Scripts/book.fountain                       story, captions, cast  (authored)
Scripts/book.video.yaml                     beat, motion, camera   (authored)
  → Photoshop/biscuit/video/stories.yaml     the ten stories, prompts resolved
  → Photoshop/biscuit/video/requests/*.json  ready-to-POST i2v bodies
  → Photoshop/biscuit/video/frames/*.png     1280x720 i2v reference frames
```

```bash
python3 Scripts/video_stories.py --frames   # rebuild stories, requests, frames
python3 Scripts/video_stories.py --check    # gate (also step 9 of build_book.sh)
```

For the app, clips are re-encoded to Ogg Theora for `plugin.movie` (video as a
Solar2D display object): `Scripts/to_ogv.py encode out/clip.mp4 --install`. Theora
has no alpha, so transparency is the green clip + a runtime
`filter.chromaKey` — see [`docs/VIDEO-PRODUCTION.md`](docs/VIDEO-PRODUCTION.md) §5b.

The player is a **Kwik book** — `Solar2D/App/biscuit-video/`, the ten pages as page
turns, driven by the `ogv` custom class
(`Solar2D/custom/components/ogv.lua`) that plays a clip as a display object via
`plugin.movie`. No standalone `config.lua`/`main.lua`: it hangs off the enclosing
`Solar2D` project like `App/biscuit` does.

```bash
python3 Scripts/video_stories.py --app    # book scenes + components + assets
```

Guaardvark cannot write a transparent video (H.264/H.265 `yuv420p` only), so
characters that must move independently of the plate are rendered on a flat
`#00B140` field and keyed by `Scripts/chroma_key.py` (`probe` → `key` → `verify`).
The default ten clips avoid keying entirely by animating the approved page frame.
Full spec, constraints and failure modes: [`docs/VIDEO-PRODUCTION.md`](docs/VIDEO-PRODUCTION.md).

## Docs

- [`docs/KWIK-PROJECT-WORKFLOW.md`](docs/KWIK-PROJECT-WORKFLOW.md) — **start here to build a new
  project**: the five books this repo ships (`biscuit`, `biscuit_sprites`, `biscuit_design`,
  `biscuit-video`, `biscuit-video-cropped`), the seven stages that make them from nothing, and how
  an agent drives the `kwik` CLI and the `guaardvark` backend. Diagram:
  [`docs/figures/kwik-project-workflow.png`](docs/figures/kwik-project-workflow.png).
- [`docs/KWIK-PROJECT-WORKFLOW_jp.md`](docs/KWIK-PROJECT-WORKFLOW_jp.md) — 同じ文書の日本語版
  （本文のみ翻訳、コマンド・パス・ゲート出力・プロンプトは英語版と同一）。
- [`docs/PAGE-GENERATION-PROCESS.md`](docs/PAGE-GENERATION-PROCESS.md) — the general procedure,
  written so it transfers to another book: contracts, stages, failure modes, invariants.
- [`docs/PAGE-GENERATION-PLAN.md`](docs/PAGE-GENERATION-PLAN.md) — this book's design record;
  §L is the final state, including the bleed defect and the known gaps.
- [`docs/journey-rebuild.html`](docs/journey-rebuild.html) — what it took, hour by hour
  (Japanese: `journey-rebuild_jp.html`).
- [`docs/journey-report.pdf`](docs/journey-report.pdf) — the preceding book build, for context
  (English PDF; Japanese HTML: `journey-report_jp.html`).
- [`docs/VIDEO-HANDOFF.md`](docs/VIDEO-HANDOFF.md) — **current**: what is left to
  render for the video book, and every plugin/Simulator gotcha needed to do it.
- `docs/evidence/verification.md` — the completion evidence.
- [`docs/KWIK-CLI-EXAMPLES.md`](docs/KWIK-CLI-EXAMPLES.md) and [`docs/GUAARDVARK-CLI-EXAMPLES.md`](docs/GUAARDVARK-CLI-EXAMPLES.md) — real command/output pairs from the sessions that built this: what to type, and what it actually printed.

## Three numbers

- page frame **1920×1280** (1.5:1) — every layer coordinate is in these pixels
- device plate **2776×1440** (1.928:1) — the bleed exists only to cover this difference
- design space **480×320** at 2× — `layerProps` are PSD pixels, the plugin scales them

`xScale`/`yScale` never appear in `layerProps`; a bleed is always a crop, never a reflection.
