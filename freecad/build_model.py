"""Blender -> FreeCAD sync, step 2 (runs inside FreeCAD).

Reads freecad/model.json (written by blender_export.py) and creates or updates Table.FCStd:
  * Spreadsheet "Parts": one row per wooden part (size, position, stock, cut length). Box parts are driven
    by it: edit a cell and the part follows.
  * Box parts -> Part::Box. Straight prisms (braces, plywood with notches/holes) -> Draft wire profile ->
    Part::Face -> Part::Extrusion (length driven by the sheet). Beveled parts (French cleats) -> exact solid.
  * Hardware -> plain meshes (reference only; not in the FEM or the cut list).
Objects are matched by Label, so re-running updates in place; parts gone from Blender are removed.

Run (FreeCAD MCP bridge or the Python console):
    exec(open("/home/elovold/repos/bench/freecad/build_model.py").read())
"""
import json, math, os, re
import FreeCAD as App
import Part, Mesh, Draft

PROJ = "/home/elovold/repos/bench"
VARIANT = globals().get("VARIANT") or os.environ.get("BENCH_VARIANT", "")   # "" = base model, "planed" = freecad/variants.py
SUF = f"-{VARIANT}" if VARIANT else ""
FCSTD = os.path.join(PROJ, f"Table{SUF}.FCStd")
V = App.Vector
IN = 25.4
GROUPS = {"frame1": "Frame 1", "frame2": "Frame 2", "leg1": "Leg 1", "leg2": "Leg 2", "corner": "Corner Assembly",
          "top1": "Top L1 (sheet 1)", "top2": "Top L2 (sheet 2)",
          "accdesk": "Accessory Desk Mount", "top3": "Accessory Desk Mount",
          "bolt": "Hardware", "hanger": "Hardware", "nut": "Hardware"}


def get_doc():
    for d in App.listDocuments().values():
        if os.path.realpath(d.FileName or "") == os.path.realpath(FCSTD):
            return d
    return App.openDocument(FCSTD) if os.path.exists(FCSTD) else App.newDocument("Table" + SUF.replace("-", "_"))


def stock(p):
    dims = sorted(round(b - a, 3) for a, b in zip(p["bbmin"], p["bbmax"]))
    if p["group"].startswith("top"):
        name = {"top1": "Plywood 23/32 sheet 1", "top2": "Plywood 23/32 sheet 2", "top3": "Plywood 1/2 (acc. desk)"}[p["group"]]
        return name, dims[2], dims[1]
    if p["kind"] == "box" and dims[:2] == [0.75, 1.5]: return "1x2", dims[2], None
    if p["kind"] == "box" and dims[:2] == [1.344, 3.375]: return "2x4", dims[2], None       # measured: 1 11/32 x 3 3/8
    if p["kind"] == "box" and dims[:2] == [3.375, 3.375]: return "4x4", dims[2], None       # measured: 3 3/8 x 3 3/8
    if p["kind"] == "box" and dims[:2] == [1.25, 3.25]: return "2x4 planed", dims[2], None
    if p["kind"] == "box" and dims[:2] == [3.25, 3.25]: return "4x4 planed", dims[2], None
    # Cut length of a shaped part = the length of board it uses: its longest edge (the long point of an angled brace),
    # not the bounding box, which is short by up to 1/cos(45) on a 45-degree brace.
    cut = dims[2]
    if p["kind"] == "prism":
        edges = [math.dist(a, b) for loop in p["loops"] for a, b in zip(loop, loop[1:] + loop[:1])]
        cut = round(max([p["hi"] - p["lo"]] + edges), 3)
    # French-cleat mounts and leg cleats are mating pairs ripped at 15 degrees from one 2x8 (docs/design-notes.md).
    if re.search(r"Leg \d (Mount|Cleat L\d)$", p["name"]):
        return "2x8 (ripped 15°)" + (" planed" if VARIANT else ""), cut, None
    return "2x4 (shaped)" + (" planed" if VARIANT else ""), cut, None


def group(doc, label, parent=None):
    g = [o for o in doc.Objects if o.Label == label and o.TypeId == "App::DocumentObjectGroup"]
    g = g[0] if g else doc.addObject("App::DocumentObjectGroup", "Grp")
    g.Label = label
    if parent and g not in parent.Group: parent.addObject(g)
    return g


def remove(doc, obj):
    for c in list(getattr(obj, "OutList", [])):
        if c.TypeId in ("Part::Face", "Part::Part2DObjectPython") or c.Label.startswith(obj.Label + " "):
            remove(doc, c)
    if obj.Name in [o.Name for o in doc.Objects]:
        doc.removeObject(obj.Name)


def set_color(o, rgb):
    if App.GuiUp:
        o.ViewObject.ShapeColor = tuple(rgb)


def build():
    m = json.load(open(os.path.join(PROJ, "freecad", f"model_{VARIANT}.json" if VARIANT else "model.json")))
    doc = get_doc()
    App.setActiveDocument(doc.Name)          # Draft.make_wire builds in the active document; another variant may be active
    if App.GuiUp:
        import FreeCADGui
        FreeCADGui.ActiveDocument = FreeCADGui.getDocument(doc.Name)
    if "UnitSystem" in doc.PropertiesList:
        doc.UnitSystem = "Imperial decimal (in, lb)"
    model = group(doc, "Model")
    sheet = [o for o in doc.Objects if o.Label == "Parts" and o.TypeId == "Spreadsheet::Sheet"]
    sheet = sheet[0] if sheet else doc.addObject("Spreadsheet::Sheet", "Parts")
    sheet.Label = "Parts"
    sheet.clearAll()
    hdr = ["Part", "Group", "Kind", "Stock", "Cut length", "Width (ply)", "Size X", "Size Y", "Size Z", "X min", "Y min", "Z min"]
    for c, h in zip("ABCDEFGHIJKL", hdr):
        sheet.set(f"{c}1", h)
    sheet.setStyle("A1:L1", "bold")
    want = {p["name"] for p in m["parts"]}
    existing = {o.Label: o for o in doc.Objects if hasattr(o, "WoodPart")}
    for lbl, o in existing.items():
        if lbl not in want: remove(doc, o)
    for row, p in enumerate(m["parts"], start=2):
        st, cut, width = stock(p)
        size = [b - a for a, b in zip(p["bbmin"], p["bbmax"])]
        cells = [p["name"], GROUPS[p["group"]], p["kind"], st, f"={cut} in", f"={width} in" if width else "",
                 *[f"={s} in" for s in size], *[f"={c} in" for c in p["bbmin"]]]
        for c, v in zip("ABCDEFGHIJKL", cells):
            sheet.set(f"{c}{row}", str(v))
        o = existing.get(p["name"])
        if o is not None and o.WoodKind != p["kind"]:
            remove(doc, o); o = None
        grp = group(doc, GROUPS[p["group"]], model)
        if p["kind"] == "box":
            if o is None:
                o = doc.addObject("Part::Box", "Box")
            for prop, col in (("Length", "G"), ("Width", "H"), ("Height", "I")):
                o.setExpression(prop, f"Parts.{col}{row}")
            for ax, col in (("x", "J"), ("y", "K"), ("z", "L")):
                o.setExpression(f".Placement.Base.{ax}", f"Parts.{col}{row}")
        elif p["kind"] == "prism":
            o = make_prism(doc, p, o, row)
        else:
            o = make_poly(doc, p, o)
        o.Label = p["name"]
        for prop, val in (("WoodPart", True), ("WoodKind", p["kind"]), ("Stock", st), ("Level", p["group"])):
            if prop not in o.PropertiesList:
                typ = "App::PropertyBool" if prop == "WoodPart" else "App::PropertyString"
                o.addProperty(typ, prop, "Wood")
            setattr(o, prop, val)
        if "CutLength" not in o.PropertiesList:
            o.addProperty("App::PropertyLength", "CutLength", "Wood")
        o.setExpression("CutLength", f"Parts.E{row}")
        if o not in grp.Group: grp.addObject(o)
        set_color(o, p["color"])
    # hardware: rebuild as meshes each time
    for g in [o for o in doc.Objects if o.TypeId == "App::DocumentObjectGroup"]:   # stale groups
        if g.Label not in set(GROUPS.values()) | {"Model"} and not g.Group: doc.removeObject(g.Name)
    hw = group(doc, "Hardware", model)
    for o in list(hw.Group): doc.removeObject(o.Name)
    for h in m["hardware"]:
        tris = []
        for f in h["faces"]:
            for k in range(1, len(f) - 1):
                tris.append([V(*h["verts"][i]) * IN for i in (f[0], f[k], f[k + 1])])
        o = doc.addObject("Mesh::Feature", "HW")
        o.Mesh = Mesh.Mesh(tris); o.Label = h["name"]
        hw.addObject(o)
        if App.GuiUp: o.ViewObject.ShapeColor = (0.55, 0.57, 0.6)
    references(doc, m, model)
    for o in [o for o in doc.Objects if o.TypeId == "Part::Face" and not o.InList and not o.Sources]:
        doc.removeObject(o.Name)             # profile faces orphaned by an earlier rebuild ("No shapes linked")
    doc.recompute()
    doc.saveAs(FCSTD) if not doc.FileName else doc.save()
    bad = [o.Label for o in doc.Objects if hasattr(o, "WoodPart") and (not o.Shape.isValid() or o.Shape.Volume <= 0)]
    return {"parts": len(m["parts"]), "hardware": len(m["hardware"]), "invalid": bad, "file": doc.FileName}


HOLE_D = 25 / 64                              # bolt hole, inches (3/8" bolts, match-drilled)


def references(doc, m, model):
    """Geometry the drawings dimension to, kept in group "Reference geometry" and updated in place (the drawing views
    and their dimensions link to these objects, so they must never be deleted and re-made):
      * "Hole <bolt>": a 25/64" cylinder along every bolt's axis, over the bolt's length. Views looking down a bolt
        show it as a circle, whose centre vertex the hole-position dimensions measure to.
      * "Floor (acc desk)": a plane at floor height under the accessory desk mount, for its heights above the floor.
    Hidden in the 3D view; TechDraw projects them anyway."""
    grp = group(doc, "Reference geometry", model)
    want = {}
    for h in m["hardware"]:
        if not h["name"].startswith("Bolt "): continue
        vs = h["verts"]
        lo = [min(v[k] for v in vs) for k in range(3)]; hi = [max(v[k] for v in vs) for k in range(3)]
        ext = [b - a for a, b in zip(lo, hi)]; ax = ext.index(max(ext))
        c = V(*[(a + b) / 2 for a, b in zip(lo, hi)]) * IN
        d = V(*[1 if k == ax else 0 for k in range(3)])
        rot = App.Rotation(V(0, 0, 1), d)
        want["Hole " + h["name"][5:]] = ("Part::Cylinder", dict(Radius=HOLE_D / 2 * IN, Height=ext[ax] * IN),
                                         App.Placement(c - d * (ext[ax] * IN / 2), rot))
    acc = [p for p in m["parts"] if p["group"] in ("accdesk", "top3")]
    if acc:
        lo = [min(p["bbmin"][k] for p in acc) for k in range(2)]; hi = [max(p["bbmax"][k] for p in acc) for k in range(2)]
        floor = min(p["bbmin"][2] for p in m["parts"])
        want["Floor (acc desk)"] = ("Part::Plane", dict(Length=(hi[0] - lo[0]) * IN, Width=(hi[1] - lo[1]) * IN),
                                    App.Placement(V(lo[0], lo[1], floor) * IN, App.Rotation()))
    have = {o.Label: o for o in grp.Group}
    for lbl, o in have.items():
        if lbl not in want: doc.removeObject(o.Name)
    for lbl, (typ, props, pl) in want.items():
        o = have.get(lbl)
        if o is None or o.TypeId != typ:
            if o is not None: doc.removeObject(o.Name)
            o = doc.addObject(typ, "Ref"); o.Label = lbl; grp.addObject(o)
        for k, val in props.items():
            if abs(getattr(o, k).Value - val) > 1e-6: setattr(o, k, val)
        if not o.Placement.isSame(pl, 1e-6): o.Placement = pl
        if App.GuiUp: o.ViewObject.Visibility = False


def make_prism(doc, p, o, row):
    ax = "xyz".index(p["axis"]); uv = [a for a in range(3) if a != ax]
    def P3(u, v):
        c = [0, 0, 0]; c[ax] = p["lo"] * IN; c[uv[0]] = u * IN; c[uv[1]] = v * IN
        return V(*c)
    if o is not None:                       # rebuild the profile; keep the object
        old_face = o.Base
        o.Base = None
        srcs = list(getattr(old_face, "Sources", None) or []) if old_face is not None else []
        if old_face is not None: remove(doc, old_face)
        for w in srcs:                      # the Draft wires (Part::FeaturePython in FreeCAD 1.1) that remove() misses
            if doc.getObject(w.Name) is not None and not w.InList: doc.removeObject(w.Name)
    for w in [x for x in doc.Objects if x.Label.startswith(p["name"] + " profile ") and not x.InList]:
        doc.removeObject(w.Name)            # orphans left by earlier runs
    wires = []
    for k, lp in enumerate(p["loops"]):
        w = Draft.make_wire([P3(*q) for q in lp], closed=True, face=False)
        w.Label = f"{p['name']} profile {k}"
        if App.GuiUp: w.ViewObject.Visibility = False
        wires.append(w)
    face = doc.addObject("Part::Face", "Profile")
    face.Sources = wires; face.Label = f"{p['name']} face"
    if App.GuiUp: face.ViewObject.Visibility = False
    if o is None:
        o = doc.addObject("Part::Extrusion", "Prism")
    o.Base = face
    o.DirMode = "Custom"; d = [0, 0, 0]; d[ax] = 1; o.Dir = V(*d)
    o.Solid = True
    o.setExpression("LengthFwd", f"Parts.{'GHI'[ax]}{row}")
    return o


def make_poly(doc, p, o):
    vs = [V(*v) * IN for v in p["verts"]]
    faces = []
    for f in p["faces"]:
        try:
            faces.append(Part.Face(Part.makePolygon([vs[i] for i in f] + [vs[f[0]]])))
        except Part.OCCError:              # not planar (a variant's re-fit can warp a bevel slightly): split into triangles
            for k in range(1, len(f) - 1):
                faces.append(Part.Face(Part.makePolygon([vs[f[0]], vs[f[k]], vs[f[k + 1]], vs[f[0]]])))
    solid = Part.Solid(Part.Shell(faces)).removeSplitter()
    if o is None:
        o = doc.addObject("Part::Feature", "Solid")
    o.Shape = solid
    return o


result = build()
print(result)
