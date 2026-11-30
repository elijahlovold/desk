# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""Level-2 shelf seam (rev 4f): plain butt joint at x = 45 instead of the notched overlap.

2A = 75 x 15 (x -30..45), 2B = 15 x 60 (x 45..60, full rectangle). 2B sits on the inner Y (x 45..46.5); 2A's end does not.
Compares: the old notch (2A to 45.75, on the inner Y), the butt with 2A's end unsupported, and the butt with an 8" 2x4 cleat
glued and screwed to the inner Y's west face under 2A's end (x 43.5..45, y 3-5/8..11-5/8, between the hanger side plates).

Model note: the inner Y is one support line at x = 45.75, so 2B's 3/4" strip at x 45..45.75 reads as an overhang; that
strip's y-direction stress (~450-640 psi under any load) is an artifact (it really sits on the 1.5" board) and is excluded.
Run: uv run l2_seam.py
"""
import plywood_tops as P

P.CROSS_RATIO = 0.35
NOTCH = {"A": ((-30, 45.75), (0, 15), "x"), "Bo": ((45.75, 60), (-45, 15), None)}
BUTT = {"A": ((-30, 45), (0, 15), "x"), "Bo": ((45, 60), (-45, 15), None)}
CLEAT = [("cleat", (44.9, 1.75), (44.9, 14.25))]   # hung line just inside 2A's end (conservative: ends only)
VARIANTS = [("old notch (2A to 45.75)", NOTCH, []), ("butt, 2A end unsupported", BUTT, []),
            ("butt + 8\" seam cleat (chosen)", BUTT, CLEAT)]
CASES = P.CASES[2] + [("100 lb on 2A's end (44,8)", 0, [((44, 8), 100, 1.0)]),
                      ("100 lb on 2A's end, small patch (44.5,8)", 0, [((44.5, 8), 100, 0.5)]),
                      ("200 lb leaning on 2A's end (43,8)", 0, [((43, 8), 200, 2.0)])]


def run(pan, ex):
    m = P.build(2, ex, l2_layout="2strip", panels_override=pan)
    a_nodes = {i for (x, y, g), i in m.key.items() if g == "A"}
    out = []
    for cn, q, pt in CASES:
        u = m.solve(P.loads(m, q, pt)); w = -u[0::3]
        wa = max(w[i] for (x, y, g), i in m.key.items() if g == "A" and x >= 40)   # sag of 2A's end zone
        s = dict(strong=0.0, cross=0.0)
        for dof, kl, T, Sm, tag, L in m.elems:
            if tag[0] != "ply": continue
            a, b = m.xy[dof[0] // 3], m.xy[dof[3] // 3]
            if tag[1] == "y" and 45 - 1e-6 <= a[0] <= 45.75 + 1e-6 and dof[0] // 3 not in a_nodes:
                continue                       # 2B's strip over the inner Y (artifact, see note)
            f = kl @ (T @ u[dof]); st = max(abs(f[1]), abs(f[4])) / Sm
            k = "strong" if tag[2] else "cross"; s[k] = max(s[k], st)
        out.append((cn, wa, s))
    return out


if __name__ == "__main__":
    print("## Level-2 seam: notch vs butt joint\n")
    print(f"Plywood rough allowables {P.FB_STRONG} psi along / {P.FB_CROSS} across the grain. Each cell: sag of 2A's last 5\" / "
          "ply along / across (psi).\n")
    res = [(n, run(p, e)) for n, p, e in VARIANTS]
    print("| Case | " + " | ".join(n for n, _ in res) + " |")
    print("|---|" + "---|" * len(res))
    fl = lambda v, a: f"{v:.0f}" + ("**X**" if v > a else "")
    for k in range(len(CASES)):
        print(f"| {CASES[k][0]} | " + " | ".join(
            f"{r[k][1]:.3f}\" / {fl(r[k][2]['strong'], P.FB_STRONG)} / {fl(r[k][2]['cross'], P.FB_CROSS)}" for _, r in res) + " |")
