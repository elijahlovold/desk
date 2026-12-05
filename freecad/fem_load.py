"""FEM step 3 (runs inside FreeCAD): load freecad/fem/results/*.vtu into Table.FCStd as FEM post-processing pipelines.

Creates (replacing earlier ones) in group "FEM results":
  * "FEM envelope (worst case)"  - worst utilization of every point over all load cases
  * "FEM load cases"             - one frame per load case (pick it in the pipeline's Frame property)
      + "Deformed shape (x30)"   - warp filter, exaggerates the deflection 30x
Colours show Utilization (stress / allowable): blue = idle, red = 1.0 = at the allowable.
Run:  exec(open("/home/elovold/repos/bench/freecad/fem_load.py").read())
"""
import json, os
import FreeCAD as App
import ObjectsFem

VARIANT = globals().get("VARIANT") or os.environ.get("BENCH_VARIANT", "")   # "" = base model, "planed" = freecad/variants.py
SUF = f"-{VARIANT}" if VARIANT else ""
R = f"/home/elovold/repos/bench/freecad/fem/results{SUF}"
WARP = 30


def doc():
    return [d for d in App.listDocuments().values() if d.FileName.endswith(f"Table{SUF}.FCStd")][0]


def style(o, field="Utilization"):
    if not App.GuiUp: return
    import FreeCADGui as Gui
    o.ViewObject.DisplayMode = "Surface"
    Gui.updateGui()
    o.ViewObject.Field = field


def load():
    d = doc()
    fr = json.load(open(os.path.join(R, "frames.json")))
    files = [os.path.join(R, f) for f in fr["frames"]]
    grp = [o for o in d.Objects if o.Label == "FEM results" and o.TypeId == "App::DocumentObjectGroup"]
    if grp:
        names = [o.Name for o in grp[0].OutListRecursive]
        for n in names:
            if d.getObject(n): d.removeObject(n)
        grp = grp[0]
    else:
        grp = d.addObject("App::DocumentObjectGroup", "FEMResults"); grp.Label = "FEM results"
    env = d.addObject("Fem::FemPostPipeline", "FemEnvelope"); env.Label = "FEM envelope (worst case)"
    env.read(files[0])
    cases = d.addObject("Fem::FemPostPipeline", "FemCases"); cases.Label = "FEM load cases"
    cases.read(files[1:], [float(k) for k in range(1, len(files))], App.Units.Unit(), "Load case")
    grp.addObject(env); grp.addObject(cases)
    d.recompute()
    warp = ObjectsFem.makePostVtkFilterWarp(d, cases)
    warp.Label = f"Deformed shape (x{WARP})"
    d.recompute()
    warp.Vector = "Displacement"
    warp.Factor = WARP
    d.recompute()
    style(env); style(cases); style(warp)
    if App.GuiUp:
        cases.ViewObject.Visibility = False
        warp.ViewObject.Visibility = False
        for o in d.Objects:
            if o.Label == "Model": o.ViewObject.Visibility = False
    d.save()
    return {"frames": len(files) - 1, "cases": fr["cases"]}


result = load()
print(result)
