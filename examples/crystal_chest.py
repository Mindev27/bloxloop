"""High-Craft Roblox Fantasy Prop: Mythic Crystal Treasure Chest.

Showcases crisp hard-surface low-poly modeling with procedural stud wood,
gold metal trim, floating glowing crystal cluster, and overflowing gems.
"""

import math
import bpy
import bmesh
from mathutils import Vector
import rvl_blender as rvl

mat_wood = rvl.make_stud_material("ChestWood", (0.28, 0.15, 0.10), roughness=0.55, stud_scale=5.0, stud_strength=0.18)
mat_wood_dark = rvl.make_stud_material("ChestWoodDark", (0.17, 0.09, 0.06), roughness=0.60, stud_scale=5.0, stud_strength=0.16)
mat_gold = rvl.make_stud_material("ChestGold", (0.96, 0.74, 0.20), roughness=0.22, stud_scale=6.0, stud_strength=0.08)
mat_purple_velvet = rvl.make_stud_material("VelvetInner", (0.26, 0.10, 0.44), roughness=0.68, stud_scale=6.0, stud_strength=0.10)
mat_gem_cyan = rvl.make_neon_material("GemCyan", (0.08, 0.72, 0.96), strength=0.85)
mat_gem_magenta = rvl.make_neon_material("GemMagenta", (0.86, 0.14, 0.72), strength=0.85)
mat_gem_gold = rvl.make_neon_material("CoinGlow", (0.98, 0.76, 0.16), strength=0.45)


def add_box(name, loc, scale, mat, rot=(0.0, 0.0, 0.0), bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    rvl.assign_material(obj, mat)
    if bevel > 0:
        rvl.add_bevel(obj, width=bevel, segments=2)
    return obj


def add_crystal(name, loc, radius, height, mat, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    base = [bm.verts.new((radius * 0.72 * math.cos(i * math.pi / 3), radius * 0.72 * math.sin(i * math.pi / 3), 0.0)) for i in range(6)]
    mid = [bm.verts.new((radius * math.cos(i * math.pi / 3), radius * math.sin(i * math.pi / 3), height * 0.58)) for i in range(6)]
    tip = bm.verts.new((0.0, 0.0, height))
    bot = bm.verts.new((0.0, 0.0, -height * 0.15))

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


# ===========================================================================
# 1. CHEST BASE BODY + GOLD CORNER BANDS & FEET
# ===========================================================================
add_box("BasePlinth", (0.0, 0.0, 0.10), (2.28, 1.54, 0.20), mat_wood_dark, bevel=0.03)
add_box("ChestBody", (0.0, 0.0, 0.62), (2.10, 1.38, 0.90), mat_wood, bevel=0.035)
add_box("InnerBed", (0.0, 0.0, 0.98), (1.88, 1.16, 0.22), mat_purple_velvet, bevel=0.02)

# Heavy Gold Rim Frame & Vertical Straps
add_box("GoldRimTop", (0.0, 0.0, 1.04), (2.22, 1.48, 0.14), mat_gold, bevel=0.02)
add_box("GoldRimBot", (0.0, 0.0, 0.22), (2.22, 1.48, 0.12), mat_gold, bevel=0.02)
for sx in (-0.98, -0.44, 0.44, 0.98):
    add_box(f"GoldBand_{sx}", (sx, 0.0, 0.62), (0.16, 1.46, 0.88), mat_gold, bevel=0.018)

# Ornate Front Lock Plate + Glowing Cyan Keyhole Gem
add_box("LockPlate", (0.0, -0.72, 0.88), (0.46, 0.14, 0.48), mat_gold, bevel=0.025)
add_box("LockGem", (0.0, -0.79, 0.90), (0.20, 0.08, 0.20), mat_gem_cyan, rot=(0.0, math.radians(45), 0.0), bevel=0.01)

# Side Carry Handles
for s in (-1, 1):
    add_box(f"HandleMount_{s}", (s * 1.10, 0.0, 0.68), (0.12, 0.42, 0.24), mat_gold, bevel=0.015)
    add_box(f"HandleBar_{s}", (s * 1.18, 0.0, 0.56), (0.08, 0.36, 0.10), mat_gold, bevel=0.012)

# ===========================================================================
# 2. OPENED ARCHED LID (ANGLED BACK 58 DEGREES SO TREASURE SHINES!)
# ===========================================================================
lid_pivot = Vector((0.0, 0.68, 1.08))
lid_rot = (math.radians(-58), 0.0, 0.0)


def add_lid_part(name, local_offset, scale, mat, bevel=0.025):
    # Rotate local_offset around X by -58 deg
    ang = math.radians(-58)
    lx, ly, lz = local_offset
    ry = ly * math.cos(ang) - lz * math.sin(ang)
    rz = ly * math.sin(ang) + lz * math.cos(ang)
    return add_box(name, (lid_pivot.x + lx, lid_pivot.y + ry, lid_pivot.z + rz), scale, mat, rot=lid_rot, bevel=bevel)


add_lid_part("LidMain", (0.0, -0.68, 0.24), (2.12, 1.38, 0.44), mat_wood, bevel=0.04)
add_lid_part("LidCrown", (0.0, -0.68, 0.48), (1.96, 1.02, 0.22), mat_wood_dark, bevel=0.035)
add_lid_part("LidTrim", (0.0, -0.68, 0.06), (2.22, 1.48, 0.14), mat_gold, bevel=0.02)
for sx in (-0.98, -0.44, 0.44, 0.98):
    add_lid_part(f"LidStrap_{sx}", (sx, -0.68, 0.30), (0.16, 1.44, 0.56), mat_gold, bevel=0.018)

# ===========================================================================
# 3. OVERFLOWING MYTHIC CRYSTALS & GOLD COINS!
# ===========================================================================
# Center Hero Crystal Cluster rising out of the open chest
add_crystal("HeroCrystalMain", (0.0, -0.04, 1.02), 0.30, 1.18, mat_gem_cyan, rot=(math.radians(8), math.radians(-6), 0.0))
add_crystal("HeroCrystalL", (-0.42, -0.10, 1.00), 0.22, 0.86, mat_gem_magenta, rot=(math.radians(14), math.radians(24), 0.0))
add_crystal("HeroCrystalR", (0.44, -0.06, 1.00), 0.24, 0.92, mat_gem_magenta, rot=(math.radians(10), math.radians(-26), 0.0))
add_crystal("SubCrystal1", (-0.70, 0.12, 1.02), 0.16, 0.62, mat_gem_cyan, rot=(math.radians(-12), math.radians(32), 0.0))
add_crystal("SubCrystal2", (0.68, 0.14, 1.02), 0.17, 0.66, mat_gem_cyan, rot=(math.radians(-10), math.radians(-30), 0.0))
add_crystal("SubCrystal3", (0.16, -0.36, 1.00), 0.15, 0.56, mat_gem_gold, rot=(math.radians(28), math.radians(-12), 0.0))

# Glowing Gold Coin Mound & Scattered Gems
coin_locs = [
    (-0.62, -0.34, 1.08), (-0.28, -0.40, 1.10), (0.34, -0.38, 1.08),
    (0.66, -0.30, 1.08), (-0.18, 0.24, 1.10), (0.28, 0.22, 1.10),
    (-0.82, -0.16, 1.06), (0.82, -0.12, 1.06),
]
for idx, loc in enumerate(coin_locs):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8,
        radius=0.14,
        depth=0.06,
        location=loc,
        rotation=(math.radians(12 * ((idx % 3) - 1)), math.radians(16 * ((idx % 2) * 2 - 1)), 0.0),
    )
    c = bpy.context.active_object
    c.name = f"GoldCoin_{idx}"
    for p in c.data.polygons:
        p.use_smooth = False
    rvl.assign_material(c, mat_gem_gold)
