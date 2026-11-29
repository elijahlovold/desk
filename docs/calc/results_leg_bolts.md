## Leg ladder -> frame mount bolts

Single shear, 1.5" ladder member on 1.5" mount, SPF, allowable (ASD) values. Load = frame reactions (30 psf) + 250 lb person on the L1 corner / 100 lb on the L2 shelf corner, + 100 / 50 lb shove at the surface, worst sign.

| D | Z vertical, in stretcher | Z vertical, in post | slip modulus per bolt |
|---|---|---|---|
| 5/16" | 134 lb (II) | 167 lb (II) | 31,445 lb/in |
| 6/16" | 147 lb (II) | 193 lb (II) | 41,335 lb/in |
| 7/16" | 158 lb (II) | 218 lb (II) | 52,088 lb/in |
| 8/16" | 169 lb (II) | 243 lb (II) | 63,640 lb/in |

### Leg 1 L1  (mount -15..15, bolt line z = -1.75)

| Bolts | positions | D | geometry (end / spacing) | worst bolt: demand / capacity | ratio | group slip stiffness |
|---|---|---|---|---|---|---|
| 2: posts only | -13.25, 13.25 | 5/16 | ok (1.75 / 26.50) | 447 / 169 lb | 0.38 | 62,889 lb/in |
| 2: posts only | -13.25, 13.25 | 6/16 | ok (1.75 / 26.50) | 447 / 195 lb | 0.44 | 82,670 lb/in |
| 2: posts only | -13.25, 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 26.50) | 447 / 246 lb | 0.55 | 127,279 lb/in |
| 3: posts + middle | -13.25, 0, 13.25 | 5/16 | ok (1.75 / 13.25) | 357 / 169 lb | 0.47 | 94,334 lb/in |
| 3: posts + middle | -13.25, 0, 13.25 | 6/16 | ok (1.75 / 13.25) | 357 / 195 lb | 0.55 | 124,005 lb/in |
| 3: posts + middle | -13.25, 0, 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 13.25) | 357 / 245 lb | 0.69 | 190,919 lb/in |
| 4: posts + stretcher at thirds | -13.25, -4.41667, 4.41667, 13.25 | 5/16 | ok (1.75 / 8.83) | 294 / 169 lb | 0.57 | 125,779 lb/in |
| 4: posts + stretcher at thirds | -13.25, -4.41667, 4.41667, 13.25 | 6/16 | ok (1.75 / 8.83) | 294 / 195 lb | 0.66 | 165,341 lb/in |
| 4: posts + stretcher at thirds | -13.25, -4.41667, 4.41667, 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 8.83) | 294 / 245 lb | 0.83 | 254,558 lb/in |
| 5: posts + 3 in stretcher | -13.25, -6.625, 0, 6.625, 13.25 | 5/16 | ok (1.75 / 6.62) | 250 / 169 lb | 0.68 | 157,224 lb/in |
| 5: posts + 3 in stretcher | -13.25, -6.625, 0, 6.625, 13.25 | 6/16 | ok (1.75 / 6.62) | 250 / 195 lb | 0.78 | 206,676 lb/in |
| 5: posts + 3 in stretcher | -13.25, -6.625, 0, 6.625, 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 6.62) | 179 / 173 lb | 0.97 | 318,198 lb/in |

### Leg 2 L1  (mount 30..60, bolt line z = -1.75)

| Bolts | positions | D | geometry (end / spacing) | worst bolt: demand / capacity | ratio | group slip stiffness |
|---|---|---|---|---|---|---|
| 2: posts only | 31.75, 58.25 | 5/16 | ok (1.75 / 26.50) | 409 / 170 lb | 0.41 | 62,889 lb/in |
| 2: posts only | 31.75, 58.25 | 6/16 | ok (1.75 / 26.50) | 409 / 196 lb | 0.48 | 82,670 lb/in |
| 2: posts only | 31.75, 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 26.50) | 409 / 246 lb | 0.60 | 127,279 lb/in |
| 3: posts + middle | 31.75, 45, 58.25 | 5/16 | ok (1.75 / 13.25) | 325 / 169 lb | 0.52 | 94,334 lb/in |
| 3: posts + middle | 31.75, 45, 58.25 | 6/16 | ok (1.75 / 13.25) | 325 / 195 lb | 0.60 | 124,005 lb/in |
| 3: posts + middle | 31.75, 45, 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 13.25) | 325 / 245 lb | 0.76 | 190,919 lb/in |
| 4: posts + stretcher at thirds | 31.75, 40.5833, 49.4167, 58.25 | 5/16 | ok (1.75 / 8.83) | 267 / 169 lb | 0.63 | 125,779 lb/in |
| 4: posts + stretcher at thirds | 31.75, 40.5833, 49.4167, 58.25 | 6/16 | ok (1.75 / 8.83) | 267 / 195 lb | 0.73 | 165,341 lb/in |
| 4: posts + stretcher at thirds | 31.75, 40.5833, 49.4167, 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 8.83) | 267 / 245 lb | 0.92 | 254,558 lb/in |
| 5: posts + 3 in stretcher | 31.75, 38.375, 45, 51.625, 58.25 | 5/16 | ok (1.75 / 6.62) | 226 / 169 lb | 0.75 | 157,224 lb/in |
| 5: posts + 3 in stretcher | 31.75, 38.375, 45, 51.625, 58.25 | 6/16 | ok (1.75 / 6.62) | 226 / 195 lb | 0.86 | 206,676 lb/in |
| 5: posts + 3 in stretcher | 31.75, 38.375, 45, 51.625, 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 6.62) | 164 / 173 lb | 1.06 | 318,198 lb/in |

### Leg 1 L2  (mount 0..15, bolt line z = 29.5)

| Bolts | positions | D | geometry (end / spacing) | worst bolt: demand / capacity | ratio | group slip stiffness |
|---|---|---|---|---|---|---|
| 1: post only | 13.25 | 5/16 | ok (1.75 / 0.00) | inf / 0 lb | 0.00 | 31,445 lb/in |
| 1: post only | 13.25 | 6/16 | ok (1.75 / 0.00) | inf / 0 lb | 0.00 | 41,335 lb/in |
| 1: post only | 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 0.00) | inf / 0 lb | 0.00 | 63,640 lb/in |
| 2: post + stretcher end | 1.75, 13.25 | 5/16 | ok (1.75 / 11.50) | 176 / 137 lb | 0.78 | 62,889 lb/in |
| 2: post + stretcher end | 1.75, 13.25 | 6/16 | ok (1.75 / 11.50) | 176 / 151 lb | 0.86 | 82,670 lb/in |
| 2: post + stretcher end | 1.75, 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 11.50) | 176 / 174 lb | 0.99 | 127,279 lb/in |
| 3: post + 2 in stretcher | 1.75, 7.5, 13.25 | 5/16 | ok (1.75 / 5.75) | 132 / 137 lb | 1.03 | 94,334 lb/in |
| 3: post + 2 in stretcher | 1.75, 7.5, 13.25 | 6/16 | ok (1.75 / 5.75) | 132 / 150 lb | 1.13 | 124,005 lb/in |
| 3: post + 2 in stretcher | 1.75, 7.5, 13.25 | 8/16 | **fails 4D edge/end** (1.75 / 5.75) | 132 / 173 lb | 1.31 | 190,919 lb/in |

### Leg 2 L2  (mount 45..60, bolt line z = 29.5)

| Bolts | positions | D | geometry (end / spacing) | worst bolt: demand / capacity | ratio | group slip stiffness |
|---|---|---|---|---|---|---|
| 1: post only | 58.25 | 5/16 | ok (1.75 / 0.00) | inf / 0 lb | 0.00 | 31,445 lb/in |
| 1: post only | 58.25 | 6/16 | ok (1.75 / 0.00) | inf / 0 lb | 0.00 | 41,335 lb/in |
| 1: post only | 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 0.00) | inf / 0 lb | 0.00 | 63,640 lb/in |
| 2: post + stretcher end | 46.75, 58.25 | 5/16 | ok (1.75 / 11.50) | 179 / 137 lb | 0.77 | 62,889 lb/in |
| 2: post + stretcher end | 46.75, 58.25 | 6/16 | ok (1.75 / 11.50) | 179 / 150 lb | 0.84 | 82,670 lb/in |
| 2: post + stretcher end | 46.75, 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 11.50) | 179 / 174 lb | 0.97 | 127,279 lb/in |
| 3: post + 2 in stretcher | 46.75, 52.5, 58.25 | 5/16 | ok (1.75 / 5.75) | 142 / 137 lb | 0.96 | 94,334 lb/in |
| 3: post + 2 in stretcher | 46.75, 52.5, 58.25 | 6/16 | ok (1.75 / 5.75) | 142 / 150 lb | 1.06 | 124,005 lb/in |
| 3: post + 2 in stretcher | 46.75, 52.5, 58.25 | 8/16 | **fails 4D edge/end** (1.75 / 5.75) | 142 / 173 lb | 1.22 | 190,919 lb/in |

## Chosen: 2x4 bearing cleat under each mount + 3/8" bolts

The cleat (2x4 on edge, glued and screwed to the ladder's inner face directly under the mount) carries the vertical load in bearing, as at the corner post. The bolts clamp the faces and carry the horizontal shove. The frame also drops onto the cleats during assembly. Glue line, cleat to ladder: 3.5 x 3.5 = 12 in^2 per end, about 1,200 lb at a conservative 100 psi, plus 2 screws.

| Mount | bolts at | vertical: bearing on cleat (2 glued zones) | worst bolt (shove only) | ratio | if the cleat were left off | group slip stiffness |
|---|---|---|---|---|---|---|
| Leg 1 L1 | -9.75, -3.25, 3.25, 9.75 | 533 lb vs 4,462 lb (8x) | 28 / 147 lb | 5.3 | 0.42 | 165,341 lb/in |
| Leg 2 L1 | 35, 41.75, 48.25, 55 | 497 lb vs 4,462 lb (9x) | 27 / 147 lb | 5.3 | 0.47 | 165,341 lb/in |
| Leg 1 L2 | 4.5, 9.5 | 255 lb vs 4,462 lb (18x) | 35 / 147 lb | 4.1 | 0.45 | 82,670 lb/in |
| Leg 2 L2 | 49, 54.5 | 218 lb vs 4,462 lb (20x) | 34 / 147 lb | 4.3 | 0.59 | 82,670 lb/in |

Hole fit: drill the ladder and mount together (match-drill) at 25/64" so slop is under 1/64". Snug clamping (fender washer under the head, tee-nut on the inside) adds friction that carries small loads before the bolts bear.
