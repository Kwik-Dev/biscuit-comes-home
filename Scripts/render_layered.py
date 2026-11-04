#!/usr/bin/env python3
"""Render the layered-page inputs: character-free plates + one sprite per character.

For the ``layered`` pages (§H), ``Photoshop/biscuit/<page>/art/bg.png`` must be the scene
**without** characters, and each character is a separate sprite with a flat,
keyable backdrop that ``transparent_color: auto`` removes at assembly. One
sprite per character is reused across pages, so identity is pinned by a single
image rather than by whatever each render happens to invent.

The plate prompt is derived from the page's own generated prompt (its
``## Prompt`` block) by dropping the cast section — the Fountain stays the only
source of truth.  Sprites are rendered once per character with that character's
Cast ``subject_ids``; no LoRA is trained.

Usage
-----
    python3 Scripts/render_layered.py --plates p1 p2 p3
    python3 Scripts/render_layered.py --sprites ellie biscuit dad
    python3 Scripts/render_layered.py --all
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import Any

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_pages as rp  # noqa: E402

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "Scripts"))
from paths import PAGES_DIR  # noqa: E402  — single source of truth for the page tree
from paths import SPRITE_DIR  # noqa: E402
SAFE_W, SAFE_H = 1920, 1280

SPRITE_ART = (
    "Hand-painted children's picture-book character illustration in gouache and "
    "coloured pencil on textured paper: muted earthy palette of mustard, terracotta, "
    "sage and cream, flat shapes with visible brush edges, gentle paper grain, soft "
    "warm light from the upper left. Not a 3D render, not photorealistic, no glossy "
    "mascot look. The character is cut out on a perfectly flat, uniform pure white "
    "background with no shadow, no floor, no scenery, no props the character does not "
    "own, no text, no lettering, no watermark, no frame."
)

CHARS: dict[str, dict[str, Any]] = {
    "ellie": {
        "id": 15,
        "identity": (
            "a seven-year-old girl with warm brown skin and short springy dark curls "
            "held back by a mustard-yellow ribbon, round gold-rimmed glasses, a "
            "sage-green pinafore dress with a patch pocket over a cream long-sleeve "
            "shirt, cream tights, little red leather boots"
        ),
        "pose": (
            "Full body, standing, facing the viewer, arms a little away from the body "
            "so the silhouette is clear, entire figure inside the frame with headroom"
        ),
    },
    "biscuit": {
        "id": 16,
        "identity": (
            "a small scruffy terracotta-coloured puppy with one white ear, a knotted "
            "teal bandana, short legs and a feathery tail"
        ),
        "pose": (
            "Full body, standing on all four legs, tail up, facing the viewer, entire "
            "figure inside the frame"
        ),
    },
    "dad": {
        "id": 17,
        "identity": (
            "a tall lean farmer with a short grey beard, a soft green flat cap, a "
            "rust-coloured wool jumper with patched elbows, dark brown corduroy "
            "trousers and muddy boots"
        ),
        "pose": (
            "Full body, standing, facing the viewer, arms a little away from the body, "
            "entire figure inside the frame with headroom"
        ),
    },
}

# ``biscuit/muddy`` is not rendered here: the image model will not dirty a
# character, so that still is the ``sitting`` pose with mud composited on by
# ``Scripts/mud_overlay.py`` (see its docstring).
#
# Poses are keyed per character and shared across pages: the book stages one still
# per character per page, and a page names the still it wants in its
# page.layers.yaml (image: _sprites/<character>/<pose>.png). Only the pose clause
# changes between stills — the identity text and the art direction are identical,
# which is what keeps a character looking like themselves across pages.
#
# Poses come straight from the Fountain action lines; do not invent one here that
# no page asks for.
POSES: dict[str, dict[str, str]] = {
    "ellie": {
        # p1 — "walks through the wildflower meadow, picking flowers, a small bunch already in her hand"
        "walking": (
            "Full body, walking forward at a slight angle, looking down at a small bunch "
            "of wildflowers in her left hand while her right hand reaches down to pick "
            "another, a happy open smile, mid-stride with both boots visible, entire "
            "figure inside the frame with headroom"
        ),
        # p3 — "plays with Biscuit in front of the porch"
        "playing": (
            "Full body, bending forward from the waist with both hands reaching down "
            "towards something just in front of her feet, knees slightly bent, hair "
            "falling forward, laughing, entire figure inside the frame with headroom, "
            "nothing on the ground and no animal in the frame"
        ),
        # p4 — "runs along the chalk path, looking back over her shoulder, laughing"
        "running": (
            "Full body, running away from the viewer and looking back over her right "
            "shoulder, laughing, one arm swinging forward, mid-stride with both boots "
            "off the ground, entire figure inside the frame with headroom"
        ),
        # p5 — "crouches close, hopeful"
        "crouching": (
            "Full body, squatting right down with both knees fully bent and her "
            "weight low over her heels, forearms resting on her knees, chin lifted and "
            "looking up hopefully to one side, nothing to sit on, no chair, entire "
            "figure inside the frame with headroom"
        ),
        # p6 — "washes Biscuit in the deep stone sink, sleeves rolled up, suds on her nose"
        "washing": (
            "Full body seen in profile from her left side, bent forward at the waist "
            "as if reaching down into a basin, her back sloping forward, both arms "
            "hanging straight down and slightly forward with her hands together at the "
            "height of her knees, sleeves rolled up above the elbows, suds on her nose, "
            "laughing, no sink, no basin, no furniture, entire figure inside the frame"
        ),
        # p7 — "sit at the table"
        "seated": (
            "Full body, sitting upright with her thighs horizontal and her knees bent "
            "at right angles, back straight, both hands resting in her lap, seen from "
            "the side, no chair, no table, no furniture anywhere in the frame, entire "
            "figure inside the frame with headroom"
        ),
        # p8 — "asleep standing at the bedside"
        "sleeping": (
            "Full body, standing asleep with her eyes closed and her head tipped to one "
            "side, hands loose at her sides, a soft tired smile, entire figure inside "
            "the frame with headroom"
        ),
    },
    "biscuit": {
        # p2 — "bounds toward her through the grass, ears flying, tail wagging"
        # p4 — "races after her, low to the ground"
        "running": (
            "Full body, running hard in profile towards the left, both front legs "
            "stretched forward and both back legs stretched out behind, ears flying "
            "up, tail straight out, mouth open, all four paws off the ground"
        ),
        # p3 — "plays with Biscuit"
        "jumping-up": (
            "Full body, up on the hind legs mid-leap with both front paws raised in "
            "the air towards the left, body upright and stretched tall, tail out "
            "behind for balance, ears flying up, mouth open in a happy puppy grin, "
            "side view facing left"
        ),
        # p5 — "sits very still and very small"
        "sitting": (
            "Full body, sitting very still with the front legs straight and the back "
            "legs tucked in, head up and tilted a little to one side, ears slightly "
            "down, looking small and hopeful"
        ),
        # p7 — "asleep under the table on a folded blanket"
        # p8 — "lies curled asleep on the pillow at the head of the bed"
        "sleeping": (
            "Full body, lying down flat on the ground curled up asleep, the whole body "
            "side-on to the viewer with all four legs tucked under and the nose tucked "
            "down between the front paws, both ears flopped over, eyes closed, no "
            "upright stance at all, seen from ground level from the side"
        ),
        # p6 — "half-soaked and scandalised, mid-shake; water flying"
        "wet-shake": (
            "Full body, standing half-soaked and caught mid-shake, water flying off in "
            "droplets, ears flapping outward, fur clumped and dripping, eyes squeezed "
            "shut, mouth open"
        ),
    },
    "dad": {
        # p3 — "stands in the open doorway, one hand on the door frame"
        "hand-on-frame": (
            "Full body, standing with his right arm raised and his hand held flat "
            "against nothing at shoulder height, his left hand on his hip, looking down "
            "with a pleased smile, no door, no wall, no building, entire figure inside "
            "the frame with headroom"
        ),
        # p5 — "kneels on the worn stones ... examining Biscuit's muddy paws"
        "kneeling": (
            "Full body, kneeling on one knee on the ground, leaning forward to look at "
            "something small in front of him, both hands reaching down, head lowered, "
            "entire figure inside the frame with headroom"
        ),
        # p6 — "Dad's hands holding a towel at the edge of frame"
        "towel-hands": (
            "Close-up crop of a pair of weathered male hands with the jumper sleeves "
            "rolled up to the elbow, holding out a folded cream linen cloth between "
            "them, the hands and forearms filling the frame; no head, no face, no "
            "neck, no torso, no legs, no boots"
        ),
        # p7 — "sit at the kitchen table with bread and honey"
        "seated": (
            "Full body, sitting upright with his thighs horizontal and his knees bent "
            "at right angles, hands resting on his knees, seen from the side, no chair, "
            "no table, no furniture anywhere in the frame, entire figure inside the "
            "frame with headroom"
        ),
    },
}

# Props are the page's own objects — a puddle the puppy ran through, not a figure.
# They are rendered on the same flat white backdrop and placed as their own layer so
# a plate does not have to carry them (a plate cannot be re-rendered per story beat
# without redoing the light, and a prop is cheap).
PROPS: dict[str, str] = {
    # p4 — where the puppy gets dirty before "the muddy little stranger" on p5
    "mud-pool": (
        "A shallow muddy puddle of thick brown water with churned wet mud around its "
        "rim, a few splashes and muddy footprints at the edge, seen from a low angle so "
        "it reads as a flattened ellipse lying on the ground, no grass, no stones, no "
        "scenery, no creature, on a perfectly flat pure white background."
    ),
}

# A sprite is one character on a flat keyable backdrop, so the plate negatives
# ("no people, no dogs") must not be sent with it — they fight the subject. Only
# things that would wreck the cut-out belong here.
SPRITE_NEGATIVE = (
    "text, lettering, watermark, signature, logo, words, scenery, landscape, room, "
    "furniture, floor, ground, cast shadow on the ground, gradient background, "
    "vignette, frame, border, multiple characters, crowd, duplicate figure, extra "
    "limbs, extra legs, extra heads, deformed hands, cropped head, cut off feet"
)

# Plates must differ per scene, but the generated prompt's "Scene:" line is the
# cast action and is stripped — so the location focus comes from the Fountain's
# scene heading plus this per-page note.
PLATE_NOTE: dict[str, str] = {
    # No word about figures here: a note like "where a child would stand" is
    # rendered literally, and the plate must stay empty.
    "p1": (
        "Location: the wildflower meadow below the cottage, the chalk path winding "
        "back toward the gate. Wide open grass in the middle ground."
    ),
    "p2": (
        "Location: the farmhouse porch and its stone step, the sage-green door closed, "
        "the low stone wall and the leaning gate beyond. Clear empty flagstones across "
        "the lower half of the frame."
    ),
    "p3": (
        "Location: the farmhouse doorway, the sage-green door standing open, a wide "
        "flagstone step in front, clear empty ground across the middle of the frame."
    ),
}

NEGATIVE = (
    "text, lettering, watermark, signature, logo, words, people, person, human "
    "figure, child, girl, boy, man, woman, farmer, dog, puppy, animal, bird, "
    "silhouette of a person, multiple characters, extra limbs, deformed hands"
)


def die(msg: str, code: int = 2):
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(code)


def plate_prompt(page: str) -> str:
    model = os.path.join(PAGES_DIR, page, "page.model.md")
    if not os.path.exists(model):
        die(f"{page}: no {model}")
    text = open(model, encoding="utf-8").read()
    match = re.search(r"## Prompt\n\n```text\n(.*?)\n```", text, re.S)
    if not match:
        die(f"{page}: no prompt block")
    prompt = match.group(1)

    # Drop the cast section: the plate is the scene with no characters in it.
    prompt = re.sub(
        r"\n\nCharacters \(keep every detail identical\):\n(?:- .*\n?)+?(?=\n\n)",
        "\n",
        prompt,
    )
    # Drop the cast action line and the "figures centred" composition note: the
    # plate is the setting alone, with room where the sprites will stand.
    prompt = re.sub(r"\n\nScene: .*?(?=\n\n|$)", "", prompt, flags=re.S)
    prompt = re.sub(r"\n\nComposition: .*?(?=\n\n|$)", "", prompt, flags=re.S)
    note = PLATE_NOTE.get(page, "")
    return (
        prompt.strip()
        + "\n\n"
        + (note + "\n\n" if note else "")
        + "Empty scene plate: no people, no animals, no figures at all — the setting "
        "alone, same light and weather, with clear ground where figures would stand."
    )


def sprite_prompt(character: str, pose: str | None = None) -> str:
    """Art direction + identity + one pose clause.

    Only the last line changes between stills of the same character, which is what
    keeps the face and the clothes stable across a pose set.
    """
    entry = CHARS[character]
    clause = POSES[character][pose] if pose else entry["pose"]
    return f"{SPRITE_ART}\n\nCharacter: {entry['identity']}.\n\nPose: {clause}."


def render_one(prompt: str, subject_ids: list[int], width: int, height: int,
               server: str, timeout: float, label: str,
               negative: str | None = None) -> str:
    payload = {
        "prompts": [prompt],
        "model": "zimage-turbo",
        "style": "artistic",
        "width": width,
        "height": height,
        "auto_enhance": False,
        "negative_prompt": NEGATIVE if negative is None else negative,
        "subject_ids": subject_ids,
        "display_name": f"biscuit {label}",
    }
    response = rp.http_json(server + "/api/batch-image/generate/prompts", payload, timeout=120)
    batch = (response.get("data") or {}).get("batch_id")
    if not batch:
        die(f"{label}: no batch id: {response}")
    print(f"  {label}: batch {batch} {width}x{height} subject_ids={subject_ids}")
    data = rp.poll(batch, server, timeout)
    if data.get("status") != "completed":
        die(f"{label}: {data.get('status')}: {data.get('error')}")
    return rp.first_image(data, server, batch)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plates", nargs="*", default=[], help="page ids, e.g. p1 p2 p3")
    parser.add_argument("--sprites", nargs="*", default=[], help="characters, e.g. ellie biscuit dad")
    parser.add_argument(
        "--poses",
        nargs="*",
        default=[],
        help="character:pose stills, e.g. biscuit:sleeping ellie:crouching "
        "(poses: " + ", ".join(f"{c}:{p}" for c in POSES for p in POSES[c]) + ")",
    )
    parser.add_argument(
        "--props",
        nargs="*",
        default=[],
        help="still props, e.g. mud-pool mud-splash (known: " + ", ".join(PROPS) + ")",
    )
    parser.add_argument("--all", action="store_true", help="p1 p2 p3 + all sprites")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--server", default=rp.DEFAULT_SERVER)
    parser.add_argument("--timeout", type=float, default=900.0)
    args = parser.parse_args(argv)

    plates = args.plates or (["p1", "p2", "p3"] if args.all else [])
    sprites = args.sprites or (list(CHARS) if args.all else [])
    poses = args.poses or []
    props = args.props or []
    if not plates and not sprites and not poses and not props:
        die("nothing to do: pass --plates, --sprites, --poses, --props or --all")

    for prop in props:
        if prop not in PROPS:
            die(f"unknown prop {prop!r}; known: " + ", ".join(PROPS))
        dst = os.path.join(SPRITE_DIR, "props", f"{prop}.png")
        if os.path.exists(dst) and not args.force:
            print(f"  prop {prop}: exists ({os.path.relpath(dst, REPO_ROOT)}), --force to re-render")
            continue
        src = render_one(
            SPRITE_ART + "\n\nObject: " + PROPS[prop],
            [], 1536, 1024, args.server, args.timeout, f"prop {prop}",
            negative=SPRITE_NEGATIVE + ", character, animal, dog, person, figure",
        )
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with Image.open(src) as im:
            im.convert("RGB").save(dst)
        print(f"    -> {os.path.relpath(dst, REPO_ROOT)}")

    for spec in poses:
        if ":" not in spec:
            die(f"--poses wants character:pose, got {spec!r}")
        character, pose = spec.split(":", 1)
        if character not in POSES or pose not in POSES[character]:
            die(f"unknown pose {spec!r}; known: " + ", ".join(
                f"{c}:{p}" for c in POSES for p in POSES[c]
            ))
        dst = os.path.join(SPRITE_DIR, character, f"{pose}.png")
        if os.path.exists(dst) and not args.force:
            print(f"  pose {spec}: exists ({os.path.relpath(dst, REPO_ROOT)}), --force to re-render")
            continue
        src = render_one(
            sprite_prompt(character, pose), [CHARS[character]["id"]],
            768, 1024, args.server, args.timeout, f"pose {spec}",
            negative=SPRITE_NEGATIVE,
        )
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with Image.open(src) as im:
            im.convert("RGB").save(dst)
        print(f"    -> {os.path.relpath(dst, REPO_ROOT)}")

    for character in sprites:
        dst = os.path.join(SPRITE_DIR, f"{character}.png")
        if os.path.exists(dst) and not args.force:
            print(f"  sprite {character}: exists, --force to re-render")
            continue
        src = render_one(
            sprite_prompt(character),
            [CHARS[character]["id"]],
            768, 1024, args.server, args.timeout, f"sprite {character}",
            negative=SPRITE_NEGATIVE,
        )
        os.makedirs(SPRITE_DIR, exist_ok=True)
        with Image.open(src) as im:
            im.convert("RGB").save(dst)
        print(f"    -> {os.path.relpath(dst, REPO_ROOT)}")

    for page in plates:
        dst = os.path.join(PAGES_DIR, page, "art", "bg.png")
        if os.path.exists(dst) and not args.force:
            print(f"  plate {page}: exists, --force to re-render")
            continue
        src = render_one(
            plate_prompt(page), [], 1536, 1024, args.server, args.timeout, f"plate {page}",
        )
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with Image.open(src) as im:
            im.convert("RGB").resize((SAFE_W, SAFE_H), Image.LANCZOS).save(dst)
        print(f"    -> {os.path.relpath(dst, REPO_ROOT)} ({SAFE_W}x{SAFE_H})")

    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
