# 5. Footprints: how big is each part?

A symbol is an idea. A **footprint** is the real copper shape that the part sits on. The same resistor symbol could be a big one with wire legs or a speck of dust, so you must tell KiCad which.

In the Schematic Editor, open **Tools > Assign Footprints**, or put the mouse over a part and press **F**.

| Part | Footprint |
|---|---|
| J1, J2 | `PinHeader_1x02_P2.54mm_Vertical` |
| C1, C2 | `C_0805_2012Metric_Pad1.18x1.45mm_HandSolder` |
| R1 | `R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` |
| D1 | `LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder` |
| U1 | `SOT-23-5` |
| SW1 | `SW_SPST_PTS645Sx43SMTR92` |

`HandSolder` versions have longer pads, so your soldering iron can reach.

## Size names

| Name | Real size | Who can solder it |
|---|---|---|
| 0805 | 2.0 x 1.25 mm | you, with a normal iron |
| 0603 | 1.6 x 0.8 mm | you, with practice |
| 0402 | 1.0 x 0.5 mm | a machine, or you with a microscope |

## The mistake that kills boards

A wrong footprint means the part does not fit, and no checker will save you. For every part that is not a plain resistor or capacitor:

1. Open its datasheet and find the drawing of the package.
2. Compare the **pin numbers** and the **distance between pins** with the footprint.
3. Check that the *exact* part number you will buy comes in that package.

Osprey had this bug. Its diodes were listed as `SS34`, which some makers sell only in a larger case than the one drawn on the board. The [datasheet review](../docs/design.md#datasheet-review-december-2026) caught it.

A nice trick: print the board at 100% on paper and put the real parts on it.

## Bring everything to the board

1. Open the PCB Editor (the green board icon in the top toolbar).
2. Press **F8** (**Tools > Update PCB from Schematic**), then **Update PCB**.
3. Click to drop the parts.

![imported](images/kicad_imported.png)

The thin lines are the **ratsnest**. Each says "these two pads must be joined". Your job is to replace each thin line with copper.

Whenever you change the schematic later, press **F8** again. Never fix a connection only on the board: the two would stop matching.

Next: [layers](06-layers.md)
