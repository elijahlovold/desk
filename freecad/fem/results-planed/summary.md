# FEM results (CalculiX, freecad/fem_run.py)

Model: 17403 nodes, 16835 elements, 254 rigid links, 45 hanger pins. Plywood cross-axis stiffness 35%.

Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).

| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |
|---|---|---|---|---|---|
| 1 | 30 psf on both levels | normal | 0.168" (14.2, 0.0, 31.3) | 57% (-27.5, 14.4, 31.3) | 67% (-30.0, 11.8, -0.7) |
| 2 | L1 250 lb, centre of wing A (0,0) | normal | 0.131" (1.8, -1.2, 0.0) | 35% (0.4, -1.8, 0.0) | 64% (0.4, 0.6, 0.0) |
| 3 | L1 250 lb, front edge mid A (0,-14) | normal | 0.225" (1.1, -15.0, 0.0) | 64% (-27.5, -13.5, 0.0) | 102% (0.4, -12.8, 0.0) |
| 4 | L1 250 lb, inner Y mid-span (30.75,-15) | normal | 0.125" (30.0, -15.0, 0.0) | 73% (31.8, -15.3, 0.0) | 63% (32.4, -15.6, 0.0) |
| 5 | L1 250 lb, wing-B corner field (45,0) | normal | 0.080" (44.4, 0.6, 0.0) | 63% (45.0, 0.0, 0.0) | 35% (33.0, 12.6, -3.2) |
| 6 | L1 250 lb, wing-B corner field (45,-7) | normal | 0.066" (43.7, -8.9, 0.0) | 46% (45.0, -8.2, 0.0) | 36% (45.0, -6.1, 0.0) |
| 7 | L1 250 lb, on 1A/1B seam (45,-15.5) | normal | 0.064" (42.5, -15.0, 0.0) | 35% (33.0, -42.5, 0.0) | 52% (45.0, -14.4, -3.2) |
| 8 | L1 250 lb, 1B centre (45,-22.5) | normal | 0.051" (39.6, -15.0, 0.0) | 30% (33.0, -42.5, 0.0) | 31% (45.0, -14.4, -3.2) |
| 9 | L1 250 lb, 1B west bay (39,-22.5) | normal | 0.078" (37.9, -21.8, 0.0) | 53% (38.7, -22.5, 0.0) | 43% (32.4, -15.6, 0.0) |
| 10 | L1 250 lb, 1B east bay (52,-22.5) | normal | 0.080" (52.4, -22.5, 0.0) | 59% (52.4, -22.5, 0.0) | 46% (58.8, -22.5, 0.0) |
| 11 | L1 250 lb, on 1B/1C seam (45,-30.5) | normal | 0.040" (45.0, -29.4, 0.0) | 29% (45.0, -30.6, 0.0) | 47% (45.0, -29.4, 0.0) |
| 12 | L1 250 lb, 1C centre (45,-37.5) | normal | 0.050" (45.0, -36.2, 0.0) | 70% (45.0, -36.9, 0.0) | 20% (33.2, -43.8, -5.8) |
| 13 | L1 400 lb kneeling over inner Y (30.75,-20) | short | 0.158" (30.0, -19.7, 0.0) | 39% (30.0, -19.7, 0.0) | 57% (32.4, -21.8, 0.0) |
| 14 | L1 400 lb kneeling in wing-B field (35,-20) | short | 0.130" (30.0, -15.0, 0.0) | 40% (35.1, -19.7, 0.0) | 49% (32.4, -15.6, 0.0) |
| 15 | L2 100 lb, shelf A centre (0,8) | normal | 0.101" (1.4, 7.2, 31.3) | 35% (-0.1, 7.5, 31.3) | 28% (1.4, 12.6, 31.2) |
| 16 | L2 100 lb, shelf A (30,8) | normal | 0.086" (28.4, 7.5, 31.3) | 35% (29.9, 7.5, 31.3) | 27% (55.3, 13.8, 28.0) |
| 17 | L2 100 lb, 2A end (44,8) | normal | 0.051" (18.7, 15.0, 31.3) | 21% (44.3, 3.4, 31.3) | 23% (55.3, 13.8, 28.0) |
| 18 | L2 100 lb, shelf B outer strip (52,-20) | normal | 0.053" (50.9, -19.4, 31.3) | 33% (51.9, -20.2, 31.3) | 23% (56.8, -43.8, 17.9) |
| 19 | L2 200 lb leaning on 2A end (43,8) | short | 0.088" (19.4, 15.0, 31.3) | 24% (44.3, 3.4, 31.3) | 27% (55.3, 13.8, 28.0) |
| 20 | Acc desk 50 lb spread (typing) | normal | 0.063" (45.0, -45.1, 19.6) | 28% (45.0, -45.1, 19.6) | 16% (56.8, -43.8, 17.9) |
| 21 | Acc desk 100 lb lean, front edge middle (45,-63.5) | short | 0.116" (44.3, -64.1, 19.6) | 28% (58.2, -63.3, 19.6) | 55% (45.0, -63.3, 19.5) |
| 22 | Acc desk 100 lb lean, outer front corner (59,-63.5) | short | 0.086" (60.0, -64.1, 19.6) | 25% (58.2, -63.3, 19.6) | 41% (56.8, -43.8, 17.9) |
| 23 | Acc desk 100 lb lean, inner front corner (31,-63.5) | short | 0.129" (30.0, -64.1, 19.6) | 23% (58.2, -63.3, 19.6) | 43% (31.1, -48.2, 6.0) |
| 24 | Moving: 150 lb push along +x, all feet hold | short | 0.018" (8.0, 0.0, 31.3) | 13% (-30.0, -15.0, 0.0) | 20% (41.9, 11.3, -3.2) |
| 25 | Moving: 150 lb push along +y, all feet hold | short | 0.019" (15.7, 15.0, 0.7) | 29% (-30.0, -15.0, 0.7) | 24% (58.8, -1.2, -3.2) |
| 26 | Moving: 150 lb along +x, only Leg 2 feet catch | short | 0.024" (25.2, -6.1, 0.0) | 21% (30.6, -43.8, 0.7) | 186% (56.8, -43.8, -5.8) |
| 27 | Moving: 150 lb along +y, only Leg 1 feet catch | short | 0.031" (16.4, 15.0, 31.3) | 29% (-30.0, -15.0, 0.7) | 220% (-28.8, -11.8, -5.8) |
| 28 | Moving: 150 lb along -x, Leg 1 + corner post catch | short | 0.080" (20.8, 15.0, 0.7) | 17% (-27.5, 11.3, 0.7) | 27% (33.0, 12.6, 0.0) |
| 29 | Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | short | 0.021" (15.7, 10.0, 0.7) | 98% (-30.0, -15.0, 0.7) | 52% (-28.8, 11.8, -5.8) |
| 30 | Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | short | 0.021" (15.7, 8.6, 0.0) | 13% (33.2, -42.5, 0.0) | 53% (56.8, -43.8, -5.8) |

## Moving the bench (racking)

Horizontal shove spread over the level-1 top (short duration, x1.6). Sway = largest sideways movement of the plywood tops. Joints are modelled as in the rest of the FEM (face laps rigid, butts pinned), so the ladders' rigid cleat / mount laps carry the racking: see docs/structural-analysis.md for the joint check.

| Case | Sway | Worst members |
|---|---|---|
| Moving: 150 lb push along +x, all feet hold | 0.093" | Corner Truss X Horizontal 20%, Frame 1 Back Rail 19%, Frame 1 Back Rail Sister 17%, Corner Post 13%, Leg 2 Outer Post 12% |
| Moving: 150 lb push along +y, all feet hold | 0.101" | Frame 1 Outer Rail Y 24%, Leg 1 Back Post 14%, Leg 1 Front Post 12%, Corner Post 11%, Frame 1 Back Rail Sister 9% |
| Moving: 150 lb along +x, only Leg 2 feet catch | 2.879" | Leg 2 Outer Post 186%, Leg 2 Lower Stretcher 75%, Leg 2 Inner Post 74%, Frame 1 Leg 2 Mount 70%, Leg 2 Cleat L1 60% |
| Moving: 150 lb along +y, only Leg 1 feet catch | 6.640" | Leg 1 Front Post 220%, Leg 1 Back Post 207%, Leg 1 Lower Stretcher 135%, Frame 1 Leg 1 Mount 92%, Leg 1 Cleat L1 80% |
| Moving: 150 lb along -x, Leg 1 + corner post catch | 0.234" | Frame 1 Back Rail Sister 27%, Leg 1 Front Post 27%, Corner Truss X Horizontal 26%, Frame 1 Back Rail 25%, Leg 1 Back Post 18% |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | 0.628" | Leg 1 Back Post 52%, Leg 1 Front Post 51%, Leg 1 Cleat L1 26%, Frame 1 Leg 1 Mount 13%, Leg 1 Lower Stretcher 12% |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | 0.368" | Leg 2 Outer Post 53%, Leg 2 Inner Post 37%, Leg 2 Cleat L1 24%, Acc Mount Inner Upright 15%, Frame 1 Leg 2 Mount 11% |

Leg ladder movement at frame level (in its own plane = racking; out of plane = the ladder bending sideways, i.e. the bench twisting about that leg):

| Case | Ladder | In-plane | Out-of-plane |
|---|---|---|---|
| Moving: 150 lb push along +x, all feet hold | Leg 1 | 0.005" | 0.057" |
| Moving: 150 lb push along +x, all feet hold | Leg 2 | 0.018" | 0.014" |
| Moving: 150 lb push along +y, all feet hold | Leg 1 | 0.022" | 0.010" |
| Moving: 150 lb push along +y, all feet hold | Leg 2 | 0.004" | 0.061" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 1 | 2.013" | 2.101" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 2 | 0.115" | 0.694" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 1 | 0.160" | 0.828" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 2 | 2.471" | 5.615" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 1 | 0.014" | 0.148" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 2 | 0.210" | 0.035" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 1 | 0.075" | 0.076" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 2 | 0.217" | 0.553" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 1 | 0.242" | 0.283" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 2 | 0.069" | 0.088" |
