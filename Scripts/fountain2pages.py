#!/usr/bin/env python3
"""Convert ``Scripts/book.fountain`` into the per-page technical model + YAMLs.

Stage 2 of the pipeline in ``docs/PAGE-GENERATION-PLAN.md`` (§B, §D, §E, §F):

    book.fountain  ->  Photoshop/biscuit/<page>/page.model.md
                       Photoshop/biscuit/<page>/page.layers.yaml
                       Photoshop/biscuit/<page>/page.audios.yaml

Rules (§D):
* one Fountain scene = one page turn = one spread;
* ``@tag`` is the only place identity is expressed — tags map to Cast subject
  ids and LoRA triggers, which are never typed into prompts by hand;
* the HTML comment carries ``page:``, ``spread:``, ``caption:`` (and optional
  ``title:``); the printed page text is typeset as its own PSD text layer;
* ``SFX:`` / ``MUSIC:`` lines become ``page.audios.yaml`` entries.

Art provenance: a page's background is whichever of these exists first —
``Photoshop/biscuit/<page>/art/bg.png`` (a new render) or the frozen V1 art under
``archive/V1``.  Phase 0 re-fits the V1 art; later phases render into
``Photoshop/biscuit/<page>/art/bg.png`` and re-running this script is a no-op diff.

Usage
-----
    python3 Scripts/fountain2pages.py            # write Photoshop/biscuit/
    python3 Scripts/fountain2pages.py --check    # exit 1 if Photoshop/biscuit/ is stale
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
from typing import Any

import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOUNTAIN = os.path.join(REPO_ROOT, "Scripts", "book.fountain")
sys.path.insert(0, os.path.join(REPO_ROOT, "Scripts"))
from paths import PAGES_DIR  # noqa: E402  — single source of truth for the page tree
ARCHIVE_IMAGES = os.path.join(
    REPO_ROOT, "archive", "V1", "Solar2D", "App", "biscuit", "assets", "images"
)

# --------------------------------------------------------------------------- #
# Cast registry (book bible §1/§2 — identity lives here, not in prompts)
# --------------------------------------------------------------------------- #
CAST: dict[str, dict[str, Any]] = {
    "ellie": {
        "name": "Ellie",
        "subject_id": 15,
        "trigger": "ellie_v1",
        "kind": "character",
        "description": (
            "a seven-year-old girl with warm brown skin and short springy dark "
            "curls held back by a mustard-yellow ribbon, round gold-rimmed "
            "glasses, a sage-green pinafore dress with a patch pocket over a "
            "cream long-sleeve shirt, cream tights and little red leather boots"
        ),
    },
    "biscuit": {
        "name": "Biscuit",
        "subject_id": 16,
        "trigger": "biscuit_v1",
        "kind": "character",
        "description": (
            "a small scruffy terracotta-coloured puppy with one white ear, a "
            "knotted teal bandana, short legs and a feathery tail"
        ),
    },
    "dad": {
        "name": "Dad",
        "subject_id": 17,
        "trigger": "dadfarm_v1",
        "kind": "character",
        "description": (
            "a tall lean farmer with a short grey beard, a soft green flat cap, "
            "a rust-coloured wool jumper with patched elbows, dark brown "
            "corduroy trousers and muddy boots"
        ),
    },
    "farmhouse": {
        "name": "Farmhouse Meadow",
        "subject_id": 18,
        "trigger": "farmstead_v1",
        "kind": "environment",
        "description": (
            "a weathered stone cottage with a slate roof, a small sage-green "
            "door under a climbing rose, a leaning wooden gate and a low stone "
            "wall, in a wildflower meadow with a winding chalk path, rolling "
            "green hills and a soft cloudy sky behind"
        ),
    },
    "meadow": {
        "name": "Meadow",
        "kind": "environment",
        "description": (
            "a wide wildflower meadow of tall grasses, ox-eye daisies and buttercups on a gentle slope, a narrow mown path winding away to a distant wooden gate; rolling green hills and a broad soft sky beyond, the stone cottage only a small shape on the far ridge — the meadow fills the frame and the sky owns the upper third"
        ),
    },
    "porch": {
        "name": "Farmhouse Porch",
        "kind": "environment",
        "description": (
            "the front of a weathered stone cottage seen close: a sage-green plank door standing open on its hinges, a heavy stone lintel, climbing dog-rose across the wall, two small leaded windows, terracotta pots of geraniums on the flagstones, and rough grass and gravel in the foreground"
        ),
    },
    "doorstep": {
        "name": "Farmhouse Doorstep",
        "kind": "environment",
        "description": (
            "a low, close view of the cottage's worn stone doorstep and flagstone apron, the base of the drystone wall, a boot scraper and a clay pot, gravel and grass tufts at the edges, the doorway itself out of frame above — a ground-level, intimate composition"
        ),
    },
    "chalk_path": {
        "name": "Chalk Path",
        "kind": "environment",
        "description": (
            "a winding pale chalk track curving through the meadow toward a weathered stone cottage in the middle distance, a leaning five-bar wooden gate standing open at the field boundary, drystone walls along the verge, tall grasses and wildflowers crowding both sides of the path"
        ),
    },
    "kitchen_sink": {
        "name": "Farmhouse Scullery",
        "kind": "environment",
        "description": (
            "an interior farmhouse scullery seen from the doorway: a deep stone sink beneath a small square window set high in the wall, a white jug and a soap dish on the sill, a blackened kettle and hanging mugs, a scrubbed wooden counter, whitewashed stone walls, a low beamed ceiling closing the top of the frame, cool afternoon light falling from the window — the room is enclosed on every side, no sky"
        ),
    },
    "kitchen_table": {
        "name": "Farmhouse Kitchen",
        "kind": "environment",
        "description": (
            "an interior farmhouse kitchen in the evening: a scrubbed wooden table at the centre, a cast-iron stove glowing at the right, copper pans on hooks, shelves of cream crockery, the window dark outside, low dark ceiling beams closing the top of the frame, warm lamplight pooling across the table and the flagstone floor — the room is enclosed on every side, no sky, no daylight"
        ),
    },
    "bedroom_night": {
        "name": "Farmhouse Bedroom at Night",
        "kind": "environment",
        "description": (
            "a small empty bedroom at night: a patchwork quilt over a wooden bed, a low windowsill holding a jam jar of wildflowers, thin curtains half drawn, moonlight lying in a pale band across bare floorboards, deep blue shadows in the corners — nobody in the room, no figure on the bed or on the floor"
        ),
    },
    "dusk_path": {
        "name": "Chalk Path at Dusk",
        "kind": "environment",
        "description": (
            "the chalk path at dusk: a leaning gate half open, long violet shadows across the track, the cottage dark-windowed in the middle distance, a wide band of low amber sky, a few small paw prints in the dust"
        ),
    },
}

ART_DIRECTION = (
    "Hand-painted children's picture-book illustration in gouache and coloured "
    "pencil on textured paper: muted earthy palette of mustard, terracotta, "
    "sage and cream, simple flat shapes with visible brush edges, gentle paper "
    "grain, warm afternoon light. No 3D render, no photorealism, no glossy "
    "mascot look, no text, no lettering, no watermarks."
)

# Canvas / overscan contract (§C).
CANVAS = {"width": 1920, "height": 1280, "scale": 0.25}
BG = {"width": 2776, "height": 1440}

# Rendering settings (§H): one render per page, safe area 1.5:1, then extend.
# --------------------------------------------------------------------------- #
# Layered pages (§H "layered"): the background plate carries no characters; each
# character is its own sprite with a keyed-out flat backdrop, reused across pages
# so identity is pinned by one sprite per character.  Placements are PSD pixels
# (centres) inside the 1920x1280 safe area.
# --------------------------------------------------------------------------- #
# Sprites live with the page tree; the YAML records repo-relative paths so a
# checkout can move as long as the root does.
from paths import SPRITE_DIR as _SPRITE_DIR  # noqa: E402

SPRITE_DIR = os.path.relpath(_SPRITE_DIR, REPO_ROOT)
PAGES_REL = os.path.relpath(PAGES_DIR, REPO_ROOT)

PLACEMENT: dict[str, list[tuple[str, int, int, int, int]]] = {
    "p1": [("ellie", 1250, 640, 480, 900)],
    "p2": [("ellie", 620, 660, 470, 880), ("biscuit", 1250, 930, 430, 430)],
    # back to front: Dad stands in the doorway, the other two in front of him
    "p3": [
        ("dad", 700, 700, 520, 940),
        ("ellie", 1120, 800, 420, 860),
        ("biscuit", 1440, 1000, 360, 360),
    ],
}

# Per-page source crops: a dead strip that carries something we must not print.
# The cover render draws the LoRA trigger as lettering in the top sky band; the
# crop lives here (not in an image editor) so the page stays reproducible.
CROPS: dict[str, dict[str, float]] = {
    "cover": {"top": 0.17},
}

NEGATIVE_PROMPT = (
    "text, lettering, watermark, signature, logo, title, words, letters, "
    "duplicate characters, extra limbs, deformed hands"
)

RENDER = {
    "model": "zimage-turbo",
    "style": "artistic",
    "auto_enhance": False,
    "size": "1536x1024",
    "upscale": "1920x1280",
}

TAG_RE = re.compile(r"@([a-z][a-z0-9_]*)")
SCENE_RE = re.compile(r"^(INT|EXT|EST)\.\s*(.+)$")
COMMENT_RE = re.compile(r"<!--(.*?)-->", re.S)


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
def strip_block_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def parse_meta(body: str) -> dict[str, str]:
    meta: dict[str, str] = {}
    for part in body.split("|"):
        part = part.strip()
        if not part or ":" not in part:
            continue
        key, value = part.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
            value = value[1:-1]
        meta[key.strip().lower()] = value
    return meta


def parse_fountain(path: str) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as fh:
        raw = fh.read()
    text = strip_block_comments(raw)

    scenes: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    action: list[str] = []

    def flush():
        nonlocal current, action
        if current is None:
            return
        current["action"] = " ".join(a for a in action if a).strip()
        current["tags"] = sorted(set(TAG_RE.findall(current["action"])))
        scenes.append(current)
        current, action = None, []

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        # A page metadata comment may precede or follow its scene heading.
        comment = COMMENT_RE.search(stripped)
        if comment:
            meta = parse_meta(comment.group(1))
            if "page" in meta:
                if current is None:
                    current = {"meta": {}, "heading": "", "sfx": [], "music": []}
                current["meta"] = meta
            continue

        scene = SCENE_RE.match(stripped)
        if scene:
            flush()
            current = {
                "meta": {},
                "heading": f"{scene.group(1)}. {scene.group(2)}",
                "sfx": [],
                "music": [],
            }
            continue

        if current is None:
            continue  # title block / notes

        if stripped.upper().startswith("SFX:"):
            current["sfx"].append(stripped[4:].strip())
            continue
        if stripped.upper().startswith("MUSIC:"):
            current["music"].append(stripped[6:].strip())
            continue
        if stripped in ("FADE OUT.", "FADE IN:"):
            continue
        if stripped.startswith("#") or stripped.startswith("="):
            continue
        action.append(stripped)

    flush()
    return [s for s in scenes if s["meta"].get("page")]


# --------------------------------------------------------------------------- #
# art provenance
# --------------------------------------------------------------------------- #
def art_for(page: str) -> tuple[str, str]:
    """(repo-relative image path, provenance note)."""
    new_art = os.path.join(PAGES_DIR, page, "art", "bg.png")
    if os.path.exists(new_art):
        return (
            os.path.relpath(new_art, REPO_ROOT),
            f"rendered art {RENDER['model']} -> {RENDER['size']} -> upscale "
            f"{RENDER['upscale']}",
        )
    for candidate in ("bg@2x.png", "bg.png"):
        v1 = os.path.join(ARCHIVE_IMAGES, page, candidate)
        if os.path.exists(v1):
            return (
                os.path.relpath(v1, REPO_ROOT),
                "frozen V1 art, re-fitted (phase 0: no re-render)",
            )
    return (
        os.path.relpath(new_art, REPO_ROOT),
        "PENDING: render into " + os.path.relpath(new_art, REPO_ROOT),
    )


# --------------------------------------------------------------------------- #
# emitters
# --------------------------------------------------------------------------- #
def overscan_label(bg: dict[str, Any], source_size: tuple[int, int] | None = None) -> str:
    """One phrase naming how the bleed was made — the part that can be got wrong."""
    canvas_w, canvas_h = CANVAS["width"], CANVAS["height"]
    w, h = int(bg["width"]), int(bg["height"])
    side = (w - canvas_w) // 2
    vert = (h - canvas_h) // 2
    extend = str(bg.get("extend", "")).lower()
    if bg.get("crop") and source_size:
        sw, sh = source_size
        return (
            f"crop-from-larger-source (source {sw}x{sh}, page {canvas_w}x{canvas_h} "
            f"centre, bleed {w}x{h} centre, no reflection)"
        )
    if bg.get("crop"):
        return "crop (source cropped, no synthesis)"
    if w == canvas_w and h == canvas_h:
        return "none (bg is exactly the canvas, no bleed)"
    if extend == "mirror":
        return (
            f"edge-mirror (adjacent reflection, {side} px each side / "
            f"{vert} px top+bottom; the band nearest the frame repeats the "
            "frame's own edge, so the join is continuous)"
        )
    if extend == "edge":
        return f"edge-smear ({side}/{vert} px, outermost row/column stretched)"
    if extend == "transparent":
        return "transparent (bleed left transparent)"
    return f"{extend or 'layer fit'} ({w}x{h})"


def bg_provenance(page: str, bg: dict[str, Any] | None = None) -> list[str]:
    """The bg chain in one block, with sizes and md5s a reviewer can re-check.

    Provenance is worth nothing if it cannot be re-derived, so every number here
    is measured from the file on disk, not asserted from the constants above:
    art/bg.png is the 1920x1280 render, png/bg.png is the 2776x1440 overscan the
    PSD and bg.lua both use, and Scripts/asset_gate.py closes the loop by
    hashing the PSD's bg layer and the installed PNG against it.
    """
    from PIL import Image

    art = os.path.join(PAGES_DIR, page, "art", "bg.png")
    large = os.path.join(PAGES_DIR, page, "art", "bg-large.png")
    plate = os.path.join(PAGES_DIR, page, "png", "bg.png")

    def describe(path: str) -> str:
        if not os.path.exists(path):
            return "not built yet"
        with open(path, "rb") as fh:
            digest = hashlib.md5(fh.read()).hexdigest()
        with Image.open(path) as im:
            size = f"{im.width}x{im.height}"
        return f"{size}, {os.path.getsize(path)} bytes, md5 {digest}"

    large_size = None
    if os.path.exists(large):
        with Image.open(large) as im:
            large_size = (im.width, im.height)

    return [
        "- bg provenance (one larger source, two concentric crops):",
        f"  - `{PAGES_REL}/{page}/art/bg.png` — {describe(art)}",
        f"  - `{PAGES_REL}/{page}/art/bg-large.png` — {describe(large)}",
        "    — the approved 1920x1280 plate enlarged once (near-lossless, "
        "`Scripts/upscale_plates.py`); every pixel of the plate below is a real "
        "pixel of the approved art, nothing is repeated or reflected;",
        f"  - `{PAGES_REL}/{page}/png/bg.png` — {describe(plate)}",
        "    — the centre " + f"{BG['width']}x{BG['height']} crop of bg-large.png "
        f"(crop: {bg.get('crop') if bg else None}); its own centre {CANVAS['width']}x"
        f"{CANVAS['height']} is the page plate, pixel-for-pixel concentric;",
        f"    overscan: {overscan_label(bg, large_size) if bg else 'crop-from-larger-source'};",
        f"    this is the plate both the PSD `bg` layer and `bg.lua` carry "
        f"(the `Solar2D/App/biscuit/assets/images/{page}/bg.png` the Simulator loads).",
        "  - `Scripts/asset_gate.py` proves the chain: the PSD bg layer and the "
        "installed PNG must both hash to png/bg.png.",
    ]


def slug(text: str) -> str:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return "_".join(words[:6]) or "audio"


def caption_layers(page: str, caption: str, title: str) -> list[dict[str, Any]]:
    layers: list[dict[str, Any]] = []
    if title:
        layers.append(
            {
                "name": "title",
                "x": CANVAS["width"] // 2,
                "y": 380,
                "width": 1600,
                "height": 320,
                "text": title,
                "font_size": 132,
                "font": "/System/Library/Fonts/Supplemental/Baskerville.ttc",
                "text_color": "#FFF8EC",
                "line_height": 1.1,
                "align": "center",
            }
        )

    if caption:
        # The caption plate is 240 px tall in a 1920x1280 page (bottom 18.75%),
        # with a wider, darker scrim: three lines of Georgia over busy grass need
        # the contrast, and the plate has to fit a full spread caption. The text
        # renderer shrinks the font if a caption still overflows its box.
        layers.append(
            {
                "name": "caption_scrim",
                "x": CANVAS["width"] // 2,
                "y": CANVAS["height"] - 140,
                "width": CANVAS["width"],
                "height": 280,
                "color": "#140E07",
                "opacity": 0.86,
                "gradient": "vertical",
            }
        )
        layers.append(
            {
                "name": "caption",
                "x": CANVAS["width"] // 2,
                "y": CANVAS["height"] - 130,
                "width": 1600,
                "height": 240,
                "text": caption,
                "font_size": 48,
                "font": "/System/Library/Fonts/Supplemental/Georgia.ttf",
                "text_color": "#FFF8EC",
                "line_height": 1.28,
                "padding_y": 16,
                "align": "center",
            }
        )
    return layers


def bg_layer(page: str) -> dict[str, Any]:
    """The one bg layer dict — 2776x1440 plate over a 1920x1280 canvas.

    Declared once so the emitted model and the emitted YAML cannot describe
    different bleed methods (they did: the model said "extend: mirror" while the
    plate was a far-side mirror tiling, which is what broke the join).
    """
    large = os.path.join(PAGES_DIR, page, "art", "bg-large.png")
    if not os.path.exists(large):
        raise SystemExit(
            f"error: {os.path.relpath(large, REPO_ROOT)} is missing — the bleed is a "
            "crop of a larger source, so it has to exist before the YAML can be "
            "emitted. Run: Scripts/upscale_plates.py --all"
        )
    from PIL import Image

    with Image.open(large) as im:
        large_w, large_h = im.size
    top = (large_h - BG["height"]) // 2
    bg: dict[str, Any] = {
        "name": "bg",
        "image": os.path.relpath(large, REPO_ROOT),
        "x": CANVAS["width"] // 2,
        "y": CANVAS["height"] // 2,
        "width": BG["width"],
        "height": BG["height"],
        # One crop out of the larger source. The per-page CROPS entry is already
        # baked into bg-large.png by upscale_plates.py, so applying it again here
        # would crop twice.
        "crop": {"top": top, "bottom": large_h - BG["height"] - top},
    }
    return bg


def placement_for(page: str) -> list[dict[str, Any]]:
    """Where the cast sits on a page, which static PNG it is, and how it is mirrored.

    ``page.layers.yaml`` is where a page's geometry already lives: the PSD build
    (``create_layered_psd.py``) and the Lua emitter (``layers2lua.py``) both read
    it, so it is the source of truth for placement too. A ``<character>`` layer
    whose image is under ``_sprites/`` makes the page *layered* — that is what puts
    the cast on its own layers instead of baked into the plate, and it needs no
    edit here.

    Everything the page authored about the still is carried through rather than
    assumed: the image (one static PNG per character per page, chosen from the
    page's own action line) and ``flip`` (a puppy racing after a child has to run
    the way she runs). Without this the generator rewrote every sprite path back to
    ``_sprites/<name>.png`` and dropped the mirror, silently undoing both. Poses
    and motion belong to the video tracks; a page only ever names a still.

    ``PLACEMENT`` is only the bootstrap for a page whose YAML does not exist yet
    or lists no sprites (a fresh page, or one still being composed).
    """
    found = [
        placed
        for placed in sprite_layers_for(page)
        if (CAST.get(placed["name"]) or {}).get("kind") == "character"
    ]
    if found:
        return found
    return [
        {
            "name": entry[0],
            "image": f"{SPRITE_DIR}/{entry[0]}.png",
            "x": entry[1],
            "y": entry[2],
            "width": entry[3],
            "height": entry[4],
        }
        for entry in PLACEMENT.get(page, [])
    ]


def sprite_layers_for(page: str) -> list[dict[str, Any]]:
    """Every authored still on a page — the cast and the page's props — in YAML order.

    A page's stills are more than its characters: p4 needs the mud puddle the puppy
    ran through, which is a prop, not a cast member. Both live under ``_sprites/``
    and both are placed by ``page.layers.yaml``, so both are carried through here in
    the order the page authored them (props under the cast, because that is where
    they sit on the ground). Anything not under ``_sprites/`` is a plate, a scrim or
    a caption and is generated elsewhere.
    """
    yaml_path = os.path.join(PAGES_DIR, page, "page.layers.yaml")
    if not os.path.exists(yaml_path):
        return []
    try:
        with open(yaml_path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
    except (yaml.YAMLError, OSError):
        return []
    found: list[dict[str, Any]] = []
    for layer in data.get("layers") or []:
        name = str(layer.get("name") or "")
        image = str(layer.get("image") or "")
        if not name or "_sprites" not in image:
            continue
        try:
            placed = {
                "name": name,
                "image": image,
                "x": int(layer["x"]),
                "y": int(layer["y"]),
                "width": int(layer["width"]),
                "height": int(layer["height"]),
            }
        except (KeyError, TypeError, ValueError):
            continue
        for key in ("flip", "crop"):
            if layer.get(key):
                placed[key] = layer[key]
        found.append(placed)
    return found


def build_layers(page: str, caption: str, title: str) -> dict[str, Any]:
    _image, provenance = art_for(page)
    bg = bg_layer(page)
    layers: list[dict[str, Any]] = [bg]
    for placed in sprite_layers_for(page):
        layer: dict[str, Any] = {
            "name": placed["name"],
            "image": placed["image"],
            "x": placed["x"],
            "y": placed["y"],
            "width": placed["width"],
            "height": placed["height"],
            "fit": "contain",
            "transparent_color": "auto",
            "transparent_tolerance": 40,
        }
        if placed.get("flip"):
            layer["flip"] = placed["flip"]
        if placed.get("crop"):
            layer["crop"] = placed["crop"]
        layers.append(layer)
    layers += caption_layers(page, caption, title)
    return {
        "canvas": dict(CANVAS),
        "provenance": provenance,
        "layers": layers,
    }


def build_audios(page: str, scene: dict[str, Any]) -> list[dict[str, str]]:
    caption = scene["meta"].get("caption", "")
    audios: list[dict[str, str]] = []
    if caption:
        audios.append(
            {"name": f"narration_{page}.wav", "description": caption}
        )
    for index, line in enumerate(scene["sfx"], 1):
        audios.append(
            {"name": f"sfx_{page}_{slug(line)}.wav", "description": line}
        )
    for index, line in enumerate(scene["music"], 1):
        audios.append(
            {"name": f"music_{page}_{index}.wav", "description": line}
        )
    return audios


FULL_BLEED = (
    "Full-bleed landscape: the scene runs to every edge of the frame — no border, "
    "no margin, no frame, no vignette, no white surround."
)

COLOUR = (
    "Colour: rich, well-saturated gouache pigment — deep meadow greens, warm "
    "terracotta stone, clear blue sky. Not washed out, not pastel, not faded."
)


def build_prompt(scene: dict[str, Any]) -> str:
    """The illustration prompt (§H): art direction + @tag descriptions + action line.

    Identity enters only through the tags, which the model step already mapped to
    Cast subject ids; triggers are applied by the backend, never typed here.
    """
    tags = scene["tags"]
    cast = [CAST[t] for t in tags if t in CAST]
    characters = "\n".join(
        f"- {c['name']}: {c['description']}" for c in cast if c["kind"] == "character"
    )
    environments = "\n".join(
        f"- {c['name']}: {c['description']}" for c in cast if c["kind"] == "environment"
    )
    parts = [ART_DIRECTION.strip()]
    if characters:
        parts.append("Characters (keep every detail identical):\n" + characters)
    if environments:
        parts.append("Setting:\n" + environments)
    def name_tag(match):
        tag = match.group(1)
        return CAST[tag]["name"] if tag in CAST else tag

    action = TAG_RE.sub(name_tag, scene["action"].strip())
    parts.append("Scene: " + action)
    parts.append(FULL_BLEED)
    parts.append(COLOUR)
    parts.append(
        "Composition: the whole scene inside a 3:2 landscape frame, figures centred, "
        "nothing essential near the edges."
    )
    return "\n\n".join(parts)


def build_plate_prompt(scene: dict[str, Any]) -> str:
    """The background-plate prompt for a layered page (§H "layered").

    The plate carries the *setting* and nothing else. Each character arrives as
    its own chroma-keyed sprite on its own layer, so describing the cast here —
    or letting the backend apply their LoRA ids — paints figures into the plate,
    and every sprite then duplicates one that is already drawn. The action line is
    excluded for the same reason: it names the characters.
    """
    environments = "\n".join(
        f"- {CAST[t]['name']}: {CAST[t]['description']}"
        for t in scene["tags"]
        if CAST.get(t, {}).get("kind") == "environment"
    )
    parts = [ART_DIRECTION.strip()]
    if environments:
        parts.append("Setting:\n" + environments)
    parts.append(
        "Empty setting: no characters, no people, no animals, no figures anywhere "
        "in the frame — the scene is staged with nothing in it."
    )
    # A plate must bleed: it is cropped to the safe area and extended for
    # overscan, so any margin becomes part of the page.
    parts.append(FULL_BLEED)
    parts.append(COLOUR)
    # Two pages can share a setting (p2/p3 are both the porch); without a
    # per-page framing the plate render is deterministic and both come back
    # byte-identical. `plate:` in the scene meta is that per-page camera.
    view = (scene.get("meta") or {}).get("plate")
    if view:
        parts.append("View: " + str(view).strip())
    return "\n\n".join(parts)


def build_model(page: str, scene: dict[str, Any]) -> str:
    meta = scene["meta"]
    caption = meta.get("caption", "")
    title = meta.get("title", "")
    image, provenance = art_for(page)
    tags = scene["tags"]
    characters = [t for t in tags if CAST.get(t, {}).get("kind") == "character"]
    environments = [t for t in tags if CAST.get(t, {}).get("kind") == "environment"]
    subject_ids = sorted(
        CAST[t]["subject_id"] for t in tags if CAST.get(t, {}).get("subject_id")
    )
    spread = meta.get("spread", page)

    out: list[str] = []
    out.append(f"# {page} — {meta.get('title') or spread} — Technical Model")
    out.append("")
    out.append(
        "<!-- generated by Scripts/fountain2pages.py from Scripts/book.fountain "
        "— do not edit by hand; edit the Fountain scene and re-generate -->"
    )
    out.append("")
    out.append("## Scene Information")
    out.append(
        f"- Page: {page} · Spread: {spread} · Source: book.fountain \"{scene['heading']}\""
    )
    out.append(f"- Action: {scene['action']}")
    out.append(f"- Tags: {' '.join('@' + t for t in tags) or '(none)'}")
    out.append("")
    out.append("## Backgrounds")
    out.append("### bg")
    if environments:
        for tag in environments:
            sid = CAST[tag].get("subject_id")
            where = f" ({sid})" if sid else ""
            out.append(f"- Subject: @{tag}{where} — {CAST[tag]['description']}")
    else:
        out.append("- Subject: none tagged; scenery carries the scene")
    out.append(f"- Source: `{image}` ({provenance})")
    out.append(
        f"- Size: {BG['width']}x{BG['height']} (overscan) · Safe composition: "
        f"{CANVAS['width']}x{CANVAS['height']} · Aspect: 1.928 / 1.5"
    )
    out.append(
        "- Plate: both sizes are centre crops of `art/bg-large.png` — the page at "
        "1920x1280, the bleed at 2776x1440 — so the outer 428 px / 80 px are real "
        "pixels of the approved art, not a reflection. Nothing essential lives there."
    )
    out.append("")
    out.append("## Characters")
    placement = {p["name"]: p for p in placement_for(page)}
    if characters:
        for tag in characters:
            entry = CAST[tag]
            out.append(f"### {tag}")
            mode = "layered" if tag in placement else "baked"
            out.append(
                f"- Cast: {entry.get('subject_id', '—')} · Trigger: {entry.get('trigger', '—')} · Mode: {mode}"
            )
            out.append(f"- Description: {entry['description']}")
            out.append("- State: as briefed in the action line")
            if tag in placement:
                p = placement[tag]
                mirror = f" · flip {p['flip']}" if p.get("flip") else ""
                out.append(
                    f"- Sprite: `{p['image']}` · Placement: centre ({p['x']}, {p['y']}), "
                    f"{p['width']}x{p['height']} PSD px · chroma-key auto{mirror}"
                )
            else:
                out.append("- Placement: baked into the bg plate")
            out.append("")
    else:
        out.append("- none (environment only)")
        out.append("")
    out.append("## Assets")
    out.append(
        f"- {PAGES_REL}/{page}/art/bg.png (rendered source: background plate"
        + (", characters removed" if placement else "")
        + ")"
    )
    out.extend(bg_provenance(page, bg_layer(page)))
    for p in placement.values():
        out.append(f"- {p['image']} (character sprite, flat backdrop keyed out)")
    out.append(f"- {PAGES_REL}/{page}/png/*.png (per-layer, from page.layers.yaml)")
    out.append(f"- {PAGES_REL}/{page}/page.psd")
    out.append(
        f"- Solar2D/App/biscuit/components/{page}/layers/*.lua (emitted)"
    )
    out.append("")
    out.append("## Page Text")
    if caption:
        out.append(f'- Caption: "{caption}"')
        out.append(
            "- Layer: `caption` (image layer, bottom 12%, cream on 42% scrim)"
        )
    else:
        out.append("- Caption: none (cover / back cover)")
    if title:
        out.append(f'- Title lockup: "{title}" (layer `title`, upper third)')
    out.append("")
    out.append("## Audio")
    audios = build_audios(page, scene)
    if audios:
        audio_dir = os.path.join(
            REPO_ROOT, "Solar2D", "App", "biscuit", "assets", "audios"
        )
        for audio in audios:
            name = audio["name"]
            kind = name.split("_", 1)[0]
            if kind == "narration":
                if os.path.exists(os.path.join(audio_dir, name)):
                    status = f"generated — `assets/audios/{name}`"
                else:
                    status = "**not generated** (placeholder; run Scripts/render_audio.py)"
            else:
                status = (
                    "**not generated** (placeholder: the SFX/music backend is "
                    "CUDA-only on this machine; declared for phase 3)"
                )
            out.append(f"- `{name}`: {audio['description']} — {status}")
    else:
        out.append("- none (no caption, so no narration)")
    out.append("")
    out.append("## Prompt")
    out.append("")
    out.append("```text")
    out.append(build_prompt(scene))
    out.append("```")
    out.append("")
    if placement:
        out.append("## Plate Prompt")
        out.append("")
        out.append(
            "<!-- the bg plate render for this layered page: setting only, no cast, "
            "and no character LoRA ids are sent with it -->"
        )
        out.append("```text")
        out.append(build_plate_prompt(scene))
        out.append("```")
        out.append("")
    out.append("## Generation")
    out.append(
        f"- Art direction: {ART_DIRECTION}"
    )
    out.append(
        f"- model: {RENDER['model']} · style: {RENDER['style']} · "
        f"auto_enhance: {str(RENDER['auto_enhance']).lower()}"
    )
    out.append(f"- negative: {NEGATIVE_PROMPT}")
    out.append(
        f"- subject_ids: {subject_ids} · size: {RENDER['size']} → upscale "
        f"{RENDER['upscale']} → bg {BG['width']}x{BG['height']} via extend"
    )
    triggers = ", ".join(
        f"{CAST[t]['trigger']}" for t in tags if CAST.get(t, {}).get("trigger")
    )
    out.append(f"- triggers applied by the backend, never typed by hand: {triggers}")
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def render_all() -> dict[str, dict[str, str]]:
    """page id -> {relative path: content}."""
    scenes = parse_fountain(FOUNTAIN)
    if not scenes:
        die(f"{FOUNTAIN}: no scenes with a '<!-- page: ... -->' comment found")

    files: dict[str, dict[str, str]] = {}
    for scene in scenes:
        meta = scene["meta"]
        page = meta["page"]
        caption = meta.get("caption", "")
        title = meta.get("title", "")

        layers = build_layers(page, caption, title)
        audios = build_audios(page, scene)

        files[page] = {
            "page.model.md": build_model(page, scene),
            "page.layers.yaml": yaml.safe_dump(
                layers, sort_keys=False, allow_unicode=True, width=100
            ),
            "page.audios.yaml": yaml.safe_dump(
                audios, sort_keys=False, allow_unicode=True, width=100
            ),
        }
    return files


def die(msg: str, code: int = 2):
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(code)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fountain -> Photoshop/biscuit/<page>/{page.model.md,page.layers.yaml,page.audios.yaml}"
    )
    parser.add_argument(
        "--check", action="store_true", help="write nothing; exit 1 if stale"
    )
    args = parser.parse_args(argv)

    files = render_all()
    stale: list[str] = []
    written = 0
    for page, page_files in files.items():
        for name, content in page_files.items():
            path = os.path.join(PAGES_DIR, page, name)
            current = None
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as fh:
                    current = fh.read()
            if current == content:
                continue
            if args.check:
                stale.append(os.path.relpath(path, REPO_ROOT))
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(content)
            written += 1
            print(f"  wrote {os.path.relpath(path, REPO_ROOT)}")

    pages = ", ".join(files)
    if args.check:
        if stale:
            for path in stale:
                print(f"  FAIL stale: {path}", file=sys.stderr)
            return 1
        print(f"ok: {len(files)} pages up to date ({pages})")
        return 0

    print(f"ok: {len(files)} pages ({pages}), {written} file(s) written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
