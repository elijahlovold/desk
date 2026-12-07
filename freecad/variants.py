"""Design variants derived from the Blender model (runs anywhere with numpy: Blender, FreeCAD, plain Python).

The base model (freecad/model.json, exported from the main Blender scene) stays the only thing anyone edits. Each
variant is generated from it, so an edit to the base flows into every variant on the next export.

  planed: every 2x4, the 4x4 post and the 2x8 rip parts planed 1/4" smaller (2x4 1 1/4 x 3 1/4, 4x4 3 1/4 x 3 1/4,
          2x8 parts 1 1/4 thick). The footprint and both top heights stay fixed.

How the re-fit works, per axis (x, y, z): every distinct face coordinate in the model is a breakpoint, and its new
position is solved by weighted least squares:
  * fixed datums (overall extents, the floor, the plywood tops): kept exactly;
  * section bands (a 1 1/2 or 3 1/2 thickness of a planed part): set to the planed size;
  * plywood and 1x2 thicknesses: unchanged;
  * every other gap between neighbouring breakpoints: kept as close as possible, relative to its length, so the
    long members (rails, posts, stretchers) take up the difference.
Faces that touch in the base model share a breakpoint, so they still touch. Angled parts have their profile corners
moved by the same map, so their angles can drift slightly: the report lists every angled part's new width and angle.
Hardware moves rigidly with the map of its centre.

Run:  python3 freecad/variants.py            (writes freecad/model_planed.json + freecad/variants_planed_report.md)
  or  exec(open(".../freecad/variants.py").read())   from Blender / FreeCAD
"""
import json, math, os
import numpy as np

PROJ = "/home/elovold/repos/bench"
SRC = os.path.join(PROJ, "freecad", "model.json")
TOL = 1e-3

G16 = 1 / 16

VARIANTS = {
    # one-off re-base (Dec 2026): the nominal 1 1/2 x 3 1/2 model re-fitted to the measured lumber, then written back into
    # the Blender main scene (blender_rebase.py). Not regenerated on export.
    "actual": {
        "bands": {1.5: 43 / 32, 3.5: 3.375},     # 2x4 1 11/32 x 3 3/8, 4x4 3 3/8 x 3 3/8, 2x8 rip parts 1 11/32 thick
        "planed_groups": None,
        "keep_stock": ("1x2",),
        "datums": "extents+tops",
        "gap_power": 2,                            # hold short gaps (hanger insets, clear gaps); long members take it up
        "relations": True,
        "keep_angles": True,                       # every angled cut keeps its design angle
        "grid": G16,                               # every face not fixed by a section lands on 1/16, rounded toward
        "origin": ("min", "max", "min"),           # the left / back / floor datum
        "rebase": True,
        "label": "measured lumber: 2x4 1 11/32 x 3 3/8, 4x4 3 3/8 x 3 3/8, 2x8 rip parts 1 11/32 thick",
    },
    "planed": {
        "bands": {43 / 32: 1.25, 3.375: 3.25},    # base section size -> planed size
        "planed_groups": None,                     # None = every part except plywood and 1x2
        "keep_stock": ("1x2",),
        "datums": "extents+tops",
        "gap_power": 2,                            # as for "actual": the 1" hanger insets and other short set-backs
        "relations": True,                         # stay exactly as designed; long members and long gaps take up
        "keep_angles": True,                       # the change
        "label": "planed: 2x4 1 1/4 x 3 1/4, 4x4 3 1/4 x 3 1/4, 2x8 rip parts 1 1/4 thick",
    },
}


def is_ply(p): return p["group"].startswith("top")


def dims(p): return [p["bbmax"][k] - p["bbmin"][k] for k in range(3)]


def is_1x2(p):
    d = sorted(round(x, 3) for x in dims(p))
    return p["kind"] == "box" and d[:2] == [0.75, 1.5]


def coords(p, k):
    """every coordinate of part p on axis k (bbox + profile / mesh corners)"""
    out = [p["bbmin"][k], p["bbmax"][k]]
    if p["kind"] == "prism":
        ax = "xyz".index(p["axis"])
        if k == ax:
            out += [p["lo"], p["hi"]]
        else:
            uv = [a for a in range(3) if a != ax]
            j = uv.index(k)
            out += [q[j] for loop in p["loops"] for q in loop]
    elif p["kind"] == "poly":
        out += [v[k] for v in p["verts"]]
    return out


def solve_axis(model, k, cfg):
    parts = model["parts"]
    allc = sorted({round(c, 4) for p in parts for c in coords(p, k)})
    bp = []
    for c in allc:
        if not bp or c - bp[-1] > 1 / 256: bp.append(c)        # closer than 1/256": the same face (angled-cut noise)
    bp = np.array(bp)
    idx = lambda c: int(np.argmin(np.abs(bp - c)))
    n = len(bp)
    rows, rhs, w = [], [], []
    def add(coef, val, weight):
        r = np.zeros(n)
        for i, a in coef: r[i] += a
        rows.append(r); rhs.append(val); w.append(weight)
    # datums
    ext_lo, ext_hi = bp[0], bp[-1]
    datums = {ext_lo, ext_hi}
    bench = [p for p in parts if p["group"] not in ("accdesk", "top3")]
    datums |= {min(p["bbmin"][k] for p in bench), max(p["bbmax"][k] for p in bench)}
    if k == 2:
        datums |= {p["bbmax"][2] for p in parts if p["group"] in ("top1", "top2")}
    for c in datums:
        add([(idx(c), 1.0)], c, 1e6)
    # section bands and kept thicknesses
    bands, links = [], []
    for p in parts:
        keep = is_ply(p) or is_1x2(p)
        lo, hi = p["bbmin"][k], p["bbmax"][k]
        t = hi - lo
        if p["kind"] == "prism" and "xyz".index(p["axis"]) == k:
            lo, hi, t = p["lo"], p["hi"], p["hi"] - p["lo"]
        for nom, new in cfg["bands"].items():
            if abs(t - nom) < TOL:
                target = t if keep else new
                add([(idx(hi), 1.0), (idx(lo), -1.0)], target, 1e4)
                bands.append((p["name"], lo, hi, target))
                links.append((idx(lo), idx(hi), target))
                break
        else:
            if keep or abs(t - 0.71875) < TOL or abs(t - 0.5) < 0.02 or abs(t - 0.75) < TOL:
                add([(idx(hi), 1.0), (idx(lo), -1.0)], t, 1e4)
                links.append((idx(lo), idx(hi), t))
    # keep every other gap, relative to its length
    gp = cfg.get("gap_power", 1)
    for i in range(n - 1):
        g = bp[i + 1] - bp[i]
        add([(i + 1, 1.0), (i, -1.0)], g, (1e-4 if cfg.get("relations") else 1.0) / max(g, 0.05) ** gp)
    if cfg.get("relations"):
        # real relations only: between parts that touch, every short offset between their faces on this axis (hanger
        # insets, flush ends, set-backs); between parts that face each other across a clear gap, that gap; and each
        # part's own length. Short ones are held hardest, so long members and long gaps take up the change.
        o_ = [a for a in range(3) if a != k]
        def ov(p, q, a, tol): return min(p["bbmax"][a], q["bbmax"][a]) - max(p["bbmin"][a], q["bbmin"][a]) > tol
        wood = [p for p in parts]
        for i_, p in enumerate(wood):
            plo, phi = p["bbmin"][k], p["bbmax"][k]
            if phi - plo > 0.05: add([(idx(phi), 1.0), (idx(plo), -1.0)], phi - plo, 1.0 / (phi - plo) ** gp)
            best = None
            for q in wood:
                if q is p: continue
                touch = p["group"] == q["group"] and all(ov(p, q, a, -TOL) for a in range(3))   # same assembly
                if touch:
                    for c1 in (plo, phi):
                        for c2 in (q["bbmin"][k], q["bbmax"][k]):
                            g = c2 - c1
                            if TOL < abs(g) <= 4.0 and c2 > c1:          # up to 1": insets / set-backs, held hard
                                add([(idx(c2), 1.0), (idx(c1), -1.0)], g, 1e3 if g <= 1.0 + TOL else 1.0 / abs(g) ** gp)
                elif ov(p, q, o_[0], TOL) and ov(p, q, o_[1], TOL) and q["bbmin"][k] >= phi - TOL:
                    g = q["bbmin"][k] - phi
                    if best is None or g < best[0]: best = (g, q)
            if best and best[0] > TOL:
                g, q = best
                add([(idx(q["bbmin"][k]), 1.0), (idx(phi), -1.0)], g, 1.0 / max(g, 0.05) ** gp)
    A = np.array(rows); b = np.array(rhs); W = np.sqrt(np.array(w))
    p_new, *_ = np.linalg.lstsq(A * W[:, None], b * W, rcond=None)
    # residuals on the bands
    bad = []
    for name, lo, hi, target in bands:
        got = p_new[idx(hi)] - p_new[idx(lo)]
        if abs(got - target) > 1 / 64: bad.append((name, "xyz"[k], target, got))
    if cfg.get("grid"):
        p_new, bad2 = quantize(model, k, cfg, bp, p_new, idx, datums, links)
        bad += bad2
    mono = bool(np.all(np.diff(p_new) > 0))
    return bp, p_new, bad, mono


def quantize(model, k, cfg, bp, pn, idx, datums, links):
    """Put the solved positions on the grid without disturbing any section: faces tied together by sections (and kept
    thicknesses) form rigid groups; a group holding a fixed datum keeps it exactly, any other group moves so its face
    nearest the origin datum lands on the grid, rounded toward that datum (so offsets measured from it never grow).
    Profile-only coordinates (bevels, angled cuts) follow by interpolation between the faces around them; plywood cut
    lines are faces of their own."""
    g = cfg["grid"]
    parts = model["parts"]
    F = set()
    for p in parts:
        F |= {idx(p["bbmin"][k]), idx(p["bbmax"][k])}
        if p["kind"] == "prism" and is_ply(p) and "xyz".index(p["axis"]) != k:
            F |= {idx(c) for c in coords(p, k)}
    F |= {idx(c) for c in datums}
    D = {idx(c) for c in datums}
    org = 0 if cfg["origin"][k] == "min" else len(bp) - 1
    sgn = 1 if org == 0 else -1
    o_val = pn[org]
    adj = {}
    for a, b, t in links:
        adj.setdefault(a, []).append((b, t)); adj.setdefault(b, []).append((a, -t))
    new = {}
    bad = []
    seen = set()
    for start in sorted(F, key=lambda i: sgn * (pn[i] - o_val)):
        if start in seen: continue
        comp, off, stack = [], {start: 0.0}, [start]
        seen.add(start)
        while stack:
            i = stack.pop(); comp.append(i)
            for j, t in adj.get(i, []):
                if j not in off:
                    off[j] = off[i] + t; seen.add(j); stack.append(j); F.add(j)
                elif abs(off[j] - (off[i] + t)) > 1e-6:
                    bad.append(("section loop", "xyz"[k], off[i] + t, off[j]))
        ds = [i for i in comp if i in D]
        if ds:
            a = ds[0]; base = pn[a] - off[a]
            for b_ in ds[1:]:
                if abs(base + off[b_] - pn[b_]) > 1e-6: bad.append(("two datums in one group", "xyz"[k], pn[b_], base + off[b_]))
        else:
            # anchor on the face that is (closest to) on the grid already; round toward the origin datum
            # (within 1/64 of a grid line counts as on it: solver noise, not a dimension)
            snap = 1 / 64
            def resid(i):
                dd = sgn * (pn[i] - o_val); r = dd - math.floor(dd / g + 1e-9) * g
                return r - g if r > g - snap else r
            a = min(comp, key=lambda i: (round(abs(resid(i)), 4), sgn * (pn[i] - o_val)))
            dist = sgn * (pn[a] - o_val) - resid(a)            # round toward the origin datum (noise: to the line)
            base = o_val + sgn * dist - off[a]
        for i in comp:
            new[i] = base + off[i]
    out = pn.copy()
    fi = sorted(new)
    for i in fi: out[i] = new[i]
    for i in range(len(bp)):
        if i in new: continue
        lo_ = max([j for j in fi if j < i], default=None); hi_ = min([j for j in fi if j > i], default=None)
        if lo_ is None or hi_ is None: out[i] = pn[i] + (out[lo_ if lo_ is not None else hi_] - pn[lo_ if lo_ is not None else hi_]); continue
        out[i] = out[lo_] + (pn[i] - pn[lo_]) / (pn[hi_] - pn[lo_]) * (out[hi_] - out[lo_])
    return out, bad


def mapper(bp, pn):
    def f(c):
        if c <= bp[0]: return pn[0] + (c - bp[0])
        if c >= bp[-1]: return pn[-1] + (c - bp[-1])
        return float(np.interp(c, bp, pn))
    return f


def refit_profile(nom, mapped, bands, up=None, keep_angles=False, shared=()):
    """Rebuild an angled profile in the variant so its cuts keep their true angles and the board its planed width.
    Each edge becomes a line: axis-aligned edges sit on their mapped coordinate (a member face); the longest slanted
    edge keeps its nominal direction through its mapped upper end (index `up` = the profile coordinate that is z;
    mating bevels share that end, so they stay mated; a brace keeps its top on the member it props), else through
    its mapped midpoint; slanted edges parallel to it sit at the planed width from it; other slanted edges keep their mapped
    endpoints. Corners are the intersections of neighbouring lines."""
    n = len(nom)
    E = [(i, (i + 1) % n) for i in range(n)]
    def d(a, b): return (b[0] - a[0], b[1] - a[1])
    def ang(v): return math.atan2(v[1], v[0])
    slanted = [e for e in E if min(abs(math.sin(ang(d(nom[e[0]], nom[e[1]])))), abs(math.cos(ang(d(nom[e[0]], nom[e[1]]))))) > 0.01]
    if not slanted: return mapped
    main = max(slanted, key=lambda e: math.dist(nom[e[0]], nom[e[1]]))
    md = d(nom[main[0]], nom[main[1]]); L = math.hypot(*md); u = (md[0] / L, md[1] / L); nrm = (-u[1], u[0])
    key = lambda q: (round(q[0], 3), round(q[1], 3))
    sh = [i for i in main if key(nom[i]) in shared]          # a corner the other face of a poly has too: same line
    if keep_angles and sh:
        mid = (mapped[sh[0]][0], mapped[sh[0]][1])
    elif up is None:
        mid = ((mapped[main[0]][0] + mapped[main[1]][0]) / 2, (mapped[main[0]][1] + mapped[main[1]][1]) / 2)
    else:
        top = max(main, key=lambda i: nom[i][up])
        mid = (mapped[top][0], mapped[top][1])
    lines = {}
    for e in E:
        a, b = nom[e[0]], nom[e[1]]
        dv = d(a, b); l = math.hypot(*dv)
        if l < 1e-9: continue
        t = (dv[0] / l, dv[1] / l)
        if abs(t[1]) < 0.01:   lines[e] = ((mapped[e[0]][0], mapped[e[0]][1]), (1.0, 0.0))
        elif abs(t[0]) < 0.01: lines[e] = ((mapped[e[0]][0], mapped[e[0]][1]), (0.0, 1.0))
        elif e == main:        lines[e] = (mid, u)
        elif abs(t[0] * u[1] - t[1] * u[0]) < 0.01:            # parallel to the main slanted edge: the other side of the board
            off_nom = (a[0] - nom[main[0]][0]) * nrm[0] + (a[1] - nom[main[0]][1]) * nrm[1]
            w_new = next((v for k_, v in bands.items() if abs(k_ - abs(off_nom)) < 2e-3), abs(off_nom))
            s = math.copysign(w_new, off_nom)
            lines[e] = ((mid[0] + nrm[0] * s, mid[1] + nrm[1] * s), u)
        elif keep_angles:                                       # its design angle, through a shared corner / its midpoint
            ma, mb = mapped[e[0]], mapped[e[1]]
            shc = [i for i in e if key(nom[i]) in shared]
            lines[e] = ((tuple(mapped[shc[0]]) if shc else ((ma[0] + mb[0]) / 2, (ma[1] + mb[1]) / 2)), t)
        else:
            ma, mb = mapped[e[0]], mapped[e[1]]
            lines[e] = (ma, ((mb[0] - ma[0]) / math.dist(ma, mb), (mb[1] - ma[1]) / math.dist(ma, mb)))
    out = []
    for i in range(n):
        e_in, e_out = E[i - 1], E[i]
        if e_in not in lines or e_out not in lines: out.append(mapped[i]); continue
        (p, r), (q, s) = lines[e_in], lines[e_out]
        den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-9: out.append(mapped[i]); continue
        t = ((q[0] - p[0]) * s[1] - (q[1] - p[1]) * s[0]) / den
        out.append([p[0] + t * r[0], p[1] + t * r[1]])
    return out


def derive(name="planed", src=SRC, out_dir=None):
    cfg = VARIANTS[name]
    model = json.load(open(src))
    maps, bads, monos = [], [], []
    for k in range(3):
        bp, pn, bad, mono = solve_axis(model, k, cfg)
        maps.append(mapper(bp, pn)); bads += bad; monos.append(mono)
    F = lambda v: [maps[k](v[k]) for k in range(3)]
    import re as _re
    T0 = min(cfg["bands"])                          # base board thickness (the smaller section key)
    BEV = T0 * math.tan(math.radians(15))           # bevel drop across the base board
    def bevel_map(p):
        """2x8 rip parts: keep the 15 deg blade angle across the planed thickness (low edge = high edge - t * tan 15)"""
        if not _re.search(r"Leg \d (Mount|Cleat L\d)$", p["name"]): return F
        zs = sorted({round(c, 4) for c in coords(p, 2)})
        t_new = cfg["bands"][T0]
        fix = {zl: maps[2](zh) - t_new * math.tan(math.radians(15)) for zl in zs for zh in zs if abs(zh - zl - BEV) < 2e-3}
        def G(v):
            out = F(v)
            for zl, znew in fix.items():
                if abs(v[2] - zl) < 2e-3: out[2] = znew
            return out
        return G
    out = {"units": model["units"], "source": model.get("source"), "variant": name, "variant_label": cfg["label"],
           "parts": [], "hardware": []}
    for p in model["parts"]:
        q = dict(p)
        Fp = bevel_map(p)
        q["bbmin"], q["bbmax"] = Fp(p["bbmin"]), Fp(p["bbmax"])
        if p["kind"] == "prism":
            ax = "xyz".index(p["axis"]); uv = [a for a in range(3) if a != ax]
            q["lo"], q["hi"] = maps[ax](p["lo"]), maps[ax](p["hi"])
            def m2(a, b):
                c = [0.0, 0.0, 0.0]; c[ax] = p["lo"]; c[uv[0]] = a; c[uv[1]] = b
                r = Fp(c); return [r[uv[0]], r[uv[1]]]
            q["loops"] = [[m2(a, b) for a, b in loop] for loop in p["loops"]]
            if not is_ply(p):
                up = uv.index(2) if 2 in uv else None
                q["loops"] = [refit_profile(nl, ml, cfg["bands"], up, cfg.get("keep_angles", False)) for nl, ml in zip(p["loops"], q["loops"])]
                cs = [c for loop in q["loops"] for c in loop]
                for j, a in enumerate(uv):
                    q["bbmin"][a] = min(c[j] for c in cs); q["bbmax"][a] = max(c[j] for c in cs)
        elif p["kind"] == "poly":
            q["verts"] = [Fp(v) for v in p["verts"]]
            # a poly here is a board with a different outline on each face: refit each face outline like a prism
            vs = p["verts"]
            th = min(range(3), key=lambda k: len({round(v[k], 3) for v in vs}))
            uv = [a for a in range(3) if a != th]
            caps = [f for f in p["faces"] if len({round(vs[i][th], 3) for i in f}) == 1 and len(f) >= 3]
            from collections import Counter as _C
            cnt = _C(q for f in caps for q in {(round(vs[i][uv[0]], 3), round(vs[i][uv[1]], 3)) for i in f})
            shared = {q for q, n in cnt.items() if n >= 2}
            for f in p["faces"]:
                if len({round(vs[i][th], 3) for i in f}) != 1 or len(f) < 3: continue
                nl = [[vs[i][uv[0]], vs[i][uv[1]]] for i in f]
                ml = [[q["verts"][i][uv[0]], q["verts"][i][uv[1]]] for i in f]
                rl = refit_profile(nl, ml, cfg["bands"], uv.index(2) if 2 in uv else None, cfg.get("keep_angles", False), shared)
                for i, (a, b) in zip(f, rl):
                    q["verts"][i][uv[0]], q["verts"][i][uv[1]] = a, b
            for k in range(3):
                q["bbmin"][k] = min(v[k] for v in q["verts"]); q["bbmax"][k] = max(v[k] for v in q["verts"])
        out["parts"].append(q)
    for h in model["hardware"]:
        if h["group"] == "hanger":                 # hangers follow the members they wrap
            out["hardware"].append(dict(h, verts=[F(v) for v in h["verts"]]))
        else:                                       # bolts, nuts, washers keep their shape and move with their centre
            vs = np.array(h["verts"]); c = vs.mean(0)
            d = np.array(F(c)) - c
            out["hardware"].append(dict(h, verts=(vs + d).tolist()))
    # report: angled parts' width perpendicular to their long edge and angle of every cut
    lines = [f"# Variant `{name}`", "", cfg["label"], "",
             f"Generated from `{os.path.relpath(src, PROJ)}` by `freecad/variants.py`. Do not edit the variant: edit the base "
             "model in Blender and re-export.", ""]
    lines += ["## Section bands not met (> 1/64\")", ""]
    lines += [f"- {n} ({ax}): wanted {t:.3f}, got {g:.3f}" for n, ax, t, g in bads] or ["- none"]
    lines += ["", f"Map monotonic (no faces crossed): x {monos[0]}, y {monos[1]}, z {monos[2]}", "",
              "## Angled parts", "", "| Part | Width across the long edge, base -> variant | Cut angles to the long edge, variant |", "|---|---|---|"]
    for p, q in zip(model["parts"], out["parts"]):
        if p["kind"] != "prism" or is_ply(p): continue
        def geo(loop):
            n_ = len(loop); E = [(loop[i], loop[(i + 1) % n_]) for i in range(n_)]
            a, b = max(E, key=lambda e: math.dist(*e)); L = math.dist(a, b)
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            wdt = max(abs((v[0] - a[0]) * -uy + (v[1] - a[1]) * ux) for v in loop)
            angs = []
            for e in E:
                l = math.dist(*e)
                if l < 1e-6: continue
                c_ = abs(((e[1][0] - e[0][0]) * ux + (e[1][1] - e[0][1]) * uy) / l)
                ang = math.degrees(math.acos(min(1, c_)))
                if 0.5 < ang < 89.5: angs.append(round(ang, 1))
            return wdt, angs
        w0, _ = geo(p["loops"][0]); w1, a1 = geo(q["loops"][0])
        lines.append(f"| {p['name']} | {w0:.3f} -> {w1:.3f} | {', '.join(str(a) for a in a1) or 'square'} |")
    out_dir = out_dir or os.path.dirname(src)
    path = os.path.join(out_dir, f"model_{name}.json")
    json.dump(out, open(path, "w"), indent=1)
    rep = os.path.join(out_dir, f"variants_{name}_report.md")
    open(rep, "w").write("\n".join(lines) + "\n")
    return {"path": path, "report": rep, "band_misses": len(bads), "monotonic": monos}


REGULAR = [n for n, c in VARIANTS.items() if not c.get("rebase")]      # regenerated on every export

if __name__ in ("__main__", "__pipeline__", "__mcp__"):
    import sys
    print(derive(sys.argv[1] if len(sys.argv) > 1 else "planed"))
