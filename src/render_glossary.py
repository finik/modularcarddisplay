import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MP
import numpy as np, deckwall as d

PC="#a89572"; PC2="#8a7a5e"; DC="#b8412e"; WC="#e0e0e0"
fig, (ax, bx_) = plt.subplots(1, 2, figsize=(15.5, 8.4), facecolor="white")
def lab(ax, xy, text, xytext, c="#222", fs=11, ha="left"):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, color=c, va="center", ha=ha,
                arrowprops=dict(arrowstyle="->", color=c, lw=1.3,
                                connectionstyle="arc3,rad=0.12"))

# ---------------- SIDE VIEW ----------------
ax.add_patch(Rectangle((-6,-12), 6, 170, fc=WC, ec="none"))
ax.text(-11, 70, "THE WALL", rotation=90, ha="center", va="center", color="#999", fontsize=10)
ax.add_patch(Rectangle((0,0), d.BACK_T, d.BACK_H["face"], fc=PC2, ec="k", lw=1))
ax.add_patch(Rectangle((d.Y0,0), d.MOD_D, d.SLAB_T, fc=PC, ec="k", lw=1))
ax.add_patch(Rectangle((d.Y0,d.SLAB_T), d.MOD_D, d.FIN_H, fc=PC, ec="k", lw=1, alpha=.6))
ax.add_patch(Rectangle((d.Y0+d.MAX_DECK_D,d.SLAB_T), d.LIP_T, d.LIP_H,
                       fc="#6d5d42", ec="k", lw=1))
ax.add_patch(Rectangle((d.Y0+1, d.SLAB_T), d.DECK_D, d.DECK_H, fc=DC, ec="k", lw=1, alpha=.9))
ax.text(d.Y0+1+d.DECK_D/2, 60, "a deck", ha="center", color="white", fontsize=11, rotation=90)
z2=d.ROWP["face"]
ax.add_patch(Rectangle((0,z2), d.BACK_T, 30, fc=PC2, ec="k", lw=1))
ax.add_patch(Rectangle((d.Y0,z2), d.MOD_D, d.SLAB_T, fc=PC, ec="k", lw=1))

lab(ax,(d.Y0+d.MOD_D*0.55, z2+1.5),
    "the NEXT ROW UP.\nIts flat underside is the ceiling\nthat keeps this deck in.", (46, 118), c="#555")
lab(ax,(d.BACK_T/2, 26),
    "BACKPLATE\nthe flat plate against the wall.\nThe tape sticks to this.", (46, 88))
lab(ax,(d.YMID-1.2, d.SLAB_T+d.LIP_H/2),
    "LIP\na ridge along the front edge so a\nface-out deck cannot tip forward.", (46, 58))
lab(ax,(d.Y0+d.MOD_D*0.55, d.SLAB_T+d.FIN_H*0.55),
    "FIN\na thin wall beside the deck. One each\nside. Stops it sliding sideways.\n(we are cut straight through one here)", (46, 26))
lab(ax,(d.Y0+d.MOD_D*0.35, d.SLAB_T/2),
    "SLAB\nthe shelf the deck stands on.", (46, -4))
ax.annotate("", xy=(0,-14), xytext=(d.YMID,-14),
            arrowprops=dict(arrowstyle="<->", color="#c0392b", lw=1.3))
ax.text(d.YMID/2, -18.5, f"{d.YMID:.0f} mm out from the wall", ha="center", color="#c0392b", fontsize=10)
ax.set_xlim(-18, 190); ax.set_ylim(-24, z2+40); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("SIDE VIEW, sliced in half — a face-out piece", fontsize=12.5)

# ---------------- PLAN VIEW ----------------
k="spine"; w=d.WIDTH[k]; p=d.PITCH[k]
bx_.add_patch(Rectangle((-34,0), 30, d.BACK_T, fc=WC, ec="none"))
bx_.text(-19, -6, "wall", ha="center", color="#999", fontsize=10)
for mo in range(2):
    ox=mo*w
    bx_.add_patch(Rectangle((ox,0), w, d.BACK_T, fc=PC2, ec="#444", lw=.9))
    for i in range(2):
        cx=ox+i*p
        x0=max(cx-d.FIN_T/2, ox); x1=min(cx+d.FIN_T/2, ox+w)
        bx_.add_patch(Rectangle((x0,d.Y0), x1-x0, d.MOD_D, fc=PC, ec="#444", lw=.9))
    bx_.add_patch(Rectangle((ox+w/2-d.DECK_D/2, d.Y0+1), d.DECK_D, d.DECK_W,
                            fc=DC, ec="k", lw=.8, alpha=.85))
bx_.add_patch(Rectangle((w, 0), d.LAP_X, d.BACK_T/2, fc="#c0392b", ec="k", lw=1, alpha=.55))
bx_.plot([w,w],[-6,d.YMID+3], color="#c0392b", ls="--", lw=1.3)
bx_.text(w, d.Y0+d.DECK_W+26, "two pieces butted together", ha="center", fontsize=10, color="#c0392b")

lab(bx_,(w/2-d.DECK_D/2-1.2, d.Y0+14),
    "FIN, seen from above.\nIt is a wall standing on the slab,\nrunning out away from the wall.", (-52, 62), ha="left")
bx_.annotate("", xy=(w/2-d.DECK_D/2, d.Y0+7), xytext=(w/2+d.DECK_D/2, d.Y0+7),
             arrowprops=dict(arrowstyle="<->", color="#c0392b", lw=1.3))
lab(bx_,(w/2, d.Y0+7), "SLOT — the gap between two fins,\nwhere a deck drops in", (w+30, 30), c="#c0392b")
lab(bx_,(w+d.LAP_X/2, d.BACK_T/4),
    "LAP — the back half of the plate steps\npast the joint and the neighbour is notched\nto receive it. Slides down from above and\nholds the row flat against the wall.",
    (w+30, -30), c="#c0392b")
bx_.text(w, d.Y0+d.DECK_W+9,
         "these decks stand edge-on, so most of each one\nhangs in mid air past the end of the piece",
         ha="center", fontsize=10, color="#555")
bx_.set_xlim(-62, w*2+130); bx_.set_ylim(-44, d.Y0+d.DECK_W+34)
bx_.set_aspect("equal"); bx_.axis("off")
bx_.set_title("VIEW FROM ABOVE — two spine-out pieces", fontsize=12.5)

plt.tight_layout()
plt.savefig("docs/parts_explained.png", dpi=140, facecolor="white", bbox_inches="tight")
print("ok")
