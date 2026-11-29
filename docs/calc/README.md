# Calcs

| File | What |
|---|---|
| `frame_grillage.py` | (Rev 2 history: bare frame, no plywood.) Vertical-load grillage (grid of beams) of the level 1 and level 2 frames; compares layout variants. Run: `uv run frame_grillage.py` (uses an inline numpy dependency) |
| `results_frame.md` | Output of the above |
| `plywood_tops.py` | 3/4" plywood tops on the frames: combined plate + frame grid, cross-member options, seams. Run: `uv run plywood_tops.py` (numpy, scipy; about 12 s) |
| `results_plywood.md` | Output of the above (both plywood grades) |
| `ladder_stretcher.py` | Leg ladder racking vs lower-stretcher height. Run: `uv run ladder_stretcher.py` |
| `results_ladder.md` | Output of the above |
| `leg_bolts.py` | Leg ladder → frame mount bolts: size, count, spacing, bearing cleat. Run: `python3 leg_bolts.py` |
| `results_leg_bolts.md` | Output of the above |
| `optimize_rev4d.py` | Rev 4d redundancy / placement study: one change at a time on the as-built level 1. Run: `uv run optimize_rev4d.py` (~20 s) |
| `results_optimize_rev4d.md` | Output of the above |
| `cut_layout.py` | Rev 4e level-1 plywood re-cut (one sheet per level): seams on joists, joist options. Run: `uv run cut_layout.py` (~10 s) |
| `results_cut_layout.md` | Output of the above |
| `cut_sheets.py` | Cutting diagrams for both sheets → `../../renders/cut_sheets.png`. Run: `uv run cut_sheets.py` |
| `connections.py` | NDS bolt capacities, corner post / cleat checks, lateral twist stiffness, knee brace forces. Run: `python3 connections.py` (no dependencies) |
| `results_connections.md` | Output of the above |

Coordinates match the Blender model (inches; level 1 top at z = 0). Write-up: `../structural-analysis.md`.
