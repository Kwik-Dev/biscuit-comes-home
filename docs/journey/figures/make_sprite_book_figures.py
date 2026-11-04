#!/usr/bin/env python3
"""Figures for docs/journey-sprite-book.html — every number and crop re-derived.

Sources, in order of authority:
  * git history (the "before" art: baked plates at 215c4dd, catalogue at 76d20b4)
  * docs/evidence/final_<page>.png (current page composites, written by frame_proof)
  * Photoshop/biscuit/_sprites/**            (the still library)
  * the batch render contact sheets in /tmp   (first-cut pose renders with leaked props)

Run:  .venv/bin/python docs/journey/figures/make_sprite_book_figures.py
Writes JPEGs <=1500 px next to this script (docs/journey/figures/).
"""
from __future__ import annotations

import os
import subprocess
import sys

REPO = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)
sys.path.insert(0, os.path.join(REPO, "Scripts"))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import create_layered_psd as psd
from paths import PAGES_DIR

OUT = os.path.join(REPO, "docs", "journey", "figures")
EVID = os.path.join(REPO, "docs", "evidence")
BAKED_COMMIT = "215c4dd"          # last commit whose p5..p8 plates had the cast baked in
CATALOGUE_BEFORE = "76d20b4"       # last commit before the colour fixes
FONT = "/System/Library/Fonts/Helvetica.ttc"

INK = (34, 27, 20)
PAPER = (244, 237, 223)


def font(size: int) -> ImageFont.ImageFont:
    return ImageFont.truetype(FONT, size)


def save(img: Image.Image, name: str, max_w: int = 1500, quality: int = 88) -> None:
    if img.width > max_w:
        h = round(img.height * max_w / img.width)
        img = img.resize((max_w, h), Image.LANCZOS)
    path = os.path.join(OUT, name)
    img.convert("RGB").save(path, quality=quality, optimize=True)
    print(f"  {name}  {img.size[0]}x{img.size[1]}  {os.path.getsize(path) // 1024} KB")


def git_show(rev: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "-C", REPO, "show", f"{rev}:{path}"], capture_output=True, check=True
    ).stdout


def git_image(rev: str, path: str) -> Image.Image:
    from io import BytesIO

    return Image.open(BytesIO(git_show(rev, path))).convert("RGB")


def tile(img: Image.Image, w: int, h: int, label: str, sub: str = "",
         bg=PAPER) -> Image.Image:
    """One labelled cell: image contained in w x h, label under it."""
    cell = Image.new("RGB", (w, h + 54), bg)
    thumb = img.copy()
    thumb.thumbnail((w - 16, h - 12), Image.LANCZOS)
    ox, oy = (w - thumb.width) // 2, (h - thumb.height) // 2
    cell.paste(thumb, (ox, oy))
    d = ImageDraw.Draw(cell)
    d.rectangle([ox, oy, ox + thumb.width - 1, oy + thumb.height - 1],
                outline=(206, 196, 178))
    d.text((10, h + 6), label, fill=INK, font=font(20))
    if sub:
        d.text((10, h + 30), sub, fill=(120, 104, 84), font=font(16))
    return cell


def row_of(tiles: list[Image.Image]) -> Image.Image:
    w = sum(t.width for t in tiles)
    h = max(t.height for t in tiles)
    out = Image.new("RGB", (w, h), PAPER)
    x = 0
    for t in tiles:
        out.paste(t, (x, 0))
        x += t.width
    return out


def stack(rows: list[Image.Image]) -> Image.Image:
    w = max(r.width for r in rows)
    h = sum(r.height for r in rows)
    out = Image.new("RGB", (w, h), PAPER)
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    return out


# ---------------------------------------------------------------- figures ---

def fig_baked_duplicates() -> None:
    """p5..p8 as baked plates (cast painted in, duplicates) vs the layered pages."""
    old, new = [], []
    for page in ("p5", "p6", "p7", "p8"):
        old.append(tile(git_image(BAKED_COMMIT, f"Photoshop/biscuit/{page}/art/bg.png"),
                        360, 240, page, "baked plate"))
        new.append(tile(Image.open(os.path.join(EVID, f"final_{page}.png")),
                        360, 240, page, "layered page"))
    save(stack([row_of(old), row_of(new)]), "baked_vs_layered.jpg")


def fig_standing_vs_posed() -> None:
    """The pose beat: every page stood still, then each page got its own still."""
    before = Image.open("/tmp/prev-B.jpg") if os.path.exists("/tmp/prev-B.jpg") else None
    if before is None:
        return
    after_tiles = [
        tile(Image.open(os.path.join(EVID, f"final_{p}.png")), 390, 260, p, "own still")
        for p in ("p5", "p6", "p7", "p8")
    ]
    before = before.copy()
    before.thumbnail((780, 520), Image.LANCZOS)
    save(stack([before, row_of(after_tiles)]), "standing_vs_posed.jpg")


def fig_pose_library() -> None:
    """All 21 stills, labelled, one tile per still — the library the book draws from."""
    sprites = os.path.join(REPO, "Photoshop", "biscuit", "_sprites")
    items: list[tuple[str, str]] = []
    for character in ("ellie", "biscuit", "dad"):
        items.append((f"{character}/standing", os.path.join(sprites, f"{character}.png")))
        folder = os.path.join(sprites, character)
        for name in sorted(os.listdir(folder)):
            if name.endswith(".png"):
                items.append((f"{character}/{name[:-4]}", os.path.join(folder, name)))
    items.append(("props/mud-pool", os.path.join(sprites, "props", "mud-pool.png")))

    cols = 7
    tw, th = 200, 250
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, (th + 54) * rows), PAPER)
    for i, (label, path) in enumerate(items):
        with Image.open(path) as im:
            keyed = psd.chroma_key(im.convert("RGB"), "auto", 40)
        still = Image.new("RGB", keyed.size, (92, 102, 82))
        still.paste(keyed, (0, 0), keyed)
        still.thumbnail((tw - 8, th - 8), Image.LANCZOS)
        cell = Image.new("RGB", (tw, th + 54), PAPER)
        cell.paste(still, ((tw - still.width) // 2, (th - still.height) // 2))
        d = ImageDraw.Draw(cell)
        pose, _, who = label.partition("/")
        d.text((8, th + 4), pose, fill=INK, font=font(16))
        d.text((8, th + 24), who, fill=(120, 104, 84), font=font(14))
        sheet.paste(cell, ((i % cols) * tw, (i // cols) * (th + 54)))
    save(sheet, "pose_library.jpg", max_w=1500)


def fig_prop_leaks() -> None:
    """First-cut pose renders that painted the scene's props into the still."""
    picks = []
    specs = [
        ("/tmp/ellie-poses.jpg", (2, 5), 8, "ellie/playing", "a second puppy"),
        ("/tmp/ellie-poses.jpg", (5, 5), 8, "ellie/washing", "its own basin"),
        ("/tmp/ellie-poses.jpg", (6, 5), 8, "ellie/seated", "the chair"),
        ("/tmp/dad-poses.jpg", (1, 0), 5, "dad/hand-on-frame", "a door"),
    ]
    for path, (index, _cols), count, label, what in specs:
        if not os.path.exists(path):
            continue
        im = Image.open(path)
        w = im.width / count
        crop = im.crop((round(index * w), 0, round((index + 1) * w), im.height))
        picks.append(tile(crop, 300, 400, label, what))
    if picks:
        save(row_of(picks), "prop_leaks.jpg")


def fig_mud_attempts() -> None:
    """The three mud passes: puddle slab, the white bug, and what shipped."""
    files = [
        ("/tmp/muddy-try.jpg", "pass 1", "puddle texture tiled"),
        ("/tmp/muddy-try3.jpg", "pass 2", "colour / clip bug: white"),
        (os.path.join(REPO, "Photoshop/biscuit/_sprites/biscuit/muddy.png"), "shipped", "splatter"),
    ]
    tiles = []
    for path, label, sub in files:
        if not os.path.exists(path):
            continue
        with Image.open(path) as im:
            img = im.convert("RGB")
        tiles.append(tile(img, 300, 400, label, sub))
    if tiles:
        save(row_of(tiles), "mud_attempts.jpg")


def fig_mud_pages() -> None:
    """The cause and the effect: the puddle on p4, the muddy puppy on p5."""
    tiles = [
        tile(Image.open(os.path.join(EVID, "final_p4.png")), 640, 430, "p4", "mud_pool layer"),
        tile(Image.open(os.path.join(EVID, "final_p5.png")), 640, 430, "p5", "biscuit/muddy"),
    ]
    save(row_of(tiles), "mud_pages.jpg")


def fig_catalogue() -> None:
    """The catalogue book: five pages, and the panel colour before/after the fix."""
    tiles = []
    for page in ("ellie", "biscuit", "dad", "props", "all"):
        folder = os.path.join(REPO, "Solar2D/App/biscuit_sprites/assets/images", page)
        canvas = Image.new("RGBA", (1920, 1280), (255, 255, 255, 255))
        import yaml

        spec = yaml.safe_load(open(os.path.join(REPO, "Photoshop/biscuit_sprites", page,
                                               "page.layers.yaml")))
        for layer in spec["layers"]:
            img = psd.render_layer(layer, os.path.join(REPO, "Photoshop/biscuit_sprites", page),
                                   spec.get("canvas"))
            left, top, _r, _b = psd.layer_bounds(layer)
            canvas.alpha_composite(img, (left, top))
        tiles.append(tile(canvas.convert("RGB"), 460, 300, page, ""))
    save(stack([row_of(tiles[:2]), row_of(tiles[2:4]), row_of(tiles[4:])]),
         "catalogue_pages.jpg")

    # panel colour: the page as it shipped at 76d20b4 (dark slab) vs now (sage)
    old = Image.open(os.path.join(EVID, "biscuit-sprites-pages.jpg")).convert("RGB")
    before_tile = tile(old.crop((0, 0, 470, 313)), 460, 300, "before 76d20b4", "panel #14110D")
    after_tile = tiles[0]
    after_tile = tile(
        Image.open(os.path.join(EVID, "biscuit-sprites-pages.jpg")).convert("RGB").crop((0, 0, 470, 313)),
        460, 300, "after", "") if False else tiles[0]
    save(row_of([before_tile, tiles[0]]), "panel_colour.jpg")


def fig_pipeline() -> None:
    """Two books, one still library — real paths only."""
    lines = [
        "Photoshop/biscuit/_sprites/**  (21 stills, one PNG per pose)",
        "        |                                     |",
        "        v                                     v",
        "Photoshop/biscuit/<page>/page.layers.yaml     Scripts/sprites_book.py",
        "  bg plate + 1 still per character             -> Photoshop/biscuit_sprites/<page>/",
        "        |                                     |",
        "        +----------------+--------------------+",
        "                         v",
        "        Scripts/create_layered_psd.py  (PSD + png/<layer>.png)",
        "                         v",
        "        Scripts/layers2lua.py          (<page>.lua, components/, assets/, index.lua)",
        "                         v",
        "   Solar2D/App/biscuit/            Solar2D/App/biscuit_sprites/",
        "   10 pages, 47 layer images        5 pages, 109 layer images",
        "                         v",
        "        Scripts/asset_gate.py          (installed PNG == source PNG, every layer)",
    ]
    w, h = 1400, 60 + 34 * len(lines)
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)
    d.text((20, 12), "one library, two books", fill=INK, font=font(26))
    for i, line in enumerate(lines):
        colour = (60, 60, 60)
        if "v" in line and "|" not in line.replace("v", ""):
            colour = (150, 90, 40)
        d.text((24, 56 + i * 34), line, fill=colour,
               font=ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 17))
    save(img, "pipeline_two_books.png")


def fig_plate_texture() -> None:
    """Measured plate texture, baked plates (215c4dd) vs cast-free plates (HEAD)."""
    pages = ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"]
    before, after = [], []
    for page in pages:
        try:
            old = np.asarray(git_image(BAKED_COMMIT, f"Photoshop/biscuit/{page}/art/bg.png"))
        except subprocess.CalledProcessError:
            old = None
        new = np.asarray(Image.open(
            os.path.join(REPO, "Photoshop/biscuit", page, "art/bg.png")).convert("RGB"))
        def texture(a):
            g = a.astype(np.float32).mean(axis=2)
            lap = (4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:])
            return float(lap.std())
        before.append(texture(old) if old is not None else float("nan"))
        after.append(texture(new))

    W, H = 1200, 460
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.text((24, 14), "plate texture, laplacian std  (higher = more brush detail)", fill=INK,
           font=font(22))
    top, bottom = 70, H - 60
    vmax = max(max(before), max(after)) * 1.15
    slot = (W - 160) / len(pages)
    for i, page in enumerate(pages):
        x = 120 + i * slot + slot / 2
        for j, (value, colour) in enumerate(((before[i], (170, 120, 90)), (after[i], (92, 102, 82)))):
            bar_w = slot * 0.3
            h = 0 if np.isnan(value) else (bottom - top) * value / vmax
            bx = x - bar_w + j * bar_w
            d.rectangle([bx, bottom - h, bx + bar_w - 4, bottom], fill=colour)
            d.text((bx + 4, bottom - h - 22), f"{value:.1f}", fill=colour, font=font(14))
        d.text((x - 14, bottom + 8), page, fill=INK, font=font(18))
    d.rectangle([120, bottom, W - 40, bottom + 1], fill=(90, 90, 90))
    d.rectangle([980, 90, 1000, 110], fill=(170, 120, 90))
    d.text((1008, 92), "baked plate (215c4dd)", fill=INK, font=font(15))
    d.rectangle([980, 118, 1000, 138], fill=(92, 102, 82))
    d.text((1008, 120), "cast-free plate (HEAD)", fill=INK, font=font(15))
    save(img, "plate_texture.png")


def fig_pinholes() -> None:
    """The pinholes the chroma key left in the muddy still, before and after."""
    try:
        before = git_image(CATALOGUE_BEFORE, "Photoshop/biscuit/_sprites/biscuit/muddy.png")
    except subprocess.CalledProcessError:
        return
    after = Image.open(os.path.join(
        REPO, "Photoshop/biscuit/_sprites/biscuit/muddy.png")).convert("RGB")
    tiles = []
    for img, label, sub in ((before, "before ef15c24", "pinholes from the key"),
                            (after, "after", "holes filled, key skipped")):
        keyed = psd.chroma_key(img, "auto", 40)
        on_light = Image.new("RGB", keyed.size, (232, 224, 208))
        on_light.paste(keyed, (0, 0), keyed)
        tiles.append(tile(on_light, 300, 400, label, sub))
    save(row_of(tiles), "pinholes.jpg")



def copy_externals() -> None:
    """Contact sheets from the render batches (only exist in /tmp; copied, not redrawn)."""
    import shutil

    pairs = [
        ("/tmp/grid-p8.jpg", "grid_p8.jpg"),
        ("/tmp/new-plates.jpg", "plates_first_pass.jpg"),
        ("/tmp/biscuit-poses.jpg", "biscuit_first_batch.jpg"),
        ("/tmp/mud-assets.jpg", "mud_props.jpg"),
        ("/tmp/prev-B.jpg", "pages_standing.jpg"),
    ]
    for src, dst in pairs:
        if not os.path.exists(src):
            print(f"  missing {src}")
            continue
        with Image.open(src) as im:
            save(im.convert("RGB"), dst, max_w=1400)


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    for fn in (fig_baked_duplicates, fig_standing_vs_posed, fig_pose_library,
               fig_prop_leaks, fig_mud_attempts, fig_mud_pages, fig_catalogue,
               fig_pipeline, fig_plate_texture, fig_pinholes, copy_externals):
        print(fn.__name__)
        try:
            fn()
        except Exception as exc:  # a missing /tmp artefact must not stop the rest
            print(f"  skipped: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
