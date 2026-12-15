# Roblox Visual-Loop (`rvl`)

An open-source, local-first visual feedback toolkit and Agent Skill for **Roblox Studio** development.
Reproduces the closed-loop workflow (**Generate → Render Preview → Visual Inspect → Self-Fix → Export**) using your own LLM & MCP setup—no proprietary wrapper subscription required.

## Architecture

```text
[ Your AI Agent (Antigravity / Claude / Cursor / Codex) ]
        │
        ├── UI Loop  ──▶ rvl ui  ──▶ Pinevex Renderer (Apache 2.0) ──▶ PNG Preview + Luau
        ├── 3D Loop  ──▶ rvl 3d  ──▶ Headless Blender + Stud Shader ──▶ 2x2 4-View PNG + .glb/.fbx
        └── Code Loop ─▶ Roblox Studio MCP / Rojo ──▶ Luau + Playtest
```

## Requirements

- **macOS / Linux** (tested on macOS with Blender 5.1.0 & Python 3.12)
- **Blender** (`/Applications/Blender.app` or `blender` on `PATH`)
- **uv** (or Python 3.12+ with `venv`)

## Quick Install

```bash
chmod +x install.sh
./install.sh
```

This will:
1. Clone & install [`whutdev/pinevex-renderer`](https://github.com/whutdev/pinevex-renderer) into `tools/pinevex-renderer/.venv` (Python 3.12).
2. Make `scripts/rvl` executable.
3. Symlink `skills/roblox-visual-loop` into `~/.agents/skills/roblox-visual-loop` so Antigravity discovers it globally.

## Usage

### 1. UI Visual Loop (JSON → PNG + Luau)

```bash
./scripts/rvl ui examples/starter_shop_ui.json \
  -o out/starter_shop_ui.png \
  --luau out/starter_shop_ui.luau \
  --size 1280x720
```

### 2. 3D Stud/Low-Poly Model Loop (Blender `bpy` → 4-View PNG + `.glb`)

```bash
./scripts/rvl 3d \
  --script examples/star_creature.py \
  --out-dir out \
  --name star_creature \
  --export glb
```

## Credits & Licenses

- `roblox-visual-loop` scripts, examples, and skill: **MIT License**
- `tools/pinevex-renderer`: **Apache License 2.0** (`whutdev/pinevex-renderer`)
