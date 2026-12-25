# 17. Order, case, first power-on

## The files

From the PCB Editor, **File > Fabrication Outputs**:

1. **Gerbers**: `F.Cu`, `GND.Cu`, `PWR.Cu`, `B.Cu`, both masks, both silkscreens, `F.Paste`, `Edge.Cuts`.
2. **Generate Drill Files**, into the same folder. Zip it.
3. **Component Placement**: where the machine puts each part.

From the Schematic Editor: **Tools > Generate Bill of Materials**.

When you upload, check the **layer order**: top, GND, PWR, bottom. If the factory swaps the inner two, nothing on the screen will look wrong.

Let the factory solder this board. The sensors have no legs on the outside, so an iron cannot reach them.

In their preview, check the **rotation** of every chip, diode and LED. Pin 1 is a dot. Factories count angles differently from KiCad, so mistakes here are common.

## The case

You can design it with the mouse too:

1. In KiCad: **File > Export > STEP**. This is a 3D copy of your board.
2. Open it in [FreeCAD](https://www.freecad.org/), which is free, and draw a box around it.

The numbers Osprey uses:

| | |
|---|---|
| Space around the board | 0.6 mm |
| Walls | 1.8 mm |
| Room below | 4 mm |
| Room above (the plugs are 4.3 mm high) | 6 mm |

Leave openings for each plug, and a window for the antenna. Plastic is fine near an antenna, metal and carbon are not.

![case](../../docs/images/enclosure.png)

## First power-on

**No propellers. No battery yet.** The plan is to add one risk at a time.

| Step | Do | Expect | If not |
|---|---|---|---|
| 1 | Look with a magnifier | no solder bridges, all dots right | fix it before power |
| 2 | Meter: `VIN`, 5 V, 3.3 V to ground | no beep | a short: search near the chip of that wire |
| 3 | Bench supply on the battery pins: 8 V, **limit 0.2 A** | a small current, green light | switch off at once, feel what is warm |
| 4 | Measure 5 V and 3.3 V | within a few percent | check coil, FB, the 100n at BST |
| 5 | Supply off, USB in | the computer sees a new device | hold BOOT, press RST, look at R1 and R2 |
| 6 | Load a tiny program that blinks the blue light | it blinks | EN, IO0, solder on U4 |
| 7 | Read the ID of the motion sensor | the number in its datasheet | the four SPI wires, C15 to C17 |
| 8 | Read the pressure sensor at address 0x76 | about 1000 hPa, depending on height | R5, R6 |
| 9 | Turn the board by hand | the numbers follow | which way is "forward"? |
| 10 | Battery, then ESC, then motors, **propellers off** | | |

If step 3 fails, it is most likely one of the supplies. That is why they come first.

## After that

The hardware is done, but a drone still needs **firmware**: the program that reads, thinks and commands. This repository has none yet. [What it has to do](../extra-flight-controller.md).

## You did it

You went from "a drone needs balance" to a real design. Read the [cheat sheet](../16-cheat-sheet.md) once more. Then close everything and make a small board of your own: that is when it stays.

Back to [the map](README.md)
