# Biscuit Comes Home — production bible

Working title: **Biscuit Comes Home**
Source story and prompts: neolemon.com *How to Illustrate a Children's Book with AI: The Full
Masterclass Workflow* (farmhouse example). Cast, background and scene wording below are taken
from that guide so the render prompts and the reference workflow stay in one place.

Kwik project: `~/workspace/kwik/biscuit-comes-home` (book `biscuit`, pages `p1 p2 p3`).
Images: Guaardvark (Z-Image Turbo, `subject_ids` = Cast LoRAs). Book: Kwik 5 / Solar2D.

---

## 0. Art direction (applies to every image)

> Hand-painted children's picture-book illustration in gouache and coloured pencil on textured paper:
> muted earthy palette of mustard, terracotta, sage and cream, simple flat shapes with visible brush
> edges, gentle paper grain, warm afternoon light, square-to-landscape page framing.
> No 3D render, no photorealism, no glossy mascot look, no text, no lettering, no watermarks.

Deliberately **not** the Neolemon/Pixar 3D look: the cast, the outfits and the rendering style are
original to this book.

---

## 1. Characters

| tag | Cast subject | description (generation prompt) |
|---|---|---|
| `@ellie` | Ellie | a seven-year-old girl with warm brown skin and short springy dark curls held back by a mustard-yellow ribbon, round gold-rimmed glasses, a sage-green pinafore dress with a patch pocket over a cream long-sleeve shirt, cream tights and little red leather boots |
| `@biscuit` | Biscuit | a small scruffy terracotta-coloured puppy with one white ear, a knotted teal bandana, short legs and a feathery tail |
| `@dad` | Dad | a tall lean farmer with a short grey beard, a soft green flat cap, a rust-coloured wool jumper with patched elbows, dark brown corduroy trousers and muddy boots |

Trigger words are assigned by Guaardvark per subject and applied automatically when
`subject_ids` is passed — never type them into the prompt by hand.

## 2. Background

| tag | Cast subject | description |
|---|---|---|
| `@farmhouse` | Farmhouse Meadow | a weathered stone cottage with a slate roof, a small sage-green door under a climbing rose, a leaning wooden gate and a low stone wall, in a wildflower meadow with a winding chalk path, rolling green hills and a soft cloudy sky behind |

Recurring location = one anchor image, reused in every scene, so the world stays the same place.

## 3. The three proof pages

Page order is the story order from the guide; each page adds one more member of the cast, which is
exactly what makes the consistency claim testable at page 3.

### p1 — Scene 1 (Story Scene composition: 1 character + background)

> @ellie walking through the flower field near @farmhouse. She is picking wildflowers with a
> happy smile on a sunny day.

Page text (caption, not burned into the image): *Ellie loved summer mornings at the farmhouse. She
wandered into the meadow to gather a bunch of wildflowers, one for every colour she could find.*

### p2 — Scene 4 (Story Scene composition: 2 characters + background)

> @ellie is standing in front of the @farmhouse and smiling with excitement, @biscuit running
> happily toward @ellie, tail wagging.

Page text: *Then the grass rustled, and a little golden puppy came bounding out, straight toward
her.*

### p3 — Scene 5 (Story Scene composition: 3 characters + background)

> @ellie is playing with the @biscuit in front of the @farmhouse, while the @dad is standing
> behind them at the entrance of the farmhouse door which is now open. The @dad has a surprised
> expression.

Page text: *"I wondered when you two would find each other," Dad said from the porch.*

Deliberately skipped in this proof: pose-only follow-ups (guide scenes 2, 3, 6) and the covers —
they belong to the scale-out to 8 pages + front/back cover.

---

## 4. Pipeline (what "done" means)

1. Cast subject per character + one environment subject, each with an approved reference sheet.
2. One LoRA per character (`cast_train_base: zimage-turbo`, PEFT flow-matching), non-empty
   `lora_path`.
3. Each page rendered with `subject_ids=[ellie, biscuit, dad…]` for the characters in it and
   `@farmhouse` described in the prompt.
4. Each render copied into `Solar2D/App/biscuit/assets/images/`, linked with `kwik asset link`,
   and shown by the page's image layer.
5. `kwik asset check` clean for those pages; Simulator screenshots of p1/p2/p3 reviewed side by side.

## 5. Cost / time notes (Apple M5 Pro, MPS)

- Stills: Z-Image Turbo, 768×768, 9 steps ≈ 1 min per image (measured on the smoke render).
- Reference sheet: `cast plan` defaults to n=32 planned shots — plan a smaller sheet for a
  3-character proof, and approve only clean full-body white-background frames.
- LoRA training on MPS is ~11 s/step; report the step count and expected wall time before starting.
