"""Builds the finish-line meshes (Blender, meters, Z-up) and exports one FBX per mesh.

Run:  blender --background --factory-startup --python build_finish_plane.py
Output (next to this script):
- SM_FinishPlane.fbx          small high-wing propeller plane, nose along +X,
                              origin on the ground under the main wheels area.
- SM_FinishPlanePropeller.fbx spinner + 2 blades, origin at the hub, spins around X.
- SM_FinishAirstair.fbx       3-step boarding stair, top step touches the
                              fuselage at Y = 0 and the steps go down toward +Y.
- SM_FinishRunway.fbx         50 m x 14 m runway slab, top at Z = 0, starts at X = 0
                              and runs along +X.
UCX_ boxes give simple collision.
"""
import math
import os

import bmesh
import bpy

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Propeller hub position on the plane (used by BP_FinishPlane too: x100 for cm).
PROP_HUB = (3.62, 0.0, 1.40)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0


def make_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    return mat


# ---- Geometry helpers -----------------------------------------------------

class MeshBuilder:
    """Collects faces with a material index, then writes one Blender object."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def face(self, points, mat):
        verts = [self.bm.verts.new(p) for p in points]
        f = self.bm.faces.new(verts)
        f.material_index = mat
        return f

    def hexa(self, c, mat):
        """8 corners: c[0..3] bottom ring, c[4..7] top ring (same winding)."""
        quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                 (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for q in quads:
            self.face([c[i] for i in q], mat)

    def box(self, x0, x1, y0, y1, z0, z1, mat):
        self.hexa([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                   (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], mat)

    def cylinder_y(self, cx, cy, cz, radius, width, segments, mat, cap_mat=None):
        """Cylinder whose axis is Y (wheels)."""
        y0, y1 = cy - width / 2, cy + width / 2
        ring0, ring1 = [], []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            ring0.append((cx + radius * math.cos(a), y0, cz + radius * math.sin(a)))
            ring1.append((cx + radius * math.cos(a), y1, cz + radius * math.sin(a)))
        for i in range(segments):
            j = (i + 1) % segments
            self.face([ring0[i], ring0[j], ring1[j], ring1[i]], mat)
        cm = mat if cap_mat is None else cap_mat
        self.face(list(reversed(ring0)), cm)
        self.face(ring1, cm)

    def cone_x(self, x0, x1, cy, cz, radius, segments, mat):
        """Cone along +X: base circle at x0, tip at x1."""
        ring = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            ring.append((x0, cy + radius * math.cos(a), cz + radius * math.sin(a)))
        tip = (x1, cy, cz)
        for i in range(segments):
            j = (i + 1) % segments
            self.face([ring[i], ring[j], tip], mat)
        self.face(list(reversed(ring)), mat)

    def finish(self, name, materials, face_up_mat=None):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        # Open single faces (runway paint) must face up.
        if face_up_mat is not None:
            flip = [f for f in bm.faces if f.material_index == face_up_mat and f.normal.z < 0]
            bmesh.ops.reverse_faces(bm, faces=flip)
            bm.normal_update()
        # Box-mapped UVs (1 UV unit = 1 m), picked from each face's main axis.
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda k: abs(n[k]))
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            for loop in f.loops:
                co = loop.vert.co
                loop[self.uv].uv = (co[a], co[b])
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        for mat in materials:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        return obj


def collision_boxes(mesh_name, boxes):
    for index, b in enumerate(boxes):
        mb = MeshBuilder()
        mb.box(*b, 0)
        mb.finish(f"UCX_{mesh_name}_{index:02d}", [])


def export(name):
    """Exports only the objects whose name contains `name` (mesh + its UCX_)."""
    bpy.ops.object.select_all(action='DESELECT')
    for obj in scene.objects:
        obj.select_set(obj.name == name or obj.name.startswith(f"UCX_{name}_"))
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT_DIR, f"{name}.fbx"),
        use_selection=True,
        object_types={'MESH'},
        mesh_smooth_type='FACE',
        apply_scale_options='FBX_SCALE_NONE',  # 1 m in Blender = 100 uu in Unreal
    )


# ---- Plane ----------------------------------------------------------------

M_BODY = make_material("M_PlaneBody", (0.92, 0.92, 0.9, 1))
M_ACCENT = make_material("M_PlaneAccent", (0.75, 0.05, 0.04, 1))
M_GLASS = make_material("M_PlaneGlass", (0.05, 0.1, 0.18, 1))
M_TIRE = make_material("M_PlaneTire", (0.02, 0.02, 0.02, 1))
M_METAL = make_material("M_PlaneMetal", (0.45, 0.46, 0.48, 1))
PLANE_MATS = [M_BODY, M_ACCENT, M_GLASS, M_TIRE, M_METAL]
BODY, ACCENT, GLASS, TIRE, METAL = range(5)

# Fuselage sections: (x, half width, bottom z, top z), nose to tail.
SECTIONS = [
    (3.60, 0.36, 1.12, 1.68),
    (3.20, 0.60, 0.95, 1.90),
    (2.00, 0.76, 0.85, 2.36),
    (0.50, 0.78, 0.85, 2.45),
    (-1.00, 0.72, 0.90, 2.40),
    (-2.50, 0.45, 1.35, 2.26),
    (-4.00, 0.18, 1.85, 2.20),
    (-4.45, 0.08, 1.96, 2.14),
]


def octagon(x, hw, zb, zt):
    c = min(hw, (zt - zb) / 2) * 0.4
    return [(x, hw, zb + c), (x, hw, zt - c), (x, hw - c, zt), (x, -hw + c, zt),
            (x, -hw, zt - c), (x, -hw, zb + c), (x, -hw + c, zb), (x, hw - c, zb)]


# Octagon side index: 0 right, 1 upper-right, 2 top, 3 upper-left,
# 4 left, 5 lower-left, 6 bottom, 7 lower-right.
def fuselage_material(segment, side):
    if segment == 0:                      # cowling
        return ACCENT
    if segment == 1:                      # windshield + cowling
        return GLASS if side in (1, 2, 3) else ACCENT if side in (5, 6, 7) else BODY
    if segment in (2, 3):                 # cabin windows
        if side in (1, 3):
            return GLASS
    if side in (5, 7):                    # red stripe along the belly
        return ACCENT
    return BODY


plane = MeshBuilder()
rings = [octagon(*s) for s in SECTIONS]
for seg in range(len(rings) - 1):
    r0, r1 = rings[seg], rings[seg + 1]
    for side in range(8):
        n = (side + 1) % 8
        plane.face([r0[side], r0[n], r1[n], r1[side]], fuselage_material(seg, side))
plane.face(rings[0], ACCENT)              # nose cap (spinner covers it)
plane.face(list(reversed(rings[-1])), BODY)

# Wing (high wing, slight taper) + red tips.
WING_Z0, WING_Z1 = 2.42, 2.62
SPAN = 5.4
plane.hexa([(0.30, -SPAN, WING_Z0), (0.30, SPAN, WING_Z0), (1.90, SPAN, WING_Z0), (1.90, -SPAN, WING_Z0),
            (0.30, -SPAN, WING_Z1), (0.30, SPAN, WING_Z1), (1.90, SPAN, WING_Z1), (1.90, -SPAN, WING_Z1)],
           BODY)
for s in (-1, 1):
    y0, y1 = sorted((s * SPAN, s * (SPAN + 0.3)))
    plane.box(0.35, 1.85, y0, y1, WING_Z0 + 0.01, WING_Z1 - 0.01, ACCENT)

# Wing struts (fuselage bottom side -> under the wing).
for s in (-1, 1):
    y_a, y_b = s * 0.70, s * 2.60
    plane.hexa([(0.95, y_a, 1.00), (1.10, y_a, 1.00), (1.10, y_a, 1.10), (0.95, y_a, 1.10),
                (0.95, y_b, 2.40), (1.10, y_b, 2.40), (1.10, y_b, 2.46), (0.95, y_b, 2.46)],
               METAL)

# Horizontal stabilizer.
plane.hexa([(-4.40, -1.8, 1.98), (-4.40, 1.8, 1.98), (-3.40, 1.8, 1.98), (-3.40, -1.8, 1.98),
            (-4.40, -1.8, 2.06), (-4.40, 1.8, 2.06), (-3.40, 1.8, 2.06), (-3.40, -1.8, 2.06)],
           BODY)

# Vertical fin (red).
plane.hexa([(-4.45, -0.05, 2.12), (-3.00, -0.05, 2.12), (-3.00, 0.05, 2.12), (-4.45, 0.05, 2.12),
            (-4.55, -0.04, 3.50), (-3.95, -0.04, 3.50), (-3.95, 0.04, 3.50), (-4.55, 0.04, 3.50)],
           ACCENT)

# Doors on both sides (red frame + window).
for s in (-1, 1):
    y_in, y_out = sorted((s * 0.70, s * 0.775))
    plane.box(-0.90, -0.10, y_in, y_out, 1.00, 2.15, ACCENT)
    y_in2, y_out2 = sorted((s * 0.70, s * 0.785))
    plane.box(-0.75, -0.25, y_in2, y_out2, 1.60, 2.00, GLASS)

# Landing gear: main legs + wheels, nose leg + wheel.
for s in (-1, 1):
    plane.hexa([(0.25, s * 0.55, 0.95), (0.40, s * 0.55, 0.95), (0.40, s * 0.65, 0.95), (0.25, s * 0.65, 0.95),
                (0.25, s * 1.15, 0.33), (0.40, s * 1.15, 0.33), (0.40, s * 1.25, 0.33), (0.25, s * 1.25, 0.33)],
               METAL)
    plane.cylinder_y(0.32, s * 1.30, 0.33, 0.33, 0.20, 16, TIRE, METAL)
plane.box(2.85, 2.95, -0.05, 0.05, 0.25, 1.00, METAL)
plane.cylinder_y(2.90, 0.0, 0.25, 0.25, 0.14, 16, TIRE, METAL)

plane.finish("SM_FinishPlane", PLANE_MATS)
collision_boxes("SM_FinishPlane", [
    (-4.45, 3.60, -0.78, 0.78, 0.85, 2.45),     # fuselage
    (0.30, 1.90, -5.70, 5.70, 2.42, 2.62),      # wing
    (-4.40, -3.40, -1.80, 1.80, 1.98, 2.06),    # stabilizer
    (-4.55, -3.00, -0.05, 0.05, 2.12, 3.50),    # fin
])

# ---- Propeller (separate so it can spin) ----------------------------------

prop = MeshBuilder()
prop.cone_x(0.0, 0.45, 0.0, 0.0, 0.30, 16, BODY)
for s in (-1, 1):
    z0, z1 = sorted((s * 0.15, s * 1.00))
    # Thin blade with a small twist: leading edge a bit forward at the root.
    prop.hexa([(0.08, -0.08, z0), (0.14, -0.08, z0), (0.14, 0.08, z0), (0.08, 0.08, z0),
               (0.10, -0.06, z1), (0.13, -0.06, z1), (0.13, 0.06, z1), (0.10, 0.06, z1)],
              TIRE)
    tip0, tip1 = sorted((s * 0.88, s * 1.00))
    prop.box(0.095, 0.135, -0.065, 0.065, tip0, tip1, ACCENT)
prop.finish("SM_FinishPlanePropeller", PLANE_MATS)

# ---- Airstair --------------------------------------------------------------

M_STEP = make_material("M_AirstairStep", (0.35, 0.36, 0.38, 1))
M_RAIL = make_material("M_AirstairRail", (0.9, 0.65, 0.05, 1))
STEP, RAIL = 0, 1
STAIR_HALF_W = 0.45
STEPS = [(0.00, 0.50, 0.99), (0.50, 0.85, 0.66), (0.85, 1.20, 0.33)]   # (y0, y1, top z)

stair = MeshBuilder()
for y0, y1, top in STEPS:
    stair.box(-STAIR_HALF_W, STAIR_HALF_W, y0, y1, 0.0, top, STEP)
for sx in (-1, 1):
    x0, x1 = sorted((sx * STAIR_HALF_W, sx * (STAIR_HALF_W - 0.05)))
    # Posts at the bottom and top, rail sloping between them.
    stair.box(x0, x1, 1.10, 1.15, 0.33, 1.25, RAIL)
    stair.box(x0, x1, 0.05, 0.10, 0.99, 1.90, RAIL)
    stair.hexa([(x0, 1.15, 1.20), (x1, 1.15, 1.20), (x1, 1.15, 1.25), (x0, 1.15, 1.25),
                (x0, 0.05, 1.85), (x1, 0.05, 1.85), (x1, 0.05, 1.90), (x0, 0.05, 1.90)],
               RAIL)
stair.finish("SM_FinishAirstair", [M_STEP, M_RAIL])
collision_boxes("SM_FinishAirstair",
                [(-STAIR_HALF_W, STAIR_HALF_W, y0, y1, 0.0, top) for y0, y1, top in STEPS])

# ---- Runway ----------------------------------------------------------------

M_ASPHALT = make_material("M_RunwayAsphalt", (0.07, 0.07, 0.075, 1))
M_PAINT = make_material("M_RunwayPaint", (0.9, 0.9, 0.88, 1))
ASPHALT, PAINT = 0, 1
RUNWAY_LEN, RUNWAY_HALF_W, RUNWAY_THICK = 50.0, 7.0, 0.5
PAINT_Z = 0.005

runway = MeshBuilder()
runway.box(0.0, RUNWAY_LEN, -RUNWAY_HALF_W, RUNWAY_HALF_W, -RUNWAY_THICK, 0.0, ASPHALT)


def paint(x0, x1, y0, y1):
    runway.face([(x0, y0, PAINT_Z), (x1, y0, PAINT_Z), (x1, y1, PAINT_Z), (x0, y1, PAINT_Z)], PAINT)


# Edge lines.
for s in (-1, 1):
    y0, y1 = sorted((s * 6.25, s * 6.55))
    paint(0.5, RUNWAY_LEN - 0.5, y0, y1)
# Threshold bars at both ends.
for x0 in (1.0, RUNWAY_LEN - 4.0):
    for yc in (1.6, 2.6, 3.6, 4.6, 5.6):
        for s in (-1, 1):
            y0, y1 = sorted((s * (yc - 0.2), s * (yc + 0.2)))
            paint(x0, x0 + 3.0, y0, y1)
# Center dashes.
x = 6.0
while x + 3.0 <= RUNWAY_LEN - 6.0:
    paint(x, x + 3.0, -0.15, 0.15)
    x += 5.0

runway.finish("SM_FinishRunway", [M_ASPHALT, M_PAINT], face_up_mat=PAINT)
collision_boxes("SM_FinishRunway",
                [(0.0, RUNWAY_LEN, -RUNWAY_HALF_W, RUNWAY_HALF_W, -RUNWAY_THICK, 0.0)])

# ---- Save + export ---------------------------------------------------------

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "SM_FinishPlane.blend"))
for mesh_name in ("SM_FinishPlane", "SM_FinishPlanePropeller", "SM_FinishAirstair", "SM_FinishRunway"):
    export(mesh_name)
print("FINISH_PLANE_EXPORT_OK")
