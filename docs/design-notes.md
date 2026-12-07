# Wood work bench — design notes

Model: `wood-work-bench.blend` (Blender displays inches; scene unit scale 1, stored in meters).
History: the project is a git repo; earlier revisions are in the git history (no more `.blend` backup copies).
Structural justification: `structural-analysis.md`. Current revision: **rev 5** (2026-12-05). FreeCAD model, FEM and drawings: `../freecad/README.md`, `drawings/work-bench-drawings.pdf`.
The rev-4 animation (`renders/corner_removal_rev4-split-post_OBSOLETE.mp4`) shows the split post and no longer matches;
its keyframes were removed. The two cameras and the floor are kept in the Animation collection for a redo.

## Coordinates and heights

| Item | z (in) | Above floor |
|---|---|---|
| Floor | −27 | 0 |
| Level 1 frame top | 0 | 27 |
| Level 1 work surface (top of 3/4" ply) | 0.75 | 27¾ |
| **Underside of level 2 boards** | **27.75** | **54¾**: 27" clear above the work surface, as in the original design |
| Level 2 frame top | 31.25 | 58¼ |
| Level 2 shelf surface | 32.0 | 59 |

- **Footprint:** x −30..60 (90"), y −45..15 (60"). Wing A is x −30..30, y −15..15; wing B is x 30..60, y −45..15.
- **Level 2** is a 15"-deep L-shelf: y 0..15 along wing A, plus x 45..60 along wing B.
- **Lumber (rev 5): measured sizes,** 2x4 = 1 11/32 × 3 3/8, 4x4 = 3 3/8 × 3 3/8, 2x8 rip parts 1 11/32 thick.
  Coordinates in the tables below are from rev 4 (nominal 1.5 × 3.5) unless marked; the model, the cut list (sheet 09)
  and the drawings carry the current numbers.
- **Plywood tops** are screwed to their frames and come apart with them.

## Layout

| Assembly | Parts | Joined |
|---|---|---|
| Frame 1 (level 1) | Back Rail 86 + Back Rail Sister 68 ¾ (to x 41.75), Outer Rail Y 54½, Inner Rail Y 53 + **Inner Rail Y Sister 53**, Front Rail 58, Center Rail X 58, Wing B Joists **3** × 23½ + **Wing B Brace 13½** (along y at x 45, Joist 1 → Joist 3), Leg 1 Mount 30, Leg 2 Mount 30, 3/4" ply top in 3 pieces (one sheet) | glued corners, hangers, ply screwed on |
| Frame 2 (level 2) | Back Rail 86, Outer Rail Y 54½, Inner Rail Y 54½, Front Rail 73, Leg 1 Mount 15, Leg 2 Mount 15, Seam Block 7 (4x4 offcut), 3/4" ply shelf (2 strips) | same |
| Leg 1, Leg 2 | full-height post 58¼, short post 27, upper stretcher 23, lower stretcher 23 (center 7" off the floor), shelf stretcher 11½, 45° shelf brace, **bearing cleats 30 (L1) + 15 (L2)** | glued ladders; frame sits on the cleats and **bolts** to them, 4 bolts at L1, 2 at L2 |
| Corner Post | **one 4x4 × 57¾** (floor, through a hole in the L1 ply, to ½" under the L2 ply), 2 bolted L1 cleats, 2 inside 45° knee braces | everything bolts; no glue between assemblies |

### Rev 5 changes (measured lumber, 1/16 grid)

- **Every 2x4 is 1 11/32 × 3 3/8, the 4x4s (corner post, L2 seam block) 3 3/8 × 3 3/8, the 2x8 rip parts 1 11/32 thick.**
  The model was re-fitted from rev 4h by `freecad/variants.py` (variant `actual`) and written back into the Blender main
  scene by `freecad/blender_rebase.py` (one-off; the pre-change scene is in git).
  - Kept: the footprint (90 × 60, desk 79 1/16), both top heights (27¾, 59), every plywood panel size, every hanger inset
    (1") and every angle (45° braces and cleat ends, 15° French-cleat bevels).
  - Long members and clear gaps take up the thinner boards: e.g. back rails 86 5/16, inner Y rails 53 5/8, wing-B
    joists 23 31/32, clear gaps between rails ⅛–5/16 wider. Sheet 09 has every cut length.
  - **Positions on a 1/16 grid:** board sections are exact; every other face sits on 1/16, rounded toward the left /
    back / floor datum (a face within 1/64 of a grid line counts as on it). A face one board thickness from a grid face
    is on 1/32 (1 11/32 isn't on the 1/16 grid), so a few lengths end in 1/32: the truss horizontals 12 9/32 / 12 15/32,
    the back rails, some ladder dimensions.
  - Bolt holes snapped to the 1/16 grid the same way (max move 3/64); washers, nuts and tee-nuts moved with them.
  - Plywood: Leg 1 / Leg 2 notches 1 11/32 × 3⅜; corner-post hole 3½ square, 2 5/16 from the right end and 2¼ from
    the back edge (1/32–3/32 clear of the post).
  - Seam block V is 7 5/16 long (was 7).
- **FEM mesher fix (`fem_run.py`):** a support's centreline is now always a plate mesh line (and is clamped into the
  bearing strip). Before, a centreline within 0.2" of another mesh value was merged away and that support carried no
  plywood, which the re-fit exposed (Center Rail X and Joist 3 ended up unloaded). Old geometry re-run with the fix: within
  3 points of the old results.
- Results (`freecad/fem/results/summary.md`): between the old nominal and the planed variant. Worst normal case is 92%
  framing (250 lb at the front edge of wing A). Two short-duration cases exceed 100%: the "only Leg 1/2 feet catch"
  moving cases (154%, 182%, already over before) and the racking case over Leg 1 now at 103% plywood (was 87%),
  at the 1A corner by Leg 1's front post.

### Rev 4h changes (hangers everywhere: rails inset 1")

- **Every rail that ends at the edge of a carrying board now stops 1" short of that board's end**, so a standard face-mount
  hanger's flange (0.96" past the joist face) fits on the carrier. The plywood overhangs the frames by 1" along those edges.
  Leg mounts, legs, plywood footprint and heights don't move.
  - Back rails (both levels) and the L1 back sister move in 1" (y 12.5..14 / 11..12.5); the back rails end at x 59.
  - Outer rails Y (both levels) move in 1" (x 57.5..59). L1 inner Y + sister move east 1" (x 31..34), L2 inner Y to x 46..47.5.
  - The front rails and center rail X grow 1" to reach the inner Y; the wing B joists shrink to 23½ (x 34..57.5).
  - Wing B Joist 2 moves 1" toward the front (y −6.25..−4.75), to keep its outer hanger clear of the truss Y.
  - The corner post assembly (post, cleats, trusses, its 10 bolts) moves (−1, −1), and so does the hole in 1A.
  - The L2 seam cleat becomes a **7" block of the 4x4 corner-post offcut** (x 42.5..46, y 3⅝..10⅝) on the inner Y's west
    face. The inner Y moved to x 46, so a 2x4 cleat there would give 2A only ½" of bearing (FEM: 2A end at 91%). The block
    gives 2A 2½" and 2B 1". It's 1" shorter than the old cleat to clear the moved back hanger. Screw it from the inner Y's
    east face (3 × #10 × 3", glue).
- **Hangers:** the 4 concealed-flange hangers become face-mount, and 4 new ones replace butt corners (L1 back rail + sister →
  Leg 1 mount, double; L2 back rail → Leg 1 mount; outer rail → Leg 2 mount at both levels). 22 face-mount hangers in total.
- **Still a butt joint:** back rail / outer rail at the corner post. The post fills that inside corner, so no hanger fits; the
  post assembly's bolts into both rails carry it.

### Rev 4g changes (1B brace)

- **Frame 1 Wing B Brace** (2x4 × 13½, x 44.25..45.75, y −29.25..−15.75), hung on 2 face-mount hangers from Joist 1 and
  Joist 3 under the middle of panel 1B. Worst 1B plywood stress goes from 93% to 65% (structural-analysis §15). Cut it
  from an offcut.

### Rev 4f changes (seam ledger dropped)

- **Frame 1 Seam Ledger deleted.** With 1A continuous over x = 30 there's no plywood seam left for it to carry.
  - The Front Rail and Center Rail X are 1½" longer (57, x −27..30) and hang directly on the Inner Rail Y.
  - The 3-ply hanger at the back becomes a **double** face-mount hanger (inner Y + sister → back sister).
- **Cost** (`calc/cut_layout.py`, analysis §14): the frame members don't change (worst rail 77%, sag 0.200"). The plywood along
  the grain rises where 1A's front edge crosses the inner Y (30, −15), because the ledger used to stiffen that corner:
  - 250 lb on the old seam line: 1,019 psi, 85% of the rough 1,200 limit.
  - 400 lb kneeling over the inner Y: 1,168 psi, which is 61% of the short-duration limit.
- **Saves** one 27" board and its glue-up. The hanger count is unchanged; the back hanger goes from 3-ply to double.
- **Level-2 seam: plain butt joint, no notch.** 2A is 75 × 15 (x −30..45) and 2B is a full 15 × 60 rectangle (x 45..60).
  - 2B sits on the inner Y. 2A's end sits on a new **8" seam cleat**, a 2x4 glued and screwed (3 × #10 × 3") to the inner Y's
    west face: x 43.5..45, y 3⅝..11⅝, top flush. It fits between the two hanger side plates.
  - Without the cleat, 100 lb on 2A's end would sag 0.096" and step down from 2B. Cross-grain stress would be 590–710 psi
    (limit ~600), and 940 with 200 lb leaning there.
  - With the cleat: 0.061", 320–330 psi. That's as good as the old notch (`calc/l2_seam.py`).

### Rev 4e changes (plywood: one sheet per level)

- **The two plywood sheets are different materials, so each level now comes from its own sheet.** Level 2 fits easily in one
  sheet. Level 1 doesn't fit as two 30 × 60 wings, so it's re-cut into 3 pieces, the minimum for its 90 × 60 L:
  - **1A**, a continuous **90 × 30** top along the back (x −30..60, y −15..15). The main work surface no longer has a seam
    (the old x = 30 seam is gone over y −15..15).
  - **1B** (y −30..−15) and **1C** (y −45..−30), two equal 30 × 15 pieces. Both are ripped from the 17⅞" strip left beside 1A
    (1/8" kerf).
  - Cutting diagram: `renders/cut_sheets.png` (`calc/cut_sheets.py`).
- **Wing-B joists re-placed to carry the new seams**, with no change to any outside dimension:
  - Joist 1 moves 3" to **y −30**, centered under the 1B/1C seam.
  - New **Joist 3** (25½, 2 face-mount hangers) at y −15, under the 1A/1B seam.
  - Joist 2 moves from y −8 to **y −4.5**. That stiffens the corner field of wing B, which 1A now spans with its grain along x,
    and it stays ½" clear of the truss-Y hanger zone.
- **Check** (`calc/cut_layout.py`, analysis §13): worst over all level-1 cases, 0.202" sag and 729 / 548 psi plywood stress
  (along / across the grain), against 0.213" and 997 / 464 for rev 4d. The rails don't change (77%), and the joists are at 40%.
  Without moving the joists, the new seams would be unsupported: 3,094 psi, not acceptable.
- ~~Seam Ledger stays.~~ Deleted in rev 4f.
- **Level 2** layout unchanged here. (Its notched seam was replaced by a butt joint in rev 4f.)
- Level 2 tops are shown in a lighter tint in the model to tell the two materials apart.

### Rev 4d changes (calc refresh, same day)

- **All bolts are through-bolts into flush tee-nuts.** The 4 truss → rail cap screws and their threaded inserts became 3" hex
  through-bolts. 22 bolts in total; the BOM is under Hardware.
- **Dimensions cleaned up:** the truss line snapped from your sketch's y + z = −5.675 to **−5.75**. Truss, cleat and sister ends now
  land on ¼" (y −2.25, x 42.75), and the cut lengths come out 12 ¼, 17 5/16 LP, 17 ¼ LP, 15 ¾ LP, 69 ¾. That's a 0.075" shift.
- **Edge check:**
  - Every frame top is flush (z 0 / 31.25), and the plywood edges line up with the outside of the structure on all sides.
  - Board cross-sections are all 1.5 × 3.5 (4x4: 3.5 × 3.5).
  - Fixed: Leg 2 Shelf Brace had its faces flipped inside out, and the hanger meshes had duplicate vertices.
  - Both front rails are deliberately set back 1" from the plywood edge. That keeps the hanger flanges on their header boards
    and leaves a clamping lip.
- **Redundancy study** (`calc/optimize_rev4d.py`, analysis §12): no member can come out for free. Two optional tweaks are listed there.


- **Trusses fixed to the post.** The post, both cleats and both trusses (horizontal leg + 45° brace) are glued and screwed into one
  **post assembly**. The only bolts are from that assembly into the frame. The vertical legs and their 6 bolts, the
  brace → cleat bolts and the cleat → post bolts are all gone.
- **Removal:** take the legs off, lay the bench on its side, unbolt, and slide the post assembly out the bottom, along its length.
  I checked in the model in ½" steps over 35½": nothing in the path.
- **Better than 4c:** the rails bear on cleats that are now permanently part of the post (8.9× vertical), and the brace's lower end
  is glued rather than bolted. Twist stiffness rises to **20× unbraced**.

### Rev 4c changes

- **Knee braces replaced by two fixed triangle brackets**, one per side, mirror images about the post's diagonal. Each is a
  horizontal leg, a short vertical leg and a 45° brace, glued into one rigid piece and held only by bolts. There's no nut and no
  hanger bolt (see "Corner brackets" below). The desk is now **17× stiffer against twisting** than unbraced (V2: 8–14×),
  the same in both directions.
- **Corner cleats extended** along the rails beside the brackets (outer cleat y −2.175..15, back cleat x 42.825..58.5). Their
  front ends are cut on the brace's lower-edge line, as in your sketch. Each bracket bolts into its cleat.
- **Back-rail sister shortened to x 42.825**, where bracket X starts. Bracket X then sits directly against the back rail,
  exactly as bracket Y sits against the outer rail, and the post stays where it is. Worst back-rail stress goes from 741 to
  859 psi (65%), and that ignores the bracket's own contribution.
- **One rail bolt per rail at level 1** (back rail x 56.0, outer rail y 11.0). The other half of each post face is now covered by a
  bracket's vertical leg, which bolts to the post with 3 bolts.
- **Level-2 frame mounts' front ends trimmed** on the shelf-brace line (y + z = 28.19 at Leg 1, x + z = 73.19 at Leg 2). The
  line leaves the board's front face 0.44" up, so it's a small corner, but brace, cleat end and mount end now read as one line.
- **Corner post is a plain 4x4 again:** the brace housings are gone.

### Rev 4b changes

- **Corner post is one 4x4 again**, through a 3⅝" square hole in the level-1 plywood (1/16" clearance all round).
  No cleats at level 2.
- **Level-1 cleats bolted, not glued:** 2 × 3/8" bolts each, through the post into tee-nuts in the cleat. Glued cleats
  would trap the post under the rails. Bolted, the joint is 3.3× the worst case (analysis §3).
- **Leg ladders get bearing cleats** under each frame mount, plus 3/8" bolts through the stretchers (analysis §8).
  Bolts alone in a 2x-on-2x face joint top out at about 0.8× the demand, whatever size or count. Level 2 needs its cleats too
  (bolts alone 0.45–0.77× at design load, about 1.1× even at light shelf loads).
- **Leg mounts and cleats ripped from one 2x8** at 15° so the bevels mate exactly (see cut list).
- **Level-2 cleats' front ends cut at 45°** along the shelf brace's lower edge line, so the cleat reads as a continuation of the brace.
- **Hardware modeled in full** (bolts, washers, nuts, tee-nuts, inserts, housings, slots, pockets). Renders are in `renders/hw/`.
- **Leg cleats and mount bottoms beveled 15°** (matching, low on the ladder side, 0.40" drop) so the frame hooks onto the legs
  and the weight draws each mount against its ladder. This mainly helps assembly; corner cleats stay flat.
- **Inner Rail Y sistered full length** (x 31.5..33, y −42..12), glued and screwed. A single 2x4 was at 82% of allowable with
  250 lb at mid-span and over it with someone kneeling on the desk. Sistered, the worst case is 61%. Wing-B joists shortened to
  25½ (x 33..58.5) and hung from the sister.
- **Level-2 shelf cut as 2 strips** (75¾ × 15 along wing A, 15 × 60 along wing B, with a ¾ × 15 notch at the back). The only seam is over the L2 inner Y rail,
  so the **L2 seam joist and its 2 hangers are deleted**. 100 lb at x = 30 sags the same as with the joist (0.108").

### Rev 4 changes

- ~~**Corner post split in two.**~~ (reverted in 4b) With the tops screwed to the frames, a continuous post would be trapped: the
  level-1 top wraps it, the level-2 top is above it, and the cleats and floor stop it moving down.
  - The lower post stops under the level-1 plywood. The upper post stands on the plywood, directly over it,
    and carries the level-2 corner down to it in bearing.
  - The level-1 plywood no longer needs a notch at the corner.
- **Level-2 cleats deleted.** The bolts alone have a 3× margin (analysis §5). Without them, the upper post can tip out (see removal).
- **Knee braces are V2 (inside, hidden hardware).** The plates are gone. V1 is kept in the hidden collection
  "Alt V1 Knee Braces (plates)" for comparison (analysis §10).
- **Wing B: Center Rail Y replaced by two cross joists** at y −27 and −8. Center Rail Y was in the way of brace X.
  The joists also let wing B's plywood span along its grain (strong direction) instead of across it, so the
  result is as good or better: 250 lb in the middle of wing B → 0.12".
- **Inner Rail Y back flush with wing B's edge (x 30..31.5).** In rev 3 it stuck out 0.75" past the top along wing B's
  front edge (y −42..−15), and so did the Leg 2 mount. A **Seam Ledger** (x 28.5..30, y −15..12) now carries wing A's edge
  at the panel seam, and the Front Rail and Center Rail X hang on it.
- **Level 2 raised 4.25"** for 27" clear above the work surface.
- **Lower stretchers lowered** to a center 7" off the floor, bottom 5¼". That's about 25% stiffer in racking
  than the old 12¾" (analysis §11), and it leaves vacuum and foot clearance underneath.
- **Corner post bolts reversed:** hex heads on the post's inside faces, tee-nuts flush in the rails' outer faces.
  Everything can now be undone from inside with the desk against the walls.

## Joints

| Joint type | Where | Method |
|---|---|---|
| Frame corner | back rail / outer rail at the corner post (both levels): the only joint without a hanger, because the post assembly fills that inside corner | butt, glue + 2 screws; the post assembly bolts tie it |
| Face-mount hangers (22) | L1: front rail → inner Y and → Leg 1 mount, center X → inner Y and → Leg 1 mount, back rail + sister → Leg 1 mount (**double**), inner Y + sister → back sister (**double**) and → Leg 2 mount (**double**), outer rail → Leg 2 mount, joists 1, 2 and 3 → inner Y sister and → outer rail, Wing B brace → joists 1 and 3. L2: front → inner Y and → Leg 1 mount, back rail → Leg 1 mount, inner Y → back rail and → Leg 2 mount, outer rail → Leg 2 mount | LUS24 class (doubles LUS24-2, 3⅛" seat), maker's fasteners |
| Sisters | glued and screwed to the inner Y rail / back rail | glue + 3" screws every 8" |
| Legs to frame | frame mount sits on a 2x4 cleat glued + screwed to the ladder's inner face; bolted face-to-face through the stretcher | 3/8"-16 × 3" bolts into tee-nuts on the mount's inner face, **match-drilled 25/64"**. Leg 1 L1 at y −9.75, −3.25, 3.25, 9.75; Leg 2 L1 at x 35, 41.75, 48.25, 55 (z −1.75). Leg 1 L2 at y 4.5, 9.5; Leg 2 L2 at x 49, 54.5 (z 29.5). Bolts stay off the posts because the rail ends land there. |
| Plywood to frame | every rail it crosses | #8 × 1¼" screws at 8" (edges) / 12" (field) |

## Corner post assembly (rev 4d)

One permanent, glued and screwed assembly: the post, two cleats and two trusses. Renders: `renders/hw/01–06`
(`05_post_assembly_alone.png` shows it on its own).

| Part | Size | Position (Y side; X side is the mirror x = y + 45, slab y 12..13.5) |
|---|---|---|
| Post | 4x4 × 57¾ | x 55..58.5, y 10..13.5, z −27..30.75, on a leveler; passes through a 3⅝" hole in the L1 plywood, ½" under the L2 plywood |
| Outer cleat | 2x4, 17 ¼ LP | x 58.5..60, y −2.25..15, z −7..−3.5, under the outer rail; front end on the brace line |
| Back cleat | 2x4, 15 ¾ LP | x 42.75..58.5, y 13.5..15, z −7..−3.5, under the back rail |
| Truss horizontal leg | 2x4 × 12 ¼, on edge | x 57..58.5, y −2.25..10, z −3.5..0; end butts the post face |
| Truss brace | 2x4, 17 5/16 LP, level cut top / plumb cut bottom | lower edge on y + z = −5.75, upper edge on y + z = −0.80; plumb end on the post face (z −15.75..−10.80) |

- **Glue-up:** do it on a flat bench, with each truss's outer face flush with its cleat's inner face. Use glue plus #10 × 3"
  structural screws at every joint:
  - cleat → post side face (2 screws);
  - brace → cleat (face to face, about 15 in², 2 screws);
  - brace plumb end → post (2 screws, driven in from the post's far face before assembly);
  - horizontal leg → brace and → post (2 screws each).
  The glue lines alone are about 6× the brace force.
- **Bolts, post assembly to frame only:**
  - **Level 1:**
    - Truss horizontal leg → rail: 2 × 3/8"-16 × 3" hex **through-bolts** + washer, through the leg and the rail into a flush tee-nut in the rail's outer face. Y at y −0.75 and 6.0; X at x 44.25 and 51.0; all at z −1.75.
    - Post → rail: 1 × 3/8"-16 × 5" hex bolt + washer into a flush tee-nut. Back rail at x 56.0, z −1.5; outer rail at y 11.0, z −2.5.
  - **Level 2:** post → rails, 2 × 5" bolts per rail into tee-nuts, at z 29.75 (back) / 28.75 (outer).
  - All 10 heads face into the desk.
- **How it works:**
  - **Vertical:** the rails sit on the cleats (8.9×).
  - **Twisting:** each truss is a rigid triangle with the post as its third side. The brace force (about 220 lb under a 100 lb
    shove at the end of wing B) goes into the post through glue, and into the rail through the 2 bolts along the grain (3.9×).
    Desk twist stiffness is 20× unbraced, and the far end of wing B moves 0.013".

## Corner removal sequence (rev 4d)

1. Remove both legs (their bolts into the frame mounts). Prop the frame, or have a helper.
2. Lay the bench on its side.
3. Remove the 10 post-assembly bolts: 4 truss bolts and 2 post bolts at level 1, 4 post bolts at level 2.
4. Slide the post assembly out the bottom, along the post's length. The trusses and cleats sit below the rails and the plywood,
   so nothing catches. The level-2 frame and both tops stay on.

Assembly is the reverse: with the bench on its side, slide the post assembly in until the cleats seat under the rails, bolt,
stand the bench up, then fit the legs.

## Plywood tops (rev 4e)

- **Material:** 3/4" (23/32") plywood, **one 4 × 8 sheet per level** (the two sheets are different materials). Either sheet
  can go on either level; level 1 is the work surface, so give it the harder-wearing face. 1/8" kerf allowed.
  Cutting diagram: `renders/cut_sheets.png`.

| Piece | Size | Plan position | Features | Grain |
|---|---|---|---|---|
| **1A** | 90 × 30 | x −30..60, y −15..15 | notch 1½ × 3½ at Leg 1's back post (x −30..−28.5, y 11.5..15); 3⅝" square hole for the corner post (x 54.94..58.56, y 9.94..13.56: 1 7/16 in from the right end and the back edge) | along x |
| **1B** | 30 × 15 | x 30..60, y −30..−15 | none | along x |
| **1C** | 30 × 15 | x 30..60, y −45..−30 | notch 3½ × 1½ at Leg 2's outer post (x 56.5..60, y −45..−43.5) | along x |
| **2A** | 75 × 15 | x −30..45, y 0..15 | none; the end rests on the 7" seam block | along x |
| **2B** | 60 × 15 | x 45..60, y −45..15 | none | along y |

- **Sheet 1 (level 1):**
  1. Rip a 30" strip.
  2. Crosscut it to 90: that's **1A**, leaving a 5⅞ × 30 offcut.
  3. From the 17⅞" remainder, crosscut two 30" lengths and rip both to 15: **1B** and **1C**.
  4. Leftover: 17⅞ × 35¾, two 2¾ × 30, and 5⅞ × 30.
- **Sheet 2 (level 2):**
  1. Rip two 15" strips.
  2. Crosscut them to 75 (**2A**) and 60 (**2B**).
  3. Leftover: **17¾ × 96** (good for a lower shelf or jigs), 15 × 20⅞, and 15 × 35⅞.
- **Seams:**
  - 1A/1B at y −15, over Joist 3.
  - 1B/1C at y −30, over Joist 1.
  - 2A/2B butt at x 45: 2B on the L2 inner Y, 2A's end on the seam block (4x4 offcut).
  - Every panel edge bears ¾" or more on a joist, rail or cleat. Screw both sides of every seam at 6".

## Feet

Use levelers in all 5 floor posts: a 3/8"-16 threaded insert plus a rubber-padded foot.

## Cut list (rev 4, 2x4 1.5 × 3.5; current cut list: drawings sheet 09)

| Qty | Length | Part |
|---|---|---|
| 2 | 86 | Frame 1 and Frame 2 Back Rail |
| 1 | 68 ¾ | Frame 1 Back Rail Sister |
| 1 | 73 | Frame 2 Front Rail |
| 2 | 58¼ | Leg 1 Back Post, Leg 2 Outer Post |
| 2 | 58 | Frame 1 Front Rail, Frame 1 Center Rail X |
| 3 | 54½ | Frame 1 Outer Rail Y, Frame 2 Outer Rail Y, Frame 2 Inner Rail Y |
| 2 | 53 | Frame 1 Inner Rail Y + Inner Rail Y Sister |
| 3 | 23½ | Frame 1 Wing B Joists 1–3 |
| 1 | 13½ | Frame 1 Wing B Brace (from offcut) |
| 2 | 27 | Leg 1 Front Post, Leg 2 Inner Post |
| 4 | 23 | Leg 1/2 Upper and Lower Stretchers |
| 2 | 11½ | Leg 1/2 Shelf Stretchers |
| 1 | 7 | Frame 2 Seam Cleat (4x4, from the corner-post offcut) |
| 2 | 15 5/8 LP | Leg 1/2 Shelf Braces |
| 2 | 12 ¼ | Corner truss horizontal legs |
| 2 | 17 5/16 LP | Corner truss braces (level / plumb cuts) |
| 1 | 17 ¼ LP | Corner cleat, outer (45° front end) |
| 1 | 15 ¾ LP | Corner cleat, back (45° front end) |
| 1 | 41 3/16 | Accessory desk inner upright |
| 1 | 14 3/16 | Accessory desk outer upright |
| 2 | 18 5/16 | Accessory desk arms |
| 2 | 15 9/16 LP | Accessory desk braces (45° both long edges, 3½ wide) |

Bench alone: 34 pieces, 1199¼" (100 ft). With the accessory desk: 40 pieces, 1322⅜" (110 ft), which nest into 15 × 8' 2x4
with a ⅛" kerf per piece (sheet 07), so **buy 16–17**. Also **1 × 2x8 × 8'** (below), **1 × 4x4 × 8'** (57¾ corner post + 7 seam block),
**30" of 1x2** (desk apron) and **2 sheets of 3/4" plywood** (one per level, see Plywood tops).

### Leg mounts and cleats from one 2x8

The 4 frame mounts (30, 30, 15, 15) and the 4 leg cleats (the same lengths) are mating pairs, so cut them all from one 2x8:
1. Crosscut the 2x8 into two 48" pieces (easier to rip than 8').
2. Rip each down the middle with the blade tilted **15°**. Both faces of the bevel come from the same cut, so they mate exactly
   with no angle matching.
3. From each 48" pair, cut a 30 and a 15 from both halves. The half with the factory edge on **top** becomes the frame
   **mounts**: that edge sits flush with the frame top. The other half becomes the **cleats**, with their factory edge down.
4. 7¼ − ⅛ kerf = 7⅛, against the 7.0 needed (mount 3.5 + cleat 3.5 on the inner face). Take the extra ⅛ off the cleat bottoms.
5. Cut the 45° front end on the two 15" cleats (along the shelf-brace line).

Keep each mount with the cleat it was cut against, and mark the pairs.

## Hardware

### Bolt BOM (rev 4d): all through-bolts, 22 in total, all 3/8"-16

Counted from the model (`HW Bolts` collection). Every bolt goes all the way through both parts into a **tee-nut let in flush**
on the far face (1" × 1/16" counterbore). There are no threaded inserts or lag/hanger bolts left in the structure.

| Joint | Bolts | Bolt | Head side → tee-nut side |
|---|---|---|---|
| Leg 1 → Frame 1 mount | 4 (y −9.75, −3.25, 3.25, 9.75; z −1.75) | 3" flat-head joint-connector (hex key) | ladder outside face → mount inner face |
| Leg 2 → Frame 1 mount | 4 (x 35, 41.75, 48.25, 55; z −1.75) | 3" flat-head joint-connector | ladder outside face → mount inner face |
| Leg 1 → Frame 2 mount | 2 (y 4.5, 9.5; z 29.5) | 3" flat-head joint-connector | ladder outside → mount inner |
| Leg 2 → Frame 2 mount | 2 (x 49, 54.5; z 29.5) | 3" flat-head joint-connector | ladder outside → mount inner |
| Corner post → L1 back rail | 1 (x 56.0, z −1.5) | 5" hex | post inner face → rail outer face |
| Corner post → L1 outer rail | 1 (y 11.0, z −2.5) | 5" hex | post inner face → rail outer face |
| Corner post → L2 back rail | 2 (x 55.75, 57.75; z 29.75) | 5" hex | post inner face → rail outer face |
| Corner post → L2 outer rail | 2 (y 10.75, 12.75; z 28.75) | 5" hex | post inner face → rail outer face |
| Truss Y → L1 outer rail | 2 (y −0.75, 6.0; z −1.75) | 3" hex | truss room face → rail outer face |
| Truss X → L1 back rail | 2 (x 44.25, 51.0; z −1.75) | 3" hex | truss room face → rail outer face |

| Buy | Item |
|---|---|
| 12 | 3/8"-16 × 3" flat-head joint-connector bolt (¾" head, hex drive) |
| 6 | 3/8"-16 × 5" hex bolt |
| 4 | 3/8"-16 × 3" hex bolt |
| 22 (+4 spare) | 3/8"-16 tee-nut (4-prong, ~1" flange) |
| 10 (+4 spare) | 3/8" SAE flat washer (under the hex heads) |

To take the bench apart, remove: 12 leg bolts, then the 10 post-assembly bolts (2 + 4 at level 1, 4 at level 2).

### Other hardware

| Qty | Item | Use |
|---|---|---|
| ~14 | #10 × 3" structural screw | post assembly glue-up |
| 19 | face-mount 2x4 joist hanger (LUS24 class) | |
| 3 | double 2x4 face-mount hanger (3⅛" seat, LUS24-2 class) | L1 inner Y + sister → back sister and → Leg 2 mount; L1 back rail + sister → Leg 1 mount |
| 16 | #10 × 3" structural screw | leg bearing cleats → ladder (with glue) |
| 3 | #10 × 3" structural screw | inner Y → L2 seam block, driven from the inner Y's east face (with glue) |
| ~120 | #8 × 1¼" screw | plywood → frames |
| 5 | 3/8"-16 threaded insert + rubber leveling foot | feet (the only inserts, for leveler adjustment) |
