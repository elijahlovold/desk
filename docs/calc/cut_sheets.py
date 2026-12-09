# /// script
# dependencies = ["matplotlib"]
# ///
"""Cutting diagrams for the two 4x8 sheets (rev 5: measured lumber, 2x4 1 11/32 x 3 3/8, 4x4 3 3/8). One sheet per level (different materials).
1/8" kerf, face grain along the 96" length. Writes ../../renders/cut_sheets.png. Run: uv run cut_sheets.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

K = 0.125
# sheet coords: u along the 96" length (grain), v across the 48" width
L1 = [  # name, polygon in sheet coords, label, plan position
    ("1A main", [(0, 0), (90, 0), (90, 30), (43 / 32, 30), (43 / 32, 26.625), (0, 26.625)], "1A  90 x 30\nx -30..60, y -15..15\nnotch 1 11/32 x 3⅜ (Leg 1 back post)\n3½ sq hole (corner post)"),
    ("1C arm front", [(0, 30 + K), (26.625, 30 + K), (26.625, 30 + 43 / 32 + K), (30, 30 + 43 / 32 + K), (30, 45 + K), (0, 45 + K)], "1C  30 x 15\ny -45..-30\nnotch 3⅜ x 1 11/32\n(Leg 2 post)"),
    ("1B arm rear", [(30 + K, 30 + K), (60 + K, 30 + K), (60 + K, 45 + K), (30 + K, 45 + K)], "1B  30 x 15\ny -30..-15"),
]
HOLE = (90 - 2.3125 - 3.5, 30 - 2.25 - 3.5, 3.5)   # u0, v0, size: 2 5/16 from the end, 2 1/4 from the back edge (rev 5)
L2 = [
    ("2A strip", [(0, 0), (75, 0), (75, 15), (0, 15)], "2A  75 x 15   x -30..45, y 0..15"),
    ("2B arm", [(0, 15 + K), (60, 15 + K), (60, 30 + K), (0.75, 30 + K), (0.75, 30 + K - 15 + 15), (0, 30 + K)], ""),
]
# 2B: 60 long (y -45..15) x 15 (x 45..60), notch 3/4 x 15 at the back end (x 45..45.75, y 0..15)
L2[1] = ("2B arm", [(0, 15 + K), (60, 15 + K), (60, 30 + K), (0, 30 + K)], "2B  60 x 15   x 45..60, y -45..15")

FS, FS_OFF = 10.5, 9.5                     # sized to stay legible on the A4 drawing (sheet 08 shrinks the image to ~130 mm)
fig, axs = plt.subplots(2, 1, figsize=(6, 6.5))
for ax, parts, title, col in ((axs[0], L1, "Sheet 1: level 1 (work top)  3 pieces", "#c8ad84"),
                              (axs[1], L2, "Sheet 2: level 2 (shelf)  2 pieces", "#dcc9a0")):
    ax.add_patch(Rectangle((0, 0), 96, 48, fc="#eeeeee", ec="k", lw=1.5, hatch="//", alpha=0.6))
    for name, poly, lab in parts:
        ax.add_patch(Polygon(poly, fc=col, ec="k", lw=1.2))
        us = [p[0] for p in poly]; vs = [p[1] for p in poly]
        ax.text((min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2, lab, ha="center", va="center", fontsize=FS - 1.5 if name.startswith("1C") else FS)
    if parts is L1:
        ax.add_patch(Rectangle(HOLE[:2], HOLE[2], HOLE[2], fc="white", ec="k"))
        ax.text(93, 15, "offcut 5⅞ x 30", ha="center", va="center", fontsize=FS_OFF, rotation=90)
        ax.text(78, 39, "offcut 17⅞ x 35¾", ha="center", va="center", fontsize=FS_OFF)
        ax.text(30, 46.7, "offcuts 2¾ x 30 (ripped off 1B and 1C)", ha="center", va="center", fontsize=FS_OFF - 1.5)
    else:
        ax.text(48, 39.5, "offcut 17¾ x 96 (spare: lower shelf, jigs)", ha="center", va="center", fontsize=FS_OFF)
        ax.text(86, 7.5, "offcut\n20⅞ x 15", ha="center", va="center", fontsize=FS_OFF)
        ax.text(78, 22.6, "offcut 35⅞ x 15", ha="center", va="center", fontsize=FS_OFF)
    ax.set_xlim(-2, 98); ax.set_ylim(-2, 50); ax.set_aspect("equal"); ax.set_title(title, loc="left", fontsize=FS)
    ax.tick_params(labelsize=FS_OFF - 1)
    ax.set_xticks(range(0, 97, 12)); ax.set_yticks(range(0, 49, 12)); ax.grid(alpha=0.2)
    ax.annotate("", xy=(96, -1.2), xytext=(60, -1.2), arrowprops=dict(arrowstyle="->"))
    ax.text(58, -1.2, "face grain", ha="right", va="center", fontsize=FS_OFF - 1)
fig.suptitle("Plywood cutting plan, rev 5: 3/4\" nominal (23/32\") x 48 x 96,\n1/8\" kerf (one sheet per level)", fontsize=FS)
fig.tight_layout()
fig.savefig("../../renders/cut_sheets.png", dpi=260)        # same 1560 x 1690 px as before
print("ok")
