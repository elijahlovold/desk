# FEM results (CalculiX, freecad/fem_run.py)

Model: 15909 nodes, 15373 elements, 258 rigid links, 45 hanger pins. Plywood cross-axis stiffness 35%.

Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).

| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |
|---|---|---|---|---|---|
| 1 | 30 psf on both levels | normal | 0.124" (15.0, 4.3, 31.3) | 50% (-27.0, 14.2, 31.3) | 45% (-28.5, 15.0, -0.8) |
| 2 | L1 250 lb, centre of wing A (0,0) | normal | 0.096" (1.5, 1.4, 0.0) | 35% (0.0, 2.0, 0.0) | 52% (0.0, 0.8, 0.0) |
| 3 | L1 250 lb, front edge mid A (0,-14) | normal | 0.159" (0.8, -15.0, 0.0) | 47% (-27.0, -13.2, 0.0) | 76% (0.0, -12.5, 0.0) |
| 4 | L1 250 lb, inner Y mid-span (30.75,-15) | normal | 0.075" (30.0, -15.0, 0.0) | 29% (30.8, -42.0, 0.0) | 45% (33.0, -15.0, 0.0) |
| 5 | L1 250 lb, wing-B corner field (45,0) | normal | 0.068" (44.2, 1.4, 0.0) | 63% (45.0, 0.8, 0.0) | 22% (32.2, 13.5, -3.5) |
| 6 | L1 250 lb, wing-B corner field (45,-7) | normal | 0.058" (45.0, -8.7, 0.0) | 53% (45.8, -8.0, 0.0) | 27% (45.8, -3.8, 0.0) |
| 7 | L1 250 lb, on 1A/1B seam (45,-15.5) | normal | 0.047" (44.2, -15.4, 0.0) | 26% (30.8, -42.0, 0.0) | 39% (45.0, -14.2, -3.5) |
| 8 | L1 250 lb, 1B centre (45,-22.5) | normal | 0.037" (39.0, -15.0, 0.0) | 22% (30.8, -42.0, 0.0) | 23% (60.0, -15.0, 0.0) |
| 9 | L1 250 lb, 1B west bay (39,-22.5) | normal | 0.064" (38.2, -21.8, 0.0) | 55% (39.0, -22.5, 0.0) | 30% (31.5, -15.4, 0.0) |
| 10 | L1 250 lb, 1B east bay (52,-22.5) | normal | 0.069" (52.5, -22.5, 0.0) | 60% (52.5, -22.5, 0.0) | 33% (60.0, -21.8, 0.0) |
| 11 | L1 250 lb, on 1B/1C seam (45,-30.5) | normal | 0.029" (45.0, -30.8, 0.0) | 29% (45.0, -30.8, 0.0) | 35% (45.0, -29.2, 0.0) |
| 12 | L1 250 lb, 1C centre (45,-37.5) | normal | 0.042" (45.0, -36.8, 0.0) | 67% (45.0, -36.8, 0.0) | 12% (33.5, -43.5, -6.1) |
| 13 | L1 400 lb kneeling over inner Y (30.75,-20) | short | 0.101" (30.0, -15.0, 0.0) | 26% (30.8, -42.0, 0.0) | 39% (33.0, -21.0, 0.0) |
| 14 | L1 400 lb kneeling in wing-B field (35,-20) | short | 0.102" (35.2, -19.5, 0.0) | 45% (35.2, -20.2, 0.0) | 36% (31.5, -21.0, 0.0) |
| 15 | L2 100 lb, shelf A centre (0,8) | normal | 0.080" (0.8, 7.5, 31.3) | 35% (0.0, 7.5, 31.3) | 20% (2.2, 2.5, 31.2) |
| 16 | L2 100 lb, shelf A (30,8) | normal | 0.072" (28.5, 7.5, 31.3) | 36% (30.0, 7.5, 31.3) | 22% (56.5, 15.0, 27.8) |
| 17 | L2 100 lb, 2A end (44,8) | normal | 0.040" (19.5, 15.0, 31.3) | 16% (-27.0, 14.2, 31.3) | 21% (56.5, 15.0, 27.8) |
| 18 | L2 100 lb, shelf B outer strip (52,-20) | normal | 0.050" (51.3, -19.5, 31.3) | 35% (51.9, -19.5, 31.3) | 18% (56.5, -43.5, 17.5) |
| 19 | L2 200 lb leaning on 2A end (43,8) | short | 0.068" (20.2, 15.0, 31.3) | 16% (-27.0, 14.2, 31.3) | 23% (56.5, 15.0, 27.8) |
| 20 | Acc desk 50 lb spread (typing) | normal | 0.063" (45.0, -45.1, 19.2) | 29% (45.0, -45.1, 19.2) | 12% (56.5, -43.5, 17.5) |
| 21 | Acc desk 100 lb lean, front edge middle (45,-63.5) | short | 0.089" (44.3, -64.1, 19.2) | 28% (58.2, -63.3, 19.2) | 52% (45.0, -63.3, 19.2) |
| 22 | Acc desk 100 lb lean, outer front corner (59,-63.5) | short | 0.060" (60.0, -64.1, 19.2) | 26% (58.2, -63.3, 19.2) | 27% (56.5, -43.5, 17.5) |
| 23 | Acc desk 100 lb lean, inner front corner (31,-63.5) | short | 0.086" (30.0, -64.1, 19.2) | 24% (31.8, -63.3, 19.2) | 30% (31.0, -48.5, 5.5) |
| 24 | Moving: 150 lb push along +x, all feet hold | short | 0.015" (9.0, 0.0, 31.3) | 12% (-30.0, -15.0, 0.0) | 13% (45.8, 13.5, -3.5) |
| 25 | Moving: 150 lb push along +y, all feet hold | short | 0.016" (16.5, 15.0, 0.7) | 25% (-30.0, -15.0, 0.7) | 18% (60.0, 0.0, -3.5) |
| 26 | Moving: 150 lb along +x, only Leg 2 feet catch | short | 0.019" (18.0, 7.9, 0.0) | 13% (30.8, -43.5, 0.7) | 107% (56.5, -43.5, -6.2) |
| 27 | Moving: 150 lb along +y, only Leg 1 feet catch | short | 0.020" (16.5, 15.0, 31.3) | 25% (-30.0, -15.0, 0.7) | 131% (-28.5, 11.5, -6.2) |
| 28 | Moving: 150 lb along -x, Leg 1 + corner post catch | short | 0.058" (21.8, 12.8, 0.7) | 15% (-27.0, 0.0, 0.7) | 19% (45.8, 13.5, -3.5) |
| 29 | Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | short | 0.018" (16.5, 9.9, 0.7) | 82% (-30.0, -15.0, 0.7) | 17% (-28.5, 11.5, -6.2) |
| 30 | Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | short | 0.017" (16.5, 9.9, 0.0) | 12% (31.5, -42.0, 0.7) | 18% (56.5, -43.5, -6.2) |

## Moving the bench (racking)

Horizontal shove spread over the level-1 top (short duration, x1.6). Sway = largest sideways movement of the plywood tops. Joints are modelled as in the rest of the FEM (face laps rigid, butts pinned), so the ladders' rigid cleat / mount laps carry the racking: see docs/structural-analysis.md for the joint check.

| Case | Sway | Worst members |
|---|---|---|
| Moving: 150 lb push along +x, all feet hold | 0.059" | Corner Truss X Horizontal 13%, Frame 1 Back Rail 13%, Frame 1 Back Rail Sister 11%, Corner Post 9%, Frame 2 Back Rail 7% |
| Moving: 150 lb push along +y, all feet hold | 0.067" | Frame 1 Outer Rail Y 18%, Corner Post 8%, Corner Truss X Horizontal 7%, Leg 1 Front Post 6%, Frame 1 Back Rail Sister 6% |
| Moving: 150 lb along +x, only Leg 2 feet catch | 1.498" | Leg 2 Outer Post 107%, Leg 2 Lower Stretcher 46%, Frame 1 Leg 2 Mount 37%, Leg 2 Inner Post 34%, Leg 2 Upper Stretcher 28% |
| Moving: 150 lb along +y, only Leg 1 feet catch | 3.158" | Leg 1 Back Post 131%, Leg 1 Front Post 101%, Leg 1 Lower Stretcher 76%, Leg 1 Diagonal 55%, Frame 1 Back Rail Sister 46% |
| Moving: 150 lb along -x, Leg 1 + corner post catch | 0.151" | Corner Truss X Horizontal 19%, Frame 1 Back Rail Sister 17%, Frame 1 Back Rail 17%, Leg 1 Front Post 13%, Corner Post 13% |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | 0.306" | Leg 1 Back Post 17%, Leg 1 Front Post 17%, Leg 1 Upper Stretcher 9%, Leg 1 Diagonal 9%, Leg 1 Lower Stretcher 8% |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | 0.179" | Leg 2 Outer Post 18%, Leg 2 Inner Post 14%, Leg 2 Diagonal 9%, Leg 2 Lower Stretcher 6%, Acc Mount Inner Upright 6% |

Leg ladder movement at frame level (in its own plane = racking; out of plane = the ladder bending sideways, i.e. the bench twisting about that leg):

| Case | Ladder | In-plane | Out-of-plane |
|---|---|---|---|
| Moving: 150 lb push along +x, all feet hold | Leg 1 | 0.001" | 0.037" |
| Moving: 150 lb push along +x, all feet hold | Leg 2 | 0.004" | 0.010" |
| Moving: 150 lb push along +y, all feet hold | Leg 1 | 0.004" | 0.010" |
| Moving: 150 lb push along +y, all feet hold | Leg 2 | 0.000" | 0.038" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 1 | 1.060" | 1.090" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 2 | 0.048" | 0.362" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 1 | 0.074" | 0.459" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 2 | 1.116" | 2.705" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 1 | 0.003" | 0.098" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 2 | 0.127" | 0.024" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 1 | 0.017" | 0.041" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 2 | 0.108" | 0.268" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 1 | 0.129" | 0.128" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 2 | 0.015" | 0.047" |
