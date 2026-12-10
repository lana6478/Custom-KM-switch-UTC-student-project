# Custom KM Switch (UTC student project)

A **keyboard + mouse switch**: one keyboard and one mouse shared between **two
computers**. Flip the switch on top and the keyboard and mouse move from PC 1
to PC 2. An LED shows which PC is in control.

- Custom through-hole PCB, designed in **Circuit Wizard** and hand-soldered
- **No programming / firmware**: it is a purely electrical switch
- 3D-printed two-part case (base + screw-on lid)

![Case preview](docs/images/case-front.png)

## How it works

```
 PC 1 ──USB-B──┐                    ┌── USB-A ── Keyboard
               ├── SW1 (4PDT) ── USB hub module ─┤
 PC 2 ──USB-B──┘                    └── USB-A ── Mouse
```

1. **The hub module** lets the keyboard and mouse share a single USB
   connection, so each PC only needs one cable.
2. **SW1, a 4-pole double-throw (4PDT) toggle switch**, connects the hub's
   upstream connection to one PC or the other. Its four poles switch:
   - **A:** the 5 V supply: the hub, keyboard and mouse are powered by the selected PC
   - **B and C:** the two USB data lines, D− and D+
   - **D:** which LED is lit
3. When you flip the switch, the old PC sees the keyboard and mouse unplugged
   and the new PC sees them plugged in. They work again after about 1–2 seconds.
4. **F1**, a resettable fuse, protects the PC's USB port if anything shorts.
   **C1/C2** smooth the 5 V supply when the hub switches on.

Keyboards and mice use slow USB speeds (1.5 or 12 Mbit/s), which is why a
mechanical switch carrying the data lines works reliably.

## Files

| Path | What's in it |
|---|---|
| [`docs/images/schematic.png`](docs/images/schematic.png) | Circuit diagram (also `.svg`) |
| [`hardware/netlist.md`](hardware/netlist.md) | Every connection, net by net: use it to check your Circuit Wizard drawing |
| [`hardware/bom.csv`](hardware/bom.csv) | Parts list |
| [`docs/images/pcb-layout.png`](docs/images/pcb-layout.png) | PCB size, mounting holes and part positions (also `.svg`) |
| [`docs/build-guide.md`](docs/build-guide.md) | Step by step: Circuit Wizard → soldering → wiring → testing → case |
| [`case/stl/`](case/stl) | `base.stl` and `lid.stl`, ready to slice and print |
| [`case/km_switch_case.scad`](case/km_switch_case.scad) | Editable OpenSCAD source for the case |
| [`tools/`](tools) | Python scripts that draw the schematic and layout and generate the case dimensions |

## Key numbers

| | |
|---|---|
| PCB | 90 × 64 mm, 4 × M3 holes 3.5 mm in from each corner |
| Case (outside) | 110 × 70 × 32.5 mm |
| Supply | 5 V from the selected PC's USB port, fused at 500 mA |
| Switching | 4PDT ON-ON toggle, 1/4" (6.35 mm) bushing, in the lid |

## Parts list

See [`hardware/bom.csv`](hardware/bom.csv) for full notes.

| Ref | Part |
|---|---|
| J1, J2 | USB type-B socket, through-hole, right angle |
| J3, J4 | USB type-A socket, through-hole, right angle |
| SW1 | 4PDT ON-ON miniature toggle switch |
| U1 | USB 2.0 hub module (FE1.1s / CH334), 2.54 mm pin holes, fits 40 × 26 mm |
| F1 | 0.5 A resettable PTC fuse |
| C1 | 47 µF 16 V electrolytic |
| C2 | 100 nF ceramic |
| R1 | 1 kΩ resistor |
| LED1, LED2 | 3 mm LEDs (green = PC 1, orange = PC 2) |

## More views

| PCB placement guide | Schematic |
|---|---|
| ![PCB layout](docs/images/pcb-layout.png) | ![Schematic](docs/images/schematic.png) |

![Case from the back](docs/images/case-back.png)

## Possible upgrades

- Add a third USB-A port (the hub module has 4) for a USB stick or headset.
- Replace the toggle switch with a push button, a CD4013 flip-flop and relays.
- Extend to 4 PCs with a rotary switch (4 poles, 4 positions).
