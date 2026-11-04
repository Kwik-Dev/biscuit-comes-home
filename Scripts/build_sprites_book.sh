#!/usr/bin/env bash
# Build (or verify) the `biscuit_sprites` book — the sprite catalogue.
#
#   Scripts/build_sprites_book.sh            # build
#   Scripts/build_sprites_book.sh --check    # verify only, non-zero if anything is stale
#
# Same three transforms as the story book, with KWIK_BOOK pointed at the catalogue:
#
#   Scripts/sprites_book.py        -> Photoshop/biscuit_sprites/<page>/page.layers.yaml
#   create_layered_psd.py          -> page.psd + png/<layer>.png
#   layers2lua.py                  -> Solar2D/App/biscuit_sprites/{<page>.lua,components,assets,index.lua}
#
# Every still comes from Photoshop/biscuit/_sprites, so the catalogue cannot drift
# from the art the story pages stage — add a pose there, re-run this, and it appears.
set -euo pipefail

cd "$(dirname "$0")/.."
PY="${PYTHON:-.venv/bin/python}"
MODE="${1:-}"

if [[ ! -x "$PY" ]]; then
  echo "error: $PY not found — create it with: uv venv .venv && uv pip install --python $PY pyyaml pillow psd-tools" >&2
  exit 2
fi

export KWIK_BOOK=biscuit_sprites
PAGES_DIR=Photoshop/biscuit_sprites

run() { if [[ "$MODE" == "--check" ]]; then "$@" --check; else "$@"; fi; }

echo "== 1/5 catalogue pages (stills -> page.layers.yaml)"
run "$PY" Scripts/sprites_book.py

echo "== 2/5 YAML -> PSD + per-layer PNG"
for yaml in "$PAGES_DIR"/*/page.layers.yaml; do
  if [[ "$MODE" == "--check" ]]; then
    "$PY" Scripts/create_layered_psd.py "$yaml" --check >/dev/null
  else
    "$PY" Scripts/create_layered_psd.py "$yaml" >/dev/null
  fi
  echo "   $(dirname "$yaml")"
done

echo "== 3/5 panel thumbnails"
if [[ "$MODE" == "--check" ]]; then
  "$PY" Scripts/psd_thumbnails.py --check | tail -1
else
  "$PY" Scripts/psd_thumbnails.py | tail -1
fi

echo "== 4/5 YAML -> Kwik layer Lua + installed assets + index.lua"
run "$PY" Scripts/layers2lua.py --all

echo "== 5/5 asset gate (installed PNGs vs sources)"
"$PY" Scripts/asset_gate.py --quiet

if [[ "$MODE" == "--check" ]]; then
  echo
  echo "ok: catalogue pages and generated files agree"
else
  echo
  echo "ok: rebuilt biscuit_sprites. Open it by setting env.book = \"biscuit_sprites\" in Solar2D/main.lua"
fi
