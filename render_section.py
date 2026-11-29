import numpy as np, matplotlib, sys
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from render_assembly import place
parts = place(0)
fig, ax = plt.subplots(figsize=(11,8))
for m,c,l in parts:
    s = m.section(plane_origin=[0,0,0], plane_normal=[1,0,0])
    if s is None: continue
    p2, _ = s.to_2D(to_2D=np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]],float).T) if False else (None,None)
    polys = sorted((poly[:,[1,2]] for poly in s.discrete), key=lambda q: -abs((q[:-1,0]*q[1:,1]-q[1:,0]*q[:-1,1]).sum()))
    for i, yz in enumerate(polys):
        hole = i > 0 and abs((yz[:-1,0]*yz[1:,1]-yz[1:,0]*yz[:-1,1]).sum())/2 < 200
        ax.add_patch(Polygon(yz, closed=True, fc="white" if hole else c, ec="k", lw=0.6, hatch="//" if hole else None))
    ax.plot([],[],color=c,lw=8,label=l)
ax.add_patch(Polygon([[0,0]],fc="white",ec="k",hatch="//",label="Magnet pocket"))
# fabric band
bb,bt = parts[0][0], parts[1][0]
ax.axhspan(bb.bounds[1][2], bt.bounds[0][2], color="#cfe8cf", alpha=.7, label="Blanket / sheet (2 mm)")
from hose_anchor import P, hose_r, hose_r_out
r = hose_r(P)
floor_local = max(P["hb_tray_z"], r + 1.0) + P["hb_tray_floor_gap"]
joint = bt.bounds[1][2] + floor_local
ax.axhline(joint, ls=":", c="gray")
ax.text(31, joint + 0.6, "joint = centre\nof hose hole", fontsize=9, color="gray")
from matplotlib.patches import Circle
ax.add_patch(Circle((0, joint), P["hose_d"]/2, fc="none", ec="#2a9d8f", lw=1.5, ls="--"))
ax.plot([], [], c="#2a9d8f", ls="--", label=f'{P["hose_d"]:.0f} mm hose')
ax.annotate("", (-r, joint), (r, joint), arrowprops=dict(arrowstyle="<->"))
ax.text(0, joint - 2.2, f"hole {2*r:.1f} mm", ha="center", fontsize=10, weight="bold")
ax.text(0, joint + r/2, f"half in top piece", ha="center", fontsize=9)
ax.text(0, joint - r/2 - 1, f"half in bottom piece", ha="center", fontsize=9)
ax.set_aspect("equal"); ax.autoscale(); ax.margins(0.08)
ax.set_xlabel("mm"); ax.set_ylabel("mm"); ax.grid(alpha=.25)
ax.set_title("Cut through the middle (the hose runs into the page)")
ax.legend(loc="upper left", fontsize=9)
plt.tight_layout(); plt.savefig("previews/section.png", dpi=110); print("ok")
