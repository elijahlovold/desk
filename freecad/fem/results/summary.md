# FEM results (CalculiX, freecad/fem_run.py)

Model: 17666 nodes, 17099 elements, 254 rigid links, 45 hanger pins. Plywood cross-axis stiffness 35%.

Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).

| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |
|---|---|---|---|---|---|
| 1 | 30 psf on both levels | normal | 0.144" (14.4, 0.0, 31.3) | 50% (-27.3, 14.5, 31.3) | 56% (-30.0, 11.6, -0.7) |
| 2 | L1 250 lb, centre of wing A (0,0) | normal | 0.114" (1.8, -1.2, 0.0) | 33% (0.3, -1.8, 0.0) | 58% (0.3, 0.8, 0.0) |
| 3 | L1 250 lb, front edge mid A (0,-14) | normal | 0.202" (1.1, -15.0, 0.0) | 57% (-27.3, -13.3, 0.0) | 92% (0.3, -12.7, 0.0) |
| 4 | L1 250 lb, inner Y mid-span (30.75,-15) | normal | 0.099" (30.0, -15.0, 0.0) | 41% (31.7, -15.3, 0.0) | 52% (33.7, -15.5, 0.0) |
| 5 | L1 250 lb, wing-B corner field (45,0) | normal | 0.073" (44.2, 0.8, 0.0) | 66% (44.9, 0.1, 0.0) | 29% (33.0, 12.7, -3.4) |
| 6 | L1 250 lb, wing-B corner field (45,-7) | normal | 0.058" (44.2, -8.8, 0.0) | 45% (45.7, -8.1, 0.0) | 32% (45.7, -4.7, 0.0) |
| 7 | L1 250 lb, on 1A/1B seam (45,-15.5) | normal | 0.054" (42.7, -15.0, 0.0) | 30% (31.7, -42.3, 0.0) | 45% (44.9, -15.6, -3.4) |
| 8 | L1 250 lb, 1B centre (45,-22.5) | normal | 0.043" (39.2, -15.0, 0.0) | 26% (31.7, -42.3, 0.0) | 27% (32.3, -14.9, 0.0) |
| 9 | L1 250 lb, 1B west bay (39,-22.5) | normal | 0.069" (38.6, -21.8, 0.0) | 52% (38.6, -22.5, 0.0) | 36% (32.3, -14.8, 0.0) |
| 10 | L1 250 lb, 1B east bay (52,-22.5) | normal | 0.073" (52.4, -22.5, 0.0) | 60% (52.4, -22.5, 0.0) | 40% (59.0, -21.8, 0.0) |
| 11 | L1 250 lb, on 1B/1C seam (45,-30.5) | normal | 0.033" (30.0, -15.0, 0.0) | 29% (45.0, -30.7, 0.0) | 39% (44.9, -29.3, 0.0) |
| 12 | L1 250 lb, 1C centre (45,-37.5) | normal | 0.045" (45.0, -36.8, 0.0) | 71% (45.0, -37.5, 0.0) | 18% (33.4, -43.7, -6.0) |
| 13 | L1 400 lb kneeling over inner Y (30.75,-20) | short | 0.134" (30.0, -19.7, 0.0) | 37% (31.7, -20.4, 0.0) | 49% (32.3, -21.8, 0.0) |
| 14 | L1 400 lb kneeling in wing-B field (35,-20) | short | 0.112" (35.1, -19.7, 0.0) | 39% (35.1, -19.7, 0.0) | 42% (32.3, -21.5, 0.0) |
| 15 | L2 100 lb, shelf A centre (0,8) | normal | 0.088" (1.5, 7.2, 31.3) | 35% (-0.0, 7.5, 31.3) | 24% (1.5, 12.7, 31.2) |
| 16 | L2 100 lb, shelf A (30,8) | normal | 0.076" (28.5, 7.5, 31.3) | 36% (30.0, 7.5, 31.3) | 27% (55.9, 14.0, 27.9) |
| 17 | L2 100 lb, 2A end (44,8) | normal | 0.043" (18.8, 15.0, 31.3) | 18% (44.3, 3.5, 31.3) | 25% (55.9, 14.0, 27.9) |
| 18 | L2 100 lb, shelf B outer strip (52,-20) | normal | 0.048" (50.8, -20.0, 31.3) | 33% (52.0, -20.0, 31.3) | 20% (56.6, -43.7, 17.4) |
| 19 | L2 200 lb leaning on 2A end (43,8) | short | 0.074" (19.6, 15.0, 31.3) | 20% (44.3, 3.5, 31.3) | 28% (55.9, 14.0, 27.9) |
| 20 | Acc desk 50 lb spread (typing) | normal | 0.065" (45.0, -45.1, 19.1) | 29% (45.0, -45.1, 19.1) | 14% (56.6, -43.7, 18.1) |
| 21 | Acc desk 100 lb lean, front edge middle (45,-63.5) | short | 0.104" (44.3, -64.1, 19.1) | 28% (58.3, -63.3, 19.1) | 54% (45.0, -63.3, 19.1) |
| 22 | Acc desk 100 lb lean, outer front corner (59,-63.5) | short | 0.075" (60.0, -64.1, 19.1) | 26% (58.3, -63.3, 19.1) | 35% (56.6, -43.7, 18.1) |
| 23 | Acc desk 100 lb lean, inner front corner (31,-63.5) | short | 0.106" (30.0, -64.1, 19.1) | 23% (31.7, -63.3, 19.1) | 37% (31.0, -48.4, 5.5) |
| 24 | Moving: 150 lb push along +x, all feet hold | short | 0.016" (8.8, 0.0, 31.3) | 15% (-30.0, -15.0, 0.0) | 16% (44.9, 12.7, -3.4) |
| 25 | Moving: 150 lb push along +y, all feet hold | short | 0.017" (15.8, 15.0, 0.7) | 30% (-30.0, -15.0, 0.7) | 24% (59.0, -0.6, -3.4) |
| 26 | Moving: 150 lb along +x, only Leg 2 feet catch | short | 0.021" (18.0, 6.5, 0.0) | 18% (31.7, -43.7, 0.0) | 154% (56.6, -43.7, -6.0) |
| 27 | Moving: 150 lb along +y, only Leg 1 feet catch | short | 0.026" (15.8, 15.0, 31.3) | 30% (-30.0, -15.0, 0.7) | 182% (-28.7, -11.6, -6.0) |
| 28 | Moving: 150 lb along -x, Leg 1 + corner post catch | short | 0.068" (21.6, 12.0, 0.7) | 15% (-27.3, 11.3, 0.7) | 23% (44.9, 12.7, -3.4) |
| 29 | Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | short | 0.019" (15.8, 9.9, 0.0) | 103% (-30.0, -15.0, 0.7) | 43% (-28.7, 11.6, -6.0) |
| 30 | Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | short | 0.018" (15.8, 9.2, 0.0) | 10% (32.3, -42.3, 0.0) | 46% (56.6, -43.7, -6.0) |

## Moving the bench (racking)

Horizontal shove spread over the level-1 top (short duration, x1.6). Sway = largest sideways movement of the plywood tops. Joints are modelled as in the rest of the FEM (face laps rigid, butts pinned), so the ladders' rigid cleat / mount laps carry the racking: see docs/structural-analysis.md for the joint check.

| Case | Sway | Worst members |
|---|---|---|
| Moving: 150 lb push along +x, all feet hold | 0.078" | Corner Truss X Horizontal 16%, Frame 1 Back Rail 15%, Frame 1 Back Rail Sister 14%, Corner Post 12%, Leg 2 Outer Post 10% |
| Moving: 150 lb push along +y, all feet hold | 0.083" | Frame 1 Outer Rail Y 24%, Leg 1 Back Post 13%, Leg 1 Front Post 10%, Corner Post 10%, Corner Truss X Horizontal 8% |
| Moving: 150 lb along +x, only Leg 2 feet catch | 2.221" | Leg 2 Outer Post 154%, Leg 2 Lower Stretcher 63%, Leg 2 Inner Post 62%, Frame 1 Leg 2 Mount 60%, Leg 2 Cleat L1 51% |
| Moving: 150 lb along +y, only Leg 1 feet catch | 5.115" | Leg 1 Front Post 182%, Leg 1 Back Post 172%, Leg 1 Lower Stretcher 112%, Frame 1 Leg 1 Mount 77%, Leg 1 Cleat L1 67% |
| Moving: 150 lb along -x, Leg 1 + corner post catch | 0.189" | Corner Truss X Horizontal 23%, Frame 1 Back Rail 23%, Frame 1 Back Rail Sister 22%, Leg 1 Front Post 22%, Frame 1 Outer Rail Y 17% |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | 0.469" | Leg 1 Back Post 43%, Leg 1 Front Post 42%, Leg 1 Cleat L1 22%, Frame 1 Leg 1 Mount 11%, Leg 1 Lower Stretcher 10% |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | 0.286" | Leg 2 Outer Post 46%, Leg 2 Inner Post 32%, Leg 2 Cleat L1 22%, Acc Mount Inner Upright 12%, Frame 1 Leg 2 Mount 10% |

Leg ladder movement at frame level (in its own plane = racking; out of plane = the ladder bending sideways, i.e. the bench twisting about that leg):

| Case | Ladder | In-plane | Out-of-plane |
|---|---|---|---|
| Moving: 150 lb push along +x, all feet hold | Leg 1 | 0.004" | 0.048" |
| Moving: 150 lb push along +x, all feet hold | Leg 2 | 0.014" | 0.012" |
| Moving: 150 lb push along +y, all feet hold | Leg 1 | 0.018" | 0.009" |
| Moving: 150 lb push along +y, all feet hold | Leg 2 | 0.003" | 0.051" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 1 | 1.555" | 1.623" |
| Moving: 150 lb along +x, only Leg 2 feet catch | Leg 2 | 0.094" | 0.530" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 1 | 0.132" | 0.640" |
| Moving: 150 lb along +y, only Leg 1 feet catch | Leg 2 | 1.906" | 4.323" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 1 | 0.011" | 0.124" |
| Moving: 150 lb along -x, Leg 1 + corner post catch | Leg 2 | 0.170" | 0.030" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 1 | 0.061" | 0.057" |
| Racking: 150 lb along +y over Leg 1, only Leg 1 feet catch | Leg 2 | 0.161" | 0.415" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 1 | 0.186" | 0.222" |
| Racking: 150 lb along +x over Leg 2, only Leg 2 feet catch | Leg 2 | 0.056" | 0.069" |
