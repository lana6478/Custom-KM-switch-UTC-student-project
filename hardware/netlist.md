# Connection list (netlist)

Use this list to check your Circuit Wizard drawing. Every row is one **net**:
all the pins in that row must be joined, and nothing else may touch it.
The net names match the tags on the [schematic](../docs/images/schematic.png).

USB pin numbers (the same for type-A and type-B):
**1 = VBUS (+5 V), 2 = D−, 3 = D+, 4 = GND**, plus the metal shell tabs.

| Net | Connects | What it carries |
|---|---|---|
| `PC1_5V` | J1-1, SW1 pole A throw "PC1" | 5 V from PC 1 |
| `PC1_D-` | J1-2, SW1 pole B throw "PC1" | data − from PC 1 |
| `PC1_D+` | J1-3, SW1 pole C throw "PC1" | data + from PC 1 |
| `PC2_5V` | J2-1, SW1 pole A throw "PC2" | 5 V from PC 2 |
| `PC2_D-` | J2-2, SW1 pole B throw "PC2" | data − from PC 2 |
| `PC2_D+` | J2-3, SW1 pole C throw "PC2" | data + from PC 2 |
| `SW_5V` | SW1 pole A common, F1 pin 1 | 5 V from whichever PC is selected |
| `HUB_5V` | F1 pin 2, C1 +, C2, H1-1 (hub 5V in), J3-1, J4-1, R1 pin 1 | fused 5 V for hub, keyboard, mouse and LEDs |
| `HUB_D-` | SW1 pole B common, H1-2 (hub upstream D−) | |
| `HUB_D+` | SW1 pole C common, H1-3 (hub upstream D+) | |
| `KB_D-` | H2-2 (hub port 1 D−), J3-2 | keyboard data − |
| `KB_D+` | H2-3 (hub port 1 D+), J3-3 | keyboard data + |
| `MS_D-` | H3-2 (hub port 2 D−), J4-2 | mouse data − |
| `MS_D+` | H3-3 (hub port 2 D+), J4-3 | mouse data + |
| `LED_COM` | R1 pin 2, SW1 pole D common | |
| `LED1_A` | SW1 pole D throw "PC1", LED1 anode (long leg) | |
| `LED2_A` | SW1 pole D throw "PC2", LED2 anode (long leg) | |
| `GND` | J1-4 + shell, J2-4 + shell, J3-4 + shell, J4-4 + shell, H1-4, H2-4, H3-4, C1 −, C2, LED1 cathode, LED2 cathode | 0 V, shared by both PCs |

**Not connected:** H2-1 and H3-1 (the hub module's downstream 5 V pins). The
keyboard and mouse get their 5 V straight from `HUB_5V` instead.

## SW1 pad grid on the PCB

The 12 pads are laid out like the lugs on the back of the switch:

```
            A (5V)    B (D-)    C (D+)    D (LED)
  PC1 row   PC1_5V    PC1_D-    PC1_D+    LED1_A
  COM row   SW_5V     HUB_D-    HUB_D+    LED_COM
  PC2 row   PC2_5V    PC2_D-    PC2_D+    LED2_A
```

Wire each pad to the lug in the same place on the switch.
