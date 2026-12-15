"""Example procedural Roblox stud-style Star Creature for rvl 3d."""

import math
import bpy
import bmesh
import rvl_blender as rvl

mat_gold = rvl.make_stud_material("GoldStud", (0.92, 0.68, 0.14), stud_scale=5.0)
mat_back = rvl.make_stud_material("OrangeStud", (0.82, 0.42, 0.08), stud_scale=5.0)
mat_dark = rvl.make_stud_material("DarkFace", (0.10, 0.11, 0.18), stud_scale=6.0)
mat_eye = rvl.make_neon_material("CyanNeon", (0.25, 0.95, 1.0), strength=5.0)
mat_star = rvl.make_neon_material("StarEmblem", (1.0, 0.95, 0.45), strength=2.2)


def create_star_body(name: str, outer_r: float = 1.0, inner_r: float = 0.48, depth: float = 0.45):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    pts = []
    for i in range(10):
        ang = math.radians(90 + i * 36)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((r * math.cos(ang), r * math.sin(ang)))

    front_verts = [bm.verts.new((x, -depth * 0.5, z)) for x, z in pts]
    back_verts = [bm.verts.new((x, depth * 0.5, z)) for x, z in pts]

    # Front & back faces via center hub for clean low-poly bevel
    f_center = bm.verts.new((0.0, -depth * 0.62, 0.0))
    b_center = bm.verts.new((0.0, depth * 0.62, 0.0))

    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front_verts[i], front_verts[j], f_center))
        bm.faces.new((back_verts[j], back_verts[i], b_center))
        bm.faces.new((front_verts[j], front_verts[i], back_verts[i], back_verts[j]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (0.0, 0.0, 1.15)
    rvl.assign_material(obj, mat_gold)
    rvl.add_bevel(obj, width=0.03, segments=1)
    return obj


def add_box(name, loc, scale, mat, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    rvl.assign_material(obj, mat)
    rvl.add_bevel(obj, width=0.02, segments=1)
    return obj


# Build Star Creature
create_star_body("StarBody", outer_r=1.05, inner_r=0.52, depth=0.52)

# Dark visor/face plate on front
add_box("FaceVisor", (0.0, -0.34, 1.12), (0.62, 0.18, 0.38), mat_dark)

# Glowing cyan eyes
add_box("EyeLeft", (-0.15, -0.44, 1.14), (0.14, 0.06, 0.16), mat_eye)
add_box("EyeRight", (0.15, -0.44, 1.14), (0.14, 0.06, 0.16), mat_eye)

# Forehead mini star emblem
add_box("ForeheadGem", (0.0, -0.38, 1.48), (0.18, 0.08, 0.18), mat_star, rot=(0.0, math.radians(45), 0.0))

# Chunky stud feet
add_box("FootLeft", (-0.36, -0.05, 0.22), (0.38, 0.56, 0.44), mat_back)
add_box("FootRight", (0.36, -0.05, 0.22), (0.38, 0.56, 0.44), mat_back)

# Back backpack shell
add_box("BackShell", (0.0, 0.34, 1.12), (0.58, 0.18, 0.58), mat_back, rot=(0.0, math.radians(45), 0.0))
