"""Headless Blender 4-View Turntable & Roblox Export Runner.

Run via Blender CLI:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python blender_4view.py -- \
        --script model.py --out-dir ./out --name my_pet --export glb

What it does:
1. Clears the scene and exposes `rvl_blender` helpers (procedural Roblox Stud
   material, Neon material, clean bevel/low-poly utilities) to the model script.
2. Executes the user's `--script` (or imports `--input` .blend/.glb/.fbx/.obj).
3. Computes scene bounding box & triangle count (with Roblox 10k-tri warning).
4. Renders a 4-angle turntable (Front, Front-Right 3/4, Back-Left 3/4, Front-Left 3/4)
   and stitches them into a single 2x2 preview PNG for multimodal AI inspection.
5. Exports Roblox Studio-ready `.glb` or `.fbx` asset.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import tempfile
import types
from pathlib import Path

import bpy
from mathutils import Vector


# ---------------------------------------------------------------------------
# Procedural Roblox Stud & Neon Material Helpers (exposed as `rvl_blender`)
# ---------------------------------------------------------------------------

def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_stud_material(
    name: str,
    color: tuple[float, float, float],
    roughness: float = 0.45,
    stud_scale: float = 4.0,
    stud_strength: float = 0.25,
) -> bpy.types.Material:
    """Create a procedural Roblox-style stud/block plastic material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (stud_scale, stud_scale, stud_scale)

    # Brick/grid pattern for classic Roblox stud look
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.08
    brick.inputs["Mortar Smooth"].default_value = 0.1
    brick.inputs["Brick Width"].default_value = 0.5
    brick.inputs["Row Height"].default_value = 0.5
    brick.inputs["Color1"].default_value = (*color, 1.0)
    brick.inputs["Color2"].default_value = (
        max(0.0, color[0] * 0.92),
        max(0.0, color[1] * 0.92),
        max(0.0, color[2] * 0.92),
        1.0,
    )
    brick.inputs["Mortar"].default_value = (
        max(0.0, color[0] * 0.72),
        max(0.0, color[1] * 0.72),
        max(0.0, color[2] * 0.72),
        1.0,
    )

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = stud_strength
    bump.inputs["Distance"].default_value = 0.04

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_neon_material(
    name: str,
    color: tuple[float, float, float],
    strength: float = 4.5,
) -> bpy.types.Material:
    """Create a glowing Roblox Neon-style emission material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    else:
        bsdf.inputs["Emission"].default_value = (*color, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj: bpy.types.Object, width: float = 0.04, segments: int = 1) -> None:
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments


def register_helper_module() -> None:
    mod = types.ModuleType("rvl_blender")
    mod.clear_scene = clear_scene
    mod.make_stud_material = make_stud_material
    mod.make_neon_material = make_neon_material
    mod.assign_material = assign_material
    mod.add_bevel = add_bevel
    sys.modules["rvl_blender"] = mod


# ---------------------------------------------------------------------------
# Scene Analysis, Turntable Camera, Lighting, and Rendering
# ---------------------------------------------------------------------------

def get_mesh_objects() -> list[bpy.types.Object]:
    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]


def compute_bounds_and_tris(objs: list[bpy.types.Object]) -> tuple[Vector, Vector, int]:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    min_v = Vector((float("inf"), float("inf"), float("inf")))
    max_v = Vector((float("-inf"), float("-inf"), float("-inf")))
    total_tris = 0

    for obj in objs:
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        mesh.calc_loop_triangles()
        total_tris += len(mesh.loop_triangles)
        for v in mesh.vertices:
            world_co = obj.matrix_world @ v.co
            min_v.x = min(min_v.x, world_co.x)
            min_v.y = min(min_v.y, world_co.y)
            min_v.z = min(min_v.z, world_co.z)
            max_v.x = max(max_v.x, world_co.x)
            max_v.y = max(max_v.y, world_co.y)
            max_v.z = max(max_v.z, world_co.z)
        eval_obj.to_mesh_clear()

    return min_v, max_v, total_tris


def setup_render_engine(tile_res: int) -> str:
    scene = bpy.context.scene
    chosen = None
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = engine
            chosen = engine
            break
        except Exception:
            continue

    scene.render.resolution_x = tile_res
    scene.render.resolution_y = tile_res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    if chosen == "CYCLES":
        scene.cycles.samples = 24
        scene.cycles.use_denoising = True
    elif chosen in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 16

    # Clean dark studio background matching Ropilot 4-view previews
    world = bpy.data.worlds.new("RVLWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.045, 0.048, 0.055, 1.0)
        bg.inputs[1].default_value = 1.0

    scene.view_settings.view_transform = "Standard"
    return chosen or "UNKNOWN"


def setup_studio_lighting(center: Vector, radius: float) -> None:
    d = max(radius * 2.6, 4.0)
    lights = [
        ("KeyLight", "AREA", (d * 0.9, -d * 1.1, d * 1.0), 340.0 * (d / 5.0) ** 2, (1.0, 0.98, 0.95)),
        ("FillLight", "AREA", (-d * 1.1, -d * 0.8, d * 0.55), 170.0 * (d / 5.0) ** 2, (0.86, 0.93, 1.0)),
        ("RimLight", "AREA", (0.0, d * 1.15, d * 0.95), 240.0 * (d / 5.0) ** 2, (0.95, 0.96, 1.0)),
    ]
    for name, ltype, offset, energy, color in lights:
        ldata = bpy.data.lights.new(name=name, type=ltype)
        ldata.energy = energy
        ldata.color = color
        if ltype == "AREA":
            ldata.size = radius * 1.6
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        bpy.context.scene.collection.objects.link(lobj)
        lobj.location = center + Vector(offset)
        direction = center - lobj.location
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def point_camera(cam_obj: bpy.types.Object, target: Vector, yaw_deg: float, pitch_deg: float, dist: float) -> None:
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    x = target.x + dist * math.cos(pitch) * math.sin(yaw)
    y = target.y - dist * math.cos(pitch) * math.cos(yaw)
    z = target.z + dist * math.sin(pitch)
    cam_obj.location = Vector((x, y, z))
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def stitch_2x2_png(tile_paths: list[Path], out_path: Path, tile_res: int) -> None:
    """Stitch 4 equal-sized PNG tiles into a 2x2 grid using Blender's built-in Image API."""
    grid_size = tile_res * 2
    grid_img = bpy.data.images.new("RVL4ViewGrid", width=grid_size, height=grid_size, alpha=True)
    # Blender pixel buffer is bottom-to-top: [bottom-left, bottom-right, top-left, top-right]
    # tile_paths order: [0: top-left (front), 1: top-right (3/4 right), 2: bottom-left (back), 3: bottom-right (3/4 left)]
    placements = [
        (0, tile_res, tile_paths[0]),        # top-left
        (tile_res, tile_res, tile_paths[1]), # top-right
        (0, 0, tile_paths[2]),               # bottom-left
        (tile_res, 0, tile_paths[3]),        # bottom-right
    ]

    buf = [0.0] * (grid_size * grid_size * 4)
    for ox, oy, tpath in placements:
        timg = bpy.data.images.load(str(tpath))
        tpix = list(timg.pixels)
        for row in range(tile_res):
            src_start = row * tile_res * 4
            dst_start = ((oy + row) * grid_size + ox) * 4
            buf[dst_start : dst_start + tile_res * 4] = tpix[src_start : src_start + tile_res * 4]
        bpy.data.images.remove(timg)

    grid_img.pixels.foreach_set(buf)
    grid_img.filepath_raw = str(out_path)
    grid_img.file_format = "PNG"
    grid_img.save()
    bpy.data.images.remove(grid_img)


def export_asset(out_dir: Path, name: str, fmt: str) -> Path | None:
    if fmt == "none":
        return None
    if fmt == "glb":
        out_path = out_dir / f"{name}.glb"
        bpy.ops.export_scene.gltf(filepath=str(out_path), export_format="GLB", use_selection=False)
        return out_path
    if fmt == "fbx":
        out_path = out_dir / f"{name}.fbx"
        bpy.ops.export_scene.fbx(filepath=str(out_path), use_selection=False, path_mode="COPY", embed_textures=True)
        return out_path
    raise ValueError(f"Unsupported export format: {fmt}")


def run_model_script(script_path: Path) -> None:
    spec = importlib.util.spec_from_file_location("rvl_user_model", str(script_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load script: {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)


def import_existing_file(input_path: Path) -> None:
    ext = input_path.suffix.lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(input_path))
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(input_path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(input_path))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=str(input_path))
    else:
        raise ValueError(f"Unsupported input file: {input_path}")


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Blender headless 4-view renderer for Roblox assets.")
    parser.add_argument("--script", type=Path, default=None, help="Python bpy model builder script")
    parser.add_argument("--input", type=Path, default=None, help="Existing .blend/.glb/.fbx/.obj file")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    parser.add_argument("--name", default="asset", help="Output base name")
    parser.add_argument("--tile-res", type=int, default=448, help="Resolution per tile (2x2 grid = 2*tile_res)")
    parser.add_argument("--export", choices=("glb", "fbx", "none"), default="glb", help="Export format for Roblox Studio")
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args()
    if not args.script and not args.input:
        print("Error: specify --script or --input", file=sys.stderr)
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    clear_scene()
    register_helper_module()

    if args.input:
        import_existing_file(args.input)
    if args.script:
        run_model_script(args.script)

    mesh_objs = get_mesh_objects()
    if not mesh_objs:
        print("Error: no mesh objects found in scene.", file=sys.stderr)
        return 1

    min_v, max_v, total_tris = compute_bounds_and_tris(mesh_objs)
    center = (min_v + max_v) * 0.5
    size = max_v - min_v
    radius = max(size.length * 0.5, 0.5)

    # Export clean mesh before adding lights/camera
    exported = export_asset(args.out_dir, args.name, args.export)

    engine = setup_render_engine(args.tile_res)
    setup_studio_lighting(center, radius)

    cam_data = bpy.data.cameras.new("RVLCamera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("RVLCamera", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    dist = radius * 3.1
    # 4 views: Front, Front-Right 3/4, Back-Left 3/4, Front-Left 3/4
    angles = [
        ("front", 0.0, 12.0),
        ("front_right", 38.0, 22.0),
        ("back_left", -142.0, 22.0),
        ("front_left", -38.0, 18.0),
    ]

    with tempfile.TemporaryDirectory(prefix="rvl_4view_") as tmpdir:
        tile_paths: list[Path] = []
        for label, yaw, pitch in angles:
            point_camera(cam_obj, center, yaw, pitch, dist)
            tpath = Path(tmpdir) / f"{label}.png"
            bpy.context.scene.render.filepath = str(tpath)
            bpy.ops.render.render(write_still=True)
            tile_paths.append(tpath)

        grid_png = args.out_dir / f"{args.name}_4view.png"
        stitch_2x2_png(tile_paths, grid_png, args.tile_res)

    # 1 Roblox stud ≈ 0.28 meters (when imported at default Blender meter scale)
    report = {
        "name": args.name,
        "engine": engine,
        "mesh_count": len(mesh_objs),
        "triangles": total_tris,
        "roblox_tri_limit_ok": total_tris <= 10000,
        "dimensions_m": [round(size.x, 3), round(size.y, 3), round(size.z, 3)],
        "dimensions_studs_approx": [round(size.x / 0.28, 2), round(size.y / 0.28, 2), round(size.z / 0.28, 2)],
        "preview_png": str(grid_png),
        "exported_asset": str(exported) if exported else None,
    }
    report_path = args.out_dir / f"{args.name}_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("[rvl-3d] Report:", json.dumps(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
