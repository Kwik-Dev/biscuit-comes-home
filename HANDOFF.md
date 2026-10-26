# Handoff — 2026-10-26

State of the page pipeline, the decisions behind it, and what a successor should do next.
Written at the end of the rebuild goal (`mvoqbfju-vmpbkl`), accepted 21:06 JST.

Repo: `git@github.com:Kwik-Dev/biscuit-comes-home` · branch `main` · 552 files · 87.5 MB tracked.
Everything builds from `Scripts/book.fountain`; `Scripts/build_book.sh --check` is the gate.

---

## 1. Where things stand

| | |
|---|---|
| Pages | 10 (`cover`, `p1`–`p8`, `back`), built from one Fountain source |
| Layers | 4–6 per page: `bg`, character sprites, `caption_scrim`, `caption` — each its own PNG and Lua |
| Bleed | 2776×1440 = centre crop of `art/bg-large.png` (2776×1852); **0 mirrored columns** |
| Audio | `narration_p1..p8.wav` generated; **sfx declared only** |
| Gates | `build_book.sh --check`, `asset_gate.py`, `overscan_check.py`, `frame_proof.py`, `kwik asset check` — all green |
| Not tracked | `*.psd`, `png/`, `art/bg-large.png`, emitted Solar2D assets, `archive/V1/`, `.venv/`, `*.mp4`, `*.pdf` |

Evidence of completion: `docs/evidence/verification.md` and `simulator-run.log`
(10 page GETs / 0 error lines).

## 2. Decisions taken, and why — do not undo these without a reason

1. **A bleed is a crop, never a synthesis.** The first build used `extend: mirror`, which reflects
   the *opposite* edge: the right 428 px equalled `art[:, 0:428]` flipped (mean diff 0.0) and the
   seam delta was 42.9 against 2.7 for ordinary columns — the "second cottage". Fix: enlarge once
   to 2776×1852, crop both plates concentrically. `overscan_check.py` now asserts that **zero**
   bleed columns are a mirrored source column; continuity alone would have passed the broken build.
2. **`layerProps` are PSD pixels verbatim; `x`/`y` are layer centres; no `xScale`/`yScale`.** Per-axis
   scale is what made the original geometry un-debuggable.
3. **One path module** (`Scripts/paths.py`, `BISCUIT_PAGES_DIR` overrides). Five hard-coded `pages/`
   literals is how the tree move nearly broke the asset chain.
4. **The page tree lives under `Photoshop/biscuit/`** — it is authored artwork, not build output.
5. **Lanczos, not a GAN upscaler, for the large source.** Guaardvark's upscaling service is CPU-only
   on this box (`gpu: N/A`): HAT-L held a core for minutes without finishing, Real-ESRGAN did not
   complete a 480×320 tile in three. `--engine guaardvark` is kept for a GPU box.
6. **Derived artefacts stay out of git.** PSDs alone are 208 MB and regenerate.

## 3. Open items, in the order I would take them

| # | Item | Why it matters | Effort |
|---|---|---|---|
| 1 | **Add a LICENSE** | currently all-rights-reserved by omission; a decision only the owner can make (MIT / Apache-2.0 / proprietary) | 1 min |
| 2 | **Extend `asset_gate.py` to the `bg-large` leg** | it proves installed-vs-`png/`, not `art/bg-large.png → png/bg.png`; that leg is where the mirror bug lived | 1 h |
| 3 | **CI: run `build_book.sh --check` on push** | the gates exist but nothing runs them automatically; a broken emitter can land silently | 1 h |
| 4 | **Generate or delete the sfx cues** | `page.audios.yaml` declares `sfx_*.wav`; no files exist. Either render them through Audio Foundry or mark `ungenerated` in the model | 2 h |
| 5 | **A real Photoshop layer-stack screenshot for the reports** | blocked on macOS Screen Recording + Automation permission for the session host; the psd-tools panel stands in. `open -a "Adobe Photoshop 2026" Photoshop/biscuit/p3/page.psd` then capture the Layers panel | 10 min once permitted |
| 6 | **Publish videos/PDFs as a GitHub Release** | four mp4 + three pdf are on disk only; releases are the right home, not history | 30 min |
| 7 | **Phase 2b: human Photoshop round-trip** | open a PSD, refine by hand, optionally re-publish one page via the Kwik UXP exporter, diff against the emitted Lua. An empty diff is the strongest possible proof of §C | half day |
| 8 | **Cast sheets for the environment subject** | Ellie/Biscuit/Dad have 8 views each; `Farmhouse Meadow` does not (may be out of scope by design — confirm) | 1 h |

Do **not** "fix" the page art by re-rendering to improve the bleed: the plates are approved, and a
re-render changes composition and invalidates every md5 in `page.model.md`.

## 4. Tooling defects found on the way (upstream, worth filing)

**pi-goal-x — completion auditor.** The verdict step is a model call with **no timeout**; when the
provider stalls, the audit hangs at "Final decision" indefinitely (observed 4×, 8–10 min each) and a
non-answer is recorded as `disapproved`. Twice it returned a one-line stub and still rejected.
Consequence: a finished goal becomes uncompletable and the agent re-requests completion in a loop.
Fix: timeout + retry on the verdict call, and reject stub reports as *inconclusive*, not as failure.

**pi — session resilience.** A transcript that grows past ~34.5 MB makes every request fail with
`400 failed to read request body` (seen twice, at 34,501,224 and 34,513,277 bytes). One `read` of a
multi-MB PNG is enough to get there. `/compact` cannot rescue it (it re-sends nearly the same body);
only a process restart works. Mitigations that did work: never `read` full-size images (downscale
first, or verify by `md5`/`sips`), keep tool output to `tail`/`grep`, and write `STATUS.md` after each
step so a restart costs nothing.

**Guaardvark — training path.** A transient GPU-gate cooldown reply ("try again in 6.5s") permanently
marks a subject `failed`; and a RunPod job polled with a 10 s read timeout is abandoned mid-flight,
orphaning a checkpoint that later completes. Both cost hours here: one LoRA was trained three times
"unsuccessfully" before being recovered by hand from a presigned URL.

## 5. Reusable output of this work

- `~/.pi/agent/skills/kwik-page-pipeline/SKILL.md` — this pipeline, routed by symptom.
- `~/.pi/agent/skills/journey-report/` — the report + video generator used for
  `docs/journey-rebuild*.html/mp4` (self-contained HTML, captioned scroll-through video).
- `docs/PAGE-GENERATION-PROCESS.md` — the general procedure, transferable to another book.
- `docs/PAGE-GENERATION-PLAN.md` §L — the final state and the defect this section exists to stop.

## 6. If the tree must move again

Move `Photoshop/biscuit`, change **one** constant (`PAGES_DIR` in `Scripts/paths.py`), then prove:
`build_book.sh --check` exit 0 → `asset_gate.py` 10/10 → `overscan_check.py` 10/10 → `kwik asset check`
exit 0 → Simulator run with 0 error lines. A move that breaks the asset chain is worse than the old
tree; the gate is what tells you.
