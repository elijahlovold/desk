# FEM results (CalculiX, freecad/fem_run.py)

Model: 17561 nodes, 16994 elements, 254 rigid links, 45 hanger pins. Plywood cross-axis stiffness 35%.

Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).

| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |
|---|---|---|---|---|---|
| 1 | 30 psf on both levels | normal | 0.171" (14.3, 0.0, 31.3) | 57% (-27.5, 14.5, 31.3) | 68% (-30.0, 11.8, -0.7) |
| 2 | L1 250 lb, centre of wing A (0,0) | normal | 0.131" (2.4, -1.1, 0.0) | 35% (0.2, -1.8, 0.0) | 65% (0.2, 0.8, 0.0) |
| 3 | L1 250 lb, front edge mid A (0,-14) | normal | 0.230" (1.0, -15.0, 0.0) | 64% (-27.5, -13.4, 0.0) | 103% (0.2, -12.8, 0.0) |
| 4 | L1 250 lb, inner Y mid-span (30.75,-15) | normal | 0.117" (30.0, -15.0, 0.0) | 46% (31.6, -15.2, 0.0) | 60% (33.5, -15.5, 0.0) |
| 5 | L1 250 lb, wing-B corner field (45,0) | normal | 0.080" (44.2, 0.8, 0.0) | 67% (44.9, 0.2, 0.0) | 32% (32.9, 12.7, -3.2) |
| 6 | L1 250 lb, wing-B corner field (45,-7) | normal | 0.067" (44.2, -8.8, 0.0) | 46% (45.6, -8.1, 0.0) | 36% (45.6, -4.7, 0.0) |
| 7 | L1 250 lb, on 1A/1B seam (45,-15.5) | normal | 0.065" (42.9, -15.0, 0.0) | 35% (31.6, -42.5, 0.0) | 51% (44.9, -15.5, -3.2) |
| 8 | L1 250 lb, 1B centre (45,-22.5) | normal | 0.051" (40.0, -15.0, 0.0) | 30% (31.6, -42.5, 0.0) | 30% (32.3, -14.8, 0.0) |
| 9 | L1 250 lb, 1B west bay (39,-22.5) | normal | 0.078" (37.8, -21.7, 0.0) | 53% (38.5, -22.4, 0.0) | 40% (31.0, -21.5, -3.2) |
| 10 | L1 250 lb, 1B east bay (52,-22.5) | normal | 0.082" (52.0, -22.4, 0.0) | 65% (52.0, -22.4, 0.0) | 46% (59.0, -21.7, 0.0) |
| 11 | L1 250 lb, on 1B/1C seam (45,-30.5) | normal | 0.040" (44.9, -29.4, 0.0) | 28% (45.0, -30.6, 0.0) | 45% (44.9, -29.4, 0.0) |
| 12 | L1 250 lb, 1C centre (45,-37.5) | normal | 0.048" (45.0, -36.2, 0.0) | 68% (45.0, -36.9, 0.0) | 20% (33.2, -43.8, -5.8) |
| 13 | L1 400 lb kneeling over inner Y (30.75,-20) | short | 0.157" (30.0, -19.7, 0.0) | 39% (31.6, -42.5, 0.0) | 57% (32.3, -21.7, 0.0) |
| 14 | L1 400 lb kneeling in wing-B field (35,-20) | short | 0.131" (34.9, -19.7, 0.0) | 41% (35.7, -20.4, 0.0) | 47% (32.3, -21.5, 0.0) |
| 15 | L2 100 lb, shelf A centre (0,8) | normal | 0.101" (1.4, 7.2, 31.3) | 35% (-0.1, 7.5, 31.3) | 27% (2.1, 12.7, 31.2) |
| 16 | L2 100 lb, shelf A (30,8) | normal | 0.087" (28.5, 7.5, 31.3) | 35% (30.0, 7.5, 31.3) | 31% (56.0, 14.0, 28.0) |
| 17 | L2 100 lb, 2A end (44,8) | normal | 0.050" (18.8, 15.0, 31.3) | 20% (44.4, 3.4, 31.3) | 28% (56.0, 14.0, 28.0) |
| 18 | L2 100 lb, shelf B outer strip (52,-20) | normal | 0.054" (50.9, -19.4, 31.3) | 33% (52.0, -20.1, 31.3) | 22% (56.8, -43.8, 17.5) |
| 19 | L2 200 lb leaning on 2A end (43,8) | short | 0.087" (19.5, 15.0, 31.3) | 23% (44.4, 3.4, 31.3) | 32% (56.0, 14.0, 28.0) |
| 20 | Acc desk 50 lb spread (typing) | normal | 0.066" (45.0, -45.1, 19.1) | 29% (45.0, -45.1, 19.1) | 16% (56.8, -43.8, 18.1) |
| 21 | Acc desk 100 lb lean, front edge middle (45,-63.5) | short | 0.118" (44.2, -64.1, 19.1) | 28% (58.4, -63.3, 19.1) | 56% (45.0, -63.3, 19.1) |
| 22 | Acc desk 100 lb lean, outer front corner (59,-63.5) | short | 0.089" (60.0, -64.1, 19.1) | 25% (58.4, -63.3, 19.1) | 41% (56.8, -43.8, 18.1) |
| 23 | Acc desk 100 lb lean, inner front corner (31,-63.5) | short | 0.126" (30.0, -64.1, 19.1) | 23% (58.4, -63.3, 19.1) | 42% (31.0, -48.2, 5.5) |
| 24 | Moving: 150 lb push along +x, all feet hold | short | 0.019" (8.8, 0.0, 31.3) | 15% (-30.0, -15.0, 0.0) | 18% (44.9, 12.7, -3.2) |
| 25 | Moving: 150 lb push along +y, all feet hold | short | 0.020" (15.0, 0.0, 31.3) | 32% (-30.0, -15.0, 0.7) | 24% (59.0, -1.1, -3.2) |
| 26 | Moving: 150 lb along +x, only Leg 2 feet catch | short | 0.024" (25.2, -5.9, 0.0) | 21% (31.6, -43.8, 0.0) | 185% (56.8, -43.8, -5.9) |
| 27 | Moving: 150 lb along +y, only Leg 1 feet catch | short | 0.031" (16.5, 15.0, 31.3) | 32% (-30.0, -15.0, 0.7) | 219% (-28.8, -11.8, -5.9) |
| 28 | Moving: 150 lb along -x, Leg 1 + corner post catch | short | 0.080" (20.8, 15.0, 0.7) | 17% (-27.5, 11.5, 0.7) | 27% (39.3, 12.7, -3.2) |
| 29 | Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | short | 0.021" (15.8, 10.1, 0.7) | 108% (-30.0, -15.0, 0.7) | 52% (-28.8, 11.8, -5.9) |
| 30 | Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | short | 0.021" (15.8, 8.8, 0.0) | 11% (32.3, -42.5, 0.0) | 53% (56.8, -43.8, -5.9) |

## Moving the bench (racking)

Horizontal shove spread over the level-1 top (short duration, x1.6). Sway = largest sideways movement of the plywood tops. Joints are modelled as in the rest of the FEM (face laps rigid, butts pinned), so the ladders' rigid cleat / mount laps carry the racking: see docs/structural-analysis.md for the joint check.

| Case | Sway | Worst members |
|---|---|---|
| Moving: 150 lb push along +x, all feet hold | 0.094" | Corner Truss X Horizontal 18%, Frame 1 Back Rail 18%, Frame 1 Back Rail Sister 16%, Corner Post 13%, Leg 2 Outer Post 12% |
| Moving: 150 lb push along +y, all feet hold | 0.099" | Frame 1 Outer Rail Y 24%, Leg 1 Back Post 14%, Leg 1 Front Post 12%, Corner Post 11%, Corner Truss X Horizontal 9% |
| Moving: 150 lb along +x, only Leg 2 feet catch | 2.899" | Leg 2 Outer Post 185%, Leg 2 Lower Stretcher 76%, Leg 2 Inner Post 73%, Frame 1 Leg 2 Mount 69%, Leg 2 Cleat L1 60% |
| Moving: 150 lb along +y, only Leg 1 feet catch | 6.690" | Leg 1 Front Post 219%, Leg 1 Back Post 206%, Leg 1 Lower Stretcher 135%, Frame 1 Leg 1 Mount 89%, Leg 1 Cleat L1 78% |
| Moving: 150 lb along -x, Leg 1 + corner post catch | 0.231" | Frame 1 Back Rail 27%, Leg 1 Front Post 27%, Corner Truss X Horizontal 25%, Frame 1 Back Rail Sister 25%, Leg 1 Back Post 18% |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | 0.639" | Leg 1 Back Post 52%, Leg 1 Front Post 51%, Leg 1 Cleat L1 26%, Leg 1 Lower Stretcher 12%, Frame 1 Leg 1 Mount 11% |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | 0.367" | Leg 2 Outer Post 53%, Leg 2 Inner Post 37%, Leg 2 Cleat L1 25%, Acc Mount Inner Upright 14%, Frame 1 Leg 2 Mount 11% |

Leg ladder movement at frame level (in its own plane = racking; out of plane = the ladder bending sideways, i.e. the bench twisting about that leg):

| Case | Ladder | In-plane | Out-of-plane |
|---|---|---|---|
| Moving: 150 lb push along +x, all feet hold | Leg 1 | 0.005" | 0.058" |
| Moving: 150 lb push along +x, all feet hold | Leg 2 | 0.017" | 0.014" |
| Moving: 150 lb push along +y, all feet hold | Leg 1 | 0.022" | 0.010" |
| Moving: 150 lb push along +y, all feet hold | Leg 2 | 0.004" | 0.061" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 1 | 2.023" | 2.118" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 2 | 0.114" | 0.701" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 1 | 0.161" | 0.834" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 2 | 2.489" | 5.656" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 1 | 0.014" | 0.148" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 2 | 0.208" | 0.035" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 1 | 0.075" | 0.077" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 2 | 0.221" | 0.563" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 1 | 0.240" | 0.284" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 2 | 0.068" | 0.089" |
