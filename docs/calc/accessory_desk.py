# /// script
# dependencies = ["numpy"]
# ///
"""Accessory desk mount on Leg 2 (rev 2): outer post alone vs two brackets; with/without plates and gussets.

The accessory desk (placeholder "Accessory Desk": 30 x 19.0, x 30.05..60.05, y -64.08..-45.065, top z 19.71,
46.7" above the floor) sits in front of Leg 2's outside face (y = -45). Rev 2: the top is 1/2" plywood, so the arm tops
are at z 19.21. A 1x2 apron on edge under the front edge (y -64.08..-63.33) stiffens the 1/2" top; both arms end
against it, 3/4" back from the front edge (tip y -63.33), hidden under the top.

Bracket, one per support line (x 58.25 on the outer post, x 31.75 on the inner post):
- Upright: 2x4 against the post's front face.
- Arm:     2x4 on edge, top z 19.21, to y -63.33.
- Brace:   2x4 at 45 deg, upright front face to arm underside (outer edge meets the arm at y -59.5).
- Bolts:   2 x 3/8"-16 per bracket through post + upright, head on the post's back (inside) face, tee-nut let into the
           upright's front face. The inner post stops at z 0, so the inner upright runs down and bolts at z -9 and -23
           (clear of Cleat L1 and the frame mount behind the post, z -7..0). The outer bolts are at z 3.5 and 13.

Variants:
- A    outer post only: rev-1 T bracket on the outer post + a 2x4-on-edge desk frame cantilevered to x 30 (rigid joints).
- B-T+G  rev 1: plate (2x4 flat on the post) + upright on edge = T section, 1/2" ply gussets (rigid joints).
- B-T    as rev 1 without gussets: arm butted to the plate and brace ends are pins (screwed butt joints).
- B-U    no plates, no gussets: upright = one 2x4 on edge (1.5 x 3.5, the 1.5 face on the post), arm on top of it with
         a glued end half-lap; modelled as pins at the arm-upright corner and both brace ends (conservative).

Model: 3D frame (Euler-Bernoulli beams, St-Venant torsion, end releases by static condensation). Posts are continuous
beams on pins where the leg is held: floor (z -27), level-1 mount bolts (z -1.75) and, for the outer post, the level-2
mount (z 29.5). Bolts are springs: 41,335 lb/in shear (NDS slip modulus, 3/8") and 150,000 lb/in axial. Upright-to-post
bearing is a row of compression-only springs, iterated until the contact set is stable. Desk load goes to the arms by the
lever rule along x and is spread along each arm by desk depth. The desk board itself is checked separately as an
orthotropic plywood grillage on the two arm lines.

Run: uv run accessory_desk.py > results_accessory_desk.md
"""
import contextlib
import io
from math import atan2, degrees, hypot, sqrt

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):     # connections.py prints its report on import
    import connections as C

E, G = 1.4e6, 1.4e6 / 16
EMIN = 510000.0
FB, FV, FC, CD_SHORT = 1312.0, 135.0, 1150 * 1.15, 1.6     # SPF No.2 2x4 (Fb, Fc with CF), short-duration factor
FC_PERP = 425.0
D_BOLT = 0.375
K_SHEAR = 180000 * D_BOLT**1.5
K_AXIAL = 150000.0
LB_PER_IN3 = 26 / 1728

DESK_X = (30.05, 60.05)
DESK_Y = (-64.08, -45.065)
DESK_T = 0.5
DESK_W = 30 * 19.0 / 144 * 1.5                       # 1/2" ply ~1.5 psf -> ~6 lb
LIVE, LEAN = 50.0, 100.0
Z_TOP = 19.71 - DESK_T                               # arm top 19.21
Z_ARM = Z_TOP - 1.75
Z_AB = Z_TOP - 3.5                                   # arm underside
Y_TIP = DESK_Y[0] + 0.75                             # -63.33: arm ends butt the 1x3 apron under the front edge
Y_BR = -59.5                                         # brace outer edge meets the arm here
Y_POST, Y_FACE = -44.25, -45.0
X_IN, X_OUT = 31.75, 58.25
BOLTS = {"outer": [3.5, 13.0], "inner": [-9.0, -23.0]}
Z_BOT = {"outer": 1.5, "inner": -25.5}


# --------------------------------------------------------------------------- sections
def rect(w, h, w_dir):
    b, t = max(w, h), min(w, h)
    alpha = 0.208 + (0.258 - 0.208) * min((b / t - 1) / 1.5, 1.0)
    beta = (1 / 3) * (1 - 0.63 * t / b)
    return dict(A=w * h, Iw=h * w**3 / 12, Ih=w * h**3 / 12, J=beta * b * t**3,
                Sw=h * w**2 / 6, Sh=w * h**2 / 6, tau_t=1 / (alpha * b * t * t), w_dir=np.array(w_dir, float))


def tee():
    Iy = 3.5 * 1.5**3 / 12 + 5.25 * 1.25**2 + 1.5 * 3.5**3 / 12 + 5.25 * 1.25**2
    Ix = 1.5 * 3.5**3 / 12 + 3.5 * 1.5**3 / 12
    J = 2 * (1 / 3) * (1 - 0.63 * 1.5 / 3.5) * 3.5 * 1.5**3
    return dict(A=10.5, Iw=Iy, Ih=Ix, J=J, Sw=Iy / 3.0, Sh=Ix / 1.75, tau_t=1.5 / J, w_dir=np.array([0, 1.0, 0]))


S_ARM_Y = rect(1.5, 3.5, [1, 0, 0])
S_RAIL_X = rect(1.5, 3.5, [0, 1, 0])
S_BRACE = rect(1.5, 3.5, [1, 0, 0])
S_POST = rect(1.5, 3.5, [0, 1, 0])        # post along z: 1.5 in y (weak), 3.5 in x
S_UPR = rect(1.5, 3.5, [1, 0, 0])         # upright on edge along z: 1.5 in x, 3.5 in y (strong for tipping)
S_TEE = tee()
RIGID = dict(A=1e3, Iw=1e5, Ih=1e5, J=1e5, Sw=1e9, Sh=1e9, tau_t=0, w_dir=None)
PIN_A, PIN_B, PIN_AB = [4, 5], [10, 11], [4, 5, 10, 11]

# variant geometry: centroid line of the upright, its front face, section, bearing width, rigid joints?
VARIANTS = {
    "B-T+G": dict(y_line=-47.0, y_upc=-48.25, y_front=-50.0, sec=S_TEE, bear_w=3.5, pins=False,
                  label="T (plate + upright), gussets"),
    "B-T": dict(y_line=-47.0, y_upc=-48.25, y_front=-50.0, sec=S_TEE, bear_w=3.5, pins=True,
                label="T (plate + upright), no gussets"),
    "B-U": dict(y_line=-46.75, y_upc=-46.75, y_front=-48.5, sec=S_UPR, bear_w=1.5, pins=True,
                label="upright only (no plate, no gussets)"),
}


class Model:
    def __init__(self):
        self.xyz, self.key, self.el, self.spr, self.fix, self.loads = [], {}, [], [], {}, {}

    def n(self, x, y, z):
        k = (round(x, 4), round(y, 4), round(z, 4))
        if k not in self.key:
            self.key[k] = len(self.xyz)
            self.xyz.append(np.array(k, float))
        return self.key[k]

    def line(self, pts, sec, tag, rel_first=(), rel_last=(), rel_all=()):
        ids = [self.n(*p) for p in pts]
        nseg = len(ids) - 1
        for s, (a, b) in enumerate(zip(ids, ids[1:])):
            rel = list(rel_all) + (list(rel_first) if s == 0 else []) + (list(rel_last) if s == nseg - 1 else [])
            self.el.append(dict(a=a, b=b, sec=sec, tag=tag, rel=sorted(set(rel))))
            if sec is not RIGID:
                w = sec["A"] * np.linalg.norm(self.xyz[b] - self.xyz[a]) * LB_PER_IN3
                for i in (a, b):
                    self.add_load(i, [0, 0, -w / 2])
        return ids

    def add_load(self, i, f):
        v = self.loads.setdefault(i, np.zeros(6))
        v[:3] += f

    def spring(self, a, b, k, tag, contact=False):
        self.spr.append(dict(a=a, b=b, k=np.array(k, float), tag=tag, contact=contact, active=True))


def elem_k(xa, xb, s, rel):
    L = np.linalg.norm(xb - xa)
    ex = (xb - xa) / L
    wd = s["w_dir"] if s["w_dir"] is not None else (np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0]))
    ey = wd - wd.dot(ex) * ex
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    A, Iz, Iy, J = s["A"], s["Iw"], s["Ih"], s["J"]
    k = np.zeros((12, 12))

    def put(i, j, v):
        k[i, j] += v
        if i != j:
            k[j, i] += v
    EA, GJ = E * A / L, G * J / L
    for i, j, v in [(0, 0, EA), (6, 6, EA), (0, 6, -EA), (3, 3, GJ), (9, 9, GJ), (3, 9, -GJ)]:
        put(i, j, v)
    for (I, d, r, sg) in [(Iz, 1, 5, 1), (Iy, 2, 4, -1)]:
        a, b, c = 12 * E * I / L**3, 6 * E * I / L**2, E * I / L
        for i, j, v in [(d, d, a), (d + 6, d + 6, a), (d, d + 6, -a), (d, r, sg * b), (d, r + 6, sg * b),
                        (d + 6, r, -sg * b), (d + 6, r + 6, -sg * b), (r, r, 4 * c), (r + 6, r + 6, 4 * c),
                        (r, r + 6, 2 * c)]:
            put(i, j, v)
    if rel:      # static condensation of released end rotations
        r = list(rel)
        kk = [i for i in range(12) if i not in r]
        kc = np.zeros((12, 12))
        kc[np.ix_(kk, kk)] = k[np.ix_(kk, kk)] - k[np.ix_(kk, r)] @ np.linalg.solve(k[np.ix_(r, r)], k[np.ix_(r, kk)])
        k = kc
    R = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for q in range(4):
        T[3 * q:3 * q + 3, 3 * q:3 * q + 3] = R
    return k, T, L


def solve(m):
    nd = 6 * len(m.xyz)
    F = np.zeros(nd)
    for i, v in m.loads.items():
        F[6 * i:6 * i + 6] += v
    cache = [elem_k(m.xyz[e["a"]], m.xyz[e["b"]], e["sec"], e["rel"]) for e in m.el]
    K0 = np.zeros((nd, nd))
    for e, (k, T, _) in zip(m.el, cache):
        dofs = np.r_[6 * e["a"]:6 * e["a"] + 6, 6 * e["b"]:6 * e["b"] + 6]
        K0[np.ix_(dofs, dofs)] += T.T @ k @ T
    for i, dl in m.fix.items():
        for d in dl:
            K0[6 * i + d, 6 * i + d] += 1e12
    K0 += np.eye(nd) * 1e-3          # tiny regularisation for rotation DOFs left free at pinned nodes
    for s in m.spr:
        s["active"] = True
    for _ in range(40):
        K = K0.copy()
        for s in m.spr:
            if s["active"]:
                for d in range(3):
                    ia, ib = 6 * s["a"] + d, 6 * s["b"] + d
                    K[ia, ia] += s["k"][d]; K[ib, ib] += s["k"][d]
                    K[ia, ib] -= s["k"][d]; K[ib, ia] -= s["k"][d]
        u = np.linalg.solve(K, F)
        changed = False
        for s in m.spr:
            if s["contact"]:
                want = u[6 * s["a"] + 1] - u[6 * s["b"] + 1] > 0
                if want != s["active"]:
                    s["active"], changed = want, True
        if not changed:
            break
    els = []
    for e, (k, T, L) in zip(m.el, cache):
        if e["sec"] is RIGID:
            continue
        ue = np.r_[u[6 * e["a"]:6 * e["a"] + 6], u[6 * e["b"]:6 * e["b"] + 6]]
        f = k @ T @ ue
        s = e["sec"]
        sig = abs(f[0]) / s["A"] + max(abs(f[4]) / s["Sh"] + abs(f[5]) / s["Sw"], abs(f[10]) / s["Sh"] + abs(f[11]) / s["Sw"])
        tau = 1.5 * max(abs(f[1]), abs(f[2])) / s["A"] + abs(f[3]) * s["tau_t"]
        els.append(dict(tag=e["tag"], sig=sig, tau=tau, N=-f[0], L=L))     # N > 0 compression
    sprs = []
    for s in m.spr:
        if s["contact"]:
            continue
        du = u[6 * s["b"]:6 * s["b"] + 3] - u[6 * s["a"]:6 * s["a"] + 3]
        f = s["k"] * du
        sprs.append(dict(tag=s["tag"], shear=hypot(f[0], f[2]), tension=f[1], fx=f[0], fz=f[2]))
    return u, els, sprs


# --------------------------------------------------------------------------- builders
def post(m, x, z_top_support, z_end, extra_z):
    zs = sorted(set([-27.0, -1.75, z_end] + ([z_top_support] if z_top_support else []) + list(extra_z)))
    m.line([(x, Y_POST, z) for z in zs], S_POST, "post " + ("outer" if x > 45 else "inner"))
    for z in [-27.0, -1.75] + ([z_top_support] if z_top_support else []):
        m.fix[m.n(x, Y_POST, z)] = [0, 1, 2, 5]


def brace_z(y):
    """Brace centreline height at y (45 deg, outer edge through (Y_BR, Z_AB), 3.5 wide)."""
    return Z_AB + 3.5 / sqrt(2) - (y - Y_BR)


def bracket(m, x, side, v):
    bolts, z_bot = BOLTS[side], Z_BOT[side]
    z_post_top = 31.25 if side == "outer" else 0.0
    yl, yu = v["y_line"], v["y_upc"]
    z_foot = brace_z(yu)
    y_head = Y_BR + 3.5 / sqrt(2) - (Z_ARM - Z_AB)          # brace centreline meets the arm centreline
    zc = [round(z, 3) for z in np.arange(z_bot + 0.25, min(Z_TOP, z_post_top), 1.75)
          if all(abs(z - b) > 0.6 for b in bolts) and abs(z - z_foot) > 0.3]
    zs = sorted(set([z_bot, z_foot, Z_ARM] + bolts + zc))
    m.line([(x, yl, z) for z in zs], v["sec"], f"{side} upright")
    if yu != yl:
        m.line([(x, yl, z_foot), (x, yu, z_foot)], RIGID, "rigid")
    pins = v["pins"]
    m.line([(x, yu, z_foot), (x, y_head, Z_ARM)], S_BRACE, f"{side} brace", rel_all=PIN_AB if pins else ())
    ys = sorted(set([yl, -49.5, -52.0, -54.5, -57.0, y_head, -61.25, -62.5, Y_TIP]), reverse=True)
    m.line([(x, y, Z_ARM) for y in ys], S_ARM_Y, f"{side} arm", rel_first=PIN_A if pins else ())
    m.line([(x, Y_TIP, Z_ARM), (x, DESK_Y[0], Z_ARM)], RIGID, "rigid")
    kb = 70000 * v["bear_w"] * 1.75 / 3.0
    for z in zs:
        if z > z_post_top or z in (z_foot, Z_ARM):
            continue
        a_f, p_f = m.n(x, Y_FACE, z), m.n(x, Y_FACE + 1e-3, z)
        m.line([(x, yl, z), (x, Y_FACE, z)], RIGID, "rigid")
        m.line([(x, Y_POST, z), (x, Y_FACE + 1e-3, z)], RIGID, "rigid")
        if z in bolts:
            m.spring(a_f, p_f, [K_SHEAR, K_AXIAL, K_SHEAR], f"{side} bolt z {z:g}")
        else:
            m.spring(a_f, p_f, [0, kb, 0], "bearing", contact=True)
    return {y: m.n(x, y, Z_ARM) for y in ys + [DESK_Y[0]]}, zs


def arm_loads(m, arm_nodes, total):
    ys = np.array(sorted(arm_nodes))
    strips = np.linspace(DESK_Y[0], DESK_Y[1], 81)
    for y in (strips[1:] + strips[:-1]) / 2:
        m.add_load(arm_nodes[ys[np.argmin(abs(ys - y))]], [0, 0, -total / 80])


def lever(xp):
    s_out = (xp - X_IN) / (X_OUT - X_IN)
    return 1 - s_out, s_out


def build(opt, case, selfweight=True):
    m = Model()
    v = VARIANTS["B-T+G" if opt == "A" else opt]
    arm_o, zs_o = bracket(m, X_OUT, "outer", v)
    post(m, X_OUT, 29.5, 31.25, [z for z in zs_o if z <= 31.25])
    if opt != "A":
        arm_i, zs_i = bracket(m, X_IN, "inner", v)
        post(m, X_IN, None, 0.0, [z for z in zs_i if z <= 0])
    else:
        yb, yf = -47.25, -62.5
        m.line([(X_OUT, v["y_line"], Z_ARM), (X_OUT, yb, Z_ARM)], RIGID, "rigid")
        m.line([(x, yb, Z_ARM) for x in [X_OUT, 52.0, 45.0, 38.0, X_IN, DESK_X[0]]], S_RAIL_X, "back rail")
        ys = [yb, -49.5, -52.0, -54.5, -57.0, -58.775, -61.25, yf, Y_TIP]
        m.line([(X_IN, y, Z_ARM) for y in ys], S_ARM_Y, "left arm")
        m.line([(X_IN, Y_TIP, Z_ARM), (X_IN, DESK_Y[0], Z_ARM)], RIGID, "rigid")
        m.line([(x, yf, Z_ARM) for x in [X_IN, 38.0, 45.0, 52.0, X_OUT]], S_RAIL_X, "front rail")
        arm_i = {y: m.n(X_IN, y, Z_ARM) for y in ys + [DESK_Y[0]]}
    if not selfweight:
        m.loads = {}
    uni = (DESK_W if "D" in case else 0) + (LIVE if "L" in case else 0)
    si, so = lever(sum(DESK_X) / 2)
    if uni:
        arm_loads(m, arm_i, uni * si)
        arm_loads(m, arm_o, uni * so)
    for xp in case.get("P", []):
        pi, po = lever(xp)
        m.add_load(arm_i[DESK_Y[0]], [0, 0, -LEAN * pi])
        m.add_load(arm_o[DESK_Y[0]], [0, 0, -LEAN * po])
    return m, arm_i, arm_o


def run(opt, case, selfweight=True):
    m, arm_i, arm_o = build(opt, case, selfweight)
    u, els, sprs = solve(m)
    di, do = -u[6 * arm_i[DESK_Y[0]] + 2], -u[6 * arm_o[DESK_Y[0]] + 2]

    def front(xp):
        return di + (xp - X_IN) / (X_OUT - X_IN) * (do - di)
    f = [front(DESK_X[0]), front(45.05), front(DESK_X[1])]
    return dict(front=f, front_max=max(f), els=els, sprs=sprs)


def bolt_z(fx, fz, cd):
    ang = degrees(atan2(abs(fx), abs(fz) + 1e-9))
    f = C.fe(ang, D_BOLT)
    return C.z_single_shear(D_BOLT, 1.5, 1.5, f, f, ang)[0] * cd


T_CAP = FC_PERP * (1 + 0.375 / 1.0) * np.pi / 4 * (1.0**2 - 0.41**2)     # 1" OD tee-nut / washer, Cb


def fc_prime(L, cd):
    fcs = FC * cd
    fce = 0.822 * EMIN / (L / 1.5)**2
    r = fce / fcs
    cp = (1 + r) / 1.6 - sqrt(((1 + r) / 1.6)**2 - r / 0.8)
    return fcs * cp


CASES = [
    ("service: desk + 50 lb spread", dict(D=1, L=1), 1.0),
    ("short: + 100 lb front edge, middle", dict(D=1, L=1, P=[45.05]), CD_SHORT),
    ("short: + 100 lb front edge, inner corner", dict(D=1, L=1, P=[DESK_X[0]]), CD_SHORT),
    ("short: + 100 lb front edge, outer corner", dict(D=1, L=1, P=[DESK_X[1]]), CD_SHORT),
]


def check(opt):
    live = run(opt, dict(L=1), selfweight=False)
    rows, worst = [], (0, "")
    for name, case, cd in CASES:
        r = run(opt, case)
        mem = [e for e in r["els"] if not e["tag"].startswith("post")]
        u_list = []
        for e in mem:
            u_list.append((e["sig"] / (FB * cd), f"{e['tag']} bending {e['sig']:.0f}/{FB*cd:.0f} psi"))
            u_list.append((e["tau"] / (FV * cd), f"{e['tag']} shear+torsion {e['tau']:.0f}/{FV*cd:.0f} psi"))
            if "brace" in e["tag"] and e["N"] > 0:
                fcp = fc_prime(15.6, cd)
                u_list.append((e["N"] / 5.25 / fcp, f"{e['tag']} compression {e['N']/5.25:.0f}/{fcp:.0f} psi"))
        po = max((e["sig"] for e in r["els"] if e["tag"] == "post outer"), default=0)
        pi = max((e["sig"] for e in r["els"] if e["tag"] == "post inner"), default=0)
        u_list += [(po / (FB * cd), f"outer post {po:.0f} psi"), (pi / (FB * cd), f"inner post {pi:.0f} psi")]
        for s in r["sprs"]:
            z = bolt_z(s["fx"], s["fz"], cd)
            u_list.append((s["shear"] / z, f"{s['tag']} shear {s['shear']:.0f}/{z:.0f} lb"))
            u_list.append((max(s["tension"], 0) / T_CAP, f"{s['tag']} tension {max(s['tension'],0):.0f}/{T_CAP:.0f} lb"))
        u_list.sort(reverse=True)
        rows.append((name, r, u_list[0], [x for x in u_list if "bolt" in x[1]][0], po, pi))
        if u_list[0][0] > worst[0]:
            worst = u_list[0]
    return live, rows, worst


# --------------------------------------------------------------------------- desk board grillage (1/2" ply)
PLY = {"1/2\" ply": dict(EIx=125000.0, EIy=25000.0, FbSx=370.0, t=0.5),     # APA 32/16: lb-in2/ft, lb-in/ft
       "3/4\" ply": dict(EIx=300000.0, EIy=100000.0, FbSx=750.0, t=0.75)}  # APA 48/24 (reference)
G_PLY = 90000.0                                                              # as plywood_tops.py
APRONS = {None: None, "1x2": (0.75, 1.5), "1x3": (0.75, 2.5)}                # on edge under the front edge (t, h)


def ply_grid(p, loads, apron=None):
    """Orthotropic grillage (Hambly, as plywood_tops.py), face grain along x (the 30" length); line supports at the
    arms (rigid). Strip torsion GJ = G t^3/6 per unit width. An apron is an extra beam on the front row, screwed to
    the arm ends (supported there). Returns max sag, front-edge mid and corner sag, max ply moment per ft along the
    grain, max apron stress."""
    ap = APRONS[apron]
    EIa = 1.4e6 * ap[0] * ap[1]**3 / 12 if ap else 0.0
    xs = np.unique(np.r_[np.linspace(DESK_X[0], X_IN, 3), np.linspace(X_IN, X_OUT, 27), np.linspace(X_OUT, DESK_X[1], 3)])
    ys = np.unique(np.r_[np.linspace(DESK_Y[0], Y_TIP, 3), np.linspace(Y_TIP, DESK_Y[1], 19)])
    nx, ny = len(xs), len(ys)
    idx = lambda i, j: j * nx + i
    nd = 3 * nx * ny                                  # w, rot about x, rot about y
    K = np.zeros((nd, nd))

    def beam(a, b, L, EI, GJ, axis):
        k = EI / L**3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                  [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
        r, q = (2, 1) if axis == "x" else (1, 2)
        d = [3 * a, 3 * a + r, 3 * b, 3 * b + r]
        K[np.ix_(d, d)] += k
        dt = [3 * a + q, 3 * b + q]
        K[np.ix_(dt, dt)] += GJ / L * np.array([[1, -1], [-1, 1]])
        return k, d
    xel = []
    for j in range(ny):
        wy = (ys[min(j + 1, ny - 1)] - ys[max(j - 1, 0)]) / 2
        EIp = p["EIx"] / 12 * wy
        EI = EIp + (EIa if j == 0 else 0)
        for i in range(nx - 1):
            k, d = beam(idx(i, j), idx(i + 1, j), xs[i + 1] - xs[i], EI, G_PLY * p["t"]**3 / 6 * wy, "x")
            xel.append((k, d, wy, EIp / EI))
    for i in range(nx):
        wx = (xs[min(i + 1, nx - 1)] - xs[max(i - 1, 0)]) / 2
        for j in range(ny - 1):
            beam(idx(i, j), idx(i, j + 1), ys[j + 1] - ys[j], p["EIy"] / 12 * wx, G_PLY * p["t"]**3 / 6 * wx, "y")
    F = np.zeros(nd)
    for (xp, yp, P, patch) in loads:
        if patch is None:
            x0, x1, y0, y1 = DESK_X[0], DESK_X[1], DESK_Y[0], DESK_Y[1]
        else:
            x0, x1 = max(xp - patch[0] / 2, DESK_X[0]), min(xp + patch[0] / 2, DESK_X[1])
            if x1 - x0 < patch[0]:                       # keep the full patch width inside the desk
                x0, x1 = (DESK_X[0], DESK_X[0] + patch[0]) if xp < 45 else (DESK_X[1] - patch[0], DESK_X[1])
            y0, y1 = yp, yp + patch[1]
        sel = [(i, j) for i in range(nx) for j in range(ny) if x0 - 1e-6 <= xs[i] <= x1 + 1e-6 and y0 - 1e-6 <= ys[j] <= y1 + 1e-6]
        wts = np.array([(xs[min(i + 1, nx - 1)] - xs[max(i - 1, 0)]) * (ys[min(j + 1, ny - 1)] - ys[max(j - 1, 0)]) for i, j in sel])
        for (i, j), wt in zip(sel, wts):
            F[3 * idx(i, j)] -= P * wt / wts.sum()
    for i, x in enumerate(xs):
        if abs(x - X_IN) < 1e-6 or abs(x - X_OUT) < 1e-6:
            for j, y in enumerate(ys):
                if y >= Y_TIP - 1e-6 or (ap and j == 0):
                    K[3 * idx(i, j), 3 * idx(i, j)] += 1e12
    K += np.eye(nd) * 1e-6
    u = np.linalg.solve(K, F)
    w = -u[0::3]
    mx, sa = 0, 0
    for k, d, wy, share in xel:
        f = k @ u[d]
        m = max(abs(f[1]), abs(f[3]))
        mx = max(mx, m * share / wy * 12)
        if ap and share < 1:
            sa = max(sa, m * (1 - share) / (ap[0] * ap[1]**2 / 6))
    imid = np.argmin(abs(xs - 45.05))
    return w.max(), w[idx(imid, 0)], w[idx(0, 0)], mx, sa


def main():
    print("## Accessory desk mount on Leg 2 (rev 2)\n")
    print(__doc__.split("Run:")[0].strip() + "\n")
    print("### Basis\n")
    print(f"- Loads: 1/2\" ply desk {DESK_W:.0f} lb + mount self-weight; service live {LIVE:g} lb spread over the desk; "
          f"short-duration {LEAN:g} lb on the front edge (y {DESK_Y[0]}) at the middle or a corner, on top of service.")
    print(f"- 2x4 allowables: Fb {FB:g}, Fv {FV:g}, Fc {FC:.0f} psi (with column stability for the brace, 15.6\" pinned, "
          f"1.5\" weak axis), x{CD_SHORT} short-duration. Stress = |N|/A + |My|/Sy + |Mz|/Sz; shear = 1.5V/A + torsion.")
    print(f"- Upright stiffness for forward tipping: T section {S_TEE['Iw']:.1f} in^4; one 2x4 on edge "
          f"{S_UPR['Ih']:.2f} in^4; the post alone (weak axis) {S_POST['Iw']:.2f} in^4.")
    print(f"- Bolt 3/8\" single shear (1.5\" on 1.5\", NDS yield): {bolt_z(0, 1, 1):.0f} lb along the grain, "
          f"{bolt_z(1, 0, 1):.0f} lb across, x1.6 short-duration. Tension limit: 1\" OD tee-nut / washer crushing side "
          f"grain, Fc_perp x Cb x A = {T_CAP:.0f} lb (no duration increase). Through-bolts have no withdrawal value.")
    print("- Typing limit: 1/8\" at the front edge under the 50 lb live load, brackets + desk board.\n")

    summary = {}
    for opt, title in (("A", "A: outer post only (T bracket + cantilevered desk frame)"),
                       ("B-T+G", "B-T+G: two brackets, T + gussets (rev 1)"),
                       ("B-T", "B-T: two brackets, T, no gussets"),
                       ("B-U", "B-U: two brackets, upright only, no plates, no gussets")):
        live, rows, worst = check(opt)
        summary[opt] = (live, rows, worst)
        print(f"### {title}\n")
        f = live["front"]
        print(f"Bracket sag at the front edge from the 50 lb live load: inner corner {f[0]:.3f}\", middle {f[1]:.3f}\", "
              f"outer corner {f[2]:.3f}\".\n")
        print("| Case | bracket sag at front edge in / mid / out | governing check | utilisation | worst bolt | post stress out / in |")
        print("|---|---|---|---|---|---|")
        for name, r, (u, what), (ub, wb), po, pi in rows:
            fr = r["front"]
            print(f"| {name} | {fr[0]:.3f} / {fr[1]:.3f} / {fr[2]:.3f}\" | {what} | {u:.2f} | {wb} ({ub:.2f}) | "
                  f"{po:.0f} / {pi:.0f} psi |")
        print(f"\nWorst utilisation: **{worst[0]:.2f}** ({worst[1]}).\n")

    # ---------------- desk board
    print("### Desk board between and beyond the arms\n")
    print("Orthotropic plywood grillage, face grain along the 30\" length, supported on the two arm lines (x 31.75, 58.25; "
          f"y {Y_TIP}..-45.065, treated as rigid: the bracket sag above adds to it). Overhangs: 1.7\" past each arm "
          "centre, 0.75\" past the arm tips, the back edge free. APA span-rated "
          "values: 1/2\" (32/16) EI 125,000 / 25,000 lb-in^2/ft, FbS 370 lb-in/ft along the face grain; 3/4\" (48/24) "
          "EI 300,000 / 100,000, FbS 750 for reference. Strip torsion G t^3/6 per width, G 90,000 psi (as plywood_tops.py). "
          "Leans are a 4\" x 2\" hand patch at the front edge; forearms are 5 patches of 10 lb, 3\" x 3\", 1\" in from the "
          "edge. Apron = 1x2 or 1x3 on edge glued and screwed under the front edge, ends screwed into the arm ends; "
          "apron stress vs 1312 psi (x1.6 short).\n")
    cases = [("50 lb spread", [(0, 0, LIVE, None)], 1.0),
             ("50 lb forearms near the front edge",
              [(x, DESK_Y[0] + 1.0, 10, (3, 3)) for x in (35, 40, 45, 50, 55)], 1.0),
             ("100 lb lean, front-edge middle (short)", [(45.05, DESK_Y[0], LEAN, (4, 2))], CD_SHORT),
             ("100 lb lean, front corner (short)", [(DESK_X[0], DESK_Y[0], LEAN, (4, 2))], CD_SHORT)]
    print("| Board | case | max sag | front edge mid | front corner | ply M along grain / FbS | apron stress / allow |")
    print("|---|---|---|---|---|---|---|")
    board = {}
    for pname, apron in (("1/2\" ply", None), ("1/2\" ply", "1x2"), ("1/2\" ply", "1x3"), ("3/4\" ply", None)):
        for cname, loads, cd in cases:
            wmax, wmid, wcor, mx, sa = ply_grid(PLY[pname], loads, apron)
            label = pname + (f" + {apron} apron" if apron else "")
            board[(label, cname)] = (wmax, mx / (PLY[pname]["FbSx"] * cd), sa / (FB * cd))
            ap_txt = f"{sa:.0f} / {FB*cd:.0f} ({sa/(FB*cd):.2f})" if apron else "-"
            print(f"| {label} | {cname} | {wmax:.3f}\" | {wmid:.3f}\" | {wcor:.3f}\" | {mx:.0f} / "
                  f"{PLY[pname]['FbSx']*cd:.0f} ({mx/(PLY[pname]['FbSx']*cd):.2f}) | {ap_txt} |")
    print()

    # ---------------- comparison
    print("### Comparison (typing sag = bracket + 1/2\" board, worst point)\n")
    print("| Variant | typing sag, 50 lb spread: bare 1/2\" / with 1x2 apron | forearms near the edge: bare / 1x2 apron | "
          "brackets: worst utilisation | governs |")
    print("|---|---|---|---|---|")
    bare, apr = "1/2\" ply", "1/2\" ply + 1x2 apron"
    for opt in ("A", "B-T+G", "B-T", "B-U"):
        live, rows, worst = summary[opt]
        fm = live["front_max"]
        print(f"| {opt} | {fm + board[(bare, '50 lb spread')][0]:.3f} / {fm + board[(apr, '50 lb spread')][0]:.3f}\" | "
              f"{fm + board[(bare, '50 lb forearms near the front edge')][0]:.3f} / "
              f"{fm + board[(apr, '50 lb forearms near the front edge')][0]:.3f}\" | {worst[0]:.2f} | {worst[1]} |")
    print("""
Findings:
- A (outer post only) still fails: the far front corner hangs on 2x4 torsion, 28" from the only support.
- Gussets are not needed. Without them the bracket is a triangle (arm in tension, brace in compression) and the joints
  only carry axial force; the pinned model differs from the rigid one by a few thousandths of an inch.
- Plates are not needed. A single 2x4 on edge as the upright is 5.4x stiffer for tipping than the post's weak axis and
  the T was far stronger than required. Bolting through the upright's 1.5" face into the post works: the bolt is 0.56"
  (1.5D) from each side of the 1.5" face, which NDS accepts for load along the grain (vertical, the governing direction).
  Sideways (x) load on these bolts is small; across the grain NDS wants 4D (1.5") from the loaded edge, so treat any
  sideways shear in the upright as carried by the desk screwed to both arms, not the bolt alone.
- The inner bracket has nothing closer to bolt to: the inner post stops at z 0, the upper stretcher (z -3.5..0) is only
  3.5" tall, starts at x 33.5 and already carries the leg bolt heads at z -1.75, and Cleat L1 is on the back face. So the
  inner upright runs down to two bolts in the inner post at z -9 and -23 (14" couple).
- Two bolts per bracket are enough. The governing check is tension in the top bolt when someone leans on a front corner.
- 1/2" ply top: fine for the 50 lb spread typing load (0.05" board + 0.01" brackets), but a 100 lb lean at the middle of
  the front edge overstresses it about 2.2x and sags it about 1/2". The smallest fix is a 1x2 on edge glued and screwed
  under the front edge, ends screwed into the arm ends: ply 0.47, apron 0.73, sag under 0.1". Widening the arm spacing
  is not possible (the arms sit on the posts) and would only lengthen the weak span.
- Recommended: B-U + 1x2 apron. Three 2x4 pieces per bracket, 2 bolts each, no plates, no gussets.
""")


if __name__ == "__main__":
    main()
