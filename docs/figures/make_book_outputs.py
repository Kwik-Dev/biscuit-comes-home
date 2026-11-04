#!/usr/bin/env python3
"""Render one output page per book, for docs/KWIK-PROJECT-WORKFLOW.md §10.

Each image is the thing the book actually shows, not a mock — but the five books
produce five different *kinds* of output, so each caption in the document says
which kind it is:

  biscuit                 docs/evidence/final_p5.png    frame proof: the plugin's
                                                        geometry applied to the
                                                        installed PNGs
  biscuit_sprites         composited from                the installed layer PNGs
                          Solar2D/App/biscuit_sprites/    (same pixels the
                          assets/images/<page>/           Simulator loads)
  biscuit_design          Photos…/biscuit_design/         a real Simulator capture
                          evidence/sprite.png             of the reference bench
  biscuit-video           docs/evidence/video-book/       a real Simulator capture
                          final/<slug>.jpg                of the page playing
  biscuit-video-cropped   docs/evidence/video-book/       the cropped variant of
                          cropped/<slug>.jpg              the same book

It also writes docs/figures/book-thumbnails.jpg — the same five pages as a
labelled strip for the top of docs/KWIK-PROJECT-WORKFLOW.md.

    .venv/bin/python docs/figures/make_book_outputs.py
"""
from __future__ import annotations

import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "Scripts"))

import yaml
from PIL import Image, ImageDraw, ImageFont

import create_layered_psd as psd

OUT = os.path.join(REPO, "docs", "figures")
WIDTH = 960
PAPER = (244, 237, 223)


def save(img: Image.Image, name: str) -> None:
    img = img.convert("RGB")
    if img.width > WIDTH:
        h = round(img.height * WIDTH / img.width)
        img = img.resize((WIDTH, h), Image.LANCZOS)
    path = os.path.join(OUT, name)
    img.save(path, quality=90, optimize=True)
    print(f"  {name}  {img.size[0]}x{img.size[1]}  {os.path.getsize(path) // 1024} KB")


def frame_proof(page: str) -> Image.Image:
    """What Scripts/frame_proof.py wrote for the story book."""
    return Image.open(os.path.join(REPO, "docs/evidence", f"final_{page}.png"))


def catalogue_page(page: str) -> Image.Image:
    """Composite a biscuit_sprites page from its installed layer PNGs."""
    base = os.path.join(REPO, "Photoshop/biscuit_sprites", page)
    spec = yaml.safe_load(open(os.path.join(base, "page.layers.yaml")))
    canvas = Image.new("RGBA", (spec["canvas"]["width"], spec["canvas"]["height"]),
                       (255, 255, 255, 255))
    for layer in spec["layers"]:
        img = psd.render_layer(layer, base, spec.get("canvas"))
        left, top, _r, _b = psd.layer_bounds(layer)
        canvas.alpha_composite(img, (left, top))
    return canvas.convert("RGB")


def clip_frame(path: str, at: float = 1.2) -> Image.Image:
    """One decoded frame of a shipped clip."""
    tmp = "/tmp/figure_frame.png"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(at), "-i", path, "-frames:v", "1", tmp, "-y"],
        check=True,
    )
    return Image.open(tmp)


def strip(files: list[tuple[str, str, str]]) -> None:
    """One labelled row: (image file, book name, one-line subtitle)."""
    tile_w, tile_h, label_h = 320, 214, 52
    paper = (247, 243, 235)
    ink = (32, 26, 20)
    muted = (122, 106, 85)
    sheet = Image.new("RGB", (tile_w * len(files), tile_h + label_h), paper)
    d = ImageDraw.Draw(sheet)
    sans = "/System/Library/Fonts/Helvetica.ttc"
    bold = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    for i, (name, title, sub) in enumerate(files):
        with Image.open(os.path.join(OUT, name)) as im:
            thumb = im.convert("RGB")
        thumb.thumbnail((tile_w - 16, tile_h - 14), Image.LANCZOS)
        x = i * tile_w + (tile_w - thumb.width) // 2
        y = (tile_h - thumb.height) // 2
        sheet.paste(thumb, (x, y))
        d.rectangle([x, y, x + thumb.width - 1, y + thumb.height - 1], outline=(206, 196, 178))
        d.text((i * tile_w + 10, tile_h + 6), title,
               font=ImageFont.truetype(bold if os.path.exists(bold) else sans, 17), fill=ink)
        d.text((i * tile_w + 10, tile_h + 28), sub,
               font=ImageFont.truetype(sans, 14), fill=muted)
    path = os.path.join(OUT, "book-thumbnails.jpg")
    sheet.save(path, quality=92, optimize=True)
    print(f"  book-thumbnails.jpg  {sheet.width}x{sheet.height}  {os.path.getsize(path) // 1024} KB")


def main() -> int:
    os.makedirs(OUT, exist_ok=True)

    save(frame_proof("p5"), "book-biscuit.jpg")

    save(catalogue_page("ellie"), "book-biscuit_sprites.jpg")

    design = Image.open(os.path.join(REPO, "Photoshop/biscuit_design/evidence/sprite.png"))
    save(design, "book-biscuit_design.jpg")

    save(Image.open(os.path.join(
        REPO, "docs/evidence/video-book/final/biscuit-bounds-out.jpg")), "book-biscuit-video.jpg")

    save(Image.open(os.path.join(
        REPO, "docs/evidence/video-book/cropped/biscuit-comes-home.jpg")),
        "book-biscuit-video-cropped.jpg")

    strip([
        ("book-biscuit.jpg", "biscuit", "10 pages · the story"),
        ("book-biscuit_sprites.jpg", "biscuit_sprites", "5 pages · still catalogue"),
        ("book-biscuit_design.jpg", "biscuit_design", "17 pages · class bench"),
        ("book-biscuit-video.jpg", "biscuit-video", "11 pages · takes"),
        ("book-biscuit-video-cropped.jpg", "biscuit-video-cropped", "9 pages · crops"),
    ])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
