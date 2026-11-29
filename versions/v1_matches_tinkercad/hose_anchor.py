"""
CPAP hose anchor - parametric rebuild of the original Tinkercad design.
All units are millimetres. Change values in P and re-run:  python3 hose_anchor.py
Outputs STL + STEP for each of the 4 pieces into ./out/
"""
import cadquery as cq
import os

P = dict(
    # --- magnets (pocket size, sealed inside the part) ---
    mag_w=12.5,          # square pocket side
    mag_t=3.0,           # one magnet thickness

    # --- blanket pieces ---
    bl_len=51.0,
    bl_wid=14.5,
    bl_top_thk=8.0,
    bl_bot_thk=5.6,
    bl_mag_inset=2.5,    # end of piece -> start of end pocket
    bl_top_end_mag_stack=2,  # magnets stacked in blanket-top end pockets
    bl_skin=1.0,         # plastic between magnet and face (blanket top)
    bl_bot_skin=1.3,     # plastic between magnet and face (blanket bottom)
    bl_fillet=0.8,

    # --- hose piece bottom (tray + lower hose channel) ---
    hb_len=55.0,
    hb_wid=19.5,
    hb_wing_thk=5.0,
    hb_chan_halfw=9.45,  # half width of hose channel at the wing face
    hb_chan_h=11.65,     # depth of hose channel
    hb_neck_a=12.28,     # outer shape of the channel wall (ellipse)
    hb_neck_b=15.29,
    hb_tray_z=12.0,      # underside of tray
    hb_tray_floor_z=17.5,
    hb_tray_top_z=24.0,
    hb_tray_wall=1.5,
    hb_wing_mag_off=18.5,    # centre of wing magnet from piece centre
    hb_wing_mag_z=0.9,
    hb_mid_mag_z=13.2,
    hb_corner_r=3.0,

    # --- hose piece top (arch cap) ---
    ht_len=59.5,
    ht_wid=24.5,
    ht_skirt_h=4.0,      # lip that wraps over the bottom piece wings
    ht_skirt_t=1.5,
    ht_wing_top=9.5,
    ht_arch_peak=15.85,  # height of inside top of hose arch
    ht_arch_k=3.45,      # parabola shape: half-width = k*sqrt(peak - z)
    ht_arch_cz=4.76,     # outer arch centre height
    ht_arch_out_a=12.72, # outer arch ellipse (half width, half height)
    ht_arch_out_b=14.8,
    ht_wing_mag_off=19.1,
    ht_wing_mag_z=4.87,
    ht_corner_r=3.0,
)

def box(x, y, z, cx=0, cy=0, z0=0):
    return cq.Workplane("XY").box(x, y, z, centered=(True, True, False)).translate((cx, cy, z0))

def rbox(x, y, z, r, cx=0, cy=0, z0=0):
    """box with rounded vertical corners"""
    return (cq.Workplane("XY").rect(x, y).extrude(z).edges("|Z").fillet(r)
            .translate((cx, cy, z0)))

# ---------------- blanket pieces ----------------
# local frame: X = thickness (0 = side facing the other blanket piece / fabric),
# Y = length (centred), Z = width
def blanket_top(p=P):
    L, W, T = p["bl_len"], p["bl_wid"], p["bl_top_thk"]
    body = cq.Workplane("XY").box(T, L, W, centered=(False, True, False)).edges().fillet(p["bl_fillet"])
    s, m, mt = p["bl_skin"], p["mag_w"], p["mag_t"]
    end_c = L / 2 - p["bl_mag_inset"] - m / 2
    stack = mt * p["bl_top_end_mag_stack"]
    for cy in (-end_c, end_c):
        body = body.cut(cq.Workplane("XY").box(stack, m, m, centered=(False, True, False))
                        .translate((s, cy, (W - m) / 2)))
    # middle pocket sits next to the outer face (x = T), facing the hose tray
    body = body.cut(cq.Workplane("XY").box(mt, m, m, centered=(False, True, False))
                    .translate((T - s - mt, 0, (W - m) / 2)))
    return body

def blanket_bottom(p=P):
    L, W, T = p["bl_len"], p["bl_wid"], p["bl_bot_thk"]
    body = cq.Workplane("XY").box(T, L, W, centered=(False, True, False)).edges().fillet(p["bl_fillet"])
    s, m, mt = p["bl_bot_skin"], p["mag_w"], p["mag_t"]
    end_c = L / 2 - p["bl_mag_inset"] - m / 2
    for cy in (-end_c, end_c):
        body = body.cut(cq.Workplane("XY").box(mt, m, m, centered=(False, True, False))
                        .translate((s, cy, (W - m) / 2)))
    return body

# ---------------- hose piece bottom ----------------
# local frame: X = across, Y = along piece (hose runs along X), Z up (tray on top)
def _ellipse_prism(a, b, length):
    """half-ellipse in YZ plane (centre at z=0), extruded along X, centred"""
    return (cq.Workplane("YZ").ellipse(a, b).extrude(length / 2, both=True))

def hose_bottom(p=P):
    L, W = p["hb_len"], p["hb_wid"]
    r = p["hb_corner_r"]
    wings = rbox(W, L, p["hb_wing_thk"], r)
    wings = wings.faces(">Z or <Z").edges().fillet(0.6)
    neck = _ellipse_prism(p["hb_neck_a"], p["hb_neck_b"], W).intersect(box(W, 2 * p["hb_neck_a"], p["hb_tray_z"] + 1))
    tray = rbox(W, L, p["hb_tray_top_z"] - p["hb_tray_z"], r, z0=p["hb_tray_z"])
    tray = tray.faces("<Z").edges().fillet(1.4)
    body = wings.union(neck).union(tray)
    w = p["hb_tray_wall"]
    cav = rbox(W - 2 * w, L - 2 * w, 20, max(r - w, 0.5), z0=p["hb_tray_floor_z"])
    body = body.cut(cav)
    chan = _ellipse_prism(p["hb_chan_halfw"], p["hb_chan_h"], W + 2)
    body = body.cut(chan)
    m, mt = p["mag_w"], p["mag_t"]
    for cy in (-p["hb_wing_mag_off"], p["hb_wing_mag_off"]):
        body = body.cut(box(m, m, mt, cy=cy, z0=p["hb_wing_mag_z"]))
    body = body.cut(box(m, m, mt, z0=p["hb_mid_mag_z"]))
    return body

# ---------------- hose piece top ----------------
def hose_top(p=P):
    L, W = p["ht_len"], p["ht_wid"]
    r, sh, st = p["ht_corner_r"], p["ht_skirt_h"], p["ht_skirt_t"]
    plate = rbox(W, L, p["ht_wing_top"] - sh, r, z0=sh)
    plate = plate.faces(">Z").edges().fillet(1.0)
    cz = p["ht_arch_cz"]
    arch_out = (cq.Workplane("YZ").ellipse(p["ht_arch_out_a"], p["ht_arch_out_b"]).extrude(W / 2, both=True)
                .translate((0, 0, cz)).intersect(box(W, 40, 40, z0=sh)))
    body = plate.union(arch_out)
    # skirt around each wing (open toward the arch)
    skirt = rbox(W, L, sh, r).cut(rbox(W - 2 * st, L - 2 * st, sh, max(r - st, 0.5)))
    h, k = p["ht_arch_peak"], p["ht_arch_k"]
    base_hw = k * (h - sh) ** 0.5           # half width of arch opening at wing underside
    skirt = skirt.cut(box(W + 2, 2 * (base_hw + 0.9), sh))
    body = body.union(skirt)
    import numpy as np
    zs = np.linspace(-1, h, 60)
    right = [(float(k * (h - z) ** 0.5), float(z)) for z in zs]
    pts = [(y, z) for y, z in right] + [(-y, z) for y, z in right[::-1]][1:]
    arch_in = cq.Workplane("YZ").polyline(pts).close().extrude(W, both=True)
    body = body.cut(arch_in)
    m, mt = p["mag_w"], p["mag_t"]
    for cy in (-p["ht_wing_mag_off"], p["ht_wing_mag_off"]):
        body = body.cut(box(m, m, mt, cy=cy, z0=p["ht_wing_mag_z"]))
    return body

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
        cq.exporters.export(s, f"out/{name}.step")
        print("wrote", name)
