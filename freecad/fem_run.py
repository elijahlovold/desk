# /// script
# dependencies = ["numpy"]
# ///
"""FEM step 2 (standalone): geometry.json -> CalculiX model -> solve -> VTU results + summary.

Idealisation (whole bench, every load case is its own linear step):
  * Every 2x4 / 4x4 is a beam (B31, expanded by CalculiX to a real 3D bar) on its centreline, true section.
  * Plywood tops are orthotropic shells (S4, 23/32"), face grain along each panel's long side, each panel separate
    (no continuity across seams). They rest on whatever framing is directly under them: plate nodes over the
    1.5" bearing width share vertical displacement with the beam; no composite action (screws slip).
  * Glued / screwed / bolted wood-to-wood contacts are rigid links (one every ~6" along the contact).
    Joints with a joist hanger are pins (translations tied, rotations free).
  * Post feet are pinned to the floor. Self-weight is included in every case.
Utilisation = stress / allowable (allowable-stress design, same numbers as docs/calc):
  plywood max(|s_along|/Fb_along, |s_across|/Fb_across) (23/32: 1200/600; 1/2" desk: 840/420), 2x4 |s_axial|/1312 psi; x1.6 (C_D) for short-duration cases.
Run:  uv run fem_run.py          (from freecad/; needs ccx on PATH)
"""
import base64, json, math, os, subprocess, sys, time
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FEM = os.path.join(HERE, "fem")
SUF = f"-{os.environ['BENCH_VARIANT']}" if os.environ.get("BENCH_VARIANT") else ""   # variant: geometry-planed.json -> results-planed/
GEOM = os.path.join(FEM, f"geometry{SUF}.json")
OUT = os.path.join(FEM, os.environ.get("FEM_OUT", f"results{SUF}"))

H_PLATE = 0.75          # plate mesh size, in
H_BEAM = 1.0            # beam element length, in
LINK_PITCH = 6.0        # rigid links along a contact, in
BEARING = os.environ.get("BEARING", "line")   # "line" (default, conservative, matches docs/calc): plate held on each support centreline; "full": over the whole bearing width
FLOOR = -27.0
E_W, NU_W = 1.4e6, 0.3
T_PLY = 0.719
E_STRONG = 400_000 / (12 * T_PLY**3 / 12)
CROSS_RATIO = 0.35
# per plywood level: thickness, E along the face grain (from APA EI per ft = E t^3), cross/along ratio, Fb along, across
T_HALF = 15 / 32
PLY = {"top1": (T_PLY, E_STRONG, CROSS_RATIO, 1200.0, 600.0),
       "top2": (T_PLY, E_STRONG, CROSS_RATIO, 1200.0, 600.0),
       "top3": (T_HALF, 125_000 / T_HALF**3, 0.20, 370 / (2 * T_HALF**2), 0.5 * 370 / (2 * T_HALF**2))}   # 1/2" (32/16)
G_PLY, G_ROLL = 90_000, 20_000
FB = {"along": 1200.0, "across": 600.0, "2x4": 1312.0}
C_D_SHORT = 1.6
G = 386.09
RHO_2X4 = (1.28 / 12) / 5.25 / G
RHO_PLY = 0.0197 / G

Q30 = 30 / 144
# (name, uniform psi on level 1, on level 2, [(x, y, level, P lb, half-size in)], duration[, uniform psi on the acc. desk])
# level 3 = the accessory desk (1/2" ply on two brackets on Leg 2)
CASES = [
    ("30 psf on both levels", Q30, Q30, [], "normal"),
    ("L1 250 lb, centre of wing A (0,0)", 0, 0, [(0, 0, 1, 250, 2)], "normal"),
    ("L1 250 lb, front edge mid A (0,-14)", 0, 0, [(0, -14, 1, 250, 2)], "normal"),
    ("L1 250 lb, inner Y mid-span (30.75,-15)", 0, 0, [(30.75, -15, 1, 250, 1)], "normal"),
    ("L1 250 lb, wing-B corner field (45,0)", 0, 0, [(45, 0, 1, 250, 2)], "normal"),
    ("L1 250 lb, wing-B corner field (45,-7)", 0, 0, [(45, -7, 1, 250, 2)], "normal"),
    ("L1 250 lb, on 1A/1B seam (45,-15.5)", 0, 0, [(45, -15.5, 1, 250, 1)], "normal"),
    ("L1 250 lb, 1B centre (45,-22.5)", 0, 0, [(45, -22.5, 1, 250, 2)], "normal"),
    ("L1 250 lb, 1B west bay (39,-22.5)", 0, 0, [(39, -22.5, 1, 250, 2)], "normal"),
    ("L1 250 lb, 1B east bay (52,-22.5)", 0, 0, [(52, -22.5, 1, 250, 2)], "normal"),
    ("L1 250 lb, on 1B/1C seam (45,-30.5)", 0, 0, [(45, -30.5, 1, 250, 1)], "normal"),
    ("L1 250 lb, 1C centre (45,-37.5)", 0, 0, [(45, -37.5, 1, 250, 2)], "normal"),
    ("L1 400 lb kneeling over inner Y (30.75,-20)", 0, 0, [(30.75, -20, 1, 400, 1.5)], "short"),
    ("L1 400 lb kneeling in wing-B field (35,-20)", 0, 0, [(35, -20, 1, 400, 1.5)], "short"),
    ("L2 100 lb, shelf A centre (0,8)", 0, 0, [(0, 8, 2, 100, 2)], "normal"),
    ("L2 100 lb, shelf A (30,8)", 0, 0, [(30, 8, 2, 100, 2)], "normal"),
    ("L2 100 lb, 2A end (44,8)", 0, 0, [(44, 8, 2, 100, 1)], "normal"),
    ("L2 100 lb, shelf B outer strip (52,-20)", 0, 0, [(52, -20, 2, 100, 2)], "normal"),
    ("L2 200 lb leaning on 2A end (43,8)", 0, 0, [(43, 8, 2, 200, 2)], "short"),
    ("Acc desk 50 lb spread (typing)", 0, 0, [], "normal", 50 / (30 * 19)),
    ("Acc desk 100 lb lean, front edge middle (45,-63.5)", 0, 0, [(45, -63.5, 3, 100, 1)], "short"),
    ("Acc desk 100 lb lean, outer front corner (59,-63.5)", 0, 0, [(59, -63.5, 3, 100, 1)], "short"),
    ("Acc desk 100 lb lean, inner front corner (31,-63.5)", 0, 0, [(31, -63.5, 3, 100, 1)], "short"),
]
# Moving the bench: a horizontal shove spread over the level-1 top (index 6: push (Fx, Fy) lb on level 1, and which
# feet hold sideways: None = every foot (friction shared), else feet of members whose name contains one of the strings;
# the other feet only carry weight). PUSH = a hard shove / the force to drag the loaded bench (about 0.5 x 300 lb).
PUSH = 150
CASES += [
    (f"Moving: {PUSH} lb push along +x, all feet hold", 0, 0, [], "short", 0, {"push": (PUSH, 0), "hold": None}),
    (f"Moving: {PUSH} lb push along +y, all feet hold", 0, 0, [], "short", 0, {"push": (0, PUSH), "hold": None}),
    (f"Moving: {PUSH} lb along +x, only Leg 2 feet catch", 0, 0, [], "short", 0, {"push": (PUSH, 0), "hold": ["Leg 2"]}),
    (f"Moving: {PUSH} lb along +y, only Leg 1 feet catch", 0, 0, [], "short", 0, {"push": (0, PUSH), "hold": ["Leg 1"]}),
    (f"Moving: {PUSH} lb along -x, Leg 1 + corner post catch", 0, 0, [], "short", 0, {"push": (-PUSH, 0), "hold": ["Leg 1", "Corner Post"]}),
    # the same shove applied over the snagged leg only (no twist): pure in-plane racking of that ladder
    (f"Racking: {PUSH} lb along +y over Leg 1, only Leg 1 feet catch", 0, 0, [], "short", 0,
     {"push": (0, PUSH), "hold": ["Leg 1"], "region": (-31, -20, -46, 16)}),
    (f"Racking: {PUSH} lb along +x over Leg 2, only Leg 2 feet catch", 0, 0, [], "short", 0,
     {"push": (PUSH, 0), "hold": ["Leg 2"], "region": (29, 61, -46, -34)}),
]


# ---------------------------------------------------------------- geometry helpers
def unit(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)


def snap(v):
    v = unit(v)
    for k in range(3):
        if abs(abs(v[k]) - 1) < 1e-4:
            w = np.zeros(3); w[k] = math.copysign(1, v[k]); return w
    return v


def patch_area(lo, hi):
    ext = sorted(h - l for l, h in zip(lo, hi))
    return ext[1] > 0.05 and ext[2] > 0.05, ext


class Member:
    def __init__(self, p):
        self.name, self.level = p["name"], p["level"]
        V = np.array(p["verts"]); self.bbox = np.array(p["bbox"])
        c = V.mean(0)
        w, vec = np.linalg.eigh(np.cov((V - c).T))
        axes = [snap(vec[:, k]) for k in (2, 1, 0)]
        e1 = axes[0]
        if e1[np.argmax(np.abs(e1))] < 0: e1 = -e1
        t = (V - c) @ e1
        self.c, self.e1 = c + e1 * (t.max() + t.min()) / 2, e1
        self.L = t.max() - t.min()
        ext = [np.ptp((V - c) @ a) for a in axes[1:]]
        k = int(np.argmax(ext))
        self.ed = axes[1 + k]                              # depth direction (beam local 1-axis)
        self.d, self.t = max(ext), min(ext)                # true section (plumb/level end cuts keep it exact)
        self.stations = {round(-self.L / 2, 3), round(self.L / 2, 3)}   # rounded like station() keys, or a near-duplicate end node appears

    def tproj(self, q):
        return float(np.clip((np.asarray(q) - self.c) @ self.e1, -self.L / 2, self.L / 2))

    def at(self, t):
        return self.c + self.e1 * t

    def end_t(self, q, tol):
        """station of the axis end lying inside box q=(lo,hi) (expanded by tol), or None"""
        for t in (-self.L / 2, self.L / 2):
            p = self.at(t)
            if all(q[0][k] - tol <= p[k] <= q[1][k] + tol for k in range(3)):
                return t
        return None


def bbox_hit(a, b, tol):
    return all(a[k] - tol <= b[k + 3] and b[k] - tol <= a[k + 3] for k in range(3))


def inside(poly, x, y):
    n, c = len(poly), False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c


def grid_lines(vals, lo, hi, h, merge=0.2, must=()):
    """mesh lines through vals (closer than `merge` merged), at most h apart. `must` (the supports' centrelines, where
    line bearing ties the plate) always get a line: a nearby value is dropped instead, never the centreline."""
    inr = lambda v: lo - 1e-6 <= v <= hi + 1e-6
    keep = [round(lo, 4), round(hi, 4)]
    for v in sorted({round(v, 4) for v in must if inr(v)}):
        if all(abs(v - k) > 0.05 for k in keep): keep.append(v)          # one line per centreline (tie tolerance)
    keep.sort()
    for v in sorted(v for v in set(round(v, 4) for v in vals) if inr(v)):
        if all(abs(v - k) > merge for k in keep): keep.append(v); keep.sort()
    out = [keep[0]]
    for v in keep[1:]:
        n = max(1, math.ceil((v - out[-1]) / h - 1e-9))
        out += [out[-1] + (v - out[-1]) * k / n for k in range(1, n + 1)]
    return out


# ---------------------------------------------------------------- model build
class Model:
    def __init__(self, g):
        self.g = g
        self.members = {p["name"]: Member(p) for p in g["parts"] if not p["level"].startswith("top")}
        self.plates = [p for p in g["parts"] if p["level"].startswith("top")]
        self.nodes = []                 # xyz
        self.parent = []                # union-find for merged nodes
        self.mnode = {}                 # (member, round(t)) -> node
        self.links, self.pins, self.ties, self.inplane, self.twists = [], [], [], [], []
        self.plate_elems, self.plate_nodes = {}, {}
        self.pending = defaultdict(set)  # member -> stations

    def new_node(self, xyz):
        self.nodes.append(np.asarray(xyz, float)); self.parent.append(len(self.parent)); return len(self.nodes) - 1

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]; i = self.parent[i]
        return i

    def station(self, m, t):
        t = round(float(t), 3)
        near = [s for s in m.stations if abs(s - t) <= 2e-3]    # a half-length like 29.3185 rounds either way: reuse
        if near: t = near[0]
        key = (m.name, t)
        if key not in self.mnode:
            self.mnode[key] = self.new_node(m.at(t)); m.stations.add(t)
        return self.mnode[key]

    def build(self):
        M, g = self.members, self.g
        # --- hangers -> pins
        hung_pairs = set()
        for h in g["hangers"]:
            hb = h["bbox"]
            hits = [m for m in M.values() if bbox_hit(m.bbox, hb, 0.05)]
            hung = [(m, m.end_t((hb[:3], hb[3:]), 0.3)) for m in hits]
            hung = [(m, t) for m, t in hung if t is not None]
            carriers = [m for m in hits if m not in [x for x, _ in hung]]
            assert hung and carriers, ("hanger", h["name"], [m.name for m in hits])
            for m, t in hung:
                p = m.at(t)
                car = min(carriers, key=lambda c: np.linalg.norm(c.at(c.tproj(p)) - p))
                self.add_pin(m, t, car)
                hung_pairs.add(frozenset((m.name, car.name)))
        self.hung_pairs = hung_pairs
        # --- member-member contacts: butt joints (end grain onto a face) -> pin; laps (face to face) -> rigid links
        self.joint_log = []
        for c in g["contacts"]:
            a, b = M.get(c["a"]), M.get(c["b"])
            if a is None or b is None or frozenset((a.name, b.name)) in hung_pairs: continue
            ok, ext = patch_area(c["lo"], c["hi"])
            if not ok: continue
            lo, hi = np.array(c["lo"]), np.array(c["hi"])
            butt = {}
            for m in (a, b):
                along = abs((hi - lo) @ np.abs(m.e1))
                t = m.end_t((lo, hi), max(m.d, m.t) / 2)
                if along <= 1.0 and t is not None: butt[m.name] = t
            if len(butt) == 1:
                m = a if a.name in butt else b; o = b if m is a else a
                self.add_pin(m, butt[m.name], o); self.joint_log.append(("pin", m.name, o.name)); continue
            k = int(np.argmax(hi - lo)); n = max(1, round((hi[k] - lo[k]) / LINK_PITCH))
            for j in range(n):
                q = (lo + hi) / 2; q[k] = lo[k] + (hi[k] - lo[k]) * (j + 0.5) / n
                na, nb = self.station(a, a.tproj(q)), self.station(b, b.tproj(q))
                if np.linalg.norm(self.nodes[na] - self.nodes[nb]) < 0.01:
                    self.parent[self.find(nb)] = self.find(na)
                else:
                    self.links.append((na, nb))
            self.joint_log.append(("rigid" if len(butt) == 0 else "collinear", a.name, b.name))
        # --- plates
        for p in self.plates:
            self.build_plate(p)
        # --- floor supports
        self.fixed, self.fixed_by = [], []
        for m in M.values():
            if m.bbox[2] <= FLOOR + 0.01:
                t = -m.L / 2 if m.at(-m.L / 2)[2] < m.at(m.L / 2)[2] else m.L / 2
                self.fixed.append(self.station(m, t)); self.fixed_by.append((self.fixed[-1], m.name))
        # --- beam meshes
        self.beam_elems = {}
        for m in M.values():
            ts = sorted(m.stations)
            full = [ts[0]]
            for t in ts[1:]:
                n = max(1, math.ceil((t - full[-1]) / H_BEAM - 1e-9))
                full += [full[-1] + (t - full[-1]) * k / n for k in range(1, n + 1)]
            ids = [self.station(m, t) for t in full]
            self.beam_elems[m.name] = [(ids[k], ids[k + 1]) for k in range(len(ids) - 1) if abs(full[k + 1] - full[k]) > 1e-6]

    def add_pin(self, m, t, car):
        """m's end (station t) bears on carrier car: translations tied, twist about m's axis held
        (hanger flanges / screws), bending rotations free."""
        p = m.at(t); na = self.station(m, t)
        nc = self.station(car, car.tproj(p))
        if np.linalg.norm(self.nodes[nc] - p) < 0.01:      # collinear butt: just share the node
            self.parent[self.find(na)] = self.find(nc); return
        u = m.ed if abs(m.ed @ m.e1) < 0.5 else unit(np.cross(m.e1, [1, 0, 0]))
        f1 = self.new_node(p); self.links.append((nc, f1))
        h2 = self.new_node(p + u); f2 = self.new_node(p + u)
        self.links += [(na, h2), (f1, f2)]
        self.pins.append((na, f1))
        self.twists.append((h2, f2, unit(np.cross(m.e1, u))))

    @staticmethod
    def tie_line(m, lo, hi):
        """a point on the line where line bearing ties a plate to support m: m's centreline, clamped into the patch"""
        return (min(max(m.c[0], lo[0]), hi[0]), min(max(m.c[1], lo[1]), hi[1]))

    def build_plate(self, p):
        loops = p["loops"]; outer, holes = loops[0], loops[1:]
        z0, z1 = p["z0"], p["z1"]; zm = (z0 + z1) / 2
        xs0 = [v[0] for L in loops for v in L]; ys0 = [v[1] for L in loops for v in L]
        X0, X1, Y0, Y1 = min(xs0), max(xs0), min(ys0), max(ys0)
        grain = "x" if X1 - X0 >= Y1 - Y0 else "y"
        bear = []
        for c in self.g["contacts"]:
            other = c["b"] if c["a"] == p["name"] else c["a"] if c["b"] == p["name"] else None
            if other not in self.members: continue
            if abs(c["hi"][2] - c["lo"][2]) > 0.01 or abs(c["lo"][2] - z0) > 0.01: continue
            if not patch_area(c["lo"], c["hi"])[0]: continue
            bear.append((self.members[other], c["lo"], c["hi"]))
        xv, yv = list(xs0), list(ys0)
        mx, my = [], []
        for m, lo, hi in bear:
            xv += [lo[0], hi[0], (lo[0] + hi[0]) / 2]; yv += [lo[1], hi[1], (lo[1] + hi[1]) / 2]
            # the support's centreline too ("line" bearing ties only there): it is off the patch middle when the
            # support sticks out past the plate edge (e.g. the L2 seam block under the 2A/2B seam)
            # (clamped to the bearing strip: a support whose centreline falls just past the plate edge, e.g. a joist
            # under a seam that is not centred on it, still carries the plate along that edge)
            cx_, cy_ = self.tie_line(m, lo, hi)
            xv.append(cx_); mx.append(cx_); yv.append(cy_); my.append(cy_)
        xs, ys = grid_lines(xv, X0, X1, H_PLATE, must=mx), grid_lines(yv, Y0, Y1, H_PLATE, must=my)
        nid, elems = {}, []
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                if not inside(outer, cx, cy) or any(inside(hl, cx, cy) for hl in holes): continue
                corner = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                for ij in corner:
                    if ij not in nid: nid[ij] = self.new_node((xs[ij[0]], ys[ij[1]], zm))
                elems.append([nid[ij] for ij in corner])
        self.plate_elems[p["name"]] = (elems, grain, p["level"])
        self.plate_nodes[p["name"]] = nid
        tied = {}
        for m, lo, hi in bear:
            for (i, j), n in nid.items():
                x, y = xs[i], ys[j]
                if n in tied or not (lo[0] - 0.05 <= x <= hi[0] + 0.05 and lo[1] - 0.05 <= y <= hi[1] + 0.05): continue
                if BEARING == "line" and abs(m.e1[2]) < 0.5:
                    off = np.array([x, y]) - np.array(self.tie_line(m, lo, hi)); perp = off - (off @ m.e1[:2]) * m.e1[:2]
                    if np.linalg.norm(perp) > 0.05: continue
                q = np.array([x, y, m.c[2]]) if abs(m.e1[2]) < 0.5 else m.at(m.L / 2 if m.e1[2] > 0 else -m.L / 2)
                tied[n] = self.station(m, m.tproj(q))
        assert len(tied) >= 3, ("plate not supported", p["name"])
        self.ties += [(n, b, 3) for n, b in tied.items()]
        ns = list(tied)
        a = ns[0]; b = max(ns, key=lambda n: np.linalg.norm(self.nodes[n][:2] - self.nodes[a][:2]))
        d = self.nodes[b] - self.nodes[a]
        self.inplane += [(a, tied[a], 1), (a, tied[a], 2), (b, tied[b], 2 if abs(d[0]) > abs(d[1]) else 1)]

    # ------------------------------------------------------------ CalculiX deck
    def write(self, path):
        f = open(path, "w"); w = f.write
        F = self.find
        used = set()
        eid = 0; self.einfo = {}
        lines_el = []
        def add_el(kind, ns, info, eset):
            nonlocal eid
            eid += 1; self.einfo[eid] = info; used.update(ns)
            lines_el.append((kind, eset, eid, ns))
        for name, (elems, grain, lvl) in self.plate_elems.items():
            for ns in elems: add_el("S4", [F(n) for n in ns], ("ply", grain, lvl), "P_" + safe(name))
        for name, els in self.beam_elems.items():
            m = self.members[name]
            for a, b in els:
                if F(a) != F(b): add_el("B31", [F(a), F(b)], ("beam", tuple(m.e1), name), "B_" + safe(name))
        self.link_sets = []
        for k, (a, b) in enumerate(self.links):
            a, b = F(a), F(b)
            if a == b: continue
            add_el("B31", [a, b], ("link",), f"L{k}")
            self.link_sets.append((f"L{k}", unit(self.nodes[b] - self.nodes[a])))
        w("*HEADING\nwork bench, generated by freecad/fem_run.py\n*NODE, NSET=NALL\n")
        for n in sorted(used | {F(x) for x, _ in self.pins} | {F(y) for _, y in self.pins}):
            x, y, z = self.nodes[n]; w(f"{n + 1},{x:.5f},{y:.5f},{z:.5f}\n")
        cur = None
        for kind, eset, e, ns in lines_el:
            if (kind, eset) != cur:
                w(f"*ELEMENT, TYPE={kind}, ELSET={eset}\n"); cur = (kind, eset)
            w(f"{e}," + ",".join(str(n + 1) for n in ns) + "\n")
        w("*MATERIAL, NAME=SPF\n*ELASTIC\n%g,%g\n*DENSITY\n%g\n" % (E_W, NU_W, RHO_2X4))
        w("*MATERIAL, NAME=LINK\n*ELASTIC\n%g,0.3\n*DENSITY\n0\n" % (E_W * 10))
        for lv, (t, e1, ratio, fa, fc) in PLY.items():
            e2 = e1 * ratio
            w(f"*MATERIAL, NAME=PLY_{lv}\n*ELASTIC, TYPE=ENGINEERING CONSTANTS\n"
              f"{e1:g},{e2:g},{e2:g},0.08,0.08,0.08,{G_PLY:g},{G_ROLL:g}\n{G_ROLL:g},0\n*DENSITY\n{RHO_PLY:g}\n")
        w("*ORIENTATION, NAME=GX\n1,0,0,0,1,0\n*ORIENTATION, NAME=GY\n0,1,0,-1,0,0\n")
        for name, (elems, grain, lvl) in self.plate_elems.items():
            w(f"*SHELL SECTION, ELSET=P_{safe(name)}, MATERIAL=PLY_{lvl}, ORIENTATION=G{grain.upper()}\n{PLY[lvl][0]:.4f}\n")
        for name in self.beam_elems:
            m = self.members[name]
            w(f"*BEAM SECTION, ELSET=B_{safe(name)}, MATERIAL=SPF, SECTION=RECT\n{m.d:g},{m.t:g}\n"
              f"{m.ed[0]:.6f},{m.ed[1]:.6f},{m.ed[2]:.6f}\n")
        for s, ax in self.link_sets:
            n1 = np.cross(ax, [0, 0, 1] if abs(ax[2]) < 0.9 else [1, 0, 0]); n1 = unit(n1)
            w(f"*BEAM SECTION, ELSET={s}, MATERIAL=LINK, SECTION=RECT\n3,3\n{n1[0]:.6f},{n1[1]:.6f},{n1[2]:.6f}\n")
        # equations: plate ties (uz), in-plane holds, pins. Dependent = first term.
        redirect = {F(a): F(b) for a, b in self.pins}
        w("*EQUATION\n")
        dep = set()
        for n, b, dof in self.ties + self.inplane:
            n, b = F(n), redirect.get(F(b), F(b))
            if (n, dof) in dep: continue
            dep.add((n, dof)); w(f"2\n{n + 1},{dof},1.,{b + 1},{dof},-1.\n")
        for a, b in self.pins:
            a, b = F(a), F(b)
            for dof in (1, 2, 3):
                if (a, dof) in dep: continue
                dep.add((a, dof)); w(f"2\n{a + 1},{dof},1.,{b + 1},{dof},-1.\n")
        for h2, f2, sdir in self.twists:
            h2, f2 = F(h2), F(f2)
            terms = [(k + 1, sdir[k]) for k in range(3) if abs(sdir[k]) > 1e-6]
            terms.sort(key=lambda kv: -abs(kv[1]))
            if (h2, terms[0][0]) in dep: continue
            dep.add((h2, terms[0][0]))
            tt = [t for k, v in terms for t in ((h2 + 1, k, v), (f2 + 1, k, -v))]
            w(f"{len(tt)}\n" + "".join(",".join(f"{n},{k},{v:.6f}" for n, k, v in tt[i:i + 4]) + "\n" for i in range(0, len(tt), 4)))
        wood = [s for s in {e[1] for e in lines_el} if not s.startswith("L")]
        w("*ELSET, ELSET=EWOOD\n" + "\n".join(wood) + "\n")
        # loads
        self.case_nodes = []
        for case in CASES:
            name, q1, q2, pts, dur = case[:5]
            qlev = {"top1": q1, "top2": q2, "top3": case[5] if len(case) > 5 else 0}
            extra = case[6] if len(case) > 6 else {}
            hold = extra.get("hold")
            w("*STEP\n*STATIC\n*BOUNDARY, OP=NEW\n")
            for n, mname in self.fixed_by:            # every foot carries weight; the holding ones also stop sliding
                if hold is None or any(h in mname for h in hold): w(f"{F(n) + 1},1,3\n")
                else: w(f"{F(n) + 1},3,3\n")
            w(f"*DLOAD, OP=NEW\nEWOOD,GRAV,{G},0.,0.,-1.\n*CLOAD, OP=NEW\n")
            F_ = defaultdict(float)
            FH = defaultdict(lambda: [0.0, 0.0])
            if "push" in extra:
                top = sorted({F(n) for pname, (elems, grain, l) in self.plate_elems.items() if l == "top1" for ns in elems for n in ns})
                if "region" in extra:
                    x0, x1, y0, y1 = extra["region"]
                    top = [n for n in top if x0 <= self.nodes[n][0] <= x1 and y0 <= self.nodes[n][1] <= y1]
                for n in top:
                    FH[n][0] += extra["push"][0] / len(top); FH[n][1] += extra["push"][1] / len(top)
            for pname, (elems, grain, lvl) in self.plate_elems.items():
                q = qlev[lvl]
                if q:
                    for ns in elems:
                        P = np.array([self.nodes[n] for n in ns]); A = abs(np.cross(P[2] - P[0], P[3] - P[1])[2]) / 2
                        for n in ns: F_[F(n)] += q * A / 4
            for x, y, lvl, P, half in pts:
                cand = [F(n) for pname, (elems, grain, l) in self.plate_elems.items() if l == f"top{lvl}"
                        for ns in elems for n in ns]
                cand = sorted(set(cand))
                inn = [n for n in cand if abs(self.nodes[n][0] - x) <= half + 1e-6 and abs(self.nodes[n][1] - y) <= half + 1e-6]
                if not inn: inn = [min(cand, key=lambda n: (self.nodes[n][0] - x) ** 2 + (self.nodes[n][1] - y) ** 2)]
                for n in inn: F_[n] += P / len(inn)
            for n, v in sorted(F_.items()): w(f"{n + 1},3,{-v:.6g}\n")
            for n, (fx, fy) in sorted(FH.items()):
                if fx: w(f"{n + 1},1,{fx:.6g}\n")
                if fy: w(f"{n + 1},2,{fy:.6g}\n")
            w("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")
        f.close()
        return dict(nodes=len(used), elements=eid, links=len(self.link_sets), pins=len(self.pins), ties=len(self.ties))


def safe(s):
    return "".join(ch if ch.isalnum() else "_" for ch in s)[:70]


# ---------------------------------------------------------------- results
def read_frd(path):
    nodes, elems, steps = {}, {}, []
    with open(path) as f:
        lines = f.read().splitlines()
    i = 0
    def nums(line, n):
        return [float(line[13 + 12 * k: 25 + 12 * k]) for k in range(n)]
    while i < len(lines):
        L = lines[i]
        if L.startswith("    2C"):
            i += 1
            while not lines[i].startswith(" -3"):
                nodes[int(lines[i][3:13])] = nums(lines[i], 3); i += 1
        elif L.startswith("    3C"):
            i += 1
            while not lines[i].startswith(" -3"):
                e = int(lines[i][3:13]); typ = int(lines[i][13:18]); con = []
                i += 1
                while i < len(lines) and lines[i].startswith(" -2"):
                    s = lines[i][3:]; con += [int(s[k:k + 10]) for k in range(0, len(s), 10) if s[k:k + 10].strip()]; i += 1
                elems[e] = (typ, con)
        elif L.startswith(" -4  DISP") or L.startswith(" -4  STRESS"):
            kind = L[5:11].strip(); ncomp = 3 if kind == "DISP" else 6
            i += 1
            while lines[i].startswith(" -5"): i += 1
            data = {}
            while not lines[i].startswith(" -3"):
                data[int(lines[i][3:13])] = nums(lines[i], ncomp); i += 1
            if kind == "DISP": steps.append({"U": data})
            else: steps[-1]["S"] = data
        i += 1
    return nodes, elems, steps


def b64(arr):
    raw = np.ascontiguousarray(arr).tobytes()
    return base64.b64encode(np.uint32(len(raw)).tobytes() + raw).decode()


def write_vtu(path, pts, cells, pdata):
    """Points in mm (FreeCAD's internal unit). The Displacement vector in metres: FreeCAD's warp filter treats it as
    SI and scales by 1000 (checked in 1.1), so factor 1 = true size. Scalar fields keep their own units."""
    pts = np.asarray(pts) * 25.4
    pdata = {k: (np.asarray(v) * 0.0254 if k == "Displacement" else v) for k, v in pdata.items()}
    with open(path, "w") as f:
        f.write('<?xml version="1.0"?>\n<VTKFile type="UnstructuredGrid" version="0.1" byte_order="LittleEndian" header_type="UInt32">\n'
                f'<UnstructuredGrid><Piece NumberOfPoints="{len(pts)}" NumberOfCells="{len(cells)}">\n<PointData>\n')
        for name, a in pdata.items():
            a = np.asarray(a, np.float32); nc = 1 if a.ndim == 1 else a.shape[1]
            f.write(f'<DataArray type="Float32" Name="{name}" NumberOfComponents="{nc}" format="binary">{b64(a)}</DataArray>\n')
        f.write('</PointData>\n<Points><DataArray type="Float32" NumberOfComponents="3" format="binary">'
                f'{b64(np.asarray(pts, np.float32))}</DataArray></Points>\n<Cells>\n')
        conn = np.array([n for c in cells for n in c], np.int32)
        off = np.cumsum([len(c) for c in cells]).astype(np.int32)
        f.write(f'<DataArray type="Int32" Name="connectivity" format="binary">{b64(conn)}</DataArray>\n'
                f'<DataArray type="Int32" Name="offsets" format="binary">{b64(off)}</DataArray>\n'
                f'<DataArray type="UInt8" Name="types" format="binary">{b64(np.full(len(cells), 12, np.uint8))}</DataArray>\n'
                '</Cells></Piece></UnstructuredGrid></VTKFile>\n')


RACK = []
RACKDIR = []


def post(model, frd):
    nodes, elems, steps = read_frd(frd)
    keep = {e: v for e, v in elems.items() if model.einfo.get(e, ("link",))[0] != "link" and len(v[1]) == 8}
    ids = sorted({n for _, con in keep.values() for n in con})
    idx = {n: k for k, n in enumerate(ids)}
    pts = np.array([nodes[n] for n in ids])
    cells = [[idx[n] for n in con] for _, con in keep.values()]
    # which allowable governs each node: list of (kind, data) from its elements
    nkind = defaultdict(set); nmem = defaultdict(set)
    for e, (_, con) in keep.items():
        info = model.einfo[e]
        key = ("ply", (info[1], info[2])) if info[0] == "ply" else ("beam", info[1])
        for n in con:
            nkind[n].add(key)
            if info[0] == "beam": nmem[n].add(info[2])
    os.makedirs(OUT, exist_ok=True)
    summary, frames = [], []
    env_u = np.zeros(len(ids))
    worst_disp = (0, None)
    for k, (st, case) in enumerate(zip(steps, CASES)):
        cd = C_D_SHORT if case[4] == "short" else 1.0
        U = np.array([st["U"].get(n, [0, 0, 0]) for n in ids])
        S = np.array([st["S"].get(n, [0] * 6) for n in ids])
        util = np.zeros(len(ids)); along = np.zeros(len(ids))
        sx, sy, sz, txy, tyz, tzx = S.T
        for j, n in enumerate(ids):
            best = 0
            for kind, d in nkind[n]:
                if kind == "ply":
                    grain, lv = d
                    sa, sc = (sx[j], sy[j]) if grain == "x" else (sy[j], sx[j])
                    u = max(abs(sa) / PLY[lv][3], abs(sc) / PLY[lv][4]) / cd
                else:
                    e = np.array(d); T = np.array([[sx[j], txy[j], tzx[j]], [txy[j], sy[j], tyz[j]], [tzx[j], tyz[j], sz[j]]])
                    u = abs(e @ T @ e) / FB["2x4"] / cd
                best = max(best, u)
            util[j] = best
        vm = np.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + tyz ** 2 + tzx ** 2))
        env_u = np.maximum(env_u, util)
        sf = np.minimum(1 / np.maximum(util, 1e-9), 10)
        uz = -U[:, 2]
        if uz.max() > worst_disp[0]: worst_disp = (uz.max(), U)
        is_ply = np.array([any(kd[0] == "ply" for kd in nkind[n]) for n in ids])
        jp = int(np.argmax(np.where(is_ply, util, -1))); jb = int(np.argmax(np.where(~is_ply, util, -1)))
        jd = int(np.argmax(np.where(is_ply, uz, -1)))
        summary.append((case[0], case[4], uz[jd], pts[jd], util[jp], pts[jp], util[jb], pts[jb]))
        if len(case) > 6:                       # racking: sideways sway of the work top + worst members
            mw = defaultdict(float)
            for j, n in enumerate(ids):
                for mname in nmem[n]: mw[mname] = max(mw[mname], util[j])
            sway = float(np.max(np.hypot(U[is_ply, 0], U[is_ply, 1]))) if is_ply.any() else 0.0
            # in-plane vs out-of-plane movement of each leg ladder at its frame level (z -7..0)
            for lg, ip in (("Leg 1", 1), ("Leg 2", 0)):
                sel = [j for j, n in enumerate(ids) if any(m.startswith(lg) for m in nmem[n]) and -7.5 <= pts[j][2] <= 0.5]
                if sel:
                    RACKDIR.append((case[0], lg, float(np.max(np.abs(U[sel, ip]))), float(np.max(np.abs(U[sel, 1 - ip])))))
            RACK.append((case[0], sway, sorted(mw.items(), key=lambda kv: -kv[1])[:5]))
        path = os.path.join(OUT, f"case_{k + 1:02d}.vtu")
        write_vtu(path, pts, cells, {"Displacement": U, "Deflection (down, in)": uz, "Utilization": util,
                                     "Strength factor": sf, "von Mises (psi)": vm, "Sxx (psi)": sx, "Syy (psi)": sy,
                                     "Szz (psi)": sz})
        frames.append(path)
    sf = np.minimum(1 / np.maximum(env_u, 1e-9), 10)
    path = os.path.join(OUT, "case_00_envelope.vtu")
    write_vtu(path, pts, cells, {"Displacement": worst_disp[1], "Deflection (down, in)": -worst_disp[1][:, 2],
                                 "Utilization": env_u, "Strength factor": sf})
    return summary, [path] + frames


def main():
    t0 = time.time()
    g = json.load(open(GEOM))
    m = Model(g); m.build()
    os.makedirs(OUT, exist_ok=True)
    inp = os.path.join(OUT, "bench.inp")
    stats = m.write(inp)
    print("model:", stats, flush=True)
    with open(os.path.join(OUT, "joints.txt"), "w") as f:
        for kind, a, b in sorted(m.joint_log): f.write(f"{kind:9s} {a}  ->  {b}\n")
    env = dict(os.environ, OMP_NUM_THREADS=str(os.cpu_count()), CCX_NPROC_EQUATION_SOLVER="1")
    r = subprocess.run(["ccx", "-i", "bench"], cwd=OUT, env=env, capture_output=True, text=True)
    log = r.stdout + r.stderr
    open(os.path.join(OUT, "ccx.log"), "w").write(log)
    if "Job finished" not in log:
        print(log[-3000:]); sys.exit(1)
    print(f"solved in {time.time() - t0:.0f} s", flush=True)
    summary, files = post(m, os.path.join(OUT, "bench.frd"))
    rows = ["| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |",
            "|---|---|---|---|---|---|"]
    fmt = lambda p: f"({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})"
    for k, (n, dur, d, pd, up, pp, ub, pb) in enumerate(summary, 1):
        rows.append(f"| {k} | {n} | {dur} | {d:.3f}\" {fmt(pd)} | {up:.0%} {fmt(pp)} | {ub:.0%} {fmt(pb)} |")
    txt = ("# FEM results (CalculiX, freecad/fem_run.py)\n\n"
           f"Model: {stats['nodes']} nodes, {stats['elements']} elements, {stats['links']} rigid links, "
           f"{stats['pins']} hanger pins. Plywood cross-axis stiffness {CROSS_RATIO:.0%}.\n\n"
           "Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). "
           "Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).\n\n"
           + "\n".join(rows) + "\n")
    if RACK:
        txt += ("\n## Moving the bench (racking)\n\nHorizontal shove spread over the level-1 top (short duration, x1.6). "
                "Sway = largest sideways movement of the plywood tops. Joints are modelled as in the rest of the FEM "
                "(face laps rigid, butts pinned), so the ladders' rigid cleat / mount laps carry the racking: see "
                "docs/structural-analysis.md for the joint check.\n\n| Case | Sway | Worst members |\n|---|---|---|\n")
        for n, sway, top in RACK:
            txt += f"| {n} | {sway:.3f}\" | " + ", ".join(f"{m} {u:.0%}" for m, u in top) + " |\n"
        txt += ("\nLeg ladder movement at frame level (in its own plane = racking; out of plane = the ladder bending "
                "sideways, i.e. the bench twisting about that leg):\n\n| Case | Ladder | In-plane | Out-of-plane |\n|---|---|---|---|\n")
        for n, lg, a, b in RACKDIR:
            txt += f"| {n} | {lg} | {a:.3f}\" | {b:.3f}\" |\n"
    open(os.path.join(OUT, "summary.md"), "w").write(txt)
    json.dump({"frames": [os.path.basename(f) for f in files], "cases": ["Envelope (worst of all cases)"] + [c[0] for c in CASES]},
              open(os.path.join(OUT, "frames.json"), "w"), indent=1)
    print(txt)
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
