#!/usr/bin/env python3
"""
Deck wall v8 -- one piece per row, printed as installed.

NO CAP PIECES
  A row's ceiling is the flat underside of the row above. Every piece has a
  flat bottom plane spanning the full depth, so it retains the deck below
  while holding its own. Only the topmost row needs anything extra, and that
  is a single universal `closer` strip that chains to any length.

PRINT ORIENTATION = INSTALLED ORIENTATION
  Bottom plane on the bed, building up in wall-Z. Fins then become plain
  vertical walls, so their plan angle costs nothing. Laying the part on its
  back instead makes a 35 deg fin into a 55 deg overhang -- worse the lower
  the angle -- which is why that orientation was wrong.
  The side key therefore runs the FULL height of the backplate: a vertical
  prism, no overhang. A short key would have needed support.

SPINE IS JUST ANGLED AT 90 DEG
  Same fin topology, same formula. Only face-out differs: there the fins are
  dividers perpendicular to the deck rather than spacers parallel to it.
"""
import os
import numpy as np
import trimesh
from shapely.geometry import Polygon

# ---- deck -----------------------------------------------------------------
DECK_W, DECK_H, DECK_D = 67.0, 92.0, 19.0   # tuck box outer, generous end of spec
CLEAR = 2.0
MAX_DECK_D = DECK_D + CLEAR          # thickest tuck box any flavour accepts

# ---- piece ----------------------------------------------------------------
BACK_T  = 4.0
# backplate height is now exactly one row pitch, so a row physically SITS on
# the row below and vertical position needs no measuring. The top edge of a
# finished row is one continuous ledge across its whole width, so the row above
# can be any flavour and any piece width.
WINDOW      = False   # lightening hole in the backplate. Off: it exposes
                      # bare wall between decks and costs adhesive area.
WINDOW_BORDER = 6.0   # material left around the lightening window
WINDOW_MIN_W  = 14.0  # below this the piece is too narrow to bother
FIN_T   = 2.4
FIN_H   = 12.0
SLAB_T  = 3.0
LIP_T   = 2.4        # the lip is now a plain vertical wall, not a 45 deg wedge:
LIP_H   = 3.0        # printing upright means it needs no self-supporting taper
MOD_D   = MAX_DECK_D + LIP_T
# JOINT: how neighbouring pieces meet along a row.
#   "lap"   half-lap. The back half of the plate steps past the joint line and
#           the neighbour's back half is notched to receive it. A vertical
#           prism, so it slides down from above and prints with no overhang.
#           Splits 4 mm into 2 + 2, which is printable; a dovetail is not.
#   "scarf" plain 45 deg mitre through the plate. No lock, just a longer,
#           self-centring glue line and no straight through-gap.
#   "none"  square butt.
JOINT   = "lap"
LAP_X   = 3.0        # how far the lap reaches past the joint line
LAP_C   = 0.20       # sliding clearance (also the scarf offset)
CLOSER_W    = 50.0
CLOSER_DROP = 48.0   # how far the closer's plate reaches down behind the top row
CLOSER_C    = 0.20

# Shingled rows come in MIRRORED PAIRS: same angle, opposite lean, so rows can
# alternate direction. A different angle means a whole new pair.
ANGLE_PAIRS = (30.0, 22.0)

KINDS = {"face": None}
for a in ANGLE_PAIRS:
    KINDS[f"ang{a:.0f}_a"] =  a       # leans one way
    KINDS[f"ang{a:.0f}_b"] = -a       # its mirror
KINDS["spine"] = 90.0
SLACK = {k: (3.0 if v is None else 2.0) for k, v in KINDS.items()}

Y0, YMID = BACK_T, BACK_T + MOD_D
import pathlib
OUT = str(pathlib.Path(__file__).resolve().parent.parent / "stl")

def slot(k):  return DECK_W + CLEAR if KINDS[k] is None else DECK_D + CLEAR
def sinv(k):  return 1.0 if KINDS[k] is None else abs(np.sin(np.radians(KINDS[k])))
PITCH = {k: (slot(k) + FIN_T)/sinv(k) for k in KINDS}
WIDTH = dict(PITCH)                                   # one deck per piece
ROWP  = {k: SLAB_T + DECK_H + SLACK[k] for k in KINDS}
BACK_H = dict(ROWP)

def bx(x0,x1,y0,y1,z0,z1):
    m=trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0])
    m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m

def rot_box(cx,cy,z0,z1,length,thick,deg):
    m=trimesh.creation.box(extents=[length,thick,z1-z0])
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg),[0,0,1]))
    m.apply_translation([cx,cy,(z0+z1)/2]); return m

U = lambda p: trimesh.boolean.union(p, engine="manifold")
D = lambda a,b: trimesh.boolean.difference([a]+b, engine="manifold")

def clip(parts, w, z0, z1):
    ov = DECK_W + 120
    return D(U(parts), [bx(-ov,0,   Y0-ov, YMID+ov, z0-9, z1+9),
                        bx(w, w+ov, Y0-ov, YMID+ov, z0-9, z1+9),
                        bx(-ov,w+ov, YMID,  YMID+ov, z0-9, z1+9),
                        bx(-ov,w+ov, Y0-ov, Y0,      z0-9, z1+9)])

def key(body, w, h):
    """Edge treatment. Everything here is constant in Z, so it stays a vertical
    prism: no overhang, and pieces engage by sliding down from above."""
    if JOINT == "none":
        return body
    if JOINT == "lap":
        half = BACK_T/2                       # the lap sits on the BACK half, so
        tab  = bx(w, w+LAP_X, 0, half, 0, h)  # the slab stays attached in front
        notch= bx(-0.01, LAP_X+LAP_C, -0.01, half+LAP_C, -0.01, h+0.01)
        return U([D(body, [notch]), tab])
    if JOINT == "scarf":                      # 45 deg mitre across the plate
        t, c = BACK_T, LAP_C                  # line through (w,BACK_T) and (w+t,0)
        add  = prism_xy([(w, 0), (w+t, 0), (w, t)], -0.01, h+0.01)
        cut  = prism_xy([(-1,-1), (t+c,-1), (t+c, 0), (0, t+c), (-1, t+c)],
                        -0.02, h+0.02)
        return D(U([body, add]), [cut])
    raise ValueError(JOINT)


def prism_xy(pts, z0, z1):
    m = trimesh.creation.extrude_polygon(Polygon(pts), height=(z1-z0))
    m.apply_translation([0,0,z0]); return m

def front_lip(w):
    """A low wall along the front of a face-out slab. Stands on the slab, so it
    is a vertical prism in the build direction: no taper needed, and it adds
    only its own thickness to the depth."""
    return bx(0, w, Y0+MAX_DECK_D, YMID, SLAB_T, SLAB_T+LIP_H)

def fins(k, w):
    p, th = PITCH[k], KINDS[k]
    out=[]
    for i in range(2):                      # one bay: a half-fin at each edge
        cx = i*p
        if th is None:
            out.append(bx(cx-FIN_T/2, cx+FIN_T/2, Y0, YMID, SLAB_T, SLAB_T+FIN_H))
        else:
            out.append(rot_box(cx, (Y0+YMID)/2, SLAB_T, SLAB_T+FIN_H,
                               MOD_D/sinv(k) + DECK_W + CLEAR, FIN_T, th))
    return out

def window(w, h):
    """Lightening cut in the backplate. Flat bottom, 45 deg peak on top, so the
    void never needs a bridge when the piece is printed standing up."""
    b = WINDOW_BORDER
    x0, x1 = b, w-b
    if x1 - x0 < WINDOW_MIN_W: return None
    z0 = SLAB_T + FIN_H + 6.0
    z1 = h - b
    apex = (x1-x0)*0.72          # steeper than 45 deg, so the peak is safe
    if z1 - z0 < 20.0: return None
    pts = [(x0, z0), (x1, z0), (x1, z1-apex), ((x0+x1)/2, z1), (x0, z1-apex)]
    m = trimesh.creation.extrude_polygon(Polygon(pts), height=BACK_T+2)
    m.apply_transform(np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]], float))
    m.apply_translation([0, -1, 0])
    return m

def piece(k):
    w, h = WIDTH[k], BACK_H[k]
    front = [bx(0, w, Y0, YMID, 0, SLAB_T)] + fins(k, w)
    if KINDS[k] is None:
        front.append(front_lip(w))
    body = U([bx(0, w, 0, Y0, 0, h), clip(front, w, 0, SLAB_T+FIN_H)])
    win = window(w, h) if WINDOW else None
    if win is not None:
        body = D(body, [win])
    body = key(body, w, h)
    # Rebate the BACK half of the plate over the top CLOSER_DROP mm. Cut AFTER
    # the joint, or the lap tab refills it. Normally unused and hidden behind
    # the deck; on the top row the closer's plate drops into it. The front half
    # stays full, so the row above still lands on a solid ledge.
    return D(body, [bx(-1, w+LAP_X+1, -0.01, BACK_T/2 + CLOSER_C,
                       h - CLOSER_DROP, h + 1)])

def closer():
    """Ceiling for the topmost row, modelled AS PRINTED: slab flat on the bed,
    plate rising off it as a vertical wall -- no overhang. It is turned 180 deg
    about the depth axis when installed, so the slab ends up on top and the
    plate hangs down behind the top row's decks, into their rebate."""
    body = U([bx(0, CLOSER_W, Y0, YMID, 0, SLAB_T),          # the ceiling slab
              bx(0, CLOSER_W, 0, Y0,   0, SLAB_T),            # ties slab to plate
              bx(0, CLOSER_W, 0, BACK_T/2, 0, SLAB_T + CLOSER_DROP)])  # descends
    return key(body, CLOSER_W, SLAB_T + CLOSER_DROP)


def closer_installed():
    """The same part, rotated the way it goes on the wall."""
    # z -> SLAB_T - z : slab stays at 0..SLAB_T (underside = the ceiling),
    # plate swings from above the slab to below it.
    m = closer()
    m.apply_transform(trimesh.transformations.rotation_matrix(
        np.pi, [0,1,0], [CLOSER_W/2, 0, SLAB_T/2]))
    return m


def stack_gap(k_below, k_above):
    """A piece sits on the flat top edge of the row below. Returns the mismatch
    between where the deck ceiling ends up and where it should be."""
    return (BACK_H[k_below]) - ROWP[k_below]

# ---- checks ---------------------------------------------------------------
def overhang(m):
    """Build direction is +Z (installed orientation)."""
    n,c = m.face_normals, m.triangles_center
    dn = (n[:,2] < -0.05) & (c[:,2] > 0.4)
    if not dn.any(): return 0.0, 0.0
    ang = float(np.degrees(np.arcsin(np.clip(-n[dn,2],0,1))).max())
    ce = (n[:,2] < -0.90) & (c[:,2] > 0.4)
    if not ce.any(): return ang, 0.0
    t = m.triangles[ce]
    sp = np.minimum(np.abs(t[:,:,0].max(axis=1)-t[:,:,0].min(axis=1)),
                    np.abs(t[:,:,1].max(axis=1)-t[:,:,1].min(axis=1)))
    return ang, float(sp.max())

def visible(k):
    th = KINDS[k]
    if th is None: return 1.0, DECK_W
    s,c = abs(np.sin(np.radians(th))), abs(np.cos(np.radians(th)))
    if c < 1e-6: return 0.0, 0.0
    v = PITCH[k] - DECK_D*s
    return v/(DECK_W*c), v/c

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(f"deck envelope {DECK_W:.0f} w x {DECK_H:.0f} h x {DECK_D:.0f} d mm")
    print(f"depth from wall {YMID:.1f} mm | takes a tuck box up to {MAX_DECK_D:.0f} mm thick")
    print("  clear vertical opening per row (deck height that will fit):")
    for k in KINDS:
        print(f"    {k:9s} {BACK_H[k]-SLAB_T:5.1f} mm  (row pitch {ROWP[k]:.0f} - slab {SLAB_T:.0f})")
    print(f"no cap pieces: the row above is the ceiling\n")
    for k in KINDS:
        f,mm = visible(k)
        lean = "" if KINDS[k] is None else f" {KINDS[k]:+.0f} deg"
        vis = "edge on" if abs(KINDS[k] or 0)==90 else f"{mm:4.1f} mm of {DECK_W:.0f} = {f*100:3.0f}%"
        print(f"  {k:9s}{lean:9s} width {WIDTH[k]:6.2f} | row pitch {ROWP[k]:5.1f} = piece height | face seen: {vis}")

    print("\n  seam check: 3 pieces in a row. A shingled fin crossed by a")
    print("  horizontal line reads FIN_T/sin(angle) wide, not FIN_T.")
    for k in KINDS:
        w = WIDTH[k]; a = piece(k)
        chord = FIN_T/sinv(k)
        row = U([(lambda m: (m.apply_translation([i*w,0,0]), m)[1])(a.copy())
                 for i in range(3)])
        clash = 0.0
        for i in range(2):
            p1=a.copy(); p1.apply_translation([i*w,0,0])
            p2=a.copy(); p2.apply_translation([(i+1)*w,0,0])
            r=trimesh.boolean.intersection([p1,p2],engine="manifold")
            clash += 0.0 if r.is_empty else r.volume
        step=0.05
        xs=np.arange(-2.0, 3*w+2.0, step)
        ins=row.contains(np.c_[xs, np.full(xs.size, Y0+MOD_D*0.5),
                                   np.full(xs.size, SLAB_T+FIN_H*0.5)])
        def runs(mask):
            out=[]; st=None
            for x,v in zip(xs,mask):
                if v and st is None: st=x
                elif not v and st is not None: out.append((st,x-st)); st=None
            return out
        m0 = chord + 0.5                       # ignore the outer half-fins
        fin = np.array([r[1] for r in runs(ins)      if r[0]>m0 and r[0]+r[1]<3*w-m0])
        slot= np.array([r[1] for r in runs(~np.array(ins)) if r[0]>m0 and r[0]+r[1]<3*w-m0])
        ctr = np.array([r[0]+r[1]/2 for r in runs(~np.array(ins))
                        if r[0]>m0 and r[0]+r[1]<3*w-m0])
        pt  = np.diff(ctr)
        ok = (clash<0.01 and (fin.size==0 or abs(fin-chord).max()<0.15)
              and (slot.size==0 or np.ptp(slot)<0.15)
              and (pt.size==0 or np.ptp(pt)<0.15))
        print(f"    {k:9s} clash {clash:4.2f} | seam fins "
              f"{fin.min() if fin.size else 0:5.2f}-{fin.max() if fin.size else 0:5.2f} "
              f"(want {chord:5.2f}) | slots {slot.min() if slot.size else 0:5.2f}-"
              f"{slot.max() if slot.size else 0:5.2f} | pitch "
              f"{pt.min() if pt.size else 0:5.2f}-{pt.max() if pt.size else 0:5.2f}"
              f" -> {'CONTINUOUS' if ok else 'MISMATCH'}")

    print("\n  vertical stacking: a piece sits on the flat top edge of the row below")
    for kb in KINDS:
        for ka in ("face","spine"):
            pb = piece(kb); pa = piece(ka); pa.apply_translation([0,0,BACK_H[kb]])
            r = trimesh.boolean.intersection([pb,pa], engine="manifold")
            cl = 0.0 if r.is_empty else r.volume
            deck_top = SLAB_T + DECK_H
            gap = BACK_H[kb] - deck_top
            print(f"    {kb:9s} + {ka:6s} above | clash {cl:4.2f} mm3 | deck ceiling gap "
                  f"{gap:4.1f} mm (want {SLACK[kb]:.1f}) -> "
                  f"{'OK' if cl<0.01 and abs(gap-SLACK[kb])<0.01 else 'BAD'}")
        break
    for kb in list(KINDS)[1:]:
        pb = piece(kb); pa = piece("face"); pa.apply_translation([0,0,BACK_H[kb]])
        r = trimesh.boolean.intersection([pb,pa], engine="manifold")
        cl = 0.0 if r.is_empty else r.volume
        gap = BACK_H[kb] - (SLAB_T + DECK_H)
        print(f"    {kb:9s} + face   above | clash {cl:4.2f} mm3 | deck ceiling gap "
              f"{gap:4.1f} mm (want {SLACK[kb]:.1f}) -> "
              f"{'OK' if cl<0.01 and abs(gap-SLACK[kb])<0.01 else 'BAD'}")

    print("\n  parts, as exported (already installed-orientation, bottom on bed):")
    out = {f"piece_{k}": piece(k) for k in KINDS}
    out["closer"] = closer()
    for name,m in out.items():
        nb = len(m.split(only_watertight=False))
        assert nb == 1, f"{name} came out as {nb} disconnected bodies"
        m.export(f"{OUT}/{name}.stl")
        d=m.bounds[1]-m.bounds[0]; a,sp=overhang(m)
        bed = m.area_faces[np.isclose(m.triangles[:,:,2],0.0,atol=1e-6).all(axis=1)].sum()
        ok = "OK " if a<=46 and sp<=2.5 and max(d[0],d[1])<=220 else "!! "
        print(f"  {ok} {name:16s} bed {d[0]:6.2f} x {d[1]:5.1f}, tall {d[2]:5.1f} | "
              f"{m.volume/1000:5.1f} cm3 | overhang {a:4.1f} deg, ceiling {sp:4.2f} mm | "
              f"bed contact {bed:6.0f} mm2 | bodies {nb}")
