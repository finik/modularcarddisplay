import os, numpy as np, trimesh, deckwall as d

EXP = [
 ("A_same_face",      ["face","face"],                       "two face-out"),
 ("B_same_spine",     ["spine"]*4,                           "four spine-out"),
 ("C_same_ang30a",    ["ang30_a"]*3,                         "three ang30_a"),
 ("D_chevron30",      ["ang30_a","ang30_b","ang30_a","ang30_b"], "ang30 a/b alternating"),
 ("E_two_angles",     ["ang30_a","ang22_a","ang30_a"],       "30 next to 22"),
 ("F_face_spine",     ["face","spine","spine","face"],       "face next to spine"),
 ("G_all_types",      ["face","ang30_a","ang30_b","ang22_a","spine","spine"], "one of everything"),
]
STACK = ["spine","ang30_a","ang22_b","face"]
import pathlib
OUT=str(pathlib.Path(__file__).resolve().parent.parent / "assemblies")

def build(seq):
    parts=[]; x=0.0; spans=[]
    for k in seq:
        m=d.piece(k).copy(); m.apply_translation([x,0,0]); parts.append(m)
        spans.append((k,x,d.WIDTH[k])); x+=d.WIDTH[k]
    return parts, spans, x

def pair_clash(parts):
    tot=0.0
    for i in range(len(parts)-1):
        r=trimesh.boolean.intersection([parts[i],parts[i+1]],engine="manifold")
        tot += 0.0 if r.is_empty else r.volume
    return tot

def key_gap(spans):
    """tongue of piece i vs socket of piece i+1: nominal clearance."""
    return d.TONGUE_C

print("horizontal experiments\n")
rows=[]
for name,seq,desc in EXP:
    parts,spans,W = build(seq)
    cl = pair_clash(parts)
    merged = trimesh.boolean.union(parts, engine="manifold")
    merged.export(f"{OUT}/{name}.stl")
    ok = cl < 0.01 and merged.is_watertight
    print(f"  {name:16s} {desc:26s} width {W:7.2f} | clash {cl:5.2f} mm3 | "
          f"watertight {merged.is_watertight} | {'FITS' if ok else 'FAILS'}")
    rows.append((name,seq,desc,W))

print("\nvertical experiment (rows stacked, each row's ceiling is the row above)")
parts=[]; z=0.0; info=[]
for k in STACK:
    n = max(1,int(round(140/d.WIDTH[k])))
    for i in range(n):
        m=d.piece(k).copy(); m.apply_translation([i*d.WIDTH[k],0,z]); parts.append(m)
    info.append((k,z,n)); z += d.ROWP[k]
nc = int(np.ceil(max(n_*d.WIDTH[k_] for k_,_,n_ in info)/d.CLOSER_W))
for i in range(nc):
    m=d.closer_installed().copy(); m.apply_translation([i*d.CLOSER_W,0,z]); parts.append(m)
cl=0.0
for i in range(len(parts)):
    for j in range(i+1,len(parts)):
        if (parts[i].bounds[0] > parts[j].bounds[1]).any() or \
           (parts[j].bounds[0] > parts[i].bounds[1]).any(): continue
        r=trimesh.boolean.intersection([parts[i],parts[j]],engine="manifold")
        cl += 0.0 if r.is_empty else r.volume
st=trimesh.boolean.union(parts,engine="manifold")
st.export(f"{OUT}/H_stack_mixed.stl")
print(f"  H_stack_mixed    {' / '.join(STACK)} + closer | height {z+d.SLAB_T:.0f} mm | "
      f"clash {cl:5.2f} mm3 | {'FITS' if cl<0.01 else 'FAILS'}")
