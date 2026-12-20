"""Builds SM_Treadmill (Blender, meters, Z-up, belt runs along +X) and exports it as FBX.

Run:  blender --background --factory-startup --python build_treadmill.py
Output: SM_Treadmill.blend and SM_Treadmill.fbx next to this script.

Layout (origin = bottom center):
- Belt top surface at Z = BELT_HEIGHT, wraps around two end rollers.
- Belt UVs: U = distance along the belt in meters, so a panner speed of
  (push speed in cm/s) / 100 keeps the texture in sync with the push.
- Side rails stick up a little above the belt (safe to step over).
- UCX_ boxes give simple collision.
"""
import math
import os

import bmesh
import bpy

LENGTH = 6.0        # belt length between roller centers
WIDTH = 2.0         # total width, rails included
RAIL_WIDTH = 0.2
BELT_HEIGHT = 0.6   # top of the belt
RAIL_LIP = 0.08     # how far rails rise above the belt
ROLLER_RADIUS = 0.3
ROLLER_SEGMENTS = 32

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def make_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    return mat


MAT_FRAME = make_material("M_TreadmillFrame", (0.08, 0.08, 0.09, 1))
MAT_RAIL = make_material("M_TreadmillRail", (0.9, 0.65, 0.05, 1))
MAT_BELT = make_material("M_TreadmillBelt", (0.02, 0.02, 0.02, 1))
MATS = [MAT_FRAME, MAT_RAIL, MAT_BELT]
FRAME, RAIL, BELT = 0, 1, 2


def add_quad(bm, uv_layer, verts, uvs, mat_index):
    face = bm.faces.new([bm.verts.new(v) for v in verts])
    face.material_index = mat_index
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv
    return face


def add_box(bm, uv_layer, x0, x1, y0, y1, z0, z1, mat_index):
    """Axis-aligned box with world-space box-mapped UVs (1 UV unit = 1 m)."""
    # (corners CCW seen from outside, uv axes)
    faces = [
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'xy'),  # top
        ([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], 'xy'),  # bottom
        ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'xz'),  # -Y
        ([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'xz'),  # +Y
        ([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'yz'),  # -X
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 'yz'),  # +X
    ]
    axis = {'x': 0, 'y': 1, 'z': 2}
    for verts, (a, b) in faces:
        uvs = [(v[axis[a]], v[axis[b]]) for v in verts]
        add_quad(bm, uv_layer, verts, uvs, mat_index)


def add_roller(bm, uv_layer, cx, cz, radius, y0, y1, u_offset):
    """Cylinder along Y. U follows arc length so the belt pattern wraps around it."""
    ring0, ring1 = [], []
    for i in range(ROLLER_SEGMENTS):
        ang = 2 * math.pi * i / ROLLER_SEGMENTS
        x = cx + radius * math.cos(ang)
        z = cz + radius * math.sin(ang)
        ring0.append(bm.verts.new((x, y0, z)))
        ring1.append(bm.verts.new((x, y1, z)))
    for i in range(ROLLER_SEGMENTS):
        j = (i + 1) % ROLLER_SEGMENTS
        face = bm.faces.new([ring0[i], ring0[j], ring1[j], ring1[i]])
        face.material_index = BELT
        # Arc length measured opposite to the angle so the top of the roller
        # runs the same way as U on the flat belt top.
        u_i = u_offset - radius * 2 * math.pi * i / ROLLER_SEGMENTS
        u_j = u_offset - radius * 2 * math.pi * (i + 1) / ROLLER_SEGMENTS
        for loop, uv in zip(face.loops, [(u_i, y0), (u_j, y0), (u_j, y1), (u_i, y1)]):
            loop[uv_layer].uv = uv
    cap0 = bm.faces.new(list(reversed(ring0)))
    cap1 = bm.faces.new(ring1)
    for cap in (cap0, cap1):
        cap.material_index = FRAME


def new_object(name, bm, materials):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for mat in materials:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return obj


half_len = LENGTH / 2
half_w = WIDTH / 2
belt_half_w = half_w - RAIL_WIDTH
roller_cz = BELT_HEIGHT - ROLLER_RADIUS
rail_end = half_len + ROLLER_RADIUS + 0.05

# ---- Visual mesh ---------------------------------------------------------
bm = bmesh.new()
uv = bm.loops.layers.uv.new("UVMap")

# Belt top: U = X in meters.
add_quad(bm, uv,
         [(-half_len, -belt_half_w, BELT_HEIGHT), (half_len, -belt_half_w, BELT_HEIGHT),
          (half_len, belt_half_w, BELT_HEIGHT), (-half_len, belt_half_w, BELT_HEIGHT)],
         [(-half_len, -belt_half_w), (half_len, -belt_half_w),
          (half_len, belt_half_w), (-half_len, belt_half_w)],
         BELT)

# End rollers (belt material, pattern continues from the top).
add_roller(bm, uv, half_len, roller_cz, ROLLER_RADIUS, -belt_half_w, belt_half_w,
           half_len + ROLLER_RADIUS * math.pi / 2)
add_roller(bm, uv, -half_len, roller_cz, ROLLER_RADIUS, -belt_half_w, belt_half_w,
           -half_len + ROLLER_RADIUS * math.pi / 2)

# Body under the belt, slightly below it so it never z-fights.
add_box(bm, uv, -half_len, half_len, -belt_half_w + 0.01, belt_half_w - 0.01,
        0.0, BELT_HEIGHT - 0.01, FRAME)

# Side rails.
rail_top = BELT_HEIGHT + RAIL_LIP
add_box(bm, uv, -rail_end, rail_end, -half_w, -belt_half_w, 0.0, rail_top, RAIL)
add_box(bm, uv, -rail_end, rail_end, belt_half_w, half_w, 0.0, rail_top, RAIL)

# Base plate between the rails, under the rollers.
add_box(bm, uv, -rail_end, rail_end, -belt_half_w, belt_half_w, 0.0, 0.05, FRAME)

new_object("SM_Treadmill", bm, MATS)

# ---- Simple collision (UCX_) --------------------------------------------
collision_boxes = [
    (-rail_end, rail_end, -belt_half_w, belt_half_w, 0.0, BELT_HEIGHT),
    (-rail_end, rail_end, -half_w, -belt_half_w, 0.0, rail_top),
    (-rail_end, rail_end, belt_half_w, half_w, 0.0, rail_top),
]
for index, box in enumerate(collision_boxes):
    cbm = bmesh.new()
    cuv = cbm.loops.layers.uv.new("UVMap")
    add_box(cbm, cuv, *box, 0)
    new_object(f"UCX_SM_Treadmill_{index:02d}", cbm, [])

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "SM_Treadmill.blend"))
bpy.ops.export_scene.fbx(
    filepath=os.path.join(OUT_DIR, "SM_Treadmill.fbx"),
    use_selection=False,
    object_types={'MESH'},
    mesh_smooth_type='FACE',
    apply_scale_options='FBX_SCALE_NONE',  # 1 m in Blender = 100 uu in Unreal
)
print("TREADMILL_EXPORT_OK")
