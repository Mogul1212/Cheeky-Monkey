"""
CPAP hose anchor - parametric model (v2).
All units are millimetres. Change values in P and re-run:  python3 hose_anchor.py
Outputs STL + STEP for each of the 4 pieces into ./out/

v2 changes from the Tinkercad original:
  - hose opening is a true cylinder, split exactly in half between the
    hose top and hose bottom pieces (centre of the hole = joint line)
  - hole size = hose diameter + clearance, so the hose is held, not clamped
  - round magnet pockets for 12 x 3 mm disc magnets
"""
import cadquery as cq
import os

P = dict(
    # --- hose ---
    hose_d=21.0,         # measured hose outside diameter
    hose_clear=1.0,      # extra room around the hose (diameter), so it isn't squeezed
    hose_wall=2.5,       # plastic thickness around the hose hole
    hose_edge=0.8,       # chamfer on the hole edges where the hose enters/leaves

    # --- magnets (pocket size, sealed inside the part) ---
    mag_d=12.5,          # pocket size: round diameter, or side of a square pocket (12 mm disc + clearance)
    # Pieces printed ON THEIR SIDE need square pockets: the magnet drops in edge-first, and the
    # straight walls keep the slot open until it is full height. Round pockets only work when
    # the magnet lies flat while printing.
    square_pockets=dict(BB=True, BT=True, HB=True, HT=True),
    mag_t=3.0,           # one magnet thickness
    mag_skin=0.6,        # plastic between every magnet and the face it attracts through

    # --- blanket pieces ---
    bl_len=51.0,
    bl_wid=14.5,
    bl_top_thk=8.0,
    bl_bot_thk=5.6,
    bl_mag_inset=2.5,    # end of piece -> start of end pocket
    bl_top_end_mag_stack=2,  # magnets stacked in blanket-top end pockets
    bl_fillet=0.8,
    dot_d=3.0,           # alignment dot recessed in the centre of BB-1 and BT-1 ("dots face each other")
    dot_depth=0.4,

    # --- hose piece bottom (tray + lower half of hose hole) ---
    # local z=0 is the face that meets the hose top piece
    hb_len=55.0,
    hb_wid=19.5,
    hb_wing_thk=5.0,
    hb_tray_z=12.0,      # underside of tray (raised automatically if the hose needs room)
    hb_tray_floor_gap=5.5,   # tray underside -> tray floor
    hb_tray_depth=6.5,   # depth of the front/back tray walls (HB-1b/1c)
    hb_end_wall_depth=None,  # depth of the tray end walls (HB-1d/1e); None = full BT height (bl_top_thk)
    hb_tray_wall=1.5,
    hb_wing_mag_off=19.25,   # centre of wing magnet from piece centre
    hb_corner_r=3.0,

    # --- hose piece top (upper half of hose hole) ---
    # local z=ht_skirt_h is the face that meets the hose bottom piece
    ht_len=59.5,
    ht_wid=24.5,
    ht_skirt_h=4.0,      # front/back lips (HT-4a/4b): how far they hang over the HB wings
    ht_end_lip_h=None,   # left/right end lips (HT-4c/4d); None = full HB wing height (hb_wing_thk)
    ht_skirt_t=1.5,
    ht_wing_top=9.5,
    ht_wing_mag_off=19.25,
    ht_corner_r=3.0,
)

def hose_r(p):     return (p["hose_d"] + p["hose_clear"]) / 2
def ht_end_lip(p):  return p["hb_wing_thk"] if p["ht_end_lip_h"] is None else p["ht_end_lip_h"]
def ht_joint_z(p):  return max(p["ht_skirt_h"], ht_end_lip(p))   # HT-5 height in the HT file
def hose_r_out(p): return hose_r(p) + p["hose_wall"]

def box(x, y, z, cx=0, cy=0, z0=0):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False)).translate((cx, cy, z0))

def rbox(x, y, z, r, cx=0, cy=0, z0=0):
    """box with rounded vertical corners"""
    return (cq.Workplane("XY").rect(x, y).extrude(z).edges("|Z").fillet(r)
            .translate((cx, cy, z0)))

def xcyl(r, length, cz=0):
    """cylinder along X (the hose direction), centred, axis at height cz"""
    return cq.Workplane("YZ").circle(r).extrude(length / 2, both=True).translate((0, 0, cz))

def _outline(wp, p, square):
    d = p["mag_d"]
    return wp.rect(d, d) if square else wp.circle(d / 2)

def mag(p, cx=0, cy=0, z0=0, n=1, square=False):
    """magnet pocket, flat side facing Z"""
    return _outline(cq.Workplane("XY"), p, square).extrude(p["mag_t"] * n).translate((cx, cy, z0))

def mag_side(p, x0, cy, cz, n=1, square=False):
    """magnet pocket with flat side facing X (used in the blanket pieces)"""
    return _outline(cq.Workplane("YZ"), p, square).extrude(p["mag_t"] * n).translate((x0, cy, cz))

def flare_hole_ends(body, r, length, p, cz=0):
    """small 45-degree chamfer where the hose enters/leaves, so the edge is not sharp"""
    e = p["hose_edge"]
    if e <= 0:
        return body
    for sign in (-1, 1):
        x_face = sign * length / 2
        cone = cq.Solid.makeCone(r + e + 0.5, r - 0.5, e + 1.0,
                                 pnt=cq.Vector(x_face + sign * 0.5, 0, cz),
                                 dir=cq.Vector(-sign, 0, 0))
        body = body.cut(cq.Workplane("XY").add(cone))
    return body

# ---------------- blanket pieces ----------------
# local frame: X = thickness (x=0 = side facing the fabric), Y = length (centred), Z = width
def blanket_top(p=P):
    sq = p["square_pockets"]["BT"]
    L, W, T = p["bl_len"], p["bl_wid"], p["bl_top_thk"]
    body = cq.Workplane("XY").box(T, L, W, centered=(False, True, False)).edges().fillet(p["bl_fillet"])
    s, m = p["mag_skin"], p["mag_d"]
    end_c = L / 2 - p["bl_mag_inset"] - m / 2
    for cy in (-end_c, end_c):
        body = body.cut(mag_side(p, s, cy, W / 2, n=p["bl_top_end_mag_stack"], square=sq))
    # middle pocket sits next to the outer face (x = T), under the hose tray magnet
    body = body.cut(mag_side(p, T - s - p["mag_t"], 0, W / 2, square=sq))
    body = fabric_dot(body, p, W)
    return body

def fabric_dot(body, p, W):
    """small recessed dot in the centre of the fabric face (x = 0)"""
    if p["dot_d"] <= 0 or p["dot_depth"] <= 0:
        return body
    dot = (cq.Workplane("YZ").circle(p["dot_d"] / 2).extrude(p["dot_depth"] + 0.1)
           .translate((-0.1, 0, W / 2)))
    return body.cut(dot)

def blanket_bottom(p=P):
    sq = p["square_pockets"]["BB"]
    L, W, T = p["bl_len"], p["bl_wid"], p["bl_bot_thk"]
    body = cq.Workplane("XY").box(T, L, W, centered=(False, True, False)).edges().fillet(p["bl_fillet"])
    s, m = p["mag_skin"], p["mag_d"]
    end_c = L / 2 - p["bl_mag_inset"] - m / 2
    for cy in (-end_c, end_c):
        body = body.cut(mag_side(p, s, cy, W / 2, square=sq))
    body = fabric_dot(body, p, W)
    return body

# ---------------- hose piece bottom ----------------
# local frame: X = hose direction, Y = along piece, z=0 = joint face (printed on the bed)
def hose_bottom(p=P):
    sq = p["square_pockets"]["HB"]
    L, W, cr = p["hb_len"], p["hb_wid"], p["hb_corner_r"]
    r, ro = hose_r(p), hose_r_out(p)
    tray_z = max(p["hb_tray_z"], r + 1.0)          # keep >=1 mm under the hose
    floor_z = tray_z + p["hb_tray_floor_gap"]
    top_z = floor_z + p["hb_tray_depth"]
    end_d = p["bl_top_thk"] if p["hb_end_wall_depth"] is None else p["hb_end_wall_depth"]
    end_z = floor_z + max(end_d, p["hb_tray_depth"])

    wings = rbox(W, L, p["hb_wing_thk"], cr).faces(">Z or <Z").edges().fillet(0.6)
    neck = xcyl(ro, W).intersect(box(W, 2 * ro, tray_z + 1))
    tray = rbox(W, L, end_z - tray_z, cr, z0=tray_z).faces("<Z").edges().fillet(1.4)
    # front/back walls (HB-1b/1c) stop at hb_tray_depth; the end walls (HB-1d/1e) and their
    # rounded corners carry on to end_z so they cover the ends of the blanket top completely
    if end_z > top_z:
        tray = tray.cut(box(W + 2, L - 2 * cr, end_z - top_z, z0=top_z))
    body = wings.union(neck).union(tray)

    w = p["hb_tray_wall"]
    body = body.cut(rbox(W - 2 * w, L - 2 * w, 20, max(cr - w, 0.5), z0=floor_z))
    body = body.cut(xcyl(r, W + 2))                 # lower half of the hose hole
    body = flare_hole_ends(body, r, W, p)

    for cy in (-p["hb_wing_mag_off"], p["hb_wing_mag_off"]):
        body = body.cut(mag(p, cy=cy, z0=p["mag_skin"], square=sq))
    body = body.cut(mag(p, z0=floor_z - p["mag_skin"] - p["mag_t"], square=sq))
    return body

# ---------------- hose piece top ----------------
def hose_top(p=P):
    sq = p["square_pockets"]["HT"]
    L, W = p["ht_len"], p["ht_wid"]
    cr, st = p["ht_corner_r"], p["ht_skirt_t"]
    sh = ht_joint_z(p)                      # joint face HT-5 sits this high (lips hang below it)
    r, ro = hose_r(p), hose_r_out(p)

    plate = rbox(W, L, p["ht_wing_top"] - p["ht_skirt_h"], cr, z0=sh).faces(">Z").edges().fillet(1.0)
    arch = xcyl(ro, W, cz=sh).intersect(box(W, 2 * ro, ro, z0=sh))
    body = plate.union(arch)
    # lip around each wing that wraps over the bottom piece (open toward the hose)
    skirt = rbox(W, L, sh, cr).cut(rbox(W - 2 * st, L - 2 * st, sh, max(cr - st, 0.5)))
    skirt = skirt.cut(box(W + 2, 2 * (r + 0.9), sh))
    # front/back lips (HT-4a/4b) only hang ht_skirt_h; the end lips (HT-4c/4d) and their
    # rounded corners hang the full end-lip height so they cover the HB wing ends completely
    short = sh - p["ht_skirt_h"]
    if short > 0:
        skirt = skirt.cut(box(W + 2, L - 2 * cr, short))
    body = body.union(skirt)
    body = body.cut(xcyl(r, W + 2, cz=sh))          # upper half of the hose hole
    body = body.cut(box(W + 2, 2 * r, sh))          # keep the area under the hole open
    body = flare_hole_ends(body, r, W, p, cz=sh)

    for cy in (-p["ht_wing_mag_off"], p["ht_wing_mag_off"]):
        body = body.cut(mag(p, cy=cy, z0=sh + p["mag_skin"], square=sq))
    return body

def clean_stl(path):
    """join the tiny seams the exporter leaves at rounded corners, so slicers see a sealed part"""
    import trimesh
    m = trimesh.load(path)
    m.merge_vertices(digits_vertex=3)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    m.export(path)
    return m.is_watertight

def export_3mf(name):
    """3MF copy of the cleaned STL (Bambu Studio / OrcaSlicer native format)"""
    import trimesh
    trimesh.load(f"out/{name}.stl").export(f"out/{name}.3mf")

def export_all_3mf(names):
    """one 3MF with every piece laid out side by side, ready to drop onto a plate"""
    import trimesh
    scene, x = trimesh.Scene(), 0.0
    for n in names:
        m = trimesh.load(f"out/{n}.stl")
        m.apply_translation([x - m.bounds[0][0], -m.bounds[0][1] - m.extents[1] / 2, -m.bounds[0][2]])
        scene.add_geometry(m, node_name=n, geom_name=n)
        x += m.extents[0] + 10
    scene.export("out/All_Pieces.3mf")

PARTS = {
    "Blanket_Piece_Top": blanket_top,
    "Blanket_Piece_Bottom": blanket_bottom,
    "Hose_Piece_Bottom": hose_bottom,
    "Hose_Piece_Top": hose_top,
}

if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    for name, fn in PARTS.items():
        s = fn()
        cq.exporters.export(s, f"out/{name}.stl", tolerance=0.02, angularTolerance=0.1)
        clean_stl(f"out/{name}.stl")
        export_3mf(name)
        cq.exporters.export(s, f"out/{name}.step")
        print("wrote", name, "valid:", s.val().isValid())
    export_all_3mf(list(PARTS))
    print("wrote All_Pieces.3mf")
