## Accessory desk mount on Leg 2 (rev 2)

Accessory desk mount on Leg 2 (rev 2): outer post alone vs two brackets; with/without plates and gussets.

The accessory desk (placeholder "Accessory Desk": 30 x 19.0, x 30.05..60.05, y -64.08..-45.065, top z 19.71,
46.7" above the floor) sits in front of Leg 2's outside face (y = -45). Rev 2: the top is 1/2" plywood, so the arm tops
are at z 19.21. A 1x2 apron on edge under the front edge (y -64.08..-63.33) stiffens the 1/2" top; both arms end
against it, 3/4" back from the front edge (tip y -63.33), hidden under the top.

Bracket, one per support line (x 58.25 on the outer post, x 31.75 on the inner post):
- Upright: 2x4 against the post's front face.
- Arm:     2x4 on edge, top z 19.21, to y -63.33.
- Brace:   2x4 at 45 deg, upright front face to arm underside (outer edge meets the arm at y -59.5).
- Bolts:   2 x 3/8"-16 per bracket through post + upright, head on the post's back (inside) face, tee-nut let into the
           upright's front face. The inner post stops at z 0, so the inner upright runs down and bolts at z -9 and -23
           (clear of Cleat L1 and the frame mount behind the post, z -7..0). The outer bolts are at z 3.5 and 13.

Variants:
- A    outer post only: rev-1 T bracket on the outer post + a 2x4-on-edge desk frame cantilevered to x 30 (rigid joints).
- B-T+G  rev 1: plate (2x4 flat on the post) + upright on edge = T section, 1/2" ply gussets (rigid joints).
- B-T    as rev 1 without gussets: arm butted to the plate and brace ends are pins (screwed butt joints).
- B-U    no plates, no gussets: upright = one 2x4 on edge (1.5 x 3.5, the 1.5 face on the post), arm on top of it with
         a glued end half-lap; modelled as pins at the arm-upright corner and both brace ends (conservative).

Model: 3D frame (Euler-Bernoulli beams, St-Venant torsion, end releases by static condensation). Posts are continuous
beams on pins where the leg is held: floor (z -27), level-1 mount bolts (z -1.75) and, for the outer post, the level-2
mount (z 29.5). Bolts are springs: 41,335 lb/in shear (NDS slip modulus, 3/8") and 150,000 lb/in axial. Upright-to-post
bearing is a row of compression-only springs, iterated until the contact set is stable. Desk load goes to the arms by the
lever rule along x and is spread along each arm by desk depth. The desk board itself is checked separately as an
orthotropic plywood grillage on the two arm lines.

### Basis

- Loads: 1/2" ply desk 6 lb + mount self-weight; service live 50 lb spread over the desk; short-duration 100 lb on the front edge (y -64.08) at the middle or a corner, on top of service.
- 2x4 allowables: Fb 1312, Fv 135, Fc 1322 psi (with column stability for the brace, 15.6" pinned, 1.5" weak axis), x1.6 short-duration. Stress = |N|/A + |My|/Sy + |Mz|/Sz; shear = 1.5V/A + torsion.
- Upright stiffness for forward tipping: T section 22.8 in^4; one 2x4 on edge 5.36 in^4; the post alone (weak axis) 0.98 in^4.
- Bolt 3/8" single shear (1.5" on 1.5", NDS yield): 304 lb along the grain, 147 lb across, x1.6 short-duration. Tension limit: 1" OD tee-nut / washer crushing side grain, Fc_perp x Cb x A = 382 lb (no duration increase). Through-bolts have no withdrawal value.
- Typing limit: 1/8" at the front edge under the 50 lb live load, brackets + desk board.

### A: outer post only (T bracket + cantilevered desk frame)

Bracket sag at the front edge from the 50 lb live load: inner corner 0.157", middle 0.082", outer corner 0.007".

| Case | bracket sag at front edge in / mid / out | governing check | utilisation | worst bolt | post stress out / in |
|---|---|---|---|---|---|
| service: desk + 50 lb spread | 0.198 / 0.104 / 0.009" | outer arm shear+torsion 93/135 psi | 0.69 | outer bolt z 3.5 shear 92/159 lb (0.58) | 370 / 0 psi |
| short: + 100 lb front edge, middle | 0.754 / 0.396 / 0.039" | outer arm shear+torsion 402/216 psi | 1.86 | outer bolt z 3.5 shear 236/251 lb (0.94) | 1281 / 0 psi |
| short: + 100 lb front edge, inner corner | 1.315 / 0.659 / 0.003" | outer arm shear+torsion 720/216 psi | 3.33 | outer bolt z 3.5 shear 390/243 lb (1.61) | 1511 / 0 psi |
| short: + 100 lb front edge, outer corner | 0.192 / 0.133 / 0.075" | outer bolt z 13 tension 333/382 lb | 0.87 | outer bolt z 13 tension 333/382 lb (0.87) | 1052 / 0 psi |

Worst utilisation: **3.33** (outer arm shear+torsion 720/216 psi).

### B-T+G: two brackets, T + gussets (rev 1)

Bracket sag at the front edge from the 50 lb live load: inner corner 0.004", middle 0.006", outer corner 0.008".

| Case | bracket sag at front edge in / mid / out | governing check | utilisation | worst bolt | post stress out / in |
|---|---|---|---|---|---|
| service: desk + 50 lb spread | 0.005 / 0.008 / 0.010" | outer bolt z 13 tension 40/382 lb | 0.10 | outer bolt z 13 tension 40/382 lb (0.10) | 117 / 76 psi |
| short: + 100 lb front edge, middle | 0.023 / 0.032 / 0.042" | outer bolt z 13 tension 165/382 lb | 0.43 | outer bolt z 13 tension 165/382 lb (0.43) | 473 / 296 psi |
| short: + 100 lb front edge, inner corner | 0.047 / 0.025 / 0.003" | inner bolt z -9 tension 243/382 lb | 0.64 | inner bolt z -9 tension 243/382 lb (0.64) | 72 / 546 psi |
| short: + 100 lb front edge, outer corner | -0.002 / 0.039 / 0.080" | outer bolt z 13 tension 307/382 lb | 0.80 | outer bolt z 13 tension 307/382 lb (0.80) | 874 / 46 psi |

Worst utilisation: **0.80** (outer bolt z 13 tension 307/382 lb).

### B-T: two brackets, T, no gussets

Bracket sag at the front edge from the 50 lb live load: inner corner 0.004", middle 0.006", outer corner 0.008".

| Case | bracket sag at front edge in / mid / out | governing check | utilisation | worst bolt | post stress out / in |
|---|---|---|---|---|---|
| service: desk + 50 lb spread | 0.005 / 0.008 / 0.010" | outer bolt z 13 tension 40/382 lb | 0.10 | outer bolt z 13 tension 40/382 lb (0.10) | 117 / 76 psi |
| short: + 100 lb front edge, middle | 0.023 / 0.033 / 0.042" | outer bolt z 13 tension 166/382 lb | 0.44 | outer bolt z 13 tension 166/382 lb (0.44) | 473 / 296 psi |
| short: + 100 lb front edge, inner corner | 0.049 / 0.026 / 0.003" | inner bolt z -9 tension 243/382 lb | 0.64 | inner bolt z -9 tension 243/382 lb (0.64) | 72 / 546 psi |
| short: + 100 lb front edge, outer corner | -0.002 / 0.040 / 0.081" | outer bolt z 13 tension 309/382 lb | 0.81 | outer bolt z 13 tension 309/382 lb (0.81) | 875 / 46 psi |

Worst utilisation: **0.81** (outer bolt z 13 tension 309/382 lb).

### B-U: two brackets, upright only, no plates, no gussets

Bracket sag at the front edge from the 50 lb live load: inner corner 0.013", middle 0.010", outer corner 0.008".

| Case | bracket sag at front edge in / mid / out | governing check | utilisation | worst bolt | post stress out / in |
|---|---|---|---|---|---|
| service: desk + 50 lb spread | 0.015 / 0.013 / 0.010" | outer bolt z 13 tension 39/382 lb | 0.10 | outer bolt z 13 tension 39/382 lb (0.10) | 116 / 73 psi |
| short: + 100 lb front edge, middle | 0.070 / 0.056 / 0.042" | outer bolt z 13 tension 167/382 lb | 0.44 | outer bolt z 13 tension 167/382 lb (0.44) | 475 / 291 psi |
| short: + 100 lb front edge, inner corner | 0.136 / 0.067 / -0.002" | inner bolt z -9 tension 274/382 lb | 0.72 | inner bolt z -9 tension 274/382 lb (0.72) | 71 / 539 psi |
| short: + 100 lb front edge, outer corner | 0.003 / 0.044 / 0.085" | outer bolt z 13 tension 310/382 lb | 0.81 | outer bolt z 13 tension 310/382 lb (0.81) | 879 / 43 psi |

Worst utilisation: **0.81** (outer bolt z 13 tension 310/382 lb).

### Desk board between and beyond the arms

Orthotropic plywood grillage, face grain along the 30" length, supported on the two arm lines (x 31.75, 58.25; y -63.33..-45.065, treated as rigid: the bracket sag above adds to it). Overhangs: 1.7" past each arm centre, 0.75" past the arm tips, the back edge free. APA span-rated values: 1/2" (32/16) EI 125,000 / 25,000 lb-in^2/ft, FbS 370 lb-in/ft along the face grain; 3/4" (48/24) EI 300,000 / 100,000, FbS 750 for reference. Strip torsion G t^3/6 per width, G 90,000 psi (as plywood_tops.py). Leans are a 4" x 2" hand patch at the front edge; forearms are 5 patches of 10 lb, 3" x 3", 1" in from the edge. Apron = 1x2 or 1x3 on edge glued and screwed under the front edge, ends screwed into the arm ends; apron stress vs 1312 psi (x1.6 short).

| Board | case | max sag | front edge mid | front corner | ply M along grain / FbS | apron stress / allow |
|---|---|---|---|---|---|---|
| 1/2" ply | 50 lb spread | 0.053" | 0.053" | -0.011" | 91 / 370 (0.25) | - |
| 1/2" ply | 50 lb forearms near the front edge | 0.138" | 0.138" | -0.027" | 245 / 370 (0.66) | - |
| 1/2" ply | 100 lb lean, front-edge middle (short) | 0.524" | 0.524" | -0.085" | 1316 / 592 (2.22) | - |
| 1/2" ply | 100 lb lean, front corner (short) | 0.024" | 0.022" | -0.005" | 274 / 592 (0.46) | - |
| 1/2" ply + 1x2 apron | 50 lb spread | 0.053" | 0.010" | -0.002" | 92 / 370 (0.25) | 142 / 1312 (0.11) |
| 1/2" ply + 1x2 apron | 50 lb forearms near the front edge | 0.037" | 0.026" | -0.005" | 63 / 370 (0.17) | 370 / 1312 (0.28) |
| 1/2" ply + 1x2 apron | 100 lb lean, front-edge middle (short) | 0.097" | 0.094" | -0.018" | 276 / 592 (0.47) | 1540 / 2099 (0.73) |
| 1/2" ply + 1x2 apron | 100 lb lean, front corner (short) | 0.004" | 0.004" | -0.001" | 140 / 592 (0.24) | 84 / 2099 (0.04) |
| 1/2" ply + 1x3 apron | 50 lb spread | 0.054" | 0.002" | -0.001" | 93 / 370 (0.25) | 60 / 1312 (0.05) |
| 1/2" ply + 1x3 apron | 50 lb forearms near the front edge | 0.027" | 0.006" | -0.001" | 46 / 370 (0.12) | 156 / 1312 (0.12) |
| 1/2" ply + 1x3 apron | 100 lb lean, front-edge middle (short) | 0.044" | 0.024" | -0.005" | 169 / 592 (0.29) | 640 / 2099 (0.31) |
| 1/2" ply + 1x3 apron | 100 lb lean, front corner (short) | 0.002" | 0.001" | -0.000" | 140 / 592 (0.24) | 33 / 2099 (0.02) |
| 3/4" ply | 50 lb spread | 0.022" | 0.022" | -0.004" | 91 / 750 (0.12) | - |
| 3/4" ply | 50 lb forearms near the front edge | 0.052" | 0.052" | -0.010" | 224 / 750 (0.30) | - |
| 3/4" ply | 100 lb lean, front-edge middle (short) | 0.191" | 0.191" | -0.031" | 1182 / 1200 (0.99) | - |
| 3/4" ply | 100 lb lean, front corner (short) | 0.009" | 0.008" | -0.002" | 257 / 1200 (0.21) | - |

### Comparison (typing sag = bracket + 1/2" board, worst point)

| Variant | typing sag, 50 lb spread: bare 1/2" / with 1x2 apron | forearms near the edge: bare / 1x2 apron | brackets: worst utilisation | governs |
|---|---|---|---|---|
| A | 0.210 / 0.211" | 0.295 / 0.194" | 3.33 | outer arm shear+torsion 720/216 psi |
| B-T+G | 0.061 / 0.062" | 0.146 / 0.045" | 0.80 | outer bolt z 13 tension 307/382 lb |
| B-T | 0.061 / 0.062" | 0.146 / 0.045" | 0.81 | outer bolt z 13 tension 309/382 lb |
| B-U | 0.065 / 0.066" | 0.150 / 0.050" | 0.81 | outer bolt z 13 tension 310/382 lb |

Findings:
- A (outer post only) still fails: the far front corner hangs on 2x4 torsion, 28" from the only support.
- Gussets are not needed. Without them the bracket is a triangle (arm in tension, brace in compression) and the joints
  only carry axial force; the pinned model differs from the rigid one by a few thousandths of an inch.
- Plates are not needed. A single 2x4 on edge as the upright is 5.4x stiffer for tipping than the post's weak axis and
  the T was far stronger than required. Bolting through the upright's 1.5" face into the post works: the bolt is 0.56"
  (1.5D) from each side of the 1.5" face, which NDS accepts for load along the grain (vertical, the governing direction).
  Sideways (x) load on these bolts is small; across the grain NDS wants 4D (1.5") from the loaded edge, so treat any
  sideways shear in the upright as carried by the desk screwed to both arms, not the bolt alone.
- The inner bracket has nothing closer to bolt to: the inner post stops at z 0, the upper stretcher (z -3.5..0) is only
  3.5" tall, starts at x 33.5 and already carries the leg bolt heads at z -1.75, and Cleat L1 is on the back face. So the
  inner upright runs down to two bolts in the inner post at z -9 and -23 (14" couple).
- Two bolts per bracket are enough. The governing check is tension in the top bolt when someone leans on a front corner.
- 1/2" ply top: fine for the 50 lb spread typing load (0.05" board + 0.01" brackets), but a 100 lb lean at the middle of
  the front edge overstresses it about 2.2x and sags it about 1/2". The smallest fix is a 1x2 on edge glued and screwed
  under the front edge, ends screwed into the arm ends: ply 0.47, apron 0.73, sag under 0.1". Widening the arm spacing
  is not possible (the arms sit on the posts) and would only lengthen the weak span.
- Recommended: B-U + 1x2 apron. Three 2x4 pieces per bracket, 2 bolts each, no plates, no gussets.

