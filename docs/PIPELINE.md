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
        ├── Scripts/layers2lua.py ──────────▶ Solar2D/App/biscuit/components/<page>/layers/*.lua
        │                                      + assets/images/<page>/<layer>.png
        │                                      + <page>.lua, index.lua   (the build track)
        └── Scripts/psd_thumbnails.py ──────▶ Photoshop/biscuit/<page>/thumbnail.jpg (384 px,
                                               the exporter panel's row preview)
        │
        └── Scripts/frame_proof.py ─────────▶ docs/evidence/frame_*.png, final_*.png
```

## Start here if you are building another project

[`KWIK-PROJECT-WORKFLOW.md`](KWIK-PROJECT-WORKFLOW.md) is the project-level procedure: the five
books in this repo, the seven stages from scaffold to gate, and the `kwik` / `guaardvark`
commands an agent should use at each one. This document is the reference for one book's tree.

## Where the files live

The page tree root is decided in exactly one place, `Scripts/paths.py`, and every
script imports it (`PAGES_DIR`, `SPRITE_DIR`, `COMPONENTS_DIR`, `ASSETS_DIR`).
`build_book.sh` exports the same value, so a path cannot drift between the
emitter and the builder. `BISCUIT_PAGES_DIR` overrides the root (absolute, or
repo-relative) when you want a scratch tree:

```bash
BISCUIT_PAGES_DIR=/tmp/pages-try Scripts/build_book.sh    # never touches Photoshop/biscuit
```

### Flat PSD links in `Photoshop/biscuit/`

Each page's PSD lives at `Photoshop/biscuit/<page>/page.psd`, one directory per
page, so the root of the tree shows no PSDs. To open any page quickly, link each
PSD into the `biscuit` root as `<page>.psd`:

```bash
cd Photoshop/biscuit && for d in back cover p1 p2 p3 p4 p5 p6 p7 p8; do
  ln -sfn "$d/page.psd" "$d.psd"
done
```

The targets are **relative** (`p1.psd -> p1/page.psd`), so the links survive
moving or cloning the tree, and `ln -sfn` makes the loop safe to re-run. The
links are convenience only: nothing in the pipeline reads or writes them, and
they are not build artifacts — `page.psd` stays the single source of truth.

Art inputs are the only non-text step:

| script | output |
|---|---|
| `Scripts/render_pages.py <page>` | `Photoshop/biscuit/<page>/art/bg.png` — the page plate, 1920×1280, from the model's prompt + Cast `subject_ids` |
| `Scripts/render_layered.py --plates p1 p2 p3` | the same, but character-free (the `layered` pages §H) |
| `Scripts/render_layered.py --sprites …` | `Photoshop/biscuit/_sprites/<character>.png` — one full-body sprite per character, flat backdrop |
| `Scripts/upscale_plates.py --all` | `Photoshop/biscuit/<page>/art/bg-large.png` — the approved 1920×1280 plate enlarged to 2776×1852, the single source both plates are cropped from |
| `Scripts/render_audio.py --generate` | `Solar2D/App/biscuit/assets/audios/narration_<page>.wav` through Guaardvark Audio Foundry (Kokoro TTS) |
| `Scripts/cast_sheets.py --render` | `cast/<character>/png/<view>.png` — the eight §D2 views per character |

## The exporter panel's folders (`kwik.json`)

The Photoshop panel (`kwik5-exporter`) needs three folders before it can export:
the project root, the Photoshop folder holding the pages, and the Solar2D book.
Normally it derives them from the project root — but **this project is the case
where it cannot**: `.kwik/project.json` has no `book` field, and
`Solar2D/App/` holds two folders (`biscuit` and `book`), so the "exactly one
folder" fallback declines too. The folders are therefore stated explicitly, in
the panel's own config file:

```
macOS    ~/Library/Application Support/Adobe/UXP/PluginsStorage/PHSP/<ver>/<channel>/com.kwiksher.kwik5.exporter/PluginData/kwik.json
Windows  %APPDATA%\Adobe\UXP\PluginsStorage\PHSP\<ver>\<channel>\com.kwiksher.kwik5.exporter\PluginData\kwik.json
```

`PHSP` is Photoshop (`PHSPBETA` for beta), `<channel>` is `Developer` for a UDT
load and `External` for a marketplace install, and `<ver>` is the host major
version (`27` here). On Windows `%APPDATA%` is
`C:\Users\<you>\AppData\Roaming`. The path is keyed by host version, so a
Photoshop upgrade leaves the old folder behind and starts a new one. The panel
prints the resolved path once in its console on the first start, and
`kwik exporter run project.status --json` returns it as `data.config` — that is
the reliable way to find it on a machine you do not control.

The file is **outside the repo** (it is the plugin's storage, not the project's)
and is not a build artifact. Restore it with:

**macOS**

```bash
mkdir -p "$HOME/Library/Application Support/Adobe/UXP/PluginsStorage/PHSP/27/Developer/com.kwiksher.kwik5.exporter/PluginData"
cat > "$HOME/Library/Application Support/Adobe/UXP/PluginsStorage/PHSP/27/Developer/com.kwiksher.kwik5.exporter/PluginData/kwik.json" <<'JSON'
{
  "version": 1,
  "root": "/Users/ymmtny/workspace/kwik/biscuit-comes-home",
  "psdFolder": "/Users/ymmtny/workspace/kwik/biscuit-comes-home/Photoshop/biscuit",
  "book": "biscuit",
  "bookFolder": "/Users/ymmtny/workspace/kwik/biscuit-comes-home/Solar2D/App/biscuit"
}
JSON
```

**Windows** — forward slashes in the JSON, so nothing has to be
backslash-escaped (UXP takes either, and a single `\` is an invalid JSON escape):

```powershell
$dir = "$env:APPDATA\Adobe\UXP\PluginsStorage\PHSP\27\Developer\com.kwiksher.kwik5.exporter\PluginData"
$repo = "C:/Users/<you>/workspace/kwik/biscuit-comes-home"   # <- this checkout
New-Item -ItemType Directory -Force -Path $dir | Out-Null
@{
  version    = 1
  root       = $repo
  psdFolder  = "$repo/Photoshop/biscuit"
  book       = "biscuit"
  bookFolder = "$repo/Solar2D/App/biscuit"
} | ConvertTo-Json | Set-Content -Encoding UTF8 "$dir\kwik.json"
```

The `-Encoding UTF8` is belt-and-braces: PowerShell 5.1 writes a BOM with it
(7.x does not), and while the panel strips a BOM before parsing — so a
BOM-prefixed file still loads — an editor or a `jq` on the other side may not.

Only `root` is strictly required — the other three can be omitted and the panel
derives them — but here they are the point: `Photoshop/book` also exists, and
nothing in the project marks `biscuit` as the live one. Paths must be absolute
(a relative path would resolve against Photoshop's working directory). On
Windows write them with forward slashes (`C:/Users/…`), which JSON takes as-is;
a backslash would have to be doubled (`"C:\\Users\\…"`) and a single one is an
invalid escape. A UTF-8 BOM at the start of the file is tolerated.
`updatedAt` is optional and stamped by the panel; unknown keys are preserved.

How it behaves:

* **Panel → file**: rewritten on every start and after any command that moved
the session (`project.open`, `psd.scan`, `book.select`), so the file always
mirrors the live session.
* **File → panel**: re-read every 2 s. A different `root` re-points the panel;
the same root with different folders just updates the session. So writing the
file is enough — no picker, no reload.
* **Precedence**: `kwik.json`, then the panel's older `localStorage` memories.
A path that no longer exists falls through to the folder picker.
* **Not the same file as `kwikconfig.json`**, which lives next to the pages
(`Photoshop/biscuit/kwikconfig.json`) and holds `{output, ignored}` for one psd
folder.

If you would rather make the repo self-describing, add `"book": "biscuit"` to
`.kwik/project.json` — then `project.open` derives both folders itself and the
config file only has to carry the root. Until then, drive the folders through
the CLI, which writes the same file for you:

```bash
kwik exporter project open "$PWD"
kwik exporter open "$PWD/Photoshop/biscuit"      # = psd.scan
kwik exporter book select "$PWD/Solar2D/App/biscuit"
```

Same three lines on Windows (PowerShell), which is the route to prefer there —
it writes the config without anyone having to know where `%APPDATA%` puts it:

```powershell
kwik exporter project open "$PWD"
kwik exporter open "$PWD\Photoshop\biscuit"
kwik exporter book select "$PWD\Solar2D\App\biscuit"
```

On Windows this path needs nothing from the JSON: the CLI resolves the paths,
and the `.exe`/`kwik` shim passes them through unchanged.

## Panel thumbnails

The exporter panel's **Photoshop Files** list draws a preview per row, so a page
can be recognised by its picture instead of its name. The preview comes from the
first of these that exists:

1. the thumbnail **embedded in the .psd** — free, and what Photoshop itself writes
   on save;
2. `Photoshop/biscuit/<page>/thumbnail.jpg` — written by `Scripts/psd_thumbnails.py`
   (step 3c of `build_book.sh`);
3. `Photoshop/biscuit/<page>/art/bg-large.png`, then `art/bg.png` — the plates, as
   a last resort.

Step 2 exists because **our PSDs have no embedded preview**: `create_layered_psd.py`
writes them with `psd-tools`, and the only image resource it emits is the ICC
profile (1057). A Photoshop round-trip would add one, but it would also re-save the
file, so the panel gets a generated 384 px JPEG instead — ~25 KB per page, which
keeps ten rows to a few hundred KB of reads rather than 200 MB of PSD.

```bash
Scripts/psd_thumbnails.py                  # every page
Scripts/psd_thumbnails.py p1 p3 --width 512
Scripts/psd_thumbnails.py --check          # verify, write nothing
```

The composite is built layer by layer from `png/<layer>.png` with the same
arithmetic as `frame_proof.py` (§ "Geometry contract"), not with
`PSDImage.composite()` — see that file's note about psd-tools dropping per-layer
alpha.

`--check` encodes each preview in memory and compares it byte for byte with the file
on disk. Thumbnails used to be skipped in `--check` as "cosmetic"; they are gated now,
because a stale preview is what a buyer sees while the page behind it has moved — p5
shipped one. Both books run it: `build_book.sh` step 3c and `build_sprites_book.sh`
step 3/5.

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

Step 5/9 is `Scripts/frame_proof.py --all --check`: it draws `frame_<page>.png` and
`final_<page>.png` in memory and diffs them against `docs/evidence/`, so a proof left
stale by a later art fix fails the gate instead of being silently re-rendered during a
verify run.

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

## The sprite catalogue book (`biscuit_sprites`)

The story book stages one still per character per page, so the pose library is invisible in it.
`biscuit_sprites` is the index of that library: one page per character showing **every** still, a
page for the props, and a contact page with everything at thumbnail size. It is a real Kwik book
(`Solar2D/App/biscuit_sprites/`), built by the same generators with `KWIK_BOOK` pointed at it:

```bash
Scripts/build_sprites_book.sh            # build
Scripts/build_sprites_book.sh --check    # verify only
```

| page | shows |
|---|---|
| `ellie` | standing, walking, running, playing, crouching, washing, seated, sleeping |
| `biscuit` | standing, running, jumping-up, sitting, wet-shake, muddy, sleeping |
| `dad` | standing, hand-on-frame, kneeling, towel-hands, seated |
| `props` | `mud-pool` |
| `all` | every still above, thumbnails only |

Page layout follows the reference sprite bench in the design book
(`Solar2D/App/biscuit_design/components/sprite/`, `docs/DESIGN-BOOK-PAGES.md` §2.5): cream card, a
dark stage panel the keyed stills read against, a title and legend, then the stills in a uniform
grid with each frame labelled. The difference is the job — the design book's bench proves one sheet
through a loader, this book shows the library with names on it.

Every still is read from `Photoshop/biscuit/_sprites/`, so the catalogue cannot drift from the art
the story pages stage: add a pose there, re-run `build_sprites_book.sh`, and it appears on its
character's page and on `all`.

To open it, point the runner at the book **and** one of its pages (`Solar2D/main.lua`):

```lua
env.book = "biscuit_sprites"
env.page = "ellie"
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
