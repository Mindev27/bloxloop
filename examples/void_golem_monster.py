"""Roblox Stud-Style Boss Monster: Void Crystal Golem (Blender bpy).

Designed from scratch in the popular Roblox stud/low-poly creature style:
- Chunky armored silhouette with procedural stud texture (rvl_blender)
- Glowing magenta/cyan crystal spikes, chest energy core, fierce neon eyes
- Layered shoulder pauldrons, oversized fists, stubby armored legs, crystal tail
"""

import math
import bpy
import bmesh
import rvl_blender as rvl

# Materials (Dark Void Armor + Slate Steel + Neon Magenta/Cyan Crystals)
mat_body = rvl.make_stud_material("VoidBody", (0.14, 0.13, 0.22), roughness=0.45, stud_scale=4.5)
mat_armor = rvl.make_stud_material("ArmorSlate", (0.28, 0.34, 0.48), roughness=0.40, stud_scale=5.0)
mat_trim = rvl.make_stud_material("ArmorWhite", (0.82, 0.86, 0.94), roughness=0.38, stud_scale=5.0)
mat_dark = rvl.make_stud_material("JointDark", (0.07, 0.08, 0.13), roughness=0.55, stud_scale=6.0)
mat_magenta = rvl.make_neon_material("CrystalMagenta", (0.95, 0.20, 0.88), strength=5.0)
mat_cyan = rvl.make_neon_material("CrystalCyan", (0.20, 0.92, 1.0), strength=5.2)


def add_box(name, loc, scale, mat, rot=(0.0, 0.0, 0.0), bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    rvl.assign_material(obj, mat)
    if bevel > 0:
        rvl.add_bevel(obj, width=bevel, segments=1)
    return obj


def add_crystal(name, loc, radius, height, mat, rot=(0.0, 0.0, 0.0)):
    """Faceted 6-sided crystal spike with tapered tip."""
    bm = bmesh.new()
    base = [bm.verts.new((radius * 0.75 * math.cos(i * math.pi / 3), radius * 0.75 * math.sin(i * math.pi / 3), 0.0)) for i in range(6)]
    mid = [bm.verts.new((radius * math.cos(i * math.pi / 3), radius * math.sin(i * math.pi / 3), height * 0.55)) for i in range(6)]
    tip = bm.verts.new((0.0, 0.0, height))
    bot = bm.verts.new((0.0, 0.0, -height * 0.12))

    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((base[i], base[j], mid[j], mid[i]))
        bm.faces.new((mid[i], mid[j], tip))
        bm.faces.new((base[j], base[i], bot))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    rvl.assign_material(obj, mat)
    return obj


# 1. Chunky Torso & Waist
add_box("TorsoCore", (0.0, 0.0, 1.55), (1.45, 0.98, 1.18), mat_body, bevel=0.05)
add_box("ChestPlate", (0.0, -0.42, 1.62), (1.16, 0.34, 0.86), mat_armor, bevel=0.04)
add_box("Waist", (0.0, 0.0, 0.88), (0.98, 0.74, 0.38), mat_dark, bevel=0.03)
add_box("BeltTrim", (0.0, -0.34, 0.90), (1.06, 0.16, 0.20), mat_trim, bevel=0.02)

# Glowing Chest Diamond Core
add_box("CoreFrame", (0.0, -0.58, 1.65), (0.44, 0.14, 0.44), mat_trim, rot=(0.0, math.radians(45), 0.0), bevel=0.02)
add_box("CoreGem", (0.0, -0.63, 1.65), (0.28, 0.14, 0.28), mat_magenta, rot=(0.0, math.radians(45), 0.0), bevel=0.01)

# 2. Head, Jaw, Fierce Eyes & Crown Horns
add_box("HeadMain", (0.0, -0.18, 2.38), (0.86, 0.84, 0.68), mat_body, bevel=0.04)
add_box("HeadBrow", (0.0, -0.52, 2.54), (0.92, 0.28, 0.20), mat_armor, rot=(math.radians(10), 0.0, 0.0), bevel=0.02)
add_box("LowerJaw", (0.0, -0.44, 2.12), (0.68, 0.44, 0.22), mat_trim, bevel=0.02)

# Fierce angled glowing cyan eyes
add_box("EyeL", (-0.21, -0.60, 2.38), (0.22, 0.08, 0.11), mat_cyan, rot=(0.0, math.radians(-14), 0.0), bevel=0.0)
add_box("EyeR", (0.21, -0.60, 2.38), (0.22, 0.08, 0.11), mat_cyan, rot=(0.0, math.radians(14), 0.0), bevel=0.0)

# Swept horns + forehead crystal
add_crystal("HornL", (-0.42, -0.10, 2.66), 0.14, 0.72, mat_magenta, rot=(math.radians(-22), math.radians(-38), 0.0))
add_crystal("HornR", (0.42, -0.10, 2.66), 0.14, 0.72, mat_magenta, rot=(math.radians(-22), math.radians(38), 0.0))
add_crystal("CrownGem", (0.0, -0.35, 2.68), 0.12, 0.42, mat_cyan, rot=(math.radians(18), 0.0, 0.0))

# 3. Massive Armored Shoulders & Golem Arms / Fists
for s in (-1, 1):
    side = "L" if s < 0 else "R"
    # Layered shoulder pauldron
    add_box(f"Pauldron_{side}", (s * 1.05, 0.0, 1.98), (0.76, 0.96, 0.66), mat_armor, rot=(0.0, s * math.radians(-14), 0.0), bevel=0.04)
    add_box(f"PauldronTrim_{side}", (s * 1.12, 0.0, 2.26), (0.62, 0.82, 0.16), mat_trim, rot=(0.0, s * math.radians(-14), 0.0), bevel=0.02)
    add_crystal(f"ShoulderSpike_{side}", (s * 1.16, 0.05, 2.28), 0.15, 0.62, mat_cyan, rot=(math.radians(-10), s * math.radians(28), 0.0))

    # Upper arm & massive blocky forearm/fist
    add_box(f"UpperArm_{side}", (s * 1.14, 0.0, 1.42), (0.44, 0.46, 0.56), mat_dark, bevel=0.03)
    add_box(f"Forearm_{side}", (s * 1.24, -0.14, 0.84), (0.64, 0.70, 0.74), mat_body, rot=(math.radians(10), 0.0, 0.0), bevel=0.04)
    add_box(f"GauntletPlate_{side}", (s * 1.38, -0.18, 0.88), (0.42, 0.58, 0.56), mat_armor, rot=(math.radians(10), 0.0, 0.0), bevel=0.03)
    # Glowing knuckles
    add_box(f"KnuckleGlow_{side}", (s * 1.24, -0.49, 0.68), (0.46, 0.10, 0.18), mat_magenta, bevel=0.01)

# 4. Sturdy Legs & Boots
for s in (-1, 1):
    side = "L" if s < 0 else "R"
    add_box(f"Leg_{side}", (s * 0.44, 0.02, 0.46), (0.50, 0.56, 0.56), mat_body, bevel=0.03)
    add_box(f"Boot_{side}", (s * 0.44, -0.06, 0.16), (0.56, 0.74, 0.32), mat_armor, bevel=0.03)
    add_box(f"ToeGlow_{side}", (s * 0.44, -0.42, 0.12), (0.36, 0.08, 0.14), mat_cyan, bevel=0.01)

# 5. Back Crystal Cluster (makes back 3/4 view look awesome!)
add_box("BackPack", (0.0, 0.54, 1.66), (0.98, 0.34, 0.88), mat_armor, bevel=0.04)
add_crystal("BackSpikeCenter", (0.0, 0.68, 2.04), 0.22, 0.92, mat_magenta, rot=(math.radians(-32), 0.0, 0.0))
add_crystal("BackSpikeL", (-0.36, 0.64, 1.88), 0.16, 0.68, mat_cyan, rot=(math.radians(-38), math.radians(-26), 0.0))
add_crystal("BackSpikeR", (0.36, 0.64, 1.88), 0.16, 0.68, mat_cyan, rot=(math.radians(-38), math.radians(26), 0.0))
