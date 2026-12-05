"""Blender -> FreeCAD sync, step 1 (runs inside Blender).

Writes freecad/model.json: every wooden part as an axis-aligned box or a straight prism (profile loops +
extrusion axis), plus the hardware as plain meshes. Units: inches (the .blend stores metres).

Run from the Blender MCP bridge or Blender's text editor:
    exec(open("/home/elovold/repos/bench/freecad/blender_export.py").read())
"""
import json, os
import bpy, bmesh

I = 0.0254
PROJ = "/home/elovold/repos/bench"
WOOD = {"Frame 1": "frame1", "Frame 2": "frame2", "Leg 1": "leg1", "Leg 2": "leg2", "Corner Post": "corner"}
HW = {"HW Bolts": "bolt", "HW Hangers": "hanger", "HW Nuts Washers Inserts": "nut"}
TOPS = {"Table 1 A", "Table 1 B", "Table 1 C", "Table 2 A", "Table 2 B", "Accessory Desk"}
ACC = "Accessory Desk Mount"         # bolt-on desk on Leg 2: wood parts + its own bolts / tee-nuts


def r(v, n=4):
    return round(v / I, n)


def loops_on_cap(bm, ax, hi):
    """Boundary loops of the faces lying on the cap plane coord[ax] == hi, as lists of (u,v) points."""
    faces = [f for f in bm.faces if all(abs(v.co[ax] - hi) < 1e-7 for v in f.verts)]
    fs = set(faces)
    edges = [e for f in faces for e in f.edges if sum(1 for lf in e.link_faces if lf in fs) == 1]
    nxt = {}
    for f in faces:                      # oriented boundary edges
        for lp in f.loops:
            if lp.edge in edges:
                nxt[lp.vert.index] = lp.link_loop_next.vert.index
    uv = [a for a in range(3) if a != ax]
    loops, seen = [], set()
    for start in list(nxt):
        if start in seen: continue
        lp, k = [], start
        while k not in seen:
            seen.add(k); lp.append(k); k = nxt[k]
        pts = [(r(bm.verts[i].co[uv[0]]), r(bm.verts[i].co[uv[1]])) for i in lp]
        # drop collinear points
        clean = []
        for j, p in enumerate(pts):
            a, c = pts[j - 1], pts[(j + 1) % len(pts)]
            if abs((p[0] - a[0]) * (c[1] - p[1]) - (p[1] - a[1]) * (c[0] - p[0])) > 1e-6: clean.append(p)
        loops.append(clean)
    area = lambda L: 0.5 * sum(L[j][0] * L[(j + 1) % len(L)][1] - L[(j + 1) % len(L)][0] * L[j][1] for j in range(len(L)))
    loops.sort(key=lambda L: -abs(area(L)))
    return loops


def wood_part(o, group):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.verts.ensure_lookup_table()
    vs = [v.co for v in bm.verts]
    mn = [min(v[a] for v in vs) for a in range(3)]; mx = [max(v[a] for v in vs) for a in range(3)]
    distinct = [len({round(v[a] / I, 3) for v in vs}) for a in range(3)]
    d = {"name": o.name, "group": group, "bbmin": [r(a) for a in mn], "bbmax": [r(a) for a in mx],
         "color": [round(c, 3) for c in (o.active_material.diffuse_color[:3] if o.active_material else (0.8, 0.7, 0.5))]}
    if len(vs) == 8 and all(n == 2 for n in distinct):
        d["kind"] = "box"
    else:
        axes = [a for a in range(3) if distinct[a] == 2]
        assert axes, (o.name, distinct)
        def is_prism(a):                 # both caps carry the same profile
            uv = [b for b in range(3) if b != a]
            cap = lambda c: {(round(v[uv[0]] / I, 3), round(v[uv[1]] / I, 3)) for v in vs if abs(v[a] - c) < 1e-7}
            return cap(mn[a]) == cap(mx[a]) and 2 * len(cap(mx[a])) == len(vs)
        axes = [a for a in axes if is_prism(a)]
        if axes:
            ax = 2 if o.name in TOPS else axes[0]          # plywood: extrude along z
            d.update(kind="prism", axis="xyz"[ax], lo=r(mn[ax]), hi=r(mx[ax]), loops=loops_on_cap(bm, ax, mx[ax]))
        else:                                # e.g. French-cleat bevels: exact polyhedron
            d.update(kind="poly", verts=[[r(c) for c in v] for v in vs], faces=[[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return d


def hw_part(o, group):
    me = o.data
    M = o.matrix_world
    return {"name": o.name, "group": group,
            "verts": [[r(c, 4) for c in (M @ v.co)] for v in me.vertices],
            "faces": [list(p.vertices) for p in me.polygons]}


def export():
    bpy.context.view_layer.update()
    out = {"units": "in", "source": "wood-work-bench.blend", "parts": [], "hardware": []}
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != "MESH": continue
        col = o.users_collection[0].name
        if o.name in TOPS:
            top = "top3" if o.name == "Accessory Desk" else "top1" if o.name.startswith("Table 1") else "top2"
            out["parts"].append(wood_part(o, top))
        elif col == ACC:
            if o.name.startswith("Bolt"): out["hardware"].append(hw_part(o, "bolt"))
            elif o.name.startswith(("Tee-nut", "Washer", "Nut")): out["hardware"].append(hw_part(o, "nut"))
            else: out["parts"].append(wood_part(o, "accdesk"))
        elif col in WOOD:
            out["parts"].append(wood_part(o, WOOD[col]))
        elif col in HW:
            out["hardware"].append(hw_part(o, HW[col]))
    path = os.path.join(PROJ, "freecad", "model.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    return {"path": path, "parts": len(out["parts"]), "hardware": len(out["hardware"]),
            "prisms": [p["name"] for p in out["parts"] if p["kind"] == "prism"]}


result = export()
# variants (freecad/variants.py) are derived from the export: refresh them and their Blender scenes
_vns = {"__name__": "__blender_export__"}
exec(open(os.path.join(PROJ, "freecad", "blender_variants.py")).read(), _vns)
result["variants"] = _vns["result"]
