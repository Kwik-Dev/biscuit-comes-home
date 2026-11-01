# Interaction page — the red bounds outline

`evidence/interaction.png` was taken in `env.mode = "production"` and has **no** red outline around the
page. The outline only exists inside the **editor** canvas, where the Kwik editor draws its own page
bounds guide; it is not part of `UI.sceneGroup` (the scene dump lists only the card, furniture, the four
interaction panels and their labels — nothing that could draw a rectangle around the plate), and it is
not a layer in the generated scene.

Measured:

| mode | outline |
|---|---|
| `env.mode = "production"` (`editor = false`) | **absent** — `app_interaction.png`, 1147 colours |
| `env.mode = "development"` (`editor = true`) | present — editor chrome over the canvas |

So the review note "unexplained red bounds outline" resolves to editor chrome, not to the page. The
page itself: title, four labelled panels (`button`, `drag`, `scroll`, `spin`), the gold flash square,
the scroll paragraph clipped inside its viewport, footer plate — all inside the 480x320 plate.

Operator confirmed tap / drag / spin; the scroll payload was extended to a real paragraph in `ea1912f`
and its geometry made explicit (`area = manual`, top 292.5 / left 340 / 110x75, scrollHeight 225)
because `area = object` sized the viewport from the panel's `x`/`y` before the editor had positioned it.
