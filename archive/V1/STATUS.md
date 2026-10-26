# Biscuit Comes Home — build status

## Done

| Stage | Tool | Result |
|---|---|---|
| Book scaffold | `kwik new` + `kwik book new biscuit p1 p2 p3` | book `biscuit`, pages p1–p3, in `index.lua` |
| Page layers | `kwik layer add bg --image` + 1920×1200 art | each page has one `bg` image layer reading `assets/images/<page>/bg.png` |
| Cast subjects | guaardvark Cast | 15 Ellie, 16 Biscuit, 17 Dad (characters), 18 Farmhouse Meadow (environment) |
| Reference anchors | Z-Image Turbo, `--style artistic --no-auto-enhance` | 6 gouache anchors per character, uploaded as refs |
| LoRAs | guaardvark `lora_trainer` / RunPod | Ellie `Ellie_v1.safetensors` (local, 480 steps, ~31 min); Biscuit `Biscuit_v1.safetensors` (local, 480 steps, ~31 min); Dad `subject_17_imported_v1.safetensors` (RunPod job `5ee4d260…`, 507 s, imported) |
| Page art | batch image + `subject_ids` | p1 `[15]`, p2 `[15,16]`, p3 `[15,16,17]`, model `zimage-turbo`, seeds 771/772/1187 |
| Asset wiring | `kwik asset link`/`asset check` | `model.lua` consistent, exit 0 |
| Simulator | `kwik run --http-server` + `kwik screenshot` | all 3 pages load, **0 Lua errors** |

Triggers: `ellie_v1`, `biscuit_v1`, `dadfarm_v1` (applied automatically via `subject_ids`).

## Consistency verdict

- **Ellie** — identical across p1, p2, p3: dark springy curls, mustard ribbon, round gold-rimmed
  glasses, sage pinafore over cream shirt, cream tights, red boots. Pose and scale change; identity
  does not.
- **Biscuit** — identical across p2 and p3: scruffy terracotta coat, floppy ears, knotted teal
  bandana. p1 correctly has no puppy.
- **Dad** — p3 only (by design), matches his anchor: green flat cap, short grey beard, rust jumper
  with patched elbows, corduroy trousers.
- **Style** — one medium throughout (gouache + coloured pencil on textured paper); p3 is slightly
  grainier than p1/p2.

## Open defect (unresolved) — root cause narrowed

In the Simulator the page art is drawn at roughly **2× and off-centre**: each page screenshot shows
the lower-right portion of its illustration instead of the whole page. The art files themselves are
correct (1920×1200, full composition — see the three `bg.png` files), and `kwik asset check` is
clean, so this is a layer-geometry/scale problem in the Kwik page, not an asset problem.

What was tried, all still rendering 2×: `width/height` 960×640 vs 1920×1200, `xScale` 0.5 / 0.707 /
1 / 2, `x,y` (0,0) vs (480,320) vs (960,640), `layerAsBg`, `@2x`/`@4x` siblings present vs removed,
clearing the Corona sandbox cache, `kwik run --scale 1x`, and a calibration image (red border = art
edge, blue centre cross) which *did* render full-frame at the same settings.

**The defect is upstream of this project.** The shipped template page (`book/landscape`, untouched)
renders the same way: its content overflows the page frame in the Simulator
(`docs/evidence/control_stock_template_page.png`). So the page art is not mis-wired — the viewer is.

Narrowed facts:

- The editor skin `kwikEditorLandscape.lua` declares `screenWidth = 590, screenHeight = 960` — a
  **portrait** window under a landscape name.
- `config.lua` ships `content = { width = 320, height = 480, scale = "adaptive" }`, so the live canvas
  is derived from that portrait window, while the book's pages are landscape 1.5:1.
- Pinning the canvas (`width 960 / height 640 / scale "letterbox"`) changed the frame but the image
  layer then drew nothing at all, so the plugin's design-space handling is also implicated.

Everything still to try needs a human in the loop: author one page in the Kwik editor (or via the
Photoshop exporter) so the plugin writes its own `layerProps` for this canvas, then diff that file
against ours. That is a GUI step, not a CLI one.

## NEXT ACTION — the one thing left (human, GUI, ~5 min)

**Blocker is upstream, and only a GUI-authored page can settle it.** The Kwik editor plugin is the
only writer of `layerProps` that is guaranteed consistent for this canvas; everything we generated
from the CLI is inferred from source. One authored page, one diff.

### Exact procedure

1. First normalise our three pages — they are currently in *different* states, so a diff would be
   noisy. p1 is the outlier (`960x640` + `bg@2x.png` present + `xScale = 2`); p2/p3 are
   `1920x1200`, no `@2x`, `xScale = 1`. Bring p1 to the p2/p3 shape:

   ```bash
   cd Solar2D/App/biscuit/assets/images/p1 && rm bg@2x.png
   # then set p1/bg.png to 1920x1200 and p1/layers/bg.lua width=1920 height=1200 xScale=1 yScale=1
   ```

2. In the Kwik editor, open book `biscuit`, page `p1`, and **place one image layer by hand**
   (drag/drop the existing `assets/images/p1/bg.png`, set it to fill the page frame, save the page).
   Do not hand-edit the generated Lua afterwards.

3. Diff what the plugin wrote against what we wrote:

   ```bash
   cd /Users/ymmtny/workspace/kwik/biscuit-comes-home
   git stash list >/dev/null; cp Solar2D/App/biscuit/components/p1/layers/bg.lua /tmp/bg.ours.lua
   # after saving in the editor:
   diff -u /tmp/bg.ours.lua Solar2D/App/biscuit/components/p1/layers/bg.lua
   diff -u <(git show :Solar2D/App/biscuit/components/p1/layers/bg_properties.lua 2>/dev/null) \
           Solar2D/App/biscuit/components/p1/layers/bg_properties.lua
   ```

   The interesting fields are `width`, `height`, `x`, `y`, `xScale`, `yScale`, and whether the
   plugin normalises them against `content = 320x480` (`config.lua`) instead of the page's own
   1920x1200 space. That single diff is the missing fact no CLI-only agent can produce.

4. Apply the same normalisation to p2/p3 (they are identical to each other already), re-run
   `kwik run --http-server` + `kwik screenshot`, and re-capture `docs/evidence/final_p*.png`.

### Why this and nothing else

Already exhausted and not worth repeating: all prop sizes (960x640 / 1884x1256 / 1920x1200 /
1920x1280 / 2776x1440), `xScale` 0.5/0.707/1/2, `x,y` at (0,0)/(480,320)/(960,640)/(985,657),
`layerAsBg`, `@2x` present/absent, sandbox clearing, `kwik run --scale 1x`, AmazonFireTV720,
letterboxing to 960x640 (image layer draws nothing), hand-written `display.newImageRect`
(loader returns nil). The stock template page renders identically broken
(`docs/evidence/control_stock_template_page.png`), so this is not our asset wiring.

Supporting facts on disk: editor skin `kwikEditorLandscape.lua` declares `screenWidth = 590,
screenHeight = 960` (portrait under a landscape name); `config.lua` ships
`content = { width = 320, height = 480, scale = "adaptive" }`; the page art is 1.6:1 landscape.

**Do not start new renders or retrain LoRAs for this.** All GPU work is finished.

## To reach 8 pages + covers

1. Render guide scenes 2, 3, 6 and the wildflower finale (all Ellie + Biscuit + Dad as needed), same
   prompts/seed convention, `subject_ids` per page.
2. Front cover: scene render + title lockup; back cover: empty path with paw prints. Both need a
   composed page (title text), best done in the Kwik editor or with `kwik psd`.
3. Resolve the 2× framing defect above before shipping — every page needs the same fix once.
4. `kwik font fetch` for a picture-book face if page text is added; page captions exist in
   `BOOK-BIBLE.md` §3.

## Evidence (docs/evidence/)

| file | what it shows |
|---|---|
| `anchors_ellie.png`, `anchors_biscuit.png`, `anchors_dad.png` | the 6 approved reference anchors per character (the LoRA training sets) |
| `book_art_3pages.png` | the three page illustrations side by side — this is the consistency evidence |
| `final_p1.png`, `final_p2.png`, `final_p3.png` | `kwik screenshot` of each page in the running Simulator |
| `book_3pages.png` | those three screenshots side by side (shows the 2× framing defect) |

Render provenance: `zimage-turbo`, 1024×768, style `artistic`, `auto_enhance: false`,
`subject_ids` p1 `[15]` / p2 `[15,16]` / p3 `[15,16,17]`, seeds 771 / 772 / 1187.
