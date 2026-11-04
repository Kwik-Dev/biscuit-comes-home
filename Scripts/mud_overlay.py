#!/usr/bin/env python3
"""Cake a sprite in mud, using the page's own mud texture.

The image model will not dirty a character: three prompts asking for a puppy
"caked in mud up to the shoulders", "the whole lower half brown", "dripping" all
came back with two discreet patches on the flank and clean paws. So the muddy
variant is made instead of painted — the still supplies the pose and the identity,
the mud supplies the texture, and the result is reproducible:

    .venv/bin/python Scripts/mud_overlay.py \\
        --base Photoshop/biscuit/_sprites/biscuit/sitting.png \\
        --mud  Photoshop/biscuit/_sprites/props/mud-pool.png \\
        --out  Photoshop/biscuit/_sprites/biscuit/muddy.png

The mud texture is taken from the mud-pool prop, so the dirt is the same gouache
brown the puddle is painted in — not a flat overlay in a colour picked by eye.

Coverage is a band, not a wash: patches start below the shoulders and thicken
towards the paws, with the face left readable (a children's book puppy still has
to be cute), and the patch edges are broken up by low-frequency noise so the mud
follows the fur instead of looking decal-stuck.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from PIL import Image, ImageFilter

import create_layered_psd as psd
from fix_sprite_holes import fill_transparent_holes

SEED = 7


def keyed(path: str, tolerance: int = 40) -> Image.Image:
    with Image.open(path) as im:
        return psd.chroma_key(im.convert("RGB"), "auto", tolerance)


def noise(shape: tuple[int, int], cells: int, rng: np.random.Generator) -> np.ndarray:
    """Low-frequency value noise in 0..1 — the patch mask's outline."""
    small = rng.random((cells, cells))
    img = Image.fromarray((small * 255).astype(np.uint8), mode="L")
    img = img.resize((shape[1], shape[0]), Image.BICUBIC)
    return np.asarray(img).astype(np.float32) / 255.0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True, help="the still whose pose you want")
    ap.add_argument("--mud", required=True, help="an image with mud in it (the pool)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--coverage", default="0.42,1.06", help="fraction range of body height that is muddy")
    ap.add_argument("--strength", type=float, default=0.92, help="mud opacity where it lands")
    args = ap.parse_args(argv)

    rng = np.random.default_rng(SEED)
    base = keyed(args.base)
    mud = keyed(args.mud)

    alpha = np.asarray(base)[..., 3].astype(np.float32) / 255.0
    ys, xs = np.where(alpha > 0.5)
    if not len(ys):
        raise SystemExit(f"{args.base}: nothing survives the key")
    top, bottom = ys.min(), ys.max()
    height = max(1, bottom - top)
    width = max(1, xs.max() - xs.min())

    # Mud colour from the pool itself: the mean of its darkest third, so the dirt is
    # the same brown the puddle is painted in rather than a colour picked by eye.
    ma = np.asarray(mud).astype(np.float32)
    opaque = ma[ma[..., 3] > 200][:, :3]
    if not len(opaque):
        raise SystemExit(f"{args.mud}: no mud survives the key")
    lum = opaque.mean(axis=1)
    darkest = opaque[lum <= np.quantile(lum, 0.35)]
    mud_rgb = darkest.mean(axis=0)

    h, w = alpha.shape
    lo, hi = (float(v) for v in args.coverage.split(","))
    band_top = top + lo * height
    band_bottom = top + hi * height

    # Splatter, not a slab: blobs are scattered along the band with a bias towards
    # the bottom, each with its own slight shade, then softened so they follow the fur.
    layer = np.zeros((h, w, 3), np.float32)
    weight = np.zeros((h, w), np.float32)
    body = alpha > 0.5
    for _ in range(320):
        t = rng.random() ** 0.55                      # 0 at the top of the band, 1 at the paws
        cy = band_top + t * (band_bottom - band_top)
        cx = rng.uniform(xs.min() - 0.02 * width, xs.max() + 0.02 * width)
        r = rng.uniform(0.012, 0.075) * height * (1.15 - 0.4 * t)
        ry = max(1.5, r * rng.uniform(0.55, 1.0))
        rx = max(1.5, r * rng.uniform(0.7, 1.6))
        y0, y1 = int(max(0, cy - ry * 1.6)), int(min(h, cy + ry * 1.6))
        x0, x1 = int(max(0, cx - rx * 1.6)), int(min(w, cx + rx * 1.6))
        if y0 >= y1 or x0 >= x1:
            continue
        yy = np.arange(y0, y1, dtype=np.float32)[:, None]
        xx = np.arange(x0, x1, dtype=np.float32)[None, :]
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        blob = np.clip(1.4 - d, 0.0, 1.0) ** 1.5
        shade = mud_rgb * rng.uniform(0.82, 1.18)
        layer[y0:y1, x0:x1] += blob[..., None] * shade
        weight[y0:y1, x0:x1] += blob
    # average the accumulated blobs first, THEN decide opacity — dividing colour by
    # an already-thinned weight is how the first attempt came out white
    with np.errstate(invalid="ignore", divide="ignore"):
        colour = np.where(weight[..., None] > 1e-6, layer / np.maximum(weight[..., None], 1e-6), 0.0)

    # break up the edges with fine noise so the mud sits in the fur
    opacity = np.clip(weight, 0.0, 1.0) * (0.55 + 0.75 * noise((h, w), 40, rng))
    opacity = np.asarray(
        Image.fromarray((np.clip(opacity, 0, 1) * 255).astype(np.uint8), mode="L")
        .filter(ImageFilter.GaussianBlur(1))
    ).astype(np.float32) / 255.0
    weight = np.clip(opacity * args.strength, 0.0, 1.0) * alpha

    out = np.asarray(base).astype(np.float32).copy()
    a = weight[..., None]
    out[..., :3] = out[..., :3] * (1 - a) + colour * a
    # wet mud reads darker and flatter than fur
    out[..., :3] = out[..., :3] * (1 - a * 0.16) + np.array([92, 66, 42], np.float32) * (a * 0.16)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    # The base was chroma-keyed, so the key leaves pinholes *inside* the fur (alpha 0
    # that cannot be reached from the border, plus a few that leak through 1 px
    # channels). Invisible on white, bright speckles over any other background and
    # worse when the sprite is scaled down. Close them here, in the generator, so a
    # regenerated sprite is never holed; the fill only raises alpha and takes its
    # colour from the nearest opaque pixel.
    rgba = np.clip(out, 0, 255).astype(np.uint8)
    rgba, holes, leaked = fill_transparent_holes(rgba)
    if holes or leaked:
        print(f"  closed {holes} enclosed + {leaked} leaked key pinholes")
    Image.fromarray(rgba, mode="RGBA").save(args.out)
    covered = float((weight > 0.35).sum()) / float((alpha > 0.5).sum())
    print(f"wrote {os.path.relpath(args.out)} — mud over {covered * 100:.0f}% of the figure")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
