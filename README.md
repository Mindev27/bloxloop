<div align="center">

# bloxloop (`rvl`)

**Open-source visual feedback loop & Agent Skill for Roblox Studio development**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Blender 4.x / 5.x](https://img.shields.io/badge/Blender-4.x%20%2F%205.x-orange.svg)](https://www.blender.org/)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/)
[![Pinevex Renderer](https://img.shields.io/badge/UI%20Engine-Pinevex%20(Apache%202.0)-green.svg)](https://github.com/whutdev/pinevex-renderer)

Give your AI coding agent (**Antigravity, Claude Code, Cursor, Codex**) **eyes** before shipping assets to Roblox Studio — completely locally, with **zero action caps or third-party subscriptions**.

</div>

---

## Showcase (Generated & Visually Self-Corrected via `rvl`)

| Roblox Cartoon Shop UI (`rvl ui`) | Stud-Style 3D Ronin Samurai (`rvl 3d`) |
| :---: | :---: |
| ![Star Shop UI](docs/assets/star_shop_ui.png) | ![Ronin Samurai 4-View](docs/assets/ronin_samurai_4view.png) |
| *Pinevex JSON → PNG Preview + 4,048-line Luau* | *Headless Blender EEVEE 4-View (1.1s) + `.glb` (1,848 tris)* |

| Stud-Style Star Creature (`rvl 3d`) |
| :---: |
| ![Star Creature 4-View](docs/assets/star_creature_4view.png) |
| *Procedural Roblox stud shader + Neon eyes (428 tris)* |

---

## Why This Exists

Most AI coding agents write Roblox `ScreenGui` trees and Blender `bpy` scripts **blind** — leading to clipped text, dark gradient tints, occluded faces, and broken silhouettes.

`bloxloop` (`rvl`) closes the loop locally:

```text
[ Your AI Agent (Antigravity / Claude Code / Cursor / Codex) ]
        │
        ├── UI Loop  ──▶ rvl ui  ──▶ Pinevex Renderer (CPU)      ──▶ PNG Preview + Luau
        ├── 3D Loop  ──▶ rvl 3d  ──▶ Headless Blender + Stud API ──▶ 2x2 4-View PNG + .glb/.fbx
        └── Code Loop ─▶ Roblox Studio MCP / Rojo                ──▶ Luau + Playtest
```

1. **Generate** a UI JSON tree or procedural Blender `bpy` script.
2. **Render** an instant preview PNG (UI screenshot or 2×2 4-angle turntable).
3. **Inspect** the PNG with your multimodal LLM and catch visual bugs immediately.
4. **Fix & Export** clean Luau code or Roblox-ready `.glb` / `.fbx` (with automatic 10,000-triangle budget check).

---

## Requirements

- **macOS or Linux** (tested on macOS with Blender 5.1.0 & Python 3.12)
- **Blender** (`/Applications/Blender.app` on macOS, or `blender` on `PATH`, or set `BLENDER_BIN`)
- **uv** (recommended) or **Python 3.12+**

---

## Quick Install

```bash
git clone https://github.com/<your-username>/bloxloop.git
cd bloxloop
chmod +x install.sh
./install.sh
```

What `install.sh` does:
1. Clones and installs [`whutdev/pinevex-renderer`](https://github.com/whutdev/pinevex-renderer) (Apache 2.0) into an isolated Python 3.12 `.venv`.
2. Installs the `rvl` CLI command to `~/.local/bin/rvl`.
3. Registers the Agent Skill at `~/.agents/skills/roblox-visual-loop` (works out of the box with Antigravity and compatible agents).

---

## Usage

### 1. UI Visual Loop (`rvl ui`)

Render any Pinevex Roblox UI JSON to a PNG preview and export matching Luau code:

```bash
# Minimal shop modal example
rvl ui examples/starter_shop_ui.json \
  -o out/starter_shop_ui.png \
  --luau out/starter_shop_ui.luau \
  --size 1280x720

# Full checkerboard-gradient Star Shop UI generator
python3 examples/gen_general_shop_ui.py
rvl ui out/general/star_shop_ui.json \
  -o out/general/star_shop_ui.png \
  --luau out/general/star_shop_ui.luau \
  --size 1280x720
```

### 2. 3D Stud/Low-Poly Loop (`rvl 3d`)

Run a procedural Blender `bpy` script to render a 2×2 4-view turntable PNG + export `.glb`/`.fbx` + generate a triangle/stud-dimension JSON report:

```bash
# Stud-style Ronin Samurai
rvl 3d \
  --script examples/ronin_samurai.py \
  --out-dir out \
  --name ronin_samurai \
  --export glb

# Inspect an existing .glb / .fbx / .obj / .blend asset
rvl 3d \
  --input path/to/model.glb \
  --out-dir out \
  --name inspected_model \
  --export none
```

Inside any `--script`, `rvl` injects the `rvl_blender` helper module:
- `rvl.make_stud_material(name, (r, g, b), stud_scale=5.0)` — procedural Roblox stud plastic shader
- `rvl.make_neon_material(name, (r, g, b), strength=4.5)` — Roblox Neon emission shader
- `rvl.assign_material(obj, mat)` & `rvl.add_bevel(obj, width=0.03, segments=1)`

### 3. Using with AI Agents (Claude Code / Cursor / Antigravity)

- **Antigravity:** Automatically discovered via `~/.agents/skills/roblox-visual-loop/SKILL.md`.
- **Claude Code / Cursor / Codex:** Point your agent to `skills/roblox-visual-loop/SKILL.md` (or add a one-line reference in your project's `CLAUDE.md` / `.cursorrules`).

---

## Project Structure

```text
.
├── install.sh                       # One-command setup (Pinevex venv + CLI + skill)
├── scripts/
│   ├── rvl                          # Unified CLI wrapper (symlink-safe)
│   ├── render_ui.py                 # Offline Pinevex JSON -> PNG + Luau CLI
│   └── blender_4view.py             # Headless Blender 2x2 turntable + stud shader + exporter
├── skills/
│   └── roblox-visual-loop/SKILL.md  # Agent skill instructions
├── examples/
│   ├── starter_shop_ui.json         # Minimal Roblox shop UI tree
│   ├── gen_general_shop_ui.py       # Full checkerboard cartoon Star Shop UI generator
│   ├── star_creature.py             # Low-poly stud Star Creature (428 tris)
│   ├── ronin_samurai.py             # Straw-hat Ronin Samurai (1,848 tris)
│   └── void_golem_monster.py        # Void Crystal Golem boss monster
└── docs/assets/                     # Showcase preview PNGs
```

---

## Credits & Licenses

- **This repository (`bloxloop` / `rvl`):** [MIT License](LICENSE)
- **UI Rendering Engine:** [`whutdev/pinevex-renderer`](https://github.com/whutdev/pinevex-renderer) ([Apache License 2.0](https://github.com/whutdev/pinevex-renderer/blob/main/LICENSE))
