"""Drawings (runs inside FreeCAD): (re)build the TechDraw pages of Table.FCStd and export PDFs to docs/drawings/.

Pages (ANSI B, 17x11 in):
  01 Assembly       front / top / right / iso, overall sizes and level heights
  02 Frame 1 plan   level-1 framing from above, member positions (chain dims) + member table
  03 Frame 2 plan   same for level 2
  04 Legs           leg ladders and corner post (elevations, heights above the floor)
  05 Shaped parts   every non-rectangular wooden part, profile dimensioned
  06 Plywood        the five top panels + the sheet cutting diagram
  07 Cut list       grouped cut list and 8-ft board nesting
Dimension labels are fractional inches (nearest 1/16") written when the page is generated: re-run this script after
the model changes. The dimensions stay attached to the geometry, but their text does not update by itself.
Run:  exec(open("/home/elovold/dox/projs/resin-table/freecad/drawings.py").read())
"""
import math, os, time
from fractions import Fraction
import FreeCAD as App

PROJ = "/home/elovold/dox/projs/resin-table"
TPL = "/usr/share/freecad/Mod/TechDraw/Templates/ASME/ANSIB_Landscape.svg"
PDF_DIR = os.path.join(PROJ, "docs", "drawings")
IN = 25.4
V = App.Vector
KERF = 0.125
BOARD = 96.0
PAGE_W, PAGE_H = 431.8, 279.4
AREA = (22, 20, 412, 252)            # usable x0, y0, x1, y1 (mm, y up)
TITLE = (262, 0, 432, 72)            # title block keep-out
ROW = 7.0                            # spacing between dimension rows, mm
DIM_FS = 2.8                         # dimension text height, mm
CAP_FS = 3.5                         # view caption height, mm
NOTE_FS = 2.6                        # note text height, mm


def doc():
    return [d for d in App.listDocuments().values() if d.FileName.endswith("Table.FCStd")][0]


def frac(x):
    n = round(x * 16) / 16
    w = int(n); f = Fraction(n - w).limit_denominator(16)
    if f == 0: return f'{w}"'
    return f'{w} {f.numerator}/{f.denominator}"' if w else f'{f.numerator}/{f.denominator}"'


def gui_wait(k=10):
    import FreeCADGui as Gui
    for _ in range(k): Gui.updateGui(); time.sleep(0.03)


def wait(view, n=150):
    import FreeCADGui as Gui
    for _ in range(n):
        Gui.updateGui()
        try:
            view.getVertexByIndex(0); return True
        except Exception:
            time.sleep(0.05)
    return False


def vertices(view):
    out, i = [], 0
    while True:
        try:
            p = view.getVertexByIndex(i).Point
        except Exception:
            break
        out.append((p.x, p.y)); i += 1
    return out


def parts(d, pred=lambda o: True):
    return [o for o in d.Objects if getattr(o, "WoodPart", False) and pred(o)]


def bbin(o):
    b = o.Shape.BoundBox
    return [b.XMin / IN, b.YMin / IN, b.ZMin / IN, b.XMax / IN, b.YMax / IN, b.ZMax / IN]


def extent(sources, direction, xdir):
    """paper-independent size (mm) of the sources seen along direction: (width, height)"""
    yd = direction.cross(xdir)
    pts = [q.Point for s in sources for q in s.Shape.Vertexes]
    us = [p.dot(xdir) for p in pts]; vs = [p.dot(yd) for p in pts]
    return max(us) - min(us), max(vs) - min(vs)


class Page:
    def __init__(self, d, name, title):
        for o in [o for o in d.Objects if o.TypeId == "TechDraw::DrawPage" and o.Label == name]:
            names = [v.Name for v in o.Views] + [c.Name for v in o.Views if hasattr(v, "Views") for c in v.Views]
            tname = o.Template.Name if o.Template else None
            d.removeObject(o.Name)
            for n in names + [tname]:
                if n and d.getObject(n): d.removeObject(n)
        self.d, self.name, self.meta = d, name, {}
        self.page = d.addObject("TechDraw::DrawPage", "Page"); self.page.Label = name
        t = d.addObject("TechDraw::DrawSVGTemplate", "Template"); t.Template = TPL
        self.page.Template = t
        et = {k: "" for k in t.EditableTexts}
        et.update(DrawingTitle1="Work bench", DrawingTitle2=title, drawing_number=name.split()[0],
                  scale="as noted", Sheet=name.split()[0], DrawnBy="FreeCAD script")
        t.EditableTexts = et

    # -------------------------------------------------------------- views and dimensions
    def view(self, sources, direction, xdir, scale, x, y, caption):
        v = self.d.addObject("TechDraw::DrawViewPart", "View"); self.page.addView(v)
        v.Source = sources; v.Direction = direction; v.XDirection = xdir
        v.ScaleType = "Custom"; v.Scale = scale; v.X = x; v.Y = y
        v.Label = caption
        if hasattr(v, "Caption"): v.Caption = ""
        self.d.recompute(); wait(v)
        yd = direction.cross(xdir)
        pts = [q.Point for s in sources for q in s.Shape.Vertexes]
        vs = vertices(v)
        m = None
        if vs:
            m = (xdir, yd, min(u for u, _ in vs) - min(p.dot(xdir) for p in pts), min(w for _, w in vs) - min(p.dot(yd) for p in pts))
        self.meta[v.Name] = (m, vs, sources)
        if vs:                                   # caption: our own annotation, centred under the geometry
            lo = min(w for _, w in vs) * scale
            c = self.d.addObject("TechDraw::DrawViewAnnotation", "Caption"); self.page.addView(c)
            c.Text = [caption]; c.TextSize = CAP_FS
            c.X = x + (min(u for u, _ in vs) + max(u for u, _ in vs)) / 2 * scale; c.Y = y + lo - CAP_FS * 2.2
        return v

    def vidx(self, v, P):
        (xd, yd, du, dv), vs, _ = self.meta[v.Name]
        u, w = P.dot(xd) + du, P.dot(yd) + dv
        best = min(range(len(vs)), key=lambda i: (vs[i][0] - u) ** 2 + (vs[i][1] - w) ** 2)
        return best if math.hypot(vs[best][0] - u, vs[best][1] - w) < 0.5 else None

    def dim(self, v, ia, ib, kind, pos, along=None):
        """pos: paper offset of the dimension line from the view centre (y for DistanceX, x for DistanceY);
        along: paper position of the text along the line (default: centred between the two points)."""
        if ia is None or ib is None or ia == ib: return None
        vs = self.meta[v.Name][1]; a, b = vs[ia], vs[ib]
        ax = 0 if kind == "DistanceX" else 1
        dist = abs(b[ax] - a[ax])
        if dist < 0.5: return None
        dm = self.d.addObject("TechDraw::DrawViewDimension", "Dim")
        dm.Type = kind; dm.References2D = [(v, f"Vertex{ia}"), (v, f"Vertex{ib}")]
        dm.Arbitrary = True; dm.FormatSpec = frac(dist / IN)
        self.page.addView(dm)
        if App.GuiUp:
            dm.ViewObject.Fontsize = DIM_FS; dm.ViewObject.Arrowsize = 2.0; dm.ViewObject.LineWidth = 0.25
        s = v.Scale
        mid = (a[ax] + b[ax]) / 2 * s if along is None else along
        if ax == 0: dm.X, dm.Y = mid, pos
        else: dm.X, dm.Y = pos, mid
        return dm

    def chain(self, v, kind, side, rows_out=0, only=None, min_gap=0.0):
        """One row of consecutive dims through every distinct coordinate of the view's vertices (or of `only`
        world points), plus an overall dim one row further out. side: 'below'/'above' (X) or 'left'/'right' (Y).
        Coordinates closer than min_gap (inches) to the previous one are skipped. Labels that would collide are
        slid along the row. Returns the number of rows used."""
        (xd, yd, du, dv), vs, src = self.meta[v.Name]
        ax = 0 if kind == "DistanceX" else 1
        s = v.Scale
        lo_u = min(p[0] for p in vs); hi_u = max(p[0] for p in vs)
        lo_v = min(p[1] for p in vs); hi_v = max(p[1] for p in vs)
        if only is not None:
            cand = [self.vidx(v, P) for P in only]; cand = [i for i in cand if i is not None]
        else:
            cand = list(range(len(vs)))
        key = {"below": lambda i: vs[i][1], "above": lambda i: -vs[i][1], "left": lambda i: vs[i][0], "right": lambda i: -vs[i][0]}[side]
        reps = {}
        for i in cand:
            c = round(vs[i][ax], 1)
            if c not in reps or key(i) < key(reps[c]): reps[c] = i
        coords = []
        for c in sorted(reps):
            if not coords or c - coords[-1] >= max(min_gap * IN, 0.5) or c == max(reps):
                if coords and c == max(reps) and c - coords[-1] < min_gap * IN: coords[-1] = c
                else: coords.append(c)
        ends = [min(range(len(vs)), key=lambda i: (vs[i][ax], key(i))), max(range(len(vs)), key=lambda i: (vs[i][ax], -key(i)))]
        if ax == 0:
            base = (lo_v * s - 9) if side == "below" else (hi_v * s + 9)
            sgn = -1 if side == "below" else 1
        else:
            base = (lo_u * s - 9) if side == "left" else (hi_u * s + 9)
            sgn = -1 if side == "left" else 1
        r = rows_out
        if len(coords) > 2:
            # label positions along the row, slid apart so they never overlap
            segs = [(c0, c1, frac(abs(c1 - c0) / IN)) for c0, c1 in zip(coords, coords[1:])]
            wid = [len(t) * DIM_FS * 0.55 + 1.5 for _, _, t in segs]
            pos = [(c0 + c1) / 2 * s for c0, c1, _ in segs]
            for _ in range(50):                     # relax: push neighbours apart symmetrically
                moved = False
                for k in range(len(pos) - 1):
                    need = (wid[k] + wid[k + 1]) / 2 - (pos[k + 1] - pos[k])
                    if need > 0.01:
                        pos[k] -= need / 2; pos[k + 1] += need / 2; moved = True
                if not moved: break
            for (c0, c1, _), p in zip(segs, pos):
                self.dim(v, reps[c0], reps[c1], kind, base + sgn * ROW * r, along=p)
            r += 1
        self.dim(v, ends[0], ends[1], kind, base + sgn * ROW * r)
        return r + 1

    def text(self, lines, left, top, size=NOTE_FS):
        a = self.d.addObject("TechDraw::DrawViewAnnotation", "Note"); self.page.addView(a)
        a.Text = lines; a.TextSize = size
        w = max(len(l) for l in lines) * size * 0.47; h = len(lines) * size * 2.1
        a.X = left + w / 2; a.Y = top - h / 2
        return a

    def table(self, key, rows, colw, left, top, size=2.3, rowh=3.6):
        """rows: list of lists of str (first = header); colw: column widths in mm. Returns (w, h) in mm."""
        lbl = f"Table {self.name.split()[0]} {key}"
        sh = [o for o in self.d.Objects if o.Label == lbl and o.TypeId == "Spreadsheet::Sheet"]
        sh = sh[0] if sh else self.d.addObject("Spreadsheet::Sheet", "Tbl")
        sh.Label = lbl; sh.clearAll()
        cols = "ABCDEFGHIJ"[:len(colw)]
        for r, row in enumerate(rows, 1):
            for c, val in zip(cols, row):
                sh.set(f"{c}{r}", "'" + str(val))
            sh.setRowHeight(str(r), int(round(rowh / 0.26458)))
        for c, w in zip(cols, colw):
            sh.setColumnWidth(c, int(round(w / 0.26458)))
        sh.setStyle(f"A1:{cols[-1]}1", "bold")
        self.d.recompute()
        sv = self.d.addObject("TechDraw::DrawViewSpreadsheet", "TblView"); self.page.addView(sv)
        sv.Source = sh; sv.CellStart = "A1"; sv.CellEnd = f"{cols[-1]}{len(rows)}"; sv.TextSize = size * 3.5   # TextSize renders much smaller than mm
        W, H = sum(colw), rowh * len(rows)
        sv.X = left + W / 2; sv.Y = top - H / 2
        return W, H

    def export(self):
        import FreeCADGui as Gui, TechDrawGui
        self.d.recompute()
        self.page.ViewObject.doubleClicked()        # the template is only drawn once the page is open
        gui_wait(25)
        os.makedirs(os.path.join(PDF_DIR, "pages"), exist_ok=True)
        path = os.path.join(PDF_DIR, "pages", self.name.replace(" ", "_") + ".pdf")
        TechDrawGui.exportPageAsPdf(self.page, path)
        return path


def pack(items, area=AREA, gap=10):
    """shelf packing; items: (key, w, h) in paper mm incl. margins -> {key: (cx, cy)}; avoids the title block"""
    x0, y0, x1, y1 = area
    out, x, top, rowh = {}, x0, y1, 0
    for key, w, h in items:
        if x + w > x1 or (top - h < TITLE[3] and x + w > TITLE[0]):
            x, top, rowh = x0, top - rowh - gap, 0
        out[key] = (x + w / 2, top - h / 2)
        x += w + gap; rowh = max(rowh, h)
    return out


# --------------------------------------------------------------------------------------------------- pages
def page_assembly(d):
    P = Page(d, "01 Assembly", "Assembly - all wooden parts")
    src = parts(d); s = 1 / 24
    views = {}
    for key, dr, xd, pos, cap in (("front", V(0, -1, 0), V(1, 0, 0), (100, 100), "Front"),
                                  ("top", V(0, 0, 1), V(1, 0, 0), (100, 200), "Top"),
                                  ("right", V(1, 0, 0), V(0, 1, 0), (225, 100), "Right"),
                                  ("iso", V(1, -1, 1).normalize(), V(1, 1, 0).normalize(), (335, 185), "Isometric")):
        views[key] = P.view(src, dr, xd, s, pos[0], pos[1], cap + " 1:24")
    bb = [bbin(o) for o in src]
    x0, x1, y0, y1, z0, z1 = (min(b[0] for b in bb), max(b[3] for b in bb), min(b[1] for b in bb), max(b[4] for b in bb),
                              min(b[2] for b in bb), max(b[5] for b in bb))
    f = views["front"]
    P.chain(f, "DistanceX", "above", only=[V(x0 * IN, y0 * IN, z1 * IN), V(x1 * IN, y0 * IN, z1 * IN)])
    P.chain(f, "DistanceY", "left", only=[V(x0 * IN, y0 * IN, z * IN) for z in (z0, 0.75, z1)])
    P.chain(views["top"], "DistanceY", "left", only=[V(x0 * IN, y * IN, z1 * IN) for y in (y0, y1)])
    P.chain(views["right"], "DistanceX", "above", only=[V(x1 * IN, y * IN, z1 * IN) for y in (y0, y1)])
    P.text(["Third-angle projection, scale 1:24.",
            "Level-1 top 27 3/4\", level-2 top 59\" above the floor.",
            "Hardware (hangers, bolts) is not drawn: see the",
            "hardware list in docs/design-notes.md."], 280, 100)
    return P


def plan_page(d, name, title, groups, ztop):
    P = Page(d, name, title)
    src = parts(d, lambda o: o.Level in groups and ztop - 3.6 <= bbin(o)[5] <= ztop + 0.01)
    s = 1 / 12
    w, h = extent(src, V(0, 0, 1), V(1, 0, 0))
    cx, cy = 48 + w * s / 2, 240 - 20 - h * s / 2
    v = P.view(src, V(0, 0, 1), V(1, 0, 0), s, cx, cy, f"{title} from above, 1:12")
    bb = {o.Name: bbin(o) for o in src}
    x0, y1, z = min(b[0] for b in bb.values()), max(b[4] for b in bb.values()), max(b[5] for b in bb.values()) * IN
    along_y = [o for o in src if bb[o.Name][4] - bb[o.Name][1] > bb[o.Name][3] - bb[o.Name][0]]
    along_x = [o for o in src if o not in along_y]
    tx = [V(bb[o.Name][0] * IN, bb[o.Name][4] * IN, z) for o in along_y] + [V(max(b[3] for b in bb.values()) * IN, y1 * IN, z)]
    ty = [V(bb[o.Name][0] * IN, bb[o.Name][4] * IN, z) for o in along_x] + [V(x0 * IN, min(b[1] for b in bb.values()) * IN, z)]
    P.chain(v, "DistanceX", "above", only=tx + [V(x0 * IN, y1 * IN, z)], min_gap=2.0)
    P.chain(v, "DistanceY", "left", only=ty + [V(x0 * IN, y1 * IN, z)], min_gap=2.0)
    rows = [["Member", "Stock", "Cut length", "x", "y"]]
    for o in sorted(src, key=lambda o: (-bb[o.Name][4], bb[o.Name][0])):
        b = bb[o.Name]
        rows.append([o.Label, o.Stock, frac(o.CutLength.Value / IN), frac(b[0] - x0), frac(y1 - b[4])])
    tw, th = P.table("members", rows, [50, 24, 18, 16, 16], 268, 252, size=2.5, rowh=4.0)
    P.text(["Dimensions locate each member's left / back face from the", "back-left corner of the framing (x right, y toward the front).",
            "The table gives the same, measured to each member's back-left corner."], 268, 252 - th - 4)
    return P


def page_legs(d):
    P = Page(d, "04 Legs", "Leg ladders and corner post")
    s = 1 / 12
    l1, l2, cp = (parts(d, lambda o, g=g: o.Level == g) for g in ("leg1", "leg2", "corner"))
    specs = [(l1, V(-1, 0, 0), V(0, -1, 0), 72, "Leg 1 (from the left end)"),
             (l2, V(0, -1, 0), V(1, 0, 0), 168, "Leg 2 (from the front)"),
             (cp, V(1, -1, 0).normalize(), V(1, 1, 0).normalize(), 245, "Corner post + trusses")]
    for grp, dr, xd, x, cap in specs:
        w, h = extent(grp, dr, xd)
        v = P.view(grp, dr, xd, s, x, 250 - 22 - h * s / 2, cap + ", 1:12")
        posts = [o for o in grp if "Post" in o.Label]
        pts = []
        for o in grp:
            b = o.Shape.BoundBox
            pts += [V(b.XMin, b.YMin, b.ZMin), V(b.XMin, b.YMin, b.ZMax), V(b.XMax, b.YMax, b.ZMin), V(b.XMax, b.YMax, b.ZMax)]
        P.chain(v, "DistanceY", "left", only=pts, min_gap=1.0)
        bx = [o.Shape.BoundBox for o in grp]
        ext_pts = [V(min(b.XMin for b in bx), min(b.YMin for b in bx), max(b.ZMax for b in bx)),
                   V(max(b.XMax for b in bx), max(b.YMax for b in bx), max(b.ZMax for b in bx))]
        P.chain(v, "DistanceX", "above", only=ext_pts)
    rows = [["Part", "Stock", "Cut length", "Bottom", "Top"]]
    for o in sorted(l1 + l2 + cp, key=lambda o: o.Label):
        b = bbin(o)
        rows.append([o.Label, o.Stock, frac(o.CutLength.Value / IN), frac(b[2] + 27), frac(b[5] + 27)])
    tw, th = P.table("legs", rows, [46, 24, 18, 16, 16], 282, 252, size=2.3, rowh=3.4)
    P.text(["Bottom / Top: heights above the floor."], 282, 252 - th - 4)
    return P


def profile_dir(o):
    b = o.Shape.BoundBox
    ext = [b.XLength, b.YLength, b.ZLength]
    thin = ext.index(min(ext))
    if thin == 0: return V(1, 0, 0), V(0, 1, 0)
    if thin == 1: return V(0, -1, 0), V(1, 0, 0)
    return (V(0, 0, 1), V(1, 0, 0)) if b.XLength >= b.YLength else (V(0, 0, 1), V(0, 1, 0))


def nrows(o, direction, xdir):
    yd = direction.cross(xdir)
    pts = [q.Point for q in o.Shape.Vertexes]
    nx = len({round(p.dot(xdir), 1) for p in pts}); ny = len({round(p.dot(yd), 1) for p in pts})
    return (2 if nx > 2 else 1), (2 if ny > 2 else 1)


def parts_sheet(P, objs, s, area, caption, keepout=TITLE):
    items = []
    for o in objs:
        dr, xd = profile_dir(o)
        w, h = extent([o], dr, xd)
        rx, ry = nrows(o, dr, xd)
        cap = caption(o)
        W = max(w * s + 10 + ROW * ry, len(cap) * CAP_FS * 0.6)
        H = h * s + 9 + ROW * rx + CAP_FS * 3.2
        items.append((o.Name, W, H, o, dr, xd, w, h, rx, ry, cap))
    global TITLE
    old, TITLE = TITLE, keepout
    pos = pack([(k, W, H) for k, W, H, *_ in items], area)
    TITLE = old
    for k, W, H, o, dr, xd, w, h, rx, ry, cap in items:
        cx, cy = pos[k]
        vx = cx + W / 2 - w * s / 2; vy = cy - H / 2 + CAP_FS * 3.2 + h * s / 2      # caption below, dims above / left
        v = P.view([o], dr, xd, s, vx, vy, cap)
        P.chain(v, "DistanceX", "above")
        P.chain(v, "DistanceY", "left")


def page_shaped(d):
    P = Page(d, "05 Shaped parts", "Shaped (non-rectangular) parts")
    sh = sorted(parts(d, lambda o: o.WoodKind in ("prism", "poly") and not o.Level.startswith("top")),
                key=lambda o: -max(o.Shape.BoundBox.XLength, o.Shape.BoundBox.YLength, o.Shape.BoundBox.ZLength))
    parts_sheet(P, sh, 1 / 12, AREA, lambda o: f"{o.Label} 1:12", keepout=(262, 0, 432, 100))
    P.text(["All from 2x4 stock (1 1/2\" thick), scale 1:12.", "Each view looks through the thickness.",
            "French-cleat mounts / cleats: the bevel is the", "sloped edge; check against the 3D model."], 268, 98)
    return P


def page_plywood(d):
    P = Page(d, "06 Plywood", "Plywood panels (tops 23/32\", desk 1/2\")")
    tops = sorted(parts(d, lambda o: o.Level.startswith("top")), key=lambda o: o.Label)
    parts_sheet(P, tops, 1 / 20, (22, 20, 250, 252), lambda o: f"{o.Label} 1:20")
    img = os.path.join(PROJ, "renders", "cut_sheets.png")
    if os.path.exists(img):
        im = d.addObject("TechDraw::DrawViewImage", "SheetLayout"); P.page.addView(im)
        im.ImageFile = img; im.Width = 130; im.Height = 140; im.X = 335; im.Y = 172
    P.text(["Face grain runs along each panel's long side.", "Sheet 1 = level 1 (1A, 1B, 1C), sheet 2 = level 2 (2A, 2B).",
            "Cutting diagram from docs/calc/cut_sheets.py, 1/8\" kerf."], 266, 96)
    return P


def page_cutlist(d):
    P = Page(d, "07 Cut list", "Cut list and board nesting")
    rows = {}
    for o in parts(d):
        rows.setdefault((o.Stock, round(o.CutLength.Value / IN * 16) / 16), []).append(o.Label)
    tbl = [["Stock", "Length", "Width", "Qty", "Parts"]]
    for (stock, L), names in sorted(rows.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        w = ""
        if stock.startswith("Plywood"):
            b = [x for x in parts(d) if x.Label == names[0]][0].Shape.BoundBox; w = frac(min(b.XLength, b.YLength) / IN)
        tbl.append([stock, frac(L), w, str(len(names)), ", ".join(sorted(names))])
    tw, th = P.table("cutlist", tbl, [38, 18, 14, 10, 160], 28, 252, size=2.6, rowh=4.2)
    cuts = sorted([L for (stock, L), n in rows.items() if stock.startswith("2x4") for _ in n], reverse=True)
    boards = []
    for c in cuts:
        for b in boards:
            if sum(b) + KERF * len(b) + c <= BOARD + 1e-9:
                b.append(c); break
        else:
            boards.append([c])
    nt = [["Board", "Cuts (8-ft 2x4, 1/8\" kerf)", "Offcut"]]
    for k, b in enumerate(boards, 1):
        nt.append([str(k), " + ".join(frac(c) for c in b), frac(BOARD - sum(b) - KERF * len(b))])
    P.table("nesting", nt, [14, 100, 18], 28, 252 - th - 10, size=2.6, rowh=4.2)
    p4 = [L for (stock, L), n in rows.items() if stock == "4x4" for _ in n]
    P.text([f"2x4: {len(boards)} eight-foot boards (first-fit decreasing; shaped parts at their overall length).",
            ("4x4: " + ", ".join(frac(c) for c in p4) + " from one 8-ft 4x4.") if p4 else "",
            "Plywood: one 4x8 sheet per level, see sheet 06.", "Buy one or two spare 2x4s for defects."], 175, 252 - th - 10)
    return P, len(boards)


def page_accdesk(d):
    P = Page(d, "08 Accessory desk", "Accessory desk mount (bolt-on, Leg 2)")
    src = parts(d, lambda o: o.Level in ("accdesk", "top3"))
    if not src: return P
    s = 1 / 8
    for dr, xd, x, cap in ((V(1, 0, 0), V(0, 1, 0), 95, "Side, from the right"), (V(0, -1, 0), V(1, 0, 0), 230, "Front")):
        w, h = extent(src, dr, xd)
        v = P.view(src, dr, xd, s, x, 250 - 22 - h * s / 2, cap + ", 1:8")
        pts = [V(b.XMin, b.YMin, z) for o in src for b in [o.Shape.BoundBox] for z in (b.ZMin, b.ZMax)] + \
              [V(b.XMax, b.YMax, z) for o in src for b in [o.Shape.BoundBox] for z in (b.ZMin, b.ZMax)]
        P.chain(v, "DistanceY", "left", only=pts, min_gap=0.5)
        P.chain(v, "DistanceX", "above", min_gap=0.5)
    rows = [["Part", "Stock", "Cut length", "Qty"]]
    seen = {}
    for o in sorted(src, key=lambda o: o.Label):
        key = (o.Label.replace("Outer ", "").replace("Inner ", ""), o.Stock, frac(o.CutLength.Value / IN))
        seen[key] = seen.get(key, 0) + 1
    for (n, st, L), q in seen.items(): rows.append([n, st, L, str(q)])
    tw, th = P.table("accdesk", rows, [50, 34, 20, 10], 290, 252, size=2.5, rowh=4.0)
    P.text(["Both brackets bolt to the Leg 2 posts' front faces with 2 x 3/8\"-16 x 5\" bolts each:",
            "heads inside the bench, tee-nuts in the uprights. Nothing is glued to the leg.",
            "Outer bolts at 30 1/2\" and 40\" above the floor; inner bolts at 4\" and 18\".",
            "Arms on the uprights: glued end half-lap. Braces butt-cut, screwed.",
            "1x2 apron glued and screwed under the front edge; arm ends screw into it.",
            "Top: 1/2\" ply, screwed down to both arms (ties the brackets sideways).",
            "Remove the desk before taking Leg 2 off. Checks: docs/calc/results_accessory_desk.md."], 290, 252 - th - 6)
    return P


def build():
    d = doc()
    out = {}
    builders = [("01", page_assembly),
                ("02", lambda d: plan_page(d, "02 Frame 1 plan", "Frame 1 (level 1)", ("frame1", "corner"), 0.0)),
                ("03", lambda d: plan_page(d, "03 Frame 2 plan", "Frame 2 (level 2)", ("frame2",), 31.25)),
                ("04", page_legs), ("05", page_shaped), ("06", page_plywood), ("07", page_cutlist),
                ("08", page_accdesk)]
    for key, fn in builders:
        try:
            r = fn(d)
            P = r[0] if isinstance(r, tuple) else r
            out[key] = P.export()
            if isinstance(r, tuple): out["boards"] = r[1]
        except Exception:
            import traceback
            out[key] = "ERROR " + traceback.format_exc()[-900:]
    d.save()
    import subprocess, glob
    pages = sorted(glob.glob(os.path.join(PDF_DIR, "pages", "*.pdf")))
    merged = os.path.join(PDF_DIR, "work-bench-drawings.pdf")
    subprocess.run(["pdfunite", *pages, merged], check=True)
    for f in glob.glob(os.path.join(PDF_DIR, "*.pdf")):
        if f != merged: os.remove(f)
    import shutil
    shutil.rmtree(os.path.join(PDF_DIR, "pages"), ignore_errors=True)
    out["merged"] = merged
    return out


result = build()
for k, v in result.items(): print(k, v)
