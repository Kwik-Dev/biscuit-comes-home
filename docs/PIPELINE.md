# Pipeline — Biscuit Comes Home (V2)

Every page is generated from text. Nothing in `Solar2D/App/biscuit/` is
hand-authored: it is emitted from `Photoshop/biscuit/<page>/page.layers.yaml`, and that YAML
comes from `Scripts/book.fountain` through a per-page technical model.

```
Scripts/book.fountain                    the book as a screenplay (source of truth)
        │  Scripts/fountain2pages.py
        ▼
Photoshop/biscuit/<page>/page.model.md               technical model: cast, layers, caption, audio, prompt
Photoshop/biscuit/<page>/page.layers.yaml            paint order + PSD pixel geometry (x/y are centres)
Photoshop/biscuit/<page>/page.audios.yaml            narration + sfx declarations
        │
        │  Scripts/upscale_plates.py ──▶ Photoshop/biscuit/<page>/art/bg-large.png (2776x1852,
        │                                the crop basis for the bleed — see below)
        ├── Scripts/create_layered_psd.py ──▶ Photoshop/biscuit/<page>/page.psd + png/<layer>.png
        │                                      (the human/Photoshop track)
        └── Scripts/layers2lua.py ──────────▶ Solar2D/App/biscuit/components/<page>/layers/*.lua
                                               + assets/images/<page>/<layer>.png
                                               + <page>.lua, index.lua   (the build track)
        │
        └── Scripts/frame_proof.py ─────────▶ docs/evidence/frame_*.png, final_*.png
```

## Where the files live

The page tree root is decided in exactly one place, `Scripts/paths.py`, and every
script imports it (`PAGES_DIR`, `SPRITE_DIR`, `COMPONENTS_DIR`, `ASSETS_DIR`).
`build_book.sh` exports the same value, so a path cannot drift between the
emitter and the builder. `BISCUIT_PAGES_DIR` overrides the root (absolute, or
repo-relative) when you want a scratch tree:

```bash
BISCUIT_PAGES_DIR=/tmp/pages-try Scripts/build_book.sh    # never touches Photoshop/biscuit
```

Art inputs are the only non-text step:

| script | output |
|---|---|
| `Scripts/render_pages.py <page>` | `Photoshop/biscuit/<page>/art/bg.png` — the page plate, 1920×1280, from the model's prompt + Cast `subject_ids` |
| `Scripts/render_layered.py --plates p1 p2 p3` | the same, but character-free (the `layered` pages §H) |
| `Scripts/render_layered.py --sprites …` | `Photoshop/biscuit/_sprites/<character>.png` — one full-body sprite per character, flat backdrop |
| `Scripts/upscale_plates.py --all` | `Photoshop/biscuit/<page>/art/bg-large.png` — the approved 1920×1280 plate enlarged to 2776×1852, the single source both plates are cropped from |
| `Scripts/render_audio.py --generate` | `Solar2D/App/biscuit/assets/audios/narration_<page>.wav` through Guaardvark Audio Foundry (Kokoro TTS) |
| `Scripts/cast_sheets.py --render` | `cast/<character>/png/<view>.png` — the eight §D2 views per character |

## Build

```bash
# one-time
uv venv .venv && uv pip install --python .venv/bin/python pyyaml pillow psd-tools

# everything, from the Fountain down
Scripts/build_book.sh

# verify without writing (CI gate)
Scripts/build_book.sh --check
.venv/bin/python Scripts/render_audio.py --check
kwik asset check            # exit 0
```

`build_book.sh` ends with `Scripts/asset_gate.py` — the proof step. It hashes
every installed `Solar2D/App/biscuit/assets/images/<page>/<layer>.png` against
the processed source it came from, and hashes each **PSD's** `bg` layer against
that same source by decoded RGBA, so a PSD re-emitted after an install cannot
pass unnoticed:

```
== 6/6 asset gate (installed PNGs vs sources, PSD bg)
ok: 10/10 pages, 33/33 layer images match
```

A mismatch exits 1 and names the offender:
`p2/caption: installed dd7da935… != source 8c6b6f4e…`.

Step 8/8 is `Scripts/overscan_check.py`, and it asserts the bleed is real pixels:

```
== 8/8 overscan join (seam delta, reflection test)
ok: 10/10 page(s) — bleed is a crop, no reflection, seams interior-like
```

Per page it prints `bleed cols 856: 856 = source column at x (crop), 0 = seam
reflection (must be low)` and `seam L/R 3.3/3.59 (interior 2.84)`. Four
assertions: the plate is exactly the centre crop of `art/bg-large.png`; the crop
is centred (|top−bottom| ≤ 1); **every bleed column equals the source column at
the same coordinate** — the test that catches a reflected band, since a mirror
permutes columns instead of reproducing them; and the seam delta is
interior-like. There is no synthesised pixel left to eyeball.

Then run it:

```bash
kwik run . --skin kwikEditorLandscape      # 960x590 landscape window
kwik screenshot --book biscuit --page p3 --out docs/evidence/sim_raw_p3.png
```

## Geometry contract

`layerProps` are **PSD pixels in a 4× space**; `x`/`y` are layer **centres**;
`xScale`/`yScale` must never appear (see `docs/evidence/geometry-report.md`).

| role | size |
|---|---|
| page canvas / safe area | 1920 × 1280 (= 480 × 320 design units) |
| background layer (overscan) | 2776 × 1440, bleeding 107 / 20 design units past the frame |
| cast sheet canvas | 1280 × 1920, every view a full-canvas layer at (640, 960) |

`Solar2D/config.lua` is authored **portrait** (`590 × 960`, `scale = "letterbox"`)
so the rotated landscape content space is 960 × 590 — see §C.5/§C.6.

## Layered pages

`p1`–`p3` are `layered` (§H): the plate carries the setting and no characters,
and each character is its own image layer with `transparent_color: auto`, keyed
from one sprite reused across pages. `Photoshop/biscuit/<page>/page.layers.yaml` is the
paint order, and `layers2lua.py` emits one Lua file per layer in that order:

```
components/p3/layers/: bg, dad, ellie, biscuit, caption_scrim, caption
```

`p4`–`p8`, `cover` and `back` are `baked`: one plate with the characters in it,
plus the caption scrim and caption layers.

## Audio status

Narration is real: `Scripts/render_audio.py` calls Guaardvark Audio Foundry
(Kokoro, `af_heart`) and writes the exact filenames `page.audios.yaml` declares.
SFX and music lines are **declared but not generated** — the Audio Foundry FX and
music backends are CUDA-only on this machine — and `page.model.md` marks each
entry `generated` or `**not generated** (placeholder)`.
