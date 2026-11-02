# Option pages — decision record

Three implementation questions are built as adjacent page pairs (`docs/DESIGN-BOOK-PAGES.md` §0.1).
Both sides are implemented and build clean; the pick is the owner's, by eye.

| item | A | B | pick | why |
|---|---|---|---|---|
| O1 navigation | `thumbnailNavigation` (kNavi component) | `thumbnailNavigation_grid` (baked image + button grid) | **B** (see below, **wired**) | grid shows all 15 page thumbnails at 64x43 with readable captions; every `go_home` now targets `thumbnailNavigation_grid` |
| O2 frame scope | `group` (mechanical) | `group_annotated` (R1/R2/R3 panels as frame members) | **A** (decided) | mechanical `group` ships; the annotation panels stay an option page — the shipping furniture on the other 12 pages carries none, so A is what the book actually uses |
| O3 text colour | `text` (plugin defaults) | `text_themed` (checked-in palette) | **A** (decided) | default text, now black ink on paper per the owner's instruction (`abf72e0`); `text_themed` keeps the palette as the option page |

All three picks are now recorded (O1 = B, O2 = A, O3 = A). To reverse one:

* **O1 → B** is applied: `Scripts/design_build.sh` points every `go_home` at `thumbnailNavigation_grid` (reversal: change the two `goto_page ... go_home` lines back to `thumbnailNavigation` and rebuild).
* **O2 → B** means every page's furniture gains the three panels (a per-page `layer add` + member list).
* **O3 → B** means the build runs with `TEXT_TEMPLATES=on`, which copies the palette class files over
  the generated ones.

The losing side stays in the book either way: deleting it is what would make the decision invisible
next time.

## O1 measured 2026-10-30 (issues #2 / #3)

Both pages now render their full content (`framing … PASS (0.0,0.0 px)`, 0 Lua errors), so the
comparison is on the pixels, not on the defects:

| | `thumbnailNavigation` (A) | `thumbnailNavigation_grid` (B) |
|---|---|---|
| content | kNavi component, full-screen slide-in strip | 15 image layers + 15 transparent hit targets + 15 labels |
| strip shape | horizontal, `thumbnailWidth/Height 352/232` → **88x58** cells (3:2, unscaled) | 5 columns x 3 rows, 256x150 cells on a 245 design row pitch |
| on the page | the scrollview is `safeActualContentWidth` (960) wide: cells are **88x58** (3:2, correct aspect) and the strip scrolls; it is not confined to the plate | every cell 64x43 content px |
| all 15 visible | scrolls; names inside a 88-wide cell are ~3 px tall, so the strip identifies pages by their layout, not by their names | yes, with captions |
| taps | `kNavi` tap → `composer.gotoScene` + an `ERROR showView` line (known noise) | 15 `page.gotoPage` commands, one per cell |

**Pick: B.** A is kept (it proves the shipped component can be driven from project code, with the
strip re-parented and scaled) but the strip cannot present 15 tap targets legibly on a 480x320 page.
The O1 switch is already applied (see the reversal note above).
