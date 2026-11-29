# /// script
# dependencies = ["numpy"]
# ///
"""In-plane racking stiffness of a leg ladder vs. lower-stretcher height.

2D frame FE (u, v, theta per node). Two 2x4 posts (3.5" in-plane), 26.5" apart (centres),
pinned on levellers at the floor, rigidly tied at the top by the frame (mount + upper stretcher +
glued frame = very stiff beam at z = 25.25" above the floor, the upper-stretcher centroid).
Lower stretcher: 2x4 on edge between the posts. Joint stiffness: rigid (glued half-lap / dowelled)
or semi-rigid (rotational spring). Load: 100 lb sideways at the top.  Run: uv run ladder_stretcher.py
"""
import numpy as np

E = 1.4e6
A, I = 1.5 * 3.5, 1.5 * 3.5**3 / 12
W, H = 26.5, 25.25                     # post spacing, floor -> top beam centroid


def solve(h, k_joint=None):
    """h: lower stretcher centreline height above floor (None = no lower stretcher)."""
    pts = [(0, 0), (W, 0), (0, H), (W, H)]
    elems = [(0, 2, "post"), (1, 3, "post"), (2, 3, "top")]
    if h is not None:
        pts += [(0, h), (W, h)]
        elems = [(0, 4, "post"), (4, 2, "post"), (1, 5, "post"), (5, 3, "post"), (2, 3, "top"), (4, 5, "str")]
    # semi-rigid joint: stretcher gets its own end nodes tied in u,v but joined in theta by a spring
    if h is not None and k_joint is not None:
        pts += [(0, h), (W, h)]
        elems[-1] = (6, 7, "str")
    n = len(pts); K = np.zeros((3 * n, 3 * n))
    for i, j, kind in elems:
        (xi, yi), (xj, yj) = pts[i], pts[j]
        L = np.hypot(xj - xi, yj - yi); c, s = (xj - xi) / L, (yj - yi) / L
        EI = E * I * (1000 if kind == "top" else 1); EA = E * A * (1000 if kind == "top" else 1)
        k = np.array([[EA/L, 0, 0, -EA/L, 0, 0],
                      [0, 12*EI/L**3, 6*EI/L**2, 0, -12*EI/L**3, 6*EI/L**2],
                      [0, 6*EI/L**2, 4*EI/L, 0, -6*EI/L**2, 2*EI/L],
                      [-EA/L, 0, 0, EA/L, 0, 0],
                      [0, -12*EI/L**3, -6*EI/L**2, 0, 12*EI/L**3, -6*EI/L**2],
                      [0, 6*EI/L**2, 2*EI/L, 0, -6*EI/L**2, 4*EI/L]])
        T1 = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); T = np.kron(np.eye(2), T1)
        d = [3*i, 3*i+1, 3*i+2, 3*j, 3*j+1, 3*j+2]
        K[np.ix_(d, d)] += T.T @ k @ T
    if h is not None and k_joint is not None:
        big = 1e12
        for a, b in ((4, 6), (5, 7)):
            for dof, kk in ((0, big), (1, big), (2, k_joint)):
                ia, ib = 3*a + dof, 3*b + dof
                K[ia, ia] += kk; K[ib, ib] += kk; K[ia, ib] -= kk; K[ib, ia] -= kk
    F = np.zeros(3 * n); F[3*2] = 100
    fixed = [0, 1, 3, 4]                       # pinned feet (u, v); rotation free
    free = np.setdiff1d(np.arange(3 * n), fixed)
    u = np.zeros(3 * n); u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    return u[3*2]


if __name__ == "__main__":
    print("Sideways deflection at the top of a leg ladder under 100 lb (in-plane racking)\n")
    print("| lower stretcher centre above floor | gap under it (in) | rigid joints | semi-rigid joints (2e5 lb-in/rad) |")
    print("|---|---|---|---|")
    print(f"| none | – | {solve(None):.4f}\" | – |")
    best = (9, None)
    for h in [3.5, 5, 6, 7, 8, 8.5, 9, 10, 11, 12.75, 15, 18, 21]:
        r, sr = solve(h), solve(h, 2e5)
        best = min(best, (r, h))
        print(f"| {h}\" | {h-1.75:.2f} | {r:.4f}\" | {sr:.4f}\" |")
    print(f"\nOptimum (rigid joints): about {best[1]}\" centre height. Analytic optimum for pinned feet and stiff beams: h = H/3 = {H/3:.1f}\".")
