import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, trimesh, deckwall as d
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from experiments import EXP, STACK

L=np.array([0.42,-0.82,0.4]); L/=np.linalg.norm(L)
def cam(el,az):
    e,a=np.radians(el),np.radians(az); return (np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e))
class S:
    def __init__(s): s.t=[]; s.c=[]
    def add(s,m,c,off=(0,0,0)):
        m=m.copy(); m.apply_translation(off)
        sh=np.clip(m.face_normals@L,0,1)*0.5+0.5
        b=np.array(matplotlib.colors.to_rgb(c))
        s.t.append(m.triangles); s.c.append(np.clip(b[None,:]*sh[:,None],0,1))
    def flush(s,ax,v):
        t=np.vstack(s.t); c=np.vstack(s.c); o=np.argsort(t.mean(axis=1)@np.array(v))
        ax.add_collection3d(Poly3DCollection(t[o],facecolors=c[o],edgecolors='none',
                                             zsort='min',sort_zpos=None))
RZ=lambda a: trimesh.transformations.rotation_matrix(np.radians(a),[0,0,1])
PC="#9a8a6c"; CC="#6b5c46"
DKS=["#b8412e","#2f6f7d","#c9a227","#5a4a6b","#3f7a52","#a03c5e","#7d4a2e","#2f7d6a"]
CACHE={k:d.piece(k) for k in d.KINDS}

def deck(k,x0,z):
    m=trimesh.creation.box(extents=[d.DECK_W,d.DECK_D,d.DECK_H]); th=d.KINDS[k]
    cx=x0+d.WIDTH[k]/2
    if th is None: m.apply_translation([cx,d.Y0+d.DECK_D/2,z+d.DECK_H/2])
    else:
        s=abs(np.sin(np.radians(th)))
        m.apply_transform(RZ(th)); m.apply_translation([cx,d.Y0+d.DECK_W*s/2,z+d.DECK_H/2])
    return m

fig=plt.figure(figsize=(15,11.5),facecolor="white")
for i,(name,seq,desc) in enumerate(EXP):
    ax=fig.add_subplot(4,2,i+1,projection='3d'); sc=S(); x=0.0
    for j,k in enumerate(seq):
        sc.add(CACHE[k],PC,(x,0,0)); sc.add(deck(k,x,d.SLAB_T),DKS[j%len(DKS)])
        x+=d.WIDTH[k]
    el,az=16,66; sc.flush(ax,cam(el,az))
    ax.set_title(f"{name[0]}. {desc}   ({x:.0f} mm)",fontsize=9.5,color="#333",pad=0)
    R=max(x,120)*2.0; cx,cy,cz=x/2,20,45
    ax.set_xlim(cx-R/2,cx+R/2);ax.set_ylim(cy-R/2,cy+R/2);ax.set_zlim(cz-R/2,cz+R/2)
    ax.set_box_aspect((1,1,1));ax.view_init(elev=el,azim=az);ax.set_axis_off()

ax=fig.add_subplot(4,2,8,projection='3d'); sc=S(); z=0.0; wmax=0
for ri,k in enumerate(STACK):
    n=max(1,int(round(140/d.WIDTH[k])))
    for i in range(n):
        sc.add(CACHE[k],PC,(i*d.WIDTH[k],0,z)); sc.add(deck(k,i*d.WIDTH[k],z+d.SLAB_T),
                                                       DKS[(i+ri*3)%len(DKS)])
    wmax=max(wmax,n*d.WIDTH[k]); z+=d.ROWP[k]
for i in range(int(np.ceil(wmax/d.CLOSER_W))): sc.add(d.closer_installed(),CC,(i*d.CLOSER_W,0,z))
el,az=14,66; sc.flush(ax,cam(el,az))
ax.set_title(f"H. stacked rows + closer  ({wmax:.0f} x {z+d.SLAB_T:.0f} mm)",fontsize=9.5,pad=0)
R=560; ax.set_xlim(wmax/2-R/2,wmax/2+R/2);ax.set_ylim(20-R/2,20+R/2);ax.set_zlim(z/2-R/2,z/2+R/2)
ax.set_box_aspect((1,1,1));ax.view_init(elev=el,azim=az);ax.set_axis_off()

plt.tight_layout()
plt.savefig("docs/interconnect_tests.png",dpi=118,facecolor="white",bbox_inches="tight")
print("ok")
