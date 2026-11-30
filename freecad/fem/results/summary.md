# FEM results (CalculiX, freecad/fem_run.py)

Model: 14378 nodes, 13904 elements, 225 rigid links, 40 hanger pins. Plywood cross-axis stiffness 35%.

Utilization = stress / allowable (plywood 1200 along / 600 across, 2x4 1312 psi; x1.6 for short-duration cases). Strength factor = 1 / utilization (allowables already carry the code safety margin of about 2).

| # | Case | Duration | Max top deflection (where) | Plywood utilization (where) | Framing utilization (where) |
|---|---|---|---|---|---|
| 1 | 30 psf on both levels | normal | 0.125" (15.0, 4.3, 31.3) | 50% (-27.0, 14.2, 31.3) | 46% (-30.0, 11.5, -0.8) |
| 2 | L1 250 lb, centre of wing A (0,0) | normal | 0.097" (1.5, 1.4, 0.0) | 35% (0.0, 2.0, 0.0) | 52% (0.0, 0.8, 0.0) |
| 3 | L1 250 lb, front edge mid A (0,-14) | normal | 0.160" (0.8, -15.0, 0.0) | 47% (-27.0, -13.2, 0.0) | 76% (0.0, -12.5, 0.0) |
| 4 | L1 250 lb, inner Y mid-span (30.75,-15) | normal | 0.077" (30.0, -15.0, 0.0) | 23% (32.2, -42.0, 0.0) | 44% (33.0, -15.0, 0.0) |
| 5 | L1 250 lb, wing-B corner field (45,0) | normal | 0.069" (44.2, 1.4, 0.0) | 63% (45.0, 0.8, 0.0) | 22% (32.2, 13.5, -3.5) |
| 6 | L1 250 lb, wing-B corner field (45,-7) | normal | 0.059" (45.0, -8.7, 0.0) | 53% (45.8, -8.0, 0.0) | 28% (45.8, -3.8, 0.0) |
| 7 | L1 250 lb, on 1A/1B seam (45,-15.5) | normal | 0.048" (44.2, -15.4, 0.0) | 20% (32.2, -42.0, 0.0) | 39% (45.0, -14.2, -3.5) |
| 8 | L1 250 lb, 1B centre (45,-22.5) | normal | 0.038" (38.2, -15.0, 0.0) | 16% (32.2, -42.0, 0.0) | 23% (60.0, -15.0, 0.0) |
| 9 | L1 250 lb, 1B west bay (39,-22.5) | normal | 0.065" (38.2, -21.8, 0.0) | 55% (39.0, -22.5, 0.0) | 30% (31.5, -15.4, 0.0) |
| 10 | L1 250 lb, 1B east bay (52,-22.5) | normal | 0.070" (52.5, -22.5, 0.0) | 60% (52.5, -22.5, 0.0) | 33% (60.0, -21.8, 0.0) |
| 11 | L1 250 lb, on 1B/1C seam (45,-30.5) | normal | 0.030" (45.0, -30.8, 0.0) | 30% (45.0, -30.8, 0.0) | 36% (45.0, -29.2, 0.0) |
| 12 | L1 250 lb, 1C centre (45,-37.5) | normal | 0.044" (45.0, -36.8, 0.0) | 68% (45.0, -36.8, 0.0) | 20% (33.5, -43.5, -6.2) |
| 13 | L1 400 lb kneeling over inner Y (30.75,-20) | short | 0.103" (30.0, -15.0, 0.0) | 20% (32.2, -42.0, 0.0) | 39% (33.0, -21.0, 0.0) |
| 14 | L1 400 lb kneeling in wing-B field (35,-20) | short | 0.104" (35.2, -19.5, 0.0) | 45% (35.2, -20.2, 0.0) | 36% (31.5, -21.0, -3.5) |
| 15 | L2 100 lb, shelf A centre (0,8) | normal | 0.081" (0.8, 7.5, 31.3) | 35% (0.0, 7.5, 31.3) | 20% (2.2, 2.5, 31.2) |
| 16 | L2 100 lb, shelf A (30,8) | normal | 0.073" (28.5, 7.5, 31.3) | 36% (30.0, 7.5, 31.3) | 22% (56.5, 15.0, 27.8) |
| 17 | L2 100 lb, 2A end (44,8) | normal | 0.040" (19.5, 15.0, 31.3) | 15% (-27.0, 14.2, 31.3) | 21% (56.5, 15.0, 27.8) |
| 18 | L2 100 lb, shelf B outer strip (52,-20) | normal | 0.050" (51.3, -19.5, 31.3) | 35% (51.9, -19.5, 31.3) | 17% (45.0, -17.2, 31.2) |
| 19 | L2 200 lb leaning on 2A end (43,8) | short | 0.069" (20.2, 15.0, 31.3) | 15% (-27.0, 14.2, 31.3) | 23% (56.5, 15.0, 27.8) |
