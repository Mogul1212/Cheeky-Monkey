"""Where each piece needs support when printed ON ITS SIDE. Red = needs support (overhang > 45 deg)."""
import trimesh, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from trimesh.transformations import rotation_matrix as R

PIECES = {   # how each piece lies on its side (rotation from the file's orientation)
    "Blanket_Piece_Bottom": ("BB on its front side", np.eye(4)),
    "Blanket_Piece_Top":    ("BT on its front side", np.eye(4)),
    "Hose_Piece_Bottom":    ("HB on its side, hose hole pointing up", R(np.pi/2, [0, 1, 0])),
    "Hose_Piece_Top":       ("HT on its side, hose hole pointing up", R(np.pi/2, [0, 1, 0])),
}
COL = dict(Blanket_Piece_Bottom=(.55,.6,.68), Blanket_Piece_Top=(.31,.43,.48),
           Hose_Piece_Bottom=(.88,.48,.37), Hose_Piece_Top=(.95,.8,.56))

def analyse(name, rot):
    m = trimesh.load(f"out/{name}.stl"); m.apply_transform(rot); m.apply_translation(-m.bounds[0])
    bodies = sorted(m.split(only_watertight=False), key=lambda b: -b.area)
    outer = bodies[0]                       # pockets are separate inner shells: the magnet fills them
    n, c = outer.face_normals, outer.triangles_center
    over = (n[:, 2] < -np.cos(np.radians(45))) & (c[:, 2] > 0.3)
    regions = []
    if over.any():
        sub = outer.submesh([np.where(over)[0]], append=True)
        for comp in sub.split(only_watertight=False):
            if comp.area > 3:
                regions.append((comp.area, comp.bounds))
    return m, outer, over, regions

fig = plt.figure(figsize=(16, 13))
for i, (name, (title, rot)) in enumerate(PIECES.items()):
    m, outer, over, regions = analyse(name, rot)
    print(f"{title}: height {m.extents[2]:.1f} mm")
    for a, b in regions:
        print(f"   needs support: {a:6.0f} mm2 at height {b[0][2]:.1f}-{b[1][2]:.1f} mm, "
              f"x {b[0][0]:.1f}-{b[1][0]:.1f}, y {b[0][1]:.1f}-{b[1][1]:.1f}")
    if not regions: print("   no supports needed")
    k = np.clip(outer.face_normals @ np.array([0.4, -0.6, 0.7]), 0, 1) * 0.6 + 0.4
    col = np.outer(k, COL[name]); col[over] = [0.85, 0.1, 0.1]
    for j, (e, az) in enumerate([(25, -55), (-30, -55)]):
        ax = fig.add_subplot(4, 2, 2*i + j + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(outer.vertices[outer.faces], facecolors=col, edgecolor="none"))
        cc = outer.bounds.mean(0); r = outer.extents.max() / 2
        ax.set_xlim(cc[0]-r, cc[0]+r); ax.set_ylim(cc[1]-r, cc[1]+r); ax.set_zlim(cc[2]-r, cc[2]+r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(e, az); ax.set_axis_off()
        ax.set_title(title + ("  (from above)" if j == 0 else "  (from below)"), fontsize=10)
fig.suptitle("Printing on the side: red = needs support", fontsize=15, weight="bold")
plt.tight_layout(); plt.savefig("previews/supports_on_side.png", dpi=85)
