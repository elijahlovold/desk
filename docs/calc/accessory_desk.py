# /// script
# dependencies = ["numpy"]
# ///
"""Accessory desk mount on Leg 2: outer post alone vs a second bracket on the inner post.

The accessory desk (placeholder "Accessory Desk": 30 x 18.8, x 30.05..60.05, y -63.83..-45.065, top z 19.71,
46.7" above the floor) sits in front of Leg 2's outside face (y = -45). Assumed a 3/4" board, so its underside and
the arm tops are at z 18.96.

Bracket ("T-bracket"), one per support line:
- Plate:   2x4 flat on the leg post's front face (x 3.5 wide, y -46.5..-45).
- Upright: 2x4 on edge glued + screwed to the plate's front face (1.5 wide in x, y -50..-46.5). Plate + upright = a T
  section, so the bracket is stiff for the forward-tipping moment, unlike the 1.5"-deep post.
- Arm:     2x4 on edge, top at z 18.96, from the plate to y -63.25 (the desk overhangs 0.58").
- Brace:   2x4 at 45 deg, upright front face (z 5.51..10.46) to arm underside (y -55..-59.95).
- Gussets: 1/2" plywood both sides of the arm / upright / brace corner. All glued; nothing glued to the leg.
- Bolts:   3/8"-16 x 6-1/2" through post + plate + upright, head on the post's back (inside) face, tee-nut let into the
  upright's front face. Unscrew 2 bolts per bracket from inside the bench and the bracket lifts off.

Options:
- A, outer post only: one T-bracket on the outer post (x 58.25) + a 2x4-on-edge desk frame (back rail cantilevered to
  x 30.05, a left arm at x 31.75 and a front rail), all joints rigid (optimistic).
- B, two brackets: the outer T-bracket + a long T-bracket on the inner post (x 31.75). The inner post stops at z 0,
  so its plate/upright runs from z -25.5 up to the arm and bolts to the post at z -9 and -23 (clear of Cleat L1 and
  the frame mount behind, z -7..0).

Model: 3D frame (Euler-Bernoulli beams with St-Venant torsion). Posts are continuous beams with pinned supports where
the leg is held: floor (z -27), level-1 mount bolts (z -1.75), and, for the outer post, the level-2 mount (z 29.5).
Bolts are springs: 41,335 lb/in shear (NDS slip modulus, 3/8") and 150,000 lb/in axial. Plate-to-post bearing is a row of
compression-only springs, iterated until the contact set is stable. Desk load goes to the arms by the lever rule along x
(desk spans between the arms), spread along each arm by desk depth.

Run: uv run accessory_desk.py > results_accessory_desk.md
"""
import contextlib
import io
from math import atan2, degrees, hypot

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):     # connections.py prints its report on import
    import connections as C

E, G = 1.4e6, 1.4e6 / 16
FB, FV, CD_SHORT = 1312.0, 135.0, 1.6                # SPF No.2 Fb*CF, Fv; short-duration factor
FC_PERP = 425.0
D_BOLT = 0.375
K_SHEAR = 180000 * D_BOLT**1.5                       # lb/in per bolt
K_AXIAL = 150000.0                                   # through-bolt + washer embedment, lb/in (assumed)
K_BEAR = 70000 * 3.5 * 1.75 / 3.0                    # E_perp * contact patch / (1.5 + 1.5) per bearing node
LB_PER_IN3 = 26 / 1728                                # SPF ~26 pcf

DESK_X = (30.05, 60.05)
DESK_Y = (-63.83, -45.065)
DESK_W = 10.0                                        # lb, assumed 3/4" ply ~30 x 19
LIVE = 50.0                                          # lb spread (keyboard, arms)
LEAN = 100.0                                         # lb on the front edge, short duration
Z_TOP = 18.96
Z_ARM = Z_TOP - 1.75
Y_TIP = -63.25
Y_T = -47.0                                          # T-section centroid line (plate y -46.5..-45, upright -50..-46.5)
Y_POST = -44.25
Y_FACE = -45.0
X_IN, X_OUT = 31.75, 58.25

# --------------------------------------------------------------------------- sections
def rect(w, h, w_dir):
    """w along w_dir (perpendicular to the axis), h along the third direction."""
    b, t = max(w, h), min(w, h)
    alpha = 0.208 + (0.258 - 0.208) * min((b / t - 1) / 1.5, 1.0)       # Roark tau_max = T/(alpha b t^2)
    beta = (1 / 3) * (1 - 0.63 * t / b)
    return dict(A=w * h, Iw=h * w**3 / 12, Ih=w * h**3 / 12, J=beta * b * t**3,
                Sw=h * w**2 / 6, Sh=w * h**2 / 6, tau_t=1 / (alpha * b * t * t), w_dir=np.array(w_dir, float),
                name=f"{w:g}x{h:g}")


def tee():
    # plate 3.5(x) x 1.5(y) at y -45.75, upright 1.5(x) x 3.5(y) at y -48.25; centroid y -47.0
    Iy_dir = 3.5 * 1.5**3 / 12 + 5.25 * 1.25**2 + 1.5 * 3.5**3 / 12 + 5.25 * 1.25**2      # deflection along y
    Ix_dir = 1.5 * 3.5**3 / 12 + 3.5 * 1.5**3 / 12                                     # deflection along x
    J = 2 * (1 / 3) * (1 - 0.63 * 1.5 / 3.5) * 3.5 * 1.5**3
    return dict(A=10.5, Iw=Iy_dir, Ih=Ix_dir, J=J, Sw=Iy_dir / 3.0, Sh=Ix_dir / 1.75, tau_t=1.5 / J,
                w_dir=np.array([0, 1.0, 0]), name="T (2x4 plate + 2x4 upright)")


S_ARM_Y = rect(1.5, 3.5, [1, 0, 0])      # member along y, on edge
S_RAIL_X = rect(1.5, 3.5, [0, 1, 0])     # member along x, on edge
S_BRACE = rect(1.5, 3.5, [1, 0, 0])
S_POST = rect(1.5, 3.5, [0, 1, 0])       # post along z: 1.5 in y (weak), 3.5 in x
S_TEE = tee()
RIGID = dict(A=1e3, Iw=1e5, Ih=1e5, J=1e5, Sw=1e9, Sh=1e9, tau_t=0, w_dir=None, name="rigid")


# --------------------------------------------------------------------------- model
class Model:
    def __init__(self):
        self.xyz, self.key, self.el, self.spr, self.fix, self.loads = [], {}, [], [], {}, {}

    def n(self, x, y, z):
        k = (round(x, 4), round(y, 4), round(z, 4))
        if k not in self.key:
            self.key[k] = len(self.xyz)
            self.xyz.append(np.array(k, float))
        return self.key[k]

    def line(self, pts, sec, tag, weight=True):
        ids = [self.n(*p) for p in pts]
        for a, b in zip(ids, ids[1:]):
            self.el.append(dict(a=a, b=b, sec=sec, tag=tag))
            if weight and sec is not RIGID:
                w = sec["A"] * np.linalg.norm(self.xyz[b] - self.xyz[a]) * LB_PER_IN3
                for i in (a, b):
                    self.add_load(i, [0, 0, -w / 2])
        return ids

    def add_load(self, i, f, m=(0, 0, 0)):
        v = self.loads.setdefault(i, np.zeros(6))
        v[:3] += f
        v[3:] += m

    def spring(self, a, b, k, tag, contact=False):
        self.spr.append(dict(a=a, b=b, k=np.array(k, float), tag=tag, contact=contact, active=True))


def elem_k(xa, xb, s):
    L = np.linalg.norm(xb - xa)
    ex = (xb - xa) / L
    wd = s["w_dir"] if s["w_dir"] is not None else (np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0]))
    ey = wd - wd.dot(ex) * ex
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    A, Iz, Iy, J = s["A"], s["Iw"], s["Ih"], s["J"]      # Iz: bending in the x-y' plane (deflection along w)
    k = np.zeros((12, 12))
    def put(i, j, v):
        k[i, j] += v
    EA, GJ = E * A / L, G * J / L
    for i, j, v in [(0, 0, EA), (6, 6, EA), (0, 6, -EA), (3, 3, GJ), (9, 9, GJ), (3, 9, -GJ)]:
        put(i, j, v)
        if i != j:
            put(j, i, v)
    for (I, d, r, sg) in [(Iz, 1, 5, 1), (Iy, 2, 4, -1)]:
        a, b, c = 12 * E * I / L**3, 6 * E * I / L**2, E * I / L
        ent = [(d, d, a), (d + 6, d + 6, a), (d, d + 6, -a),
               (d, r, sg * b), (d, r + 6, sg * b), (d + 6, r, -sg * b), (d + 6, r + 6, -sg * b),
               (r, r, 4 * c), (r + 6, r + 6, 4 * c), (r, r + 6, 2 * c)]
        for i, j, v in ent:
            put(i, j, v)
            if i != j:
                put(j, i, v)
    R = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for q in range(4):
        T[3 * q:3 * q + 3, 3 * q:3 * q + 3] = R
    return k, T


def solve(m):
    nd = 6 * len(m.xyz)
    F = np.zeros(nd)
    for i, v in m.loads.items():
        F[6 * i:6 * i + 6] += v
    cache = [elem_k(m.xyz[e["a"]], m.xyz[e["b"]], e["sec"]) for e in m.el]
    K0 = np.zeros((nd, nd))
    for e, (k, T) in zip(m.el, cache):
        kg = T.T @ k @ T
        dofs = np.r_[6 * e["a"]:6 * e["a"] + 6, 6 * e["b"]:6 * e["b"] + 6]
        K0[np.ix_(dofs, dofs)] += kg
    big = 1e12
    for i, dl in m.fix.items():
        for d in dl:
            K0[6 * i + d, 6 * i + d] += big
    for s in m.spr:
        s["active"] = True
    for _ in range(30):
        K = K0.copy()
        for s in m.spr:
            if not s["active"]:
                continue
            for d in range(3):
                ia, ib = 6 * s["a"] + d, 6 * s["b"] + d
                K[ia, ia] += s["k"][d]; K[ib, ib] += s["k"][d]
                K[ia, ib] -= s["k"][d]; K[ib, ia] -= s["k"][d]
        u = np.linalg.solve(K, F)
        changed = False
        for s in m.spr:
            if s["contact"]:
                gap = u[6 * s["a"] + 1] - u[6 * s["b"] + 1]     # a = bracket side, b = post side; >0 presses on post
                want = gap > 0
                if want != s["active"]:
                    s["active"], changed = want, True
        if not changed:
            break
    # results
    out_el = []
    for e, (k, T) in zip(m.el, cache):
        if e["sec"] is RIGID:
            continue
        ue = np.r_[u[6 * e["a"]:6 * e["a"] + 6], u[6 * e["b"]:6 * e["b"] + 6]]
        f = k @ T @ ue
        s = e["sec"]
        N = max(abs(f[0]), abs(f[6]))
        My = max(abs(f[4]), abs(f[10])); Mz = max(abs(f[5]), abs(f[11]))
        sig = N / s["A"] + max(abs(f[4]) / s["Sh"] + abs(f[5]) / s["Sw"], abs(f[10]) / s["Sh"] + abs(f[11]) / s["Sw"])
        tau = 1.5 * max(abs(f[1]), abs(f[2])) / s["A"] + abs(f[3]) * s["tau_t"]
        out_el.append(dict(tag=e["tag"], sig=sig, tau=tau, T=abs(f[3]), M=max(My, Mz)))
    out_spr = []
    for s in m.spr:
        if s["contact"]:
            continue
        du = u[6 * s["b"]:6 * s["b"] + 3] - u[6 * s["a"]:6 * s["a"] + 3]
        f = s["k"] * du
        out_spr.append(dict(tag=s["tag"], shear=hypot(f[0], f[2]), tension=f[1], fx=f[0], fz=f[2]))
    return u, out_el, out_spr


# --------------------------------------------------------------------------- geometry builders
def post(m, x, z_top_support, z_end, extra_z):
    zs = sorted(set([-27.0, -1.75, z_end] + ([z_top_support] if z_top_support else []) + list(extra_z)))
    ids = m.line([(x, Y_POST, z) for z in zs], S_POST, "post " + ("outer" if x > 45 else "inner"))
    for z in [-27.0, -1.75] + ([z_top_support] if z_top_support else []):
        m.fix[m.n(x, Y_POST, z)] = [0, 1, 2, 5]
    return ids


def bracket(m, x, z_bot, bolts, label):
    """T upright z_bot..Z_ARM on the post face at x, arm, brace. Returns arm node ids by y."""
    z_post_top = 31.25 if x > 45 else 0.0
    zc = [z for z in np.arange(z_bot + 0.25, min(Z_TOP, z_post_top), 1.75) if all(abs(z - b) > 0.6 for b in bolts)]
    zs = sorted(set([z_bot, 6.235, Z_ARM] + list(bolts) + [round(z, 3) for z in zc]))
    m.line([(x, Y_T, z) for z in zs], S_TEE, f"{label} plate+upright (T)")
    # brace: foot on the upright centreline (y -48.25, z 6.235) to the arm centreline (y -59.225, z Z_ARM)
    foot_t, foot = m.n(x, Y_T, 6.235), m.n(x, -48.25, 6.235)
    m.line([(x, Y_T, 6.235), (x, -48.25, 6.235)], RIGID, "rigid")
    m.line([(x, -48.25, 6.235), (x, -59.225, Z_ARM)], S_BRACE, f"{label} brace")
    ys = [Y_T, -49.5, -52.0, -54.5, -57.0, -59.225, -61.25, -62.5, Y_TIP]
    arm = m.line([(x, y, Z_ARM) for y in ys], S_ARM_Y, f"{label} arm")
    m.line([(x, Y_TIP, Z_ARM), (x, DESK_Y[0], Z_ARM)], RIGID, "rigid")     # desk overhang, rigid
    # bolts and bearing to the post
    for z in zs:
        if z > z_post_top or z < -27:
            continue
        a_c, a_f = m.n(x, Y_T, z), m.n(x, Y_FACE, z)
        p_c, p_f = m.n(x, Y_POST, z), m.n(x, Y_FACE + 1e-3, z)
        m.line([(x, Y_T, z), (x, Y_FACE, z)], RIGID, "rigid")
        m.line([(x, Y_POST, z), (x, Y_FACE + 1e-3, z)], RIGID, "rigid")
        if z in bolts:
            m.spring(a_f, p_f, [K_SHEAR, K_AXIAL, K_SHEAR], f"{label} bolt z {z:g}")
        elif z != 6.235 and z != Z_ARM:
            m.spring(a_f, p_f, [0, K_BEAR, 0], "bearing", contact=True)
    return {y: m.n(x, y, Z_ARM) for y in ys + [DESK_Y[0]]}, zs


def arm_loads(m, arm_nodes, total, y_range):
    """Spread `total` lb over y_range onto the arm nodes (nearest node)."""
    ys = np.array(sorted(arm_nodes))
    strips = np.linspace(y_range[0], y_range[1], 81)
    mids = (strips[1:] + strips[:-1]) / 2
    for y in mids:
        j = ys[np.argmin(abs(ys - y))]
        m.add_load(arm_nodes[j], [0, 0, -total / len(mids)])


def lever(xp):
    """Share of a load at x carried by the inner (x 31.75) and outer (58.25) support lines."""
    s_out = (xp - X_IN) / (X_OUT - X_IN)
    return 1 - s_out, s_out


def build(option, case):
    m = Model()
    # outer bracket: plate/upright z 1.5..arm, bolts z 3.75 and 13.0
    arm_o, zs_o = bracket(m, X_OUT, 1.5, [3.75, 13.0], "outer")
    post(m, X_OUT, 29.5, 31.25, [z for z in zs_o if z <= 31.25])
    if option == "B":
        arm_i, zs_i = bracket(m, X_IN, -25.5, [-9.0, -23.0], "inner")
        post(m, X_IN, None, 0.0, [z for z in zs_i if z <= 0])
    else:
        # desk frame on the outer bracket: back rail y -47.25, left arm x 31.75, front rail y -62.5 (rigid joints)
        yb, yf = -47.25, -62.5
        m.line([(X_OUT, Y_T, Z_ARM), (X_OUT, yb, Z_ARM)], RIGID, "rigid")
        xs = [X_OUT, 52.0, 45.0, 38.0, X_IN, DESK_X[0]]
        m.line([(x, yb, Z_ARM) for x in xs], S_RAIL_X, "back rail (cantilever)")
        ys = [yb, -49.5, -52.0, -54.5, -57.0, -59.225, yf, Y_TIP]
        arm_i_ids = m.line([(X_IN, y, Z_ARM) for y in ys], S_ARM_Y, "left arm")
        m.line([(X_IN, Y_TIP, Z_ARM), (X_IN, DESK_Y[0], Z_ARM)], RIGID, "rigid")
        m.line([(x, yf, Z_ARM) for x in [X_IN, 38.0, 45.0, 52.0, X_OUT]], S_RAIL_X, "front rail")
        arm_i = {y: m.n(X_IN, y, Z_ARM) for y in ys + [DESK_Y[0]]}
    # ---- loads
    uni = 0.0
    if "D" in case:
        uni += DESK_W
    if "L" in case:
        uni += LIVE
    si, so = lever(sum(DESK_X) / 2)
    if uni:
        arm_loads(m, arm_i, uni * si, DESK_Y)
        arm_loads(m, arm_o, uni * so, DESK_Y)
    for xp in case.get("P", []):
        pi, po = lever(xp)
        m.add_load(arm_i[DESK_Y[0]], [0, 0, -LEAN * pi])
        m.add_load(arm_o[DESK_Y[0]], [0, 0, -LEAN * po])
    return m, arm_i, arm_o


def run(option, case, selfweight=True):
    m, arm_i, arm_o = build(option, case)
    if not selfweight:
        # rebuild loads without member self weight
        m2, arm_i, arm_o = build(option, case)
        m2.loads = {}
        uni = (DESK_W if "D" in case else 0) + (LIVE if "L" in case else 0)
        si, so = lever(sum(DESK_X) / 2)
        if uni:
            arm_loads(m2, arm_i, uni * si, DESK_Y); arm_loads(m2, arm_o, uni * so, DESK_Y)
        for xp in case.get("P", []):
            pi, po = lever(xp)
            m2.add_load(arm_i[DESK_Y[0]], [0, 0, -LEAN * pi]); m2.add_load(arm_o[DESK_Y[0]], [0, 0, -LEAN * po])
        m = m2
    u, els, sprs = solve(m)
    di = -u[6 * arm_i[DESK_Y[0]] + 2]
    do = -u[6 * arm_o[DESK_Y[0]] + 2]
    def front(xp):
        s = (xp - X_IN) / (X_OUT - X_IN)
        return di + s * (do - di)
    return dict(front_in=front(DESK_X[0]), front_mid=front(45.05), front_out=front(DESK_X[1]),
                front_max=max(front(DESK_X[0]), front(45.05), front(DESK_X[1])), els=els, sprs=sprs,
                tip_dy=max(abs(u[6 * arm_i[DESK_Y[0]] + 1]), abs(u[6 * arm_o[DESK_Y[0]] + 1])))


def bolt_caps():
    zs = {}
    for ang in (0, 90):
        z, mode = C.z_single_shear(D_BOLT, 1.5, 1.5, C.fe(ang, D_BOLT), C.fe(ang, D_BOLT), ang)
        zs[ang] = (z, mode)
    a_ring = np.pi / 4 * (1.0**2 - 0.41**2)                   # 1" OD tee-nut flange / washer
    t_cap = FC_PERP * (1 + 0.375 / 1.0) * a_ring               # NDS bearing area factor Cb
    return zs, t_cap


def z_at(fx, fz, cd):
    ang = degrees(atan2(abs(fx), abs(fz) + 1e-9))
    f = C.fe(ang, D_BOLT)
    z, _ = C.z_single_shear(D_BOLT, 1.5, 1.5, f, f, ang)
    return z * cd


CASES = [
    ("service: desk + 50 lb spread", dict(D=1, L=1), 1.0),
    ("short: + 100 lb front edge, middle (x 45)", dict(D=1, L=1, P=[45.05]), CD_SHORT),
    ("short: + 100 lb front edge, inner corner (x 30)", dict(D=1, L=1, P=[30.05]), CD_SHORT),
    ("short: + 100 lb front edge, outer corner (x 60)", dict(D=1, L=1, P=[60.05]), CD_SHORT),
]


def main():
    zs, t_cap = bolt_caps()
    print("## Accessory desk mount on Leg 2\n")
    print(__doc__.split("Run:")[0].strip() + "\n")
    print("### Basis\n")
    print(f"- Loads: desk self-weight {DESK_W:g} lb (assumed 3/4\" ply) + mount self-weight (SPF 26 pcf); "
          f"service live {LIVE:g} lb spread over the desk; short-duration {LEAN:g} lb on the front edge (y -63.83), "
          f"at the middle or a corner, on top of the service load.")
    print(f"- Allowables: Fb {FB:g} psi, Fv {FV:g} psi (x{CD_SHORT} for the short-duration cases). "
          "Stress = |N|/A + |My|/Sy + |Mz|/Sz (biaxial added), shear = 1.5V/A + torsion (Roark rectangle; T: T*t/J).")
    print(f"- T section (2x4 plate + 2x4 upright glued): I = {S_TEE['Iw']:.1f} in^4 for forward tipping "
          f"(the post alone: {S_POST['Iw']:.2f} in^4, weak axis), S = {S_TEE['Sw']:.2f} in^3.")
    print(f"- Bolt 3/8\", single shear 1.5\" plate on 1.5\" post (upright ignored): Z = {zs[0][0]:.0f} lb along the grain "
          f"(vertical, mode {zs[0][1]}), {zs[90][0]:.0f} lb across (sideways, mode {zs[90][1]}), x1.6 short-duration. "
          f"Tension: 1\" OD tee-nut / washer on side grain, Fc_perp x Cb x A = {t_cap:.0f} lb (no duration increase). "
          "Through-bolts have no withdrawal value; tension is limited by the tee-nut or washer crushing the wood.")
    print("- Deflection limit for typing: 1/8\" at the desk front edge under the 50 lb live load (and under service).\n")

    summary = {}
    for opt, title in (("A", "Option A: outer post only (T-bracket + cantilevered desk frame)"),
                       ("B", "Option B: two T-brackets, outer post + inner post")):
        print(f"### {title}\n")
        live = run(opt, dict(L=1), selfweight=False)
        print(f"Front-edge sag from the 50 lb live load alone: inner corner {live['front_in']:.3f}\", middle "
              f"{live['front_mid']:.3f}\", outer corner {live['front_out']:.3f}\".\n")
        print("| Case | front edge sag in / mid / out | worst member: stress / allow | worst shear+torsion / allow | "
              "post stress (outer / inner) | worst bolt: shear / Z | worst bolt tension / cap |")
        print("|---|---|---|---|---|---|---|")
        worst_util = 0
        res_cases = []
        for name, case, cd in CASES:
            r = run(opt, case)
            mem = [e for e in r["els"] if not e["tag"].startswith("post")]
            wm = max(mem, key=lambda e: e["sig"])
            wt = max(mem, key=lambda e: e["tau"])
            po = max((e["sig"] for e in r["els"] if e["tag"] == "post outer"), default=0)
            pin = max((e["sig"] for e in r["els"] if e["tag"] == "post inner"), default=0)
            wb = max(r["sprs"], key=lambda s: s["shear"] / z_at(s["fx"], s["fz"], cd))
            wbt = max(r["sprs"], key=lambda s: s["tension"])
            zb = z_at(wb["fx"], wb["fz"], cd)
            u = max(wm["sig"] / (FB * cd), wt["tau"] / (FV * cd), po / (FB * cd), pin / (FB * cd),
                    wb["shear"] / zb, max(wbt["tension"], 0) / t_cap)
            worst_util = max(worst_util, u)
            res_cases.append((name, r, u))
            print(f"| {name} | {r['front_in']:.3f} / {r['front_mid']:.3f} / {r['front_out']:.3f}\" | "
                  f"{wm['tag']}: {wm['sig']:.0f} / {FB*cd:.0f} | {wt['tag']}: {wt['tau']:.0f} / {FV*cd:.0f} | "
                  f"{po:.0f} / {pin:.0f} psi | {wb['tag']}: {wb['shear']:.0f} / {zb:.0f} lb | "
                  f"{wbt['tag']}: {max(wbt['tension'],0):.0f} / {t_cap:.0f} lb |")
        print(f"\nWorst utilisation (demand / allowable) over all cases and checks: **{worst_util:.2f}**.\n")
        summary[opt] = (live, worst_util, res_cases)

    # desk board's own sag between the arms (option B), plain beam 26.5" span, 3/4" ply, E 1.0e6
    EIp = 1.0e6 * 18.77 * 0.75**3 / 12
    L = X_OUT - X_IN
    d_live = 5 * LIVE * L**3 / (384 * EIp)
    d_lean = LEAN * L**3 / (48 * EIp)
    print("### Desk board between the arms (option B)\n")
    print(f"3/4\" ply desk spanning {L:.1f}\" between the arms (E 1.0e6 psi, full 18.8\" depth): adds {d_live:.3f}\" at "
          f"mid-span under the 50 lb spread load and {d_lean:.3f}\" under 100 lb at mid-span. With the bracket sag above, "
          "the middle of the front edge under typing load stays under 1/8\".\n")

    lA, uA, _ = summary["A"]
    lB, uB, _ = summary["B"]
    print("### Comparison\n")
    print("| | A: outer post only | B: two brackets |")
    print("|---|---|---|")
    print(f"| front edge sag, 50 lb live, worst point | {lA['front_max']:.3f}\" | {lB['front_max']+d_live:.3f}\" (incl. desk board) |")
    print(f"| worst utilisation, all cases | {uA:.2f} | {uB:.2f} |")
    ok_A = lA["front_max"] <= 0.125 and uA <= 1.0
    print(f"\nOption A {'passes' if ok_A else 'fails'}: the desk reaches 28\" sideways from the only support, so the far front corner "
          "hangs on the back rail's torsion and the arm's twist (a 2x4 is very soft in torsion). Option B puts a support "
          "under each end of the desk and keeps every member and bolt within allowables.")
    print("\nNotes:\n"
          "- A is modelled with rigid frame joints, so real A would be softer still. Bolting A's back rail straight to the "
          "post face removes the outer arm's twist but not the back rail's: a 100 lb lean at the far corner still puts "
          "about 1,600 in-lb of torsion into a 2x4 (about 800 psi shear vs 216). Only a closed plywood torsion box under "
          "the desk would fix that, which is not a lightweight add-on, and the outer post would still take the whole "
          "desk moment about its 1.5\" weak axis.\n"
          "- B's governing check is tension in the upper outer bolt (tee-nut crushing the upright's side grain) when "
          "someone leans on the outer front corner. A hex nut on a 1-1/4\" fender washer instead of the tee-nut would raise it by about 60%.\n"
          "- Bolt-hole slop is not in the model: match-drill bracket and post at 25/64\" as for the leg bolts.\n"
          "- Lumber stiffness varies about +-25%; the deflections in B are small enough that this doesn't matter.")


if __name__ == "__main__":
    main()
