"""
Labelled reference drawings: every piece and feature gets a code (see REFERENCE.md).
All views show the parts as they are USED (blanket at the bottom), with fixed directions:
  UP           = away from the blanket
  LEFT / RIGHT = along the long direction of the pieces
  FRONT / BACK = along the hose (the hose runs front-to-back through hole H)
Run:  python3 render_labels.py   -> previews/labels_*.png
"""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Patch
from shapely.geometry import Polygon as SPoly
from shapely.ops import unary_union
from render_assembly import place, draw
from hose_anchor import P, hose_r, hose_r_out, ht_joint_z

parts = {lbl: (m, c) for m, c, lbl in place(0)}
r, ro = hose_r(P), hose_r_out(P)
bb, bt, hb, ht = (parts[k][0] for k in ("Blanket bottom", "Blanket top", "Hose bottom", "Hose top"))

# ---- key heights in use (mm above the table) ----
tray_z = max(P["hb_tray_z"], r + 1.0)
Z = dict(bb0=bb.bounds[0][2], bb1=bb.bounds[1][2], bt0=bt.bounds[0][2], bt1=bt.bounds[1][2])
Z["joint"] = Z["bt1"] + tray_z + P["hb_tray_floor_gap"]
Z.update(wing0=Z["joint"] - P["hb_wing_thk"], tray_under=Z["joint"] - tray_z, rim=hb.bounds[0][2],
         ht_wing_top=Z["joint"] + P["ht_wing_top"] - P["ht_skirt_h"],
         skirt0=Z["joint"] - ht_joint_z(P), arch_top=Z["joint"] + ro)

BOX = dict(boxstyle="round,pad=0.3", fc="white", ec="0.4", lw=0.7)

# ------------------------------------------------------------------ drawing helpers
def poly_area(q): return abs((q[:-1, 0]*q[1:, 1] - q[1:, 0]*q[:-1, 1]).sum()) / 2

def front_section(ax, names):
    """cut through the middle, looking from the FRONT. horizontal: LEFT .. RIGHT"""
    for nm in names:
        m, c = parts[nm]
        s = m.section(plane_origin=[0, 0, 0], plane_normal=[1, 0, 0])
        polys = sorted((q[:, [1, 2]] * [-1, 1] for q in s.discrete), key=lambda q: -poly_area(q))
        for i, q in enumerate(polys):
            hole = i > 0 and poly_area(q) < 200
            ax.add_patch(Polygon(q, closed=True, fc="white" if hole else c, ec="k", lw=0.7,
                                 hatch="////" if hole else None))

def top_view(ax, nm, z_cuts=()):
    """looking DOWN from above. horizontal: LEFT .. RIGHT, vertical: FRONT (bottom) .. BACK (top)"""
    m, c = parts[nm]
    tri = m.triangles[m.face_normals[:, 2] > 1e-3][:, :, :2]
    shape = unary_union([SPoly(t) for t in tri]).buffer(0.01).buffer(-0.01)
    for g in getattr(shape, "geoms", [shape]):
        e = np.array(g.exterior.coords)
        ax.add_patch(Polygon(np.c_[-e[:, 1], e[:, 0]], closed=True, fc=c, ec="k", lw=0.9))
    for z in z_cuts:
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        for q in s.discrete:
            if poly_area(q) > 5:
                ax.plot(-q[:, 1], q[:, 0], "k-", lw=0.7)

def mag_dashed(ax, hs):
    from matplotlib.patches import Rectangle
    d = P["mag_d"]
    for h in hs:
        ax.add_patch(Rectangle((h - d/2, -d/2), d, d, fc="none", ec="k", ls="--", lw=1.0))

def callouts(ax, specs, geo):
    """specs: (code, name, (h, v), side) with side in L/R/T/B. Labels are stacked in tidy
    columns/rows around the drawing so they never overlap."""
    xmin, xmax, ymin, ymax = geo
    W, H = xmax - xmin, ymax - ymin
    groups = {s: [sp for sp in specs if sp[3] == s] for s in "LRTB"}
    texts = []
    for side, items in groups.items():
        if not items: continue
        if side in "LR":
            items.sort(key=lambda sp: -sp[2][1])
            n = len(items); ys = np.linspace(ymax + 0.05*H, ymin - 0.05*H, n) if n > 1 else [ (ymin+ymax)/2 ]
            x = xmin - 0.12*W if side == "L" else xmax + 0.12*W
            for (code, name, xy, _), y in zip(items, ys):
                texts.append(ax.annotate(f"{code}  {name}", xy=xy, xytext=(x, y), ha="right" if side == "L" else "left",
                             va="center", fontsize=9, bbox=BOX,
                             arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7, shrinkA=0, shrinkB=0)))
        else:
            items.sort(key=lambda sp: sp[2][0])
            n = len(items); xs = np.linspace(xmin + 0.1*W, xmax - 0.1*W, n) if n > 1 else [(xmin+xmax)/2]
            y = ymax + 0.35*H + 6 if side == "T" else ymin - 0.35*H - 6
            for (code, name, xy, _), x in zip(items, xs):
                texts.append(ax.annotate(f"{code}  {name}", xy=xy, xytext=(x, y), ha="center", va="center",
                             fontsize=9, bbox=BOX,
                             arrowprops=dict(arrowstyle="-", color="0.3", lw=0.7, shrinkA=0, shrinkB=0)))
    return texts

def fit(ax, texts, geo):
    xmin, xmax, ymin, ymax = geo
    ax.set_xlim(xmin - 5, xmax + 5); ax.set_ylim(ymin - 5, ymax + 5); ax.set_aspect("equal")
    fig = ax.figure; fig.canvas.draw()
    inv = ax.transData.inverted()
    bx = [xmin, xmax]; by = [ymin, ymax]
    for t in texts:
        bb_ = t.get_bbox_patch().get_window_extent() if t.get_bbox_patch() else t.get_window_extent()
        (x0, y0), (x1, y1) = inv.transform([[bb_.x0, bb_.y0], [bb_.x1, bb_.y1]])
        bx += [x0, x1]; by += [y0, y1]
    ax.set_xlim(min(bx) - 3, max(bx) + 3); ax.set_ylim(min(by) - 3, max(by) + 3)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color("0.8")

def geo_of(ax):
    xs, ys = [], []
    for p in ax.patches:
        v = p.get_path().vertices; v = p.get_patch_transform().transform(v)
        xs += list(v[:, 0]); ys += list(v[:, 1])
    for l in ax.lines:
        xs += list(l.get_xdata()); ys += list(l.get_ydata())
    return min(xs), max(xs), min(ys), max(ys)

def sheet(fname, title, front_names, front_specs, top_name, top_specs, top_mags, top_cuts=()):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(14, 15))
    front_section(a1, front_names)
    g = geo_of(a1); fit(a1, callouts(a1, front_specs, g), g)
    a1.set_title("Looking from the FRONT  (cut through the middle)", fontsize=12, weight="bold", loc="left")
    a1.set_xlabel("◀ LEFT                                   ▲ UP = away from the blanket                                   RIGHT ▶",
                  fontsize=10, color="0.35")
    a1.legend(handles=[Patch(fc="white", ec="k", hatch="////", label="magnet pocket")], loc="lower right", fontsize=9)
    top_view(a2, top_name, top_cuts); mag_dashed(a2, top_mags)
    g = geo_of(a2); fit(a2, callouts(a2, top_specs, g), g)
    a2.set_title("Looking DOWN from above  (dashed squares = magnets inside)", fontsize=12, weight="bold", loc="left")
    a2.set_xlabel("◀ LEFT                         FRONT is the bottom edge, BACK is the top edge                         RIGHT ▶",
                  fontsize=10, color="0.35")
    fig.suptitle(title, fontsize=16, weight="bold")
    plt.tight_layout(); plt.savefig(f"previews/{fname}", dpi=90); plt.close()

# ------------------------------------------------------------------ Blanket bottom (BB)
L2 = P["bl_len"]/2; mc = L2 - P["bl_mag_inset"] - P["mag_d"]/2; bw = P["bl_wid"]/2
zm = Z["bb1"] - P["mag_skin"] - P["mag_t"]/2
sheet("labels_BB_blanket_bottom.png", "BB  -  Blanket Piece Bottom  (goes UNDER the blanket)",
      ["Blanket bottom"],
      [("BB-1", "Fabric face (top)", (-8, Z["bb1"]), "T"),
       ("BB-D", "Alignment dot (faces BT-D)", (0, Z["bb1"] - 0.2), "T"),
       ("BB-2", "Underside (against you / sheet)", (2, Z["bb0"]), "B"),
       ("BB-3", "Left end", (-L2, 2), "L"), ("BB-M1", "Left magnet", (-mc, zm), "L"),
       ("BB-4", "Right end", (L2, 2), "R"), ("BB-M2", "Right magnet", (mc, zm), "R")],
      "Blanket bottom",
      [("BB-5", "Front side", (0, -bw), "B"), ("BB-6", "Back side", (0, bw), "T"),
       ("BB-M1", "Left magnet", (-mc, 0), "L"), ("BB-M2", "Right magnet", (mc, 0), "R")],
      [-mc, mc])

# ------------------------------------------------------------------ Blanket top (BT)
sheet("labels_BT_blanket_top.png", "BT  -  Blanket Piece Top  (goes ON TOP of the blanket)",
      ["Blanket top"],
      [("BT-2", "Top face (sits inside tray HB-1)", (4, Z["bt1"]), "T"),
       ("BT-1", "Fabric face (bottom)", (-8, Z["bt0"]), "B"),
       ("BT-D", "Alignment dot (faces BB-D)", (0, Z["bt0"] + 0.2), "B"),
       ("BT-3", "Left end", (-L2, Z["bt0"]+2), "L"), ("BT-M1", "Left magnets (2 stacked)", (-mc, Z["bt0"]+3.6), "L"),
       ("BT-M3", "Middle magnet", (-3, Z["bt1"]-2.1), "T"),
       ("BT-4", "Right end", (L2, Z["bt0"]+2), "R"), ("BT-M2", "Right magnets (2 stacked)", (mc, Z["bt0"]+3.6), "R")],
      "Blanket top",
      [("BT-5", "Front side", (0, -bw), "B"), ("BT-6", "Back side", (0, bw), "T"),
       ("BT-M1", "Left magnets", (-mc, 0), "L"), ("BT-M2", "Right magnets", (mc, 0), "R"),
       ("BT-M3", "Middle magnet", (4, -4), "B")],
      [-mc, 0, mc])

# ------------------------------------------------------------------ Hose bottom (HB)
H2 = P["hb_len"]/2; w = P["hb_tray_wall"]; hm = P["hb_wing_mag_off"]; hw = P["hb_wid"]/2
gap_z = (Z["wing0"] + Z["tray_under"]) / 2
sheet("labels_HB_hose_bottom.png", "HB  -  Hose Piece Bottom  (tray + lower half of the hose hole)",
      ["Hose bottom"],
      [("HB-5", "Joint face (meets HT-5)", (-13, Z["joint"]), "T"),
       ("HB-2", "Hose cradle (lower half of hole H)", (0, Z["joint"] - r), "T"),
       ("HB-3", "Left wing", (-24, Z["wing0"]+0.5), "L"),
       ("HB-M1", "Left wing magnet", (-hm, Z["joint"]-2.1), "L"),
       ("HB-6", "Left gap", (-20, gap_z), "L"),
       ("HB-1", "Tray", (-15, Z["tray_under"]-2), "L"),
       ("HB-1d", "Left tray end wall", (-H2+w/2, Z["rim"]+3), "L"),
       ("HB-4", "Right wing", (24, Z["wing0"]+0.5), "R"),
       ("HB-M2", "Right wing magnet", (hm, Z["joint"]-2.1), "R"),
       ("HB-7", "Right gap", (20, gap_z), "R"),
       ("HB-1e", "Right tray end wall", (H2-w/2, Z["rim"]+3), "R"),
       ("HB-1f", "Tray rim (bottom edge of every tray wall)", (H2-w/2, Z["rim"]), "R"),
       ("HB-M3", "Middle magnet", (-3, Z["bt1"]+2.1), "B"),
       ("HB-1a", "Tray floor (touches BT-2)", (8, Z["bt1"]), "B")],
      "Hose bottom",
      [("HB-2", "Hose cradle (hose runs front to back)", (0, 0), "T"),
       ("HB-1c", "Back tray wall (underneath)", (-15, hw), "T"),
       ("HB-1b", "Front tray wall (underneath)", (15, -hw), "B"),
       ("HB-3", "Left wing", (-24, -5), "L"), ("HB-M1", "Left wing magnet", (-hm, 0), "L"),
       ("HB-4", "Right wing", (24, -5), "R"), ("HB-M2", "Right wing magnet", (hm, 0), "R")],
      [-hm, hm], top_cuts=[Z["joint"] - 2.5])

# ------------------------------------------------------------------ Hose top (HT)
T2 = P["ht_len"]/2; tm = P["ht_wing_mag_off"]; st = P["ht_skirt_t"]; tw = P["ht_wid"]/2
sheet("labels_HT_hose_top.png", "HT  -  Hose Piece Top  (upper half of the hose hole)",
      ["Hose top"],
      [("HT-1", "Arch (upper half of hole H)", (0, Z["arch_top"]), "T"),
       ("H", f"Hose hole ({2*r:.0f} mm)", (0, Z["joint"] + 3), "B"),
       ("HT-5", "Joint face (meets HB-5)", (-16, Z["joint"]), "B"),
       ("HT-2", "Left wing", (-26, Z["ht_wing_top"]), "L"), ("HT-M1", "Left magnet", (-tm, Z["joint"]+2.1), "L"),
       ("HT-4c", "Left end lip", (-T2+st/2, Z["skirt0"]+1), "L"),
       ("HT-3", "Right wing", (26, Z["ht_wing_top"]), "R"), ("HT-M2", "Right magnet", (tm, Z["joint"]+2.1), "R"),
       ("HT-4d", "Right end lip", (T2-st/2, Z["skirt0"]+1), "R")],
      "Hose top",
      [("HT-1", "Arch (hose runs front to back)", (0, 3), "T"),
       ("HT-4b", "Back lips (underneath)", (-20, tw), "T"),
       ("H-2", "Back opening of hole", (6, tw), "T"),
       ("HT-4a", "Front lips (underneath)", (-20, -tw), "B"),
       ("H-1", "Front opening of hole", (6, -tw), "B"),
       ("HT-2", "Left wing", (-27, 6), "L"), ("HT-M1", "Left magnet", (-tm, 0), "L"),
       ("HT-3", "Right wing", (27, 6), "R"), ("HT-M2", "Right magnet", (tm, 0), "R")],
      [-tm, tm], top_cuts=[Z["ht_wing_top"] + 0.6])

# ------------------------------------------------------------------ Overview
fig = plt.figure(figsize=(17, 8.5))
ax = fig.add_subplot(1, 2, 1)
front_section(ax, ["Blanket bottom", "Blanket top", "Hose bottom", "Hose top"])
ax.add_patch(Polygon([[-L2-4, Z["bb1"]], [L2+4, Z["bb1"]], [L2+4, Z["bt0"]], [-L2-4, Z["bt0"]]], fc="#cfe8cf", ec="none"))
g = geo_of(ax)
t = callouts(ax, [("HT", "Hose top", (-26, Z["ht_wing_top"]-1), "L"), ("HB", "Hose bottom", (-24, Z["wing0"]+1), "L"),
                  ("BT", "Blanket top", (-20, Z["bt0"]+4), "L"), ("BB", "Blanket bottom", (-20, Z["bb0"]+2), "L"),
                  ("H", "Hose hole", (4, Z["joint"]), "R"), ("", "blanket / sheet", (20, (Z["bb1"]+Z["bt0"])/2), "R")], g)
fit(ax, t, g)
ax.set_title("Looking from the FRONT (cut through the middle)", fontsize=12, weight="bold", loc="left")
ax.set_xlabel("◀ LEFT                    ▲ UP                    RIGHT ▶", fontsize=10, color="0.35")
a3 = fig.add_subplot(1, 2, 2, projection="3d")
draw(a3, place(0), 24, -130, "Seen from the front-right")
o = np.array([-14.0, -40.0, 0.0])          # direction arrows drawn beside the model
for txt, d in [("FRONT", (-22, 0, 0)), ("LEFT", (0, 22, 0)), ("UP", (0, 0, 22))]:
    a3.quiver(*o, *d, color="#c1121f", lw=2.5, arrow_length_ratio=0.18)
    a3.text(*(o + np.array(d) * 1.25), txt, color="#c1121f", fontsize=12, weight="bold")
fig.suptitle("Frame of reference:  BB, BT, HB, HT and hose hole H", fontsize=16, weight="bold")
plt.tight_layout(); plt.savefig("previews/labels_overview.png", dpi=90)
print("done")
