"""Drawings (runs inside FreeCAD): export the TechDraw pages of Table.FCStd to docs/drawings/*.pdf.

The pages in Table.FCStd are the source: edit them in FreeCAD (by hand or over the MCP bridge, with the helpers in
freecad/td_tools.py), not by changing this script. Every dimension is a true measurement between two points of the
model and prints in the document's unit system (Building US: feet-inches, fractions to 1/32 with the
FreeCAD preference Units > "Minimum fractional inch" = 1/32), except that a length on an odd 32nd is written on the
1/16 grid plus 1/32 (1' 10 3/8" + 1/32"): odd_dims() sets that as fixed text (Arbitrary) on every run, from the
measured value. Every size the script writes (cut list, BOM, nesting, notes) uses the same form, see frac(). Bolt holes are the "Hole ..." cylinders and the floor is
"Floor (acc desk)", both in Model > Reference geometry (build_model.py keeps them in place).

Default run (run_all.py "drawings" step):
  * re-generates only the data pages, 09 Cut list and 10 Bill of materials, from the model;
  * re-styles the floor line, reports any dimension whose references broke (a part moved enough that TechDraw could
    not re-attach it: fix it on the page, td_tools.snapshot / reattach help);
  * exports every page and merges docs/drawings/work-bench-drawings[-variant].pdf.
REBUILD = True re-creates every page from scratch, discarding all edits made on the pages. It is the original
generator, kept for reference: its hole and floor dimensions use cosmetic points, which td_tools.adopt() converts.

Pages (drawn on ANSI B, 17x11 in; the merged PDF is scaled to A4 landscape, x0.688, so every text size here is chosen
to read at that scale: dimensions 3.9 mm, captions 4.9 mm, notes 3.2-3.6 mm, tables drawn at TABLE_SCALE 1.4):
  01 Assembly           front / top / right / iso, overall sizes (with and without the accessory desk)
  02 Frame 1 plan       level-1 framing from above: clear gaps, hanger insets, squareness diagonal
  03 Frame 2 plan       same for level 2
  04 Legs               each leg ladder: outside elevation + side view, heights above the floor, bolt holes
  05 Corner post        post + cleats + trusses: two elevations, top, iso, bolt holes
  06 Accessory desk     bolt-on desk mount on Leg 2
  07 Shaped parts       every angled part as a board: angles and long / short edge lengths only
  08 Plywood            the top panels (post hole as a symmetric offset) + the sheet cutting diagram
  09 Cut list           cut list by part letter, buying / cutting notes
  10 Bill of materials  lumber, bolts, hangers, screws, feet
  11 Board nesting      the 8-ft 2x4 board nesting (split off sheet 09 so both tables stay legible on A4)
Sheets 02-08 carry no tables: part letters (balloons) point to the cut list (09).
The page background exports pure white (TechDraw's PageColor preference is set to white for the export, then restored).
Every wooden part has one letter (A, B, ... AA, AB ...) used on every sheet and in the cut list.
Run (FreeCAD Python console, with the matching .FCStd open):
  base:    VARIANT = ""; exec(open("/home/elovold/repos/bench/freecad/drawings.py").read())
  planed:  VARIANT = "planed"; exec(open("/home/elovold/repos/bench/freecad/drawings.py").read())
It saves the .FCStd, then writes docs/drawings/work-bench-drawings[-variant].pdf (needs pdfunite and gs).
"""
import json, math, os, re, time
from fractions import Fraction
import FreeCAD as App

PROJ = "/home/elovold/repos/bench"
REBUILD = bool(globals().get("REBUILD", False))
VARIANT = globals().get("VARIANT") or os.environ.get("BENCH_VARIANT", "")   # "" = base model, "planed" = freecad/variants.py
SUF = f"-{VARIANT}" if VARIANT else ""
SEC = "1 1/4 x 3 1/4, planed" if VARIANT == "planed" else "1 11/32 x 3 3/8"
REVISION = "1.1"                     # title block revision, stamped on every page each run (stamp_revision)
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
DIM_FS = 3.9                         # dimension text height, mm (2.7 mm printed on A4)
CAP_FS = 4.9                         # view caption height, mm
NOTE_FS = 3.6                        # note text height, mm
BAL_FS = 4.2                         # balloon (part letter) text height, mm
TABLE_SCALE = 1.4                    # spreadsheet tables are drawn at this scale (cell sizes below are before it)
ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ"   # no I / O (read as 1 / 0)
LET = {}                             # object Name -> part letter, set by build()
ORDER = ["frame1", "frame2", "leg1", "leg2", "accdesk", "corner", "top1", "top2", "top3"]


def doc():
    return [d for d in App.listDocuments().values() if d.FileName.endswith(f"Table{SUF}.FCStd")][0]


def frac(x, mark=True):
    """inches to the nearest 1/32, written on the 1/16 grid: an odd 32nd is the 1/16 below it plus 1/32,
    e.g. 17 13/16" + 1/32" (marks every size on a 1/16 tape). mark=False drops the inch marks (table cells)."""
    q = '"' if mark else ""
    neg = x < 0; n = round(abs(x) * 32)
    w, r = divmod(n // 2, 16); f = Fraction(r, 16)
    s = (f"{w} {f.numerator}/{f.denominator}" if w else f"{f.numerator}/{f.denominator}") if r else f"{w}"
    s = f"1/32{q}" if n == 1 else s + q + (f" + 1/32{q}" if n % 2 else "")
    return "-" + s if neg else s


def wrap(paras, width):
    """note lines: each paragraph wrapped to `width` characters, continuation lines indented (None paragraphs dropped)"""
    import textwrap
    out = []
    for p in paras:
        if p is not None: out += textwrap.wrap(p, width, subsequent_indent="\u00a0" * 4)
    return out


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


def close_tabs(labels):
    """close the open drawing tabs of these pages"""
    if not App.GuiUp or not labels: return
    import FreeCADGui as Gui
    from PySide import QtWidgets
    mdi = Gui.getMainWindow().findChild(QtWidgets.QMdiArea)
    for w in mdi.subWindowList():
        if w.windowTitle().replace("[*]", "").split(" : ")[0] in labels: w.close()
    gui_wait(5)


class Page:
    def __init__(self, d, name, title):
        old = [o for o in d.Objects if o.TypeId == "TechDraw::DrawPage" and (o.Label == name or o.Label[:3] == name[:3])]
        close_tabs([o.Label for o in old])          # deleting a page whose tab is open crashes FreeCAD
        for o in old:
            names = [v.Name for v in o.Views] + [c.Name for v in o.Views if hasattr(v, "Views") for c in v.Views]
            tname = o.Template.Name if o.Template else None
            d.removeObject(o.Name)
            for n in names + [tname]:
                if n and d.getObject(n): d.removeObject(n)
        self.d, self.name, self.meta, self.occ, self.labs = d, name, {}, {}, {}
        self.page = d.addObject("TechDraw::DrawPage", "Page"); self.page.Label = name
        t = d.addObject("TechDraw::DrawSVGTemplate", "Template"); t.Template = TPL
        self.page.Template = t
        et = {k: "" for k in t.EditableTexts}
        et.update(DrawingTitle1="Work bench" + (f" ({VARIANT} variant)" if VARIANT else ""), DrawingTitle2=title, drawing_number=name.split()[0],
                  scale="as noted", Sheet=name.split()[0], DrawnBy="FreeCAD script", revision_index=REVISION)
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
        dm.Arbitrary = False                                  # a true measurement; `text` only sizes the label
        dm.FormatSpec = "%.0w" if kind.startswith("Angle") else "%.2w"
        self.page.addView(dm)
        if App.GuiUp:
            dm.ViewObject.Fontsize = DIM_FS; dm.ViewObject.Arrowsize = 2.5; dm.ViewObject.LineWidth = 0.25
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
        tw = len(frac(dist / IN)) * DIM_FS * 0.55 / 2 + 1
        lo, hi = min(a[ax] * s, b[ax] * s, mid - tw), max(a[ax] * s, b[ax] * s, mid + tw)
        self.occ.setdefault(v.Name, []).append((kind, lo, hi, pos - DIM_FS, pos + DIM_FS) if ax == 0 else (kind, pos - DIM_FS, pos + DIM_FS, lo, hi))
        self.labs.setdefault(v.Name, []).append((mid - tw, mid + tw, pos - DIM_FS, pos + 0.4) if ax == 0 else (pos - DIM_FS, pos + 0.4, mid - tw, mid + tw))
        return dm

    def row(self, v, pairs, kind, pos):
        """consecutive dimensions on one line (pairs of vertex indices, in order along the line); labels that would
        overlap are slid apart along the line"""
        vs = self.meta[v.Name][1]; s = v.Scale
        ax = 0 if kind == "DistanceX" else 1
        pairs = [(a, b) for a, b in pairs if a is not None and b is not None and abs(vs[a][ax] - vs[b][ax]) >= 0.5]
        if not pairs: return
        txt = [frac(abs(vs[b][ax] - vs[a][ax]) / IN) for a, b in pairs]
        wid = [len(t) * DIM_FS * 0.62 + 2.0 for t in txt]
        at = [(vs[a][ax] + vs[b][ax]) / 2 * s for a, b in pairs]
        order = sorted(range(len(at)), key=lambda k: at[k])
        p = [at[k] for k in order]; w_ = [wid[k] for k in order]
        for _ in range(50):
            moved = False
            for k in range(len(p) - 1):
                need = (w_[k] + w_[k + 1]) / 2 - (p[k + 1] - p[k])
                if need > 0.01: p[k] -= need / 2; p[k + 1] += need / 2; moved = True
            if not moved: break
        for k, q in zip(order, p):
            self.dim(v, pairs[k][0], pairs[k][1], kind, pos, along=q)

    def refresh(self, v):
        """re-read a view's vertices after adding cosmetic vertices (they are appended to the vertex list)"""
        self.d.recompute(); wait(v); gui_wait(3)
        m, _, src = self.meta[v.Name]
        self.meta[v.Name] = (m, vertices(v), src)

    def cvert(self, v, P):
        """cosmetic vertex at world point P (mm), for dimensions. TechDraw 1.1 stores a 3D cosmetic vertex with its
        y mirrored about the view centre, and dimensions use the stored point: create it at the mirror image, so it is
        stored (and dimensioned) where P projects. The vertex itself is not printed."""
        bb = App.BoundBox()
        for o in v.Source: bb.add(o.Shape.BoundBox)
        yd = v.Direction.cross(v.XDirection)
        w = (P - bb.Center).dot(yd)
        v.makeCosmeticVertex3d(P - yd * (2 * w))

    def vdim(self, v, P1, P2, at=None):
        """aligned (true length) dimension between two world points (mm) that are view vertices; at: paper position of
        the label relative to the view centre (default: the midpoint)"""
        ia, ib = self.vidx(v, P1), self.vidx(v, P2)
        if ia is None or ib is None: return None
        vs = self.meta[v.Name][1]; a, b = vs[ia], vs[ib]
        dm = self._dimobj("Distance", [(v, f"Vertex{ia}"), (v, f"Vertex{ib}")], frac(math.hypot(b[0] - a[0], b[1] - a[1]) / IN))
        s = v.Scale
        dm.X, dm.Y = at if at else ((a[0] + b[0]) / 2 * s, (a[1] + b[1]) / 2 * s)
        return dm

    def holes(self, v, wood):
        """mark every bolt through `wood` whose axis points at the viewer: a 25/64" circle + centre vertex.
        Returns [(world centre, part)]."""
        dr = v.Direction
        out = []
        for b in hardware(self.d, "Bolt"):
            c, ax, L = bolt_info(b)
            if abs([dr.x, dr.y, dr.z][ax]) < 0.99: continue
            hit = [o for o in wood if o.Shape.BoundBox.isInside(c) or o.Shape.isInside(c, 0.5, True)]
            bb_ = b.Mesh.BoundBox
            if not hit:
                hit = [o for o in wood if o.Shape.BoundBox.intersect(bb_)]
            if not hit: continue
            if any((c - q).Length < 1.0 for q, _ in out): continue
            try:
                v.makeCosmeticCircle3d(c, 25 / 64 / 2 * IN)
                self.cvert(v, c)
            except Exception:
                continue
            out.append((c, hit[0]))
        if out: self.refresh(v)
        return out

    def wdim(self, v, P1, P2, kind, pos):
        """dimension between two world points that are vertices of the view; pos as in dim()"""
        return self.dim(v, self.vidx(v, P1), self.vidx(v, P2), kind, pos)

    def fdim(self, v, p1, p2, kind, pos, along=None):
        """dimension between two world points (inches, (x, y, z)): each snaps to the view vertex with the same
        coordinate along the measured axis that is nearest across it. pos / along: paper mm as in dim()."""
        ax = 0 if kind == "DistanceX" else 1
        vs = self.meta[v.Name][1]
        def snap(p):
            c = self.proj(v, V(*(q * IN for q in p)))
            cand = [i for i in range(len(vs)) if abs(vs[i][ax] - c[ax]) < 0.05 * IN]
            return min(cand, key=lambda i: abs(vs[i][1 - ax] - c[1 - ax])) if cand else None
        return self.dim(v, snap(p1), snap(p2), kind, pos, along)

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

    def chain(self, v, kind, side, rows_out=0, only=None, min_gap=0.0, overall=True, omit=True):
        """One row of consecutive dims through every distinct coordinate of the view's vertices (or of `only`
        world points), plus an overall dim one row further out. side: 'below'/'above' (X) or 'left'/'right' (Y).
        Coordinates closer than min_gap (inches) to the previous one are skipped. Labels that would collide are
        slid along the row. omit: with the overall drawn, leave out the longest segment (it follows from the others;
        drawing it too is a redundant, closed chain). Returns the number of rows used."""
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
            if overall and omit and len(segs) >= 2:
                segs.remove(max(segs, key=lambda t: abs(t[1] - t[0])))
            wid = [len(t) * DIM_FS * 0.62 + 2.0 for _, _, t in segs]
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
    def callouts(self, v, objs, sides=("left", "right", "top", "bottom"), pitch=11.0, margin=8.0, inset=3.0):
        """Part letters in balloons outside the view, clear of its dimension rows, with leaders that do not cross.
        Each part goes to the allowed side nearest to it (a long part: the side at one of its ends); its leader ends
        on the part, `inset` inches in from that end (toward the part's centre of mass)."""
        s = v.Scale
        lo_u, hi_u, lo_w, hi_w = self.box(v)
        L, R, B, T = lo_u * s, hi_u * s, lo_w * s, hi_w * s
        occ = self.occ.get(v.Name, [])
        ext = {"left": min([r[1] for r in occ if r[1] < L - 0.5] + [L]),          # every dimension that reaches out
               "right": max([r[2] for r in occ if r[2] > R + 0.5] + [R]),         # past that side of the view
               "bottom": min([r[3] for r in occ if r[3] < B - 0.5] + [B]),
               "top": max([r[4] for r in occ if r[4] > T + 0.5] + [T])}
        col = {"left": ext["left"] - margin, "right": ext["right"] + margin, "bottom": ext["bottom"] - margin, "top": ext["top"] + margin}
        (xd, yd, du, dv), _, _ = self.meta[v.Name]
        pr = lambda P: ((P.dot(xd) + du) * s, (P.dot(yd) + dv) * s)          # world mm -> paper, view-centre relative
        groups = {k: [] for k in sides}
        for o in objs:
            if o.Name not in LET: continue
            pts = [pr(q.Point) for q in o.Shape.Vertexes]
            u0, u1 = min(p[0] for p in pts), max(p[0] for p in pts); w0, w1 = min(p[1] for p in pts), max(p[1] for p in pts)
            gap = {"left": u0 - L, "right": R - u1, "bottom": w0 - B, "top": T - w1}
            cand = [k for k in sides]
            if u1 - u0 > 2.5 * (w1 - w0): cand = [k for k in sides if k in ("left", "right")] or cand
            elif w1 - w0 > 2.5 * (u1 - u0): cand = [k for k in sides if k in ("top", "bottom")] or cand
            side = min(cand, key=lambda k: gap[k])
            cm = pr(o.Shape.CenterOfMass if hasattr(o.Shape, "CenterOfMass") else o.Shape.BoundBox.Center)
            idx = {"left": 0, "right": 0, "bottom": 1, "top": 1}[side]
            sgn = 1 if side in ("left", "bottom") else -1
            ext_ = min(p[idx] for p in pts) if sgn > 0 else max(p[idx] for p in pts)
            band = [p for p in pts if abs(p[idx] - ext_) < 0.3 * IN * s]
            e = (sum(p[0] for p in band) / len(band), sum(p[1] for p in band) / len(band))
            dx, dy = cm[0] - e[0], cm[1] - e[1]; dl = math.hypot(dx, dy)
            bbv = o.Shape.BoundBox
            boxy = o.Shape.Volume > 0.8 * bbv.XLength * bbv.YLength * bbv.ZLength      # a plain rectangular member
            span = max(u1 - u0, w1 - w0)
            if boxy and span > 2.5 * min(u1 - u0, w1 - w0):     # long member: a quarter of the way in (at most 3")
                k = min(inset * IN * s, span / 4, dl) / dl if dl > 1e-6 else 0
                a = (e[0] + dx * k, e[1] + dy * k)
            else:                                               # brace, cleat, block: its centre of mass
                a = cm
            groups[side].append([None, a, LET[o.Name]])
        def cross(a1, a2, b1, b2):
            def o_(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            return o_(a1, a2, b1) * o_(a1, a2, b2) < 0 and o_(b1, b2, a1) * o_(b1, b2, a2) < 0
        for side, grp in groups.items():
            if not grp: continue
            along = 1 if side in ("left", "right") else 0
            grp.sort(key=lambda t: t[1][along])
            pos = [t[1][along] for t in grp]
            wid = [pitch + (1.5 if len(t[2]) > 1 else 0) for t in grp]
            for _ in range(200):
                moved = False
                for i in range(len(pos) - 1):
                    need = (wid[i] + wid[i + 1]) / 2 - (pos[i + 1] - pos[i])
                    if need > 0.01: pos[i] -= need / 2; pos[i + 1] += need / 2; moved = True
                if not moved: break
            bp = lambda i: (col[side], pos[i]) if along else (pos[i], col[side])
            order = list(range(len(grp)))                    # balloon slot -> item
            for _ in range(60):
                done = True
                for i in range(len(grp)):
                    for j in range(i + 1, len(grp)):
                        if cross(grp[order[i]][1], bp(i), grp[order[j]][1], bp(j)):
                            order[i], order[j] = order[j], order[i]; done = False
                if done: break
            # a leader must not run through dimension text: slide its balloon along the side to the nearest free spot
            labs = self.labs.get(v.Name, [])
            def hits(a, b):
                for k in range(1, 40):
                    t = k / 40; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
                    if any(r[0] - 0.6 < x < r[1] + 0.6 and r[2] - 0.6 < y < r[3] + 0.6 for r in labs): return True
                return False
            for slot in range(len(order)):
                a = grp[order[slot]][1]
                if not hits(a, bp(slot)): continue
                base = pos[slot]
                for dd in sorted([x * 0.5 for x in range(-60, 61)], key=abs):
                    q = base + dd
                    if any(abs(q - pos[j]) < wid[j] - 0.5 for j in range(len(pos)) if j != slot): continue
                    pos[slot] = q
                    if not hits(a, bp(slot)): break
                else:
                    pos[slot] = base
            for slot, it in enumerate(order):
                (u, w), text = grp[it][1], grp[it][2]
                b = self.d.addObject("TechDraw::DrawViewBalloon", "Balloon"); self.page.addView(b)
                b.SourceView = v; b.Text = text; b.BubbleShape = "Circular"
                b.OriginX, b.OriginY = u / s, w / s
                x, y = bp(slot)
                b.X, b.Y = x / s, y / s
                try: b.EndType = "Filled Dot"
                except Exception:
                    try: b.EndType = "DOT"
                    except Exception: pass
                if App.GuiUp:
                    try: b.ViewObject.Fontsize = BAL_FS
                    except Exception: pass

    def floor_ref(self, v, x_world_pts):
        """cosmetic floor line under a view (when the parts don't reach the floor) + vertices to dimension from"""
        z = FLOOR * IN
        xd = v.XDirection
        pts = [V(p.x, p.y, z) for p in x_world_pts]
        v.makeCosmeticLine3D(pts[0], pts[-1], 4, 0.25)        # style 4: dash-dot (reference line)
        for p in pts: self.cvert(v, p)
        self.refresh(v)
        return pts

    def hole_dims(self, v, hl):
        """locate marked holes across the view: the holes through one part at one height form a chain from the part's
        nearer end, its line just above the part (heights: hole_heights())"""
        (xd, yd, du, dv), _, _ = self.meta[v.Name]
        s = v.Scale
        rows = {}
        for c, o in hl:
            rows.setdefault((o.Name, round(c.dot(yd) / IN * 4)), [o, []])[1].append(c)
        for o, cs in rows.values():
            pts = [q.Point for q in o.Shape.Vertexes]
            us = [p.dot(xd) for p in pts]; ws = [p.dot(yd) for p in pts]
            cus = sorted(c.dot(xd) for c in cs)
            e = min(us) if cus[0] - min(us) <= max(us) - cus[-1] else max(us)
            cs = sorted(cs, key=lambda c: abs(c.dot(xd) - e))
            w0 = cs[0].dot(yd)
            P0 = min([p for p in pts if abs(p.dot(xd) - e) < 0.5], key=lambda p: abs(p.dot(yd) - w0))
            tall = max(ws) - min(ws) > 2 * (max(us) - min(us))
            top = ((w0 if tall else max(ws)) + dv) * s          # a post: just above the hole; a rail: above the rail
            if tall and all(abs(c.dot(xd) - (min(us) + max(us)) / 2) < IN / 16 for c in cs):
                continue                                     # on the post's centreline (noted)
            chain = [P0] + cs
            self.row(v, [(self.vidx(v, a), self.vidx(v, b)) for a, b in zip(chain, chain[1:])], "DistanceX", top + 3.5)

    def text(self, lines, left, top, size=NOTE_FS):
        lines = [l for l in lines if l is not None]
        a = self.d.addObject("TechDraw::DrawViewAnnotation", "Note"); self.page.addView(a)
        a.Text = lines; a.TextSize = size
        lines = [re.sub(r"^ +", lambda m_: "\u00a0" * len(m_.group(0)), l) for l in lines]     # keep hanging indents
        w = max(len(l) for l in lines) * size * 0.56; h = len(lines) * size * 2.3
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
        sv.ScaleType = "Custom"; sv.Scale = TABLE_SCALE
        W, H = sum(colw) * TABLE_SCALE, rowh * len(rows) * TABLE_SCALE
        sv.X = left + W / 2; sv.Y = top - H / 2
        return W, H


class KeepPage(Page):
    """an existing data page (09, 10) refreshed in place: tables get new cell contents, notes new text; the page, its
    views and every position and size stay as they are (they may have been arranged by hand)."""
    def __init__(self, d, name, title):
        self.d, self.name, self.meta, self.occ, self.labs = d, name, {}, {}, {}
        self.page = [o for o in d.Objects if o.TypeId == "TechDraw::DrawPage" and o.Label[:3] == name[:3]][0]

    def table(self, key, rows, colw, left, top, size=2.3, rowh=3.6):
        lbl = f"Table {self.name.split()[0]} {key}"
        sh = [o for o in self.d.Objects if o.Label == lbl and o.TypeId == "Spreadsheet::Sheet"]
        sv = [v for v in self.page.Views if v.TypeId == "TechDraw::DrawViewSpreadsheet" and sh and v.Source == sh[0]]
        if not sh or not sv:
            return Page.table(self, key, rows, colw, left, top, size, rowh)
        sh = sh[0]
        cols = "ABCDEFGHIJ"[:len(colw)]
        widths = {c: sh.getColumnWidth(c) for c in cols}          # keep the table's look as it is
        rh = sh.getRowHeight("2") if rows[1:] else sh.getRowHeight("1")
        for r in range(1, 400):                                    # clear the contents only (clearAll drops formats)
            for c in cols:
                try: sh.clear(f"{c}{r}")
                except Exception: pass
        for r, row in enumerate(rows, 1):
            for c, val in zip(cols, row):
                sh.set(f"{c}{r}", "'" + str(val))
            if r > 1: sh.setRowHeight(str(r), rh)
        for c in cols: sh.setColumnWidth(c, widths[c])
        sh.setStyle(f"A1:{cols[-1]}1", "bold")
        sv[0].CellEnd = f"{cols[-1]}{len(rows)}"
        self.d.recompute()
        return sum(colw) * sv[0].Scale, rowh * len(rows) * sv[0].Scale

    def text(self, lines, left, top, size=NOTE_FS):
        lines = [l for l in lines if l is not None]
        key = lines[0].split()[0] if lines and lines[0].split() else ""
        old = [a for a in self.page.Views if a.TypeId == "TechDraw::DrawViewAnnotation" and a.Text
               and a.Text[0].split() and a.Text[0].split()[0] == key]
        if not old:
            return Page.text(self, lines, left, top, size)
        old[0].Text = lines
        return old[0]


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


# --------------------------------------------------------------------------------------------------- pages
def page_assembly(d):
    P = Page(d, "01 Assembly", "Assembly - all wooden parts")
    src = parts(d); s = 1 / 24
    bench = [o for o in src if o.Level not in ("accdesk", "top3")]
    views = {}
    for key, dr, xd, pos, cap in (("front", V(0, -1, 0), V(1, 0, 0), (100, 100), "Front"),
                                  ("top", V(0, 0, 1), V(1, 0, 0), (100, 205), "Top"),
                                  ("right", V(1, 0, 0), V(0, 1, 0), (213, 102.5), "Right"),
                                  ("iso", V(1, -1, 1).normalize(), V(1, 1, 0).normalize(), (345, 185), "Isometric")):
        views[key] = P.view(src, dr, xd, s, pos[0], pos[1], cap + " 1:24")
    def ext(objs):
        bb = [bbin(o) for o in objs]
        return (min(b[0] for b in bb), max(b[3] for b in bb), min(b[1] for b in bb), max(b[4] for b in bb),
                min(b[2] for b in bb), max(b[5] for b in bb))
    x0, x1, y0, y1, z0, z1 = ext(src)
    bx0, bx1, by0, by1, bz0, bz1 = ext(bench)
    f = views["front"]
    P.chain(f, "DistanceX", "above", only=[V(x0 * IN, y0 * IN, z1 * IN), V(x1 * IN, y0 * IN, z1 * IN)], omit=False)
    t1 = max(o.Shape.BoundBox.ZMax for o in src if o.Level == "top1") / IN
    t2 = max(o.Shape.BoundBox.ZMax for o in src if o.Level == "top2") / IN
    P.chain(f, "DistanceY", "left", only=[V(x0 * IN, y0 * IN, z * IN) for z in (z0, t1, z1)], omit=False)
    # depth: with the accessory desk (outer row) and the bench alone (inner row)
    def corner_pts(objs, ys):
        out = []
        for o in objs:
            b = bbin(o)
            for y in (b[1], b[4]):
                if any(abs(y - t) < 1e-3 for t in ys): out.append(V(b[0] * IN, y * IN, b[5] * IN))
        return out
    t = views["top"]
    P.fdim(t, (x0, y1, z1), (x1, y1, z1), "DistanceX", t.Scale * P.box(t)[3] + 9)   # overall width, top view
    P.chain(t, "DistanceY", "left", only=corner_pts(bench, (by0, by1)), rows_out=0)
    P.chain(t, "DistanceY", "left", only=corner_pts(src, (y0, y1)), rows_out=1)
    r = views["right"]
    P.chain(r, "DistanceX", "above", only=corner_pts(bench, (by0, by1)), rows_out=0)
    P.chain(r, "DistanceX", "above", only=corner_pts(src, (y0, y1)), rows_out=1)
    P.text(["Third-angle projection, scale 1:24.",
            f"Footprint without the accessory desk: {frac(bx1 - bx0)} x {frac(by1 - by0)};",
            f"with it: {frac(x1 - x0)} x {frac(y1 - y0)} (the desk sticks out {frac(by0 - y0)} at the front).",
            f"Level-1 top {frac(aff(t1))}, level-2 top {frac(aff(t2))} above the floor, drawn with 3/4\" plywood;",
            "3/4\" nominal sheets (23/32\" actual) sit 1/32\" lower.",
            "Heights assume the leveling feet screwed fully in.",
            "Part letters: sheets 02-08 and the cut list (sheet 09).",
            "Hardware: sheet 10."], 280, 114)
    return P


class BB:
    """bounding box of a part in inches: .x0 .x1 .y0 .y1 .z0 .z1"""
    def __init__(self, o):
        self.x0, self.y0, self.z0, self.x1, self.y1, self.z1 = bbin(o)


# Plan-view dimensions, as marked up by hand on the drawings (Dec 2026): only the clear gaps between parallel members
# and the 1" hanger insets from the leg-mount ends; the member table locates everything else. Each entry:
# (kind, points(b) -> ((x, y), (x, y)) in inches, dimension line at (world inches: y for DistanceX, x for DistanceY),
#  text at (world inches along the line)). b[short label] -> BB. "Distance" (aligned): the last two are the label's x, y.
PLAN_DIMS = {
    "frame1": [
        ("DistanceX", lambda b: ((b["Wing B Brace"].x1, b["Wing B Brace"].y1), (b["Outer Rail Y"].x0, b["Wing B Brace"].y1)), -22.52, 51.61),
        ("DistanceX", lambda b: ((b["Outer Rail Y"].x1, b["Leg 2 Mount"].y1), (b["Leg 2 Mount"].x1, b["Leg 2 Mount"].y1)), -48.97, 55.53),
        ("DistanceX", lambda b: ((b["Inner Rail Y"].x0, b["Leg 2 Mount"].y1), (b["Leg 2 Mount"].x0, b["Leg 2 Mount"].y1)), -48.97, 36.82),
        ("DistanceY", lambda b: ((b["Outer Rail Y"].x0, b["Leg 2 Mount"].y1), (b["Outer Rail Y"].x0, b["Wing B Joist 1"].y0)), 54.21, -36.36),
        ("DistanceY", lambda b: ((b["Outer Rail Y"].x0, b["Wing B Joist 3"].y1), (b["Outer Rail Y"].x0, b["Wing B Joist 2"].y0)), 52.74, -10.23),
        ("DistanceY", lambda b: ((b["Outer Rail Y"].x0, b["Wing B Joist 2"].y1), (b["Outer Rail Y"].x0, b["Back Rail"].y0)), 52.74, 0.11),
        ("DistanceY", lambda b: ((b["Leg 1 Mount"].x1, b["Back Rail"].y1), (b["Leg 1 Mount"].x1, b["Leg 1 Mount"].y1)), -33.48, 17.03),
        ("DistanceY", lambda b: ((b["Leg 1 Mount"].x1, b["Front Rail"].y0), (b["Leg 1 Mount"].x1, b["Leg 1 Mount"].y0)), -34.19, -11.79),
        ("DistanceY", lambda b: ((b["Leg 1 Mount"].x1, b["Front Rail"].y1), (b["Leg 1 Mount"].x1, b["Center Rail X"].y0)), -19.87, -6.64),
        ("DistanceY", lambda b: ((b["Leg 1 Mount"].x1, b["Center Rail X"].y1), (b["Leg 1 Mount"].x1, b["Back Rail Sister"].y0)), -19.87, 5.88),
        ("DistanceX", lambda b: ((b["Back Rail Sister"].x0, b["Back Rail Sister"].y0), (b["Inner Rail Y"].x0, b["Inner Rail Y"].y1)), 5.31, 10.97),
        # squareness check: across the frame, front-left corner of one leg mount to the other's (label at x, y)
        ("Distance", lambda b: ((b["Leg 1 Mount"].x0, b["Leg 1 Mount"].y0), (b["Leg 2 Mount"].x0, b["Leg 2 Mount"].y0)), None, None),
    ],
    "frame2": [
        ("DistanceY", lambda b: ((b["Leg 1 Mount"].x1, b["Back Rail"].y1), (b["Leg 1 Mount"].x1, b["Leg 1 Mount"].y1)), -33.05, 11.36),
        ("DistanceY", lambda b: ((b["Leg 1 Mount"].x1, b["Front Rail"].y0), (b["Leg 1 Mount"].x1, b["Leg 1 Mount"].y0)), -33.05, -3.15),
        ("DistanceX", lambda b: ((b["Outer Rail Y"].x1, b["Leg 2 Mount"].y1), (b["Leg 2 Mount"].x1, b["Leg 2 Mount"].y1)), -46.99, 56.33),
        ("DistanceX", lambda b: ((b["Inner Rail Y"].x0, b["Leg 2 Mount"].y1), (b["Leg 2 Mount"].x0, b["Leg 2 Mount"].y1)), -46.99, 42.73),
        # the seam block under the 2A / 2B plywood joint: back rail to the block (it sits against the inner rail)
        ("DistanceY", lambda b: ((b["Seam Cleat"].x0, b["Back Rail"].y0), (b["Seam Cleat"].x0, b["Seam Cleat"].y1)),
         lambda b: b["Seam Cleat"].x0 - 6, lambda b: (b["Back Rail"].y0 + b["Seam Cleat"].y1) / 2),
    ],
}


def plan_page(d, name, title, groups, ztop):
    P = Page(d, name, title)
    lvl = groups[0]
    inlvl = lambda o: ztop - 3.6 <= bbin(o)[5] <= ztop + 0.01
    src = parts(d, lambda o: o.Level in groups and inlvl(o))
    # the corner post (sheet 05) and, at level 1, its truss horizontals are drawn with the framing: they sit in the
    # corner the rails close on. The leg ladders are not (sheet 04).
    corner = parts(d, lambda o: o.Level == "corner" and (("Post" in o.Label and lvl != "frame1") or ("Horizontal" in o.Label and inlvl(o))))
    post = parts(d, lambda o: o.Level == "corner" and "Post" in o.Label)   # not drawn on frame 1, named in the notes
    ply = parts(d, lambda o: o.Level == ("top1" if lvl == "frame1" else "top2"))
    s = 1 / 12
    allsrc = src + corner
    w, h = extent(allsrc, V(0, 0, 1), V(1, 0, 0))
    cx, cy = 58 + w * s / 2, 222 - h * s / 2
    v = P.view(allsrc, V(0, 0, 1), V(1, 0, 0), s, cx, cy, f"{title} from above, 1:12", cap_drop=24)
    bb = {o.Name: bbin(o) for o in src}
    z = max(b[5] for b in bb.values())
    short = {re.sub(r"^Frame \d ", "", o.Label): BB(o) for o in src}
    for kind, pts, at, along in PLAN_DIMS.get(lvl, []):
        try:
            p1, p2 = pts(short)
            at, along = (at(short) if callable(at) else at), (along(short) if callable(along) else along)
        except KeyError: continue                    # a member was renamed / removed: skip its dimension
        if kind == "Distance":
            q1, q2 = V(p1[0] * IN, p1[1] * IN, z * IN), V(p2[0] * IN, p2[1] * IN, z * IN)
            lab = None if at is None else tuple(c * s for c in P.proj(v, V(at * IN, along * IN, 0)))
            P.vdim(v, q1, q2, lab)
            continue
        if kind == "DistanceX":
            pos = (P.proj(v, V(0, at * IN, 0))[1]) * s; al = P.proj(v, V(along * IN, 0, 0))[0] * s
        else:
            pos = (P.proj(v, V(at * IN, 0, 0))[0]) * s; al = P.proj(v, V(0, along * IN, 0))[1] * s
        P.fdim(v, (*p1, z), (*p2, z), kind, pos, al)
    # plywood outline (dashed): where the panel edges and seams fall on the framing
    seen = set()
    for o in ply:
        b = BB(o)
        for a, c in (((b.x0, b.y0), (b.x1, b.y0)), ((b.x1, b.y0), (b.x1, b.y1)), ((b.x1, b.y1), (b.x0, b.y1)), ((b.x0, b.y1), (b.x0, b.y0))):
            k = tuple(sorted((tuple(round(q, 2) for q in a), tuple(round(q, 2) for q in c))))
            if k in seen: continue
            seen.add(k)
            try: v.makeCosmeticLine3D(V(a[0] * IN, a[1] * IN, z * IN), V(c[0] * IN, c[1] * IN, z * IN), 2, 0.18)
            except Exception: pass
    P.callouts(v, src + corner)
    back = [o for o in src if o.Label.endswith("Back Rail")]; outer = [o for o in src if o.Label.endswith("Outer Rail Y")]
    L = lambda objs: LET.get(objs[0].Name, "?") if objs else "?"
    hz = [o for o in corner if "Horizontal" in o.Label]
    mounts = [o for o in src if "Mount" in o.Label]
    rails = [o for o in src if o not in mounts]
    tops = sorted({round(aff(bb[o.Name][5]), 3) for o in rails})
    P.text(["NOTES",
            "1. Part letters: cut list, sheet 09.",
            f"2. Tops of all rails and joists flush at {', '.join(frac(t) for t in tops)} above the floor",
            "    (leveling feet screwed fully in). The leg mounts' bevels: sheet 07.",
            "3. Dimensions are clear gaps between members and the insets at the leg",
            "    mounts that leave room for the face-mount joist hangers.",
            "4. Check the frame square by the diagonal before fixing the plywood." if lvl == "frame1" else None,
            f"{'5' if lvl == 'frame1' else '4'}. Corner post {L(post)} (sheet 05{', not drawn here' if lvl == 'frame1' else ''}): tight in the corner",
            f"    against back rail {L(back)} and outer rail {L(outer)}." + (f" Truss horizontals {', '.join(LET.get(o.Name, '') for o in hz)} continue the" if hz else ""),
            "    back sister and run toward the front along the outer rail." if hz else None,
            f"{'6' if lvl == 'frame1' else '5'}. Dashed: plywood panel edges and seams (sheet 08).",
            ("    Seam block " + ", ".join(LET.get(o.Name, "") for o in src if "Seam" in o.Label) + " (under the seam) sits against the inner rail.") if any("Seam" in o.Label for o in src) else None,
            f"{'7' if lvl == 'frame1' else '6'}. Leg ladders (sheet 04) bolt to the leg mounts' outside faces."], 292, 244)
    return P


def height_chain(P, v, objs, side, extra=(), rows_out=0, overall=True):
    """heights above the floor: one chain through the bottoms and tops of `objs` (+ extra world points), at the floor
    side of the view"""
    pts = list(extra)
    for o in objs:
        b = o.Shape.BoundBox
        pts += [V(b.XMin, b.YMin, b.ZMin), V(b.XMin, b.YMin, b.ZMax), V(b.XMax, b.YMax, b.ZMin), V(b.XMax, b.YMax, b.ZMax),
                V(b.XMin, b.YMax, b.ZMin), V(b.XMin, b.YMax, b.ZMax), V(b.XMax, b.YMin, b.ZMin), V(b.XMax, b.YMin, b.ZMax)]
    return P.chain(v, "DistanceY", side, only=pts, rows_out=rows_out, overall=overall, min_gap=0.4)


def hole_heights(P, v, hl):
    """heights of the holes in posts / uprights, from the part's bottom end (where you measure from when drilling):
    a chain next to the part, on its side toward the middle of the view. Holes in rails are at mid-depth (noted)."""
    (xd, yd, du, dv), _, _ = P.meta[v.Name]
    s = v.Scale
    lo_u, hi_u, _, _ = P.box(v)
    mid = (lo_u + hi_u) / 2
    by = {}
    for c, o in hl:
        by.setdefault(o.Name, [o, []])[1].append(c)
    for o, cs in by.values():
        pts = [q.Point for q in o.Shape.Vertexes]
        us = [p.dot(xd) + du for p in pts]; ws = [p.dot(yd) for p in pts]
        if max(ws) - min(ws) < 2 * (max(us) - min(us)): continue        # not a post: mid-depth holes
        inner = max(us) if abs(max(us) - mid) < abs(min(us) - mid) else min(us)
        sgn = 1 if inner == max(us) else -1
        P0 = min([p for p in pts if abs(p.dot(xd) + du - inner) < 0.5], key=lambda p: p.dot(yd))
        chain = [P0] + sorted(cs, key=lambda c: c.dot(yd))
        P.row(v, [(P.vidx(v, a), P.vidx(v, b)) for a, b in zip(chain, chain[1:])], "DistanceY", inner * s + sgn * 6)


def ladder_page_view(P, d, grp, dr, xd, x, top, cap, s, side_dir, side_xd, sx, hole_side):
    """outside elevation of one leg ladder + its side view (shows the cleats on the inner face)"""
    w, h = extent(grp, dr, xd)
    v = P.view(grp, dr, xd, s, x, top - h * s / 2, cap + " - outside elevation, 1:12", cap_drop=2 * ROW + 6)
    posts = [o for o in grp if "Post" in o.Label]
    frame = [o for o in grp if "Cleat" not in o.Label and "Brace" not in o.Label]
    hl = P.holes(v, grp)
    P.hole_dims(v, hl)
    pb = min(posts, key=lambda o: o.Shape.BoundBox.ZMin).Shape.BoundBox
    floor_pt = V(pb.XMin, pb.YMin, pb.ZMin)
    height_chain(P, v, frame, "left" if hole_side == "right" else "right")
    hole_heights(P, v, hl)
    pp = []
    for o in posts:
        b = o.Shape.BoundBox
        pp += [V(b.XMin, b.YMin, b.ZMin), V(b.XMax, b.YMax, b.ZMin)]
    P.chain(v, "DistanceX", "below", only=pp)
    st = [o for o in grp if "Shelf Stretcher" in o.Label]
    if st:
        sb = st[0].Shape.BoundBox
        P.chain(v, "DistanceX", "above", only=[q.Point for q in st[0].Shape.Vertexes if abs(q.Point.z - sb.ZMax) < 0.5])
    P.callouts(v, [o for o in grp if "Cleat" not in o.Label], sides=("left", "right"))
    # side view: the cleats on the inner face, located by their high (inner) edge
    w2, h2 = extent(grp, side_dir, side_xd)
    v2 = P.view(grp, side_dir, side_xd, s, sx, top - h2 * s / 2, cap + " - side, 1:12", cap_drop=2 * ROW + 6)
    cl = [o for o in grp if "Cleat" in o.Label]
    tops = [max(o.Shape.Vertexes, key=lambda q: (q.Point.z, q.Point.dot(side_xd))).Point for o in cl]
    P.chain(v2, "DistanceY", "left", only=[floor_pt] + tops, overall=False)
    P.callouts(v2, cl, sides=("right",))
    return v, v2


def page_legs(d):
    P = Page(d, "04 Legs", "Leg ladders")
    s = 1 / 12
    l1, l2 = (parts(d, lambda o, g=g: o.Level == g) for g in ("leg1", "leg2"))
    ladder_page_view(P, d, l1, V(-1, 0, 0), V(0, -1, 0), 96, 238, "Leg 1", s, V(0, -1, 0), V(1, 0, 0), 182, "right")
    ladder_page_view(P, d, l2, V(0, -1, 0), V(1, 0, 0), 291, 238, "Leg 2", s, V(1, 0, 0), V(0, 1, 0), 387, "left")
    P.text(["NOTES",
            "1. Part letters: cut list, sheet 09. Heights are above the floor (feet screwed fully in).",
            "2. Bolt holes 25/64\" (3/8\" bolts): through the stretchers at mid-depth, located from the",
            "    stretcher end; desk-mount holes on the post centrelines, from the post's bottom end.",
            "3. Lay the two posts flat, outside face down. Glue + screw the upper and lower stretchers",
            "    between them (pocket screws, 2 per end); check square by equal diagonals.",
            "4. Shelf stretcher: against the tall post's inner edge, flush with its top (2 pocket screws).",
            "5. Shelf brace: 45 deg both ends (sheet 07), under the shelf stretcher's free end.",
            "6. Cleats (side views, sheet 07): glue + 4 screws each to the inner face, bevel up, sloping",
            "    toward the ladder; heights to the high (inner) edge. L1 cleats run the full ladder",
            "    width; L2 cleats start flush with the tall post's outside edge."], 24, 80, size=2.3)
    return P


def page_accdesk(d):
    P = Page(d, "06 Accessory desk", "Accessory desk mount (bolt-on, Leg 2)")
    src = parts(d, lambda o: o.Level in ("accdesk", "top3"))
    if not src: return P
    s = 1 / 8
    for dr, xd, x, cap in ((V(1, 0, 0), V(0, 1, 0), 92, "Side, from the right"), (V(0, -1, 0), V(1, 0, 0), 214, "Front")):
        w, h = extent(src, dr, xd)
        bot = min(o.Shape.BoundBox.ZMin for o in src) / IN
        hh = h * s + (bot - FLOOR) * IN * s                      # the floor line is drawn below the parts
        v = P.view(src, dr, xd, s, x, 236 - h * s / 2, cap + ", 1:8", cap_drop=(bot - FLOOR) * IN * s + ROW + 2)
        us = [q.Point for o in src for q in o.Shape.Vertexes]
        lo = min(us, key=lambda p: p.dot(xd)); hi = max(us, key=lambda p: p.dot(xd))
        fl = P.floor_ref(v, [lo, hi])
        P.chain(v, "DistanceX", "above", min_gap=0.5)
        if dr.x:
            height_chain(P, v, src, "left", extra=[fl[0]])
        else:
            hl = P.holes(v, src)
            P.hole_dims(v, hl)
            hole_heights(P, v, hl)
            P.callouts(v, src, sides=("left", "right"))
    posts = parts(d, lambda o: o.Level == "leg2" and "Post" in o.Label)
    place = []
    for o in src:
        if "Upright" not in o.Label: continue
        ob = o.Shape.BoundBox
        pst = min(posts, key=lambda p_: abs(p_.Shape.BoundBox.Center.x - ob.Center.x))
        pb = pst.Shape.BoundBox
        place.append(f"{LET.get(o.Name, '')}: {frac((ob.XMin - pb.XMin) / IN)} in from {LET.get(pst.Name, '')} {pst.Label}'s left face")
    P.text(["NOTES",
            "1. Part letters: cut list, sheet 09. Heights are above the floor",
            "    (dash-dot line).",
            "2. Both brackets bolt to the Leg 2 posts' front faces, 2 x 3/8\"-16 x 5\"",
            "    bolts each: heads inside the bench, tee-nuts in the uprights.",
            "    Nothing is glued to the leg. Holes 25/64\" on the upright",
            "    centrelines, located from the upright's bottom end.",
            "3. Uprights on the posts' front faces:",
            *["    " + t + ";" for t in place],
            "4. Arms sit on the uprights' square-cut ends: glue + 2 x #10 x 3\"",
            "    screws down through the arm into each upright.",
            "5. Braces: 45 deg both ends (sheet 07), glue + 2 screws per end.",
            "6. 1x2 apron glued and screwed under the front edge.",
            "7. Top: 1/2\" ply, flush with the apron front, 1/16\" short of the",
            "    posts; screwed down to both arms (ties the brackets sideways).",
            "8. Remove the desk before taking Leg 2 off.",
            "    Checks: docs/calc/results_accessory_desk.md."], 300, 244, size=2.4)
    return P


def page_corner(d):
    P = Page(d, "05 Corner post", "Corner post assembly")
    src = parts(d, lambda o: o.Level == "corner")
    if not src: return P
    s = 1 / 12
    post = [o for o in src if "Post" in o.Label][0]
    pb = post.Shape.BoundBox
    floor_pt = V(pb.XMin, pb.YMin, pb.ZMin)
    # each elevation shows the post and one truss only, seen from the side where that truss is not behind the other one
    specs = [(V(0, 1, 0), V(-1, 0, 0), 72, "From behind (truss X)", lambda o: "Y " not in o.Label and "Outer" not in o.Label),
             (V(1, 0, 0), V(0, 1, 0), 196, "From the right, outside (truss Y)", lambda o: "X " not in o.Label and "Back" not in o.Label)]
    for dr, xd, x, cap, sel in specs:
        one = [o for o in src if sel(o)]
        w, h = extent(one, dr, xd)
        v = P.view(one, dr, xd, s, x, 236 - h * s / 2, cap + ", 1:12", cap_drop=ROW + 4)
        hl = P.holes(v, one)
        P.hole_dims(v, hl)
        hz = [o for o in one if "Horizontal" in o.Label]
        hpts = [V(pb.XMin, pb.YMin, pb.ZMax), V(pb.XMax, pb.YMax, pb.ZMax), V(pb.XMin, pb.YMax, pb.ZMax), V(pb.XMax, pb.YMin, pb.ZMax)]
        for o in hz:
            hpts += [q.Point for q in o.Shape.Vertexes]
        P.chain(v, "DistanceX", "above", only=hpts, overall=False)
        cl = [o for o in one if "Cleat" in o.Label]
        cpts = [q.Point for o in cl for q in o.Shape.Vertexes]
        P.chain(v, "DistanceX", "below", only=cpts + [V(pb.XMin, pb.YMin, pb.ZMin), V(pb.XMax, pb.YMax, pb.ZMin)], overall=False)
        height_chain(P, v, [post] + cl + hz, "left", extra=[c for c, _ in hl if post.Shape.BoundBox.isInside(c)])
        P.callouts(v, one, sides=("right",))
    # top view + iso
    w, h = extent(src, V(0, 0, 1), V(1, 0, 0))
    vt = P.view(src, V(0, 0, 1), V(1, 0, 0), s, 330, 228 - h * s / 2, "From above, 1:12")
    P.chain(vt, "DistanceX", "above", only=[V(pb.XMin, pb.YMax, pb.ZMax), V(pb.XMax, pb.YMax, pb.ZMax)] +
            [V(o.Shape.BoundBox.XMin, o.Shape.BoundBox.YMax, 0) for o in src if "X " in o.Label or "Back" in o.Label], overall=True)
    P.chain(vt, "DistanceY", "right", only=[V(pb.XMax, pb.YMin, pb.ZMax), V(pb.XMax, pb.YMax, pb.ZMax)] +
            [V(o.Shape.BoundBox.XMax, o.Shape.BoundBox.YMin, 0) for o in src if "Y " in o.Label or "Outer" in o.Label], overall=True)
    vi = P.view(src, V(-1, -1, 1).normalize(), V(1, -1, 0).normalize(), 1 / 16, 322, 128, "Isometric, 1:16")
    P.text(["NOTES",
            "1. Part letters: cut list, sheet 09. Heights are above the floor.",
            "2. The post stands on a leveling foot; its top is 1/2\" under the level-2 plywood.",
            "3. Bolt holes 25/64\" (3/8\" bolts), drilled through the post from the rails at assembly;",
            "    the pairs at each level are offset 1\" in height so the crossing bolts clear.",
            "4. One glued + screwed assembly (#10 x 3\" structural screws), built flat on a bench:",
            "    cleats to the post (2 each), braces to the cleats (2), brace plumb ends to the",
            "    post (2), horizontals to the braces and to the post (2 each).",
            "5. Truss angles and cut lengths: sheet 07."], 24, 76, size=2.4)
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
    P = Page(d, "08 Plywood", "Plywood panels")
    tops = sorted(parts(d, lambda o: o.Level.startswith("top")), key=lambda o: o.Label)
    s = 1 / 24
    items = []
    for o in sorted(tops, key=lambda o: -extent([o], V(0, 0, 1), V(1, 0, 0))[1]):
        w, h = extent([o], V(0, 0, 1), V(1, 0, 0))
        cap = f"{LET.get(o.Name, '')}: {o.Label} 1:24"
        items.append((o.Name, w * s + 34, h * s + 30, o, w, h, cap))
    pos = pack([(k, W, H) for k, W, H, *_ in items], (22, 20, 262, 252), keepout=(150, 0, 432, 128))
    fixed = {"Table 1 A": (86, 221), "Table 2 A": (208, 229), "Table 2 B": (47, 140), "Accessory Desk": (110, 160),
             "Table 1 B": (110, 108), "Table 1 C": (110, 58)}     # hand layout; detail A bottom right, diagram top right
    if all(o.Label in fixed for *_, o, w, h, cap in items):
        pos = {k: fixed[o.Label] for k, W, H, o, w, h, cap in items}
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
        im.ImageFile = img; im.X = 341; im.Y = 182
        try: im.Scale = 0.84                     # 1560 x 1690 px renders ~148 mm wide at scale 1
        except Exception: pass
    P.text(["Face grain runs along each panel's long side.", "Sheet 1 = level 1 (1A, 1B, 1C), sheet 2 = level 2 (2A, 2B).",
            "Corner-post hole: 1/32 - 3/32 clear of the post all round",
            "(edges on the 1/16 grid; dimensioned at the hole).",
            "Cutting diagram from docs/calc/cut_sheets.py, 1/8\" kerf."], 272, 108)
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
        dv.X, dv.Y = 206, 104
        P.d.recompute(); wait(dv)
        vs = vertices(dv)
        if not vs: return None
        # map world -> detail coordinates: same axes as the base view, shifted so the anchor is the origin
        (xd, yd, du, dvv), _, _ = P.meta[v.Name]
        P.meta[dv.Name] = ((xd, yd, du - (au - ou) - ou, dvv - (aw - ow) - ow), vs, v.Source)
        c = P.d.addObject("TechDraw::DrawViewAnnotation", "Caption"); P.page.addView(c)
        c.Text = [f"Detail A: corner-post hole in {LET.get(o.Name, '')} {o.Label}, 1:4"]; c.TextSize = CAP_FS
        c.X, c.Y = 206, 104 - r * scale - 7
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


BOARD_COLW = [10, 32]                     # board list: letter, part (mm, before TABLE_SCALE)
BOARD_ROWH = 3.6


def board_rows(d, page, only=None):
    """[["Board", "Part"], [letter, part label], ...] for the wooden parts drawn on a page (optionally only those whose
    label contains `only`), in letter order"""
    objs = {}
    for v in page.Views:
        if v.TypeId in ("TechDraw::DrawViewPart", "TechDraw::DrawViewDetail"):
            for s in v.Source:
                if hasattr(s, "WoodPart") and (only is None or only in s.Label): objs[s.Name] = s
    rows = sorted(objs.values(), key=lambda o: (len(LET.get(o.Name, "")), LET.get(o.Name, "")))
    return [["Board", "Part"]] + [[LET.get(o.Name, ""), o.Label] for o in rows]


def add_board_list(d, page, key, left, top, only=None, size=None):
    """a "Board / Part" table on a page (sheet "Table <nn> <key>"), top-left corner at (left, top) page mm"""
    rows = board_rows(d, page, only)
    lbl = f"Table {page.Label.split()[0]} {key}"
    sh = d.addObject("Spreadsheet::Sheet", "Tbl"); sh.Label = lbl
    for r, row in enumerate(rows, 1):
        for c, val in zip("AB", row):
            sh.set(f"{c}{r}", "'" + str(val))
        sh.setRowHeight(str(r), int(round(BOARD_ROWH / 0.26458)))
    for c, w in zip("AB", BOARD_COLW):
        sh.setColumnWidth(c, int(round(w / 0.26458)))
    sh.setStyle("A1:B1", "bold")
    d.recompute()
    ref = [v for v in d.Objects if v.TypeId == "TechDraw::DrawViewSpreadsheet"]
    sv = d.addObject("TechDraw::DrawViewSpreadsheet", "TblView"); page.addView(sv)
    sv.Source = sh; sv.CellStart = "A1"; sv.CellEnd = f"B{len(rows)}"
    sv.TextSize = size or (ref[0].TextSize if ref else 2.3 * 3.5)
    if ref: sv.Font = ref[0].Font
    sv.ScaleType = "Custom"; sv.Scale = TABLE_SCALE
    W, H = sum(BOARD_COLW) * TABLE_SCALE, BOARD_ROWH * len(rows) * TABLE_SCALE
    sv.X = left + W / 2; sv.Y = top - H / 2
    d.recompute()
    return sv


def refresh_board_lists(d):
    """update every board list in place (contents only) from the parts now drawn on its page"""
    for sh in [o for o in d.Objects if o.TypeId == "Spreadsheet::Sheet" and re.match(r"Table \d\d boards", o.Label)]:
        page = [p for p in d.Objects if p.TypeId == "TechDraw::DrawPage" and p.Label[:2] == sh.Label.split()[1]]
        sv = [v for v in d.Objects if v.TypeId == "TechDraw::DrawViewSpreadsheet" and v.Source == sh]
        if not page or not sv: continue
        only = {"boards leg1": "Leg 1", "boards leg2": "Leg 2"}.get(" ".join(sh.Label.split()[2:]))
        rows = board_rows(d, page[0], only)
        rh = sh.getRowHeight("2") if rows[1:] else sh.getRowHeight("1")
        for r in range(1, 200):
            for c in "AB":
                try: sh.clear(f"{c}{r}")
                except Exception: pass
        for r, row in enumerate(rows, 1):
            for c, val in zip("AB", row):
                sh.set(f"{c}{r}", "'" + str(val))
            if r > 1: sh.setRowHeight(str(r), rh)
        sh.setStyle("A1:B1", "bold")
        sv[0].CellEnd = f"B{len(rows)}"
    d.recompute()


def data_page(d, name, title):
    """the page object for a data sheet: refreshed in place unless it is missing or REBUILD is set"""
    have = any(o.TypeId == "TechDraw::DrawPage" and o.Label[:3] == name[:3] for o in d.Objects)
    return KeepPage(d, name, title) if have and not REBUILD else Page(d, name, title)


def page_cutlist(d):
    P = data_page(d, "09 Cut list", "Cut list")
    rows = {}
    for o in parts(d):
        rows.setdefault((o.Stock, math.floor(o.CutLength.Value / IN * 32 + 1e-6) / 32), []).append(o)  # down to 1/32: never round a cut up
    tbl = [["Letters", "Stock", "Length, in", "Width, in", "Qty", "Parts"]]
    for (stock, L), objs in sorted(rows.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        objs = sorted(objs, key=lambda o: LET.get(o.Name, ""))
        w = ""
        if stock.startswith("Plywood"):
            b = objs[0].Shape.BoundBox; w = frac(math.floor(min(b.XLength, b.YLength) / IN * 32 + 1e-6) / 32, False)
        tbl.append([", ".join(LET.get(o.Name, "") for o in objs), stock, frac(L, False), w, str(len(objs)), ", ".join(o.Label for o in objs)])
    tw, th = P.table("cutlist", tbl, [18, 24, 16, 16, 7, 88], 24, 252, size=2.4, rowh=3.9)
    cuts = [(L, LET.get(o.Name, "")) for (stock, L), objs in rows.items() if stock.startswith("2x4") for o in objs]
    boards = nest(cuts)
    nt = [["Board", "Cuts: letter length (8-ft 2x4, 1/8\" kerf)", "Offcut"]]
    for k, b in enumerate(boards, 1):
        nt.append([str(k), ";  ".join(f"{t} {frac(c)}" for c, t in b), frac(BOARD - sum(c for c, _ in b) - KERF * len(b))])
    old = [v for v in P.page.Views if v.TypeId == "TechDraw::DrawViewSpreadsheet" and v.Source and v.Source.Label == "Table 09 nesting"]
    for v in old:                                        # the nesting used to sit under the cut list on sheet 09
        sh = v.Source; d.removeObject(v.Name); d.removeObject(sh.Name)
    N = data_page(d, "11 Board nesting", "2x4 board nesting")
    N.table("nesting", nt, [12, 118, 21], 28, 252, size=2.4, rowh=3.9)
    N.text(wrap([f"{len(boards)} eight-foot 2x4s, first-fit decreasing; angled parts at their long-point length, "
                 f"1/8\" kerf between cuts.", "Cut list: sheet 09. Write each part's letter on it as you cut it."], 70), 272, 252, size=2.3 * TABLE_SCALE)
    p4 = [(L, LET.get(o.Name, "")) for (stock, L), objs in rows.items() if stock.startswith("4x4") for o in objs]
    p8 = sorted([(L, LET.get(o.Name, "")) for (stock, L), objs in rows.items() if stock.startswith("2x8") for o in objs], reverse=True)
    P.text(wrap([f"2x4: {len(boards)} eight-foot boards, nested on sheet 11 (first-fit decreasing; angled parts at their long-point length).",
                 (f"2x8: one 8-ft board, crosscut in two and ripped at 15 deg for the {len(p8)} mounts "
                  f"and cleats ({', '.join(f'{t} {frac(c)}' for c, t in p8)}).") if p8 else None,
                 ("4x4: " + ", ".join(f"{t} {frac(c)}" for c, t in p4) + " from one 8-ft 4x4.") if p4 else None,
                 "Plywood: one 4x8 sheet per level, see sheet 08.", "Write each part's letter on it as you cut it.",
                 "Buy one or two spare 2x4s for defects. Hardware: sheet 10."], 60), 270, 250, size=2.3 * TABLE_SCALE)
    return P, len(boards)


# ------------------------------------------------------------------------------------------------ BOM
CONCEALED = ("concealed",)                # every hanger is face-mount since the 1" rail inset; kept for any future one


def bom(d, n_boards):
    """(lumber rows, hardware rows, screw rows, notes)"""
    wood = parts(d)
    cnt = lambda pred: sum(1 for o in wood if pred(o))
    pl = ", planed" if VARIANT else ""
    lumber = [[f"8-ft 2x4 (SPF){pl}", f"{n_boards} + 2 spare", "sheet 11 nesting" + (": plane all to 1 1/4 x 3 1/4" if VARIANT else "")],
              ["8-ft 2x8", "1", "leg mounts + leg cleats, ripped 15 deg" + (" (plane to 1 1/4 thick first)" if VARIANT else "")],
              ["8-ft 4x4", "1" if cnt(lambda o: o.Stock.startswith("4x4")) else "0", "corner post, " + ", ".join(frac(o.CutLength.Value / IN) for o in wood if o.Stock.startswith("4x4") and "Post" not in o.Label) + " seam block (L2)" + (", planed to 3 1/4 x 3 1/4" if VARIANT else "")],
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
    P = data_page(d, "10 Bill of materials", "Bill of materials - lumber and hardware")
    lumber, hw, screws = bom(d, n_boards)
    tw, th = P.table("lumber", [["Lumber", "Qty", "For"]] + lumber, [44, 40, 85], 28, 252, size=2.4, rowh=3.9)
    hw = [[a, b, (c if len(c) < 70 else c[:66] + " ...")] for a, b, c in hw]
    tw2, th2 = P.table("hardware", [["Hardware (counted from the model)", "Qty", "Where"]] + hw, [78, 16, 100], 28, 252 - th - 6, size=2.3, rowh=3.8)
    P.table("screws", [["Screws (from the joint rules)", "Qty", "Where"]] + screws, [48, 14, 130], 28, 252 - th - th2 - 12, size=2.3, rowh=3.8)
    hrows = [["Hanger", "Joint (carried member -> carrier)"]]
    for h in sorted(hardware(d, "Hanger"), key=lambda h: h.Label):
        n = re.sub(r"\.?\d+$", "", h.Label).replace("Hanger ", "")
        kind = ("double " if "double" in n else "") + ("concealed" if any(k in n for k in CONCEALED) else "face-mount")
        hrows.append([kind, re.sub(r" \(double( concealed)?\)", "", n)])
    P.table("hangers", hrows, [24, 46], 310, 218, size=2.2, rowh=3.5)
    P.text(["Bolts, tee-nuts, hangers and feet are counted from the 3D model.",
            "Screws follow the joint rules in docs/design-notes.md; plywood",
            "screws are counted along every rail each panel bears on.",
            "Buy ~10% extra screws. Bolt holes: 25/64\", match-drilled.",
            "Bolt positions: sheets 04 (legs), 05 (corner post), 06 (desk)."], 272, 252, size=2.3 * TABLE_SCALE)
    return P


def letters(d):
    LET.clear()
    for i, o in enumerate(sorted(parts(d), key=lambda o: (ORDER.index(o.Level) if o.Level in ORDER else 99, o.Label))):
        LET[o.Name] = code(i)


def export_page(d, page):
    """open (the template only draws once the page is open) and export one page"""
    import TechDrawGui
    close_tabs([page.Label])                       # this page's tab from earlier runs, or they pile up
    page.ViewObject.doubleClicked()
    gui_wait(25)
    os.makedirs(os.path.join(PDF_DIR, "pages"), exist_ok=True)
    path = os.path.join(PDF_DIR, "pages", page.Label.replace(" ", "_") + ".pdf")
    TechDrawGui.exportPageAsPdf(page, path)
    return path


def dim_text(v):
    """a length dimension in the drawings' feet-inch style, on the 1/16 grid, e.g. 1' 10 3/8" + 1/32 (inch marks as frac())"""
    ft, rest = divmod(round(v * 32), 12 * 32)
    return f"{ft}' {frac(rest / 32)}" if ft else frac(v)


def odd_dims(d):
    """length dimensions that land on an odd 32nd get fixed text in the 1/16 + 1/32 form (TechDraw's own format can
    only round to 1/32); re-done every run from the measured value, and set back to automatic once a value is on 1/16"""
    for o in d.Objects:
        if o.TypeId != "TechDraw::DrawViewDimension" or o.Type.startswith("Angle"): continue
        try: v = o.getRawValue() / IN
        except Exception: continue
        mine = o.Arbitrary and "+ 1/32" in o.FormatSpec
        if round(v * 32) % 2:
            pre = {"Radius": "R", "Diameter": "\u2300"}.get(o.Type, "")
            o.Arbitrary = True; o.FormatSpec = pre + dim_text(v)
        elif mine:
            o.Arbitrary = False; o.FormatSpec = "%.2w"


def stamp_revision(d):
    """REVISION in every page's title block (only that field: the rest may have been edited by hand)"""
    for p in [o for o in d.Objects if o.TypeId == "TechDraw::DrawPage" and o.Template]:
        et = dict(p.Template.EditableTexts)
        if et.get("revision_index") != REVISION:
            et["revision_index"] = REVISION; p.Template.EditableTexts = et


def broken_dims(d):
    """dimensions that measure nothing or whose references no longer exist"""
    bad = []
    for o in d.Objects:
        if o.TypeId != "TechDraw::DrawViewDimension": continue
        try:
            ok = o.References2D and o.getRawValue() > 1e-6
        except Exception:
            ok = False
        if not ok: bad.append(o.Label)
    return bad


def build():
    d = doc()
    letters(d)
    out = {}
    n_boards = [0]
    def cut(d):
        r = page_cutlist(d); n_boards[0] = r[1]; return r
    builders = [("01", page_assembly),
                ("02", lambda d: plan_page(d, "02 Frame 1 plan", "Frame 1 (level 1)", ("frame1",), 0.0)),
                ("03", lambda d: plan_page(d, "03 Frame 2 plan", "Frame 2 (level 2)", ("frame2",), 31.25)),
                ("04", page_legs), ("05", page_corner), ("06", page_accdesk), ("07", page_shaped),
                ("08", page_plywood), ("09", cut), ("10", lambda d: page_bom(d, n_boards[0]))]
    if not REBUILD:
        builders = builders[-2:]                 # data pages only; 01-08 are edited in place
    for o in [o for o in d.Objects if o.Label.startswith("ZZTEST")]:        # scratch objects from manual tests
        try: d.removeObject(o.Name)
        except Exception: pass
    for key, fn in builders:
        try:
            r = fn(d)
            if isinstance(r, tuple): out["boards"] = r[1]
        except Exception:
            import traceback
            out[key] = "ERROR " + traceback.format_exc()[-1500:]
    if not REBUILD: refresh_board_lists(d)
    exec(open(os.path.join(PROJ, "freecad", "td_tools.py")).read(), ns := {"__name__": "__td__"})
    d.recompute()
    for v in [o for o in d.Objects if o.TypeId == "TechDraw::DrawViewPart"]:
        if any(s.Label.startswith("Floor") for s in v.Source):
            ns["wait"](v); ns["style_floor"](v)
    odd_dims(d)
    stamp_revision(d)
    d.recompute()
    out["broken dimensions"] = broken_dims(d)
    d.save()
    import subprocess, glob, shutil
    shutil.rmtree(os.path.join(PDF_DIR, "pages"), ignore_errors=True)
    colors = App.ParamGet("User parameter:BaseApp/Preferences/Mod/TechDraw/Colors")
    page_color = colors.GetUnsigned("PageColor", 0xFFFFFFFF)
    colors.SetUnsigned("PageColor", 0xFFFFFFFF)          # pure white paper in the PDF (the GUI default is light grey)
    try:
        for page in sorted([o for o in d.Objects if o.TypeId == "TechDraw::DrawPage"], key=lambda p: p.Label):
            out[page.Label[:2]] = export_page(d, page)
    finally:
        colors.SetUnsigned("PageColor", page_color)
    pages = sorted(glob.glob(os.path.join(PDF_DIR, "pages", "*.pdf")))
    merged = os.path.join(PDF_DIR, f"work-bench-drawings{SUF}.pdf")
    ansib = os.path.join(PDF_DIR, "pages", "merged-ansib.pdf")
    subprocess.run(["pdfunite", *pages, ansib], check=True)
    # fit each 17x11 sheet onto A4 landscape (x0.688, centred)
    subprocess.run(["gs", "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER", "-sDEVICE=pdfwrite", "-dFIXEDMEDIA",
                    "-dPDFFitPage", "-dAutoRotatePages=/None", "-dDEVICEWIDTHPOINTS=842", "-dDEVICEHEIGHTPOINTS=595",
                    f"-sOutputFile={merged}", ansib], check=True)
    shutil.rmtree(os.path.join(PDF_DIR, "pages"), ignore_errors=True)
    out["merged"] = merged
    return out


result = build()
for k, v in result.items(): print(k, v)
