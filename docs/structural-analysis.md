# Wood work bench — structural analysis

Model: `wood-work-bench.blend`. Scripts and raw output are in `calc/` (see `calc/README.md`).
All dimensions are in inches, using actual lumber sizes: 2x4 = 1.5 × 3.5, 4x4 = 3.5 × 3.5.

Revision 2 (2026-11-28): front rails on edge, center rails dropped, back rail sistered, steel hangers
instead of cross-halvings, cleats and knee braces on the corner post.
Revision 3 (2026-11-28): 3/4" plywood tops (§7). Center rails back, inner Y rail centered under the plywood
seam, level-2 seam joist added. §2–§4 still describe the frame alone. §7 is the governing check for the
as-built layout.
Revision 4 (2026-11-28): corner post split at level 1; level-2 cleats deleted; inside knee braces with hidden
hardware (§10); wing B uses two cross joists instead of Center Rail Y (§7); inner Y back flush with seam ledger;
level 2 raised 4.25" (27" clear above the work surface); lower stretchers at a 7" center height (§11).
Revision 4b (2026-11-28): corner post one continuous 4x4 again, through a hole in the level-1 plywood; level-1
cleats bolted through the post instead of glued, so the post can lift out (§3); leg ladders get bearing cleats
under each frame mount and 3/8" bolts, sized in §8.
Revision 4c (2026-11-28): knee braces replaced by fixed triangle brackets, bolted only (§10, end); corner cleats extended
along the rails; back-rail sister shortened to x 42.825 so the back bracket sits on the back rail, symmetric with the front.
Revision 4d (2026-11-28): trusses (horizontal + brace) glued to the post with both cleats as one post assembly; vertical legs
deleted; only post-assembly → frame bolts. Removal by sliding the assembly out along its length with the bench on its side. Frame 1 Inner Rail Y gets a full-length sister (§7). The level-2
shelf is re-cut as 2 strips with the only seam over the L2 inner Y rail, so the L2 seam joist is deleted (§7).
Revision 4e (2026-11-29): one plywood sheet per level (the two sheets are different materials). Level 1 re-cut as a continuous
90 × 30 top plus two arm pieces; wing-B joists moved under the new seams (y −30, −15) plus one at y −4.5 (§13).
Revision 4f (2026-11-29): Frame 1 Seam Ledger deleted; front rail and Center X hang on the inner Y (§14). Level-2 seam is a plain
butt joint at x 45 with an 8" seam cleat under 2A's end (§14).
Revision 4g (2026-11-29): 13½" Wing B Brace along y at x = 45 under the middle of panel 1B, hung between Joists 1 and 3 (§15).
Whole-bench FEM in CalculiX added as a cross-check (§15, `freecad/`).

## 1. Basis

| Item | Value |
|---|---|
| Lumber | SPF No.2: E = 1.4e6 psi, allowable bending stress Fb·CF = 875 × 1.5 = **1312 psi**, Fc⊥ = 425 psi, specific gravity G = 0.42 |
| Level 1 load | 30 psf uniform over the whole L (25 live + 5 dead) ≈ 790 lb total; separately, a 250 lb point load (person sitting on an edge) |
| Level 2 load | 30 psf over the 15" L-shelf ≈ 455 lb; separately, a 100 lb point load (leaning or pulling on the shelf front) |
| Lateral load | 100 lb sideways shove (Y direction) at the far end of wing B, (60, −45) |
| Bolts | 3/8" bolts, allowable values from the NDS 2018 yield equations, single shear, normal load duration |

Model assumptions (grillage = a flat grid of beams, `calc/frame_grillage.py`):

- Every rail is a beam element. Glued half-lap frame corners are treated as rigid.
- Steel hanger joints are modeled as **pinned**: they carry shear and stop the hung rail from twisting, but pass no bending moment. Real hangers give a little moment restraint, so the results lean conservative.
- Top panel stiffness is ignored. Area load goes to the nearest rail. This is conservative as long as the top is a stiff slab (see §6).
- Leg posts and the corner post are rigid vertical supports. A leg ladder's mount and its bolted stretcher act together as a doubled beam between the posts.

## 2. Vertical load: frame layout study

Each cell is max deflection / max bending stress. **X** means over 1312 psi.

### Level 1

| Variant | 30 psf uniform | 250 lb front-mid A | 250 lb inner corner | 250 lb inner edge B | max hanger load |
|---|---|---|---|---|---|
| Rev 1 as drawn (front + inner flat, center X+Y, rigid crossings) | 0.35" / 903 | **0.58" / 2123 X** | 0.25" / 907 | 0.18" / 1304 | – |
| A. Front on edge, inner flat, cross-halved | 0.26" / 811 | 0.21" / 1204 | 0.16" / 661 | 0.14" / 1293 | 134 lb |
| B. Inner on edge, center X+Y, hangers | 0.42" / **1464 X** | 0.20" / 1206 | 0.24" / 1036 | 0.14" / 836 | 180 lb |
| C. Center X only, hangers | 0.42" / **1470 X** | 0.21" / 1206 | 0.25" / 1212 | 0.15" / 898 | 194 lb |
| D. No center rails, hangers | 0.45" / **1450 X** | 0.20" / 1206 | 0.25" / 1204 | 0.15" / 894 | 193 lb |
| E. As C, but inner Y hung between the X rails | 0.35" / 1020 | 0.41" / **1559 X** | 0.45" / **1623 X** | 0.23" / 806 | 176 lb |
| G. As C + sistered back rail | 0.23" / 888 | 0.19" / 1206 | 0.19" / 1205 | 0.12" / 896 | 193 lb |
| H. As D + sistered back rail | 0.23" / 874 | 0.19" / 1206 | 0.19" / 1200 | 0.12" / 893 | 193 lb |
| **I. As H, front rail stops at inner Y (chosen)** | **0.23" / 832** | **0.19" / 1206** | **0.19" / 1191** | **0.12" / 890** | **192 lb** |

### Level 2

| Variant | 30 psf uniform | 100 lb front-mid A | 100 lb inner Y mid | max hanger load |
|---|---|---|---|---|
| Rev 1 as drawn (front + inner flat) | 0.60" / 875 | 0.51" / 1210 | 0.21" / 891 | – |
| Front on edge, inner flat, cross-halved | 0.21" / 575 | 0.14" / 599 | 0.14" / 762 | 89 lb |
| Front + inner on edge, front hung on inner Y | 0.22" / 675 | 0.12" / 586 | 0.07" / 463 | 94 lb |
| **Same, front stops at inner Y (chosen)** | **0.22" / 673** | **0.12" / 586** | **0.07" / 466** | **93 lb** |

### What the study shows

1. **The flat front rails were the weak link.** On level 1, someone sitting on the front of wing A
   overstressed it by about 60% and sagged it 0.58". On edge, that drops to 1206 psi (92% of allowable)
   and 0.19". On level 2, a 100 lb pull on the shelf front drops from 0.51" to 0.12".
2. **Hangers move load into the middle of the back rail.** When the X rails hang off the inner Y
   rail, the inner Y rail's back end lands at x ≈ 31 on the 87" back rail. That rail has no support
   between Leg 1 and the corner post, so variants B–D overstress it (about 1460 psi, 0.42"). A **second 2x4
   glued and screwed to its inside face** fixes it: 832 psi, 0.23". The sister stops 2" short of the
   corner post so there's room for the bolt nuts.
3. **Both center rails are redundant** once the back rail is sistered: H and I are within 0.01" of G.
   With pinned hangers, a center rail just hands its load to the same inner-Y → back-rail path.
4. **The front rail doesn't need to continue into wing B.** Variant I (front rail stops at inner Y)
   is as good as or slightly better than running it through. Wing B now has no interior rails, so the top spans
   28.5" between the inner and outer Y rails.
5. **The inner Y rail should be the continuous member, with the X rails hung on it.** Doing it the
   other way (E) loads the 87" front rail with the inner-corner load and overstresses it.
6. **The inner Y rails also go on edge.** A hanger can't carry a 3.5"-deep rail on a 1.5"-tall
   flat board, and the on-edge rail is what carries the inner corner.

### Support reactions (chosen layout, 30 psf)

| Support | Level 1 | Level 2 |
|---|---|---|
| Leg 1 front post / L2 brace | 98 lb | 63 lb |
| Leg 1 back post | 185 lb | 92 lb |
| Leg 2 inner post / L2 brace | 150 lb | 65 lb |
| Leg 2 outer post | 97 lb | 53 lb |
| **Corner post** | **253 lb** | **181 lb** |

## 3. Corner post connection

Load path: each level-1 rail rests on a **cleat** (a 2x4 block on the post). The cleat
carries the vertical load in bearing. The through-bolts hold the rail tight against the post, and are a
backup load path. Level 2 has no cleats; its 4 bolts alone carry 181 + 100 lb at 3×.

**Rev 4b:** the post is one piece again, and goes through a 3⅝" square hole in the level-1 plywood. Glued cleats would
then trap it (they can't pass up under the rails), so each cleat is **bolted through the post** with 2 × 3/8" bolts
into tee-nuts in the cleat. Cleat → post is then 4 bolts × 209 lb = 836 lb per level, on top of the 838 lb from the
rail bolts: 1,674 lb against the 503 lb worst case (3.3×). The cleat-to-rail bearing (8.9×) is unchanged.

| Check | Demand | Capacity | Ratio |
|---|---|---|---|
| Cleat bearing per level (2 cleats, 1.5 × 3.5 each at Fc⊥ 425) | 253 + 250 = 503 lb | 4462 lb | 8.9× |
| Bolts alone, 4 per level (209 lb each, rail ⟂ grain into post) | 503 lb | 838 lb | 1.7× |
| 4x4 post compression (L1 + L2 + 250 lb person) | 684 lb → 56 psi | thousands of lb | – |

Bolts in the post are placed at different heights so the two directions never cross:
- **Back rail:** bolts at 1.5" below the top.
- **Outer rail:** bolts at 2.5" below the top.
- **Level-1 cleats:** back cleat bolts at z −4.75, outer cleat bolts at z −6.0.
- **Knee braces:** brace X bolts at z −12 and −14; brace Y bolts 1" lower (−13 and −15).

The model checks clean: no bolt intersects another.

## 4. Lateral stability and knee braces

Leg 1 only resists sideways push in Y, and Leg 2 only in X. Their planes cross at about
(−29, −44), which is the open corner where the chair goes. Pushing the table sideways therefore
twists it around that point. Nothing resists that twist except the out-of-plane bending of the posts:

| Element | Out-of-plane stiffness |
|---|---|
| Tall ladder post (continuous to level 2) | 127 lb/in |
| Short ladder post (2-bolt couple at the mount) | 58 lb/in |
| Corner post, no braces (2-bolt couple per rail) | 127 lb/in |
| **Corner post with 45° knee braces** | **2756 lb/in (22×)** |

The corner post sits about 102" from the twist point, so bracing it multiplies the table's
resistance to twisting by about **10×** (3.0e6 → 3.1e7 lb·in/rad).

Under a 100 lb sideways shove at the far end of wing B:

| | Twist | End movement | Corner post force |
|---|---|---|---|
| No braces | 2.97 mrad | 0.27" | 39 lb |
| With knee braces | 0.29 mrad | **0.03"** | 82 lb |

Knee brace force is about 82 lb × (25/11) × √2 ≈ **264 lb** axial.
- **Post end:** 2 bolts at 296 lb each = 592 lb (2.2×).
- **Top end:** compression goes by bearing against the underside of the rail. Tension goes through the steel
  plate, one bolt into the brace at 345 lb (1.3×), and two bolts into the rail at 338 lb each (back) or 245 lb each (outer).
- **Floor:** the corner post foot has to resist 82 lb sideways by friction. With μ = 0.3 on about 434 lb
  of vertical load that's 130 lb available, so use rubber-padded levelers.
- **Bolt holes:** drill the wood holes at exactly 3/8" (not oversize). Slop in the holes shows up
  directly as wobble.

The stiffness numbers are hand estimates. They use the NDS load/slip modulus of 180,000·D^1.5 per bolt and
treat the posts as cantilevers from the frame, pinned at the floor. They're good for comparing options,
not as absolute predictions.

### What the sister and the knee braces each do

- **Back rail sister (vertical load).** The inner Y rail collects the load around the inner corner of
  the L. That includes the front rail and Center Rail X, which hang on it. It passes this load to its two ends.
  - The front end sits on the Leg 2 mount, right above a post.
  - The back end hangs on the back rail at x ≈ 30, roughly in the middle of an 85" span that has supports
    only at Leg 1 and the corner post. That's about a 190 lb point load (the "max hanger load" column)
    on top of the rail's own share of the top.
  - A single 2x4 there reaches 1464 psi (12% over allowable) and sags 0.42". Two 2x4s glued together are
    twice as strong and twice as stiff: 832 psi, 0.23".
- **Knee braces (sideways load, i.e. twisting).** Under vertical load they do essentially nothing. Their job:
  - Each leg ladder is stiff only in its own plane, and the two planes cross at the open corner where you sit.
    A sideways push that doesn't pass through that point twists the desk about a vertical axis through it.
  - The corner post is the farthest support from that pivot (about 102"), so it has the best leverage to stop it.
    A post held by two bolts at one height acts like a hinge, though: it can lean.
  - The braces make a rigid triangle of post, rail and brace, so the post can't lean relative to the frame.
    The post then acts like a stiff leg pushing sideways against the floor.
  - Under a 100 lb shove, each brace carries about 264 lb along its length, in tension or compression depending
    on the push direction. That's 22× stiffer than the unbraced post, and about 10× stiffer for the whole desk.

## 5. Level-2 corner cleats: optional (deleted in rev 4)

Without the level-2 cleats, the 4 level-2 bolts carry the whole level-2 corner reaction in shear:

| Case | Demand | 4 bolts × 209 lb | Ratio |
|---|---|---|---|
| 30 psf over the shelf | 181 lb | 838 lb | 4.6× |
| 30 psf + 100 lb at the corner | ~280 lb | 838 lb | 3.0× |

So they aren't needed for strength. The trade-off without them: the frame's weight sits on the bolts, so drill
exactly 3/8" holes or it will settle about 1/32" as the bolts bed in, and you lose the "shelf" that holds Frame 2
at height while you start the bolts.

They also don't block removal. The post can never come out vertically: the level-1 cleats sit under the level-1
rails, and the floor is below. Its only way out is sideways, diagonally toward the inside corner. That motion
slides every cleat, at both levels, out from under its rail. What actually has to go first: the knee braces,
the bolts, and the level-1 wing B panel, which wraps the post's two inner faces.

## 6. Why hangers rather than screws or nails

A T-joint where one rail butts into the side of another can be fastened three ways:

| Method | Capacity per fastener (vertical, SPF) | Notes |
|---|---|---|
| Screws through the header face into the joist's end grain | about 60–70 lb per #10 (lateral value × 0.67 end-grain factor) | 3–4 screws for 200 lb; end-grain threads loosen under years of racking cycles |
| Pocket screws / toe-screws (angled into side grain) | about 100–150 lb per screw | works; glue adds nothing on end grain; needs a jig and accurate cuts |
| Face-mount hanger | several hundred lb per hanger (see maker's SPF table) | joist sits on a steel seat, so load goes by **bearing**, not fastener shear; tolerant of a sloppy cut; the side flanges keep the joist end from rolling/twisting |

Demand at the worst hanger is about 200 lb, so screws or pocket screws would work. Hangers aren't about passing
bending or torsion through the joint: they're pins, and the analysis models them that way. What they give you is
a bearing seat, a joist end that can't roll, and no reliance on threads in end grain. At a couple of dollars each
they're cheap insurance in a desk that gets leaned on and moved. If you'd rather not have visible steel, use 2–3
pocket screws per joint, plus a 2x2 ledger under the joist for the six mid-span T's that carry the most load.

## 7. 3/4" plywood tops (rev 3)

Model (`calc/plywood_tops.py`):
- **Plywood:** a fine grid of plate strips (grillage analogy), 23/32" thick.
  - Strength-axis bending stiffness EI = 400,000 lb·in²/ft (APA 48/24 value). Cross-axis is 35% of that for
    sanded/cabinet ply, and 17% for CDX.
  - Allowable bending stress taken roughly as 1200 psi along the grain and 600 psi across it.
- **Panels:** each panel is separate, with its grain along its long side. A 30 × 60 piece from a 4 × 8 sheet can only
  have the grain along the 60". Each panel is screwed to the rails it crosses (shares vertical movement only, no
  composite action, so conservative). The frame is modeled with hangers as before.
- **Point loads:** spread over a 4 × 4 in patch (a hand or knee).

**The problem:** the rails run along each panel's long side, so the plywood has to span the short way, across its
grain, which is its weak direction. The spans are 27.5" in wing A and 29" in wing B.

| Level 1, cabinet ply | 250 lb, middle of wing A | 250 lb, middle of wing B | 30 psf |
|---|---|---|---|
| No cross members (rev 2 frame) | **0.35"** (plywood alone 0.23"), cross stress 667 psi **> 600** | **0.35"** (0.27"), 676 psi **> 600** | 0.30" |
| + Center X only | 0.14" | 0.35" (unchanged) | 0.27" |
| + Center X + Center Y (rev 3) | 0.14" | 0.11" | 0.21" |
| **Rev 4: Center X + 2 cross joists in wing B (y −27, −8) + seam ledger (chosen)** | **0.14"** | **0.12"** (plywood stress 752 psi along the grain) | **0.21"** |
| + 1 cross brace per wing (A x = 0, B y = −15) | 0.13" | 0.10" (but 0.16" in the open bay of B) | 0.24" |
| + 2 cross braces per wing | 0.17" | 0.13" | 0.23" |

With CDX, the no-cross-member case gets worse (0.48–0.49"), and the chosen layout stays at 0.12–0.15".

**Frame 1 Inner Rail Y (rev 4b).** This is the main beam of the L: a 54" span from the back sister to the Leg 2 mount.
It carries both wing-B joists, the seam ledger (wing A's edge, the front rail and Center X), and the plywood on top. A
single 2x4 was the most-stressed member in the frame:

| Case | Inner Y alone | **+ full-length sister (chosen)** |
|---|---|---|
| 250 lb at mid-span (y −15) | 1,082 psi (82% of 1,312), 0.14" | **553 psi, 0.11"** |
| 10 psf (slab + stuff) + 250 lb at y −20 | 1,216 psi (93%), 0.18" | **625 psi, 0.15"** |
| 400 lb kneeling on the desk at y −20 | **1,558 psi (119%, over)**, 0.20" | **801 psi, 0.14"** |
| 30 psf + 250 lb | 1,677 psi (128%, over) | 862 psi |

A hand check agrees: a 250 lb point load on a simply supported 54" 2x4 gives 1,102 psi and 0.11". The FE deflections
are larger because they include the legs and mounts moving.

The sister (x 31.5..33, y −42..12) is glued and screwed to the wing-B side of the inner Y. The two wing-B joists get
1½" shorter and hang from it. The back end becomes a 3-ply (ledger + inner Y + sister, 4½") hanger, and the Leg 2 end a
double concealed hanger. After this the tightest member is the level-1 front rail again (1,032 psi with 250 lb at the
front edge).

**Level-2 shelf re-cut (rev 4b).** The L2 seam joist existed only because the shelf panels met at x = 30, with nothing
under that seam. Cut the shelf as two strips instead:
- **Strip 1:** 75¾ × 15, x −30..45.75.
- **Strip 2:** 15 × 60, the wing-B arm (x 45..60), with a ¾" × 15" notch at the back end where strip 1 laps onto the inner Y.
The only seam then sits on the L2 inner Y rail, so the joist and its 2 hangers go. 100 lb at x = 30 (now mid-strip)
gives 0.108", the same as with the joist (0.107"). 100 lb at the new seam gives 0.084". Both strips come from the 18"
rip left over beside each level-1 wing, so the 2-sheet layout still works.

**Seam ledger (rev 4).** The ledger is there for geometry, not because a strength check failed. With the inner Y rail
flush under wing B's edge (x 30..31.5), wing A's plywood edge at x = 30 would land on nothing for 27". The ledger gives it
a bearing and screw line, and gives the front rail and Center Rail X something to hang on. Removing it in the model (with
the Y line carrying both panel edges, which is generous): 250 lb on the seam gives 0.184" instead of 0.148", and the
inner Y stress rises from 775 to 975 psi (still under 1,312). So it's not strength-critical, but it's needed so the panel
edge is supported and fastened.

Conclusions:

1. **Yes, plywood needs cross members.** Without them a person leaning in the middle of either wing sees about
   ⅓" of sag, mostly in the plywood itself, and the plywood is at or over its cross-grain stress limit.
2. **Putting Center Rails X and Y back is the best option**, better than transverse braces. They halve the
   cross-grain span to about 14", and they're simple: hung at both ends, crossing nothing. Worst center deflection
   becomes 0.11–0.14", and that's almost all frame deflection, not plywood. Rail stresses stay at 820–890 psi.
3. **The seam between the level-1 panels needs a rail under it.** In rev 2 the inner Y rail sat beside the seam
   (x 30..31.5), so wing A's edge had no bearing. It's now centered on the seam (x 29.25..30.75). A 250 lb load on
   the seam: 0.18", all frame.
4. **Level 2 is fine except at its seam.** On a 15" shelf the plywood spans only 12.5". A 100 lb load: 0.10";
   30 psf: 0.21" (frame). At the unsupported seam (x = 30), a 100 lb load drops the loaded panel's free edge
   0.12" at 830–880 psi in the plywood. **The 11" Seam Joist** (deleted in rev 4b, see the shelf re-cut above) brings that to 0.11", all frame, with no step
   between the panels.
5. **The front edge** (250 lb at the middle of wing A's front): 0.19", governed by the front rail at about
   1040–1090 psi. Plywood doesn't change this much.

## 8. Leg-to-frame connection (rev 4b, modeled)

`calc/leg_bolts.py` → `calc/results_leg_bolts.md`. Each leg ladder bolts face to face to two frame mounts (level 1
and level 2): a 1.5" ladder member on a 1.5" mount, in single shear.

**Bolts alone don't work.** A 3/8" bolt in that joint is good for 147 lb when the load is vertical and crosses the grain of
both boards (193 lb through a post). The worst mount sees 533 lb (Leg 1: 283 lb of frame reaction plus a 250 lb person
on the corner) and a 100 lb shove at the surface. The elastic bolt-group check gives:

| Leg 1, level 1 | 2 bolts | 3 | 4 | 5 |
|---|---|---|---|---|
| 5/16" | 0.38 | 0.47 | 0.57 | 0.68 |
| 3/8" | 0.44 | 0.55 | 0.66 | 0.78 |
| 1/2" | fails edge distance | | | |

(capacity / demand on the worst bolt). Geometry caps the size:
- **Edge distance:** NDS requires 4D from the loaded edge when the load crosses the grain. The bolt sits 1.75" from
  each edge of a 3.5" board, so D ≤ 7/16". That rules out 1/2".
- **One row only:** a second row fails the row spacing.
- **Keep-outs:** the rail ends (back rail + sister, front rail, inner/outer Y) land on the mount's inner face right
  at the posts. So the bolts and their tee-nut flanges can't go through the posts; they go through the stretchers.

**Chosen: a bearing cleat under each mount, plus 3/8" bolts.** The cleat is a 2x4 on edge, glued and screwed to the
ladder's inner face directly under the mount: 30" at level 1, 15" at level 2. The vertical load goes into the cleat in
bearing, as at the corner post. The bolts clamp the faces together and carry the horizontal shove. Assembly also gets
easier: set the frame down on the cleats, then bolt.

| Mount | Bolts (3/8"-16 × 3", tee-nut on the mount's inner face) | Bearing on cleat (only the 2 glued zones counted) | Worst bolt under the shove | Without the cleat |
|---|---|---|---|---|
| Leg 1 L1 | 4, at y −9.75, −3.25, 3.25, 9.75; z −1.75 (6½" apart) | 533 vs 4,462 lb (8×) | 5.3× | 0.42 |
| Leg 2 L1 | 4, at x 35, 41.75, 48.25, 55; z −1.75 | 497 vs 4,462 lb (9×) | 5.3× | 0.47 |
| Leg 1 L2 | 2, at y 4.5, 9.5; z 29.5 | 255 vs 4,462 lb (18×) | 4.1× | 0.45 |
| Leg 2 L2 | 2, at x 49, 54.5; z 29.5 | 218 vs 4,462 lb (20×) | 4.3× | 0.59 |

- **Glue line, cleat to ladder:** about 12 in² per end. At a conservative 100 psi that's about 1,200 lb per end, before the screws.
- **Stiffness:** each bolt slips about 41,000 lb/in, so 4 bolts give 165,000 lb/in in the ladder's plane. That's far stiffer than
  the ladder racks (hundreds to a few thousand lb/in), so the joint doesn't add noticeable wobble **if the holes
  are tight**. Real wobble in bolted furniture comes from oversized holes. Clamp the ladder to the mount and drill
  through both at 25/64" (under 1/64" slop). Use a fender washer under the head and a tee-nut on the inside.
- **Head:** flat-head joint-connector ("furniture") bolts with a hex-key drive look clean on the outside of the legs.

**Level-2 cleats: keep them.** At level 2 the bolts can only go in the shelf stretcher, while the frame reaction lands at
the back corner, beyond the bolts. That load sits off to one side of the group and twists it. Bolts alone, worst bolt (3/8"):

| Load on the shelf | Leg 1, 2 bolts | Leg 1, 3 bolts (max that fit) | Leg 2, 3 bolts |
|---|---|---|---|
| design: 30 psf + 100 lb + 50 lb shove | 0.45 | 0.60 | 0.77 |
| light: 15 psf + 50 lb + 50 lb shove | 0.85 | 1.11 | 1.43 |
| light, nobody leaning | 1.71 | 2.25 | 3.71 |

Without cleats, even light shelf loads leave no margin, and someone leaning on the shelf edge or catching it while
standing up would overload it. The 15" cleats are offcuts, and they let one person set the shelf down at 58" before
bolting.

**15° hook bevel on the leg cleats.** The cleat's top and the mount's bottom are cut at a matching 15°, low on the ladder
side, like a French cleat (0.40" drop across the 1.5"). The weight then pushes the mount toward the ladder: V·tan 15° =
0.27 V, which is 143 lb at 533 lb. Friction (μ about 0.4 > tan 15°) means it seats rather than slides, so treat it as
locating, not as a load path. The bolts' clamp is several hundred lb per bolt and does the real work.
- **Where the benefit is:** assembly. The frame hooks over the cleats, so a leg can't fall away while you start the bolts,
  and every leg is pulled square to its mount.
- **No over-constraint:** Leg 1 pulls the frame toward −x and Leg 2 toward −y. Nothing pulls back the other way, because the
  corner cleats are flat.
- **The corner-post cleats stay flat:** they're bolted through and come off for removal, and the post bolts already clamp
  the rails.
- **Bolt edge distance is unchanged:** the mount's loaded edge is the top.
- **Making them:** rip all 4 mounts and 4 cleats as mating pairs from one 2x8 at a single 15° blade tilt, so the angles match by
  construction (design notes, cut list). The level-2 cleats' front ends are cut at 45° along the shelf-brace line.

## 9. Limits and open items

- **Top stiffness.** Rev 3 is checked for 3/4" plywood (§7). A thicker slab top would allow the center rails
  to come out again (rev 2, §2).
- **Live load.** 30 psf total is generous for a desk. A thick slab or heavy desktop weighs about 8–12 psf, which eats into it.
  At 40 psf total, scale the uniform-load results by about 1.3: still under allowable.
- **Front rail point load.** At 92% of allowable it's the tightest member. Choose straight, knot-free stock for
  both front rails, with no large knots on the bottom edge.
- All numbers rest on idealized joints and nominal SPF properties. Real lumber varies about ±25% in
  stiffness.

## 10. Knee brace mechanism (rev 4)

The requirements:
- No plates or bolt heads sticking out.
- Removable from inside with the desk against the walls.
- At least as strong and stiff as V1.
- Compatible with the corner post coming out.

Woodworking practice that informed the options:
- **Hanger bolt + nut:** the standard knock-down fastener for a butt joint, as in table-leg corner braces.
  Pairing it with a housing / metal seat keeps the joint tight over time ([Woodcraft][wc], [Lee Valley][lv]).
- **Threaded inserts in softwood:** use the flanged/tapered type ([Rockler][rk]).
- **Knee braces:** usually 45°, with legs about ¼–⅓ of the post height. A housing (the brace shoulder let into a
  recess) adds a lot of joint strength. Shorter braces need stronger end joints ([engineerfix][ef], [eng-tips][et],
  [timberframehq][tf]).
- Here the brace legs are 11–14" on a 27" post (0.4–0.5 of its height), so the end joints see modest forces.

Geometry constraint: the post sits inside the rails, so an inside brace can face-lap the rail's inner face at the
top but has to **butt** the post at the bottom. (The post face and the rail's inner face are never coplanar.) That
is why the bottom joint is a housing plus an axial hanger bolt, not a lap.

| Variant | Corner stiffness, tension / compression | Brace tension capacity vs 264 lb | Notes |
|---|---|---|---|
| V1 outside braces, post lap + 3/16" steel plate at the top (rev 2–3) | 2756 / 2756 lb/in | 345 lb (1.3×) | plate and bolt heads on the wall side |
| **V2 inside braces, top face-lap with 2 bolts into flanged inserts, bottom housed + 3/8" hanger bolt** | **2050 / 3805** | **470 lb (1.8×)** | **nothing outside; chosen** |
| V3 inside braces, bed bolt + cross dowel along the axis | 2050 / 3805 | ~470 lb | bolt head lands on the post's wall-side face: unreachable against a wall |
| V4 steel angle knee brackets in the inside corners | 4204 / 4204 | 838 lb | stiffest, industrial look |
| V5 no braces, removable L-brackets into the wall studs | very high | – | simplest if the desk never moves |

V2 is a bit softer than V1 when the brace is pulling, because the hanger bolt is in series. It's stiffer when
pushing, because the housing bears directly. Against twisting, the desk is about 8× stiffer than with no braces
when the brace pulls and 14× when it pushes (10× for V1).

**Why one bolt at the bottom is enough (rev 4b note).** A knee brace is a two-force member. It works by axial
push/pull along its length, and the triangle it forms with the post and rail is what holds the corner rigid. The end
joints don't have to resist bending, so a pin is the correct joint. That's why timber framers peg braces with one or
two pegs. At the bottom the push goes straight into the housing in bearing. The single hanger bolt only takes the
pull (264 lb against 470 lb withdrawal) and stops the brace sliding out.

It is a bolt with a nut, not a loose dowel, so it doesn't slide. The lag-thread end is screwed 2" or more into the post. The machine
end passes through the slot in the brace end and is held by a washer and nut in the pocket mortise. Under pull, the nut
bears on the pocket wall (along the brace grain), so the force goes nut → bolt → threads in the post. The slot is open only
on the room side, sideways out of the brace's plane, and the two top bolts hold that direction.

The joint needs:
- **The nut snugged up.** Any slack is free movement before it engages.
- **Enough wood between the pocket and the brace end.** It must not shear out: two planes along the grain at about 135 psi.
  2" of wood gives about 540 lb against 264 lb, so put the pocket at least 2" from the end. To make V2 as stiff as V1 in both directions, add a second hanger bolt or glue a 3/8" dowel in the housing.

Clearances checked in the model: no bolt intersects another; brace X's top lap sits at x 41..46 on the sister,
well clear of every hanger; brace Y's top lap sits at y −4..1 on the outer rail, between the corner and joist 2's
hanger.

## 11. Lower stretcher height (rev 4)

The forum advice is anecdotal and contradictory (mid-height vs low), so I calculated it.
`calc/ladder_stretcher.py` models a leg ladder in its own plane:
- two 2x4 posts 26.5" apart, pinned on levelers;
- a rigid frame at the top (z = 25.25" above the floor);
- the lower stretcher at height h;
- 100 lb sideways at the top.

| Lower stretcher center above floor | Top deflection, rigid joints | Semi-rigid joints |
|---|---|---|
| none | 0.036" | – |
| 3.5" | 0.0111" | 0.0260" |
| 6" | **0.0106"** | 0.0264" |
| 7" (chosen) | 0.0106" | 0.0266" |
| 9" | 0.0111" | 0.0274" |
| 12.75" (rev 1–3) | 0.0139" | 0.0294" |
| 18" | 0.0222" | 0.0330" |

- **Optimum:** about 6–7" center height. For pinned feet and stiff beams the textbook answer is H/3 ≈ 8.4"; the
  stiffness falls off slowly between 3.5" and 9".
- **Gain:** moving down from 12.75" to 7" makes the ladder about 24% stiffer in racking.
- **Set at 7" center (5¼" clear underneath):** vacuum and foot clearance, and a natural foot rail.
- **Context:** in-plane racking of the ladders is not the weak mode. Twist about the leg-plane intersection is,
  which is why the knee braces exist. So this is a cheap refinement, not a fix.

[wc]: https://www.woodcraft.com/blogs/cabinetry-furniture-making/store-bought-joinery-solutions
[lv]: https://www.leevalley.com/en-us/shop/hardware/fasteners/nuts-and-bolts/100333-hanger-bolts-and-nuts
[rk]: https://rockler.com/learn/understanding-t-nuts-threaded-inserts
[ef]: https://engineerfix.com/how-to-determine-the-correct-pergola-knee-brace-length/
[et]: https://eng-tips.com/threads/joint-design-of-a-post-and-beam-associated-with-a-knee-brace.419272
[tf]: https://timberframehq.com/fitting-up-a-knee-brace/

### Rev 4c: fixed triangle brackets (replaces V2)

You found V2's pocket nut annoying to install. Each brace is now one piece of a glued triangle (horizontal leg on the rail, vertical leg on the post face,
45° brace between), bolted only. `calc/connections.py`, last section:

| | V2 (hanger bolt + nut) | **Rev 4c bracket** |
|---|---|---|
| Brace-line stiffness | 27,600 lb/in pulling / 68,900 pushing | **~107,000 both ways** |
| Desk twist stiffness vs unbraced | 7.7× / 13.9× | **17.3×** |
| End of wing B under a 100 lb shove | 0.026–0.034" | **0.015"** |
| Strength | 1.8× (hanger bolt withdrawal) | **3.9×** (2 bolts on the rail), **5.9×** (3 on the post) |

Why it's stiffer: the bracket is a truss. The brace's force splits along the two legs, and each leg is attached by several
bolts loaded in shear along the grain. V2 had a single bolt in tension in series with the top lap.

**Back sister.** For the back bracket to match the front one, it has to lie directly against the back rail, in the sister's
plane. Running the sister through and moving the post forward 1½" would also work, but it needs longer bolts and makes the
two sides different. So the sister now stops at x 42.825, where the bracket starts. The plywood/frame model
(`plywood_tops.py`, `sister_end`) gives a worst back-rail stress of 859 psi at x 43.5 (65% of allowable), against 741 psi
with the sister to x 53. That ignores the bracket's horizontal leg, which is bolted along that same stretch.

### Rev 4d: trusses glued to the post

The post, cleats and trusses are one glued and screwed assembly. The only bolts are from it into the frame: 2 per truss into
the rail, plus the post → rail bolts. It comes out by sliding along its length with the bench on its side (path checked in
the model). `calc/connections.py`, last section:

- **Brace → post:** the brace's lower end is face-glued to the cleat (about 15 in²), which is glued and screwed to the post. That's
  about 1,200–1,500 lb at a conservative 100 psi, against a 220 lb brace force: about 6× before counting screws.
- **Truss → rail:** 2 bolts × 304 lb along the grain = 609 lb against 155 lb (3.9×). This is now the only flexible link.
- **Stiffness:** about 159,000 lb/in along the brace, both ways. Desk twist stiffness is **20× unbraced** (V2 8–14×, 4c 17×);
  the wing-B end moves 0.013" under a 100 lb shove.
- **Vertical:** the rails sit on cleats that are permanently on the post again: 8.9× in bearing, with the bolts as backup.

## 12. Rev 4d calc refresh: redundant members and placements

I reran every script: `ladder_stretcher.py`, `leg_bolts.py`, `connections.py`, `plywood_tops.py`, plus `frame_grillage.py`, which is
rev-2 history (bare frame, no plywood). Results are in `calc/results_*.md`. Then I ran `calc/optimize_rev4d.py` on the as-built level
1 (plywood + frame), changing **one thing at a time** and keeping every outside dimension. Each cell is the worst over all
level-1 cases: uniform 30 psf; 250 lb at each wing centre, the front edge, the seam and the inner Y; 10 psf + 250 lb; 400 lb
kneeling.

| Variant | Worst sag A / B | Plywood along / across (psi) | Perimeter | Front rail | Center X | Inner Y | Wing-B joists |
|---|---|---|---|---|---|---|---|
| **As built** | 0.213 / 0.196" | 741 / 537 | 65% | **79%** | 63% | 61% | 34% |
| No back-rail sister | 0.394 / 0.357" | 740 / 537 | **111%** | 78% | 65% | 61% | 34% |
| Back sister only to x = 36 | 0.230 / 0.216" | 740 / 537 | 92% | 79% | 63% | 61% | 34% |
| No inner-Y sister | 0.213 / 0.201" | 752 / 531 | 66% | 79% | 63% | **119%** | 34% |
| No seam ledger | 0.213 / 0.196" | 745 / 539 | 66% | 79% | 63% | 61% | 34% |
| No Center Rail X | 0.346 / 0.207" | 947 / **666** | 65% | 83% | – | 61% | 34% |
| Center X at y = −2 | 0.215 / 0.198" | 741 / 537 | 65% | 77% | 62% | 61% | 34% |
| Center X at y = −4 | 0.218 / 0.200" | 741 / 537 | 65% | 75% | 57% | 61% | 34% |
| Joists at equal thirds (−23.75, −4.75) | 0.213 / 0.196" | 814 / 480 | 65% | 79% | 63% | 61% | 30% |
| One wing-B joist (y = −15) | 0.213 / 0.196" | 1,020 / 524 | 66% | 79% | 63% | 62% | 39% |

What it shows:
- **Must stay:**
  - The back sister. Without it the back rail is at 111% and the top sags 0.39". Stopping it at x = 36 leaves 92%.
  - The inner-Y sister: 119% with someone kneeling on the desk.
  - Center Rail X: without it wing A sags 0.35" and the plywood is over its cross-grain limit.
- **Seam ledger:** structurally redundant (same numbers), but it's what wing A's plywood edge sits on and is screwed to, and the
  front rail and Center X hang on it. Keep it.
- **Optional saving: drop one wing-B joist.** The joists run at 34%, and with a single joist at y = −15 everything still passes. But
  the plywood along the grain rises to 1,020 psi (85% of the rough allowable) in the 27" open bay. It saves a 25½ board and 2
  hangers. I left both in, since the bench will see heavy point loads.
- **Optional placement: Center Rail X 4" forward (y = −4).** The tightest member, the front rail, drops from 79% to 75% at the cost of
  0.005" more sag in wing A. That's a small gain, and it means moving its two hangers and the Leg 1 bolt at y −3.25 (its tee-nut
  would sit under the hanger flange). Not done.
- **Joist spacing:** equal thirds trades plywood stress along the grain against across it. No net gain, so it stays at −27 / −8.
- **Corner (connections.py):** the rails bear on the cleats at 8.9×. With no help from the cleats, the 6 level-1 bolts would still hold
  2.0×. The cleats stay anyway, because the brace's lower end is glued to them. Trusses: 3.9× at the rail bolts; desk twist
  stiffness is 20× unbraced.
- **Legs (leg_bolts.py, ladder_stretcher.py):** unchanged. The bearing cleats carry 8–20×, the bolts 4–5× on the shove, and the lower
  stretcher sits at its optimum 7" centre.

## 13. Rev 4e: level-1 plywood from one sheet

**Why:** the two sheets are different materials, so each level gets one sheet. Level 2 (2,025 in²) fits easily. Level 1
(3,600 in², a 90 × 60 L) can't be cut as two 30 × 60 wings from a 48 × 96 sheet. Three pieces is the minimum. The chosen
layout:
- **1A**, a continuous 90 × 30 along the back, with the grain along x.
- **1B** and **1C**, two equal 30 × 15 pieces, both ripped from the 17⅞" strip beside 1A (48 − 30 − ⅛ kerf).
- The arm seam is at y −30, so the two arm pieces are interchangeable.

Other layouts were rejected:
- Keeping a 30 × 60 wing B forces wing A into 3 pieces, with a seam across the middle of the work surface.
- Making the arm one piece is impossible: 30 × 30 doesn't fit beside a 30-wide rip.

**Check** (`calc/cut_layout.py`, results in `calc/results_cut_layout.md`):
- Model: the same plate + frame grillage as §7, with each piece as a separate plate (no continuity across seams).
- Load cases: all level-1 cases plus 250 lb in the wing-B corner field, on each arm piece and on each new seam.
- The model puts the seam ledger, inner Y and sister on one support line at x = 30. 1A is now continuous over that line, so the
  plywood stress there is a knife-edge artifact. It's read at the faces of the real 4½" bearing (x 28.5..33) instead. Reading
  it on the line itself gives 1,290 psi in the 0.75" edge strip at (30, −15), which is solid wood underneath in reality.

| Layout (worst over the standard cases) | Sag | Plywood along / across (psi) | Rails | Wing-B joists |
|---|---|---|---|---|
| Rev 4d: 2 wings, joists y −27, −8 | 0.213" | 997 / 464 | 79% | 39% |
| Re-cut, joists unchanged (seams unsupported) | 0.541" | **3,094 / 691** | 78% | 38% |
| Re-cut, joists at the seams (−30, −15) | 0.210" | 1,013 / 548 | 77% | 40% |
| Re-cut, joists at the seams + keep −8 | 0.204" | 795 / 548 | 77% | 40% |
| **Re-cut, joists at the seams + one at −4.5 (chosen)** | **0.202"** | **729 / 548** | **77%** | **40%** |

- Moving two joists alone matches rev 4d, but it opens a 29" bay in wing B's corner field: 250 lb at (45, 0) sags 0.189" there.
  A third joist at y −4.5 brings that down to 0.114" and gives the lowest plywood stress of any layout. It's the old Joist 2
  moved 3.5", so the only new parts are one 25½ joist and 2 hangers.
- y −4.5 is the joist position closest to the corner that keeps its outer-rail hanger flange (to y −2.79) clear of the truss-Y
  horizontal (y ≥ −2.25).
- The arm pieces now span between joists with their grain along x, the weak direction. Clear spans are 13½ (1B) and 11¼ (1C, from the Leg 2 mount). The worst
  is 548 psi across the grain, with 250 lb on 1B (rough allowable 600).
- A harsh extra case, 400 lb kneeling on a 3" patch in the open wing-B field (35, −20), reaches 1,363 / 755 psi. Rev 4d reaches
  1,339 / 670 psi on the same case, so this isn't new to the re-cut. Kneeling is short-duration (C_D 1.6 on the
  normal-duration allowables), which leaves 1,920 / 960.

## 14. Rev 4f: seam ledger dropped

The ledger (x 28.5..30, y −15..12) was there to carry wing A's plywood edge at the old x = 30 seam, and to act as the header for
the front rail and Center X. Since rev 4e, 1A runs continuously over x = 30, so the edge it carried is gone. The front rail and
Center X now run to x = 30 and hang on the inner Y. In `calc/cut_layout.py`, the support at x = 30 loses its ledger stiffening
(`ledger=False`), and the plywood is read at the face of the 3" inner Y + sister bearing.

| Worst, standard cases | Sag | Plywood along / across (psi) | Rails | Wing-B joists |
|---|---|---|---|---|
| Rev 4e (with ledger) | 0.202" | 729 / 548 | 77% | 40% |
| **Rev 4f (no ledger)** | **0.200"** | **1,168 / 548** | **77%** | **40%** |

- The frame is unaffected. The inner Y is sistered full length, and 400 lb kneeling over it is still 58%.
- The plywood peak moves to 1A's front edge where it crosses the inner Y (30, −15). Without the ledger, the edge strip
  hogs over the inner Y alone.
  - 250 lb at (30, −5): 1,019 psi (85% of the rough 1,200 normal-duration allowable).
  - 400 lb kneeling at (30.75, −20): 1,168 psi. Kneeling is short-duration (C_D 1.6), so that's 61%.
  - These come from a 0.75" grillage edge strip with a knife-edge support. Averaged over the outer 2½" of the edge, they're
    about 10% lower.
- Sag over the inner Y under the kneeling load goes from 0.128" to 0.139".
- Verdict: acceptable. If that edge ever shows a crack or creep, putting the ledger back restores the rev 4e numbers.

### Level-2 seam: butt joint instead of the notch

The notch (2A to 45.75, 2B with a ¾ × 15 notch) is replaced by a butt joint at x = 45. 2B is a plain rectangle on the inner Y.
2A's end has no rail under it, so the question is whether a 15"-wide strip needs support at its end (`calc/l2_seam.py`,
`calc/results_l2_seam.md`):

| Case (2A's end zone) | Old notch | Butt, nothing under 2A | **Butt + 8" cleat** |
|---|---|---|---|
| 100 lb on 2A's end: sag / ply across | 0.065" / 84 psi | 0.096" / 588 psi | **0.061" / 318 psi** |
| 100 lb, small patch at the end | 0.063" / 140 | 0.094" / **708** | **0.060" / 332** |
| 200 lb leaning on the end | 0.121" / 151 | 0.181" / **939** | **0.111" / 607** |

- Unsupported, the free edge spans the 12½" between the front and back rails across the grain. It reaches the rough
  cross-grain limit at 100 lb and drops about 0.1" below 2B, which leaves a visible step at the seam. So it needs support.
- An 8" 2x4 cleat on the inner Y's west face (x 43.5..45, y 3⅝..11⅝, between the hanger side plates) restores notch-level
  sag. The 200 lb case at 607 psi is short-duration (C_D 1.6, allowable ~960).
- Biscuits or dowels across the seam would also work, tying 2A's edge to 2B. The cleat is simpler and keeps the panels separate.



## 15. Rev 4g: whole-bench FEM and the 1B brace

**FEM model** (`freecad/fem_run.py`; workflow in `freecad/README.md`). The whole bench is one CalculiX model, and each
load case is solved separately:
- 2x4s/4x4 are beams with their true sections. The plywood is orthotropic shells, each panel separate.
- Lapped and bolted joints are rigid. Butts and hangers are pins with twist held. Post feet are pinned.
- Point loads go on a small square of the top: 4" for 250 lb, 3" for kneeling.
- Each panel is held on the centreline of the framing under it, which matches the earlier FE.

Against the earlier FE: front rail 76% vs 77%, panel 1B 91% vs 91%. Holding the panel across the full 1.5" bearing
width instead gives about 30% lower plywood stresses, so the centreline numbers are the conservative bound.

**Panel 1B** (30x15, grain along x) spans 15" across the grain between Joists 3 and 1. It was the worst panel. A 250 lb
patch moved over a 35-point grid on 1B gave:

| Layout | Worst ply utilization | Worst sag | Worst framing |
|---|---|---|---|
| Rev 4f (none) | 93% | 0.103" | 49% |
| Brace along y at x = 45, 13½" (**chosen**) | 65% | 0.071" | 49% |
| Joist along x at y = −22.5, 25½" | 61% | 0.065" | 51% |

The short y-brace almost matches a full joist. It splits 1B into two near-square bays, and the load then goes mostly
along the grain to the brace. The brace hangs from Joists 1 and 3 with 2 face-mount hangers.

**Rev 4g results** (19 cases, `freecad/fem/results/summary.md`):
- Worst plywood: panel 1C centre at 68% (250 lb). 1B is now 60% at most.
- Worst framing: front rail at 76% (250 lb on the front edge).
- Kneeling cases: 46% or less of the short-duration allowable.
- Largest sag: 0.16" (front edge, 250 lb).

## 16. Moving the bench: racking and twist (FEM, 2026-12-04)

**Question:** does dragging or shoving the bench rack the leg ladders, and does a ladder need a cross brace?

**Load:** 150 lb horizontal, spread over the level-1 top, short duration (×1.6). That is a hard shove, or the
force to drag the loaded bench (friction about 0.5 × roughly 300 lb). Cases 24–30 in
`freecad/fem/results/summary.md`. The feet carry weight in every case; how they resist sliding varies:

| Case | Sway | Worst member |
|---|---|---|
| All feet grip (normal dragging), push along x | 0.06" | 14% |
| All feet grip, push along y | 0.07" | 18% |
| Push over Leg 1 only, only Leg 1 grips (pure in-plane racking) | 0.35" | Leg 1 posts 36% |
| Push over Leg 2 only, only Leg 2 grips (pure in-plane racking) | 0.19" | Leg 2 posts 36% |
| Push along x at the far end, only Leg 2's feet catch | 1.6" | Leg 2 Outer Post **121%** |
| Push along y at the far end, only Leg 1's feet catch | 3.6" | Leg 1 Front Post **142%** |

- **Normal dragging is not a problem.** With every foot sliding against friction, the shove barely moves the bench.
- **In-plane racking of a ladder is fine in the FEM.** But the FEM holds each ladder's glued cleat lap rigid, and that
  lap is what resists racking. Hand check: 36% post stress means about 2,300 lb·in at each post's cleat lap. Four #10
  screws about 1¾" from the lap centre carry roughly 330 lb each, against about 160 lb allowable (short duration).
  So the screws alone are about 2× over and the glue line does the work. This is the uncertain joint.
- **The overstress is twist, not racking.** When one end snags and the far end is shoved, the bench rotates about the
  snagged leg. That ladder bends sideways through its 1½" thickness just below the cleat (the out-of-plane movement
  in the summary's last table: 0.45" at Leg 1, while in-plane is 0.10").

**Cross brace test** (`fem/geometry-brace.json`: a 2x4 diagonal in each ladder, from the lower stretcher at one post to
the upper stretcher at the other, both ends butted):
- In-plane racking: post stress 36% → 17%. Most of the shear moves into the diagonal as axial force, so the cleat-lap
  joint no longer has to carry it in bending.
- Twist (snag at the far end): 142% → 131% and 121% → 107%. The diagonal is in the wrong plane to help.

**Conclusion:**
- A diagonal in each ladder is cheap and takes the racking load off the glued cleat laps (the uncertain joint).
  Recommended, though not required by the FEM.
- It does not fix the snag-twist case. That needs out-of-plane stiffness at the legs, such as knee braces from each
  leg post to the frame rail perpendicular to its ladder, or a low stretcher tying the two ladders together.
  Otherwise: lift one end or use furniture sliders instead of shoving the bench from the far end.
- The planed variant (1¼ × 3¼) is about 1.5× worse in every racking and twist case (snag cases 184% / 220%).

## 17. Rev 4h: rails inset 1" for hangers everywhere (FEM, 2026-12-04)

Every rail that used to end flush with the end of its carrier now stops 1" short, so all 22 joints take a standard face-mount
hanger (design-notes, rev 4h). The plywood overhangs those frame edges by 1". Base design, same 30 cases as §15/16:

| | Before (rev 4g) | Rev 4h |
|---|---|---|
| Worst frame member (L1 front rail, 250 lb at the front edge) | 76% | 77% |
| Worst plywood (1C centre) | 67% | 66% |
| L1 250 lb on the inner Y line (30.75, −15): plywood | 29% | 47% (1B/1C edge now overhangs the inner Y by 1") |
| L2 2A end, 100 / 200 lb | 16% / 16% | 16% / 18% |
| Snag twist, Leg 2 / Leg 1 | 121% / 142% | 122% / 143% |
| In-plane racking, posts | 36% | 36% |

- The L2 seam needed a change: the inner Y moved to x 46, so a 2x4 seam cleat could give 2A only ½" of bearing
  (FEM 91%). A 7" block of the 4x4 offcut (x 42.5..46) gives 2A 2½", which brings it back to 16–18%.
- FEM fixes made on the way: plywood is now meshed on every support's centreline, not only the contact-patch middle (with
  "line" bearing the plate is tied only there, so an off-centre support had held nothing). Beam stations within 0.002" are
  merged, because a half-length like 29.3185 rounded both ways and made a zero-length element that CalculiX rejects.
- Planed variant (1¼ × 3¼): L1 front rail 102% (was 101%), worst plywood 73% (inner Y line, was 44%), snag twist 186% / 220%.
  Still report-only, as before.
