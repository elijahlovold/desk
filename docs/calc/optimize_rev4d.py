# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""Rev 4d redundancy / placement study on the as-built level-1 frame + plywood (plywood_tops.py model).

Each variant changes ONE thing from the as-built layout and keeps every outside dimension. All level-1 load cases
from plywood_tops.CASES[1] are run; the table shows the worst of them. Run: uv run optimize_rev4d.py (~1 min).
"""
import plywood_tops as P

P.CROSS_RATIO = 0.35
FB = P.FB_2X4


def L1(cx=0.0, j=(-27.0, -8.0)):
    ex = [("cx", (-27.75, cx), (30.0, cx))] if cx is not None else []
    ex += [(f"jb{i}", (30.0, y), (59.25, y)) for i, y in enumerate(j)]
    return ex


VARIANTS = [
    ("as built (rev 4d)", dict()),
    ("no back-rail sister", dict(sister_end=-100.0)),
    ("back sister only to x = 36 (just past the inner-Y hanger)", dict(sister_end=36.0)),
    ("no inner-Y sister", dict(innerY_sister=False)),
    ("no seam ledger (edge support only; see note)", dict(ledger=False)),
    ("no Center Rail X", dict(extra=L1(cx=None))),
    ("Center Rail X at y = -2", dict(extra=L1(cx=-2.0))),
    ("Center Rail X at y = -4", dict(extra=L1(cx=-4.0))),
    ("wing-B joists at equal thirds (y = -23.75, -4.75)", dict(extra=L1(j=(-23.75, -4.75)))),
    ("wing-B joists at y = -25, -6", dict(extra=L1(j=(-25.0, -6.0)))),
    ("only one wing-B joist (y = -15)", dict(extra=L1(j=(-15.0,)))),
]


def run(opts):
    m = P.build(1, opts.get("extra", L1()), ledger=opts.get("ledger", True),
                innerY_sister=opts.get("innerY_sister", True), sister_end=opts.get("sister_end", 42.75))
    W = dict(A=0.0, B=0.0, ply=0.0, plyc=0.0)
    S = {}
    for cn, q, pt in P.CASES[1]:
        u = m.solve(P.loads(m, q, pt)); w = -u[0::3]
        for (x, y, g), i in m.key.items():
            if g in m.plate_groups:
                k = "A" if g == "A" else "B"
                W[k] = max(W[k], w[i])
        for dof, kl, T, Sm, tag, L in m.elems:
            f = kl @ (T @ u[dof]); st = max(abs(f[1]), abs(f[4])) / Sm
            if tag[0] == "rail":
                grp = {"perim": "perimeter", "front": "front rail", "cx": "Center X", "innerY": "inner Y"}.get(tag[1], "wing-B joists")
                S[grp] = max(S.get(grp, 0), st)
            else:
                k = "ply" if tag[2] else "plyc"
                W[k] = max(W[k], st)
    return W, S


if __name__ == "__main__":
    print("## Rev 4d level-1 redundancy / placement study\n")
    print(f"Each row changes one thing from the as-built frame. Worst over all level-1 cases (uniform 30 psf; 250 lb at the "
          f"wing centres, front edge, seam, inner Y; 10 psf + 250 lb; 400 lb kneeling). 2x4 allowable {FB} psi; plywood "
          f"~{P.FB_STRONG} psi along the grain / ~{P.FB_CROSS} across.\n")
    cols = ["perimeter", "front rail", "Center X", "inner Y", "wing-B joists"]
    print("| Variant | worst sag wing A / wing B | plywood along / across (psi) | " + " | ".join(cols) + " |")
    print("|---|---|---|" + "---|" * len(cols))
    for name, opts in VARIANTS:
        W, S = run(opts)
        def f(c):
            if c not in S: return "–"
            v = S[c]; t = f"{v/FB:.0%}"
            return f"**{t}**" if v > FB else t
        print(f"| {name} | {W['A']:.3f}\" / {W['B']:.3f}\" | {W['ply']:.0f} / {W['plyc']:.0f}"
              f"{' **X**' if W['ply'] > P.FB_STRONG or W['plyc'] > P.FB_CROSS else ''} | " + " | ".join(f(c) for c in cols) + " |")
