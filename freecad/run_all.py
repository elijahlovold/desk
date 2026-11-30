"""One-click FreeCAD side of the pipeline: rebuild the model, run the FEM, load the results, regenerate the drawings.

Run in FreeCAD:  Macro > Macros... > work_bench_pipeline.FCMacro > Execute
           or:   exec(open("/home/elovold/dox/projs/resin-table/freecad/run_all.py").read())   (Python console)
First export from Blender (Scripting tab: open freecad/blender_export.py, press Run). Otherwise this uses the
last export (freecad/model.json).
Set STEPS to skip parts, e.g. STEPS = {"fem"} to only re-run the FEM on the current model.
FreeCAD stays busy while CalculiX runs (about a minute).
"""
import os, subprocess, time
import FreeCAD as App

HERE = "/home/elovold/dox/projs/resin-table/freecad"
STEPS = globals().get("STEPS") or {"model", "fem", "drawings"}


def step(name, path):
    t = time.time()
    App.Console.PrintMessage(f"[work bench] {name} ...\n")
    exec(open(os.path.join(HERE, path)).read(), {"__name__": "__pipeline__"})
    App.Console.PrintMessage(f"[work bench] {name} done ({time.time() - t:.0f} s)\n")


if "model" in STEPS:
    step("build model from model.json", "build_model.py")
if "fem" in STEPS:
    step("export FEM geometry", "fem_export.py")
    App.Console.PrintMessage("[work bench] solving with CalculiX (about a minute) ...\n")
    r = subprocess.run(["uv", "run", "fem_run.py"], cwd=HERE, capture_output=True, text=True)
    if r.returncode != 0:
        App.Console.PrintError(r.stdout[-3000:] + r.stderr[-3000:] + "\n")
        raise RuntimeError("fem_run.py failed (see the Report view)")
    App.Console.PrintMessage(r.stdout[-6000:] + "\n")
    step("load FEM results", "fem_load.py")
if "drawings" in STEPS:
    step("drawings + PDF", "drawings.py")
App.Console.PrintMessage("[work bench] all done. Results: freecad/fem/results/summary.md, "
                         "drawings: docs/drawings/work-bench-drawings.pdf\n")
