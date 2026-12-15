---
name: roblox-visual-loop
description: >-
  Open-source visual feedback loop for Roblox Studio development (closed-loop
  workflow using your own LLM + MCP). Use when designing or iterating on Roblox
  ScreenGui UIs (renders PNG previews + Luau via Pinevex Renderer) or generating
  low-poly / stud-style 3D Roblox models in Blender (renders 2x2 4-view turntable
  PNGs + exports .glb/.fbx for Roblox Studio).
---

# Roblox Visual-Loop Skill (`rvl`)

This skill gives AI coding agents "eyes" before shipping assets to Roblox
Studio, reproducing the closed-loop workflow (**Generate → Render Preview →
Visual Inspect → Self-Fix → Export**) locally with zero third-party action caps.

Ensure `rvl` is installed via `./install.sh` (links `rvl` to `~/.local/bin/rvl`).
If `rvl` is not on `PATH`, invoke `~/.local/bin/rvl` directly.

---

## Workflow 1: Roblox UI Visual Loop (Pinevex Renderer)

Use this whenever creating or revising a Roblox `ScreenGui`, shop modal, HUD,
or inventory layout.

1. **Draft the UI tree as Pinevex JSON** (supports `Frame`, `TextLabel`,
   `TextButton`, `ImageLabel`, `ScrollingFrame`, `UICorner` via `corner`,
   `UIStroke` via `strokes`, `UIGradient` via `gradient`, `textScaled`,
   `FredokaOne` / `Montserrat` fonts, etc.).
   - Tip: When applying a `gradient` to a button, place the button text inside a
     child `TextLabel` so the gradient does not tint the text color.
2. **Render PNG preview + Luau script**:
   ```bash
   rvl ui <ui.json> -o <preview.png> --luau <out.luau> --size 1280x720
   ```
3. **Visually inspect `<preview.png>`** using your image reading tool:
   - Check for clipped or overflowing text, overlapping frames, dark gradient
     multiplication, off-center anchor points, or mobile aspect crowding.
   - Iterate on `<ui.json>` and re-render until clean (usually 1–3 passes).
4. **Ship to Roblox Studio**:
   - Insert `<out.luau>` via Rojo or Roblox Studio MCP, then playtest.

---

## Workflow 2: Roblox 3D Stud/Low-Poly Model Loop (Blender 4-View)

Use this whenever generating characters, pets, props, turrets, or map pieces
for Roblox Studio.

1. **Optional (Recommended for organic characters/creatures):** Generate or
   collect a Front/Side/Back 3-view turnaround reference first, then match its
   silhouette using `bmesh` lofted tubes and curved ribbons instead of raw cubes.
2. **Write a procedural Blender `bpy` script** (e.g. `my_asset.py`).
   - The runner injects a helper module `rvl_blender`:
     - `rvl.make_stud_material(name, (r, g, b), stud_scale=5.0)` — procedural
       Roblox stud plastic shader
     - `rvl.make_neon_material(name, (r, g, b), strength=4.5)` — Roblox Neon
       emission shader
     - `rvl.assign_material(obj, mat)`
     - `rvl.add_bevel(obj, width=0.03, segments=1)`
   - Keep geometry clean, low-poly, and **under 10,000 triangles** (Roblox
     MeshPart hard limit).
3. **Render 2×2 4-view turntable PNG + export `.glb` / `.fbx`**:
   ```bash
   rvl 3d --script <my_asset.py> --out-dir <out_dir> --name <asset_name> --export glb
   ```
   To inspect an existing `.glb`, `.fbx`, `.obj`, or `.blend` file:
   ```bash
   rvl 3d --input <asset.glb> --out-dir <out_dir> --name <asset_name> --export none
   ```
4. **Visually inspect `<out_dir>/<asset_name>_4view.png`** and check
   `<out_dir>/<asset_name>_report.json`:
   - Verify silhouette from all 4 angles (Front, Front-Right 3/4, Back-Left 3/4,
     Front-Left 3/4).
   - Check proportions, occluded eyes/details, floating parts, and
     `roblox_tri_limit_ok: true`.
   - Iterate on the `bpy` script and re-render until satisfied.
5. **Import `<out_dir>/<asset_name>.glb`** into Roblox Studio (Asset Manager /
   Import 3D).

---

## Workflow 3: Roblox Studio Code + Playtest Loop (MCP / Rojo)

When Roblox Studio is open with an MCP plugin or Rojo:
- Read the Explorer tree and existing scripts before editing.
- Keep server authority for economy, combat, and rewards (never trust client
  `RemoteEvent` payloads).
- Prefer `task.wait` / `task.spawn`, `pcall` around DataStore calls, and clean
  client/server separation (`ReplicatedStorage`, `ServerScriptService`,
  `StarterPlayerScripts`).
