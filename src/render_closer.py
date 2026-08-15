import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np, deckwall as d

PC="#a89572"; PC2="#8a7a5e"; CL="#6d5d42"; DC="#b8412e"
fig, (ax, bx_) = plt.subplots(1, 2, figsize=(13.5, 7.6), facecolor="white")
H = d.BACK_H["face"]; DROP = d.CLOSER_DROP

# ---- as printed ----
ax.add_patch(Rectangle((d.Y0,0), d.MOD_D, d.SLAB_T, fc=PC, ec="k", lw=1))
ax.add_patch(Rectangle((0,0), d.Y0, d.SLAB_T, fc=CL, ec="k", lw=1))
ax.add_patch(Rectangle((0,d.SLAB_T), d.BACK_T/2, DROP, fc=CL, ec="k", lw=1))
ax.annotate("this 4 x 3 mm block is what\nwas missing — without it the plate\nand the slab are two loose parts",
            xy=(d.Y0/2, d.SLAB_T/2), xytext=(34, 26), fontsize=10, color="#c0392b",
            arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.3))
ax.text(2, DROP+10, "AS PRINTED\nslab flat on the bed,\nplate standing up\n(no overhang)",
        fontsize=10.5, color="#333")
ax.plot([-6,34],[0,0], color="#888", lw=2)
ax.text(14, -4, "print bed", ha="center", fontsize=9, color="#888")
ax.set_xlim(-8, 96); ax.set_ylim(-8, DROP+26); ax.set_aspect("equal"); ax.axis("off")

# ---- as installed ----
def wall(a): a.add_patch(Rectangle((-5,-60),5,190, fc="#e4e4e4", ec="none"))
wall(bx_)
bx_.text(-9, 40, "WALL", rotation=90, ha="center", va="center", color="#999", fontsize=9)
# top row piece: front half full height, back half rebated over the top DROP
bx_.add_patch(Rectangle((d.BACK_T/2, -46), d.BACK_T/2, H+46, fc=PC2, ec="k", lw=.9))
bx_.add_patch(Rectangle((0, -46), d.BACK_T/2, H-DROP+46, fc=PC2, ec="k", lw=.9))
bx_.add_patch(Rectangle((d.Y0, -46), d.MOD_D, d.SLAB_T, fc=PC, ec="k", lw=.9))
bx_.add_patch(Rectangle((d.Y0+1, -46+d.SLAB_T), d.DECK_D, d.DECK_H, fc=DC, ec="k", lw=.9, alpha=.85))
bx_.text(d.Y0+1+d.DECK_D/2, 20, "top row deck", ha="center", rotation=90, color="white", fontsize=9)
# closer, flipped
bx_.add_patch(Rectangle((0, H-DROP), d.BACK_T/2, DROP, fc=CL, ec="k", lw=1))
bx_.add_patch(Rectangle((0, H), d.Y0, d.SLAB_T, fc=CL, ec="k", lw=1))
bx_.add_patch(Rectangle((d.Y0, H), d.MOD_D, d.SLAB_T, fc=CL, ec="k", lw=1))
bx_.annotate("closer, turned 180°\nslab on top, plate hanging down",
             xy=(d.BACK_T/4, H-14), xytext=(40, H+4), fontsize=10.5, color=CL,
             arrowprops=dict(arrowstyle="->", color=CL, lw=1.3))
bx_.annotate(f"the two plates meet here,\nz = {H-DROP:.0f} mm — mid-deck",
             xy=(d.BACK_T/4, H-DROP), xytext=(40, H-DROP-6), fontsize=10, color="#c0392b",
             arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.3))
bx_.annotate(f"rises only {d.SLAB_T:.0f} mm\nabove the ceiling",
             xy=(d.YMID-3, H+d.SLAB_T), xytext=(40, H+26), fontsize=10, color="#333",
             arrowprops=dict(arrowstyle="->", color="#555", lw=1.2))
bx_.set_xlim(-14, 130); bx_.set_ylim(-52, H+40); bx_.set_aspect("equal"); bx_.axis("off")
bx_.set_title("AS INSTALLED", fontsize=11)
plt.tight_layout()
plt.savefig("docs/closer_explained.png", dpi=145, facecolor="white", bbox_inches="tight")
print("ok")
