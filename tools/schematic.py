"""
Draws the KM switch schematic -> docs/images/schematic.svg / .png

Wires between blocks are shown as NET LABELS (the arrow-shaped tags). Every
tag with the same name is connected together - in Circuit Wizard you just draw
a wire between them.

Usage:  python3 tools/schematic.py
"""
from pathlib import Path

import schemdraw
import schemdraw.elements as elm

ROOT = Path(__file__).resolve().parent.parent
schemdraw.config(fontsize=11, lw=1.3)

TAG_LEN = 1.5


def tag(d, at, name, direction="right", lead=1.0):
    """short wire from `at` then a net tag pointing away."""
    ln = getattr(elm.Line().at(at), direction)(lead)
    d.add(ln)
    t = getattr(elm.Tag(width=TAG_LEN).at(ln.end), direction)().label(name, fontsize=9)
    d.add(t)
    return t


def ground(d, at, direction="right", lead=1.0):
    ln = getattr(elm.Line().at(at), direction)(lead)
    d.add(ln)
    d.add(elm.Ground().at(ln.end))


def title(d, xy, text, size=12):
    d.add(elm.Label().at(xy).label(text, fontsize=size, halign="left"))


with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.5)

    # ---------------------------------------------------------- PC inputs --
    title(d, (0, 2.2), "PC INPUTS (USB-B, back panel)")
    def usb_pins(side):
        return list(reversed([elm.IcPin(name="VBUS", pin="1", side=side, anchorname="V"),
                              elm.IcPin(name="D-", pin="2", side=side, anchorname="DM"),
                              elm.IcPin(name="D+", pin="3", side=side, anchorname="DP"),
                              elm.IcPin(name="GND", pin="4", side=side, anchorname="G")]))
    for i, pc in enumerate(["1", "2"]):
        y = -i * 8
        j = elm.Ic(pins=usb_pins("right"), size=(2.2, 4.5), pinspacing=1.0, edgepadH=0.6) \
            .at((0, y)).right().anchor("V").label(f"J{1 + i}\nUSB-B\nto PC {pc}", "left", fontsize=10)
        d.add(j)
        tag(d, j.V, f"PC{pc}_5V")
        tag(d, j.DM, f"PC{pc}_D-")
        tag(d, j.DP, f"PC{pc}_D+")
        ground(d, j.G)
        d.add(elm.Label().at((0.2, y - 4.6)).label("J" + str(1 + i) + " shell -> GND", fontsize=8, halign="left"))

    # ---------------------------------------------------------- switch -----
    X0 = 12
    title(d, (X0 - 1, 2.2), "SW1  4PDT toggle switch (on lid)")
    d.add(elm.Label().at((X0 - 1, 1.3)).label(
        "all 4 poles move together; drawn in position PC 1", fontsize=8, halign="left"))
    poles = [("A", "SW_5V", "PC1_5V", "PC2_5V"),
             ("B", "HUB_D-", "PC1_D-", "PC2_D-"),
             ("C", "HUB_D+", "PC1_D+", "PC2_D+"),
             ("D", "LED_COM", "LED1_A", "LED2_A")]
    sw_tops = []
    for k, (p, com, t1, t2) in enumerate(poles):
        y = -k * 3.6
        s = elm.SwitchSpdt2(action=None).at((X0 + 3, y)).right().label(f"SW1{p}", "bottom", fontsize=9)
        d.add(s)
        sw_tops.append(s)
        tag(d, s.a, com, "left", lead=1.2)
        tag(d, s.b, t1, "right", lead=0.8)
        tag(d, s.c, t2, "right", lead=0.8)
    # dashed mechanical link between the poles
    d.add(elm.Line().at((X0 + 4.25, 0.6)).to((X0 + 4.25, -3 * 3.6 + 0.6)).linestyle("--").color("grey"))
    d.add(elm.Label().at((X0 + 1, -12.6)).label(
        "throw 'PC1' = upper contact, 'PC2' = lower", fontsize=8, halign="left"))

    # ---------------------------------------------------------- power ------
    PX, PY = 12, -19
    title(d, (PX - 1, PY + 1.8), "POWER for hub + devices (comes from the selected PC)")
    t0 = elm.Tag(width=TAG_LEN).at((PX, PY)).left().label("SW_5V", fontsize=9)
    d.add(t0)
    f1 = elm.Fuse().at((PX, PY)).right().label("F1\n500 mA PTC\n(resettable)", fontsize=9)
    d.add(f1)
    l1 = elm.Line().at(f1.end).right(1.5)
    d.add(l1)
    d.add(elm.Dot().at(l1.end))
    c1 = elm.Capacitor(polar=True).at(l1.end).down().label("C1\n47 µF 16 V", "right", fontsize=9)
    d.add(c1)
    d.add(elm.Ground().at(c1.end))
    l2 = elm.Line().at(l1.end).right(3)
    d.add(l2)
    d.add(elm.Dot().at(l2.end))
    c2 = elm.Capacitor().at(l2.end).down().label("C2\n100 nF", "right", fontsize=9)
    d.add(c2)
    d.add(elm.Ground().at(c2.end))
    d.add(elm.Line().at(l2.end).right(1))
    d.add(elm.Tag(width=TAG_LEN).right().label("HUB_5V", fontsize=9))

    # ---------------------------------------------------------- hub module -
    HX = 31
    title(d, (HX - 3, 2.2), "USB HUB MODULE (e.g. FE1.1s / CH334, wired to H1-H3)")
    hub_pins = [
        elm.IcPin(name="5V", pin="H1-1", side="left", anchorname="U5"),
        elm.IcPin(name="D-", pin="H1-2", side="left", anchorname="UDM"),
        elm.IcPin(name="D+", pin="H1-3", side="left", anchorname="UDP"),
        elm.IcPin(name="GND", pin="H1-4", side="left", anchorname="UG"),
        elm.IcPin(name="DN1 D-", pin="H2-2", side="right", anchorname="ADM"),
        elm.IcPin(name="DN1 D+", pin="H2-3", side="right", anchorname="ADP"),
        elm.IcPin(name="DN1 GND", pin="H2-4", side="right", anchorname="AG"),
        elm.IcPin(name="DN2 D-", pin="H3-2", side="right", anchorname="BDM"),
        elm.IcPin(name="DN2 D+", pin="H3-3", side="right", anchorname="BDP"),
        elm.IcPin(name="DN2 GND", pin="H3-4", side="right", anchorname="BG"),
    ]
    hub_pins = list(reversed([p for p in hub_pins if p.side == "left"])) + \
        list(reversed([p for p in hub_pins if p.side == "right"]))
    hub = elm.Ic(pins=hub_pins, size=(5, 7), pinspacing=1.1, edgepadH=0.7) \
        .at((HX, -0.5)).right().anchor("U5").label("U1\nUSB 2.0\nHUB\nMODULE", fontsize=10)
    d.add(hub)
    tag(d, hub.U5, "HUB_5V", "left")
    tag(d, hub.UDM, "HUB_D-", "left")
    tag(d, hub.UDP, "HUB_D+", "left")
    ground(d, hub.UG, "left")
    tag(d, hub.ADM, "KB_D-")
    tag(d, hub.ADP, "KB_D+")
    ground(d, hub.AG)
    tag(d, hub.BDM, "MS_D-")
    tag(d, hub.BDP, "MS_D+")
    ground(d, hub.BG)
    d.add(elm.Label().at((HX - 2.5, -8.6)).label(
        "H2/H3 '5V' pins left unconnected: J3/J4 get 5 V from HUB_5V",
        fontsize=8, halign="left"))

    # ---------------------------------------------------------- outputs ----
    OX = 47
    title(d, (OX - 3, 2.2), "DEVICES (USB-A, front panel)")
    for i, (ref, dev, pre) in enumerate([("J3", "KEYBOARD", "KB"), ("J4", "MOUSE", "MS")]):
        y = -0.5 - i * 8
        j = elm.Ic(pins=usb_pins("left"), size=(2.2, 4.5), pinspacing=1.0, edgepadH=0.6) \
            .at((OX, y)).right().anchor("V").label(f"{ref}\nUSB-A\n{dev}", "right", fontsize=10)
        d.add(j)
        tag(d, j.V, "HUB_5V", "left")
        tag(d, j.DM, f"{pre}_D-", "left")
        tag(d, j.DP, f"{pre}_D+", "left")
        ground(d, j.G, "left")

    # ---------------------------------------------------------- LEDs -------
    LX, LY = 31, -19
    title(d, (LX - 1, LY + 1.8), "ACTIVE-PC LEDs (lit LED = PC in control)")
    t = elm.Tag(width=TAG_LEN).at((LX, LY)).left().label("HUB_5V", fontsize=9)
    d.add(t)
    r1 = elm.Resistor().at((LX, LY)).right().label("R1  1 kΩ", fontsize=9)
    d.add(r1)
    d.add(elm.Tag(width=TAG_LEN).at(r1.end).right().label("LED_COM", fontsize=9))
    for i, (n, col) in enumerate([("1", "green, PC 1"), ("2", "orange, PC 2")]):
        x = LX + 9 + i * 6
        tg = elm.Tag(width=TAG_LEN).at((x, LY - 0.5)).up().label(f"LED{n}_A", fontsize=9)
        d.add(tg)
        led = elm.LED().at((x, LY - 0.5)).down()
        d.add(led)
        d.add(elm.Ground().at(led.end))
        d.add(elm.Label().at((x + 1.2, LY - 2.0)).label(f"LED{n}  3 mm\n{col}", fontsize=9, halign="left"))

    d.add(elm.Label().at((0, -25.5)).label(
        "Custom KM switch  |  2 PCs, 1 keyboard + 1 mouse  |  all GND nets and USB shells "
        "connected together  |  keep each D+/D- pair short, parallel and equal length",
        fontsize=9, halign="left"))

    d.save(str(ROOT / "docs" / "images" / "schematic.svg"))
    d.save(str(ROOT / "docs" / "images" / "schematic.png"), dpi=150)
