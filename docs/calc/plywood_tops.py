# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""3/4" plywood tops on the rev-2 frames: combined plate + frame grillage.

Units in, lb, psi. Coordinates match wood-work-bench.blend.
Plate: modelled with the grillage analogy (Hambly) -- a fine grid of beam strips, strip bending
EI = E*t^3/12 * width, torsion GJ = G*t^3/6 * width. Orthotropic: strength axis (face grain)
along each panel's long side (a 30x60 panel is cut from a 48x96 sheet, so grain runs the 60").
Panels are separate (seam at x=30, no continuity); each panel rests on the rails it crosses
(shares vertical displacement only, screwed down, no composite action -- conservative).
Rails: glued perimeter (back, sister, mounts, outer Y) rigid among themselves; front rail and
inner Y hung on steel hangers (vertical + twist tied, bending free). Supports: leg posts, corner post.
Run:  uv run plywood_tops.py
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

E_W, G_W = 1.4e6, 1.4e6 / 16                     # SPF 2x4
B, D = 1.5, 3.5
T_PLY = 0.719                                    # 23/32"

E_STRONG = 400_000 / (12 * T_PLY**3 / 12)   # from EI = 400,000 lb-in^2/ft (APA 23/32 48/24, strength axis)
CROSS_RATIO = 0.35
G_PLY = 90_000
FB_STRONG, FB_CROSS = 1200, 600                  # rough allowable plywood bending stress, psi
FB_2X4 = 1312
SELF2X4 = 1.28 / 12


class Model:
    def __init__(self):
        self.key, self.xy = {}, []
        self.rows, self.cols, self.vals = [], [], []
        self.F = None; self.elems = []; self.ties = []; self.fixed = []

    def node(self, x, y, grp):
        k = (round(x, 4), round(y, 4), grp)
        if k not in self.key:
            self.key[k] = len(self.xy); self.xy.append((x, y))
        return self.key[k]

    def beam(self, i, j, EI, GJ, S, tag):
        xi, yi = self.xy[i]; xj, yj = self.xy[j]
        L = np.hypot(xj - xi, yj - yi); c, s = (xj - xi) / L, (yj - yi) / L
        kb = EI / L**3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L],
                                   [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
        kl = np.zeros((6, 6)); bi = [0, 1, 3, 4]; kl[np.ix_(bi, bi)] = kb
        kl[2, 2] = kl[5, 5] = GJ / L; kl[2, 5] = kl[5, 2] = -GJ / L
        T1 = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); T = np.kron(np.eye(2), T1)
        kg = T.T @ kl @ T
        dof = [3*i, 3*i+1, 3*i+2, 3*j, 3*j+1, 3*j+2]
        for a in range(6):
            for b in range(6):
                self.rows.append(dof[a]); self.cols.append(dof[b]); self.vals.append(kg[a, b])
        self.elems.append((dof, kl, T, S, tag, L))

    def tie(self, i, j, twist_dir=None):
        vecs = [np.array([1., 0, 0])]
        if twist_dir is not None:
            vecs.append(np.array([0., -twist_dir[1], twist_dir[0]]))
        for v in vecs: self.ties.append((i, j, v))

    def solve(self, loads):
        n = len(self.xy); K = sp.coo_matrix((self.vals, (self.rows, self.cols)), shape=(3*n, 3*n)).tocsr()
        k = 1e9; r, c, v = [], [], []
        for i, j, vec in self.ties:
            g = {}
            for a in range(3):
                if vec[a]: g[3*i+a] = g.get(3*i+a, 0) + vec[a]; g[3*j+a] = g.get(3*j+a, 0) - vec[a]
            for a, ga in g.items():
                for b, gb in g.items(): r.append(a); c.append(b); v.append(k * ga * gb)
        K = K + sp.coo_matrix((v, (r, c)), shape=(3*n, 3*n)).tocsr()
        free = np.setdiff1d(np.arange(3*n), self.fixed)
        # tiny rotational spring for overhang-only nodes guards against singularity
        K = K + sp.identity(3*n, format="csr") * 1e-6
        u = np.zeros(3*n)
        u[free] = spl.spsolve(K[free][:, free].tocsc(), loads[free])
        return u


def build(level, extra_rails=(), ledger=False, l2_layout="3piece", innerY_sister=False, sister_end=53.0, panels_override=None):
    """extra_rails: list of (name, (x0,y0), (x1,y1)) hung members (hangers both ends)."""
    m = Model()
    if level == 1:
        panels = {"A": ((-30, 30), (-15, 15), "x"), "B": ((30, 60), (-45, 15), "y")}
        perim = [((-27.75, 14.25), (59.25, 14.25)),            # back rail (sistered to x=53 below)
                 ((-27.75, -13.25), (-27.75, 14.25)),          # Leg 1 mount (+ ladder stretcher)
                 ((59.25, -42.75), (59.25, 14.25)),            # outer Y
                 ((30.0, -42.75), (59.25, -42.75))]            # Leg 2 mount (+ stretcher), extended to x=29.25
        hung = [("front", (-27.75, -13.25), (30.0, -13.25)),   # front rail
                ("innerY", (30.0, -42.75), (30.0, 14.25))]     # inner Y centred on the panel seam
        sup = [(-27.75, -13.25), (-27.75, 13.25), (31.75, -42.75), (58.25, -42.75), (59.25, 14.25)]
        doubled = lambda a, b, x, y: (a[0] == b[0] == -27.75) or (a[1] == b[1] == -42.75) or \
            (a[1] == b[1] == 14.25 and x <= sister_end) or (ledger and a[0] == b[0] == 30.0 and y >= -15.0)
    else:
        panels = {"A": ((-30, 30), (0, 15), "x"), "Bb": ((30, 45), (0, 15), None), "Bo": ((45, 60), (-45, 15), None)}
        if l2_layout == "2strip":   # rev 4b: one 75.75" strip along wing A + one 60" strip along wing B, seam on inner Y
            panels = {"A": ((-30, 45.75), (0, 15), "x"), "Bo": ((45.75, 60), (-45, 15), None)}
        perim = [((-27.75, 14.25), (59.25, 14.25)), ((-27.75, 1.75), (-27.75, 14.25)),
                 ((59.25, -42.75), (59.25, 14.25)), ((45.75, -42.75), (59.25, -42.75))]
        hung = [("front", (-27.75, 1.75), (45.75, 1.75)), ("innerY", (45.75, -42.75), (45.75, 14.25))]
        sup = [(-27.75, 1.75), (-27.75, 13.25), (45.75, -42.75), (58.25, -42.75), (59.25, 14.25)]
        doubled = lambda a, b, x, y: (a[0] == b[0] == -27.75) or (a[1] == b[1] == -42.75)
    if panels_override is not None:   # {name: ((x0,x1),(y0,y1),grain)}, each a separate piece (level 1)
        panels = dict(panels_override)
    hung = hung + list(extra_rails)
    rails = [("perim", a, b) for a, b in perim] + list(hung)
    # grid lines: regular ~1.5" plus every rail line / support / end
    xs = set(np.round(np.arange(-30, 60.01, 1.5), 4)); ys = set(np.round(np.arange(-45, 15.01, 1.5), 4))
    for _, a, b in rails:
        for p in (a, b):
            xs.add(p[0]); ys.add(p[1])
    for p in sup: xs.add(p[0]); ys.add(p[1])
    xs |= {30.0, 44.25, 45.0, 53.0, -15.0, 0.0}; ys |= {0.0, -15.0, 15.0}
    xs, ys = sorted(xs), sorted(ys)
    # ---- plate panels (level 2 'B' is an L made of two rectangles that ARE continuous: same group)
    pg = {}
    for pname, ((x0, x1), (y0, y1), grain) in panels.items():
        grp = "B" if pname.startswith("B") and level == 2 else pname
        if grain is None: grain = "y"          # L2 B: long side runs along y
        if level == 2 and grp == "B": grain = "y"
        px = [x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6]; py = [y for y in ys if y0 - 1e-6 <= y <= y1 + 1e-6]
        def w(lst, i): return ((lst[i] - lst[i-1]) if i > 0 else 0) / 2 + ((lst[i+1] - lst[i]) if i < len(lst)-1 else 0) / 2
        Es, Ec = E_STRONG, E_STRONG * CROSS_RATIO
        for iy, y in enumerate(py):           # strips along x
            wy = w(py, iy); Ex = Es if grain == "x" else Ec
            for ix in range(len(px) - 1):
                a, b = m.node(px[ix], y, grp), m.node(px[ix+1], y, grp)
                m.beam(a, b, Ex*T_PLY**3/12*wy, G_PLY*T_PLY**3/6*wy, wy*T_PLY**2/6, ("ply", "x", grain == "x"))
        for ix, x in enumerate(px):           # strips along y
            wx = w(px, ix); Ey = Es if grain == "y" else Ec
            for iy in range(len(py) - 1):
                a, b = m.node(x, py[iy], grp), m.node(x, py[iy+1], grp)
                m.beam(a, b, Ey*T_PLY**3/12*wx, G_PLY*T_PLY**3/6*wx, wx*T_PLY**2/6, ("ply", "y", grain == "y"))
        pg[grp] = pg.get(grp, []) + [((x0, x1), (y0, y1))]
    plate_groups = list(pg)
    # ---- rails
    I, S, J = B*D**3/12, B*D**2/6, 0.229*B**3*D
    rail_nodes = {}
    for name, a, b in rails:
        grp = name
        horiz = abs(a[1] - b[1]) < 1e-9
        pts = [p for p in (xs if horiz else ys) if min(a[0 if horiz else 1], b[0 if horiz else 1]) - 1e-6 <= p <= max(a[0 if horiz else 1], b[0 if horiz else 1]) + 1e-6]
        coords = [(p, a[1]) if horiz else (a[0], p) for p in pts]
        ids = [m.node(x, y, grp) for x, y in coords]
        for (x, y), i in zip(coords, ids):
            rail_nodes.setdefault((round(x, 4), round(y, 4)), []).append((grp, i))
        for k in range(len(ids) - 1):
            xm = (coords[k][0] + coords[k+1][0]) / 2; ym = (coords[k][1] + coords[k+1][1]) / 2
            mult = 2 if doubled(a, b, xm, ym) else 1
            if innerY_sister and level == 1 and a[0] == b[0] == 30.0:
                mult += 1                         # rev 4b: full-length sister on the wing-B side of inner Y
            m.beam(ids[k], ids[k+1], E_W*I*mult, G_W*J*mult, S*mult, ("rail", name))
        if name != "perim":                     # hanger ties at both ends to whatever rail is there
            d = np.array(b) - np.array(a); d = d / np.linalg.norm(d)
            for (x, y), i in ((coords[0], ids[0]), (coords[-1], ids[-1])):
                others = [j for g, j in rail_nodes.get((round(x, 4), round(y, 4)), []) if g != grp]
                if not others:   # header rail may be added later in the loop: defer
                    m._deferred = getattr(m, "_deferred", []) + [((x, y), i, grp, d)]
                for j in others[:1]: m.tie(i, j, d)
    for (x, y), i, grp, d in getattr(m, "_deferred", []):
        others = [j for g, j in rail_nodes.get((round(x, 4), round(y, 4)), []) if g != grp]
        assert others, ("hanger with no header", x, y, grp)
        m.tie(i, others[0], d)
    # rails carry the plate: tie w of every rail node to every panel node at the same point
    for (x, y), lst in rail_nodes.items():
        for grp in plate_groups:
            k = (x, y, grp)
            if k in m.key:
                for _, i in lst[:1]: m.tie(m.key[k], i)
        # rail-to-rail crossings that are not hangers (perim corners) already share nodes
    # supports on perimeter rail nodes
    for x, y in sup:
        m.fixed.append(3 * m.key[(round(x, 4), round(y, 4), "perim")])
    m.plate_groups, m.xs, m.ys, m.panels, m.level = plate_groups, xs, ys, panels, level
    return m


def loads(m, q, patches):
    n = len(m.xy); F = np.zeros(3 * n)
    for grp in m.plate_groups:
        ids = [i for (x, y, g), i in m.key.items() if g == grp]
        pts = np.array([m.xy[i] for i in ids])
        for i, (x, y) in zip(ids, pts):
            # tributary area from neighbouring grid lines, clipped to the panel rectangles
            area = 0
            for (x0, x1), (y0, y1) in [(r[0], r[1]) for name, r in m.panels.items() if (name.startswith("B") and grp == "B") or name == grp]:
                if not (x0 - 1e-6 <= x <= x1 + 1e-6 and y0 - 1e-6 <= y <= y1 + 1e-6): continue
                xl = [v for v in m.xs if x0 - 1e-6 <= v <= x1 + 1e-6]; yl = [v for v in m.ys if y0 - 1e-6 <= v <= y1 + 1e-6]
                ix, iy = xl.index(x), yl.index(y)
                wx = ((x - xl[ix-1]) if ix > 0 else 0) / 2 + ((xl[ix+1] - x) if ix < len(xl)-1 else 0) / 2
                wy = ((y - yl[iy-1]) if iy > 0 else 0) / 2 + ((yl[iy+1] - y) if iy < len(yl)-1 else 0) / 2
                area = max(area, wx * wy)
            F[3*i] -= q * area
    for (cx, cy), P, half in patches:           # P spread over a square patch
        ids = [i for (x, y, g), i in m.key.items() if g in m.plate_groups and abs(x - cx) <= half and abs(y - cy) <= half]
        if not ids:
            ids = [min(((i, (m.xy[i][0]-cx)**2 + (m.xy[i][1]-cy)**2) for (x, y, g), i in m.key.items() if g in m.plate_groups), key=lambda t: t[1])[0]]
        for i in ids: F[3*i] -= P / len(ids)
    for dof, kl, T, S, tag, L in m.elems:      # 2x4 self weight
        if tag[0] == "rail":
            F[dof[0]] -= SELF2X4 * L / 2; F[dof[3]] -= SELF2X4 * L / 2
    return F


def report(m, u):
    w = -u[0::3]
    plate_ids = [i for (x, y, g), i in m.key.items() if g in m.plate_groups]
    rail_ids = [i for (x, y, g), i in m.key.items() if g not in m.plate_groups]
    ip = max(plate_ids, key=lambda i: w[i]); ir = max(rail_ids, key=lambda i: w[i])
    smax = {"strong": (0, None), "cross": (0, None), "rail": (0, None)}
    for dof, kl, T, S, tag, L in m.elems:
        f = kl @ (T @ u[dof]); s = max(abs(f[1]), abs(f[4])) / S
        k = "rail" if tag[0] == "rail" else ("strong" if tag[2] else "cross")
        if s > smax[k][0]: smax[k] = (s, m.xy[dof[0]//3])
    return dict(w_plate=w[ip], at=m.xy[ip], w_rail=w[ir], at_rail=m.xy[ir],
                s_strong=smax["strong"][0], s_cross=smax["cross"][0], s_rail=smax["rail"][0],
                s_rail_at=smax["rail"][1])


Q = 30 / 144
CASES = {1: [("uniform 30 psf", Q, []),
             ("250 lb, centre of wing A (0,0)", 0, [((0, 0), 250, 2.0)]),
             ("250 lb, centre of wing B (45,-15)", 0, [((45, -15), 250, 2.0)]),
             ("250 lb, open part of wing B (45,-30)", 0, [((45, -30), 250, 2.0)]),
             ("250 lb, front edge mid A (0,-14)", 0, [((0, -14), 250, 2.0)]),
             ("250 lb, on the A/B seam (30,-5)", 0, [((29, -5), 250, 1.0)]),
             ("250 lb on inner Y mid-span (30.75,-15)", 0, [((30.75, -15), 250, 1.0)]),
             ("10 psf (slab + stuff) + 250 lb on inner Y (30.75,-20)", 10 / 144, [((30.75, -20), 250, 1.0)]),
             ("400 lb kneeling on the desk over inner Y (30.75,-20)", 0, [((30.75, -20), 400, 1.5)])],
         2: [("uniform 30 psf", Q, []),
             ("100 lb, shelf A centre (0,8)", 0, [((0, 8), 100, 2.0)]),
             ("100 lb, on the seam (30,8), A side", 0, [((29.5, 8), 100, 0.75)]),
             ("100 lb, shelf B outer strip (52,-20)", 0, [((52, -20), 100, 2.0)]),
             ("100 lb, mid-span of the A strip over the old seam (30,8)", 0, [((30, 8), 100, 2.0)]),
             ("100 lb, on the inner-Y seam (45.75,8), A side", 0, [((45.25, 8), 100, 0.5)])]}

L1_VARIANTS = [
    ("rev 4b: rev 4 + full-length sister on inner Y (wing-B side)  <-- chosen",
     [("cx", (-27.75, 0.0), (30.0, 0.0)), ("jb1", (30.0, -27.0), (59.25, -27.0)), ("jb2", (30.0, -8.0), (59.25, -8.0))]),
    ("rev 4: Center X + 2 cross joists in wing B (y=-27, -8) + seam ledger",
     [("cx", (-27.75, 0.0), (30.0, 0.0)), ("jb1", (30.0, -27.0), (59.25, -27.0)), ("jb2", (30.0, -8.0), (59.25, -8.0))]),
    ("no cross members", []),
    ("+ Center Rail X in wing A (y=0)", [("cx", (-27.75, 0.0), (30.0, 0.0))]),
    ("rev 3: Center X + Center Y (wing B x=44.25)", [("cx", (-27.75, 0.0), (30.0, 0.0)), ("cy", (44.25, -42.75), (44.25, 14.25))]),
    ("+ 1 cross brace per wing (A x=0, B y=-15)", [("ba", (0.0, -13.25), (0.0, 14.25)), ("bb", (30.0, -15.0), (59.25, -15.0))]),
    ("+ 2 cross braces per wing (A x=-10,10; B y=-25,-5)",
     [("ba1", (-10.0, -13.25), (-10.0, 14.25)), ("ba2", (10.0, -13.25), (10.0, 14.25)),
      ("bb1", (30.0, -25.0), (59.25, -25.0)), ("bb2", (30.0, -5.0), (59.25, -5.0))]),
]

L2_VARIANTS = [("rev 3-4: 3 pieces, no cross members", [], "3piece"),
               ("rev 3-4: 3 pieces + seam joist under the panel seam (x=30)", [("seam", (30.0, 1.75), (30.0, 14.25))], "3piece"),
               ("rev 4b: 2 strips (x -30..45.75 and the wing-B strip), seam on inner Y, no seam joist  <-- chosen", [], "2strip")]
L1_VARIANTS = [(n, e, None) for n, e in L1_VARIANTS]

if __name__ == "__main__":
    import sys
    for cr in (0.35, 0.17):
        CROSS_RATIO = cr
        globals()["CROSS_RATIO"] = cr
        print(f"\n## Cross-axis stiffness = {cr:.0%} of strength axis "
              f"({'sanded/cabinet ply' if cr > 0.2 else 'CDX sheathing'})\n")
        print(f"Plywood 23/32\": EI strong = 400,000 lb-in^2/ft, allowable bending ~{FB_STRONG} psi strong / ~{FB_CROSS} cross (rough). "
              f"2x4 allowable {FB_2X4} psi.\n")
        for lvl, variants in ((1, L1_VARIANTS), (2, L2_VARIANTS)):
            print(f"### Level {lvl}\n")
            print("| Variant | Case | max top defl. (where) | max rail defl. | ply stress strong / cross | max rail stress |")
            print("|---|---|---|---|---|---|")
            for vn, extra, lay in variants:
                m = build(lvl, extra, ledger=(lvl == 1 and 'rev 4' in vn), l2_layout=lay or "3piece",
                          innerY_sister=(lvl == 1 and 'sister on inner Y' in vn))
                for cn, q, patches in CASES[lvl]:
                    if lvl == 2 and (("inner-Y seam" in cn) != (lay == "2strip")) and "seam" in cn and "old seam" not in cn:
                        continue
                    u = m.solve(loads(m, q, patches))
                    r = report(m, u)
                    flag = lambda s, a: f"{s:.0f}" + (" **X**" if s > a else "")
                    print(f"| {vn} | {cn} | {r['w_plate']:.3f}\" ({r['at'][0]:.0f},{r['at'][1]:.0f}) | {r['w_rail']:.3f}\" | "
                          f"{flag(r['s_strong'], FB_STRONG)} / {flag(r['s_cross'], FB_CROSS)} | {flag(r['s_rail'], FB_2X4)} |")
                    sys.stdout.flush()
            print()
