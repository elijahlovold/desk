# FEM results (CalculiX, freecad/fem_run.py)

Model: 16378 nodes, 15825 elements, 253 rigid links, 45 hanger pins. Plywood cross-axis stiffness 35%.

Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).

| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |
|---|---|---|---|---|---|
| 1 | 30 psf on both levels | normal | 0.116" (13.8, 0.0, 31.3) | 46% (-27.4, 14.5, 31.3) | 45% (-30.0, 11.5, -0.8) |
| 2 | L1 250 lb, centre of wing A (0,0) | normal | 0.097" (2.0, -2.0, 0.0) | 37% (0.5, -2.0, 0.0) | 51% (0.5, 0.8, 0.0) |
| 3 | L1 250 lb, front edge mid A (0,-14) | normal | 0.163" (1.3, -15.0, 0.0) | 47% (-27.0, -13.2, 0.0) | 77% (0.5, -12.5, 0.0) |
| 4 | L1 250 lb, inner Y mid-span (30.75,-15) | normal | 0.084" (30.0, -15.0, 0.0) | 47% (31.8, -15.5, 0.0) | 44% (32.5, -15.8, 0.0) |
| 5 | L1 250 lb, wing-B corner field (45,0) | normal | 0.066" (44.4, 0.8, 0.0) | 62% (45.1, 0.0, 0.0) | 20% (31.0, -3.7, -3.5) |
| 6 | L1 250 lb, wing-B corner field (45,-7) | normal | 0.048" (43.8, -8.5, 0.0) | 42% (45.1, -7.8, 0.0) | 27% (45.1, -6.2, 0.0) |
| 7 | L1 250 lb, on 1A/1B seam (45,-15.5) | normal | 0.043" (44.2, -15.5, 0.0) | 24% (31.8, -42.0, 0.0) | 35% (45.0, -14.2, -3.5) |
| 8 | L1 250 lb, 1B centre (45,-22.5) | normal | 0.034" (38.2, -15.0, 0.0) | 21% (31.8, -42.0, 0.0) | 23% (32.5, -15.0, 0.0) |
| 9 | L1 250 lb, 1B west bay (39,-22.5) | normal | 0.059" (38.4, -21.8, 0.0) | 53% (39.1, -22.5, 0.0) | 30% (32.5, -15.8, 0.0) |
| 10 | L1 250 lb, 1B east bay (52,-22.5) | normal | 0.063" (52.4, -22.5, 0.0) | 59% (52.4, -22.5, 0.0) | 33% (59.0, -22.5, 0.0) |
| 11 | L1 250 lb, on 1B/1C seam (45,-30.5) | normal | 0.027" (30.0, -15.0, 0.0) | 29% (45.0, -30.8, 0.0) | 33% (45.0, -29.2, 0.0) |
| 12 | L1 250 lb, 1C centre (45,-37.5) | normal | 0.041" (45.0, -36.8, 0.0) | 66% (45.0, -36.8, 0.0) | 15% (33.5, -43.5, -6.1) |
| 13 | L1 400 lb kneeling over inner Y (30.75,-20) | short | 0.112" (30.0, -19.5, 0.0) | 38% (31.8, -20.2, 0.0) | 41% (32.5, -21.8, 0.0) |
| 14 | L1 400 lb kneeling in wing-B field (35,-20) | short | 0.093" (35.5, -19.5, 0.0) | 38% (35.5, -20.2, 0.0) | 35% (32.5, -21.4, 0.0) |
| 15 | L2 100 lb, shelf A centre (0,8) | normal | 0.074" (0.8, 7.5, 31.3) | 33% (0.0, 8.1, 31.3) | 21% (1.5, 12.5, 31.2) |
| 16 | L2 100 lb, shelf A (30,8) | normal | 0.065" (28.5, 7.5, 31.3) | 33% (30.0, 8.1, 31.3) | 20% (55.2, 14.0, 27.8) |
| 17 | L2 100 lb, 2A end (44,8) | normal | 0.036" (18.9, 15.0, 31.3) | 16% (44.2, 3.6, 31.3) | 18% (55.2, 14.0, 27.8) |
| 18 | L2 100 lb, shelf B outer strip (52,-20) | normal | 0.041" (51.4, -19.9, 31.3) | 33% (52.0, -19.9, 31.3) | 17% (56.5, -43.5, 17.5) |
| 19 | L2 200 lb leaning on 2A end (43,8) | short | 0.062" (18.9, 15.0, 31.3) | 18% (44.2, 3.6, 31.3) | 20% (55.2, 14.0, 27.8) |
| 20 | Acc desk 50 lb spread (typing) | normal | 0.063" (45.0, -45.1, 19.2) | 29% (45.0, -45.1, 19.2) | 11% (56.5, -43.5, 17.5) |
| 21 | Acc desk 100 lb lean, front edge middle (45,-63.5) | short | 0.088" (44.3, -64.1, 19.2) | 28% (58.2, -63.3, 19.2) | 52% (45.0, -63.3, 19.2) |
| 22 | Acc desk 100 lb lean, outer front corner (59,-63.5) | short | 0.059" (60.0, -64.1, 19.2) | 26% (58.2, -63.3, 19.2) | 27% (56.5, -43.5, 17.5) |
| 23 | Acc desk 100 lb lean, inner front corner (31,-63.5) | short | 0.086" (30.0, -64.1, 19.2) | 24% (31.8, -63.3, 19.2) | 30% (31.0, -48.5, 5.5) |
| 24 | Moving: 150 lb push along +x, all feet hold | short | 0.014" (9.0, 0.0, 31.3) | 12% (-30.0, -15.0, 0.0) | 13% (44.4, 12.5, -3.5) |
| 25 | Moving: 150 lb push along +y, all feet hold | short | 0.015" (16.0, 15.0, 0.7) | 25% (-30.0, -15.0, 0.7) | 19% (59.0, -0.8, -3.5) |
| 26 | Moving: 150 lb along +x, only Leg 2 feet catch | short | 0.018" (17.5, 6.9, 0.0) | 14% (31.8, -43.5, 0.0) | 122% (56.5, -43.5, -6.2) |
| 27 | Moving: 150 lb along +y, only Leg 1 feet catch | short | 0.021" (16.0, 15.0, 31.3) | 25% (-30.0, -15.0, 0.7) | 143% (-28.5, -11.5, -6.2) |
| 28 | Moving: 150 lb along -x, Leg 1 + corner post catch | short | 0.056" (21.2, 11.8, 0.7) | 14% (-27.0, 11.0, 0.7) | 18% (44.4, 12.5, -3.5) |
| 29 | Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | short | 0.016" (16.0, 9.6, 0.7) | 87% (-30.0, -15.0, 0.7) | 36% (-28.5, 11.5, -6.2) |
| 30 | Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | short | 0.016" (15.3, 8.9, 0.0) | 9% (32.5, -42.0, 0.0) | 36% (56.5, -43.5, -6.2) |

## Moving the bench (racking)

Horizontal shove spread over the level-1 top (short duration, x1.6). Sway = largest sideways movement of the plywood tops. Joints are modelled as in the rest of the FEM (face laps rigid, butts pinned), so the ladders' rigid cleat / mount laps carry the racking: see docs/structural-analysis.md for the joint check.

| Case | Sway | Worst members |
|---|---|---|
| Moving: 150 lb push along +x, all feet hold | 0.060" | Corner Truss X Horizontal 13%, Frame 1 Back Rail 12%, Frame 1 Back Rail Sister 11%, Corner Post 10%, Leg 2 Outer Post 9% |
| Moving: 150 lb push along +y, all feet hold | 0.067" | Frame 1 Outer Rail Y 19%, Leg 1 Back Post 11%, Corner Post 9%, Leg 1 Front Post 8%, Leg 1 Cleat L1 6% |
| Moving: 150 lb along +x, only Leg 2 feet catch | 1.562" | Leg 2 Outer Post 122%, Leg 2 Inner Post 51%, Leg 2 Lower Stretcher 47%, Frame 1 Leg 2 Mount 42%, Leg 2 Cleat L1 40% |
| Moving: 150 lb along +y, only Leg 1 feet catch | 3.542" | Leg 1 Front Post 143%, Leg 1 Back Post 135%, Leg 1 Lower Stretcher 83%, Frame 1 Leg 1 Mount 64%, Leg 1 Cleat L1 52% |
| Moving: 150 lb along -x, Leg 1 + corner post catch | 0.149" | Corner Truss X Horizontal 18%, Frame 1 Back Rail 18%, Leg 1 Front Post 18%, Frame 1 Back Rail Sister 16%, Frame 1 Outer Rail Y 14% |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | 0.343" | Leg 1 Back Post 36%, Leg 1 Front Post 35%, Leg 1 Cleat L1 19%, Frame 1 Leg 1 Mount 9%, Leg 1 Lower Stretcher 7% |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | 0.191" | Leg 2 Outer Post 36%, Leg 2 Inner Post 26%, Leg 2 Cleat L1 18%, Acc Mount Inner Upright 10%, Frame 1 Leg 2 Mount 8% |

Leg ladder movement at frame level (in its own plane = racking; out of plane = the ladder bending sideways, i.e. the bench twisting about that leg):

| Case | Ladder | In-plane | Out-of-plane |
|---|---|---|---|
| Moving: 150 lb push along +x, all feet hold | Leg 1 | 0.003" | 0.038" |
| Moving: 150 lb push along +x, all feet hold | Leg 2 | 0.012" | 0.008" |
| Moving: 150 lb push along +y, all feet hold | Leg 1 | 0.015" | 0.008" |
| Moving: 150 lb push along +y, all feet hold | Leg 2 | 0.002" | 0.041" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 1 | 1.104" | 1.135" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 2 | 0.073" | 0.364" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 1 | 0.103" | 0.449" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 2 | 1.326" | 2.992" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 1 | 0.009" | 0.100" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 2 | 0.133" | 0.024" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 1 | 0.048" | 0.041" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 2 | 0.117" | 0.305" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 1 | 0.120" | 0.151" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 2 | 0.043" | 0.045" |
