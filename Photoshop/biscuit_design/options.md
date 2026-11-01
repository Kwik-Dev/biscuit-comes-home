# Option pages — decision record

Three implementation questions are built as adjacent page pairs (`docs/DESIGN-BOOK-PAGES.md` §0.1).
Both sides are implemented and build clean; the pick is the owner's, by eye.

| item | A | B | pick | why |
|---|---|---|---|---|
| O1 navigation | `thumbnailNavigation` (kNavi component) | `thumbnailNavigation_grid` (baked image + button grid) | **B** (see below) | grid shows all 15 at 64x43 with readable captions; the kNavi strip only fits the page at 22x33 |
| O2 frame scope | `group` (mechanical) | `group_annotated` (R1/R2/R3 panels as frame members) | **A** (decided) | mechanical `group` ships; the annotation panels stay an option page — the shipping furniture on the other 12 pages carries none, so A is what the book actually uses |
| O3 text colour | `text` (plugin defaults) | `text_themed` (checked-in palette) | **A** (decided) | default text, now black ink on paper per the owner's instruction (`abf72e0`); `text_themed` keeps the palette as the option page |

All three picks are now recorded (O1 = B, O2 = A, O3 = A). To reverse one:

* **O1 → B** means one command: `kwik command set go_home --pages <all> --actions '[{"command":"page.gotoPage","params":{"pageName":"thumbnailNavigation_grid","effect":"fade","delay":0,"duration":0}}]'`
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
| strip shape | horizontal, `thumbnailWidth 176` → 44x66 before scaling | 5 columns x 3 rows, 256x171 cells (3:2) |
| on the page | the scrollview is always `safeActualContentWidth` (960) wide, so the strip is scaled 0.5 to stay inside the 480x320 plate: **22x33 per thumbnail** | every cell 64x43 content px |
| all 15 visible | yes, but tiny and hard to tap | yes, at ~3x the area |
| taps | `kNavi` tap → `composer.gotoScene` + an `ERROR showView` line (known noise) | 15 `page.gotoPage` commands, one per cell |

**Pick: B.** A is kept (it proves the shipped component can be driven from project code, with the
strip re-parented and scaled) but the strip cannot present 15 tap targets legibly on a 480x320 page.
Switching `go_home` to B is the one command in the table above.
