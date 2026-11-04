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
                          evidence/group.png
  biscuit-video           docs/evidence/video-book/       a real Simulator capture
                          final/<slug>.jpg                of the page playing
  biscuit-video-cropped   docs/evidence/video-book/       the cropped variant of
                          cropped/<slug>.jpg              the same book

    .venv/bin/python docs/figures/make_book_outputs.py
"""
from __future__ import annotations

import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "Scripts"))

import yaml
from PIL import Image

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


def main() -> int:
    os.makedirs(OUT, exist_ok=True)

    save(frame_proof("p5"), "book-biscuit.jpg")

    save(catalogue_page("ellie"), "book-biscuit_sprites.jpg")

    design = Image.open(os.path.join(REPO, "Photoshop/biscuit_design/evidence/group.png"))
    save(design, "book-biscuit_design.jpg")

    save(Image.open(os.path.join(
        REPO, "docs/evidence/video-book/final/biscuit-bounds-out.jpg")), "book-biscuit-video.jpg")

    save(Image.open(os.path.join(
        REPO, "docs/evidence/video-book/cropped/biscuit-comes-home.jpg")),
        "book-biscuit-video-cropped.jpg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
