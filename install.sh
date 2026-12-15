#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PINEVEX_DIR="$ROOT_DIR/tools/pinevex-renderer"
SKILL_SRC="$ROOT_DIR/skills/roblox-visual-loop"
SKILL_DST="$HOME/.agents/skills/roblox-visual-loop"

echo "[1/3] Setting up Pinevex Renderer..."
mkdir -p "$ROOT_DIR/tools"
if [[ ! -d "$PINEVEX_DIR/.git" ]]; then
  git clone --depth 1 https://github.com/whutdev/pinevex-renderer.git "$PINEVEX_DIR"
fi

if [[ ! -x "$PINEVEX_DIR/.venv/bin/python" ]]; then
  if command -v uv >/dev/null 2>&1; then
    (cd "$PINEVEX_DIR" && uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt)
  else
    (cd "$PINEVEX_DIR" && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt)
  fi
fi

echo "[2/3] Marking scripts executable..."
chmod +x "$ROOT_DIR/scripts/rvl" "$ROOT_DIR/scripts/render_ui.py"

echo "[3/3] Registering global skill at $SKILL_DST..."
mkdir -p "$(dirname "$SKILL_DST")"
ln -sfn "$SKILL_SRC" "$SKILL_DST"

echo "Done! Try:"
echo "  $ROOT_DIR/scripts/rvl ui $ROOT_DIR/examples/starter_shop_ui.json -o $ROOT_DIR/out/shop.png --luau $ROOT_DIR/out/shop.luau"
echo "  $ROOT_DIR/scripts/rvl 3d --script $ROOT_DIR/examples/star_creature.py --out-dir $ROOT_DIR/out --name star_creature"
