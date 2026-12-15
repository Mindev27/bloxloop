"""Roblox Stud-Style Ronin Samurai wearing a Straw Hat (Kasa) — Blender bpy.

Features:
- Wide angular 12-sided bamboo/straw kasa hat with dark shadow rim & glowing eyes
- Layered samurai shoulder armor (sode), dark navy stud haori, crimson obi sash
- Katana held in right hand with glowing cyan edge + gold tsuba + scabbard on left hip
- Flowing crimson scarf at the back for strong 4-view silhouette
"""

import math
import bpy
import bmesh
import rvl_blender as rvl

# Materials (Procedural Roblox Stud + Neon Accent)
mat_straw = rvl.make_stud_material("StrawHat", (0.82, 0.66, 0.34), roughness=0.58, stud_scale=6.0)
mat_straw_rim = rvl.make_stud_material("StrawRim", (0.56, 0.40, 0.18), roughness=0.62, stud_scale=6.0)
mat_navy = rvl.make_stud_material("HaoriNavy", (0.12, 0.16, 0.28), roughness=0.48, stud_scale=5.0)
mat_armor = rvl.make_stud_material("ArmorCharcoal", (0.18, 0.20, 0.26), roughness=0.38, stud_scale=5.0)
mat_crimson = rvl.make_stud_material("CrimsonSash", (0.78, 0.14, 0.18), roughness=0.45, stud_scale=5.5)
mat_gold = rvl.make_stud_material("GoldTrim", (0.94, 0.74, 0.22), roughness=0.32, stud_scale=6.0)
mat_skin_shadow = rvl.make_stud_material("FaceShadow", (0.06, 0.06, 0.09), roughness=0.70, stud_scale=6.0)
mat_white = rvl.make_stud_material("WrapWhite", (0.86, 0.87, 0.90), roughness=0.50, stud_scale=6.0)
mat_eye = rvl.make_neon_material("EyeGlow", (0.25, 0.95, 1.0), strength=5.5)
mat_blade = rvl.make_neon_material("KatanaEdge", (0.45, 0.92, 1.0), strength=4.2)


def add_box(name, loc, scale, mat, rot=(0.0, 0.0, 0.0), bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    rvl.assign_material(obj, mat)
    if bevel > 0:
        rvl.add_bevel(obj, width=bevel, segments=1)
    return obj


def build_kasa_hat():
    """Wide angular 12-sided Ronin straw hat (Kasa) with layered brim."""
    bm = bmesh.new()
    sides = 12
    # 3 concentric rings + top apex for classic conical bamboo hat silhouette
    r_outer, z_outer = 1.06, 2.60
    r_mid, z_mid = 0.58, 2.94
    r_inner, z_inner = 0.22, 3.14
    z_top = 3.20

    ring_out_top = [bm.verts.new((r_outer * math.cos(i * 2 * math.pi / sides), r_outer * math.sin(i * 2 * math.pi / sides), z_outer)) for i in range(sides)]
    ring_out_bot = [bm.verts.new((r_outer * math.cos(i * 2 * math.pi / sides), r_outer * math.sin(i * 2 * math.pi / sides), z_outer - 0.07)) for i in range(sides)]
    ring_mid = [bm.verts.new((r_mid * math.cos(i * 2 * math.pi / sides), r_mid * math.sin(i * 2 * math.pi / sides), z_mid)) for i in range(sides)]
    ring_in = [bm.verts.new((r_inner * math.cos(i * 2 * math.pi / sides), r_inner * math.sin(i * 2 * math.pi / sides), z_inner)) for i in range(sides)]
    apex = bm.verts.new((0.0, 0.0, z_top))
    under_center = bm.verts.new((0.0, 0.0, 2.74))

    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((ring_out_top[i], ring_out_top[j], ring_mid[j], ring_mid[i]))
        bm.faces.new((ring_mid[i], ring_mid[j], ring_in[j], ring_in[i]))
        bm.faces.new((ring_in[i], ring_in[j], apex))
        # Rim thickness & underside
        bm.faces.new((ring_out_bot[i], ring_out_bot[j], ring_out_top[j], ring_out_top[i]))
        bm.faces.new((ring_out_bot[j], ring_out_bot[i], under_center))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("KasaHat")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = False

    obj = bpy.data.objects.new("KasaHat", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = (math.radians(-4), 0.0, 0.0)  # Slight upward front tilt so glowing eyes peek out!
    rvl.assign_material(obj, mat_straw)

    # Gold crown cap & crimson hat band
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.25, depth=0.10, location=(0.0, 0.03, 3.16), rotation=(math.radians(-4), 0.0, 0.0))
    cap = bpy.context.active_object
    cap.name = "KasaCrown"
    rvl.assign_material(cap, mat_straw_rim)


build_kasa_hat()

# 1. Head under shadow of Kasa + glowing eyes + crimson face mask/scarf
add_box("Head", (0.0, 0.0, 2.34), (0.64, 0.64, 0.62), mat_skin_shadow, bevel=0.04)
add_box("EyeL", (-0.16, -0.34, 2.36), (0.18, 0.07, 0.09), mat_eye, rot=(0.0, math.radians(-14), 0.0), bevel=0.0)
add_box("EyeR", (0.16, -0.34, 2.36), (0.18, 0.07, 0.09), mat_eye, rot=(0.0, math.radians(14), 0.0), bevel=0.0)
add_box("NeckScarf", (0.0, -0.02, 2.02), (0.76, 0.72, 0.22), mat_crimson, bevel=0.03)

# Flowing crimson scarf tails at back
add_box("ScarfTail1", (-0.14, 0.50, 1.88), (0.24, 0.56, 0.09), mat_crimson, rot=(math.radians(-32), 0.0, math.radians(-12)), bevel=0.015)
add_box("ScarfTail2", (0.16, 0.62, 1.72), (0.20, 0.68, 0.08), mat_crimson, rot=(math.radians(-42), 0.0, math.radians(16)), bevel=0.015)

# 2. Torso, Chest Armor Plates (Do), and Crimson Obi Sash
add_box("Torso", (0.0, 0.0, 1.48), (0.94, 0.58, 0.92), mat_navy, bevel=0.03)
# Layered front chest plates
add_box("ChestPlateTop", (0.0, -0.30, 1.72), (0.86, 0.14, 0.26), mat_armor, bevel=0.02)
add_box("ChestPlateMid", (0.0, -0.31, 1.44), (0.84, 0.14, 0.26), mat_armor, bevel=0.02)
add_box("ChestCrest", (0.0, -0.38, 1.72), (0.20, 0.06, 0.20), mat_gold, rot=(0.0, math.radians(45), 0.0), bevel=0.01)

# Back armor plate
add_box("BackPlate", (0.0, 0.30, 1.56), (0.84, 0.14, 0.66), mat_armor, bevel=0.02)

# Crimson Obi Sash + Gold Knot
add_box("ObiSash", (0.0, 0.0, 1.06), (1.02, 0.66, 0.22), mat_crimson, bevel=0.025)
add_box("ObiBuckle", (0.0, -0.35, 1.06), (0.26, 0.10, 0.16), mat_gold, bevel=0.015)

# Kusazuri (armored skirt flaps around waist)
add_box("SkirtFront", (0.0, -0.33, 0.76), (0.76, 0.12, 0.42), mat_armor, rot=(math.radians(-10), 0.0, 0.0), bevel=0.02)
add_box("SkirtBack", (0.0, 0.33, 0.76), (0.78, 0.12, 0.42), mat_armor, rot=(math.radians(10), 0.0, 0.0), bevel=0.02)
for s in (-1, 1):
    add_box(f"SkirtSide_{s}", (s * 0.52, 0.0, 0.76), (0.12, 0.56, 0.42), mat_armor, rot=(0.0, s * math.radians(12), 0.0), bevel=0.02)

# 3. Layered Samurai Shoulder Pauldrons (Sode) & Arms
for s in (-1, 1):
    side = "L" if s < 0 else "R"
    # 2-tier overlapping sode armor plates
    add_box(f"SodeTop_{side}", (s * 0.68, 0.0, 1.84), (0.42, 0.66, 0.18), mat_armor, rot=(0.0, s * math.radians(-22), 0.0), bevel=0.02)
    add_box(f"SodeTrim_{side}", (s * 0.72, 0.0, 1.92), (0.36, 0.62, 0.06), mat_gold, rot=(0.0, s * math.radians(-22), 0.0), bevel=0.01)
    add_box(f"SodeLow_{side}", (s * 0.76, 0.0, 1.62), (0.36, 0.60, 0.20), mat_crimson, rot=(0.0, s * math.radians(-16), 0.0), bevel=0.02)

# Left arm (resting near scabbard)
add_box("ArmL_Up", (-0.66, -0.02, 1.42), (0.32, 0.34, 0.48), mat_navy, rot=(math.radians(10), 0.0, math.radians(-8)), bevel=0.025)
add_box("ArmL_Fore", (-0.68, -0.18, 1.06), (0.28, 0.30, 0.42), mat_white, rot=(math.radians(32), 0.0, 0.0), bevel=0.02)
add_box("HandL", (-0.66, -0.32, 0.90), (0.24, 0.24, 0.22), mat_skin_shadow, bevel=0.02)

# Right arm (extended forward holding Katana)
add_box("ArmR_Up", (0.66, -0.08, 1.46), (0.32, 0.34, 0.48), mat_navy, rot=(math.radians(35), 0.0, math.radians(10)), bevel=0.025)
add_box("ArmR_Fore", (0.72, -0.38, 1.24), (0.28, 0.30, 0.44), mat_white, rot=(math.radians(68), 0.0, 0.0), bevel=0.02)
add_box("HandR", (0.74, -0.60, 1.16), (0.24, 0.26, 0.22), mat_skin_shadow, bevel=0.02)

# 4. Katana (held firmly in right hand, wide heroic glowing blade)
kat_rot = (math.radians(42), math.radians(-8), math.radians(-4))
add_box("KatanaHilt", (0.74, -0.58, 1.14), (0.09, 0.11, 0.50), mat_crimson, rot=kat_rot, bevel=0.01)
add_box("KatanaTsuba", (0.78, -0.74, 1.32), (0.26, 0.26, 0.06), mat_gold, rot=kat_rot, bevel=0.01)
add_box("KatanaSpine", (0.86, -1.24, 1.88), (0.07, 0.15, 1.52), mat_armor, rot=kat_rot, bevel=0.008)
add_box("KatanaEdge", (0.86, -1.31, 1.93), (0.05, 0.11, 1.50), mat_blade, rot=kat_rot, bevel=0.0)

# Scabbard (Saya) on left hip
saya_rot = (math.radians(74), math.radians(12), math.radians(8))
add_box("Scabbard", (-0.64, 0.14, 0.96), (0.10, 0.12, 1.42), mat_armor, rot=saya_rot, bevel=0.015)
add_box("ScabbardTip", (-0.72, 0.80, 0.78), (0.12, 0.14, 0.14), mat_gold, rot=saya_rot, bevel=0.01)

# 5. Hakama Pants & Armored Boots
for s in (-1, 1):
    side = "L" if s < 0 else "R"
    add_box(f"Leg_{side}", (s * 0.26, 0.0, 0.56), (0.40, 0.48, 0.58), mat_navy, bevel=0.025)
    add_box(f"ShinGuard_{side}", (s * 0.26, -0.18, 0.36), (0.34, 0.14, 0.38), mat_white, bevel=0.02)
    add_box(f"Boot_{side}", (s * 0.26, -0.08, 0.12), (0.40, 0.58, 0.24), mat_armor, bevel=0.025)
