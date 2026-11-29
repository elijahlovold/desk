"""Connection and lateral-stability scratch calcs for the corner post, knee braces and legs.

Units: in, lb, psi. Plain Python, no dependencies:  python3 connections.py
Bolt values: NDS 2018 yield-limit equations (12.3), single shear, normal load duration, no
group/geometry reductions. These are allowable (ASD) values, ~3-5x below ultimate.
"""
from math import sqrt, sin, cos, radians, pi

G_SPF = 0.42          # specific gravity, spruce-pine-fir
FYB = 45000           # bolt bending yield, psi
E = 1.4e6


def fe(theta_deg, D, G=G_SPF):
    """Dowel bearing strength of wood at angle theta to grain (Hankinson)."""
    par = 11200 * G
    perp = 6100 * G**1.45 / sqrt(D)
    t = radians(theta_deg)
    return par * perp / (par * sin(t)**2 + perp * cos(t)**2)


def z_single_shear(D, ls, lm, Fes, Fem, theta_max):
    Re, Rt = Fem / Fes, lm / ls
    Kt = 1 + 0.25 * theta_max / 90
    Rd1, Rd2, Rd3 = 4 * Kt, 3.6 * Kt, 3.2 * Kt
    k1 = (sqrt(Re + 2 * Re**2 * (1 + Rt + Rt**2) + Rt**2 * Re**3) - Re * (1 + Rt)) / (1 + Re)
    k2 = -1 + sqrt(2 * (1 + Re) + 2 * FYB * (1 + 2 * Re) * D**2 / (3 * Fem * lm**2))
    k3 = -1 + sqrt(2 * (1 + Re) / Re + 2 * FYB * (2 + Re) * D**2 / (3 * Fem * ls**2))
    modes = {
        "Im": D * lm * Fem / Rd1,
        "Is": D * ls * Fes / Rd1,
        "II": k1 * D * ls * Fes / Rd2,
        "IIIm": k2 * D * lm * Fem / ((1 + 2 * Re) * Rd3),
        "IIIs": k3 * D * ls * Fem / ((2 + Re) * Rd3),
        "IV": D**2 / Rd3 * sqrt(2 * Fem * FYB / (3 * (1 + Re))),
    }
    m = min(modes, key=modes.get)
    return modes[m], m


D = 0.375
print("## Bolt capacities (3/8\" bolt, single shear, allowable)\n")
rows = []
# 1. rail (side, 1.5", load perpendicular to its grain) into corner post (main, 3.5", load parallel)
z1, m1 = z_single_shear(D, 1.5, 3.5, fe(90, D), fe(0, D), 90)
rows.append(("Rail -> corner post (vertical load)", z1, m1))
# 2. knee brace (side 1.5") into post (main 3.5"); brace force along brace = 0 deg in brace,
#    45 deg to post grain
z2, m2 = z_single_shear(D, 1.5, 3.5, fe(0, D), fe(45, D), 45)
rows.append(("Knee brace -> corner post (brace axial)", z2, m2))
# 3. 3/16" A36 steel plate (side) into brace end (main 1.5"), brace axial = parallel to grain
FES_STEEL = 1.5 * 58000
z3, m3 = z_single_shear(D, 0.1875, 1.5, FES_STEEL, fe(0, D), 0)
rows.append(("Steel plate -> brace top (brace axial)", z3, m3))
# 4. steel plate into back rail + sister (main 3.0"), brace pull at 45 deg to rail grain
z4, m4 = z_single_shear(D, 0.1875, 3.0, FES_STEEL, fe(45, D), 45)
rows.append(("Steel plate -> back rail + sister", z4, m4))
z5, m5 = z_single_shear(D, 0.1875, 1.5, FES_STEEL, fe(45, D), 45)
rows.append(("Steel plate -> outer rail", z5, m5))
# 6. leg ladder stretcher (1.5) into frame mount (1.5), vertical load perpendicular to both grains
z6, m6 = z_single_shear(D, 1.5, 1.5, fe(90, D), fe(90, D), 90)
rows.append(("Leg stretcher -> frame mount (vertical)", z6, m6))
print("| Joint | Z per bolt | governing mode |\n|---|---|---|")
for n, z, m in rows:
    print(f"| {n} | {z:.0f} lb | {m} |")

# ---------------------------------------------------------------- corner post vertical
R1, R2, P = 253, 181, 250          # from frame_grillage.py (uniform 30 psf), + a person at the corner
print("\n## Corner post, vertical\n")
print(f"Reaction per level (30 psf): L1 {R1} lb, L2 {R2} lb. Worst L1 case with 250 lb near the corner ~{R1+P} lb.")
FC_PERP = 425                       # SPF bearing perpendicular to grain
bear = 1.5 * 3.5 * FC_PERP
print(f"Cleat bearing (rail 1.5\" wide on 3.5\" of cleat, Fc_perp {FC_PERP} psi): {bear:.0f} lb per cleat, "
      f"{2*bear:.0f} lb per level  -> {2*bear/(R1+P):.1f}x the worst case")
print(f"Bolts alone (4 per level): {4*z1:.0f} lb -> {4*z1/(R1+P):.1f}x; they are the backup / clamp, not the main path.")
A44, FC = 3.5 * 3.5, 1150 * 1.15
le_d = 54 / 3.5
print(f"Post compression: {R1+R2+P} lb on a 4x4 (A={A44} in^2) -> {(R1+R2+P)/A44:.0f} psi; "
      f"slenderness le/d={le_d:.1f} unbraced over full 54\" (it is braced at 27\"), capacity is several thousand lb.")

# ---------------------------------------------------------------- lateral / torsion
print("\n## Lateral stability (twist about the leg-plane intersection)\n")
pivot = (-29.25, -44.25)            # Leg 1 plane x=-29.25 meets Leg 2 plane y=-44.25
I_weak = 3.5 * 1.5**3 / 12          # 2x4 post bending out of the ladder plane
I44 = 3.5**4 / 12
h = 25.0                            # floor to frame connection centroid
k_bolt = 180000 * D**1.5            # NDS load/slip modulus per bolt, wood-wood, lb/in

# Ladder posts out of plane: tall posts are continuous to level 2 (rotational restraint ~3EI/L of the
# upper 27" span); short posts get a 2-bolt couple at the mount (arm ~1.5").
krot_tall = 3 * E * I_weak / 27
krot_short = k_bolt * 1.5**2 / 2
k_post = lambda krot, I: 1 / (h**2 / krot + h**3 / (3 * E * I))
k_tall, k_short = k_post(krot_tall, I_weak), k_post(krot_short, I_weak)
# Corner post without braces: two bolts per rail, 2" apart -> rotational spring k*s^2/2
k_c_unbr = k_post(k_bolt * 2.0**2 / 2, I44)
# Corner post with 45 deg knee braces: post spans between rail bolts (z~-2) and brace bolts (z~-13);
# cantilever a=14" to the floor; brace = 2 bolts each end in series, horizontal component cos^2 45.
L, a = 11.0, 14.0
k_br_h = (2 * k_bolt) / 2 * 0.5
k_top = 2 * k_bolt
flex = a**2 * (L + a) / (3 * E * I44) + ((L + a) / L)**2 / k_br_h + (a / L)**2 / k_top
k_c_br = 1 / flex

posts = {  # name: (x, y, stiffness perpendicular to the radius)
    "Leg 1 back post": ((-29.25, 13.25), k_tall),
    "Leg 1 front post": ((-29.25, -13.25), k_short),
    "Leg 2 outer post": ((58.25, -44.25), k_tall),
    "Leg 2 inner post": ((31.75, -44.25), k_short),
}
corner = (56.75, 11.75)
r2 = lambda p: (p[0] - pivot[0])**2 + (p[1] - pivot[1])**2
K_legs = sum(k * r2(p) for p, k in posts.values())
Kt_unbr = K_legs + k_c_unbr * r2(corner)
Kt_br = K_legs + k_c_br * r2(corner)
print(f"Out-of-plane stiffness: tall ladder post {k_tall:.0f} lb/in, short ladder post {k_short:.0f} lb/in")
print(f"Corner post: unbraced {k_c_unbr:.0f} lb/in, with knee braces {k_c_br:.0f} lb/in "
      f"({k_c_br/k_c_unbr:.0f}x)")
print(f"Torsional stiffness about the pivot: unbraced {Kt_unbr:.2e}, braced {Kt_br:.2e} lb-in/rad "
      f"({Kt_br/Kt_unbr:.1f}x)")
F_lat, at = 100, (60, -45)          # 100 lb sideways (Y) shove at the far end of wing B
Mt = F_lat * (at[0] - pivot[0])
for tag, Kt, kc in (("unbraced", Kt_unbr, k_c_unbr), ("braced", Kt_br, k_c_br)):
    th = Mt / Kt
    d_end = th * sqrt(r2(at))
    Fc = kc * th * sqrt(r2(corner))
    print(f"  {tag:9s}: 100 lb Y-push at {at} -> twist {th*1e3:.2f} mrad, end moves {d_end:.3f}\", "
          f"corner post takes {Fc:.0f} lb")
    if tag == "braced":
        Fb = Fc * (h / L) * sqrt(2)
        print(f"  knee brace axial force ~ {Fb:.0f} lb (lever h/L={h/L:.2f}, /cos45) vs "
              f"2 bolts x {z2:.0f} = {2*z2:.0f} lb at the post, plate bolt {z3:.0f} lb + bearing at the top")
        mu = 0.3
        print(f"  corner post foot must react {Fc:.0f} lb by floor friction: mu {mu} x {R1+R2} lb = {mu*(R1+R2):.0f} lb "
              f"(use rubber-padded levellers)")

# ---------------------------------------------------------------- knee brace mechanism variants (rev 4)
print("\n## Knee brace mechanism variants\n")
W_LAG = 1800 * G_SPF**1.5 * D**0.75          # NDS lag-screw withdrawal, lb per inch of thread in side grain
FB_BRACE = 264                                # brace axial force under the 100 lb shove (above)
z_ins, m_ins = z_single_shear(D, 1.5, 1.5, fe(0, D), fe(45, D), 45)   # brace (side) on rail/sister via insert
variants = [
    # name, k_axial tension, k_axial compression, tension capacity, notes
    ("V1 outside braces, post lap 2 bolts + 3/16 steel plate at top",
     k_bolt, k_bolt, min(2 * z2, z3 + 0), "plate and bolt heads proud on the wall side; nuts inside"),
    ("V2 inside braces: top face-lap, 2 bolts into flanged inserts; bottom housed + 3/8 hanger bolt (chosen)",
     1 / (1 / (2 * k_bolt) + 1 / k_bolt), 1 / (1 / (2 * k_bolt) + 1 / (10 * k_bolt)),
     min(2 * z_ins, W_LAG * 2.0), "nothing outside; only two socket heads per brace visible from under the desk"),
    ("V3 inside braces, bed bolt + cross dowel along the brace axis",
     1 / (1 / (2 * k_bolt) + 1 / k_bolt), 1 / (1 / (2 * k_bolt) + 1 / (10 * k_bolt)),
     min(2 * z_ins, 600), "bolt head ends up on the post's wall-side face: can't reach it once the desk is against the wall"),
    ("V4 steel angle knee brackets (welded/bought) bolted in the inside corners",
     2 * k_bolt, 2 * k_bolt, 4 * z1, "stiffest, but industrial look; 8 more bolts"),
    ("V5 no braces, 2 removable L-brackets into wall studs",
     float("nan"), float("nan"), float("nan"), "best if the desk always lives in this corner; zero bulk"),
]
L, a = 11.0, 14.0
def k_corner(k_axial):
    k_h = k_axial * 0.5                        # 45 deg
    return 1 / (a**2 * (L + a) / (3 * E * I44) + ((L + a) / L)**2 / k_h + (a / L)**2 / (2 * k_bolt))
print("| Variant | corner stiffness tension / compression (lb/in) | brace tension capacity (lb) vs 264 | notes |")
print("|---|---|---|---|")
for n, kt, kc, cap, note in variants:
    if kt != kt:
        print(f"| {n} | wall-limited (very high) | – | {note} |"); continue
    print(f"| {n} | {k_corner(kt):.0f} / {k_corner(kc):.0f} | {cap:.0f} ({cap/FB_BRACE:.1f}x) | {note} |")
print(f"\nInsert-bolt lap, 3/8\" (brace 1.5 on rail 1.5): Z = {z_ins:.0f} lb/bolt ({m_ins}). "
      f"Hanger bolt withdrawal 3/8\" lag thread, 2\" in the post: {W_LAG*2:.0f} lb.")

# ---------------------------------------------------------------- rev 4c: fixed triangle bracket (no nut)
print("\n## Rev 4c: fixed triangle bracket (horizontal + vertical + 45° brace, glued; bolts only)\n")
# The bracket acts as a small truss across the rail/post corner: brace B in axial; its horizontal component goes
# along the horizontal leg H into the rail (bolt shear PARALLEL to grain), its vertical component along the
# vertical leg V into the post (also parallel to grain). Both directions work: bolts in shear, no nut in tension.
M_corner = 82 * 25.0                              # lb-in at the corner under the 100 lb shove (braced case above)
lever = (10.0 - (-3.2)) / sqrt(2)                 # corner node (post c/l y=11.75, rail c/l z=-1.75 -> y+z=10) to brace c/l (y+z=-3.2)
F_B = M_corner / lever
F_comp = F_B / sqrt(2)
z_par, m_par = z_single_shear(D, 1.5, 1.5, fe(0, D), fe(0, D), 0)       # H on rail / V on post, insert, along grain
nH, nV = 2, 3
nV_eff = nV + 1 / (1 + 1 / 2)                     # + brace->cleat bolt, in series with the cleat's 2 post bolts
k_eff = 1 / (0.5 * (1 / (nH * k_bolt) + 1 / (nV_eff * k_bolt)))
print(f"Corner moment {M_corner:.0f} lb-in, lever to the brace line {lever:.2f}\" -> brace force {F_B:.0f} lb, "
      f"components {F_comp:.0f} lb along H and along V")
print(f"H -> rail: {nH} x {z_par:.0f} lb ({m_par}) = {nH*z_par:.0f} lb vs {F_comp:.0f} lb ({nH*z_par/F_comp:.1f}x)")
print(f"V -> post: {nV} bolts (1 through-bolt into the cleat tee-nut + 2 into inserts) x {z_par:.0f} = {nV*z_par:.0f} lb "
      f"vs {F_comp:.0f} lb ({nV*z_par/F_comp:.1f}x)")
print(f"Brace-line stiffness ~{k_eff:,.0f} lb/in in BOTH directions (V2: {1/(1/(2*k_bolt)+1/k_bolt):,.0f} pulling / "
      f"{1/(1/(2*k_bolt)+1/(10*k_bolt)):,.0f} pushing)")
kc_new = k_corner(k_eff)
Kt_new = K_legs + kc_new * r2(corner)
print(f"Corner stiffness {kc_new:.0f} lb/in; torsional stiffness {Kt_new:.2e} lb-in/rad = {Kt_new/Kt_unbr:.1f}x unbraced "
      f"(V2: {(K_legs + k_corner(1/(1/(2*k_bolt)+1/k_bolt))*r2(corner))/Kt_unbr:.1f}x pulling / "
      f"{(K_legs + k_corner(1/(1/(2*k_bolt)+1/(10*k_bolt)))*r2(corner))/Kt_unbr:.1f}x pushing)")
th = Mt / Kt_new
print(f"100 lb Y-push at the far end of wing B: end moves {th*sqrt(r2(at)):.3f}\"")

# ---------------------------------------------------------------- rev 4d: truss glued to the post, no vertical leg
print("\n## Rev 4d: truss (horizontal + brace) glued to the post assembly; only the post assembly bolts to the frame\n")
# Post assembly = post + both cleats + both trusses, glued and screwed. The brace's lower end butts the post face and is
# face-glued to the cleat (which is glued + screwed to the post). The only removable joints are post-assembly -> frame:
# 2 through-bolts per truss horizontal (tee-nut in the rail's outer face), 1 through-bolt per rail through the post at L1,
# 2 per rail at L2.
GLUE_SHEAR = 100                                  # psi, conservative for a shop glue line in SPF
A_brace_cleat = 15.0                              # in^2, brace face on cleat face (model overlap)
A_cleat_post = 3.5 * 3.5
k_eff4d = 1 / (0.5 * (1 / (nH * k_bolt) + 1 / (50 * k_bolt)))     # glued side ~rigid vs the bolted side
kc4d = k_corner(k_eff4d); Kt4d = K_legs + kc4d * r2(corner)
print(f"Brace force {F_B:.0f} lb ({F_comp:.0f} lb along each leg).")
print(f"H -> rail: {nH} x {z_par:.0f} lb = {nH*z_par:.0f} lb ({nH*z_par/F_comp:.1f}x).")
print(f"Brace -> post: glue on the cleat face {A_brace_cleat:.0f} in^2 x {GLUE_SHEAR} psi = {A_brace_cleat*GLUE_SHEAR:.0f} lb, "
      f"cleat -> post {A_cleat_post:.0f} in^2 = {A_cleat_post*GLUE_SHEAR:.0f} lb, plus screws ({min(A_brace_cleat, A_cleat_post)*GLUE_SHEAR/F_B:.0f}x before screws).")
print(f"Brace-line stiffness ~{k_eff4d:,.0f} lb/in both ways; corner {kc4d:.0f} lb/in; twist stiffness {Kt4d/Kt_unbr:.1f}x unbraced; "
      f"wing-B end under 100 lb: {Mt/Kt4d*sqrt(r2(at)):.3f}\"")
print(f"Vertical: rails bear on the cleats (now permanent on the post), {2*2231:.0f} lb per level vs 503 lb (8.9x).")
z_perp, _ = z_single_shear(D, 1.5, 1.5, fe(90, D), fe(90, D), 90)
bolts_alone = 2 * z1 + 4 * z_perp
print(f"L1 corner if the cleats carried nothing: 2 post bolts x {z1:.0f} + 4 truss bolts x {z_perp:.0f} (vertical, across the grain) "
      f"= {bolts_alone:.0f} lb vs 503 lb ({bolts_alone/503:.1f}x). The cleats stay: bearing plus the brace's glue path to the post.")

