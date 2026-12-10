"""
Single source of truth for the PCB size, hole positions and the positions of
every part that the 3D-printed case has to line up with.

Running this script:
  1. draws the dimensioned PCB placement guide  -> docs/images/pcb-layout.png / .svg
  2. writes the matching case dimensions        -> case/pcb_positions.scad

Coordinates are in millimetres, origin = bottom-left corner of the PCB as seen
from the top (component side). y = 0 is the FRONT edge (keyboard / mouse side),
y = BOARD_H is the BACK edge (PC cables).

Usage:  python3 tools/layout.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- board ----
BOARD_W = 90.0
BOARD_H = 64.0
PCB_T = 1.6
MOUNT_HOLE_D = 3.2          # M3 clearance
MOUNT_HOLES = [(3.5, 3.5), (BOARD_W - 3.5, 3.5),
               (3.5, BOARD_H - 3.5), (BOARD_W - 3.5, BOARD_H - 3.5)]

# How far the front face of every USB connector sticks out past the PCB edge.
# The case is designed so that this face then touches the inside of the wall.
CONN_OVERHANG = 1.0

# ------------------------------------------------- edge parts (case cut-outs)
# name: (x centre, body width, body depth, body height above PCB)
USB_B = {"J1": (20.0, 12.0, 16.5, 10.9),   # to PC 1
         "J2": (50.0, 12.0, 16.5, 10.9)}   # to PC 2
USB_A = {"J3": (22.0, 14.5, 14.0, 7.0),    # keyboard
         "J4": (46.0, 14.5, 14.0, 7.0)}    # mouse
LED_D = 3.0                                # 3 mm LEDs, legs bent 90 degrees
LED_AXIS_H = 2.5                           # LED centre height above PCB top
LEDS = {"LED1": 70.0, "LED2": 78.0}        # x positions on the front edge

# ----------------------------------------------- internal areas & pads -----
HUB_BAY = (6.0, 18.0, 40.0, 26.0)          # x, y, w, h  (module stuck down here)
HEADERS = {                                # 4 pads each, 2.54 mm pitch, left->right
    "H1 HUB-UP":  (50.0, 42.0),            # 5V  D-  D+  GND
    "H2 HUB-DN1": (50.0, 32.0),
    "H3 HUB-DN2": (50.0, 24.0),
}
HEADER_PINS = ["5V", "D-", "D+", "GND"]

# Pad grid for the 12 wires to the 4PDT toggle switch. Laid out exactly like
# the lugs on the back of the switch: columns = poles, rows = throw/common/throw
SW_PADS_ORIGIN = (66.0, 22.0)              # bottom-left pad
SW_PAD_PITCH = 5.08
SW_COLS = ["A 5V", "B D-", "C D+", "D LED"]
SW_ROWS = ["PC2", "COM", "PC1"]            # bottom row, middle row, top row

# toggle switch hole in the lid (above the PCB at this x, y)
SWITCH_XY = (78.0, 47.0)
SWITCH_HOLE_D = 6.5                        # 1/4" (6.35 mm) bushing
SWITCH_BODY_DEPTH = 18.0                   # body + lugs below the lid (check yours)

# small parts (only a suggestion, place them anywhere that suits your routing)
SMALL = {"F1": (62.0, 12.0), "C1": (72.0, 13.0), "C2": (80.0, 13.0),
         "R1": (86.0, 22.0)}

# ------------------------------------------------------------- case -------
WALL = 2.0
GAP = 1.0           # air gap between PCB edge and inside of wall
PILLAR = 7.0        # square screw pillars at the four inside corners
FLOOR = 2.0
STANDOFF_H = 5.0
INNER_H = 28.0      # floor top to lid underside
LID_T = 2.5


def draw_layout():
    fig, ax = plt.subplots(figsize=(12, 9.2), dpi=150)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), BOARD_W, BOARD_H, fc="#e9f2e4", ec="#2f6b2f", lw=2))

    for (x, y) in MOUNT_HOLES:
        ax.add_patch(Circle((x, y), MOUNT_HOLE_D / 2, fc="white", ec="black", lw=1.2))
        ax.add_patch(Circle((x, y), 3.0, fc="none", ec="grey", lw=0.6, ls=":"))
        ax.text(x, y + 4.3, f"M3\n({x:g}, {y:g})", ha="center", va="bottom", fontsize=6.5)

    # USB-B at the back
    for name, (x, w, d, h) in USB_B.items():
        y1 = BOARD_H + CONN_OVERHANG
        ax.add_patch(Rectangle((x - w / 2, y1 - d), w, d, fc="#9ab7d8", ec="navy"))
        pc = "PC 1" if name == "J1" else "PC 2"
        ax.text(x, y1 - d / 2, f"{name}\nUSB-B\n{pc}", ha="center", va="center", fontsize=8)
        ax.annotate("", xy=(x, BOARD_H + 6), xytext=(0, BOARD_H + 6),
                    arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(x - 2, BOARD_H + 6.6, f"{x:g}", ha="right", fontsize=7)

    # USB-A at the front
    for name, (x, w, d, h) in USB_A.items():
        y0 = -CONN_OVERHANG
        ax.add_patch(Rectangle((x - w / 2, y0), w, d, fc="#9ab7d8", ec="navy"))
        dev = "Keyboard" if name == "J3" else "Mouse"
        ax.text(x, y0 + d / 2, f"{name}\nUSB-A\n{dev}", ha="center", va="center", fontsize=8)
        ax.annotate("", xy=(x, -6), xytext=(0, -6), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(x - 2, -7.8, f"{x:g}", ha="right", fontsize=7)

    for name, x in LEDS.items():
        ax.add_patch(Rectangle((x - LED_D / 2, -CONN_OVERHANG - 2.5), LED_D, 4.5,
                               fc="#7ee07e" if name == "LED1" else "#ffb347", ec="black"))
        ax.plot([x - 1.27, x - 1.27], [2, 5], "k-", lw=1)
        ax.plot([x + 1.27, x + 1.27], [2, 5], "k-", lw=1)
        ax.text(x, 6.2, name, ha="center", fontsize=7)
        ax.annotate("", xy=(x, -11), xytext=(0, -11), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(x - 2, -12.8, f"{x:g}", ha="right", fontsize=7)

    bx, by, bw, bh = HUB_BAY
    ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.2",
                                fc="#fff6cc", ec="#b08900", ls="--"))
    ax.text(bx + bw / 2, by + bh / 2,
            f"USB HUB MODULE BAY\n{bw:g} x {bh:g} mm\n(no tracks here, stick module\n"
            "down with foam tape)", ha="center", va="center", fontsize=8)

    for name, (x, y) in HEADERS.items():
        for i, p in enumerate(HEADER_PINS):
            px = x + i * 2.54
            ax.add_patch(Circle((px, y), 0.85, fc="#d4a017", ec="black", lw=0.6))
            ax.text(px, y - 2.0, p, ha="center", fontsize=5, rotation=90, va="top")
        ax.text(x - 1.5, y + 1.6, name, fontsize=6.5)

    ox, oy = SW_PADS_ORIGIN
    for r, row in enumerate(SW_ROWS):
        for c, col in enumerate(SW_COLS):
            px, py = ox + c * SW_PAD_PITCH, oy + r * SW_PAD_PITCH
            ax.add_patch(Circle((px, py), 1.1, fc="#d4a017", ec="black", lw=0.6))
        ax.text(ox - 2.2, oy + r * SW_PAD_PITCH, row, ha="right", va="center", fontsize=6)
    for c, col in enumerate(SW_COLS):
        ax.text(ox + c * SW_PAD_PITCH, oy + 2 * SW_PAD_PITCH + 2.0, col, ha="center",
                fontsize=5.5, rotation=90, va="bottom")
    ax.text(ox + 7.6, oy - 3.3, "SW1 wire pads (to 4PDT toggle on lid)", ha="center", fontsize=6.5)

    sx, sy = SWITCH_XY
    ax.add_patch(Circle((sx, sy), SWITCH_HOLE_D / 2, fc="none", ec="red", lw=1.2, ls="--"))
    ax.text(sx, sy + 4.3, f"toggle above\n({sx:g}, {sy:g})", ha="center", fontsize=6.5, color="red")

    for name, (x, y) in SMALL.items():
        ax.add_patch(Rectangle((x - 2.5, y - 1.5), 5, 3, fc="white", ec="black", lw=0.7))
        ax.text(x, y, name, ha="center", va="center", fontsize=6.5)

    # overall dimensions
    ax.annotate("", xy=(BOARD_W, -17), xytext=(0, -17), arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text(BOARD_W / 2, -19.5, f"{BOARD_W:g} mm", ha="center", fontsize=9, weight="bold")
    ax.annotate("", xy=(BOARD_W + 6, BOARD_H), xytext=(BOARD_W + 6, 0),
                arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text(BOARD_W + 7.5, BOARD_H / 2, f"{BOARD_H:g} mm", rotation=90, va="center", fontsize=9,
            weight="bold")

    ax.text(BOARD_W / 2, BOARD_H + 12, "BACK EDGE  (cables to the two PCs)", ha="center",
            fontsize=9, weight="bold")
    ax.text(BOARD_W / 2, -24, "FRONT EDGE  (keyboard, mouse, LEDs)", ha="center",
            fontsize=9, weight="bold")
    ax.set_title("KM switch PCB placement guide - top view, mm, origin bottom-left\n"
                 "USB connector faces overhang the board edge by "
                 f"{CONN_OVERHANG:g} mm", fontsize=11)
    ax.set_xlim(-12, BOARD_W + 12)
    ax.set_ylim(-27, BOARD_H + 15)
    ax.set_xticks(range(0, int(BOARD_W) + 1, 10))
    ax.set_yticks(range(0, int(BOARD_H) + 1, 10))
    ax.grid(True, lw=0.3, alpha=0.5)
    fig.tight_layout()
    out = ROOT / "docs" / "images"
    fig.savefig(out / "pcb-layout.png")
    fig.savefig(out / "pcb-layout.svg")
    plt.close(fig)


def write_scad():
    pcb_x0 = WALL + PILLAR + GAP
    pcb_y0 = WALL + GAP
    L = []
    w = L.append
    w("// AUTO-GENERATED by tools/layout.py - edit that file, then re-run it.")
    w(f"board_w = {BOARD_W}; board_h = {BOARD_H}; pcb_t = {PCB_T};")
    w(f"wall = {WALL}; gap = {GAP}; pillar = {PILLAR};")
    w(f"floor_t = {FLOOR}; standoff_h = {STANDOFF_H}; inner_h = {INNER_H}; lid_t = {LID_T};")
    w(f"pcb_x0 = {pcb_x0}; pcb_y0 = {pcb_y0};")
    w(f"mount_holes = {[list(p) for p in MOUNT_HOLES]};")
    w(f"usb_b = {[[v[0], v[1], v[3]] for v in USB_B.values()]};  // [x, width, height]")
    w(f"usb_a = {[[v[0], v[1], v[3]] for v in USB_A.values()]};")
    w(f"led_x = {list(LEDS.values())}; led_d = {LED_D}; led_axis_h = {LED_AXIS_H};")
    w(f"switch_xy = {list(SWITCH_XY)}; switch_hole_d = {SWITCH_HOLE_D};")
    w(f"switch_body_depth = {SWITCH_BODY_DEPTH};")
    (ROOT / "case" / "pcb_positions.scad").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    draw_layout()
    write_scad()
    # sanity check: the switch body must clear the PCB top
    pcb_top = FLOOR + STANDOFF_H + PCB_T
    clearance = (FLOOR + INNER_H) - SWITCH_BODY_DEPTH - pcb_top
    tallest = max(v[3] for v in USB_B.values())
    print(f"switch-to-PCB clearance: {clearance:.1f} mm; "
          f"lid clearance over USB-B: {INNER_H + FLOOR - pcb_top - tallest:.1f} mm")
    print(f"case outside: {BOARD_W + 2 * (WALL + PILLAR + GAP):g} x "
          f"{BOARD_H + 2 * (WALL + GAP):g} x {FLOOR + INNER_H + LID_T:g} mm")
