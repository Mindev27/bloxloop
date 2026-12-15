---
name: roblox-visual-loop
description: >-
  Open-source visual feedback loop for Roblox Studio development (Ropilot-style
  closed-loop workflow using your own LLM + MCP). Use when designing or iterating
  on Roblox ScreenGui UIs (renders PNG previews + Luau via Pinevex Renderer) or
  generating low-poly / stud-style 3D Roblox models in Blender (renders 2x2
  4-view turntable PNGs + exports .glb/.fbx for Roblox Studio).
---

# Roblox Visual-Loop Skill

This skill gives the agent "eyes" before shipping assets to Roblox Studio,
reproducing the core closed-loop workflow (generate → render PNG → visually
inspect → fix → export) completely locally and open-source.

Toolkit root: `/Users/lee/.gemini/antigravity/scratch/roblox-visual-loop`
CLI wrapper: `/Users/lee/.gemini/antigravity/scratch/roblox-visual-loop/scripts/rvl`

---

## Workflow 1: Roblox UI Visual Loop (Pinevex Renderer)

Use this whenever creating or revising a Roblox `ScreenGui`, shop modal, HUD,
or inventory layout.

1. **Draft the UI tree as Pinevex JSON** (supports `Frame`, `TextLabel`,
   `TextButton`, `ImageLabel`, `ScrollingFrame`, `UICorner` via `corner`,
   `UIStroke` via `strokes`, `UIGradient` via `gradient`, `textScaled`,
   `FredokaOne` / `Montserrat` fonts, etc.).
   Reference example: `/Users/lee/.gemini/antigravity/scratch/roblox-visual-loop/examples/starter_shop_ui.json`
2. **Render PNG preview + Luau script**:
   ```bash
   /Users/lee/.gemini/antigravity/scratch/roblox-visual-loop/scripts/rvl ui \
     <ui.json> -o <preview.png> --luau <out.luau> --size 1280x720
   ```
3. **Visually inspect `<preview.png>` with `read_file`**:
   - Check for clipped or overflowing text, overlapping frames, weak contrast,
     off-center anchor points, or mobile aspect ratio crowding.
   - If anything looks wrong, edit `<ui.json>`, re-render, and re-inspect until
     clean (aim for 1–3 fast iterations).
4. **Ship to Roblox Studio**:
   - Insert `<out.luau>` via Rojo or Roblox Studio MCP, then run a playtest if
     connected.

---

## Workflow 2: Roblox 3D Stud/Low-Poly Model Loop (Blender 4-View)

Use this whenever generating pets, creatures, props, turrets, or map pieces
for Roblox Studio.

1. **Write a procedural Blender `bpy` script** (e.g. `my_pet.py`).
   - The runner injects a helper module `rvl_blender`:
     - `rvl.make_stud_material(name, (r, g, b), stud_scale=5.0)` — procedural
       Roblox stud plastic shader
     - `rvl.make_neon_material(name, (r, g, b), strength=4.5)` — Roblox Neon
       emission shader
     - `rvl.assign_material(obj, mat)`
     - `rvl.add_bevel(obj, width=0.03, segments=1)`
   - Keep geometry clean, blocky/low-poly, and **under 10,000 triangles**
     (Roblox MeshPart hard limit).
   - Reference example: `/Users/lee/.gemini/antigravity/scratch/roblox-visual-loop/examples/star_creature.py`
2. **Render 4-view turntable PNG + export `.glb` / `.fbx`**:
   ```bash
   /Users/lee/.gemini/antigravity/scratch/roblox-visual-loop/scripts/rvl 3d \
     --script <my_pet.py> --out-dir <out_dir> --name <asset_name> --export glb
   ```
   To inspect an already-generated `.glb`, `.fbx`, or `.blend` file:
   ```bash
   /Users/lee/.gemini/antigravity/scratch/roblox-visual-loop/scripts/rvl 3d \
     --input <asset.glb> --out-dir <out_dir> --name <asset_name> --export none
   ```
3. **Visually inspect `<out_dir>/<asset_name>_4view.png` with `read_file`** and
   check `<out_dir>/<asset_name>_report.json`:
   - Verify silhouette from all 4 angles (Front, Front-Right 3/4, Back-Left 3/4,
     Front-Left 3/4).
   - Check proportions, detached floating parts, face/eye readability, and
     `roblox_tri_limit_ok: true`.
   - Iterate on the `bpy` script and re-render until satisfied.
4. **Import `<out_dir>/<asset_name>.glb`** into Roblox Studio (Asset Manager /
   Import 3D).

---

## Workflow 3: Roblox Studio Code + Playtest Loop (MCP / Rojo)

When Roblox Studio is open with an MCP plugin (`MCPPlugin.rbxmx`) or Rojo:
- Read the Explorer tree and existing scripts before editing.
- Keep server authority for economy, combat, and rewards (never trust client
  RemoteEvent payloads).
- Prefer `task.wait` / `task.spawn`, `pcall` around DataStore calls, and clean
  client/server separation (`ReplicatedStorage`, `ServerScriptService`,
  `StarterPlayerScripts`).
