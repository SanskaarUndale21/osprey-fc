# 2. Set up the project

Ten minutes of settings now, and KiCad helps you for the rest of the work.

## Create it

**File > New Project**, name it `my_fc`. Open the schematic. In **File > Page Settings** choose size **A3**, because 67 parts need space.

Draw one empty box for each block (rectangle tool, right toolbar) and write its name in it. This is the plan you will fill:

![schematic](../../docs/images/schematic.png)

## Set the rules of the board

Open the PCB Editor, then **File > Board Setup**.

**Physical Stackup:** 4 copper layers, 1.6 mm thick.

**Board Editor Layers:** rename the two inner ones and set their type to *power plane*:

| Layer | Name | Job |
|---|---|---|
| 1 | `F.Cu` | parts, signals |
| 2 | `GND.Cu` | only ground |
| 3 | `PWR.Cu` | only 3.3 V |
| 4 | `B.Cu` | signals |

**Constraints:** what the factory can make.

| Setting | Value |
|---|---|
| Minimum clearance | 0.127 mm |
| Minimum track width | 0.127 mm |
| Minimum via diameter | 0.45 mm |
| Minimum hole | 0.2 mm |
| Copper to edge | 0.25 mm |

**Net Classes:**

| Class | Clearance | Track | Via / hole | For |
|---|---|---|---|---|
| Default | 0.15 mm | 0.16 mm | 0.5 / 0.25 mm | signals |
| Power | 0.15 mm | 0.4 mm | 0.6 / 0.3 mm | patterns: `/VBAT`, `/VIN`, `/VBUS`, `+5V`, `/SW5`, `/SW3` |

## Why these numbers?

- **0.16 mm signals.** The legs of the USB plug and the sensor are only 0.5 mm apart. A 0.25 mm wire would not fit between them. A signal needs almost no current, so thin is fine.
- **0.4 mm power.** Good for 1.2 A. We planned for less than 1 A.
- **Our rules (0.15) are a bit wider than the factory's limit (0.127).** Never live on the edge.
- **Why the slash in `/VBAT`?** KiCad puts `/` before names that you create with a label. `+5V` comes from a power symbol, so it has no slash. If you forget the slash, the rule matches nothing and your power wires silently become thin.

Next: [3. USB](03-usb.md)
