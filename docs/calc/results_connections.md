## Bolt capacities (3/8" bolt, single shear, allowable)

| Joint | Z per bolt | governing mode |
|---|---|---|
| Rail -> corner post (vertical load) | 209 lb | IIIs |
| Knee brace -> corner post (brace axial) | 296 lb | IIIs |
| Steel plate -> brace top (brace axial) | 345 lb | II |
| Steel plate -> back rail + sister | 338 lb | IIIs |
| Steel plate -> outer rail | 245 lb | II |
| Leg stretcher -> frame mount (vertical) | 147 lb | II |

## Corner post, vertical

Reaction per level (30 psf): L1 253 lb, L2 181 lb. Worst L1 case with 250 lb near the corner ~503 lb.
Cleat bearing (rail 1.5" wide on 3.5" of cleat, Fc_perp 425 psi): 2231 lb per cleat, 4462 lb per level  -> 8.9x the worst case
Bolts alone (4 per level): 838 lb -> 1.7x; they are the backup / clamp, not the main path.
Post compression: 684 lb on a 4x4 (A=12.25 in^2) -> 56 psi; slenderness le/d=15.4 unbraced over full 54" (it is braced at 27"), capacity is several thousand lb.

## Lateral stability (twist about the leg-plane intersection)

Out-of-plane stiffness: tall ladder post 127 lb/in, short ladder post 58 lb/in
Corner post: unbraced 127 lb/in, with knee braces 2756 lb/in (22x)
Torsional stiffness about the pivot: unbraced 3.01e+06, braced 3.07e+07 lb-in/rad (10.2x)
  unbraced : 100 lb Y-push at (60, -45) -> twist 2.97 mrad, end moves 0.265", corner post takes 39 lb
  braced   : 100 lb Y-push at (60, -45) -> twist 0.29 mrad, end moves 0.026", corner post takes 82 lb
  knee brace axial force ~ 264 lb (lever h/L=2.27, /cos45) vs 2 bolts x 296 = 592 lb at the post, plate bolt 345 lb + bearing at the top
  corner post foot must react 82 lb by floor friction: mu 0.3 x 434 lb = 130 lb (use rubber-padded levellers)

## Knee brace mechanism variants

| Variant | corner stiffness tension / compression (lb/in) | brace tension capacity (lb) vs 264 | notes |
|---|---|---|---|
| V1 outside braces, post lap 2 bolts + 3/16 steel plate at top | 2756 / 2756 | 345 (1.3x) | plate and bolt heads proud on the wall side; nuts inside |
| V2 inside braces: top face-lap, 2 bolts into flanged inserts; bottom housed + 3/8 hanger bolt (chosen) | 2050 / 3805 | 470 (1.8x) | nothing outside; only two socket heads per brace visible from under the desk |
| V3 inside braces, bed bolt + cross dowel along the brace axis | 2050 / 3805 | 473 (1.8x) | bolt head ends up on the post's wall-side face: can't reach it once the desk is against the wall |
| V4 steel angle knee brackets (welded/bought) bolted in the inside corners | 4204 / 4204 | 838 (3.2x) | stiffest, but industrial look; 8 more bolts |
| V5 no braces, 2 removable L-brackets into wall studs | wall-limited (very high) | – | best if the desk always lives in this corner; zero bulk |

Insert-bolt lap, 3/8" (brace 1.5 on rail 1.5): Z = 236 lb/bolt (II). Hanger bolt withdrawal 3/8" lag thread, 2" in the post: 470 lb.

## Rev 4c: fixed triangle bracket (horizontal + vertical + 45° brace, glued; bolts only)

Corner moment 2050 lb-in, lever to the brace line 9.33" -> brace force 220 lb, components 155 lb along H and along V
H -> rail: 2 x 304 lb (II) = 609 lb vs 155 lb (3.9x)
V -> post: 3 bolts (1 through-bolt into the cleat tee-nut + 2 into inserts) x 304 = 913 lb vs 155 lb (5.9x)
Brace-line stiffness ~106,985 lb/in in BOTH directions (V2: 27,557 pulling / 68,892 pushing)
Corner stiffness 4774 lb/in; torsional stiffness 5.20e+07 lb-in/rad = 17.3x unbraced (V2: 7.7x pulling / 13.9x pushing)
100 lb Y-push at the far end of wing B: end moves 0.015"

## Rev 4d: truss (horizontal + brace) glued to the post assembly; only the post assembly bolts to the frame

Brace force 220 lb (155 lb along each leg).
H -> rail: 2 x 304 lb = 609 lb (3.9x).
Brace -> post: glue on the cleat face 15 in^2 x 100 psi = 1500 lb, cleat -> post 12 in^2 = 1225 lb, plus screws (6x before screws).
Brace-line stiffness ~158,981 lb/in both ways; corner 5622 lb/in; twist stiffness 20.2x unbraced; wing-B end under 100 lb: 0.013"
Vertical: rails bear on the cleats (now permanent on the post), 4462 lb per level vs 503 lb (8.9x).
L1 corner if the cleats carried nothing: 2 post bolts x 209 + 4 truss bolts x 147 (vertical, across the grain) = 1005 lb vs 503 lb (2.0x). The cleats stay: bearing plus the brace's glue path to the post.
