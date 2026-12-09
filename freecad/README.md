# FreeCAD model, FEM and drawings

Blender stays the sketchpad: try ideas in `wood-work-bench.blend`. When a design is worth checking, run this
pipeline to update the FreeCAD model (`Table.FCStd`), run the FEM, and export the drawings. Run it only when
asked; it is not automatic.

## Running it yourself

1. **Blender:** open the **Scripting** tab, then **Open** `freecad/blender_export.py`, then press **Run Script** (▶). This writes
   `freecad/model.json`. Skip it if nothing changed in Blender.
2. **FreeCAD:** with `Table.FCStd` open, go to **Macro → Macros…**, select `work_bench_pipeline.FCMacro` and click
   **Execute**. It rebuilds the model, runs the FEM (FreeCAD freezes for about a minute while CalculiX solves),
   loads the results, refreshes the cut list and BOM and exports the drawings. Progress goes to **View → Panels → Report view**.
3. **Read the results:** `freecad/fem/results/summary.md` (a table per load case) and
   `docs/drawings/work-bench-drawings.pdf`, or open `freecad/fem/results/fem.FCStd` in FreeCAD (see below).

To change or add a load case, edit the `CASES` list near the top of `freecad/fem_run.py`. Then re-run step 2, or
from a terminal: `cd freecad && uv run fem_run.py` followed by `fem_load.py` in FreeCAD.

The macro just runs `freecad/run_all.py`, and it lives in FreeCAD's macro folder
(`~/.local/share/FreeCAD/v1-1/Macro/`). Individual steps:

| Step | Where | Command | Output |
|---|---|---|---|
| 1. Export | Blender | `exec(open("/home/elovold/repos/bench/freecad/blender_export.py").read())` | `freecad/model.json` |
| 2. Build model | FreeCAD | `exec(open("/home/elovold/repos/bench/freecad/build_model.py").read())` | `Table.FCStd` groups + `Parts` sheet |
| 3. FEM geometry | FreeCAD | `exec(open(".../freecad/fem_export.py").read())` | `freecad/fem/geometry.json` |
| 4. Solve | shell | `cd freecad && uv run fem_run.py` (~40 s) | `freecad/fem/results/` (`summary.md`, VTU frames) |
| 5. Load results | FreeCAD | `exec(open(".../freecad/fem_load.py").read())` | `freecad/fem/results/fem.FCStd` |
| 6. Drawings | FreeCAD | `exec(open(".../freecad/drawings.py").read())` | sheets 09/10 refreshed + `docs/drawings/*.pdf` |

## Variants (`variants.py`)

A variant is a version of the design that is **generated** from the base model, never edited by hand. Edit the main
Blender scene only. Every Blender export then regenerates each variant, so the variants can't drift from the base design.

- **`planed`:** every 2x4 planed to 1¼ × 3¼, the 4x4 post to 3¼ × 3¼, and the 2x8 rip parts to 1¼ thick. The
  footprint and both top heights stay fixed. Per axis, every face coordinate is re-solved: section bands get the
  planed size, faces that touch keep touching, and long members take up the difference. Angled parts are rebuilt with
  exact 45° / 15° cuts at the planed width.
- **Outputs:**
  - `freecad/model_planed.json`, plus a check report in `freecad/variants_planed_report.md`;
  - the Blender scene "Planed (generated)", rebuilt on every export (look, don't edit);
  - `Table-planed.FCStd`, `freecad/fem/results-planed/` and `docs/drawings/work-bench-drawings-planed.pdf`.
- `run_all.py` builds the base and every variant. Set `VARIANTS = [""]` for the base only. In a shell:
  `BENCH_VARIANT=planed uv run fem_run.py`.
- To add a variant, add an entry to `VARIANTS` in `variants.py`.

## Model (`build_model.py`)

- **Rectangular boards** are `Part::Box` objects driven by the `Parts` spreadsheet. Editing a cell moves or resizes the board.
- **Angled braces and plywood with notches or holes** are a Draft-wire profile plus a `Part::Extrusion`.
- **French-cleat bevels** are exact solids.
- **Hardware** is reference meshes only.
- Every wood part carries `Stock`, `CutLength` and `Level` properties, which the cut list reads.
- A re-run updates objects in place, matched by Label. Parts deleted in Blender are removed.

## FEM (`fem_run.py`, CalculiX)

The whole bench is one model, with each load case as its own linear step.

- **Framing:** every 2x4/4x4 is a beam with its true section, expanded to 3D bars in the results.
- **Plywood tops:** orthotropic 23/32" shells, with the grain along each panel's long side. Panels are separate (no continuity across seams).
- **Joints:**
  - Face-to-face laps (glued, screwed, bolted): rigid.
  - End-grain butts and joist hangers: pins, with twist held.
- **Supports:** post feet are pinned to the floor. Self-weight is included.
- **Plate bearing:** by default each panel is held on the centerline of the framing under it (`BEARING=line`). That is conservative and matches the earlier `docs/calc` FE. `BEARING=full uv run fem_run.py` holds it across the full bearing width, which is the optimistic bound (about 30% lower stresses).
- **Utilization** = stress / allowable:
  - plywood: 1200 psi along the grain / 600 psi across
  - 2x4: 1312 psi
  - ×1.6 for short-duration cases (kneeling, leaning)
- **Strength factor** = 1 / utilization. The allowables already include the code's safety margin of roughly 2 against failure.
- Load cases are in the `CASES` list at the top of `fem_run.py`.
- The solver runs single-threaded on purpose (`CCX_NPROC_EQUATION_SOLVER=1`): multi-threaded SPOOLES gave corrupted stresses.

### Viewing results in FreeCAD

Results are in their own document, `freecad/fem/results/fem.FCStd` (`results-planed/` for the variant), not in
`Table.FCStd`: the VTK data is ~40 MB, and keeping it in the drawing document made FreeCAD slow to open and save and
prone to crash. Open it only when you want to look at the results.

- **FEM envelope (worst case):** the worst utilization at every point over all cases. Blue is low; red is 1.0, which means at the allowable.
- **FEM load cases:** select it and change `Frame` in the property panel (same order as `summary.md`).
- **Deformed shape (x30):** the selected case with the deflection exaggerated 30×. Show it with Space.
- **Changing the colour field:** select a pipeline and set View → `Field` to Utilization, Strength factor, Deflection, von Mises or Sxx/Syy/Szz.

## Drawings (`drawings.py`)

The pages are drawn on ANSI B: assembly, Frame 1 plan, Frame 2 plan, legs, corner post, accessory desk mount, shaped parts (angles and edge lengths only), plywood panels, the cut list, the bill of materials (lumber, bolts, hangers, screws) and, in the planed set, a separate 11th sheet with the 2x4 board nesting. Every wooden part has one letter used on every sheet and in the cut list. They are exported as one PDF on a white background, scaled to A4 landscape (`docs/drawings/work-bench-drawings[-planed].pdf`); the text sizes are chosen to read at that scale. The planed set has been laid out for A4; the base `Table.FCStd` pages still have the older, smaller text.

**The pages in `Table.FCStd` are the source.** Edit them in FreeCAD, by hand or over the MCP bridge. The pipeline
no longer re-creates them, so edits stay. Only the data pages (09 cut list, 10 BOM) are re-generated from the model.

- **Dimensions are true measurements** between two points of the model, never typed text, so they follow the model.
  They print in the document unit system, Building US (feet-inches). For 1/32 fractions, set the FreeCAD preference
  *Edit → Preferences → General → Units → Minimum fractional inch* to 1/32 and restart FreeCAD.
- **Bolt holes and the floor are real geometry:** the "Hole …" cylinders (one per bolt, along its axis) and
  "Floor (acc desk)" in *Model → Reference geometry*. `build_model.py` updates them in place. A view looking down a
  bolt shows its hole as a circle, and hole dimensions measure to the circle's centre.
- **Changing a view's parts or the model** renumbers the view's vertices. TechDraw re-attaches most dimensions by
  itself. `drawings.py` lists any that it could not ("broken dimensions"). `freecad/td_tools.py` has `snapshot()` /
  `reattach()` to move dimensions with an edit, and `audit()` to check every measurement.
- `REBUILD = True` re-creates all pages from scratch with the original generator, discarding every page edit. Avoid it.
