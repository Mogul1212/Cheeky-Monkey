"""Render the 4 pieces assembled (in-use orientation) and exploded."""
import trimesh, numpy as np, matplotlib, sys
from hose_anchor import P, hose_r, ht_joint_z
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from trimesh.transformations import rotation_matrix as R, translation_matrix as T

FABRIC = 2.0  # blanket thickness between the blanket pieces
def load(n): return trimesh.load(f"out/{n}.stl")
def place(explode=0.0):
    bb = load("Blanket_Piece_Bottom"); bt = load("Blanket_Piece_Top")
    hb = load("Hose_Piece_Bottom"); ht = load("Hose_Piece_Top")
    # blanket pieces: local X (thickness) -> world Z, local Z (width) -> world X
    rot = R(np.pi/2, [0,1,0])  # x->-z, z->x
    for m in (bb, bt):
        m.apply_transform(rot)
        m.apply_translation([-m.bounds[0][0]-m.extents[0]/2, 0, 0])
    # rot maps x->-z, so flip so the local x=0 (fabric face) is at the bottom for bt
    bt.apply_transform(R(np.pi,[1,0,0]) @ R(np.pi,[0,0,1]))  # keep Y/X, flip Z
    bb.apply_translation([0,0,-bb.bounds[0][2]])
    bt.apply_translation([0,0,-bt.bounds[0][2] + bb.bounds[1][2] + FABRIC + explode*0.6])
    # hose bottom upside down, tray floor resting on blanket top
    floor_local = max(P["hb_tray_z"], hose_r(P) + 1.0) + P["hb_tray_floor_gap"]
    hb.apply_transform(R(np.pi,[0,1,0]))
    hb.apply_translation([0,0, bt.bounds[1][2] + floor_local + explode])
    # hose top: joint face (local z=skirt height) on hose-bottom joint face (local z=0 -> top)
    ht.apply_translation([0,0, bt.bounds[1][2] + floor_local - ht_joint_z(P) + explode*2.2])
    return [(bb,"#8d99ae","Blanket bottom"),(bt,"#4f6d7a","Blanket top"),
            (hb,"#e07a5f","Hose bottom"),(ht,"#f2cc8f","Hose top")]

def shade(m, color):
    from matplotlib.colors import to_rgb
    n = m.face_normals; L = np.array([0.4,-0.6,0.7]); L/=np.linalg.norm(L)
    k = np.clip(n@L,0,1)*0.65+0.35
    return np.clip(np.outer(k, to_rgb(color)),0,1)

def draw(ax, parts, elev, azim, title):
    allv=np.vstack([m.vertices for m,_,_ in parts])
    for m,c,_ in parts:
        ax.add_collection3d(Poly3DCollection(m.vertices[m.faces], facecolors=shade(m,c), edgecolor="none"))
    c=(allv.min(0)+allv.max(0))/2; r=(allv.max(0)-allv.min(0)).max()/2
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
    ax.set_box_aspect((1,1,1)); ax.view_init(elev,azim); ax.set_axis_off(); ax.set_title(title, fontsize=11)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv)>1 else "previews/assembly.png"
    fig = plt.figure(figsize=(16,11))
    a = place(0); e = place(30)
    draw(fig.add_subplot(2,2,1,projection="3d"), a, 22, -50, "Assembled")
    draw(fig.add_subplot(2,2,2,projection="3d"), a, 0, 0.01, "Assembled - looking down the hose")
    draw(fig.add_subplot(2,2,3,projection="3d"), e, 18, -50, "Exploded")
    draw(fig.add_subplot(2,2,4,projection="3d"), a, 20, 140, "Assembled - other side")
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=c,label=l) for _,c,l in a], loc="lower center", ncol=4, fontsize=12)
    plt.tight_layout(); plt.savefig(out, dpi=110)
    print("saved", out)
