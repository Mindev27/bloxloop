"""High-Craft Roblox Stud-Style Sci-Fi Defense Turret: Twin Railgun MK-IV.

Hard-surface procedural geometry designed specifically to look production-ready
in Roblox Tower Defense games (crisp bevels, layered armor plating, recessed
neon energy vents, dual heavy barrels, octagonal armored base).
"""

import math
import bpy
import bmesh
import rvl_blender as rvl

# Crisp Sci-Fi Palette (matching top Roblox TD stud aesthetic)
mat_white = rvl.make_stud_material("ArmorWhite", (0.90, 0.92, 0.96), roughness=0.32, stud_scale=5.0, stud_strength=0.16)
mat_blue = rvl.make_stud_material("ArmorSteelBlue", (0.24, 0.38, 0.62), roughness=0.36, stud_scale=5.0, stud_strength=0.18)
mat_dark = rvl.make_stud_material("ChassisDark", (0.11, 0.13, 0.19), roughness=0.42, stud_scale=5.5, stud_strength=0.16)
mat_gunmetal = rvl.make_stud_material("Gunmetal", (0.20, 0.23, 0.30), roughness=0.28, stud_scale=6.0, stud_strength=0.10)
mat_gold = rvl.make_stud_material("GoldAccent", (0.95, 0.72, 0.18), roughness=0.26, stud_scale=6.0, stud_strength=0.10)
mat_cyan = rvl.make_neon_material("PlasmaCyan", (0.18, 0.92, 1.0), strength=5.5)
mat_orange = rvl.make_neon_material("CoreOrange", (1.0, 0.52, 0.10), strength=4.8)


def add_box(name, loc, scale, mat, rot=(0.0, 0.0, 0.0), bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    rvl.assign_material(obj, mat)
    if bevel > 0:
        rvl.add_bevel(obj, width=bevel, segments=2)
    return obj


def add_cyl(name, loc, radius, depth, verts, mat, rot=(0.0, 0.0, 0.0), bevel=0.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = False
    rvl.assign_material(obj, mat)
    if bevel > 0:
        rvl.add_bevel(obj, width=bevel, segments=1)
    return obj


# ===========================================================================
# 1. OCTAGONAL ARMORED BASE & STABILIZER FEET
# ===========================================================================
add_cyl("BaseLower", (0.0, 0.0, 0.14), 1.18, 0.28, 8, mat_dark, rot=(0.0, 0.0, math.radians(22.5)), bevel=0.03)
add_cyl("BaseUpper", (0.0, 0.0, 0.38), 0.96, 0.24, 8, mat_white, rot=(0.0, 0.0, math.radians(22.5)), bevel=0.03)
add_cyl("TurretRing", (0.0, 0.0, 0.56), 0.72, 0.16, 12, mat_gunmetal, bevel=0.015)

# 4 angled armored stabilizer legs + glowing status strips
for i in range(4):
    ang = math.radians(45 + i * 90)
    cx, cy = 1.04 * math.cos(ang), 1.04 * math.sin(ang)
    add_box(f"Foot_{i}", (cx, cy, 0.16), (0.48, 0.36, 0.30), mat_blue, rot=(0.0, 0.0, ang), bevel=0.025)
    add_box(f"FootCap_{i}", (cx * 1.12, cy * 1.12, 0.10), (0.28, 0.28, 0.18), mat_dark, rot=(0.0, 0.0, ang), bevel=0.015)

# Front & Rear glowing status bars on base
add_box("BaseNeonF", (0.0, -0.96, 0.36), (0.54, 0.08, 0.10), mat_cyan, bevel=0.008)
add_box("BaseNeonB", (0.0, 0.96, 0.36), (0.54, 0.08, 0.10), mat_orange, bevel=0.008)

# ===========================================================================
# 2. ROTATING TURRET HEAD & LAYERED MECHA ARMOR CHEEKS
# ===========================================================================
add_cyl("NeckPivot", (0.0, 0.0, 0.74), 0.56, 0.26, 8, mat_dark, rot=(0.0, 0.0, math.radians(22.5)), bevel=0.02)

# Core Turret Housing (slight heroic upward aim pitch)
pitch = math.radians(6)
add_box("TurretCore", (0.0, 0.08, 1.24), (1.16, 1.48, 0.78), mat_dark, rot=(pitch, 0.0, 0.0), bevel=0.04)
add_box("TurretTopArmor", (0.0, 0.14, 1.64), (1.06, 1.26, 0.24), mat_blue, rot=(pitch, 0.0, 0.0), bevel=0.035)
add_box("TurretTopRidge", (0.0, 0.18, 1.78), (0.58, 0.92, 0.14), mat_white, rot=(pitch, 0.0, 0.0), bevel=0.02)

# Rear Energy Core Reactor Pack (looks awesome in Back 3/4 view!)
add_box("ReactorBox", (0.0, 0.86, 1.22), (0.86, 0.36, 0.62), mat_gunmetal, rot=(pitch, 0.0, 0.0), bevel=0.03)
add_box("ReactorGlow", (0.0, 1.03, 1.24), (0.54, 0.08, 0.32), mat_cyan, rot=(pitch, 0.0, 0.0), bevel=0.01)
for s in (-1, 1):
    add_box(f"VentFin_{s}", (s * 0.36, 0.96, 1.46), (0.14, 0.22, 0.26), mat_gold, rot=(pitch, 0.0, 0.0), bevel=0.015)

# Swept Angled Side Armor Wings (White + Orange Accent Chevron)
for s in (-1, 1):
    side = "L" if s < 0 else "R"
    add_box(f"CheekArmor_{side}", (s * 0.74, -0.08, 1.28), (0.34, 1.56, 0.66), mat_white, rot=(pitch, s * math.radians(10), 0.0), bevel=0.035)
    add_box(f"CheekTrim_{side}", (s * 0.86, -0.22, 1.32), (0.16, 0.82, 0.26), mat_blue, rot=(pitch, s * math.radians(10), 0.0), bevel=0.02)
    add_box(f"CheekNeon_{side}", (s * 0.94, -0.32, 1.32), (0.06, 0.44, 0.11), mat_orange, rot=(pitch, s * math.radians(10), 0.0), bevel=0.008)
    # Side ammo/capacitor drum
    add_cyl(f"Drum_{side}", (s * 0.84, 0.42, 1.06), 0.24, 0.34, 8, mat_gunmetal, rot=(0.0, math.radians(90), 0.0), bevel=0.02)

# ===========================================================================
# 3. TWIN HEAVY RAILGUN BARRELS + GLOWING PLASMA RAILS
# ===========================================================================
for s in (-1, 1):
    side = "L" if s < 0 else "R"
    bx = s * 0.34
    # Inner dark barrel core
    add_box(f"BarrelCore_{side}", (bx, -1.10, 1.28), (0.24, 1.55, 0.32), mat_gunmetal, rot=(pitch, 0.0, 0.0), bevel=0.02)
    # Upper & lower white railgun shrouds
    add_box(f"RailTop_{side}", (bx, -1.04, 1.46), (0.30, 1.42, 0.12), mat_white, rot=(pitch, 0.0, 0.0), bevel=0.015)
    add_box(f"RailBot_{side}", (bx, -0.98, 1.10), (0.30, 1.30, 0.12), mat_blue, rot=(pitch, 0.0, 0.0), bevel=0.015)
    # Glowing plasma coil strip running down the center gap!
    add_box(f"PlasmaRail_{side}", (bx, -1.12, 1.28), (0.27, 1.28, 0.09), mat_cyan, rot=(pitch, 0.0, 0.0), bevel=0.005)
    # Gold muzzle brake collar
    add_box(f"Muzzle_{side}", (bx, -1.84, 1.35), (0.32, 0.18, 0.38), mat_gold, rot=(pitch, 0.0, 0.0), bevel=0.02)
    # Glowing muzzle bore
    add_box(f"MuzzleGlow_{side}", (bx, -1.93, 1.36), (0.16, 0.04, 0.18), mat_cyan, rot=(pitch, 0.0, 0.0), bevel=0.005)

# Top Targeting Sensor Pod + Glowing Lens
add_box("SensorPod", (0.0, -0.42, 1.84), (0.42, 0.48, 0.24), mat_dark, rot=(pitch, 0.0, 0.0), bevel=0.02)
add_box("SensorLens", (0.0, -0.66, 1.86), (0.28, 0.06, 0.12), mat_cyan, rot=(pitch, 0.0, 0.0), bevel=0.008)
