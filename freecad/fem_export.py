"""FEM step 1 (runs inside FreeCAD): dump the FEM-relevant geometry of Table.FCStd to freecad/fem/geometry.json.

For every wooden part: vertices, volume, bbox (inches); for plywood tops also the outline loops of the top face.
Contacts: every pair of parts that touch (gap < 0.02"), with the overlap box of their bounding boxes.
Hangers: bounding boxes of the hanger meshes (they turn the touching joint into a pin).
Run:  exec(open("/home/elovold/repos/bench/freecad/fem_export.py").read())
"""
import json, os, itertools
import FreeCAD as App

PROJ = "/home/elovold/repos/bench"
VARIANT = globals().get("VARIANT") or os.environ.get("BENCH_VARIANT", "")   # "" = base model, "planed" = freecad/variants.py
SUF = f"-{VARIANT}" if VARIANT else ""
IN = 25.4
TOL = 0.02


def doc():
    return [d for d in App.listDocuments().values() if d.FileName.endswith(f"Table{SUF}.FCStd")][0]


def bb(b):
    return [b.XMin / IN, b.YMin / IN, b.ZMin / IN, b.XMax / IN, b.YMax / IN, b.ZMax / IN]


def export():
    d = doc()
    parts = [o for o in d.Objects if getattr(o, "WoodPart", False)]
    out = {"parts": [], "contacts": [], "hangers": []}
    for o in parts:
        s = o.Shape
        p = {"name": o.Label, "level": o.Level, "stock": o.Stock, "volume": s.Volume / IN**3, "bbox": bb(s.BoundBox),
             "verts": [[round(c / IN, 4) for c in v.Point] for v in s.Vertexes]}
        if o.Level.startswith("top"):
            top = max(s.Faces, key=lambda f: f.CenterOfMass.z)
            p["loops"] = [[[round(v.Point.x / IN, 4), round(v.Point.y / IN, 4)] for v in w.OrderedVertexes] for w in
                          sorted(top.Wires, key=lambda w: -w.BoundBox.DiagonalLength)]
            p["z0"], p["z1"] = s.BoundBox.ZMin / IN, s.BoundBox.ZMax / IN
        out["parts"].append(p)
    for a, b in itertools.combinations(parts, 2):
        A, B = a.Shape.BoundBox, b.Shape.BoundBox
        lo = [max(A.XMin, B.XMin), max(A.YMin, B.YMin), max(A.ZMin, B.ZMin)]
        hi = [min(A.XMax, B.XMax), min(A.YMax, B.YMax), min(A.ZMax, B.ZMax)]
        if any(h - l < -TOL * IN for l, h in zip(lo, hi)):
            continue
        dist = a.Shape.distToShape(b.Shape)[0] / IN
        if dist > TOL:
            continue
        out["contacts"].append({"a": a.Label, "b": b.Label, "lo": [c / IN for c in lo], "hi": [c / IN for c in hi]})
    for o in d.Objects:
        if o.TypeId == "Mesh::Feature" and o.Label.startswith("Hanger"):
            out["hangers"].append({"name": o.Label, "bbox": bb(o.Mesh.BoundBox)})
    os.makedirs(os.path.join(PROJ, "freecad", "fem"), exist_ok=True)
    path = os.path.join(PROJ, "freecad", "fem", f"geometry{SUF}.json")
    json.dump(out, open(path, "w"), indent=0)
    return {"path": path, "parts": len(out["parts"]), "contacts": len(out["contacts"]), "hangers": len(out["hangers"])}


result = export()
print(result)
