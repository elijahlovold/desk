# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""Level-1 plywood re-cut so the whole level comes from ONE 4x8 sheet (rev 4e).

The two sheets are different materials, so each level gets its own sheet. Level 1 (3,600 in^2) needs at least
3 pieces from a 48 x 96 sheet (the L is 90 x 60 overall). Chosen: a continuous 90 x 30 top along the back
(grain along x) plus two equal 30 x 15 arm pieces ripped from the 17-7/8" strip left beside it
(1/8" kerf). The new seams run across wing B at y = -15 and y = -30 and sit centred on wing-B joists.

Compares the rev 4d as-built (2 pieces, seam on x = 30) with the re-cut and joist options. All level-1 cases of
plywood_tops.CASES[1] plus extra point loads in the corner field of wing B. Run: uv run cut_layout.py (~1 min)
"""
import plywood_tops as P

P.CROSS_RATIO = 0.35
FB = P.FB_2X4
S2 = -30.0            # arm seam: two equal 30 x 15 pieces (y -45..-30, -30..-15)

REV4D = {"A": ((-30, 30), (-15, 15), "x"), "B": ((30, 60), (-45, 15), "y")}
RECUT = {"M": ((-30, 60), (-15, 15), "x"), "P2": ((30, 60), (S2, -15), "x"), "P3": ((30, 60), (-45, S2), "x")}


def L1(j):
    return [("cx", (-27.75, 0.0), (30.0, 0.0))] + [(f"jb{i}", (30.0, y), (59.25, y)) for i, y in enumerate(j)]


EXTRA = [("250 lb, wing-B corner field (45,0)", 0, [((45, 0), 250, 2.0)]),
         ("250 lb, wing-B corner field (45,-7)", 0, [((45, -7), 250, 2.0)]),
         ("250 lb, arm front piece (45,-37.5)", 0, [((45, -37.5), 250, 2.0)]),
         ("250 lb, arm rear piece (45,-22.5)", 0, [((45, -22.5), 250, 2.0)]),
         ("250 lb, on the new seam (45,-15.5)", 0, [((45, -15.5), 250, 1.0)]),
         ("250 lb, on the arm seam (45,-30.5)", 0, [((45, -30.5), 250, 1.0)])]

VARIANTS = [
    ("rev 4d as built: 2 pieces (seam x = 30), joists y = -27, -8", REV4D, (-27.0, -8.0)),
    ("re-cut, joists unchanged (-27, -8): seams unsupported", RECUT, (-27.0, -8.0)),
    ("re-cut, joists moved to the seams (-30, -15)", RECUT, (S2, -15.0)),
    ("re-cut, joists at the seams + keep the old joist at y = -8", RECUT, (S2, -15.0, -8.0)),
    ("re-cut, joists at the seams + 3rd joist y = -4.5 (rev 4e)", RECUT, (S2, -15.0, -4.5)),
    ("rev 4f: rev 4e without the seam ledger", RECUT, (S2, -15.0, -4.5), False),
]


KNEEL = [("400 lb kneeling in the wing-B field (35,-20)", 0, [((35, -20), 400, 1.5)])]
BEAR = (28.5, 33.0)    # seam ledger + inner Y + sister: 4.5" of solid bearing under x = 28.5..33


def run(panels, joists, ledger=True):
    """Worst sag and plywood stress per case. The model puts ledger + inner Y + sister on ONE line at x = 30, a knife
    edge; plywood x-strips lying on that 4.5" bearing are skipped, so stresses are read at the bearing faces."""
    m = P.build(1, L1(joists), ledger=ledger, innerY_sister=True, sister_end=42.75, panels_override=panels)
    bear = BEAR if ledger else (30.0, 33.0)    # without the ledger the bearing is inner Y + sister only
    out = []
    for cn, q, pt in P.CASES[1] + EXTRA + KNEEL:
        u = m.solve(P.loads(m, q, pt)); w = -u[0::3]
        wp = max(w[i] for (x, y, g), i in m.key.items() if g in m.plate_groups)
        st = dict(ply=0.0, plyc=0.0, rail=0.0, joist=0.0)
        for dof, kl, T, Sm, tag, L in m.elems:
            if tag[0] == "ply" and tag[1] == "x":
                xa, xb = m.xy[dof[0] // 3][0], m.xy[dof[3] // 3][0]
                if bear[0] - 1e-6 <= min(xa, xb) and max(xa, xb) <= bear[1] + 1e-6:
                    continue
            f = kl @ (T @ u[dof]); s = max(abs(f[1]), abs(f[4])) / Sm
            k = ("joist" if tag[1].startswith("jb") else "rail") if tag[0] == "rail" else ("ply" if tag[2] else "plyc")
            st[k] = max(st[k], s)
        out.append((cn, wp, st))
    return out


if __name__ == "__main__":
    print("## Level-1 plywood re-cut (one sheet per level)\n")
    print(f"Plywood ~{P.FB_STRONG} psi along the grain / ~{P.FB_CROSS} across (rough allowables); 2x4 {FB} psi. "
          "Cross-axis stiffness 35% (sanded/cabinet ply). Plywood stress read at the faces of the 4.5\" bearing over "
          "x = 28.5..33 (the model's single support line there is a knife edge). Each cell: max sag / ply along / "
          "across (psi) / worst rail / worst wing-B joist.\n")
    res = [(v[0], run(*v[1:])) for v in VARIANTS]
    print("| Case | " + " | ".join(n for n, _ in res) + " |")
    print("|---|" + "---|" * len(res))
    fl = lambda v, a: f"{v:.0f}" + ("**X**" if v > a else "")
    for k in range(len(res[0][1])):
        cells = []
        for _, r in res:
            cn, wp, st = r[k]
            cells.append(f"{wp:.3f}\" / {fl(st['ply'], P.FB_STRONG)} / {fl(st['plyc'], P.FB_CROSS)} / "
                         f"{st['rail']/FB:.0%} / {st['joist']/FB:.0%}")
        print(f"| {res[0][1][k][0]} | " + " | ".join(cells) + " |")
    cells = []
    for _, r in res[:]:
        rr = r[:-1]    # worst excluding the kneeling-in-field case (shown separately)
        cells.append(f"**{max(x[1] for x in rr):.3f}\" / {max(x[2]['ply'] for x in rr):.0f} / "
                     f"{max(x[2]['plyc'] for x in rr):.0f} / {max(x[2]['rail'] for x in rr)/FB:.0%} / "
                     f"{max(x[2]['joist'] for x in rr)/FB:.0%}**")
    print("| **worst, standard cases** | " + " | ".join(cells) + " |")
