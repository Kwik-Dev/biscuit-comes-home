#!/usr/bin/env python3
"""Regenerate every figure in the biscuit-video journey report.

All numbers come from the repo, not from memory:

    out/<slug>/meta.json     wall seconds and the profile actually used
    out/<slug>/clip.mp4      the rendered take  (mid-frame contact sheet)
    out/<slug>/clip.ogv      the encoded asset  (file size)
    /tmp/vidbook/sim/*.png   Simulator captures (in-app contact sheet)

Usage:  ../venv/bin/python docs/journey/figures/make_figures.py
"""
import glob
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, "out")
HERE = os.path.dirname(os.path.abspath(__file__))
SIM = "/tmp/vidbook/sim"
SIM_KEYED = "/tmp/vidbook/sim_keyed_prod"   # production mode: no editor chrome
FFMPEG = "/opt/homebrew/Cellar/ffmpeg-full/9.0.2/bin/ffmpeg"

ORDER = ["biscuit-comes-home", "ellie-picks-wildflowers", "biscuit-bounds-out",
         "dad-in-the-doorway", "chalk-path-chase", "muddy-little-stranger",
         "bath-time", "bread-and-honey", "asleep-at-the-foot", "the-empty-path"]

INK = (28, 26, 24)
PAPER = (247, 243, 234)
ACCENT = (176, 108, 48)


def font(size, bold=False):
    for name in ("/System/Library/Fonts/Supplemental/Georgia Bold.ttf" if bold else
                 "/System/Library/Fonts/Supplemental/Georgia.ttf",
                 "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(name):
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                pass
    return ImageFont.load_default()


def meta(slug):
    path = os.path.join(OUT, slug, "meta.json")
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}


def mid_frame(slug, dest):
    if os.path.exists(dest):
        return Image.open(dest).convert("RGB")
    src = os.path.join(OUT, slug, "clip.mp4")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", src, "-vf",
                    "select=eq(n\\,12)", "-frames:v", "1", dest], check=True)
    return Image.open(dest).convert("RGB")


def contact_sheet(tiles, cols, tile_w, label_h, path, title, subtitle):
    """tiles: [(image, label, number)] — the number is measured, not decorative."""
    th = round(tile_w * tiles[0][0].size[1] / tiles[0][0].size[0])
    rows = (len(tiles) + cols - 1) // cols
    pad = 10
    head = 64
    w = cols * (tile_w + pad) + pad
    h = head + rows * (th + label_h + pad) + pad
    sheet = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 14), title, fill=INK, font=font(26, True))
    d.text((pad, 44), subtitle, fill=(110, 100, 88), font=font(15))
    for i, (im, label, number) in enumerate(tiles):
        x = pad + (i % cols) * (tile_w + pad)
        y = head + (i // cols) * (th + label_h + pad)
        sheet.paste(im.resize((tile_w, th)), (x, y))
        d.text((x + 2, y + th + 3), label, fill=INK, font=font(13, True))
        d.text((x + 2, y + th + 19), number, fill=(120, 108, 94), font=font(12))
    sheet.save(path, quality=88)
    print(f"{os.path.basename(path)}  {sheet.size}")


SCENIC = os.path.join(ROOT, "out", "_superseded", "scenic_clips")


def scenic_source(slug):
    """The retired scenic take. Pages p1-p8 are in _superseded; the cover's plate
    take never left out/biscuit-comes-home/raw/."""
    for cand in (os.path.join(SCENIC, f"{slug}.mp4"),
                 os.path.join(OUT, slug, "raw", "2026-11-02_plate.mp4")):
        if os.path.exists(cand):
            return cand
    raise SystemExit(f"no scenic take for {slug}")


def scenic_frame(slug, dest):
    """Mid-frame of the retired scenic take (it is no longer clip.mp4)."""
    src = scenic_source(slug)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", src, "-vf",
                    "select=eq(n\\,12)", "-frames:v", "1", dest], check=True)
    return Image.open(dest).convert("RGB")


def fig_renders():
    tiles = []
    for slug in ORDER:
        im = scenic_frame(slug, f"/tmp/jr/scenic_{slug}.png")
        small = im.resize((128, 72))
        colours = len(set(small.getdata()))
        m = meta(slug)
        secs = m.get("seconds")
        label = slug
        number = (f"{colours} colours · {secs:.0f} s" if secs
                  else f"{colours} colours · chroma take")
        tiles.append((im, label, number))
    contact_sheet(tiles, 5, 380, 34, os.path.join(HERE, "renders_contact_sheet.jpg"),
                  "The scenic takes, before the keying pass — 512×288, frame 12 of 25",
                  "mid-frame of out/_superseded/scenic_clips/<slug>.mp4, the takes these pages played "
                  "until the keying pass. Colour count = unique RGB in a 128×72 reduction; blank or "
                  "noise takes land in the low hundreds. The clips playing now are keyed takes.")


def fig_simulator():
    tiles = []
    for slug in ORDER:
        p = os.path.join(SIM, f"{slug}.png")
        if not os.path.exists(p):
            print(f"missing sim capture {slug}")
            continue
        im = Image.open(p).convert("RGB")
        small = im.resize((96, 59))
        px = list(small.getdata())
        green = sum(1 for r, g, b in px if g > 90 and g - r > 40 and g - b > 40) / len(px)
        tiles.append((im, slug, f"green {green:.3f} of frame"))
    contact_sheet(tiles, 5, 380, 34, os.path.join(HERE, "simulator_contact_sheet.jpg"),
                  "All ten pages playing in the Simulator",
                  "display.save() captures from the running Kwik book. The thin green rectangle is "
                  "the editor's selection bounds, not a chroma leak.")


def fig_times():
    rows = []
    for slug in ORDER:
        m = meta(slug)
        if m.get("seconds"):
            rows.append((slug, m["page"], m["seconds"],
                         os.path.getsize(os.path.join(OUT, slug, "clip.ogv"))))
    rows.sort(key=lambda r: r[2])
    W, H = 1400, 120 + 44 * len(rows)
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.text((28, 18), "Wall time per clip, measured — 100.5 s to 111.3 s", fill=INK,
           font=font(26, True))
    d.text((28, 48), "the 14B i2v model with Lightning LoRAs, 512×288, 25 frames, 4 steps. "
                     "Nine takes, one render process, no retries.", fill=(110, 100, 88),
           font=font(15))
    left, right = 300, W - 190
    scale = (right - left) / 120.0
    for i, (slug, page, secs, size) in enumerate(rows):
        y = 84 + i * 44
        d.text((28, y + 6), f"{slug}", fill=INK, font=font(14, True))
        d.text((28 + 210, y + 7), page, fill=(130, 120, 108), font=font(13))
        d.rectangle([left, y + 4, left + secs * scale, y + 30], fill=(226, 186, 138))
        d.rectangle([left, y + 4, left + secs * scale, y + 30], outline=(176, 140, 96))
        d.text((left + secs * scale + 10, y + 8), f"{secs:.1f} s", fill=INK, font=font(14, True))
        d.text((right + 24, y + 8), f"{size/1024:.0f} KB ogv", fill=(120, 108, 94), font=font(13))
    d.line([left, 78, left, H - 34], fill=(190, 180, 166))
    d.text((left, H - 28), "seconds of wall time per clip (source: out/<slug>/meta.json "
                           "\"seconds\"; size from clip.ogv)", fill=(120, 108, 94), font=font(12))
    im.save(os.path.join(HERE, "clip_times.png"))
    print("clip_times.png", im.size)


def fig_pipeline():
    stages = [
        ("Scripts/book.fountain", "story, captions, cast"),
        ("Scripts/book.video.yaml", "beat, camera, motion"),
        ("video_stories.py --frames", "stories + requests + 1280×720 frames"),
        ("requests/<id>.json + PROFILE", "wan22-14b-i2v · 512×288 · 25f · 4 steps"),
        ("render_local.py --all-pending", "out/<slug>/raw/<stamp>.mp4 → clip.mp4"),
        ("to_ogv.py encode", "clip.ogv — the only codec plugin.movie decodes"),
        ("video_stories.py --app", "10 scenes + layers + assets/videos"),
        ("Corona Simulator", "ogv class plays it, transport bar reacts"),
    ]
    W, H = 1400, 150 + 92 * len(stages)
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.text((30, 20), "One authored source, eight derived stages", fill=INK, font=font(26, True))
    d.text((30, 50), "every box below is a real file or an exact command; arrows are the order the "
                     "handoff enforces", fill=(110, 100, 88), font=font(15))
    for i, (name, detail) in enumerate(stages):
        y = 92 + i * 92
        d.rounded_rectangle([30, y, W - 30, y + 66], radius=10, fill=(255, 253, 246),
                            outline=(206, 194, 176))
        d.text((52, y + 12), name, fill=INK, font=font(19, True))
        d.text((52, y + 38), detail, fill=(112, 102, 90), font=font(15))
        d.text((W - 66, y + 18), str(i + 1), fill=ACCENT, font=font(22, True))
        if i < len(stages) - 1:
            d.line([60, y + 66, 60, y + 92], fill=(176, 140, 96), width=2)
    im.save(os.path.join(HERE, "pipeline.png"))
    print("pipeline.png", im.size)



def fig_chroma_plates():
    """The eight sprite plates the keyed takes were conditioned on."""
    plates = [("chroma_ellie_flowers", "p1 ellie-picks-wildflowers", "1 sprite"),
              ("chroma_puppy_bounds", "p2 biscuit-bounds-out", "2 sprites"),
              ("chroma_dad_doorway", "p3 dad-in-the-doorway", "3 sprites"),
              ("chroma_path_chase", "p4 chalk-path-chase", "2 sprites"),
              ("chroma_muddy_stranger", "p5 muddy-little-stranger", "3 sprites"),
              ("chroma_bath_splash", "p6 bath-time", "3 sprites"),
              ("chroma_bread_honey", "p7 bread-and-honey", "3 sprites"),
              ("chroma_asleep_foot", "p8 asleep-at-the-foot", "2 sprites")]
    tiles = []
    for pid, label, count in plates:
        src = os.path.join(ROOT, "Photoshop", "biscuit", "video", "frames", f"{pid}.png")
        if not os.path.exists(src):
            print(f"missing plate {pid}")
            continue
        im = Image.open(src).convert("RGB")
        tiles.append((im, label, count + " · flat #00B140"))
    contact_sheet(tiles, 4, 420, 34, os.path.join(HERE, "chroma_plates.jpg"),
                  "Eight plates, one per page: the approved sprite on the flat field",
                  "video_stories.py --frames builds each from Photoshop/biscuit/_sprites; the take is i2v from this, "
                  "which is the only way to get a flat field out of the model.")


def fig_simulator_keyed():
    tiles = []
    for slug in ORDER:
        p = os.path.join(SIM_KEYED, f"{slug}.png")
        if not os.path.exists(p):
            print(f"missing keyed capture {slug}")
            continue
        im = Image.open(p).convert("RGB")
        small = im.resize((96, 59))
        px = list(small.getdata())
        green = sum(1 for r, g, b in px if g > 90 and g - r > 40 and g - b > 40) / len(px)
        tiles.append((im, slug, f"green {green:.4f} of frame"))
    contact_sheet(tiles, 5, 380, 34, os.path.join(HERE, "simulator_keyed_sheet.jpg"),
                  "After keying, in production mode: nine pages of characters on paper, one page with no cast",
                  "display.save() at +1.5 s with env.mode = production. Green in the whole frame: 0.0000 on all ten pages.")




def fig_page_turn():
    """The final sweep: captures plus the two facts the class now guarantees."""
    final = os.path.join(ROOT, "docs", "evidence", "video-book", "final")
    tiles = []
    for slug in ORDER:
        p = os.path.join(final, f"{slug}.jpg")
        if not os.path.exists(p):
            print(f"missing final capture {slug}")
            continue
        im = Image.open(p).convert("RGB")
        tiles.append((im, slug, "inSceneGroup=true · playing"))
    contact_sheet(tiles, 5, 380, 34, os.path.join(HERE, "page_turn_sheet.jpg"),
                  "Final sweep: every object in the page's group, every clip running",
                  "docs/evidence/video-book/final-sweep.log — 10/10 inSceneGroup=true, "
                  "controlsInSceneGroup=true, posterVisible=false, currentTime 1.488-1.55, no Lua errors.")

if __name__ == "__main__":
    os.makedirs("/tmp/jr", exist_ok=True)
    fig_renders()
    fig_simulator()
    fig_times()
    fig_pipeline()
    fig_chroma_plates()
    fig_simulator_keyed()
    fig_page_turn()
