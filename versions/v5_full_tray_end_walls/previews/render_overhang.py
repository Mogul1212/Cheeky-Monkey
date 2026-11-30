"""Show where the hose bottom needs support when printed on its side (hose hole pointing up)."""
import trimesh, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from trimesh.transformations import rotation_matrix as R
m = trimesh.load("out/Hose_Piece_Bottom.stl"); m.apply_transform(R(np.pi/2,[0,1,0])); m.apply_translation([0,0,-m.bounds[0][2]])
n=m.face_normals; c=m.triangles_center
over=(n[:,2]<-np.cos(np.radians(50)))&(c[:,2]>2)&(c[:,2]>m.bounds[1][2]-3)
k=np.clip(n@np.array([0.4,-0.6,0.7]),0,1)*0.6+0.4
col=np.outer(k,[0.88,0.48,0.37]); col[over]=[0.85,0.1,0.1]
fig=plt.figure(figsize=(14,6))
for i,(e,a,t) in enumerate([(30,-60,"On its side, hole up - from above"),(-35,-60,"Same, from underneath (red = needs support)")]):
    ax=fig.add_subplot(1,2,i+1,projection="3d")
    ax.add_collection3d(Poly3DCollection(m.vertices[m.faces],facecolors=col,edgecolor="none"))
    cc=m.bounds.mean(0); r=m.extents.max()/2
    ax.set_xlim(cc[0]-r,cc[0]+r);ax.set_ylim(cc[1]-r,cc[1]+r);ax.set_zlim(cc[2]-r,cc[2]+r)
    ax.set_box_aspect((1,1,1));ax.view_init(e,a);ax.set_axis_off();ax.set_title(t)
plt.tight_layout();plt.savefig("previews/overhang_on_side.png",dpi=100)
