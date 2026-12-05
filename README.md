# Work bench

![FEM envelope: worst utilization over all load cases](docs/fem-screenshot.png)

*FEM envelope: each point coloured by its worst stress / allowable across all load cases. The colour scale stops at
the highest value found (76%), so red here is well under the limit.*

Removable two-level L-shaped bench, 90" × 60". Level-1 work top at 27¾", level-2 shelf at 59". It is framed in SPF
2x4s on bolt-off leg ladders and a 4x4 corner post, with 23/32" plywood tops (one 4×8 sheet per level). Current
revision: **rev 4g**.

## Design loads

| Level | Case | Load | Applied over | Duration |
|---|---|---|---|---|
| 1 (work top) | Point load, many locations | **250 lb** | 4"×4" (2"×2" on seams) | normal |
| 1 | Kneeling | **400 lb** | 3"×3" | short (×1.6) |
| 2 (shelf) | Point load, several locations | **100 lb** | 4"×4" | normal |
| 2 | Leaning on the 2A end | **200 lb** | 4"×4" | short (×1.6) |
| Both | Uniform | **30 psf** | whole tops | normal |

Self-weight is included in every case.

**Allowables:** plywood 1200 psi along the grain / 600 across; 2x4 1312 psi; ×1.6 for short-duration loads. These
already sit about 2× below the breaking strength.

## Worst members (FEM, 23 cases)

| Member | Governing case | Utilization |
|---|---|---|
| Frame 1 Front Rail | 250 lb at the front edge, wing A | **76%** |
| Plywood 1C (centre) | 250 lb | 68% |
| Plywood 1A (wing-B corner) | 250 lb at (45, 0) | 63% |
| Plywood 1B | 250 lb in either bay (Wing B Brace added in rev 4g; it was 93%) | 60% |
| Plywood 2A (over the Leg 1 mount) | 30 psf on both levels | 51% |
| Leg 1 Back Post (at level 1) | 30 psf on both levels | 46% |
| Kneeling (worst) | 400 lb in the wing-B field | 46% |

Largest sag is **0.16"**: the front edge under 250 lb.

Everything passes. The model holds each plywood panel only on the centreline of the framing under it, which is
conservative; real stresses are up to about 30% lower.

**Accessory desk mount:** two bolt-on 2x4 brackets on Leg 2 (upright, arm and 45° brace; 2 × 3/8" bolts each),
carrying a 1/2" ply top with a 1x2 front apron. Design loads are 50 lb spread for typing and 100 lb leaning on the front
edge (short duration).
- **FEM:** apron 52%, plywood 29%, typing sag 0.063".
- **Hand calc** (`docs/calc/results_accessory_desk.md`): the top outer bolt pulling out governs at 81%.
- The outer post alone fails.

## Where things are

| Path | Contents |
|---|---|
| `wood-work-bench.blend` | Blender prototype (source of truth for geometry) |
| `Table.FCStd` | FreeCAD parametric model, FEM results, drawings |
| `docs/drawings/work-bench-drawings.pdf` | Shop drawings + cut list (10 sheets) |
| `freecad/` | Blender → FreeCAD → FEM → drawings pipeline; run it yourself with the FreeCAD macro ([README](freecad/README.md)) |
| `freecad/fem/results/summary.md` | Per-case FEM results |
| `docs/design-notes.md` | Design, cut list, hardware |
| `docs/structural-analysis.md` | Structural write-up (§15: FEM) |
