"""One-click FreeCAD side of the pipeline: update the model, run the FEM, load the results, export the drawings,
for the base design and every variant. The model is updated in place (the drawing pages link to it) and the drawing
pages are not re-generated: they are edited directly in Table.FCStd (see drawings.py). FEM results go to their own
document, freecad/fem/results[-variant]/fem.FCStd, to keep Table.FCStd small.

Run in FreeCAD:  Macro > Macros... > work_bench_pipeline.FCMacro > Execute
           or:   exec(open("/home/elovold/repos/bench/freecad/run_all.py").read())   (Python console)
First export from Blender (Scripting tab: open freecad/blender_export.py, press Run). That also regenerates the variants
(freecad/model_<variant>.json) and the Blender scene that shows them. Otherwise this uses the last export.
Set STEPS to skip parts, e.g. STEPS = {"fem"} to only re-run the FEM on the current model.
Set VARIANTS to pick designs, e.g. VARIANTS = [""] for the base only. "" = base (Table.FCStd), "planed" =
Table-planed.FCStd, freecad/fem/results-planed/, docs/drawings/work-bench-drawings-planed.pdf.
FreeCAD stays busy while CalculiX runs (about a minute per design).
"""
import os, subprocess, time
import FreeCAD as App

HERE = "/home/elovold/repos/bench/freecad"
STEPS = globals().get("STEPS") or {"model", "fem", "drawings"}
VARIANTS = globals().get("VARIANTS") or ["", "planed"]


def step(name, path, variant):
    t = time.time()
    tag = f"[work bench{' ' + variant if variant else ''}]"
    App.Console.PrintMessage(f"{tag} {name} ...\n")
    exec(open(os.path.join(HERE, path)).read(), {"__name__": "__pipeline__", "VARIANT": variant})
    App.Console.PrintMessage(f"{tag} {name} done ({time.time() - t:.0f} s)\n")


for variant in VARIANTS:
    if variant and "model" in STEPS:                # variants are derived from model.json: refresh first
        ns = {"__name__": "__variants__"}
        exec(open(os.path.join(HERE, "variants.py")).read(), ns)
        App.Console.PrintMessage(f"[work bench {variant}] derived: {ns['derive'](variant)}\n")
    if "model" in STEPS:
        step("build model", "build_model.py", variant)
    if "fem" in STEPS:
        step("export FEM geometry", "fem_export.py", variant)
        App.Console.PrintMessage("[work bench] solving with CalculiX (about a minute) ...\n")
        env = dict(os.environ, BENCH_VARIANT=variant)
        r = subprocess.run(["uv", "run", "fem_run.py"], cwd=HERE, capture_output=True, text=True, env=env)
        if r.returncode != 0:
            App.Console.PrintError(r.stdout[-3000:] + r.stderr[-3000:] + "\n")
            raise RuntimeError("fem_run.py failed (see the Report view)")
        App.Console.PrintMessage(r.stdout[-6000:] + "\n")
        step("load FEM results", "fem_load.py", variant)
    if "drawings" in STEPS:
        step("cut list, BOM + PDF", "drawings.py", variant)
App.Console.PrintMessage("[work bench] all done. Results: freecad/fem/results*/summary.md, "
                         "drawings: docs/drawings/work-bench-drawings*.pdf\n")
