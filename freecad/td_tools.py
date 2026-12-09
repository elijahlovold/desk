"""TechDraw helpers for editing the drawings in place (FreeCAD MCP bridge or the Python console).

The drawing pages in Table.FCStd are the source; edit them directly, never regenerate them. A TechDraw dimension
references view geometry by index ("Vertex12", "Edge3"), and the indices change whenever the view's geometry changes
(a part added to or removed from a view, a part resized). Wrap such edits in snapshot()/reattach():

    exec(open("/home/elovold/repos/bench/freecad/td_tools.py").read())
    snap, s0 = snapshot(view), sig(view)   # where each dimension's references are, in view coordinates
    ... change view.Source / the model ...
    doc.recompute(); wait(view, s0)        # view.recompute() alone does not pick up new source objects; the
                                           # hidden-line removal runs in a thread, wait() waits for its result
    reattach(view, snap)                   # re-point every dimension at the geometry now at those spots
    audit(doc, typed)                      # every measurement against the values it should have

TechDraw's own dimension auto-correct may re-map references while a view changes; reattach() overrides it, and
restore_refs() copies references back from a saved copy of the file if an edit went wrong.
Every dimension is a true measurement (Arbitrary = False); its text comes from the document's unit system.
adopt(view, holes_for(view)) moved the hole dimensions from cosmetic points onto the "Hole ..." cylinders.
"""
import time
import FreeCAD as App

TOL = 0.05     # mm, unscaled view coordinates


def sig(view):
    """a fingerprint of the view's current 2D geometry"""
    out = []
    for k in range(10000):
        try:
            q = view.getVertexBySelection(f"Vertex{k}").Point
        except Exception:
            break
        out.append((round(q.x, 3), round(q.y, 3)))
    return tuple(out)


def wait(view, before=None, timeout=20.0):
    """DrawViewPart runs its hidden-line removal in a thread, and keeps the old geometry until it is done: wait until
    the geometry differs from `before` (when given) and has stopped changing."""
    import FreeCADGui as Gui
    t0, last, stable = time.time(), None, 0
    while time.time() - t0 < timeout:
        Gui.updateGui(); time.sleep(0.05)
        s = sig(view)
        if s and s == last and (before is None or s != before):
            stable += 1
            if stable >= 4: return view
        else:
            stable = 0
        last = s
    App.Console.PrintWarning(f"td_tools.wait: {view.Label} did not settle\n")
    return view


def dims_of(view):
    return [o for o in view.InList if o.TypeId == "TechDraw::DrawViewDimension"]


def _geom(view, sub):
    """(kind, data) of a 2D reference: vertex -> point, edge -> (start, end) or circle centre."""
    if sub.startswith("Vertex"):
        p = view.getVertexBySelection(sub).Point          # cosmetic vertices are in the same list, same frame
        return ("V", (p.x, p.y), _is_cosmetic(view, sub))
    e = view.getEdgeBySelection(sub)
    vs = [(q.Point.x, q.Point.y) for q in e.Vertexes]
    if len(vs) == 1 or e.Curve.TypeId == "Part::GeomCircle":
        c = e.Curve.Center
        return ("C", (c.x, c.y, e.Curve.Radius), _is_cosmetic(view, sub))
    return ("E", tuple(sorted(vs)), _is_cosmetic(view, sub))


def _is_cosmetic(view, sub):
    try:
        f = view.getCosmeticVertexBySelection if sub.startswith("Vertex") else view.getCosmeticEdgeBySelection
        return f(sub) is not None
    except Exception:
        return False


def snapshot(view):
    return {d.Name: [_geom(view, s) for s in d.References2D[0][1]] for d in dims_of(view)}


def find(view, g, real_only=False):
    """the current reference name for a snapshot entry, or None"""
    kind, data, cos = g
    if kind == "V":
        for k in range(len(view.getVisibleVertexes()) + 200):
            s = f"Vertex{k}"
            try:
                q = view.getVertexBySelection(s).Point
            except Exception:
                continue
            if real_only and _is_cosmetic(view, s): continue
            if abs(q.x - data[0]) < TOL and abs(q.y - data[1]) < TOL:
                return s
        return None
    for k in range(len(view.getVisibleEdges()) + len(view.getHiddenEdges()) + 200):
        s = f"Edge{k}"
        try:
            g2 = _geom(view, s)
        except Exception:
            continue
        if g2[0] == kind and all(abs(a - b) < TOL for a, b in zip(_flat(g2[1]), _flat(data))):
            if real_only and g2[2]: continue
            return s
    return None


def _flat(t):
    out = []
    for x in t:
        out.extend(_flat(x) if isinstance(x, tuple) else [x])
    return out


def _shift(g, off):
    kind, data, cos = g
    if kind == "V": return (kind, (data[0] + off[0], data[1] + off[1]), cos)
    if kind == "C": return (kind, (data[0] + off[0], data[1] + off[1], data[2]), cos)
    return (kind, tuple(sorted((a + off[0], b + off[1]) for a, b in data)), cos)


def offset(view, snap):
    """TechDraw centres a view's geometry on its bounding box, so adding a part that sticks out (a floor plane) moves
    every old point by the same amount: find that shift by voting over the snapshot's real vertices"""
    old = [g[1] for gs in snap.values() for g in gs if g[0] == "V" and not g[2]]
    if not old: return (0.0, 0.0)
    cur = []
    for k in range(len(view.getVisibleVertexes()) + 200):
        try:
            q = view.getVertexBySelection(f"Vertex{k}").Point; cur.append((q.x, q.y))
        except Exception:
            continue
    best, score = (0.0, 0.0), -1
    for c in cur:
        off = (c[0] - old[0][0], c[1] - old[0][1])
        n = sum(any(abs(o[0] + off[0] - x) < TOL and abs(o[1] + off[1] - y) < TOL for x, y in cur) for o in old)
        if n > score or (n == score and abs(off[0]) + abs(off[1]) < abs(best[0]) + abs(best[1])):
            best, score = off, n
    return best


def reattach(view, snap):
    """re-point each dimension in snap at the geometry at its old spot (allowing for a shift of the whole view).
    All or nothing: if any dimension cannot be re-attached, none is changed and the misses are returned."""
    wait(view)
    off = offset(view, snap)
    new, bad = {}, []
    for name, gs in snap.items():
        d = view.Document.getObject(name)
        if d is None: continue
        gs = [_shift(g, off) for g in gs]
        subs = [find(view, g, real_only=g[2]) or find(view, g) for g in gs]   # cosmetic -> real geometry there, if any
        if None in subs: bad.append((name, d.Type, gs))
        else: new[name] = subs
    if bad: return bad
    for name, subs in new.items():
        view.Document.getObject(name).References2D = [(view, subs)]
    view.Document.recompute()
    return bad


def parse_len(t):
    """typed dimension text ('23 31/32"', '2\' 3 1/2"', '45°') -> inches or degrees, or None"""
    import re
    t = t.replace("°", "").replace('"', "").replace("″", "").strip()
    ft = 0.0
    m = re.match(r"^(\d+)'\s*-?\s*(.*)$", t)
    if m: ft, t = float(m.group(1)) * 12, m.group(2).strip()
    if not t: return ft
    val = 0.0
    for tok in re.split(r"[\s+-]+", t):
        if not tok: continue
        if re.fullmatch(r"\d+/\d+", tok): a, b = tok.split("/"); val += float(a) / float(b)
        elif re.fullmatch(r"\d+(\.\d+)?", tok): val += float(tok)
        else: return None
    return ft + val


def audit(doc, typed=None):
    """every dimension: (page, view, name, type, measured, typed) where the measurement disagrees with `typed`
    (the old typed text, {name: text}; default: the current FormatSpec of Arbitrary dimensions)"""
    import math
    bad = []
    for o in doc.Objects:
        if o.TypeId != "TechDraw::DrawViewDimension": continue
        txt = (typed or {}).get(o.Name, o.FormatSpec if o.Arbitrary else None)
        if txt is None: continue
        want = parse_len(txt)
        raw = o.getRawValue()
        got = raw if o.Type.startswith("Angle") else raw / 25.4          # angles come back in degrees
        v = o.References2D[0][0] if o.References2D else None
        pg = [p.Label for p in (v.InList if v else []) if p.TypeId == "TechDraw::DrawPage"]
        if want is None or abs(got - want) > 1 / 64 + 1e-6:
            bad.append((pg[0] if pg else "?", v.Label if v else "?", o.Name, o.Type, round(got, 4), txt))
    return bad


def holes_for(view):
    """the "Hole ..." reference cylinders that look like circles in `view` and pass through one of its parts"""
    doc = view.Document
    dr = view.Direction
    out = []
    wood = [s for s in view.Source if not s.Label.startswith(("Hole ", "Floor"))]
    for h in doc.Objects:
        if not h.Label.startswith("Hole ") or h.TypeId != "Part::Cylinder": continue
        ax = h.Placement.Rotation.multVec(App.Vector(0, 0, 1))
        if abs(abs(ax.dot(dr)) - 1) > 1e-6: continue
        bb = h.Shape.BoundBox
        if any(w.Shape.BoundBox.intersect(bb) for w in wood): out.append(h)
    return out


def _cosmetics(view):
    vs, es = [], []
    for k in range(400):
        s = f"Vertex{k}"
        try:
            c = view.getCosmeticVertexBySelection(s)
        except Exception:
            c = None
        if c is not None: vs.append((s, c.Tag))
        s = f"Edge{k}"
        try:
            c = view.getCosmeticEdgeBySelection(s)
        except Exception:
            c = None
        if c is not None: es.append((s, c.Tag))
    return vs, es


def adopt(view, add, hidden=None):
    """add reference objects (holes, floor) to a view, move every dimension from cosmetic points onto the real geometry
    now at the same spot, and delete the cosmetic vertices / edges that real geometry replaced.
    Returns {"bad": dimensions not re-attached, "kept": cosmetic edges with no real twin}."""
    doc = view.Document
    snap = snapshot(view)
    cv, ce = _cosmetics(view)
    cgeo = {tag: _geom(view, s) for s, tag in ce}
    s0 = sig(view)
    if hidden is not None: view.HardHidden = hidden      # hidden lines: a hole behind another part has only a hidden circle
    view.Source = list(view.Source) + [o for o in add if o not in view.Source]
    view.Document.recompute(); wait(view, s0)
    bad = reattach(view, snap)
    if bad: return {"bad": bad, "kept": None}
    used = {s for d in dims_of(view) for s in d.References2D[0][1]}
    cv, ce = _cosmetics(view)
    if any(s in used for s, _ in cv): return {"bad": "a dimension still uses a cosmetic vertex", "kept": None}
    kept = []
    off = offset(view, snap)
    for s, tag in ce:
        g = cgeo.get(tag)
        twin = g is not None and find(view, _shift((g[0], g[1], True), off), real_only=True)
        if twin and s not in used: view.removeCosmeticEdge(tag)
        else: kept.append(s)
    snap = snapshot(view)                 # removing cosmetics renumbers the cosmetic vertices after them
    s0 = sig(view)
    for s, tag in cv: view.removeCosmeticVertex(tag)
    view.Document.recompute(); wait(view, s0 if cv else None)
    bad = reattach(view, snap)
    return {"bad": bad, "kept": kept}


def open_copy(path):
    """open a saved file as a separate, hidden document, for reading only: never export pages from it (a hidden
    document has no view providers, and TechDrawGui.exportPageAsPdf on one crashes FreeCAD). Refuses a file that is already open: FreeCAD would hand back
    the open document itself, and closing that afterwards would close the user's document and drop unsaved edits."""
    import os
    for d in App.listDocuments().values():
        if d.FileName and os.path.realpath(d.FileName) == os.path.realpath(path):
            raise RuntimeError(f"{path} is open as {d.Name}; copy the file first and open the copy")
    return App.openDocument(path, hidden=True)


def restore_refs(doc, backup_path, view_labels):
    """copy the dimension references of the named views back from a saved copy of the document (same object names)"""
    b = open_copy(backup_path)
    try:
        for lbl in view_labels:
            vb = [o for o in b.Objects if o.Label == lbl][0]
            v = [o for o in doc.Objects if o.Label == lbl][0]
            for o in vb.InList:
                if o.TypeId == "TechDraw::DrawViewDimension" and doc.getObject(o.Name) is not None:
                    doc.getObject(o.Name).References2D = [(v, list(o.References2D[0][1]))]
    finally:
        App.closeDocument(b.Name)
    doc.recompute()


def style_floor(view, style=4, weight=0.25):
    """draw the "Floor ..." reference plane in a view as a thin dash-dot line (style 4) instead of a solid outline.
    Formats are kept by edge index, so this runs again after every model change (drawings.py export does it)."""
    floor = [s for s in view.Source if s.Label.startswith("Floor")]
    if not floor: return 0
    view.clearGeomFormats()
    ys = []
    for k in range(10000):
        try: ys.append(view.getVertexBySelection(f"Vertex{k}").Point.y)
        except Exception: break
    z = min(ys)                                    # the floor is the lowest thing in every view it is in
    n = 0
    for k in range(10000):
        try: e = view.getEdgeBySelection(f"Edge{k}")
        except Exception: break
        if _is_cosmetic(view, f"Edge{k}"): continue
        if all(abs(q.Point.y - z) < TOL for q in e.Vertexes):
            view.formatGeometricEdge(k, style, weight, (0.0, 0.0, 0.0, 1.0), True); n += 1   # RGBA: FreeCAD 26 reads a 3-tuple as transparent
    view.Document.recompute()
    return n


CHAR_W = 0.62          # osifont, measured on the PDF: average character advance / text height (incl. quotes)


def ftin(inches, den=32):
    """the label FreeCAD prints for a length in the Building US schema (fractions to 1/den):
    90 -> 7' 6", 58.25 -> 4' 10" + 1/4", 1.875 -> 1" + 7/8", 0.96875 -> 31/32", 12.28125 -> 1' 9/32" (no 0")."""
    from fractions import Fraction
    n = round(inches * den)
    ft, rem = divmod(n, 12 * den)
    whole, f = divmod(rem, den)
    parts = []
    if ft: parts.append(f"{ft}'")
    fr = f'{Fraction(f, den)}"' if f else ""
    if whole and fr: parts.append(f'{whole}" + {fr}')
    elif whole: parts.append(f'{whole}"')
    elif fr: parts.append(fr)
    return " ".join(parts) or '0"'


def text_of(dm):
    """the label as printed on the page (getText() gives the app-side text, which differs for feet-inch)"""
    if dm.Arbitrary:                               # fixed text, e.g. drawings.odd_dims(): 1' 2 7/16" + 1/32"
        return dm.FormatSpec
    if dm.Type.startswith(("Distance", "Radius", "Diameter")) and "Building US" in dm.Document.UnitSystem:
        return ftin(dm.getRawValue() / 25.4)
    return dm.getText()


def label_box(dm):
    """(view, axis, row, ideal centre, half width, current centre) of a DistanceX / DistanceY label, page mm relative
    to the view centre; the ideal centre is the middle of the measured span. None for other dimensions."""
    if dm.Type not in ("DistanceX", "DistanceY"): return None
    v, subs = dm.References2D[0]
    fs = dm.ViewObject.Fontsize.Value if App.GuiUp else 2.8
    w = len(text_of(dm)) * fs * CHAR_W
    try:
        a, b = [v.getVertexBySelection(x).Point for x in subs]
    except Exception:
        a = b = None
    if dm.Type == "DistanceX":
        mid = (a.x + b.x) / 2 * v.Scale if a else dm.X.Value
        return (v, "x", round(dm.Y.Value, 1), mid, w / 2, dm.X.Value)
    mid = (a.y + b.y) / 2 * v.Scale if a else dm.Y.Value
    return (v, "y", round(dm.X.Value, 1), mid, w / 2, dm.Y.Value)


def label_rect(dm):
    """axis-aligned page rectangle (x0, y0, x1, y1) of any dimension label, absolute page mm"""
    v = dm.References2D[0][0]
    fs = dm.ViewObject.Fontsize.Value if App.GuiUp else 2.8
    w, h = len(text_of(dm)) * fs * CHAR_W, fs * 1.15
    x, y = v.X.Value + dm.X.Value, v.Y.Value + dm.Y.Value
    if dm.Type == "DistanceY": w, h = h, w
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def collisions(page, pad=0.4):
    """pairs of dimension labels (and balloons) whose rectangles overlap"""
    items = []
    for o in page.Views:
        if o.TypeId == "TechDraw::DrawViewDimension":
            items.append((o.Name, label_rect(o)))
        elif o.TypeId == "TechDraw::DrawViewBalloon":
            v = o.SourceView; r = 3.6
            x, y = v.X.Value + o.X.Value, v.Y.Value + o.Y.Value
            items.append((o.Name, (x - r, y - r, x + r, y + r)))
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (n1, a), (n2, b) = items[i], items[j]
            if a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad:
                out.append((n1, n2))
    return out


def _spread(items, gap):
    """1-D: items [(ideal centre, half width, key)] -> {key: centre}, no overlaps, least total movement"""
    items = sorted(items)
    clusters = []
    for c, hw, k in items:
        clusters.append([(c, hw, k)])
        while len(clusters) > 1:
            a, b = clusters[-2], clusters[-1]
            def place(cl):
                offs, o = [], 0.0
                for i, (c_, hw_, k_) in enumerate(cl):
                    if i: o += cl[i - 1][1] + hw_ + gap
                    offs.append(o)
                s = sum(c_ - o_ for (c_, _, _), o_ in zip(cl, offs)) / len(cl)
                return [s + o_ for o_ in offs]
            pa, pb = place(a), place(b)
            if pa[-1] + a[-1][1] + gap > pb[0] - b[0][1]:
                clusters[-2:] = [a + b]
            else:
                break
    out = {}
    for cl in clusters:
        offs, o = [], 0.0
        for i, (c_, hw_, k_) in enumerate(cl):
            if i: o += cl[i - 1][1] + hw_ + gap
            offs.append(o)
        s = sum(c_ - o_ for (c_, _, _), o_ in zip(cl, offs)) / len(cl)
        for (c_, hw_, k_), o_ in zip(cl, offs): out[k_] = s + o_
    return out


def _measured_at(dm, ax):
    """page coordinate (relative to the view centre) of what a dimension measures, across its row direction"""
    v, subs = dm.References2D[0]
    pts = [v.getVertexBySelection(x).Point for x in subs]
    return sum((q.y if ax == "x" else q.x) for q in pts) / len(pts) * v.Scale


def _view_extent(v, ax):
    vals = []
    for k in range(10000):
        try: q = v.getVertexBySelection(f"Vertex{k}").Point
        except Exception: break
        vals.append(q.y if ax == "x" else q.x)
    return min(vals) * v.Scale, max(vals) * v.Scale


def spread_rows(page, gap=2.0, stagger=4.6):
    """lay out the dimension labels of a page without overlaps, moving them as little as possible:
      * labels sharing a dimension line move apart along it;
      * where a row's labels need more room than its span gives (a label pushed > 3 mm off its place), alternate
        labels go to a second line `stagger` mm further out, and every row further out on that side of the view
        moves out by the same amount;
      * captions under a view move down to stay clear of its lowest row.
    Returns the number of dimensions moved."""
    doc = page.Document
    groups = {}                       # (view, axis, side) -> {row: [items]}
    for dm in page.Views:
        if dm.TypeId != "TechDraw::DrawViewDimension": continue
        b = label_box(dm)
        if not b: continue
        v, ax, row, _, hw, cur = b
        lo, hi = _view_extent(v, ax)
        side = 1 if row > hi - 0.5 else (-1 if row < lo + 0.5 else 0)
        groups.setdefault((v.Name, ax, side), {}).setdefault(row, []).append((cur, hw, dm.Name))
    moved = set()
    def setrow(name, ax, val):
        dm = doc.getObject(name)
        if ax == "x":
            if abs(dm.Y.Value - val) > 0.01: dm.Y = val; moved.add(name)
        else:
            if abs(dm.X.Value - val) > 0.01: dm.X = val; moved.add(name)
    def setpos(name, ax, val):
        dm = doc.getObject(name)
        if ax == "x":
            if abs(dm.X.Value - val) > 0.05: dm.X = val; moved.add(name)
        else:
            if abs(dm.Y.Value - val) > 0.05: dm.Y = val; moved.add(name)
    for (vn, ax, side), rows in groups.items():
        shift = 0.0
        order = sorted(rows, key=lambda r: abs(r)) if side == 0 else sorted(rows, key=lambda r: r * side)
        for row in order:
            items = sorted(rows[row])
            r = row + side * shift
            for _, _, name in items: setrow(name, ax, r)
            new = _spread(items, gap)
            if len(items) >= 3 and max(abs(new[n] - c) for c, _, n in items) > 3.0:
                out = side or (1.0 if r >= _measured_at(doc.getObject(items[0][2]), ax) else -1.0)
                lines = (items[0::2], items[1::2])
                new = {}
                for k, line in enumerate(lines):
                    new.update(_spread(line, gap))
                    if k:
                        for _, _, name in line: setrow(name, ax, r + out * stagger)
                if side: shift += stagger
            for c, hw, name in items: setpos(name, ax, new[name])
    doc.recompute()
    # captions: an annotation centred under a view must clear the view's lowest label
    for c in page.Views:
        if c.TypeId != "TechDraw::DrawViewAnnotation" or len(c.Text) != 1: continue
        under = [v for v in page.Views if v.TypeId.startswith("TechDraw::DrawView") and v.Label == c.Text[0]]
        if not under: continue
        v = under[0]
        low = [label_rect(d)[1] for d in page.Views if d.TypeId == "TechDraw::DrawViewDimension"
               and d.References2D and d.References2D[0][0] == v]
        if low and c.Y.Value + c.TextSize.Value > min(low) - 2.0:
            c.Y = min(low) - 2.0 - c.TextSize.Value; moved.add(c.Name)
    doc.recompute()
    return len(moved)


def restore_positions(doc, backup_path, types=("DistanceX", "DistanceY")):
    """copy dimension label positions back from a saved copy of the document (same object names)"""
    b = open_copy(backup_path)
    try:
        for o in b.Objects:
            if o.TypeId == "TechDraw::DrawViewDimension" and o.Type in types:
                c = doc.getObject(o.Name)
                if c is not None and c.Type == o.Type: c.X, c.Y = o.X, o.Y
    finally:
        App.closeDocument(b.Name)
    doc.recompute()


def _near(view, g, real_only):
    """the reference in `view` nearest to snapshot entry g (no tolerance): (name, distance mm)"""
    kind, data, _ = g
    best = (None, 1e9)
    if kind == "V":
        for k in range(10000):
            s = f"Vertex{k}"
            try: q = view.getVertexBySelection(s).Point
            except Exception: break
            if real_only and _is_cosmetic(view, s): continue
            dd = ((q.x - data[0]) ** 2 + (q.y - data[1]) ** 2) ** 0.5
            if dd < best[1]: best = (s, dd)
        return best
    for k in range(10000):
        s = f"Edge{k}"
        try: g2 = _geom(view, s)
        except Exception:
            if k > len(view.getVisibleEdges()) + len(view.getHiddenEdges()) + 200: break
            continue
        if g2[0] != kind or (real_only and g2[2]): continue
        if kind == "C":
            dd = ((g2[1][0] - data[0]) ** 2 + (g2[1][1] - data[1]) ** 2) ** 0.5 + abs(g2[1][2] - data[2])
        else:
            a, b = g2[1], data
            d1 = max(((a[0][0] - b[0][0]) ** 2 + (a[0][1] - b[0][1]) ** 2) ** 0.5, ((a[1][0] - b[1][0]) ** 2 + (a[1][1] - b[1][1]) ** 2) ** 0.5)
            d2 = max(((a[0][0] - b[1][0]) ** 2 + (a[0][1] - b[1][1]) ** 2) ** 0.5, ((a[1][0] - b[0][0]) ** 2 + (a[1][1] - b[0][1]) ** 2) ** 0.5)
            dd = min(d1, d2)
        if dd < best[1]: best = (s, dd)
    return best


def rematch(doc, old_path, max_move=4.0, views=None):
    """after a model rebuild that re-created shapes (renumbered their vertices), re-point every dimension at the
    geometry nearest to where its references were in a saved copy of the document (same object names).
    max_move: mm (unscaled view coordinates) a reference may have moved. Returns {dim: (old value, new value)} for
    the dimensions changed, and the list of those that could not be matched."""
    b = open_copy(old_path)
    changed, missing = {}, []
    try:
        b.recompute()
        for vb in [o for o in b.Objects if o.TypeId in ("TechDraw::DrawViewPart", "TechDraw::DrawViewDetail")]:
            if views and vb.Label not in views: continue
            v = [o for o in doc.Objects if o.Label == vb.Label and o.TypeId == vb.TypeId]
            if not v: continue
            v = v[0]; wait(vb); wait(v)
            for db in set(dims_of(vb)):
                dm = doc.getObject(db.Name)
                if dm is None: continue
                old = db.getRawValue()
                gs = [_geom(vb, s) for s in db.References2D[0][1]]
                found = [_near(v, g, g[2] is False) for g in gs]
                if any(n is None or dd > max_move for n, dd in found):
                    missing.append((v.Label, db.Name, [round(dd, 2) for _, dd in found])); continue
                dm.References2D = [(v, [n for n, _ in found])]
                changed[db.Name] = (old, None)
        doc.recompute()
        for n in changed: changed[n] = (changed[n][0], doc.getObject(n).getRawValue())
    finally:
        App.closeDocument(b.Name)
    return changed, missing


def _span(dm):
    """(lo, hi) of what a DistanceX / DistanceY measures, along its axis, page mm relative to the view centre"""
    v, subs = dm.References2D[0]
    pts = [v.getVertexBySelection(s).Point for s in subs]
    vals = [(p.x if dm.Type == "DistanceX" else p.y) * v.Scale for p in pts]
    return min(vals), max(vals)


def tidy(page, row_tol=2.5, gap=0.8, far=1.5):
    """square up a page's distance dimensions without undoing a hand layout:
      * labels: a label outside its arrows and more than `far` mm beyond where it would sit right next to the arrow
        moves in next to the arrow (same side). Labels between their arrows are left where they are;
      * rows: dimension lines of one view and direction within `row_tol` mm of each other, whose spans do not overlap,
        move onto one line (the one farthest from the view centre).
    Every move is undone if it makes that label overlap another label or a balloon.
    Returns the names of the dimensions changed."""
    doc = page.Document
    dims = [o for o in page.Views if o.TypeId == "TechDraw::DrawViewDimension" and o.Type in ("DistanceX", "DistanceY")]
    changed = set()

    def hits(dm):
        return any(dm.Name in pair for pair in collisions(page, pad=-0.5))

    def try_move(dm, attr, val):
        old = getattr(dm, attr).Value
        if abs(old - val) < 0.05: return
        before = hits(dm)
        setattr(dm, attr, val); doc.recompute()
        if hits(dm) and not before:
            setattr(dm, attr, old); doc.recompute()
        else:
            changed.add(dm.Name)

    for dm in dims:                                   # labels next to their arrows
        lo, hi = _span(dm)
        fs = dm.ViewObject.Fontsize.Value
        arrow = dm.ViewObject.Arrowsize.Value if "Arrowsize" in dm.ViewObject.PropertiesList else 2.0
        hw = len(text_of(dm)) * fs * CHAR_W / 2
        attr = "X" if dm.Type == "DistanceX" else "Y"
        cur = getattr(dm, attr).Value
        if cur - hw >= hi:                            # beyond the high end
            want = hi + arrow + gap + hw
            if cur - want > far: try_move(dm, attr, want)
        elif cur + hw <= lo:                          # beyond the low end
            want = lo - arrow - gap - hw
            if want - cur > far: try_move(dm, attr, want)

    groups = {}                                       # rows that nearly line up
    for dm in dims:
        row = dm.Y.Value if dm.Type == "DistanceX" else dm.X.Value
        groups.setdefault((dm.References2D[0][0].Name, dm.Type), []).append([row, dm])
    for items in groups.values():
        items.sort(key=lambda t: t[0])
        clusters, cur = [], [items[0]]
        for it in items[1:]:
            if it[0] - cur[-1][0] <= row_tol: cur.append(it)
            else: clusters.append(cur); cur = [it]
        clusters.append(cur)
        for cl in clusters:
            if len(cl) < 2 or max(r for r, _ in cl) - min(r for r, _ in cl) < 0.05: continue
            spans = sorted(_span(dm) for _, dm in cl)
            if any(spans[i][1] > spans[i + 1][0] + 0.01 for i in range(len(spans) - 1)): continue
            target = max((r for r, _ in cl), key=abs)
            for r, dm in cl:
                try_move(dm, "Y" if dm.Type == "DistanceX" else "X", target)
    return sorted(changed)


def _part_frames(view):
    """per source part: (label, centre, unit axis, t0, t1, bbox) in the view's balloon coordinates (unscaled, centred
    like the view geometry)"""
    import math
    P = [view.projectPoint(p.Point) for s in view.Source for p in s.Shape.Vertexes]
    cx = (min(p.x for p in P) + max(p.x for p in P)) / 2; cy = (min(p.y for p in P) + max(p.y for p in P)) / 2
    out = []
    for s in view.Source:
        if s.Label.startswith(("Hole ", "Floor")): continue
        ps = [(q.x - cx, q.y - cy) for q in (view.projectPoint(v.Point) for v in s.Shape.Vertexes)]
        mx = sum(x for x, _ in ps) / len(ps); my = sum(y for _, y in ps) / len(ps)
        sxx = sum((x - mx) ** 2 for x, _ in ps); syy = sum((y - my) ** 2 for _, y in ps); sxy = sum((x - mx) * (y - my) for x, y in ps)
        a = 0.5 * math.atan2(2 * sxy, sxx - syy); ux, uy = math.cos(a), math.sin(a)
        ts = [(x - mx) * ux + (y - my) * uy for x, y in ps]
        bb = (min(x for x, _ in ps), max(x for x, _ in ps), min(y for _, y in ps), max(y for _, y in ps))
        out.append((s.Label, (mx, my), (ux, uy), min(ts), max(ts), bb))
    return out


def balloon_part(b, frames=None):
    """the source part a balloon's arrow points at, or None"""
    frames = frames or _part_frames(b.SourceView)
    ox, oy = b.OriginX.Value, b.OriginY.Value
    hit = [f for f in frames if f[5][0] - 1 <= ox <= f[5][1] + 1 and f[5][2] - 1 <= oy <= f[5][3] + 1]
    if len(hit) > 1:                                  # overlapping boxes (a diagonal brace): nearest centreline
        def dist(f):
            (mx, my), (ux, uy), t0, t1, _ = f[1:]
            t = max(t0, min(t1, (ox - mx) * ux + (oy - my) * uy))
            return ((mx + ux * t - ox) ** 2 + (my + uy * t - oy) ** 2) ** 0.5
        hit = [min(hit, key=dist)]
    return hit[0] if hit else None


def short_leaders(page, min_gain=3.0, inset_mm=1.5, parts_by_letter=None):
    """move each balloon's arrow tip to the point of its part's centreline nearest the balloon, when that shortens the
    leader by more than min_gain page mm. Balloons themselves never move. parts_by_letter ({"A": "Frame 1 Back Rail"},
    from the cut-list letters) names each balloon's part; without it the part is guessed from where the arrow points,
    which is ambiguous where parts touch in the view. Returns {balloon: (old mm, new mm)}."""
    import math
    out = {}
    for v in [o for o in page.Views if o.TypeId == "TechDraw::DrawViewPart"]:
        bs = [b for b in page.Views if b.TypeId == "TechDraw::DrawViewBalloon" and b.SourceView == v]
        if not bs: continue
        frames = _part_frames(v)
        for b in bs:
            if parts_by_letter:
                f = [g for g in frames if g[0] == parts_by_letter.get(b.Text)]
                f = f[0] if f else None
            else:
                f = balloon_part(b, frames)
            if f is None: continue
            (mx, my), (ux, uy), t0, t1 = f[1], f[2], f[3], f[4]
            inset = min(inset_mm / v.Scale, (t1 - t0) / 2)
            t = max(t0 + inset, min(t1 - inset, (b.X.Value - mx) * ux + (b.Y.Value - my) * uy))
            nx, ny = mx + ux * t, my + uy * t
            old = math.hypot(b.OriginX.Value - b.X.Value, b.OriginY.Value - b.Y.Value) * v.Scale
            new = math.hypot(nx - b.X.Value, ny - b.Y.Value) * v.Scale
            if old - new > min_gain:
                b.OriginX, b.OriginY = nx, ny
                out[b.Name] = (round(old, 1), round(new, 1))
    page.Document.recompute()
    return out
