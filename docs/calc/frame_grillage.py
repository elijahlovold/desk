# /// script
# dependencies = ["numpy"]
# ///
"""Vertical-load grillage analysis of the workbench frames (level 1 and level 2).

Units: in, lb, psi.  Coordinates match wood-work-bench.blend (inches; level-1 top at z=0).
Model: beam elements in the XY plane, node DOFs [w, dw/dx, dw/dy].
  * Glued half-lap frame corners: rigid (full moment continuity).
  * Steel hanger joints (crossings and T-joints): pinned -- the hung member keeps its own
    rotations, only vertical displacement is shared.
  * Top panel stiffness ignored (conservative); area load goes to the nearest rail.
  * Supports: leg posts and the corner post are rigid vertical supports.
Run:  uv run frame_grillage.py
"""
import numpy as np

E = 1.4e6                       # SPF No.2 modulus
G = E / 16
B, D = 1.5, 3.5                 # actual 2x4
I_EDGE, S_EDGE = B * D**3 / 12, B * D**2 / 6
I_FLAT, S_FLAT = D * B**3 / 12, D * B**2 / 6
J = 0.229 * B**3 * D            # rectangular torsion constant
FB = 875 * 1.5                  # allowable bending, SPF No.2 2x4 (Fb * CF)
SELF = 1.28 / 12                # 2x4 weight, lb/in


def M(a, b, orient="edge", mult=1, pins=()):
    """Member from a to b. pins: points (on this member) joined with a hanger."""
    I = (I_EDGE if orient == "edge" else I_FLAT) * mult
    S = (S_EDGE if orient == "edge" else S_FLAT) * mult
    return dict(a=np.array(a, float), b=np.array(b, float), I=I, S=S, J=J * mult,
                pins=[np.array(p, float) for p in pins], orient=orient)


def solve(members, supports, areas, q, points, step=1.0):
    keys, xy = {}, []
    ties = []                                   # (pinned node, main node)

    def node(p, owner=None):
        k = (round(p[0], 3), round(p[1], 3), owner)
        if k not in keys:
            keys[k] = len(xy); xy.append(p.copy())
            if owner is not None:
                m_ = members[owner]; d_ = (m_["b"] - m_["a"]) / np.linalg.norm(m_["b"] - m_["a"])
                ties.append((keys[k], node(p), d_))
        return keys[k]

    on = lambda m, p: (lambda L, d: (-1e-6 <= np.dot(p - m["a"], d) <= L + 1e-6 and
                        np.linalg.norm(m["a"] + np.dot(p - m["a"], d) * d - p) < 1e-6))(
                        np.linalg.norm(m["b"] - m["a"]), (m["b"] - m["a"]) / np.linalg.norm(m["b"] - m["a"]))
    segs = []
    for mi, m in enumerate(members):
        a, b = m["a"], m["b"]; L = np.linalg.norm(b - a); d = (b - a) / L
        ts = set(np.linspace(0, L, int(np.ceil(L / step)) + 1).round(4))
        cands = [o["a"] for o in members] + [o["b"] for o in members] + [np.array(s, float) for s in supports] \
            + [np.array(p, float) for p, _ in points]
        for o in members:                        # crossings
            if o is m: continue
            A_, B_ = o["a"], o["b"]; Mx = np.array([d, -(B_ - A_)]).T
            if abs(np.linalg.det(Mx)) > 1e-9:
                t, u = np.linalg.solve(Mx, A_ - a)
                if -1e-6 <= t <= L + 1e-6 and -1e-6 <= u <= 1 + 1e-6: cands.append(a + t * d)
        for p in cands:
            if on(m, p): ts.add(round(float(np.dot(p - a, d)), 4))
        ts = sorted(ts)
        ids = []
        for t in ts:
            p = a + t * d
            pinned = any(np.linalg.norm(p - q_) < 1e-3 for q_ in m["pins"])
            ids.append(node(p, owner=mi if pinned else None))
        segs += [(ids[i], ids[i + 1], m) for i in range(len(ids) - 1)]
    xy = np.array(xy); n = len(xy)
    K = np.zeros((3 * n, 3 * n)); F = np.zeros(3 * n); elems = []
    for i, j, m in segs:
        dv = xy[j] - xy[i]; L = np.linalg.norm(dv); c, s = dv / L
        EI, GJ = E * m["I"], G * m["J"]
        kb = EI / L**3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L],
                                   [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
        kl = np.zeros((6, 6)); bi = [0, 1, 3, 4]
        kl[np.ix_(bi, bi)] = kb
        kl[2, 2] = kl[5, 5] = GJ / L; kl[2, 5] = kl[5, 2] = -GJ / L
        T1 = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); T = np.kron(np.eye(2), T1)
        dof = [3*i, 3*i+1, 3*i+2, 3*j, 3*j+1, 3*j+2]
        K[np.ix_(dof, dof)] += T.T @ kl @ T
        F[3*i] -= SELF * L / 2; F[3*j] -= SELF * L / 2
        elems.append((dof, kl, T, m))
    # hanger: ties vertical displacement and the joist's twist (U-channel holds the end square);
    # the joist's bending slope stays free (pinned for bending).
    k = 1e10
    for a_, b_, d_ in ties:
        for vec in (np.array([1., 0, 0]), np.array([0., -d_[1], d_[0]])):
            g = np.zeros(3 * len(xy)); g[3*a_:3*a_+3] = vec; g[3*b_:3*b_+3] -= vec
            nz = np.nonzero(g)[0]; K[np.ix_(nz, nz)] += k * np.outer(g[nz], g[nz])
    main = [i for i in range(n) if not any(i == t[0] for t in ties)]
    near = lambda p: main[int(np.argmin(np.linalg.norm(xy[main] - np.array(p), axis=1)))]
    if q:
        for x0, x1, y0, y1 in areas:
            for x in np.arange(x0 + .5, x1, 1.):
                for y in np.arange(y0 + .5, y1, 1.):
                    p = np.array([x, y]); best = None
                    for m in members:
                        a, b = m["a"], m["b"]; L = np.linalg.norm(b - a); d = (b - a) / L
                        t = np.clip(np.dot(p - a, d), 0, L); dist = np.linalg.norm(a + t*d - p)
                        if best is None or dist < best[0]: best = (dist, a + t*d)
                    F[3*near(best[1])] -= q
    for p, P in points: F[3*near(p)] -= P
    fixed = []
    for sp in supports:
        nid = near(sp); assert np.linalg.norm(xy[nid] - sp) < 1e-3, sp; fixed.append(3*nid)
    # rotations of nodes that only carry a tie and nothing else are fine (they belong to an element)
    free = np.setdiff1d(np.arange(3*n), fixed)
    u = np.zeros(3*n); u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    R = K @ u - F           # upward support force positive
    smax, sloc = 0, None
    for dof, kl, T, m in elems:
        f = kl @ (T @ u[dof])
        for Mo, nd in ((f[1], dof[0]//3), (f[4], dof[3]//3)):
            if abs(Mo) / m["S"] > smax: smax, sloc = abs(Mo) / m["S"], xy[nd]
    hang = max((abs(k * (u[3*a_] - u[3*b_])) for a_, b_, _ in ties), default=0) if ties else 0
    w = -u[0::3]; i = int(np.argmax(w))
    return dict(w=w[i], wloc=xy[i], s=smax, sloc=sloc, hanger=hang,
                reac={tuple(s): R[3*near(s)] for s in supports}, total=-F[0::3].sum())


# ---------------------------------------------------------------- level 1 geometry (centrelines)
YB, YM, YF, YM2 = 14.25, 0.0, -13.25, -42.75     # back rail, centre X, front rail (on edge, recessed 1"), Leg 2 mount
XM1, XIN, XMY, XOUT = -27.75, 30.75, 45.0, 59.25 # Leg 1 mount, inner Y (on edge), centre Y, outer Y
SUP1 = [(XM1, -13.25), (XM1, 13.25), (31.75, YM2), (58.25, YM2), (XOUT, YB)]   # posts; corner post at frame corner
AREA1 = [(-30, 30, -15, 15), (30, 60, -45, 15)]


def level1(inner="edge", midX=True, midY=False, cont="innerY", frontB=True, front="edge", sister=False):
    """cont: which member runs continuous through the crossings -- 'innerY' (X rails hung on it)
    or 'X' (inner Y hung between X rails) or 'rigid' (cross-halved, for comparison)."""
    pinX = cont == "innerY"; pinY = cont == "X"
    xs = []                                    # X-direction rails crossing inner Y
    xs.append(("front", YF))
    if midX: xs.append(("midX", YM))
    if sister:   # second 2x4 glued+screwed inside the back rail, stops 2" short of the corner post (x=53) for nut clearance
        back = [M((XM1, YB), (53.0, YB), mult=2), M((53.0, YB), (XOUT, YB))]
    else:
        back = [M((XM1, YB), (XOUT, YB))]                            # back rail (corner laps rigid)
    ms = back + [
          M((XIN, YM2), (XOUT, YM2), mult=2),                        # Leg 2 mount + leg stretcher
          M((XM1, YF), (XM1, YB), mult=2),                            # Leg 1 mount + leg stretcher
          M((XOUT, YM2), (XOUT, YB))]                                # outer Y
    for name, y in xs:
        o = front if name == "front" else "edge"
        end = XOUT if (name != "front" or frontB) else XIN
        if pinX:
            ms.append(M((XM1, y), (XIN, y), o, pins=[(XM1, y), (XIN, y)]))
            if end == XOUT: ms.append(M((XIN, y), (XOUT, y), o, pins=[(XIN, y), (XOUT, y)]))
        else:
            ms.append(M((XM1, y), (end, y), o, pins=[(XM1, y), (end, y)]))
    ycuts = sorted([YM2, YB] + ([y for _, y in xs] if pinY else []))
    for y0, y1 in zip(ycuts[:-1], ycuts[1:]):
        ms.append(M((XIN, y0), (XIN, y1), inner, pins=[(XIN, y0), (XIN, y1)]))
    if midY: ms.append(M((XMY, YM2), (XMY, YB), pins=[(XMY, YM2), (XMY, YB)]))
    return ms


Q = 30 / 144            # 25 psf live + 5 psf dead
P = 250                 # person sitting on an edge
CASES1 = [("uniform 30 psf", [], Q),
          ("250 lb front-mid A", [((0.0, YF), P)], 0),
          ("250 lb inner corner", [((XIN, YF), P)], 0),
          ("250 lb inner edge B mid", [((XIN, -28.5), P)], 0)]
VAR1 = [
    ("A  inner Y flat, X continuous, cross-halved (old layout, front on edge)", dict(inner="flat", cont="rigid", midY=True)),
    ("B  inner Y on edge, centre X+Y, hangers", dict(midY=True)),
    ("C  inner Y on edge, centre X only, hangers", dict()),
    ("D  inner Y on edge, no centre rails, hangers", dict(midX=False)),
    ("E  as C but inner Y hung between X rails", dict(cont="X")),
    ("F  as C but front rail stops at inner Y", dict(frontB=False)),
    ("G  as C + sistered back rail", dict(sister=True)),
    ("H  as D (no centre rails) + sistered back rail", dict(midX=False, sister=True)),
    ("I  as H, front rail stops at inner Y  <-- chosen", dict(midX=False, sister=True, frontB=False)),
]

# ---------------------------------------------------------------- level 2 geometry
YF2, XIN2 = 1.75, 45.75     # L2 front rail on edge, recessed 1"; inner Y on edge
SUP2 = [(XM1, YF2), (XM1, 13.25), (XIN2, YM2), (58.25, YM2), (XOUT, YB)]
AREA2 = [(-30, 30, 0, 15), (30, 45, 0, 15), (45, 60, -45, 15)]


def level2(front="edge", inner="edge", cont="innerY", frontB=True):
    ms = [M((XM1, YB), (XOUT, YB)),
          M((XM1, YF2), (XM1, YB), mult=2),
          M((XIN2, YM2), (XOUT, YM2), mult=2),
          M((XOUT, YM2), (XOUT, YB))]
    if cont == "innerY":
        ms.append(M((XM1, YF2), (XIN2, YF2), front, pins=[(XM1, YF2), (XIN2, YF2)]))
        if frontB: ms.append(M((XIN2, YF2), (XOUT, YF2), front, pins=[(XIN2, YF2), (XOUT, YF2)]))
        ms.append(M((XIN2, YM2), (XIN2, YB), inner, pins=[(XIN2, YM2), (XIN2, YB)]))
    else:   # rigid crossing, old layout
        ms.append(M((XM1, YF2), (XOUT, YF2), front, pins=[(XM1, YF2), (XOUT, YF2)]))
        ms.append(M((XIN2, YM2), (XIN2, YB), inner, pins=[(XIN2, YM2), (XIN2, YB)]))
    return ms


CASES2 = [("uniform 30 psf", [], Q),
          ("100 lb front-mid A", [((0.0, YF2), 100)], 0),
          ("100 lb inner Y mid", [((XIN2, -20.0), 100)], 0)]
VAR2 = [("A  old (front + inner flat, cross-halved)", dict(front="flat", inner="flat", cont="rigid")),
        ("B  front on edge, inner flat, cross-halved", dict(inner="flat", cont="rigid")),
        ("C  front + inner on edge, front hung on inner Y", dict()),
        ("D  as C, front stops at inner Y  <-- chosen", dict(frontB=False))]


def table(title, variants, builder, sup, area, cases):
    print(f"\n### {title}\n")
    print("| Variant | " + " | ".join(c[0] for c in cases) + " | max hanger load |")
    print("|---|" + "---|" * len(cases) + "---|")
    out = {}
    for vn, kw in variants:
        cells, hmax = [], 0
        for cn, pts, q in cases:
            r = solve(builder(**kw), sup, area, q, pts)
            flag = " **X**" if r["s"] > FB else ""
            cells.append(f'{r["w"]:.2f}" / {r["s"]:.0f} psi{flag}')
            hmax = max(hmax, r["hanger"])
            if cn.startswith("uniform"): out[vn] = r
        print(f"| {vn} | " + " | ".join(cells) + f" | {hmax:.0f} lb |")
    return out


if __name__ == "__main__":
    print(f"Allowable bending stress {FB:.0f} psi (SPF No.2, CF=1.5). Cells: max deflection / max bending stress.")
    r1 = table("Level 1", VAR1, level1, SUP1, AREA1, CASES1)
    r2 = table("Level 2", VAR2, level2, SUP2, AREA2, CASES2)
    for lvl, r, names in (("Level 1", r1, ["Leg1 front", "Leg1 back", "Leg2 inner", "Leg2 outer", "corner"]),
                          ("Level 2", r2, ["Leg1 brace", "Leg1 back", "Leg2 brace", "Leg2 outer", "corner"])):
        k = [v for v in r if "chosen" in v][0]
        print(f"\n{lvl} support reactions, uniform 30 psf, chosen layout (total {r[k]['total']:.0f} lb): " +
              ", ".join(f"{n} {v:.0f}" for n, v in zip(names, r[k]["reac"].values())))
