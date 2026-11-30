"""Side-on cut through HB and HT as they sit on the bed when printed on their side.
Red hatched = where supports go (found by casting rays down from every overhang)."""
import trimesh, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from trimesh.transformations import rotation_matrix as R

def prep(name):
    m = trimesh.load(f"out/{name}.stl"); m.apply_transform(R(np.pi/2, [0, 1, 0])); m.apply_translation(-m.bounds[0])
    return m

def support_columns(m):
    outer = sorted(m.split(only_watertight=False), key=lambda b: -b.area)[0]
    n, c = outer.face_normals, outer.triangles_center
    over = (n[:, 2] < -np.cos(np.radians(45))) & (c[:, 2] > 1.0)
    starts = c[over] - [0, 0, 0.01]
    hits, idx_ray, _ = m.ray.intersects_location(starts, np.tile([0, 0, -1.0], (len(starts), 1)), multiple_hits=False)
    bottom = np.zeros(len(starts)); bottom[idx_ray] = hits[:, 2]
    return starts, bottom

fig, axs = plt.subplots(1, 2, figsize=(16, 7.5))
for ax, (name, title, ycut, col) in zip(axs, [
        ("Hose_Piece_Bottom", "HB on its side (hose hole pointing up), cut through a wing", 45.0, "#e07a5f"),
        ("Hose_Piece_Top",    "HT on its side (hose hole pointing up), cut through a wing", 10.0, "#f2cc8f")]):
    m = prep(name)
    starts, bottom = support_columns(m)
    s = m.section(plane_origin=[0, ycut, 0], plane_normal=[0, 1, 0])
    from shapely.geometry import Polygon as SP
    polys = [q[:, [0, 2]] for q in s.discrete]
    shp = [SP(q).buffer(0) for q in polys]
    for i, q in enumerate(polys):          # a loop inside another loop is a magnet pocket
        hole = any(j != i and shp[j].area > shp[i].area and shp[j].contains(shp[i]) for j in range(len(shp)))
        ax.add_patch(Polygon(q, closed=True, fc="white" if hole else col, ec="k", lw=0.8,
                             hatch="////" if hole else None, zorder=3 if hole else 1))
    # exact supports in this cut: cast rays straight down; below every downward-facing
    # overhang surface, support runs to the next surface underneath (or the build plate)
    outer = sorted(m.split(only_watertight=False), key=lambda b_: -b_.area)[0]   # pockets hold magnets: ignore
    xs = np.arange(0.1, m.extents[0], 0.1)
    bars = []
    for x in xs:
        locs, _, tri = outer.ray.intersects_location([[x, ycut, m.extents[2] + 5]], [[0, 0, -1.0]], multiple_hits=True)
        if len(locs) == 0: continue
        order = np.argsort(-locs[:, 2]); zs = locs[order, 2]; nz = outer.face_normals[tri[order], 2]
        for k in range(len(zs)):
            if nz[k] < -np.cos(np.radians(45)) and zs[k] > 1.0:
                below = zs[k+1] if k + 1 < len(zs) else 0.0
                if zs[k] - below > 0.3: bars.append((x, below, zs[k]))
    for x, b0, b1 in bars:
        ax.add_patch(Polygon([[x-0.05, b0], [x+0.05, b0], [x+0.05, b1], [x-0.05, b1]], closed=True,
                             fc=(1, .8, .8), ec="none"))
    if bars:
        bx = np.array(bars); xm = bx[:, 0].mean(); zm = (bx[:, 1].mean() + bx[:, 2].mean()) / 2
        ax.annotate("SUPPORT HERE", (xm, zm), (m.extents[0] + 4, zm), color="#c1121f", weight="bold",
                    va="center", arrowprops=dict(arrowstyle="->", color="#c1121f", lw=1.5))
    ax.axhline(0, color="k", lw=3); ax.text(0, -1.6, "build plate", fontsize=9)
    ax.set_aspect("equal"); ax.set_xlim(-4, m.extents[0] + 22); ax.set_ylim(-4, m.extents[2] + 4)
    ax.set_title(title, fontsize=12, weight="bold"); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle("Cut through each piece as it sits on the bed  -  red = supports", fontsize=14, weight="bold")
plt.tight_layout(); plt.savefig("previews/supports_on_side_cut.png", dpi=90)
print("ok")
