#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PINEVEX_DIR="$ROOT_DIR/tools/pinevex-renderer"
SKILL_SRC="$ROOT_DIR/skills/roblox-visual-loop"
SKILL_DST="${AGENT_SKILLS_DIR:-$HOME/.agents/skills}/roblox-visual-loop"
BIN_DIR="${RVL_BIN_DIR:-$HOME/.local/bin}"

echo "[1/4] Setting up Pinevex Renderer (Apache 2.0)..."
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

echo "[2/4] Marking CLI scripts executable..."
chmod +x "$ROOT_DIR/scripts/rvl" "$ROOT_DIR/scripts/render_ui.py"

echo "[3/4] Installing 'rvl' command to $BIN_DIR/rvl..."
mkdir -p "$BIN_DIR"
ln -sfn "$ROOT_DIR/scripts/rvl" "$BIN_DIR/rvl"

echo "[4/4] Registering global agent skill at $SKILL_DST..."
mkdir -p "$(dirname "$SKILL_DST")"
ln -sfn "$SKILL_SRC" "$SKILL_DST"

echo ""
echo "Installed successfully!"
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
  echo "Note: Add $BIN_DIR to your PATH (e.g. export PATH=\"\$HOME/.local/bin:\$PATH\")."
fi
echo ""
echo "Quick test:"
echo "  rvl ui $ROOT_DIR/examples/starter_shop_ui.json -o out/shop.png --luau out/shop.luau"
echo "  rvl 3d --script $ROOT_DIR/examples/ronin_samurai.py --out-dir out --name ronin_samurai"
