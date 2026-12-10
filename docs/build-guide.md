# Build guide

1. [Design the PCB in Circuit Wizard](#1-design-the-pcb-in-circuit-wizard)
2. [Make and solder the PCB](#2-make-and-solder-the-pcb)
3. [Wire the hub module and the switch](#3-wire-the-hub-module-and-the-switch)
4. [Test before connecting a computer](#4-test-before-connecting-a-computer)
5. [Print and assemble the case](#5-print-and-assemble-the-case)
6. [Troubleshooting](#6-troubleshooting)

---

## 1. Design the PCB in Circuit Wizard

You need three things open while you work:
the [schematic](images/schematic.png), the [connection list](../hardware/netlist.md)
and the [placement guide](images/pcb-layout.png).

### 1a. Draw the circuit diagram
1. Start a new circuit and add the parts from the [parts list](../hardware/bom.csv):
   fuse, capacitors, resistor and LEDs are in the standard parts gallery.
2. Circuit Wizard's library may not have USB sockets, the 4PDT switch or the hub
   module. Where a part is missing, use **PCB pads / terminal pins** instead and
   label them clearly, e.g. `J1-1 VBUS`, `J1-2 D-`.
3. Draw the wires using the connection list. Each net name (like `HUB_D+`) is one
   wire, or a group of joined wires.
4. Go through the connection list row by row and tick off each pin, so nothing is missed.

### 1b. Lay out the PCB
1. Convert the circuit to a PCB layout. Set the board size to **90 × 64 mm**.
2. Add four **3.2 mm holes** at (3.5, 3.5), (86.5, 3.5), (3.5, 60.5) and (86.5, 60.5),
   measured from the bottom-left corner. These line up with the case's standoffs.
3. Place the parts at the positions in the [placement guide](images/pcb-layout.png).
   The **edge parts are the ones that matter**, because the case is cut to fit them:
   - J1 / J2 (USB-B) centred at x = 20 and x = 50 on the **back** edge
   - J3 / J4 (USB-A) centred at x = 22 and x = 46 on the **front** edge
   - LED1 / LED2 at x = 70 and x = 78 on the front edge
   - **every USB socket's front face should stick out 1 mm past the board edge**

   The small parts (F1, C1, C2, R1) can go anywhere that makes routing easy.
4. If you build your own USB socket footprints from pads, copy the pin and shell
   tab spacing from **the datasheet of the sockets you actually bought**. They
   vary a little between makers.
5. Leave the **hub bay** (40 × 26 mm) clear of pads. Tracks under it are fine if
   the module goes on foam tape, but keep them away from its pins.

### 1c. Route the tracks
- **Data tracks (D+ and D−):** run each pair side by side, keep them as short as
  you can, and make both tracks in a pair about the same length. Keep them away
  from the 5 V tracks where you can.
- **5 V and GND:** use wider tracks (1 mm or more). These carry up to 500 mA.
- If the autorouter gives you long, wandering data tracks, route them by hand.
- A ground fill (copper pour joined to GND) on the spare copper is a good idea
  if your school's process allows it.

Then print or export the layout in the format your workshop uses (etching, CNC
milling or Gerber files for a PCB maker).

---

## 2. Make and solder the PCB

Solder in this order, **lowest parts first**:

1. R1, C2
2. F1, C1 (**stripe = negative**, to GND)
3. Pads for H1–H3 and SW1 (if you are fitting pin headers, fit them now)
4. J3, J4 (USB-A), then J1, J2 (USB-B). Solder the big shell tabs too: they
   hold the socket against plug forces.
5. LEDs last (see below).

**Fitting the LEDs:** they shine out of the front wall. Push each LED into its
holes, bend both legs 90° about **2.5 mm** above the board so the LED lies
horizontally with its centre 2.5 mm above the PCB, and push it forward so its
dome sticks about 3.5 mm out past the board edge. The **long leg is the anode (+)**.
Tip: tack one leg, put the base in the case with the PCB, adjust the LED until it
sits in its hole, and only then solder the other leg.

---

## 3. Wire the hub module and the switch

### Hub module (U1)
1. Find the four upstream pads on your module (often labelled `5V/VCC`, `D-/DM`,
   `D+/DP`, `GND`, sometimes marked "IN" or "UP") and two downstream ports.
   Check the labels on **your** module: layouts differ.
2. Stick the module in the hub bay with foam tape.
3. Wire with short (≤ 4 cm) wires:
   - upstream 5V, D−, D+, GND → **H1** 5V, D−, D+, GND
   - downstream port 1 D−, D+, GND → **H2** D−, D+, GND (leave H2 5V empty)
   - downstream port 2 D−, D+, GND → **H3** D−, D+, GND (leave H3 5V empty)

### Toggle switch (SW1)
A 4PDT switch has 12 lugs in 3 rows of 4. The **middle row holds the commons**.
When you flip the lever one way, each common connects to the lug in the **row at
the other end** (the lever is on the opposite side of the pivot from the contacts).

The lid is labelled **PC 1 towards the back** and **PC 2 towards the front**, so:
- with the switch fitted in the lid, the lever pushed to the back connects the
  commons to the **front** row of lugs, and that front row goes to the PC1 pads.

1. Put the switch in the lid, nut on top.
2. Solder 12 wires (~6 cm) to the lugs **before** you put the lid on. Twist the two
   wires of each data pair (pole B and pole C wires) loosely together.
3. Solder the other ends to the matching **SW1 pads** on the PCB (the pad grid is
   laid out like the lugs: see [the netlist](../hardware/netlist.md#sw1-pad-grid-on-the-pcb)).

Not sure which lugs connect? Check with a multimeter on continuity (beep) mode
before soldering: flip the lever and see which outer lug beeps with each middle lug.

---

## 4. Test before connecting a computer

Do these with a multimeter **before** plugging anything into a PC:

| Test | Expect |
|---|---|
| Resistance across J1 pin 1 and pin 4 (5V to GND) | **not** near 0 Ω (a short) in either switch position |
| Same for J2 | not a short |
| Switch to PC 1: beep J1-2 to hub D−, J1-3 to hub D+ | beep |
| Switch to PC 2: beep J2-2 to hub D−, J2-3 to hub D+ | beep |
| In each position: the *other* PC's D+ / D− to the hub | **no** beep |
| J3-2/J3-3 to hub port-1 D−/D+, and J4 to port 2 | beep |
| D+ to D− on any socket | no beep |

Then:
1. Plug **only PC 1** in, switch to PC 1. LED1 should light. Plug in the keyboard
   and mouse: they should work.
2. Flip to PC 2: LED1 goes out (LED2 stays off, because PC 2 isn't plugged in).
3. Plug PC 2 in and flip between them. The keyboard and mouse take about 1–2 s to
   come back after each switch, while the PC detects them. That is normal.

---

## 5. Print and assemble the case

Files: [`case/stl/base.stl`](../case/stl/base.stl) and [`case/stl/lid.stl`](../case/stl/lid.stl)
(the lid STL is already flipped so its top face is on the print bed).

| Setting | Suggestion |
|---|---|
| Material | PLA or PETG |
| Layer height | 0.2 mm |
| Walls / perimeters | 3 |
| Infill | 20 % |
| Supports | **base:** supports for the port openings help but are not essential (bridges are 17.5 mm or less); **lid:** none |

**Assembly**
1. Screw the PCB onto the four standoffs (M3 × 6 self-tapping screws).
2. Check that the USB sockets line up with the openings and that the LEDs poke
   through their holes.
3. Fit the switch in the lid, wired to the PCB, then lower the lid on. The lip
   locates it, and four M3 × 10 countersunk screws go into the corner pillars.
4. Add rubber feet.

**Changing the case:** open `case/km_switch_case.scad` in
[OpenSCAD](https://openscad.org) (free). The values at the top (clearances,
screw hole sizes, heat-set inserts vs self-tapping) can be changed directly. If
you move parts on the PCB, change them in `tools/layout.py`, run
`python3 tools/layout.py`, then re-export the STLs:

```
cd case
openscad -D 'part="base"' -o stl/base.stl km_switch_case.scad
openscad -D 'part="lid"'  -o stl/lid.stl  km_switch_case.scad
```

---

## 6. Troubleshooting

| Problem | Likely cause |
|---|---|
| Nothing works, LED off | Selected PC isn't on / cable not in; F1 tripped (unplug for 30 s); 5 V wire from SW1 pole A |
| LED on but "USB device not recognised" | D+ and D− swapped somewhere (check each pair end to end); dry joint on a data wire |
| Works on one PC but not the other | That side's wiring on SW1 (pole B/C throws), or J1/J2 solder joints |
| Labels on the lid are the wrong way round | The switch is in the lid upside-down: rotate it 180° |
| Keyboard works but mouse doesn't (or the other way) | H2/H3 wiring to the hub module, or J3/J4 joints |
| Drops out now and then | Data wires too long or not twisted; try a shorter / better USB cable to the PC |
| Hub module gets hot | Short on the module's 5 V, or C1 fitted backwards. **Unplug at once.** |
