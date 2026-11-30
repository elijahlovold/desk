## Accessory desk mount on Leg 2

Accessory desk mount on Leg 2: outer post alone vs a second bracket on the inner post.

The accessory desk (placeholder "Accessory Desk": 30 x 18.8, x 30.05..60.05, y -63.83..-45.065, top z 19.71,
46.7" above the floor) sits in front of Leg 2's outside face (y = -45). Assumed a 3/4" board, so its underside and
the arm tops are at z 18.96.

Bracket ("T-bracket"), one per support line:
- Plate:   2x4 flat on the leg post's front face (x 3.5 wide, y -46.5..-45).
- Upright: 2x4 on edge glued + screwed to the plate's front face (1.5 wide in x, y -50..-46.5). Plate + upright = a T
  section, so the bracket is stiff for the forward-tipping moment, unlike the 1.5"-deep post.
- Arm:     2x4 on edge, top at z 18.96, from the plate to y -63.25 (the desk overhangs 0.58").
- Brace:   2x4 at 45 deg, upright front face (z 5.51..10.46) to arm underside (y -55..-59.95).
- Gussets: 1/2" plywood both sides of the arm / upright / brace corner. All glued; nothing glued to the leg.
- Bolts:   3/8"-16 x 6-1/2" through post + plate + upright, head on the post's back (inside) face, tee-nut let into the
  upright's front face. Unscrew 2 bolts per bracket from inside the bench and the bracket lifts off.

Options:
- A, outer post only: one T-bracket on the outer post (x 58.25) + a 2x4-on-edge desk frame (back rail cantilevered to
  x 30.05, a left arm at x 31.75 and a front rail), all joints rigid (optimistic).
- B, two brackets: the outer T-bracket + a long T-bracket on the inner post (x 31.75). The inner post stops at z 0,
  so its plate/upright runs from z -25.5 up to the arm and bolts to the post at z -9 and -23 (clear of Cleat L1 and
  the frame mount behind, z -7..0).

Model: 3D frame (Euler-Bernoulli beams with St-Venant torsion). Posts are continuous beams with pinned supports where
the leg is held: floor (z -27), level-1 mount bolts (z -1.75), and, for the outer post, the level-2 mount (z 29.5).
Bolts are springs: 41,335 lb/in shear (NDS slip modulus, 3/8") and 150,000 lb/in axial. Plate-to-post bearing is a row of
compression-only springs, iterated until the contact set is stable. Desk load goes to the arms by the lever rule along x
(desk spans between the arms), spread along each arm by desk depth.

### Basis

- Loads: desk self-weight 10 lb (assumed 3/4" ply) + mount self-weight (SPF 26 pcf); service live 50 lb spread over the desk; short-duration 100 lb on the front edge (y -63.83), at the middle or a corner, on top of the service load.
- Allowables: Fb 1312 psi, Fv 135 psi (x1.6 for the short-duration cases). Stress = |N|/A + |My|/Sy + |Mz|/Sz (biaxial added), shear = 1.5V/A + torsion (Roark rectangle; T: T*t/J).
- T section (2x4 plate + 2x4 upright glued): I = 22.8 in^4 for forward tipping (the post alone: 0.98 in^4, weak axis), S = 7.58 in^3.
- Bolt 3/8", single shear 1.5" plate on 1.5" post (upright ignored): Z = 304 lb along the grain (vertical, mode II), 147 lb across (sideways, mode II), x1.6 short-duration. Tension: 1" OD tee-nut / washer on side grain, Fc_perp x Cb x A = 382 lb (no duration increase). Through-bolts have no withdrawal value; tension is limited by the tee-nut or washer crushing the wood.
- Deflection limit for typing: 1/8" at the desk front edge under the 50 lb live load (and under service).

### Option A: outer post only (T-bracket + cantilevered desk frame)

Front-edge sag from the 50 lb live load alone: inner corner 0.151", middle 0.079", outer corner 0.007".

| Case | front edge sag in / mid / out | worst member: stress / allow | worst shear+torsion / allow | post stress (outer / inner) | worst bolt: shear / Z | worst bolt tension / cap |
|---|---|---|---|---|---|---|
| service: desk + 50 lb spread | 0.203 / 0.106 / 0.010" | back rail (cantilever): 260 / 1312 | outer arm: 101 / 135 | 392 / 0 psi | outer bolt z 3.75: 100 / 158 lb | outer bolt z 13: 86 / 382 lb |
| short: + 100 lb front edge, middle (x 45) | 0.735 / 0.387 / 0.039" | outer brace: 759 / 2099 | outer arm: 416 / 216 | 1296 / 0 psi | outer bolt z 3.75: 247 / 250 lb | outer bolt z 13: 332 / 382 lb |
| short: + 100 lb front edge, inner corner (x 30) | 1.272 / 0.638 / 0.004" | outer brace: 1314 / 2099 | outer arm: 742 / 216 | 1527 / 0 psi | outer bolt z 3.75: 406 / 242 lb | outer bolt z 13: 332 / 382 lb |
| short: + 100 lb front edge, outer corner (x 60) | 0.198 / 0.135 / 0.073" | outer plate+upright (T): 296 / 2099 | outer arm: 90 / 216 | 1065 / 0 psi | outer bolt z 13: 129 / 360 lb | outer bolt z 13: 331 / 382 lb |

Worst utilisation (demand / allowable) over all cases and checks: **3.43**.

### Option B: two T-brackets, outer post + inner post

Front-edge sag from the 50 lb live load alone: inner corner 0.004", middle 0.006", outer corner 0.008".

| Case | front edge sag in / mid / out | worst member: stress / allow | worst shear+torsion / allow | post stress (outer / inner) | worst bolt: shear / Z | worst bolt tension / cap |
|---|---|---|---|---|---|---|
| service: desk + 50 lb spread | 0.005 / 0.008 / 0.010" | inner plate+upright (T): 39 / 1312 | inner plate+upright (T): 5 / 135 | 123 / 80 psi | outer bolt z 13: 20 / 304 lb | outer bolt z 13: 41 / 382 lb |
| short: + 100 lb front edge, middle (x 45) | 0.022 / 0.031 / 0.041" | inner plate+upright (T): 158 / 2099 | inner plate+upright (T): 19 / 216 | 475 / 297 psi | outer bolt z 13: 52 / 487 lb | outer bolt z 13: 164 / 382 lb |
| short: + 100 lb front edge, inner corner (x 30) | 0.045 / 0.024 / 0.004" | inner plate+upright (T): 294 / 2099 | inner plate+upright (T): 34 / 216 | 78 / 544 psi | inner bolt z -23: 76 / 487 lb | inner bolt z -9: 241 / 382 lb |
| short: + 100 lb front edge, outer corner (x 60) | -0.001 / 0.038 / 0.078" | outer arm: 166 / 2099 | outer arm: 32 / 216 | 872 / 50 psi | outer bolt z 13: 88 / 487 lb | outer bolt z 13: 303 / 382 lb |

Worst utilisation (demand / allowable) over all cases and checks: **0.79**.

### Desk board between the arms (option B)

3/4" ply desk spanning 26.5" between the arms (E 1.0e6 psi, full 18.8" depth): adds 0.018" at mid-span under the 50 lb spread load and 0.059" under 100 lb at mid-span. With the bracket sag above, the middle of the front edge under typing load stays under 1/8".

### Comparison

| | A: outer post only | B: two brackets |
|---|---|---|
| front edge sag, 50 lb live, worst point | 0.151" | 0.026" (incl. desk board) |
| worst utilisation, all cases | 3.43 | 0.79 |

Option A fails: the desk reaches 28" sideways from the only support, so the far front corner hangs on the back rail's torsion and the arm's twist (a 2x4 is very soft in torsion). Option B puts a support under each end of the desk and keeps every member and bolt within allowables.

Notes:
- A is modelled with rigid frame joints, so real A would be softer still. Bolting A's back rail straight to the post face removes the outer arm's twist but not the back rail's: a 100 lb lean at the far corner still puts about 1,600 in-lb of torsion into a 2x4 (about 800 psi shear vs 216). Only a closed plywood torsion box under the desk would fix that, which is not a lightweight add-on, and the outer post would still take the whole desk moment about its 1.5" weak axis.
- B's governing check is tension in the upper outer bolt (tee-nut crushing the upright's side grain) when someone leans on the outer front corner. A hex nut on a 1-1/4" fender washer instead of the tee-nut would raise it by about 60%.
- Bolt-hole slop is not in the model: match-drill bracket and post at 25/64" as for the leg bolts.
- Lumber stiffness varies about +-25%; the deflections in B are small enough that this doesn't matter.
