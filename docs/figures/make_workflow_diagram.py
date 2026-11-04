#!/usr/bin/env python3
"""Render docs/figures/kwik-project-workflow.png — the five-book pipeline, as real paths.

    .venv/bin/python docs/figures/make_workflow_diagram.py

Every box is a script, a book or a gate that exists in this repository; nothing is
decorative. The right-hand column is the loop an AI agent runs, because that is the
part a diagram is usually vague about.
"""
from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "docs", "figures", "kwik-project-workflow.png")

W, H = 2060, 1060
PAPER = (247, 243, 235)
INK = (32, 26, 20)
MUTED = (122, 106, 85)
LINE = (150, 138, 118)

MONO = "/System/Library/Fonts/Menlo.ttc"
SANS = "/System/Library/Fonts/Helvetica.ttc"

PHASE = {
    "src": (0x3b, 0x6e, 0xa5),
    "page": (0x7a, 0x4f, 0xb5),
    "art": (0xa8, 0x60, 0x2a),
    "asm": (0x1f, 0x7a, 0x5c),
    "gate": (0xa3, 0x3b, 0x3b),
    "book": (0x55, 0x55, 0x55),
    "agent": (0x2a, 0x6f, 0x8f),
}


def mono(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(MONO, size)


def sans(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    base = os.path.join(os.path.dirname(SANS), "Supplemental", "Arial Bold.ttf")
    path = base if bold and os.path.exists(base) else SANS
    return ImageFont.truetype(path, size)


def box(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, lines: list[str],
        colour: tuple[int, int, int], fill=(255, 255, 255), first_mono=True) -> None:
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=fill, outline=colour, width=2)
    d.rectangle([x, y, x + 6, y + h], fill=colour)
    ty = y + 12
    for i, line in enumerate(lines):
        font = mono(16) if (i == 0 and first_mono) else sans(15)
        d.text((x + 18, ty), line, font=font, fill=INK if i == 0 else MUTED)
        ty += 22 if i == 0 else 20


def arrow(d: ImageDraw.ImageDraw, x: int, y0: int, y1: int, colour=(150, 138, 118)) -> None:
    d.line([x, y0, x, y1 - 10], fill=colour, width=2)
    d.polygon([(x - 5, y1 - 10), (x + 5, y1 - 10), (x, y1)], fill=colour)


def band(d: ImageDraw.ImageDraw, y: int, label: str, colour) -> None:
    d.text((40, y), label, font=sans(15, bold=True), fill=colour)


def main() -> int:
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    d.text((40, 34), "Kwik project workflow — five books from one repo", font=sans(34, True), fill=INK)
    d.text((42, 82),
           "biscuit-comes-home: one still library, one design bench, one video track (two variants). "
           "Every box is a real script, book or gate.",
           font=sans(17), fill=MUTED)

    # ---------------------------------------------------------------- sources
    band(d, 130, "1 · SOURCES (authored, text only)", PHASE["src"])
    src = [
        (60, "Scripts/book.fountain", "scene -> caption -> plate view"),
        (480, "Photoshop/biscuit_design/sheets.yaml", "frames + views per character"),
        (900, "Scripts/book.video.yaml", "duration, camera, motion, chroma shots"),
        (1320, "Photoshop/biscuit/_sprites/**", "one static PNG per pose"),
    ]
    for x, title, sub in src:
        box(d, x, 160, 400, 66, [title, sub], PHASE["src"])
        arrow(d, x + 200, 226, 274, LINE)

    # ------------------------------------------------------------- authoring
    band(d, 240, "2 · PAGE AUTHORING — three ways to get page.layers.yaml", PHASE["page"])
    pages = [
        (60, "Scripts/fountain2pages.py", "book.fountain -> 10 pages"),
        (480, "Scripts/sprites_book.py", "still library -> 5 catalogue pages"),
        (900, "Scripts/design_build.sh", "kwik CLI -> 17 bench pages"),
        (1320, "Scripts/video_stories.py", "10 story pages (+ cropped 9)"),
    ]
    for x, title, sub in pages:
        box(d, x, 274, 400, 66, [title, sub], PHASE["page"], fill=(252, 250, 244))
        arrow(d, x + 200, 340, 392, LINE)

    # -------------------------------------------------------------- page yaml
    box(d, 60, 392, 1660, 58,
        ["Photoshop/<book>/<page>/page.layers.yaml",
         "layer x/y/w/h in PSD px, layer centres · the ONLY source of truth for geometry"],
        PHASE["page"], fill=(252, 250, 244))
    arrow(d, 890, 450, 496, LINE)

    # ------------------------------------------------------------------- art
    band(d, 466, "3 · ART — guaardvark renders, the page only names what it wants", PHASE["art"])
    art = [
        (60, "Scripts/render_pages.py", "cast-free plate · 1536×1024 -> 1920×1280"),
        (480, "Scripts/render_layered.py", "--sprites / --poses / --props · 768×1024"),
        (900, "Scripts/mud_overlay.py", "composite a pass the model refuses"),
        (1320, "Scripts/upscale_plates.py", "one large source -> bleed is a crop"),
    ]
    for x, title, sub in art:
        box(d, x, 496, 400, 66, [title, sub], PHASE["art"])
        arrow(d, x + 200, 562, 614, LINE)

    # -------------------------------------------------------------- assembly
    band(d, 586, "4 · ASSEMBLY — deterministic, no model", PHASE["asm"])
    asm = [
        (60, "Scripts/create_layered_psd.py", "page.psd + keyed png/<layer>.png"),
        (480, "Scripts/layers2lua.py", "<page>.lua + components/ + assets/ + index.lua"),
        (900, "Scripts/psd_thumbnails.py", "panel previews"),
        (1320, "Scripts/frame_proof.py", "480×320 frame proof per page"),
    ]
    for x, title, sub in asm:
        box(d, x, 614, 400, 66, [title, sub], PHASE["asm"], fill=(250, 252, 250))
        arrow(d, x + 200, 680, 732, LINE)

    # ----------------------------------------------------------------- gates
    band(d, 704, "5 · GATES — a claim without a number is not a result", PHASE["gate"])
    gates = [
        (60, "Scripts/asset_gate.py", "installed PNG == source PNG, every layer"),
        (480, "Scripts/overscan_check.py", "bleed is a crop, no reflection"),
        (900, "Scripts/build_book.sh --check", "sources and generated files agree"),
        (1320, "kwik asset check", "model.lua consistent with code and files"),
    ]
    for x, title, sub in gates:
        box(d, x, 732, 400, 66, [title, sub], PHASE["gate"], fill=(253, 248, 246))

    # ----------------------------------------------------------------- books
    band(d, 812, "6 · THE FIVE BOOKS — Solar2D/App/<book>, selected by env.book", PHASE["book"])
    books = [
        (60, "biscuit", "10 pages · story · build_book.sh"),
        (396, "biscuit_sprites", "5 pages · still catalogue"),
        (732, "biscuit_design", "17 pages · class bench · kwik CLI"),
        (1068, "biscuit-video", "11 pages · full-canvas takes"),
        (1404, "biscuit-video-cropped", "9 pages · per-character crops"),
    ]
    for x, title, sub in books:
        w = 316 if x < 1404 else 336
        box(d, x, 840, w, 74, [title, sub], PHASE["book"], fill=(250, 250, 250))
        arrow(d, x + w // 2, 806, 840, LINE)
        d.text((x + 16, 924), "kwik run . --skin kwikEditorLandscape", font=mono(12), fill=MUTED)

    # ----------------------------------------------------------- agent column
    ax = 1742
    d.text((ax - 6, 130), "AGENT LOOP", font=sans(15, bold=True), fill=PHASE["agent"])
    d.text((ax - 6, 152), "drives steps 2-5, one change at a time", font=sans(13), fill=MUTED)
    steps = [
        "read the source",
        "measure the page",
        "change one layer",
        "run the gate",
        "report the number",
    ]
    y = 182
    for i, step in enumerate(steps):
        d.rounded_rectangle([ax - 8, y, ax + 300, y + 56], radius=20,
                            outline=PHASE["agent"], width=2, fill=(255, 255, 255))
        d.text((ax + 12, y + 18), step, font=sans(15), fill=INK)
        if i < len(steps) - 1:
            d.line([ax + 4, y + 56, ax + 4, y + 84], fill=PHASE["agent"], width=2)
        y += 84
    d.text((ax - 8, y + 6), "loop until the gate", font=sans(13), fill=MUTED)
    d.text((ax - 8, y + 24), "prints ok:", font=sans(13), fill=MUTED)

    d.text((40, H - 46),
           "Sources: docs/PIPELINE.md · docs/DESIGN-BOOK-PLAN.md · docs/VIDEO-PRODUCTION.md · "
           "docs/GUAARDVARK-CLI-EXAMPLES.md · docs/KWIK-CLI-EXAMPLES.md · "
           "docs/KWIK-PROJECT-WORKFLOW.md",
           font=sans(13), fill=MUTED)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print(f"wrote {os.path.relpath(OUT, REPO)}  {img.size[0]}x{img.size[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
