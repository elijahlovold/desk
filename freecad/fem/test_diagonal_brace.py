"""FEM what-if: add a 2x4 diagonal in each leg ladder (butted between the stretchers) to fem/geometry.json and write
fem/geometry-brace.json. Run from freecad/:  python3 fem/test_diagonal_brace.py && BENCH_VARIANT=brace uv run fem_run.py
See docs/structural-analysis.md section 16."""
import json, math
g = json.load(open("fem/geometry.json"))
def diag(name, plane_axis, plo, phi, u0, u1, zb, zt, post_lo, post_hi, upper):
    th = math.atan((zt - zb) / (u1 - u0)); h0 = 3.5 / math.cos(th); ux = u1 - h0 / math.tan(th)
    prof = [(u0, zb), (u1, zt), (ux, zt), (u0, zb + h0)]
    verts = []
    for c in (plo, phi):
        for u, z in prof:
            verts.append([c, u, z] if plane_axis == 0 else [u, c, z])
    xs = [v[0] for v in verts]; ys = [v[1] for v in verts]; zs = [v[2] for v in verts]
    area = 0.5 * abs(sum(prof[i][0] * prof[i - 1][1] - prof[i - 1][0] * prof[i][1] for i in range(4)))
    g["parts"].append({"name": name, "level": "leg", "stock": "2x4", "volume": area * (phi - plo),
                       "bbox": [min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)], "verts": verts})
    def box(u_lo, u_hi, z_lo, z_hi):
        return ([plo, u_lo, z_lo], [phi, u_hi, z_hi]) if plane_axis == 0 else ([u_lo, plo, z_lo], [u_hi, phi, z_hi])
    lo, hi = box(u0, u0, zb, zb + h0); g["contacts"].append({"a": name, "b": post_lo, "lo": lo, "hi": hi})
    lo, hi = box(ux, u1, zt, zt); g["contacts"].append({"a": name, "b": upper, "lo": lo, "hi": hi})
diag("Leg 1 Diagonal", 0, -30.0, -28.5, -11.5, 11.5, -18.25, -3.5, "Leg 1 Front Post", "Leg 1 Back Post", "Leg 1 Upper Stretcher")
diag("Leg 2 Diagonal", 1, -45.0, -43.5, 33.5, 56.5, -18.25, -3.5, "Leg 2 Inner Post", "Leg 2 Outer Post", "Leg 2 Upper Stretcher")
json.dump(g, open("fem/geometry-brace.json", "w"))
print(g["parts"][-1]["bbox"])
