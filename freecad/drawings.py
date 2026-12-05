"""Drawings (runs inside FreeCAD): (re)build the TechDraw pages of Table.FCStd and export PDFs to docs/drawings/.

Pages (ANSI B, 17x11 in):
  01 Assembly           front / top / right / iso, overall sizes (with and without the accessory desk)
  02 Frame 1 plan       level-1 framing from above, member positions + member table
  03 Frame 2 plan       same for level 2
  04 Legs               each leg ladder: outside elevation + side view, heights above the floor, bolt holes
  05 Corner post        post + cleats + trusses: two elevations, top, iso, bolt holes
  06 Accessory desk     bolt-on desk mount on Leg 2
  07 Shaped parts       every angled part as a board: angles and long / short edge lengths only
  08 Plywood            the top panels (post hole as a symmetric offset) + the sheet cutting diagram
  09 Cut list           cut list by part letter and the 8-ft board nesting
  10 Bill of materials  lumber, bolts, hangers, screws, feet
Every wooden part has one letter (A, B, ... AA, AB ...) used on every sheet and in the cut list.
Dimension labels are fractional inches (nearest 1/16") written when the page is generated: re-run this script after
the model changes. The dimensions stay attached to the geometry, but their text does not update by itself.
Run:  exec(open("/home/elovold/repos/bench/freecad/drawings.py").read())
"""
import json, math, os, re, time
from fractions import Fraction
import FreeCAD as App

PROJ = "/home/elovold/repos/bench"
VARIANT = globals().get("VARIANT") or os.environ.get("BENCH_VARIANT", "")   # "" = base model, "planed" = freecad/variants.py
SUF = f"-{VARIANT}" if VARIANT else ""
SEC = "1 1/4 x 3 1/4, planed" if VARIANT == "planed" else "1 1/2 x 3 1/2"
TPL = "/usr/share/freecad/Mod/TechDraw/Templates/ASME/ANSIB_Landscape.svg"
PDF_DIR = os.path.join(PROJ, "docs", "drawings")
IN = 25.4
V = App.Vector
KERF = 0.125
BOARD = 96.0
FLOOR = -27.0                        # model z of the floor (inches)
PAGE_W, PAGE_H = 431.8, 279.4
AREA = (22, 20, 412, 252)            # usable x0, y0, x1, y1 (mm, y up)
TITLE = (262, 0, 432, 72)            # title block keep-out
ROW = 7.0                            # spacing between dimension rows, mm
DIM_FS = 2.8                         # dimension text height, mm
CAP_FS = 3.5                         # view caption height, mm
NOTE_FS = 2.6                        # note text height, mm
ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ"   # no I / O (read as 1 / 0)
LET = {}                             # object Name -> part letter, set by build()
ORDER = ["frame1", "frame2", "leg1", "leg2", "accdesk", "corner", "top1", "top2", "top3"]


def doc():
    return [d for d in App.listDocuments().values() if d.FileName.endswith(f"Table{SUF}.FCStd")][0]


def frac(x):
    neg = x < 0; x = abs(x)
    n = round(x * 16) / 16
    w = int(n); f = Fraction(n - w).limit_denominator(16)
    s = f'{w}"' if f == 0 else (f'{w} {f.numerator}/{f.denominator}"' if w else f'{f.numerator}/{f.denominator}"')
    return "-" + s if neg else s


def deg(a):
    r = round(a * 2) / 2
    return f"{int(r)}°" if r == int(r) else f"{r}°"


def code(i):
    n = len(ALPHA)
    return ALPHA[i] if i < n else ALPHA[i // n - 1] + ALPHA[i % n]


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


def view_edges(view):
    """straight visible edges of a view: [(index, (x0, y0), (x1, y1))], unscaled view coordinates"""
    out, i = [], 0
    while True:
        try:
            e = view.getEdgeByIndex(i)
        except Exception:
            break
        if len(e.Vertexes) == 2 and type(e.Curve).__name__ in ("Line", "LineSegment"):
            a, b = e.Vertexes[0].Point, e.Vertexes[1].Point
            out.append((i, (a.x, a.y), (b.x, b.y)))
        i += 1
    return out


def n_edges(view):
    i = 0
    while True:
        try: view.getEdgeByIndex(i); i += 1
        except Exception: return i


def parts(d, pred=lambda o: True):
    return [o for o in d.Objects if getattr(o, "WoodPart", False) and pred(o)]


def hardware(d, prefix=""):
    return [o for o in d.Objects if o.TypeId == "Mesh::Feature" and o.Label.startswith(prefix)
            and any(g.Label == "Hardware" for g in o.InList)]


def bbin(o):
    b = o.Shape.BoundBox
    return [b.XMin / IN, b.YMin / IN, b.ZMin / IN, b.XMax / IN, b.YMax / IN, b.ZMax / IN]


def aff(z):
    """model z (inches) -> height above the floor"""
    return z - FLOOR


def extent(sources, direction, xdir):
    """paper-independent size (mm) of the sources seen along direction: (width, height)"""
    yd = direction.cross(xdir)
    pts = [q.Point for s in sources for q in s.Shape.Vertexes]
    us = [p.dot(xdir) for p in pts]; vs = [p.dot(yd) for p in pts]
    return max(us) - min(us), max(vs) - min(vs)


def unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-9 else (0.0, 0.0)


class Page:
    def __init__(self, d, name, title):
        for o in [o for o in d.Objects if o.TypeId == "TechDraw::DrawPage" and (o.Label == name or o.Label[:3] == name[:3])]:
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
        et.update(DrawingTitle1="Work bench" + (f" ({VARIANT} variant)" if VARIANT else ""), DrawingTitle2=title, drawing_number=name.split()[0],
                  scale="as noted", Sheet=name.split()[0], DrawnBy="FreeCAD script")
        t.EditableTexts = et

    # -------------------------------------------------------------- views and dimensions
    def view(self, sources, direction, xdir, scale, x, y, caption, cap=True, cap_drop=0.0):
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
        if vs and cap:                           # caption: our own annotation, centred under the geometry
            lo = min(w for _, w in vs) * scale
            c = self.d.addObject("TechDraw::DrawViewAnnotation", "Caption"); self.page.addView(c)
            c.Text = [caption]; c.TextSize = CAP_FS
            c.X = x + (min(u for u, _ in vs) + max(u for u, _ in vs)) / 2 * scale; c.Y = y + lo - CAP_FS * 2.2 - cap_drop
        return v

    def box(self, v):
        vs = self.meta[v.Name][1]
        return min(p[0] for p in vs), max(p[0] for p in vs), min(p[1] for p in vs), max(p[1] for p in vs)

    def proj(self, v, P):
        """world point (mm) -> unscaled view coordinates"""
        (xd, yd, du, dv), _, _ = self.meta[v.Name]
        return P.dot(xd) + du, P.dot(yd) + dv

    def vidx(self, v, P):
        vs = self.meta[v.Name][1]
        u, w = self.proj(v, P)
        best = min(range(len(vs)), key=lambda i: (vs[i][0] - u) ** 2 + (vs[i][1] - w) ** 2)
        return best if math.hypot(vs[best][0] - u, vs[best][1] - w) < 0.5 else None

    def _dimobj(self, kind, refs, text):
        dm = self.d.addObject("TechDraw::DrawViewDimension", "Dim")
        dm.Type = kind; dm.References2D = refs
        dm.Arbitrary = True; dm.FormatSpec = text
        self.page.addView(dm)
        if App.GuiUp:
            dm.ViewObject.Fontsize = DIM_FS; dm.ViewObject.Arrowsize = 2.0; dm.ViewObject.LineWidth = 0.25
        return dm

    def dim(self, v, ia, ib, kind, pos, along=None):
        """pos: paper offset of the dimension line from the view centre (y for DistanceX, x for DistanceY);
        along: paper position of the text along the line (default: centred between the two points)."""
        if ia is None or ib is None or ia == ib: return None
        vs = self.meta[v.Name][1]; a, b = vs[ia], vs[ib]
        ax = 0 if kind == "DistanceX" else 1
        dist = abs(b[ax] - a[ax])
        if dist < 0.5: return None
        dm = self._dimobj(kind, [(v, f"Vertex{ia}"), (v, f"Vertex{ib}")], frac(dist / IN))
        s = v.Scale
        mid = (a[ax] + b[ax]) / 2 * s if along is None else along
        if ax == 0: dm.X, dm.Y = mid, pos
        else: dm.X, dm.Y = pos, mid
        return dm

    def wdim(self, v, P1, P2, kind, pos):
        """dimension between two world points that are vertices of the view; pos as in dim()"""
        return self.dim(v, self.vidx(v, P1), self.vidx(v, P2), kind, pos)

    def edge_dim(self, v, e, off=7.0, text=None):
        """true length of a straight view edge, its line `off` mm outside the view centre"""
        i, a, b = e
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = unit(-(b[1] - a[1]), b[0] - a[0])
        if nx * mx + ny * my < 0: nx, ny = -nx, -ny
        dm = self._dimobj("Distance", [(v, f"Edge{i}")], text or frac(L / IN))
        s = v.Scale
        dm.X, dm.Y = mx * s + nx * off, my * s + ny * off
        return dm

    def angle_dim(self, v, e1, e2, value, r=11.0):
        """angle between two view edges (they need not touch); label `r` mm from the apex, between the edges"""
        (i, a, b), (j, c, dd) = e1, e2
        d1 = (b[0] - a[0], b[1] - a[1]); d2 = (dd[0] - c[0], dd[1] - c[1])
        den = d1[0] * d2[1] - d1[1] * d2[0]
        if abs(den) < 1e-9: return None
        t = ((c[0] - a[0]) * d2[1] - (c[1] - a[1]) * d2[0]) / den
        ap = (a[0] + t * d1[0], a[1] + t * d1[1])
        def away(p, q):                     # unit vector from the apex toward the far end of segment pq
            far = p if math.hypot(p[0] - ap[0], p[1] - ap[1]) > math.hypot(q[0] - ap[0], q[1] - ap[1]) else q
            return unit(far[0] - ap[0], far[1] - ap[1])
        u1, u2 = away(a, b), away(c, dd)
        bx, by = unit(u1[0] + u2[0], u1[1] + u2[1])
        dm = self._dimobj("Angle", [(v, f"Edge{i}"), (v, f"Edge{j}")], deg(value))
        s = v.Scale
        dm.X, dm.Y = ap[0] * s + bx * r, ap[1] * s + by * r
        return dm

    def chain(self, v, kind, side, rows_out=0, only=None, min_gap=0.0, overall=True):
        """One row of consecutive dims through every distinct coordinate of the view's vertices (or of `only`
        world points), plus an overall dim one row further out. side: 'below'/'above' (X) or 'left'/'right' (Y).
        Coordinates closer than min_gap (inches) to the previous one are skipped. Labels that would collide are
        slid along the row. Returns the number of rows used."""
        (xd, yd, du, dv), vs, src = self.meta[v.Name]
        ax = 0 if kind == "DistanceX" else 1
        s = v.Scale
        lo_u, hi_u, lo_v, hi_v = self.box(v)
        if only is not None:
            cand = [self.vidx(v, P) for P in only]; cand = [i for i in cand if i is not None]
        else:
            cand = list(range(len(vs)))
        if not cand: return 0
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
        if ax == 0:
            base = (lo_v * s - 9) if side == "below" else (hi_v * s + 9)
            sgn = -1 if side == "below" else 1
        else:
            base = (lo_u * s - 9) if side == "left" else (hi_u * s + 9)
            sgn = -1 if side == "left" else 1
        r = rows_out
        if len(coords) > 2 or not overall:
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
        if overall and len(coords) >= 2:
            self.dim(v, reps[coords[0]], reps[coords[-1]], kind, base + sgn * ROW * r)
            r += 1
        return r

    # -------------------------------------------------------------- part letters
    def balloons(self, v, objs, side="right", gap=14.0, pitch=7.5):
        """one circled letter per part, stacked in a column beside the view, each with a leader to the part"""
        lo_u, hi_u, lo_w, hi_w = self.box(v)
        s = v.Scale
        items = []
        for o in objs:
            if o.Name not in LET: continue
            c = o.Shape.BoundBox.Center
            items.append((o, *self.proj(v, c)))
        if not items: return
        groups = {"left": [], "right": []}
        for it in items:
            sd = side if side in groups else ("left" if it[1] < (lo_u + hi_u) / 2 else "right")
            groups[sd].append(it)
        for sd, grp in groups.items():
            if not grp: continue
            grp.sort(key=lambda t: -t[2])
            x = (lo_u - gap / s) if sd == "left" else (hi_u + gap / s)
            ys = [t[2] * s for t in grp]                       # paper units, top to bottom
            for k in range(1, len(ys)):
                ys[k] = min(ys[k], ys[k - 1] - pitch)
            shift = (sum(t[2] * s for t in grp) - sum(ys)) / len(ys)
            ys = [y + shift for y in ys]
            for (o, u, w), y in zip(grp, ys):
                b = self.d.addObject("TechDraw::DrawViewBalloon", "Balloon"); self.page.addView(b)
                b.SourceView = v; b.Text = LET[o.Name]; b.BubbleShape = "Circular"
                b.OriginX, b.OriginY = u, w
                b.X, b.Y = x, y / s
                if App.GuiUp:
                    try: b.ViewObject.Fontsize = 3.0
                    except Exception: pass

    def tags(self, v, objs, size=2.4):
        """the part letter written on the part itself (plan views, where leaders would cross everything)"""
        s = v.Scale
        for o in objs:
            if o.Name not in LET: continue
            u, w = self.proj(v, o.Shape.BoundBox.Center)
            a = self.d.addObject("TechDraw::DrawViewAnnotation", "Tag"); self.page.addView(a)
            a.Text = [LET[o.Name]]; a.TextSize = size
            a.X, a.Y = v.X.Value + u * s, v.Y.Value + w * s

    def text(self, lines, left, top, size=NOTE_FS):
        lines = [l for l in lines if l is not None]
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
        from PySide import QtWidgets               # close this page's tabs from earlier runs, or they pile up
        mdi = Gui.getMainWindow().findChild(QtWidgets.QMdiArea)
        for w in mdi.subWindowList():
            if w.windowTitle().replace("[*]", "") == self.page.Label: w.close()
        self.page.ViewObject.doubleClicked()        # the template is only drawn once the page is open
        gui_wait(25)
        os.makedirs(os.path.join(PDF_DIR, "pages"), exist_ok=True)
        path = os.path.join(PDF_DIR, "pages", self.name.replace(" ", "_") + ".pdf")
        TechDrawGui.exportPageAsPdf(self.page, path)
        return path


def pack(items, area=AREA, gap=10, keepout=None):
    """shelf packing; items: (key, w, h) in paper mm incl. margins -> {key: (cx, cy)}; avoids the keep-out box"""
    ko = keepout or TITLE
    x0, y0, x1, y1 = area
    out, x, top, rowh = {}, x0, y1, 0
    for key, w, h in items:
        if x + w > x1 or (top - h < ko[3] and x + w > ko[0]):
            x, top, rowh = x0, top - rowh - gap, 0
        out[key] = (x + w / 2, top - h / 2)
        x += w + gap; rowh = max(rowh, h)
    return out


# --------------------------------------------------------------------------------------------- bolt holes
def bolt_info(b):
    """(centre, axis index, length in) of a bolt mesh"""
    bb = b.Mesh.BoundBox
    ext = [bb.XLength, bb.YLength, bb.ZLength]
    return bb.Center, ext.index(max(ext)), math.floor(max(ext) / IN * 2 + 1e-6) / 2     # nominal: the mesh includes the head


FACE = {(0, 1): "right face", (0, -1): "left face", (1, 1): "back face", (1, -1): "front face"}
EDGE = {0: "left", 1: "front"}


def holes(d, wood, ref_edge=None):
    """rows for every bolt that passes through one of `wood`: (bolt label, part, height above floor, position).
    position: distance from the part's left / front end (or from ref_edge(part) -> (axis, coord, name))."""
    rows = []
    for b in hardware(d, "Bolt"):
        c, ax, L = bolt_info(b)
        bb_ = b.Mesh.BoundBox
        for o in wood:
            ob = o.Shape.BoundBox
            if not (bb_.XMin < ob.XMax - 0.1 and bb_.XMax > ob.XMin + 0.1 and bb_.YMin < ob.YMax - 0.1 and bb_.YMax > ob.YMin + 0.1
                    and ob.ZMin < c.z < ob.ZMax):          # the bolt passes through this part
                continue
            if ax == 2: continue
            other = 1 - ax                              # the horizontal axis along the face
            if ref_edge:
                oax, coord, nm = ref_edge(o)
                pos = f"{frac(abs((c.y if oax == 1 else c.x) - coord) / IN)} from {nm}"
            else:
                lo = ob.YMin if other == 1 else ob.XMin
                vert = ob.ZLength > max(ob.XLength, ob.YLength)
                pos = f"{frac(((c.y if other == 1 else c.x) - lo) / IN)} from the {EDGE[other]} {'face' if vert else 'end'}"
            rows.append([re.sub(r"\.?\d+$", "", b.Label).replace("Bolt ", ""), LET.get(o.Name, "") + " " + o.Label,
                         frac(aff(c.z / IN)), pos, f"{frac(L)}"])
    rows.sort(key=lambda r: (r[1], r[2], r[3]))
    return rows


def cosmetic_holes(P, v, d, wood):
    """mark bolt centres that pass through `wood` with cosmetic vertices in view v"""
    for b in hardware(d, "Bolt"):
        c, ax, L = bolt_info(b)
        if any(o.Shape.BoundBox.isInside(c) for o in wood):
            try: v.makeCosmeticVertex3d(c)
            except Exception: pass


# --------------------------------------------------------------------------------------------------- pages
def page_assembly(d):
    P = Page(d, "01 Assembly", "Assembly - all wooden parts")
    src = parts(d); s = 1 / 24
    bench = [o for o in src if o.Level not in ("accdesk", "top3")]
    views = {}
    for key, dr, xd, pos, cap in (("front", V(0, -1, 0), V(1, 0, 0), (100, 100), "Front"),
                                  ("top", V(0, 0, 1), V(1, 0, 0), (100, 205), "Top"),
                                  ("right", V(1, 0, 0), V(0, 1, 0), (230, 100), "Right"),
                                  ("iso", V(1, -1, 1).normalize(), V(1, 1, 0).normalize(), (345, 185), "Isometric")):
        views[key] = P.view(src, dr, xd, s, pos[0], pos[1], cap + " 1:24")
    def ext(objs):
        bb = [bbin(o) for o in objs]
        return (min(b[0] for b in bb), max(b[3] for b in bb), min(b[1] for b in bb), max(b[4] for b in bb),
                min(b[2] for b in bb), max(b[5] for b in bb))
    x0, x1, y0, y1, z0, z1 = ext(src)
    bx0, bx1, by0, by1, bz0, bz1 = ext(bench)
    f = views["front"]
    P.chain(f, "DistanceX", "above", only=[V(x0 * IN, y0 * IN, z1 * IN), V(x1 * IN, y0 * IN, z1 * IN)])
    t1 = max(o.Shape.BoundBox.ZMax for o in src if o.Level == "top1") / IN
    t2 = max(o.Shape.BoundBox.ZMax for o in src if o.Level == "top2") / IN
    P.chain(f, "DistanceY", "left", only=[V(x0 * IN, y0 * IN, z * IN) for z in (z0, t1, z1)])
    # depth: with the accessory desk (outer row) and the bench alone (inner row)
    def corner_pts(objs, ys):
        out = []
        for o in objs:
            b = bbin(o)
            for y in (b[1], b[4]):
                if any(abs(y - t) < 1e-3 for t in ys): out.append(V(b[0] * IN, y * IN, b[5] * IN))
        return out
    t = views["top"]
    P.chain(t, "DistanceY", "left", only=corner_pts(bench, (by0, by1)), rows_out=0)
    P.chain(t, "DistanceY", "left", only=corner_pts(src, (y0, y1)), rows_out=1)
    r = views["right"]
    P.chain(r, "DistanceX", "above", only=corner_pts(bench, (by0, by1)), rows_out=0)
    P.chain(r, "DistanceX", "above", only=corner_pts(src, (y0, y1)), rows_out=1)
    P.text(["Third-angle projection, scale 1:24.",
            f"Footprint without the accessory desk: {frac(bx1 - bx0)} x {frac(by1 - by0)};",
            f"with it: {frac(x1 - x0)} x {frac(y1 - y0)} (the desk sticks out {frac(by0 - y0)} at the front).",
            f"Level-1 top {frac(aff(t1))}, level-2 top {frac(aff(t2))} above the floor (23/32\" plywood).",
            "Heights assume the leveling feet screwed fully in.",
            "Part letters: sheets 02-08 and the cut list (sheet 09).",
            "Hardware: sheet 10."], 280, 114)
    return P


def plan_page(d, name, title, groups, ztop, extra=None):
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
    rx = max(bb.values(), key=lambda b: b[3]); fy = min(bb.values(), key=lambda b: b[1])
    tx = [V(bb[o.Name][0] * IN, bb[o.Name][4] * IN, z) for o in along_y] + [V(rx[3] * IN, rx[4] * IN, z)]
    ty = [V(bb[o.Name][0] * IN, bb[o.Name][4] * IN, z) for o in along_x] + [V(fy[0] * IN, fy[1] * IN, z)]
    P.chain(v, "DistanceX", "above", only=tx + [V(x0 * IN, y1 * IN, z)], min_gap=2.0)
    P.chain(v, "DistanceY", "left", only=ty + [V(x0 * IN, y1 * IN, z)], min_gap=2.0)
    if extra: extra(P, v, {o.Label: o for o in src}, z)
    P.tags(v, src)
    rows = [["", "Member", "Stock", "Cut length", "x", "y", "Bottom", "Top"]]
    for o in sorted(src, key=lambda o: LET.get(o.Name, "")):
        b = bb[o.Name]
        rows.append([LET.get(o.Name, ""), o.Label, o.Stock, frac(o.CutLength.Value / IN), frac(b[0] - x0), frac(y1 - b[4]),
                     frac(aff(b[2])), frac(aff(b[5]))])
    tw, th = P.table("members", rows, [7, 40, 22, 15, 12, 12, 13, 13], 266, 252, size=2.4, rowh=4.0)
    P.text(["Letters on the members match the table and the cut list (sheet 09).",
            "Dimensions locate each member's left / back face from the",
            "back-left corner of the framing (x right, y toward the front).",
            "The table gives the same, measured to each member's back-left corner;",
            "Bottom / Top are heights above the floor (with the feet screwed fully in).",
            "Leg ladders (sheet 04) bolt to the outside faces of the leg mounts; the",
            "corner post assembly (sheet 05) sits under the back-right corner."], 266, 252 - th - 4)
    return P


def frame1_extra(P, v, by, z):
    """Wing B Brace: its distance from the Outer Rail Y's inner face, dimensioned across the bay"""
    br, rail = by.get("Frame 1 Wing B Brace"), by.get("Frame 1 Outer Rail Y")
    if not (br and rail): return
    b, r = br.Shape.BoundBox, rail.Shape.BoundBox
    pa, pb = V(b.XMax, b.YMax, z), V(r.XMin, b.YMax, z)
    _, w = P.proj(v, V(b.XMax, b.Center.y, z))
    P.wdim(v, pa, pb, "DistanceX", w * v.Scale)


def ladder_page_view(P, d, grp, dr, xd, x, top, cap, s, side_dir, side_xd, sx):
    """outside elevation of one leg ladder + its side view (shows the cleats on the inner face)"""
    w, h = extent(grp, dr, xd)
    v = P.view(grp, dr, xd, s, x, top - h * s / 2, cap + " - outside elevation, 1:16", cap_drop=2 * ROW + 4)
    boxes = [o for o in grp if o.WoodKind == "box"]
    pts = []
    for o in boxes:
        b = o.Shape.BoundBox
        pts += [V(b.XMin, b.YMin, b.ZMin), V(b.XMin, b.YMin, b.ZMax), V(b.XMax, b.YMax, b.ZMin), V(b.XMax, b.YMax, b.ZMax)]
    P.chain(v, "DistanceY", "left", only=pts, min_gap=1.0)
    posts = [o for o in grp if "Post" in o.Label]
    pp = []
    for o in posts:
        b = o.Shape.BoundBox
        pp += [V(b.XMin, b.YMin, b.ZMin), V(b.XMax, b.YMax, b.ZMin)]
    P.chain(v, "DistanceX", "below", only=pp)
    # shelf brace: where its bottom meets the tall post, and the shelf stretcher's free end
    br = [o for o in grp if "Shelf Brace" in o.Label]
    st = [o for o in grp if "Shelf Stretcher" in o.Label]
    tall = max(posts, key=lambda o: o.Shape.BoundBox.ZLength)
    if br and st:
        bb, sb, tb = br[0].Shape.BoundBox, st[0].Shape.BoundBox, tall.Shape.BoundBox
        fl = [V(tb.XMin, tb.YMin, tb.ZMin), V(tb.XMax, tb.YMax, tb.ZMin)]
        bpts = [q.Point for q in br[0].Shape.Vertexes if abs(q.Point.z - bb.ZMin) < 0.5]
        P.chain(v, "DistanceY", "right", only=fl + bpts + [q.Point for q in st[0].Shape.Vertexes if abs(q.Point.z - sb.ZMin) < 0.5])
        P.chain(v, "DistanceX", "above", only=[q.Point for q in st[0].Shape.Vertexes if abs(q.Point.z - sb.ZMax) < 0.5])
    P.balloons(v, grp, side="right", gap=34)
    # side view: cleats
    w2, h2 = extent(grp, side_dir, side_xd)
    v2 = P.view(grp, side_dir, side_xd, s, sx, top - h2 * s / 2, cap + " - side, 1:16", cap_drop=2 * ROW + 4)
    cl = [o for o in grp if "Cleat" in o.Label]
    cpts = [V(tall.Shape.BoundBox.XMin, tall.Shape.BoundBox.YMin, tall.Shape.BoundBox.ZMin)]
    for o in cl:                             # bottom and top (high, inner edge of the bevel) of each cleat
        cb = o.Shape.BoundBox
        cpts += [q.Point for q in o.Shape.Vertexes if abs(q.Point.z - cb.ZMin) < 0.01 or abs(q.Point.z - cb.ZMax) < 0.01]
    P.chain(v2, "DistanceY", "right", only=cpts, min_gap=1.0)
    P.balloons(v2, cl, side="right", gap=34)
    return v, v2


def page_legs(d):
    P = Page(d, "04 Legs", "Leg ladders")
    s = 1 / 16
    l1, l2 = (parts(d, lambda o, g=g: o.Level == g) for g in ("leg1", "leg2"))
    ladder_page_view(P, d, l1, V(-1, 0, 0), V(0, -1, 0), 72, 246, "Leg 1", s, V(0, -1, 0), V(1, 0, 0), 166)
    ladder_page_view(P, d, l2, V(0, -1, 0), V(1, 0, 0), 266, 246, "Leg 2", s, V(1, 0, 0), V(0, 1, 0), 354)
    rows = [["", "Part", "Stock", "Cut length", "Bottom", "Top"]]
    for o in sorted(l1 + l2, key=lambda o: LET.get(o.Name, "")):
        b = bbin(o)
        rows.append([LET.get(o.Name, ""), o.Label, o.Stock, frac(o.CutLength.Value / IN), frac(aff(b[2])), frac(aff(b[5]))])
    tw, th = P.table("legs", rows, [7, 34, 23, 15, 13, 13], 24, 124, size=2.2, rowh=3.4)
    def tall_edge(o):
        posts = [p for p in (l1 if o in l1 else l2) if "Post" in p.Label]
        t = max(posts, key=lambda p: p.Shape.BoundBox.ZLength).Shape.BoundBox
        lad = (l1 if o in l1 else l2)
        lb = [p.Shape.BoundBox for p in lad]
        if t.XLength > t.YLength:                     # ladder in the xz plane (Leg 2): tall post at one x end
            far = max(b.XMax for b in lb) if t.XMax >= max(b.XMax for b in lb) - 0.1 else min(b.XMin for b in lb)
            return 0, far, "tall post outside edge"
        far = max(b.YMax for b in lb) if t.YMax >= max(b.YMax for b in lb) - 0.1 else min(b.YMin for b in lb)
        return 1, far, "tall post outside edge"
    hr = [["Bolt", "Through", "Height", "Position", "Length"]] + holes(d, l1 + l2, ref_edge=tall_edge)
    hw_, hh = P.table("holes", hr, [24, 34, 11, 42, 10], 134, 124, size=2.1, rowh=3.3)
    P.text(["Heights above the floor. 3/8\" bolt holes: table above (desk bolts drill when fitting the desk).",
            "1. Lay the two posts flat, outside face down, tall post where it is drawn",
            "    (Leg 1: on the left, Leg 2: on the right, each seen from outside).",
            "2. Glue + screw the upper and lower stretchers between the posts at the heights",
            "    shown (pocket screws, 2 per end); check the ladder is square (equal diagonals).",
            "3. Shelf stretcher: against the tall post's inner edge, flush with its top (2 pocket screws).",
            "4. Shelf brace: 45 deg both ends, under the shelf stretcher's free end, down to the tall post.",
            "5. Cleats (sheet 07): glue + 4 screws each to the inner face, bevel up and sloping",
            "    toward the ladder. Side-view heights go to the cleat's high (inner) edge."], 268, 124, size=2.2)
    return P


def page_accdesk(d):
    P = Page(d, "06 Accessory desk", "Accessory desk mount (bolt-on, Leg 2)")
    src = parts(d, lambda o: o.Level in ("accdesk", "top3"))
    if not src: return P
    s = 1 / 8
    for dr, xd, x, cap, bside in ((V(1, 0, 0), V(0, 1, 0), 95, "Side, from the right", "left"),
                                  (V(0, -1, 0), V(1, 0, 0), 222, "Front", "right")):
        w, h = extent(src, dr, xd)
        v = P.view(src, dr, xd, s, x, 250 - 22 - h * s / 2, cap + ", 1:8")
        pts = [V(b.XMin, b.YMin, z) for o in src for b in [o.Shape.BoundBox] for z in (b.ZMin, b.ZMax)] + \
              [V(b.XMax, b.YMax, z) for o in src for b in [o.Shape.BoundBox] for z in (b.ZMin, b.ZMax)]
        P.chain(v, "DistanceY", "left", only=pts, min_gap=0.5)
        P.chain(v, "DistanceX", "above", min_gap=0.5)
        if dr.x: P.balloons(v, src, side="right", gap=20)
    # Bottom / Top above the floor: the views' height chain starts at the lowest part (the inner upright), which
    # stands 1 1/2" off the floor, so the chain alone can't place the mount.
    rows = [["", "Part", "Stock", "Cut length", "Bottom", "Top"]]
    for o in sorted(src, key=lambda o: LET.get(o.Name, "")):
        b = o.Shape.BoundBox
        rows.append([LET.get(o.Name, ""), o.Label, o.Stock, frac(o.CutLength.Value / IN), frac(aff(b.ZMin / IN)), frac(aff(b.ZMax / IN))])
    tw, th = P.table("accdesk", rows, [7, 38, 28, 15, 14, 14], 296, 252, size=2.4, rowh=3.9)
    posts = parts(d, lambda o: o.Level == "leg2" and "Post" in o.Label)
    place = []
    for o in src:
        if "Upright" not in o.Label: continue
        ob = o.Shape.BoundBox
        pst = min(posts, key=lambda p_: abs(p_.Shape.BoundBox.Center.x - ob.Center.x))
        pb = pst.Shape.BoundBox
        place.append(f"{LET.get(o.Name, '')} {o.Label.replace('Acc Mount ', '')}: {frac((ob.XMin - pb.XMin) / IN)} in from "
                     f"{pst.Label}'s left face")
    desk = [o for o in src if o.Level == "top3"]
    P.text(["Bottom / Top are heights above the floor. The views' height chain starts at",
            "the inner upright's bottom, 1 1/2\" above the floor.",
            "Both brackets bolt to the Leg 2 posts' front faces with 2 x 3/8\"-16 x 5\" bolts each:",
            "heads inside the bench, tee-nuts in the uprights. Nothing is glued to the leg.",
            "Outer bolts at 30 1/2\" and 40\" above the floor; inner bolts at 4\" and 18\" (sheet 04).",
            "Arms sit on top of the uprights' square-cut ends: glue + 2 x #10 x 3\" screws down",
            "through the arm into each upright.",
            "Braces: 45 deg both ends (sheet 07), glue + 2 screws per end.",
            "1x2 apron glued and screwed under the front edge; arm ends screw into it.",
            "Top: 1/2\" ply, screwed down to both arms (ties the brackets sideways).",
            "Remove the desk before taking Leg 2 off. Checks: docs/calc/results_accessory_desk.md.",
            "Uprights on the posts' front faces: " + "; ".join(sorted(place)) + ".",
            "The desk top is flush with the apron front and stops 1/16\" short of the posts."], 296, 252 - th - 6)
    return P


def page_corner(d):
    P = Page(d, "05 Corner post", "Corner post assembly")
    src = parts(d, lambda o: o.Level == "corner")
    if not src: return P
    s = 1 / 12
    post = [o for o in src if "Post" in o.Label][0]
    pb = post.Shape.BoundBox
    floor_pts = [V(pb.XMin, pb.YMin, pb.ZMin), V(pb.XMax, pb.YMax, pb.ZMin), V(pb.XMin, pb.YMax, pb.ZMin), V(pb.XMax, pb.YMin, pb.ZMin)]
    specs = [(V(0, -1, 0), V(1, 0, 0), 70, "From the front (truss X)", lambda o: "Y " not in o.Label and "Outer" not in o.Label),
             (V(-1, 0, 0), V(0, -1, 0), 175, "From inside the bench, looking right (truss Y)", lambda o: "X " not in o.Label and "Back" not in o.Label)]
    for dr, xd, x, cap, sel in specs:
        w, h = extent(src, dr, xd)
        v = P.view(src, dr, xd, s, x, 240 - h * s / 2, cap + ", 1:12", cap_drop=ROW + 4)
        pts = list(floor_pts)
        for o in src:
            pts += [q.Point for q in o.Shape.Vertexes]
        P.chain(v, "DistanceY", "left", only=pts, min_gap=1.0)
        hz = [o for o in src if "Horizontal" in o.Label and sel(o)]
        hpts = [V(pb.XMin, pb.YMin, pb.ZMax), V(pb.XMax, pb.YMax, pb.ZMax), V(pb.XMin, pb.YMax, pb.ZMax), V(pb.XMax, pb.YMin, pb.ZMax)]
        for o in hz:
            hpts += [q.Point for q in o.Shape.Vertexes]
        P.chain(v, "DistanceX", "above", only=hpts, overall=False)
        cl = [o for o in src if "Cleat" in o.Label and sel(o)]
        cpts = []
        for o in cl:
            cpts += [q.Point for q in o.Shape.Vertexes]
        P.chain(v, "DistanceX", "below", only=cpts + [V(pb.XMin, pb.YMin, pb.ZMin), V(pb.XMax, pb.YMax, pb.ZMin)], overall=False)
        P.balloons(v, [o for o in src if sel(o)], side="right", gap=12)
    # top view + iso
    w, h = extent(src, V(0, 0, 1), V(1, 0, 0))
    vt = P.view(src, V(0, 0, 1), V(1, 0, 0), s, 255, 235 - h * s / 2, "From above, 1:12")
    P.chain(vt, "DistanceX", "above", only=[V(pb.XMin, pb.YMax, pb.ZMax), V(pb.XMax, pb.YMax, pb.ZMax)] +
            [V(o.Shape.BoundBox.XMin, o.Shape.BoundBox.YMax, 0) for o in src if "X " in o.Label or "Back" in o.Label], overall=True)
    P.chain(vt, "DistanceY", "right", only=[V(pb.XMax, pb.YMin, pb.ZMax), V(pb.XMax, pb.YMax, pb.ZMax)] +
            [V(o.Shape.BoundBox.XMax, o.Shape.BoundBox.YMin, 0) for o in src if "Y " in o.Label or "Outer" in o.Label], overall=True)
    vi = P.view(src, V(-1, -1, 1).normalize(), V(1, -1, 0).normalize(), 1 / 16, 255, 120, "Isometric, 1:16")
    rows = [["", "Part", "Stock", "Cut length", "Bottom", "Top"]]
    for o in sorted(src, key=lambda o: LET.get(o.Name, "")):
        b = bbin(o)
        rows.append([LET.get(o.Name, ""), o.Label, o.Stock, frac(o.CutLength.Value / IN), frac(aff(b[2])), frac(aff(b[5]))])
    tw, th = P.table("corner", rows, [7, 38, 22, 15, 13, 13], 302, 252, size=2.2, rowh=3.5)
    hr = [["Bolt", "Through", "Height", "Position", "Length"]] + holes(d, src)
    hw_, hh = P.table("holes", hr, [24, 30, 11, 33, 10], 302, 252 - th - 6, size=2.0, rowh=3.3)
    P.text(["Heights above the floor; 3/8\" bolt holes: table above.",
            "The post stands on a leveling foot; its top is 1/2\" under the level-2 plywood.",
            "One glued + screwed assembly (#10 x 3\" structural screws), built flat on a bench:",
            "cleats to the post (2 each), braces to the cleats (2), brace plumb ends to the",
            "post (2), horizontals to the braces and to the post (2 each).",
            "Truss angles and cut lengths: sheet 07."], 302, 252 - th - 6 - hh - 4, size=2.1)
    return P


def board_axes(o):
    """(thin axis, long-edge direction) of a flat part, long edge drawn at the bottom"""
    b = o.Shape.BoundBox
    ext = [b.XLength, b.YLength, b.ZLength]
    n = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)][ext.index(min(ext))]
    cand = [e for e in o.Shape.Edges if len(e.Vertexes) == 2]
    def dvec(e): return (e.Vertexes[1].Point - e.Vertexes[0].Point).normalize()
    long_e = max((e for e in cand if abs(dvec(e).dot(n)) < 1e-3), key=lambda e: e.Length)
    xd = dvec(long_e)
    yd = n.cross(xd)
    mid = (long_e.Vertexes[0].Point + long_e.Vertexes[1].Point) * 0.5
    if (mid - b.Center).dot(yd) > 0: xd = xd * -1
    return n, xd


def shape_dims(P, v, end_view=False):
    """dimension a part view with what a carpenter needs: the long and short side lengths (true length) and every
    angle cut, measured from the board's edge. No x / y offsets."""
    E = [e for e in view_edges(v) if math.hypot(e[2][0] - e[1][0], e[2][1] - e[1][1]) > 0.25 * IN]
    if not E: return
    L = lambda e: math.hypot(e[2][0] - e[1][0], e[2][1] - e[1][1])
    long_e = max(E, key=L)
    dx, dy = unit(long_e[2][0] - long_e[1][0], long_e[2][1] - long_e[1][1])
    def rel(e):                       # angle of e to the long direction, 0..90
        ux, uy = unit(e[2][0] - e[1][0], e[2][1] - e[1][1])
        return math.degrees(math.acos(min(1, abs(ux * dx + uy * dy))))
    par = [e for e in E if rel(e) < 0.5]
    perp = [e for e in E if rel(e) > 89.5]
    off = lambda e: ((e[1][0] + e[2][0]) / 2) * -dy + ((e[1][1] + e[2][1]) / 2) * dx
    lo, hi = min(par, key=off), max(par, key=off)
    P.edge_dim(v, lo)
    if abs(L(hi) - L(lo)) > IN / 32 and hi is not lo: P.edge_dim(v, hi)
    if end_view and perp:
        P.edge_dim(v, max(perp, key=L))
    # angle cuts: each slanted edge against the side or end it makes the smallest angle with. A beveled face shows
    # as two parallel edges (front and back face of the board): dimension it once.
    done = []
    for e in sorted(E, key=lambda e: -L(e)):
        a = rel(e)
        if a < 0.5 or a > 89.5: continue
        m = ((e[1][0] + e[2][0]) / 2, (e[1][1] + e[2][1]) / 2)
        if any(abs(a - a2) < 1 and math.hypot(m[0] - m2[0], m[1] - m2[1]) < 1.5 * IN for a2, m2 in done): continue
        done.append((a, m))
        refs = [(r, a) for r in par] + [(r, 90 - a) for r in perp]
        def touch(r):
            pts = [e[1], e[2]]; q = [r[1], r[2]]
            return min(math.hypot(p[0] - t[0], p[1] - t[1]) for p in pts for t in q)
        refs.sort(key=lambda t: (round(t[1], 1), touch(t[0])))
        ref, val = refs[0]
        if touch(ref) > 0.5:          # no touching reference edge: draw a short construction line from the cut's end
            p0 = min((e[1], e[2]), key=lambda p: min(math.hypot(p[0] - t[0], p[1] - t[1]) for t in (ref[1], ref[2])))
            ux, uy = unit(ref[2][0] - ref[1][0], ref[2][1] - ref[1][1])
            far = e[2] if p0 is e[1] else e[1]
            if (far[0] - p0[0]) * ux + (far[1] - p0[1]) * uy < 0: ux, uy = -ux, -uy
            Lr = L(e)
            try:
                v.makeCosmeticLine(V(p0[0], p0[1], 0), V(p0[0] + ux * Lr, p0[1] + uy * Lr, 0))
                P.d.recompute(); wait(v)
                k = n_edges(v) - 1
                ce = v.getEdgeByIndex(k)
                ref = (k, (ce.Vertexes[0].Point.x, ce.Vertexes[0].Point.y), (ce.Vertexes[1].Point.x, ce.Vertexes[1].Point.y))
            except Exception:
                continue
        P.angle_dim(v, e, ref, val)


def shaped_groups(d):
    """identical shaped parts (mirror pairs) drawn once: [(representative, [members])]"""
    sh = parts(d, lambda o: o.WoodKind in ("prism", "poly") and not o.Level.startswith("top"))
    def key(o):
        n = re.sub(r"Leg \d", "Leg n", o.Label)
        n = re.sub(r"\b(Inner|Outer) (Brace)", r"\2", n); n = re.sub(r"Truss [XY] ", "Truss ", n)
        return (o.Stock, round(o.CutLength.Value / IN * 16), n)
    g = {}
    for o in sorted(sh, key=lambda o: LET.get(o.Name, "")):
        g.setdefault(key(o), []).append(o)
    return [(v[0], v) for v in g.values()]


def page_shaped(d):
    P = Page(d, "07 Shaped parts", "Angled parts - cut lengths and angles")
    groups = shaped_groups(d)
    s, se = (1 / 10, 1 / 4) if len(groups) <= 9 else (1 / 12, 1 / 5)   # board views / end views (bevel)
    items = []
    for rep, members in groups:
        n, xd = board_axes(rep)
        views = [(n, xd)]
        if rep.Stock.startswith("2x8"):                          # beveled French-cleat parts: drawn as installed (top up) + end view
            if n.cross(xd).z < 0: xd = xd * -1
            n2 = n if xd.cross(n).z > 0 else n * -1
            views = [(n, xd), (xd, n2)]
        lets = ", ".join(LET.get(o.Name, "") for o in members)
        name = re.sub(r"Leg \d", "Leg 1/2", rep.Label)
        name = re.sub(r"Truss [XY] ", "Truss X/Y ", name).replace("Inner Brace", "Brace")
        cap = f"{lets}  {name}  x{len(members)}"
        sizes = [extent([rep], dr, x_) for dr, x_ in views]
        sc = [s, se][:len(views)]
        W = sum(w * k for (w, _), k in zip(sizes, sc)) + 26 * len(views) + 4
        H = max(h * k for (_, h), k in zip(sizes, sc)) + 40
        items.append((rep.Name, max(W, len(cap) * CAP_FS * 0.6), H, rep, views, sizes, cap))
    items.sort(key=lambda t: -t[1])
    pos = pack([(k, W, H) for k, W, H, *_ in items], AREA, gap=8, keepout=(262, 0, 432, 112))
    for k, W, H, rep, views, sizes, cap in items:
        cx, cy = pos[k]
        x = cx - W / 2 + 14
        for i, ((dr, x_), (w, h)) in enumerate(zip(views, sizes)):
            k = s if i == 0 else se
            vx = x + w * k / 2
            v = P.view([rep], dr, x_, k, vx, cy + 4, cap, cap=(i == 0), cap_drop=10)
            shape_dims(P, v, end_view=(i == 1))
            x += w * k + 26
    P.text([f"Board views 1:{round(1 / s)}, end views (right of the 2x8 parts) 1:{round(1 / se)}.",
            "Every angled part is drawn as the board it is cut from.",
            "Lengths are true lengths along each edge (long point / short point).",
            "Angles are measured from the board's edge.",
            f"Braces and corner cleats: 2x4 ({SEC}).",
            "Leg mounts + leg cleats: one 2x8, ripped with the blade at 15 deg,",
            "so each mount and its cleat share one bevel (mating pairs). The end",
            "view shows the 15 deg bevel; it slopes down toward the ladder."], 268, 122, size=2.4)
    return P


def page_plywood(d):
    P = Page(d, "08 Plywood", "Plywood panels (tops 23/32\", desk 1/2\")")
    tops = sorted(parts(d, lambda o: o.Level.startswith("top")), key=lambda o: o.Label)
    s = 1 / 24
    items = []
    for o in sorted(tops, key=lambda o: -extent([o], V(0, 0, 1), V(1, 0, 0))[1]):
        w, h = extent([o], V(0, 0, 1), V(1, 0, 0))
        cap = f"{LET.get(o.Name, '')}: {o.Label} 1:24"
        items.append((o.Name, w * s + 34, h * s + 30, o, w, h, cap))
    pos = pack([(k, W, H) for k, W, H, *_ in items], (22, 20, 250, 252), keepout=TITLE)
    for k, W, H, o, w, h, cap in items:
        cx, cy = pos[k]
        v = P.view([o], V(0, 0, 1), V(1, 0, 0), s, cx + 12, cy - 6, cap)
        srcs = list(getattr(getattr(o, "Base", None), "Sources", None) or [])
        hole_pts, outer_pts = [], [q.Point for q in o.Shape.Vertexes]
        if len(srcs) > 1:
            hp = [q.Point for w_ in srcs[1:] for q in w_.Shape.Vertexes]
            hole_pts = hp
            outer_pts = [p for p in outer_pts if all(math.hypot(p.x - q.x, p.y - q.y) > 0.1 for q in hp)]
        P.chain(v, "DistanceX", "above", only=outer_pts, min_gap=0.5)
        P.chain(v, "DistanceY", "left", only=outer_pts, min_gap=0.5)
        if hole_pts:                                             # post hole: size + equal offsets from the two edges
            b = o.Shape.BoundBox
            hx0, hx1 = min(p.x for p in hole_pts), max(p.x for p in hole_pts)
            hy0, hy1 = min(p.y for p in hole_pts), max(p.y for p in hole_pts)
            z = max(p.z for p in hole_pts)
            right = abs(b.XMax - hx1) < abs(hx0 - b.XMin)
            back = abs(b.YMax - hy1) < abs(hy0 - b.YMin)
            ex = b.XMax if right else b.XMin; ey = b.YMax if back else b.YMin
            hxe = hx1 if right else hx0; hye = hy1 if back else hy0
            hyo = hy0 if back else hy1; hxo = hx0 if right else hx1
            dv = hole_detail(P, v, o, (hx0, hx1, hy0, hy1, z), (ex, ey), right, back)
            if dv is not None:
                sc = dv.Scale
                _, wy = P.proj(dv, V(0, hyo, z)); P.wdim(dv, V(hx0, hyo, z), V(hx1, hyo, z), "DistanceX", wy * sc + (-1 if back else 1) * 7)
                ux, _ = P.proj(dv, V(hxo, 0, z)); P.wdim(dv, V(hxo, hy0, z), V(hxo, hy1, z), "DistanceY", ux * sc + (-1 if right else 1) * 8)
                # offsets to the panel edges (equal: the hole is centred on the post)
                P.wdim(dv, V(hxe, hye, z), V(ex, ey, z), "DistanceX", P.proj(dv, V(0, ey, z))[1] * sc + (1 if back else -1) * 7)
                P.wdim(dv, V(hxe, hye, z), V(ex, ey, z), "DistanceY", P.proj(dv, V(ex, 0, z))[0] * sc + (1 if right else -1) * 8)
    img = os.path.join(PROJ, "renders", "cut_sheets.png")
    if os.path.exists(img):
        im = d.addObject("TechDraw::DrawViewImage", "SheetLayout"); P.page.addView(im)
        im.ImageFile = img; im.Width = 104; im.Height = 136; im.X = 340; im.Y = 180
    P.text(["Face grain runs along each panel's long side.", "Sheet 1 = level 1 (1A, 1B, 1C), sheet 2 = level 2 (2A, 2B).",
            "Corner-post hole: square, centred on the post, so it sits the same",
            "distance in from both edges (dimensioned at the hole).",
            "Cutting diagram from docs/calc/cut_sheets.py, 1/8\" kerf."], 266, 96)
    return P


def hole_detail(P, v, o, hole, edge, right, back, scale=1 / 4):
    """enlarged detail view (TechDraw DrawViewDetail) of the panel corner that holds the post hole"""
    hx0, hx1, hy0, hy1, z = hole
    ex, ey = edge
    cx, cy = (min(hx0, ex) + max(hx1, ex)) / 2, (min(hy0, ey) + max(hy1, ey)) / 2
    au, aw = P.proj(v, V(cx, cy, z))
    lo_u, hi_u, lo_w, hi_w = P.box(v)
    ou, ow = (lo_u + hi_u) / 2, (lo_w + hi_w) / 2               # view centre in the same coordinates
    r = max(math.hypot(px - cx, py - cy) for px in (hx0, hx1, ex) for py in (hy0, hy1, ey)) + 1.0 * IN
    try:
        dv = P.d.addObject("TechDraw::DrawViewDetail", "Detail"); P.page.addView(dv)
        dv.BaseView = v; dv.Source = v.Source; dv.Direction = v.Direction; dv.XDirection = v.XDirection
        dv.AnchorPoint = V(au - ou, aw - ow, 0); dv.Radius = r; dv.ScaleType = "Custom"; dv.Scale = scale
        dv.Reference = "A"
        dv.X, dv.Y = 205, 72
        P.d.recompute(); wait(dv)
        vs = vertices(dv)
        if not vs: return None
        # map world -> detail coordinates: same axes as the base view, shifted so the anchor is the origin
        (xd, yd, du, dvv), _, _ = P.meta[v.Name]
        P.meta[dv.Name] = ((xd, yd, du - (au - ou) - ou, dvv - (aw - ow) - ow), vs, v.Source)
        c = P.d.addObject("TechDraw::DrawViewAnnotation", "Caption"); P.page.addView(c)
        c.Text = [f"Detail A: corner-post hole in {LET.get(o.Name, '')} {o.Label}, 1:4"]; c.TextSize = CAP_FS
        c.X, c.Y = 205, 72 - r * scale - 7
        return dv
    except Exception:
        return None


def nest(cuts):
    """first-fit decreasing; cuts: [(length, letter)] -> boards [[(length, letter)]]"""
    boards = []
    for c in sorted(cuts, key=lambda t: (-t[0], t[1])):
        for b in boards:
            if sum(x for x, _ in b) + c[0] + KERF * (len(b) + 1) <= BOARD + 1e-9:   # a kerf per piece: room to trim the end
                b.append(c); break
        else:
            boards.append([c])
    return boards


def page_cutlist(d):
    P = Page(d, "09 Cut list", "Cut list and board nesting")
    rows = {}
    for o in parts(d):
        rows.setdefault((o.Stock, round(o.CutLength.Value / IN * 16) / 16), []).append(o)
    tbl = [["Letters", "Stock", "Length", "Width", "Qty", "Parts"]]
    for (stock, L), objs in sorted(rows.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        objs = sorted(objs, key=lambda o: LET.get(o.Name, ""))
        w = ""
        if stock.startswith("Plywood"):
            b = objs[0].Shape.BoundBox; w = frac(min(b.XLength, b.YLength) / IN)
        tbl.append([", ".join(LET.get(o.Name, "") for o in objs), stock, frac(L), w, str(len(objs)), ", ".join(o.Label for o in objs)])
    tw, th = P.table("cutlist", tbl, [22, 32, 15, 12, 8, 150], 28, 252, size=2.4, rowh=3.9)
    cuts = [(L, LET.get(o.Name, "")) for (stock, L), objs in rows.items() if stock.startswith("2x4") for o in objs]
    boards = nest(cuts)
    nt = [["Board", "Cuts: letter length (8-ft 2x4, 1/8\" kerf)", "Offcut"]]
    for k, b in enumerate(boards, 1):
        nt.append([str(k), "  +  ".join(f"{t} {frac(c)}" for c, t in b), frac(BOARD - sum(c for c, _ in b) - KERF * len(b))])
    P.table("nesting", nt, [12, 118, 16], 28, 252 - th - 8, size=2.4, rowh=3.9)
    p4 = [(L, LET.get(o.Name, "")) for (stock, L), objs in rows.items() if stock.startswith("4x4") for o in objs]
    p8 = sorted([(L, LET.get(o.Name, "")) for (stock, L), objs in rows.items() if stock.startswith("2x8") for o in objs], reverse=True)
    P.text([f"2x4: {len(boards)} eight-foot boards (first-fit decreasing; angled parts at their long-point length).",
            (f"2x8: one 8-ft board, crosscut in two and ripped at 15 deg for the {len(p8)} mounts") if p8 else None,
            (f"     and cleats ({' + '.join(f'{t} {frac(c)}' for c, t in p8)}).") if p8 else None,
            ("4x4: " + ", ".join(f"{t} {frac(c)}" for c, t in p4) + " from one 8-ft 4x4.") if p4 else None,
            "Plywood: one 4x8 sheet per level, see sheet 08.", "Write each part's letter on it as you cut it.",
            "Buy one or two spare 2x4s for defects. Hardware: sheet 10."], 185, 252 - th - 8)
    return P, len(boards)


# ------------------------------------------------------------------------------------------------ BOM
CONCEALED = ("concealed",)                # every hanger is face-mount since the 1" rail inset; kept for any future one


def bom(d, n_boards):
    """(lumber rows, hardware rows, screw rows, notes)"""
    wood = parts(d)
    cnt = lambda pred: sum(1 for o in wood if pred(o))
    pl = ", planed" if VARIANT else ""
    lumber = [[f"8-ft 2x4 (SPF){pl}", f"{n_boards} + 2 spare", "sheet 09 nesting" + (": plane all to 1 1/4 x 3 1/4" if VARIANT else "")],
              ["8-ft 2x8", "1", "leg mounts + leg cleats, ripped 15 deg" + (" (plane to 1 1/4 thick first)" if VARIANT else "")],
              ["8-ft 4x4", "1" if cnt(lambda o: o.Stock.startswith("4x4")) else "0", "corner post + 7\" seam block (L2)" + (", planed to 3 1/4 x 3 1/4" if VARIANT else "")],
              ["1x2", "1 x 4 ft" if cnt(lambda o: o.Stock == "1x2") else "0", "accessory desk apron"],
              ["Plywood 23/32\" 4x8", "2", "level-1 and level-2 tops"],
              ["Plywood 1/2\"", "30 x 19 in (2x4 ft panel)" if cnt(lambda o: o.Level == "top3") else "0", "accessory desk top"],
              ["Wood glue", "1 x 16 oz", "every glued joint"]]
    # bolts, tee-nuts, washers, hangers: counted from the modelled hardware
    bolts = {}
    for b in hardware(d, "Bolt"):
        _, _, L = bolt_info(b)
        Lr = round(L * 4) / 4
        kind = "flat-head joint-connector bolt (hex key)" if re.match(r"Bolt Leg", b.Label) else "hex bolt"
        bolts.setdefault((kind, Lr), []).append(b.Label)
    hw = []
    nhex = 0
    for (kind, L), labels in sorted(bolts.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        uses = sorted({re.sub(r"\.?\d+$", "", l).replace("Bolt ", "") for l in labels})
        hw.append([f"3/8\"-16 x {frac(L)} {kind}", str(len(labels)), "; ".join(uses)])
        if kind == "hex bolt": nhex += len(labels)
    nt = len(hardware(d, "Tee-nut"))
    hw.append(["3/8\"-16 tee-nut (4-prong, ~1\" flange)", f"{nt} + 4 spare", "let in flush (1\" x 1/16\" counterbore) on the far face of every bolt"])
    hw.append(["3/8\" SAE flat washer", f"{nhex} + 4 spare", "one under every hex head"])
    hangers = {}
    for h in hardware(d, "Hanger"):
        n = re.sub(r"\.?\d+$", "", h.Label)
        dbl = "double" in n
        conc = any(k in n for k in CONCEALED)
        kind = ("double " if dbl else "") + ("concealed-flange" if conc else "face-mount") + " 2x4 joist hanger"
        kind += " (LUS24-2 class, 3 1/8\" seat)" if dbl and not conc else (" (LUS24 class)" if not conc else "")
        hangers.setdefault(kind, []).append(n.replace("Hanger ", ""))
    for kind, names in sorted(hangers.items()):
        hw.append([kind, str(len(names)), "; ".join(sorted(set(names)))[:120]])
    nh = sum(len(v) for v in hangers.values())
    feet = cnt(lambda o: o.Shape.BoundBox.ZMin / IN < FLOOR + 0.01)
    hw.append(["3/8\"-16 threaded insert + rubber leveling foot", str(feet), "under every post that stands on the floor"])
    # screws: from the joint rules in docs/design-notes.md and the plywood contact lines of the FEM geometry
    ply = {"#8 x 1 1/4\"": 0, "#8 x 1\"": 0}
    try:
        g = json.load(open(os.path.join(PROJ, "freecad", "fem", "geometry.json")))
        plates = {o.Label: o for o in wood if o.Level.startswith("top")}
        by_member = {}
        for c in g["contacts"]:
            a, b = c["a"], c["b"]
            if (a in plates) == (b in plates): continue
            pl, mem = (a, b) if a in plates else (b, a)
            by_member.setdefault(mem, []).append((pl, c["lo"], c["hi"]))
        for mem, lst in by_member.items():
            npl = len({pl for pl, _, _ in lst})
            for pl, lo, hi in lst:
                Lc = max(hi[0] - lo[0], hi[1] - lo[1])
                pb = plates[pl].Shape.BoundBox
                ax = 1 if hi[0] - lo[0] >= hi[1] - lo[1] else 0       # across the contact line
                a0, a1 = (pb.YMin / IN, pb.YMax / IN) if ax == 1 else (pb.XMin / IN, pb.XMax / IN)
                edge = min(abs(lo[ax] - a0), abs(hi[ax] - a1)) < 2.0
                sp = 6.0 if npl >= 2 else (8.0 if edge else 12.0)
                ply["#8 x 1\"" if plates[pl].Level == "top3" else "#8 x 1 1/4\""] += int(Lc // sp) + 1
    except Exception:
        pass
    sis = [o for o in wood if "Sister" in o.Label]
    n_sis = sum(int((o.CutLength.Value / IN) // 8) + 1 for o in sis)
    ladders = 0
    for lg in ("leg1", "leg2"):
        ladders += 2 * (2 * cnt(lambda o, lg=lg: o.Level == lg and re.search(r"(Upper|Lower) Stretcher", o.Label)) +
                        cnt(lambda o, lg=lg: o.Level == lg and "Shelf Stretcher" in o.Label))
    braces = cnt(lambda o: "Shelf Brace" in o.Label or "Acc Mount" in o.Label and "Brace" in o.Label)
    screws = [["#10 x 3\" structural screw", "20", "corner post assembly (2 per joint, 10 joints)"],
              ["#10 x 3\" structural screw", "16", "leg bearing cleats to the ladders (with glue)"],
              ["#10 x 3\" structural screw", "3", "inner Y rail into the level-2 seam block (4x4), from the east face"],
              ["#10 x 3\" structural screw", str(n_sis), "sisters, every 8\" (with glue)"],
              ["#10 x 3\" structural screw", str(braces * 4), "shelf + desk braces, 2 per end"],
              ["#10 x 3\" structural screw", "4", "desk arms down into the uprights"],
              ["#10 x 3\" structural screw", "4", "back rail / outer rail butt at the corner post, 2 each (2 corners); all other joints hang"],
              ["2 1/2\" pocket screw (coarse)", str(ladders), "ladder stretchers, 2 per end (assumed: not in the design notes)"],
              ["#8 x 2\" wood screw", "4", "desk apron into the arm ends"],
              ["#8 x 1 1/4\" wood screw", str(ply["#8 x 1 1/4\""]), "23/32\" tops: 6\" at seams, 8\" at edges, 12\" in the field"],
              ["#8 x 1\" wood screw", str(ply["#8 x 1\""]), "1/2\" desk top to the arms and apron"],
              ["Hanger fasteners", f"~{6 * nh}", f"6 per hanger x {nh}: the maker's listed nails or connector screws (e.g. SD #9 x 1 1/2\")"]]
    return lumber, hw, screws


def page_bom(d, n_boards):
    P = Page(d, "10 Bill of materials", "Bill of materials - lumber and hardware")
    lumber, hw, screws = bom(d, n_boards)
    tw, th = P.table("lumber", [["Lumber", "Qty", "For"]] + lumber, [44, 40, 60], 28, 252, size=2.4, rowh=3.9)
    hw = [[a, b, (c if len(c) < 70 else c[:66] + " ...")] for a, b, c in hw]
    tw2, th2 = P.table("hardware", [["Hardware (counted from the model)", "Qty", "Where"]] + hw, [78, 16, 170], 28, 252 - th - 8, size=2.3, rowh=3.8)
    P.table("screws", [["Screws (from the joint rules)", "Qty", "Where"]] + screws, [48, 14, 130], 28, 252 - th - th2 - 16, size=2.3, rowh=3.8)
    hrows = [["Hanger", "Joint (carried member -> carrier)"]]
    for h in sorted(hardware(d, "Hanger"), key=lambda h: h.Label):
        n = re.sub(r"\.?\d+$", "", h.Label).replace("Hanger ", "")
        kind = ("double " if "double" in n else "") + ("concealed" if any(k in n for k in CONCEALED) else "face-mount")
        hrows.append([kind, re.sub(r" \(double( concealed)?\)", "", n)])
    P.table("hangers", hrows, [26, 70], 300, 214, size=2.2, rowh=3.5)
    P.text(["Bolts, tee-nuts, hangers and feet are counted from the 3D model.",
            "Screws follow the joint rules in docs/design-notes.md; plywood",
            "screws are counted along every rail each panel bears on.",
            "Buy ~10% extra screws. Bolt holes: 25/64\", match-drilled.",
            "Bolt positions: sheets 04 (legs), 05 (corner post), 06 (desk)."], 300, 252, size=2.3)
    return P


def build():
    d = doc()
    LET.clear()
    for i, o in enumerate(sorted(parts(d), key=lambda o: (ORDER.index(o.Level) if o.Level in ORDER else 99, o.Label))):
        LET[o.Name] = code(i)
    out = {}
    n_boards = [0]
    def cut(d):
        r = page_cutlist(d); n_boards[0] = r[1]; return r
    builders = [("01", page_assembly),
                ("02", lambda d: plan_page(d, "02 Frame 1 plan", "Frame 1 (level 1)", ("frame1",), 0.0, frame1_extra)),
                ("03", lambda d: plan_page(d, "03 Frame 2 plan", "Frame 2 (level 2)", ("frame2",), 31.25)),
                ("04", page_legs), ("05", page_corner), ("06", page_accdesk), ("07", page_shaped),
                ("08", page_plywood), ("09", cut), ("10", lambda d: page_bom(d, n_boards[0]))]
    for o in [o for o in d.Objects if o.Label.startswith("ZZTEST")]:        # scratch objects from manual tests
        try: d.removeObject(o.Name)
        except Exception: pass
    for key, fn in builders:
        try:
            r = fn(d)
            P = r[0] if isinstance(r, tuple) else r
            out[key] = P.export()
            if isinstance(r, tuple): out["boards"] = r[1]
        except Exception:
            import traceback
            out[key] = "ERROR " + traceback.format_exc()[-1500:]
    d.save()
    import subprocess, glob, shutil
    pages = sorted(glob.glob(os.path.join(PDF_DIR, "pages", "*.pdf")))
    merged = os.path.join(PDF_DIR, f"work-bench-drawings{SUF}.pdf")
    subprocess.run(["pdfunite", *pages, merged], check=True)
    shutil.rmtree(os.path.join(PDF_DIR, "pages"), ignore_errors=True)
    out["merged"] = merged
    return out


result = build()
for k, v in result.items(): print(k, v)
