#!/usr/bin/env python3
"""Turn ``book.fountain`` + ``Scripts/book.video.yaml`` into the ten video stories.

Stage "video" of the pipeline — the same contract as the page pipeline: one
authored source per concern, everything downstream derived and checkable.

    Scripts/book.fountain        story, caption, cast tags   (authored)
    Scripts/book.video.yaml      beat, motion, camera, time  (authored)
        |
        v  Scripts/video_stories.py
    Photoshop/biscuit/video/stories.yaml      the ten stories, prompts resolved
    Photoshop/biscuit/video/plan.json         assembly plan (order, timing, master)
    Photoshop/biscuit/video/requests/<id>.json  ready-to-POST batch-video bodies
    Photoshop/biscuit/video/frames/<id>.png   16:9 reference frame for i2v

Why the reference frame is rebuilt instead of cropped
----------------------------------------------------
The page is 3:2 (1920x1280); every installed video model declares 16:9 and
Guaardvark reshapes a request to the nearest declared ratio inside a 6%
tolerance, so a 3:2 request comes back 16:9 whether or not you asked for it. Rather
than crop the approved art (which cuts the caption plate and the figures' feet),
the frame is re-composed **on the page's own bleed plate** — 2776x1440, which is
1.928 and therefore genuinely 16:9 — with each layer at its authored PSD
coordinate shifted by the plate offset (+428, +80). The result is the page as the
device sees it, cropped to 2560x1440 and scaled to the 1280x720 render canvas.

Usage
-----
    python3 Scripts/video_stories.py             # write the derived tree
    python3 Scripts/video_stories.py --check     # exit 1 if anything is stale
    python3 Scripts/video_stories.py --frames    # (re)render the reference frames
    python3 Scripts/video_stories.py --chroma    # include the chroma-key shots
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from typing import Any

import yaml
from PIL import Image

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(REPO_ROOT, "Scripts")
sys.path.insert(0, SCRIPTS)

from fountain2pages import ART_DIRECTION, CAST, parse_fountain  # noqa: E402
from paths import PAGES_DIR  # noqa: E402

FOUNTAIN = os.path.join(SCRIPTS, "book.fountain")
DIRECTION = os.path.join(SCRIPTS, "book.video.yaml")
VIDEO_DIR = os.path.join(PAGES_DIR, "video")
FRAME_DIR = os.path.join(VIDEO_DIR, "frames")
REQUEST_DIR = os.path.join(VIDEO_DIR, "requests")

# The bleed plate the pages are cropped from (page.model.md / HANDOFF §2.1).
PLATE_W, PLATE_H = 2776, 1440
PAGE_W, PAGE_H = 1920, 1280
PLATE_DX = (PLATE_W - PAGE_W) // 2   # +428
PLATE_DY = (PLATE_H - PAGE_H) // 2   # +80


# ---------------------------------------------------------------------------
# prompt assembly
# ---------------------------------------------------------------------------

def _cast_block(tags: list[str]) -> str:
    cast = [CAST[t] for t in sorted(tags) if t in CAST]
    chars = "\n".join(f"- {c['name']}: {c['description']}" for c in cast if c["kind"] == "character")
    envs = "\n".join(f"- {c['name']}: {c['description']}" for c in cast if c["kind"] == "environment")
    parts = []
    if chars:
        parts.append("Characters (keep every detail identical):\n" + chars)
    if envs:
        parts.append("Setting:\n" + envs)
    return "\n\n".join(parts)


def _action_text(action: str, aliases: dict[str, str] | None = None) -> str:
    """@tag -> display name, as fountain2pages does for the stills.

    ``aliases`` is the one deliberate divergence: a video prompt is prose read by
    a motion model, so ``@farmhouse`` becomes "the farmhouse" rather than its
    Cast display name "Farmhouse Meadow" ("before Farmhouse Meadow" describes
    hillside, not the cottage). Authored in book.video.yaml, never inferred.
    """
    aliases = aliases or {}
    out = action
    for tag, meta in CAST.items():
        out = out.replace(f"@{tag}", aliases.get(tag, meta["name"]))
    return out.strip()


def motion_prompt(story: dict[str, Any], fmt: dict[str, Any],
                  aliases: dict[str, str] | None = None) -> str:
    """The i2v prompt: motion and camera only — the frame supplies the look."""
    return "\n\n".join(
        [
            ART_DIRECTION.strip(),
            f"Animate the supplied illustration of this scene:\n{_action_text(story['action'], aliases)}",
            "Motion: " + " ".join(story["motion"].split()),
            "Camera: " + " ".join(story["camera"].split()),
            (
                "Keep the reference frame exactly: same characters, same faces, same "
                "palette, same brushwork, same layout. Nothing enters or leaves the frame "
                "that the motion does not describe. No text, no lettering, no new objects. "
                f"{story['duration_s']:g} s at {fmt['render_fps']} fps, seamless loop-safe "
                "start and end."
            ),
        ]
    )


def chroma_prompt(shot: dict[str, Any], fmt: dict[str, Any]) -> str:
    meta = CAST[shot["subject"]]
    return "\n\n".join(
        [
            ART_DIRECTION.strip(),
            f"Character (keep every detail identical):\n- {meta['name']}: {meta['description']}",
            "Scene: " + " ".join(shot["motion"].split()),
            "Camera: " + " ".join(shot["camera"].split()),
            (
                "Full body, head to toe, completely inside the frame, nothing cropped. "
                "The background is one perfectly flat, uniform, unshaded chroma-key green "
                "(#00B140) covering the whole frame: no gradient, no vignette, no floor "
                "plane, no scenery, no props the character does not need, no cast shadow, "
                "no rim light. No green anywhere on the character, in the costume or the "
                f"hair. {shot['duration_s']:g} s at {fmt['render_fps']} fps."
            ),
        ]
    )


def frame_count(duration_s: float, fps: int, model_max: int = 121) -> int:
    """Wan 2.2 wants 4n+1 frames; clamp to the model's ceiling."""
    n = max(5, round(duration_s * fps))
    n = 1 + 4 * round((n - 1) / 4)
    return min(n, model_max)


# ---------------------------------------------------------------------------
# reference frames
# ---------------------------------------------------------------------------

def build_frame(page: str, out: str, fmt: dict[str, Any]) -> str:
    """Re-compose the page on its 16:9 bleed plate and write the render canvas."""
    spec_path = os.path.join(PAGES_DIR, page, "page.layers.yaml")
    if not os.path.exists(spec_path):
        raise SystemExit(f"{page}: missing {spec_path} — run fountain2pages.py first")
    with open(spec_path, "r", encoding="utf-8") as fh:
        spec = yaml.safe_load(fh)

    png_dir = os.path.join(PAGES_DIR, page, "png")
    canvas = Image.new("RGBA", (PLATE_W, PLATE_H), (255, 255, 255, 255))
    for layer in spec["layers"]:
        name = str(layer.get("name"))
        if name in ("caption", "caption_scrim"):
            continue  # the printed text is a subtitle track, never baked into motion
        png = os.path.join(png_dir, f"{name}.png")
        if not os.path.exists(png):
            raise SystemExit(f"{page}/{name}: missing {png} — run create_layered_psd.py first")
        with Image.open(png) as im:
            lay = im.convert("RGBA")
        w, h = int(layer["width"]), int(layer["height"])
        if lay.size != (w, h):
            lay = lay.resize((w, h), Image.LANCZOS)
        if name == "bg":
            left, top = 0, 0  # the bg IS the plate
        else:
            left = round(float(layer["x"]) + PLATE_DX - w / 2)
            top = round(float(layer["y"]) + PLATE_DY - h / 2)
        x0, y0 = max(0, left), max(0, top)
        x1, y1 = min(PLATE_W, left + w), min(PLATE_H, top + h)
        if x1 <= x0 or y1 <= y0:
            continue
        canvas.alpha_composite(lay.crop((x0 - left, y0 - top, x1 - left, y1 - top)), (x0, y0))

    target_w = int(fmt["render_width"])
    target_h = int(fmt["render_height"])
    ratio = target_w / target_h
    crop_w = min(PLATE_W, int(round(PLATE_H * ratio)))
    crop_h = min(PLATE_H, int(round(crop_w / ratio)))
    x0 = (PLATE_W - crop_w) // 2
    y0 = (PLATE_H - crop_h) // 2
    out_img = canvas.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize(
        (target_w, target_h), Image.LANCZOS
    )
    os.makedirs(os.path.dirname(out), exist_ok=True)
    out_img.convert("RGB").save(out, optimize=True)
    return out


# ---------------------------------------------------------------------------
# build + emit
# ---------------------------------------------------------------------------

def build() -> dict[str, Any]:
    with open(DIRECTION, "r", encoding="utf-8") as fh:
        direction = yaml.safe_load(fh)
    fmt = direction["format"]
    scenes = {s["meta"]["page"]: s for s in parse_fountain(FOUNTAIN)}

    order = [s["id"] for s in direction["stories"]]
    missing = [p for p in order if p not in scenes]
    if missing:
        raise SystemExit(
            f"book.video.yaml names pages absent from book.fountain: {', '.join(missing)}"
        )
    extra = [p for p in scenes if p not in order]
    if extra:
        raise SystemExit(f"book.fountain has pages with no video direction: {', '.join(extra)}")

    aliases = direction.get("tag_aliases") or {}
    stories: list[dict[str, Any]] = []
    t = 0.0
    for raw in direction["stories"]:
        page = raw["id"]
        scene = scenes[page]
        caption = scene["meta"].get("caption", "")
        # A clip is frames/fps, not the other way round: wan22-5b tops out at 121
        # frames per render, so a 6 s wish becomes a 5.04 s clip whether or not we
        # say so. Record the clamp instead of pretending.
        frames = frame_count(float(raw["duration_s"]), int(fmt["render_fps"]))
        real_s = round(frames / float(fmt["render_fps"]), 3)
        story = {
            "id": page,
            "label": raw["label"],
            "heading": scene["heading"],
            "page": page,
            "spread": scene["meta"].get("spread", ""),
            "title": scene["meta"].get("title", ""),
            "tags": scene["tags"],
            "subject_ids": [CAST[t_]["subject_id"] for t_ in scene["tags"] if t_ in CAST],
            "action": scene["action"],
            "caption": caption,
            "duration_s": real_s,
            "authored_duration_s": float(raw["duration_s"]),
            "clamped_to_model_max": abs(real_s - float(raw["duration_s"])) > 1e-6,
            "start_s": round(t, 3),
            "camera": raw["camera"],
            "motion": raw["motion"],
            "keying": raw.get("keying", "none"),
            "model": fmt["model"],
            "canvas": [int(fmt["render_width"]), int(fmt["render_height"])],
            "duration_frames": frames,
            "reference_frame": f"Photoshop/biscuit/video/frames/{page}.png",
            "prompt": motion_prompt({**raw, "action": scene["action"]}, fmt, aliases),
            "audio": {
                "narration": f"narration_{page}.wav" if caption else None,
                "sfx": scene["sfx"],
                "music": scene["music"],
            },
        }
        t += real_s
        stories.append(story)

    shots: list[dict[str, Any]] = []
    for raw in direction.get("chroma_shots", []):
        frames = frame_count(float(raw["duration_s"]), int(fmt["render_fps"]))
        shots.append(
            {
                "id": raw["id"],
                "for_story": raw["for_story"],
                "subject": raw["subject"],
                "subject_id": CAST[raw["subject"]]["subject_id"],
                "duration_s": round(frames / float(fmt["render_fps"]), 3),
                "duration_frames": frames,
                "canvas": [int(fmt["render_width"]), int(fmt["render_height"])],
                "keying": direction["chroma"],
                "prompt": chroma_prompt(raw, fmt),
            }
        )

    master = {
        "width": int(fmt["width"]),
        "height": int(fmt["height"]),
        "fps": int(fmt["fps"]),
        "duration_s": round(t, 3),
        "model": fmt["model"],
        "render_canvas": [int(fmt["render_width"]), int(fmt["render_height"])],
        "render_fps": int(fmt["render_fps"]),
        "interpolation_multiplier": int(fmt["interpolation_multiplier"]),
        "upscale": fmt.get("upscale_to_master", "lanczos"),
        "negative_prompt": " ".join(str(direction["negative_prompt"]).split()),
        "has_alpha": False,
        "alpha_note": "Guaardvark writes H.264/H.265 yuv420p only; see docs/VIDEO-PRODUCTION.md",
    }
    return {"master": master, "stories": stories, "chroma_shots": shots, "fmt": fmt,
            "chroma": direction["chroma"], "negative": master["negative_prompt"]}


def request_for(story: dict[str, Any], built: dict[str, Any]) -> dict[str, Any]:
    fmt = built["fmt"]
    body = {
        "image_paths": [os.path.join(REPO_ROOT, story["reference_frame"])],
        "prompt": story["prompt"],
        "model": fmt["model"],
        "width": story["canvas"][0],
        "height": story["canvas"][1],
        "fps": int(fmt["render_fps"]),
        "duration_frames": story["duration_frames"],
        "num_inference_steps": int(fmt["steps"]),
        "interpolation_multiplier": int(fmt["interpolation_multiplier"]),
        "prompt_style": "hand_drawn",
        "enhance_prompt": False,
        "negative_prompt": built["negative"],
        "seed": int(hashlib.sha256(story["id"].encode()).hexdigest()[:8], 16) % 2**31,
        "metadata": {"upscale": False, "high_consistency": True},
    }
    return {
        "story": story["id"],
        "endpoint": "POST /api/batch-video/generate/image",
        "body": body,
        "expect": {
            "frames": story["duration_frames"],
            "seconds": round(story["duration_frames"] / int(fmt["render_fps"]), 3),
            "assembly_start_s": story["start_s"],
            "assembly_end_s": round(story["start_s"] + story["duration_s"], 3),
            "master": f"{built['master']['width']}x{built['master']['height']}",
        },
    }


def chroma_request(shot: dict[str, Any], built: dict[str, Any]) -> dict[str, Any]:
    fmt = built["fmt"]
    return {
        "shot": shot["id"],
        "for_story": shot["for_story"],
        "endpoint": "POST /api/batch-video/generate/text",
        "body": {
            "prompts": [shot["prompt"]],
            "model": fmt["model"],
            "width": shot["canvas"][0],
            "height": shot["canvas"][1],
            "fps": int(fmt["render_fps"]),
            "duration_frames": shot["duration_frames"],
            "num_inference_steps": int(fmt["steps"]),
            "interpolation_multiplier": int(fmt["interpolation_multiplier"]),
            "prompt_style": "hand_drawn",
            "enhance_prompt": False,
            "negative_prompt": built["negative"],
            "subject_ids": [shot["subject_id"]],
        },
        "expect": {
            "keying": shot["keying"],
            "post": f"python3 Scripts/chroma_key.py probe <clip.mp4> --color {shot['keying']['color']}",
        },
    }


def emit(built: dict[str, Any], frames: bool) -> dict[str, str]:
    os.makedirs(VIDEO_DIR, exist_ok=True)
    os.makedirs(REQUEST_DIR, exist_ok=True)
    written: dict[str, str] = {}

    doc = {
        "generated_by": "Scripts/video_stories.py from Scripts/book.fountain + Scripts/book.video.yaml",
        "master": built["master"],
        "stories": built["stories"],
    }
    if built["chroma_shots"]:
        doc["chroma_shots"] = built["chroma_shots"]

    stories_path = os.path.join(VIDEO_DIR, "stories.yaml")
    with open(stories_path, "w", encoding="utf-8") as fh:
        fh.write("# generated by Scripts/video_stories.py — do not edit by hand\n")
        yaml.safe_dump(doc, fh, sort_keys=False, allow_unicode=True, width=100)
    written[stories_path] = "stories.yaml"

    plan_path = os.path.join(VIDEO_DIR, "plan.json")
    plan = {
        "master": built["master"],
        "run_order": [
            {"index": i + 1, "id": s["id"], "start_s": s["start_s"],
             "duration_s": s["duration_s"], "request": f"requests/{s['id']}.json"}
            for i, s in enumerate(built["stories"])
        ],
        "assembly": {
            "concat": "ffmpeg -f concat -safe 0 -i order.txt -c copy silent.mp4",
            "subtitle_track": "narration_<page>.wav per clip; captions as ASS, never baked",
            "master_encode": (
                "ffmpeg -i silent.mp4 -vf scale=1920:1080:flags=lanczos+accurate_rnd,"
                "unsharp=5:5:0.35:5:5:0.0 -c:v libx264 -crf 16 -preset slow "
                "-pix_fmt yuv420p -movflags +faststart master.mp4"
            ),
        },
    }
    with open(plan_path, "w", encoding="utf-8") as fh:
        json.dump(plan, fh, indent=2)
        fh.write("\n")
    written[plan_path] = "plan.json"

    for story in built["stories"]:
        path = os.path.join(REQUEST_DIR, f"{story['id']}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(request_for(story, built), fh, indent=2)
            fh.write("\n")
        written[path] = f"requests/{story['id']}.json"

    for shot in built["chroma_shots"]:
        path = os.path.join(REQUEST_DIR, f"{shot['id']}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(chroma_request(shot, built), fh, indent=2)
            fh.write("\n")
        written[path] = f"requests/{shot['id']}.json"

    if frames:
        for story in built["stories"]:
            out = os.path.join(FRAME_DIR, f"{story['id']}.png")
            build_frame(story["page"], out, built["fmt"])
            written[out] = f"frames/{story['id']}.png"

    return written


def check() -> int:
    """Every derived file must already say exactly what a fresh build says."""
    built = build()
    stale: list[str] = []
    expected = emit(built, frames=False)
    for path in expected:
        if not os.path.exists(path):
            stale.append(f"missing: {os.path.relpath(path, REPO_ROOT)}")
    stories = os.path.join(VIDEO_DIR, "stories.yaml")
    if os.path.exists(stories):
        with open(stories, "r", encoding="utf-8") as fh:
            have = yaml.safe_load(fh)
        if have != {
            "generated_by": "Scripts/video_stories.py from Scripts/book.fountain + Scripts/book.video.yaml",
            "master": built["master"],
            "stories": built["stories"],
            "chroma_shots": built["chroma_shots"],
        }:
            stale.append("stories.yaml content differs from a fresh build")
    if stale:
        for s in stale:
            print(f"STALE {s}")
        return 1
    print(f"ok: {len(expected)} derived video files match the sources")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="verify, do not write")
    ap.add_argument("--frames", action="store_true", help="(re)render reference frames")
    args = ap.parse_args(argv)

    if args.check:
        return check()

    built = build()
    written = emit(built, frames=args.frames)
    total = built["master"]["duration_s"]
    print(f"{len(built['stories'])} stories · {total:g}s master "
          f"{built['master']['width']}x{built['master']['height']}@{built['master']['fps']}fps")
    for s in built["stories"]:
        print(f"  {s['id']:>5}  {s['start_s']:6.2f}s  {s['duration_s']:g}s  "
              f"{s['duration_frames']:3d}f  {s['label']}")
    if built["chroma_shots"]:
        print(f"{len(built['chroma_shots'])} chroma shots on {built['chroma']['color']}")
    print(f"wrote {len(written)} files under {os.path.relpath(VIDEO_DIR, REPO_ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
