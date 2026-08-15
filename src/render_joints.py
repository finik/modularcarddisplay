import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
import numpy as np, deckwall as d

T, L, C = d.BACK_T, d.LAP_X, d.LAP_C
A="#b8412e"; B="#2f6f7d"
fig, axes = plt.subplots(1, 3, figsize=(15, 5.6), facecolor="white")

def draw(ax, polyA, polyB, title, note):
    ax.add_patch(MP(polyA, closed=True, fc=A, ec="k", lw=1.1, alpha=.85))
    ax.add_patch(MP(polyB, closed=True, fc=B, ec="k", lw=1.1, alpha=.85))
    ax.plot([0,0], [-2.5, T+2.5], color="#555", ls="--", lw=1.1)
    ax.text(0, T+3.2, "joint line", ha="center", fontsize=9.5, color="#555")
    ax.annotate("", xy=(-13,0), xytext=(-13,T),
                arrowprops=dict(arrowstyle="<->", color="#c0392b", lw=1.1))
    ax.text(-13.8, T/2, f"{T:.0f} mm\nplate", ha="right", va="center",
            fontsize=9.5, color="#c0392b")
    ax.text(-11, -2.0, "WALL SIDE", fontsize=9, color="#999")
    ax.text(-11, T+1.2, "deck side", fontsize=9, color="#999")
    ax.text(-8, T+4.6, "A", fontsize=12, color=A, weight="bold")
    ax.text( 8, T+4.6, "B", fontsize=12, color=B, weight="bold")
    ax.set_xlim(-16, 16); ax.set_ylim(-4.2, T+6.5)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=11, pad=2)
    ax.text(0, -3.9, note, ha="center", fontsize=9.5, color="#444")

# LAP -- back half steps past the joint
draw(axes[0],
     [(-14,0),(L,0),(L,T/2),(0,T/2),(0,T),(-14,T)],
     [(L+C,0),(14,0),(14,T),(0,T),(0,T/2+C),(L+C,T/2+C)],
     "LAP", "slides down vertically; holds the row flush.\n2 + 2 mm, both printable")
# SCARF -- 45 deg mitre
draw(axes[1],
     [(-14,0),(T,0),(0,T),(-14,T)],
     [(T+C,0),(14,0),(14,T),(C,T)],
     "SCARF (45 deg)", "no lock, but self-centring and no\nstraight gap. Tip feathers to nothing.")
# NONE
draw(axes[2],
     [(-14,0),(0,0),(0,T),(-14,T)],
     [(0,0),(14,0),(14,T),(0,T)],
     "NONE", "square butt")
fig.suptitle("plan view through the backplate, looking down — how two pieces meet",
             fontsize=12, y=1.0)
plt.tight_layout()
plt.savefig("docs/joint_options.png", dpi=150, facecolor="white", bbox_inches="tight")
print("ok")
