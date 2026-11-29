"""Leg ladder -> frame mount bolts: size, count and spacing.

Each leg ladder bolts face-to-face (1.5" ladder member + 1.5" frame mount, single shear) to two mount
boards: the level-1 mount (z -3.5..0) and the level-2 mount (z 27.75..31.25).

Method
- NDS 2018 yield equations (from connections.py), with the Hankinson angle per member: post grain is
  vertical, mount and stretcher grain horizontal.
- Elastic bolt group: the mount board is a rigid body loaded by the rail reactions (from the frame
  grillage, §2), a person on the corner, and a horizontal shove at the work surface. Each bolt is a
  spring, and bolts sit in one line, so the group moment goes to the bolts in proportion to their distance
  from the centroid.
- NDS 12.5 geometry for 1.5" members: the loaded edge must be 4D or more from a perpendicular-to-grain load.
  The mount's loaded edge is the top and the stretcher's is the bottom, so a 3.5" board takes one row and
  D <= 3.5/2/4 = 7/16". 1/2" bolts fail the edge distance, and two rows fail the row spacing.
- Slip modulus 180,000 D^1.5 lb/in per bolt (NDS 12.6).

Run: python3 leg_bolts.py   (no dependencies)
"""
from math import atan2, degrees, hypot
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):   # connections.py prints its report on import
    import connections as C

z_ss, fe = C.z_single_shear, C.fe

PERSON_L1, PERSON_L2 = 250, 100      # lb, a person sitting on the corner / a heavy box on the shelf
H_L1, H_L2 = 100, 50                 # lb horizontal shove in the ladder's plane, all on one ladder (conservative)
Z_SURF_L1, Z_SURF_L2 = 0.75, 32.0    # shove applied at the work surface

# mount: (name, coordinate span along the mount, bolt line z, surface z, H, [(pos, lb, desc)], post spans)
MOUNTS = {
    "Leg 1 L1": dict(span=(-15, 15), z=-1.75, zs=Z_SURF_L1, H=H_L1, person=PERSON_L1,
                     loads=[(13.25, 185), (-13.25, 98)], posts=[(11.5, 15), (-15, -11.5)]),
    "Leg 2 L1": dict(span=(30, 60), z=-1.75, zs=Z_SURF_L1, H=H_L1, person=PERSON_L1,
                     loads=[(31.75, 150), (59.25, 97)], posts=[(30, 33.5), (56.5, 60)]),
    "Leg 1 L2": dict(span=(0, 15), z=29.5, zs=Z_SURF_L2, H=H_L2, person=PERSON_L2,
                     loads=[(13.25, 92), (1.75, 63)], posts=[(11.5, 15)]),
    "Leg 2 L2": dict(span=(45, 60), z=29.5, zs=Z_SURF_L2, H=H_L2, person=PERSON_L2,
                     loads=[(59.25, 53), (45.75, 65)], posts=[(56.5, 60)]),
}


def layouts(m):
    """Candidate bolt positions along the mount: one bolt centred in each post, plus stretcher bolts."""
    a, b = m["span"]
    pc = [(p0 + p1) / 2 for p0, p1 in m["posts"]]
    out = {}
    if len(pc) == 2:                                    # L1: two posts + a stretcher between
        lo, hi = sorted(pc)
        out["2: posts only"] = [lo, hi]
        out["3: posts + middle"] = [lo, (lo + hi) / 2, hi]
        out["4: posts + stretcher at thirds"] = [lo, lo + (hi - lo) / 3, hi - (hi - lo) / 3, hi]
        out["5: posts + 3 in stretcher"] = [lo + i * (hi - lo) / 4 for i in range(5)]
    else:                                               # L2: one post + shelf stretcher (ends at the mount end)
        p = pc[0]
        far = a + 1.75 if p > (a + b) / 2 else b - 1.75
        out["1: post only"] = [p]
        out["2: post + stretcher end"] = sorted([p, far])
        out["3: post + 2 in stretcher"] = sorted([p, far, (p + far) / 2])
    return out


def in_post(m, y):
    return any(p0 <= y <= p1 for p0, p1 in m["posts"])


def z_bolt(D, ang_from_vertical, post):
    """Allowable Z for a bolt whose load is at ang (deg) from vertical."""
    th_mount = 90 - ang_from_vertical          # mount grain horizontal
    th_ladder = ang_from_vertical if post else 90 - ang_from_vertical
    z, mode = z_ss(D, 1.5, 1.5, fe(th_ladder, D), fe(th_mount, D), max(abs(th_mount), abs(th_ladder)))
    return z, mode


def geometry_ok(D, m, ys):
    a, b = m["span"]
    end = min(min(ys) - a, b - max(ys))
    sp = min((ys[i + 1] - ys[i] for i in range(len(ys) - 1)), default=99)
    edge_ok = 1.75 >= 4 * D                    # bolt centred in 3.5" depth, perpendicular-loaded edge 4D
    return edge_ok and end >= 4 * D and sp >= 4 * D, end, sp


def check(D, m, ys, person_at):
    n = len(ys)
    yc = sum(ys) / n
    loads = m["loads"] + [(person_at, m["person"])]
    V = sum(f for _, f in loads)
    worst = (99, None)
    for H in (m["H"], -m["H"]):
        M = sum(f * (p - yc) for p, f in loads) + H * (m["zs"] - m["z"])    # lb-in about the bolt centroid
        r2 = sum((y - yc) ** 2 for y in ys) or 1e-9
        for y in ys:
            fv = V / n + M * (y - yc) / r2 if n > 1 else V
            fh = H / n
            R = hypot(fv, fh)
            ang = degrees(atan2(abs(fh), abs(fv)))
            z, _ = z_bolt(D, ang, in_post(m, y))
            ratio = z / R if R else 99
            if ratio < worst[0]:
                worst = (ratio, dict(y=y, R=R, z=z))
    if n == 1:      # a single bolt can't resist moment: flag it
        worst = (0.0, dict(y=ys[0], R=float("inf"), z=0))
    return worst, V


def main():
    print("## Leg ladder -> frame mount bolts\n")
    print("Single shear, 1.5\" ladder member on 1.5\" mount, SPF, allowable (ASD) values. Load = frame reactions "
          f"(30 psf) + {PERSON_L1} lb person on the L1 corner / {PERSON_L2} lb on the L2 shelf corner, "
          f"+ {H_L1} / {H_L2} lb shove at the surface, worst sign.\n")
    print("| D | Z vertical, in stretcher | Z vertical, in post | slip modulus per bolt |")
    print("|---|---|---|---|")
    for D in (0.3125, 0.375, 0.4375, 0.5):
        print(f"| {D*16:.0f}/16\" | {z_bolt(D, 0, False)[0]:.0f} lb ({z_bolt(D, 0, False)[1]}) | "
              f"{z_bolt(D, 0, True)[0]:.0f} lb ({z_bolt(D, 0, True)[1]}) | {180000*D**1.5:,.0f} lb/in |")
    print()
    for name, m in MOUNTS.items():
        print(f"### {name}  (mount {m['span'][0]}..{m['span'][1]}, bolt line z = {m['z']})\n")
        print("| Bolts | positions | D | geometry (end / spacing) | worst bolt: demand / capacity | ratio | group slip stiffness |")
        print("|---|---|---|---|---|---|---|")
        for lname, ys in layouts(m).items():
            for D in (0.3125, 0.375, 0.5):
                ok, end, sp = geometry_ok(D, m, ys)
                worst = min((check(D, m, ys, pa) for pa in (min(m["span"]) + 1.75, max(m["span"]) - 1.75)),
                            key=lambda w: w[0][0])
                (ratio, info), V = worst
                g = "ok" if ok else "**fails 4D edge/end**"
                rs = f"{ratio:.2f}" if ratio < 50 else "–"
                print(f"| {lname} | {', '.join(f'{y:g}' for y in ys)} | {D*16:.0f}/16 | {g} ({end:.2f} / "
                      f"{sp if sp < 90 else 0:.2f}) | {info['R']:.0f} / {info['z']:.0f} lb | {rs} | "
                      f"{len(ys)*180000*D**1.5:,.0f} lb/in |")
        print()


# ---------------------------------------------------------------- chosen: bearing cleat + 3/8" bolts
# The rail ends land on the mount's inner face at the posts (back rail + sister at Leg 1, front rail, inner/outer
# Y at Leg 2), so the bolts (and their tee-nut flanges, ~1" dia) must sit in the stretcher spans, clear of them.
CHOSEN = {   # name: (bolt positions, cleat length, keep-out spans on the mount's inner face)
    "Leg 1 L1": ([-9.75, -3.25, 3.25, 9.75], 30, [(-14.5, -12.0), (-1.25, 1.25), (11.5, 15)]),
    "Leg 2 L1": ([35.0, 41.75, 48.25, 55.0], 30, [(29.5, 32.0), (58.0, 60)]),
    "Leg 1 L2": ([4.5, 9.5], 15, [(0.5, 3.0), (13.0, 15)]),
    "Leg 2 L2": ([49.0, 54.5], 15, [(44.5, 47.0), (58.0, 60)]),
}


def chosen():
    D = 0.375
    print("## Chosen: 2x4 bearing cleat under each mount + 3/8\" bolts\n")
    print("The cleat (2x4 on edge, glued and screwed to the ladder's inner face directly under the mount) carries "
          "the vertical load in bearing, as at the corner post. The bolts clamp the faces and carry the horizontal "
          "shove. The frame also drops onto the cleats during assembly. "
          "Glue line, cleat to ladder: 3.5 x 3.5 = 12 in^2 per end, about 1,200 lb at a conservative 100 psi, plus 2 screws.\n")
    print("| Mount | bolts at | vertical: bearing on cleat (2 glued zones) | worst bolt (shove only) | ratio | "
          "if the cleat were left off | group slip stiffness |")
    print("|---|---|---|---|---|---|---|")
    for name, (ys, Lc, keep) in CHOSEN.items():
        m = MOUNTS[name]
        assert all(not (k0 - 0.5 <= y <= k1 + 0.5) for y in ys for k0, k1 in keep), name
        V = sum(f for _, f in m["loads"]) + m["person"]
        # conservative: count bearing only over the two 3.5" zones where the cleat is glued to the ladder
        # (posts at L1; post + shelf-brace top at L2). The open span between is carried by the mount itself.
        bearing = 2 * 1.5 * 3.5 * C.FC_PERP
        n, yc = len(ys), sum(ys) / len(ys)
        r2 = sum((y - yc) ** 2 for y in ys)
        M = m["H"] * (m["zs"] - m["z"])
        fh = m["H"] / n
        fv = max(abs(M * (y - yc) / r2) for y in ys)
        R = hypot(fh, fv)
        z = min(z_bolt(D, degrees(atan2(fh, fv)), False)[0], z_bolt(D, 0, False)[0])
        bare = min(check(D, m, ys, pa)[0][0] for pa in (min(m["span"]) + 1.75, max(m["span"]) - 1.75))
        print(f"| {name} | {', '.join(f'{y:g}' for y in ys)} | {V:.0f} lb vs {bearing:,.0f} lb ({bearing/V:.0f}x) | "
              f"{R:.0f} / {z:.0f} lb | {z/R:.1f} | {bare:.2f} | {n*180000*D**1.5:,.0f} lb/in |")
    print("\nHole fit: drill the ladder and mount together (match-drill) at 25/64\" so slop is under 1/64\". "
          "Snug clamping (fender washer under the head, tee-nut on the inside) adds friction that carries "
          "small loads before the bolts bear.")


if __name__ == "__main__":
    main()
    chosen()
