# 7. Rules, and why some wires are thick

## Thick or thin?

![thick and thin](images/thick_thin.png)

A copper wire is a pipe. Push too much current through a thin one and two things happen: it **gets hot**, and it **loses voltage** on the way.

- A **signal** only says "yes" or "no". It carries nearly no current, about a thousandth of an ampere. Thin is enough, and it saves space.
- A **power** wire feeds everything. Make it thick.

Look at the real wires on Osprey:

![real widths](images/real_widths.png)

You can see the thinking: battery, USB and 5 V are thick and all the messages are thin. Ground and 3.3 V are missing here because they have whole layers to themselves, which is the thickest wire there is.

## How thick exactly?

![track width](images/track_width.png)

This curve is the common IPC-2221 estimate for letting the copper get 10 °C warmer. You do not have to do the maths. KiCad has a calculator: in the main KiCad window, open **Calculator Tools > Track Width**, type the current, and read the width.

![calculator](images/kicad_track_width.png)

**Example:** 1 A needs 0.30 mm on an outside layer, but 0.78 mm inside, because an inner layer cannot cool itself so well.

| Current | Outside layer, at least | What I would draw |
|---|---|---|
| signals | the factory minimum | 0.16 to 0.25 mm |
| 0.5 A | 0.12 mm | 0.4 mm |
| 1 A | 0.30 mm | 0.5 to 0.8 mm |
| 2 A | 0.78 mm | 1.5 mm, or a filled area |
| 5 A and more | 2.8 mm | always a filled area |

**The thinking rule:** calculate the smallest, then use about twice that when there is room. Extra copper is free.

Two more things:

- **Long wires lose voltage.** On Osprey, the 5 V plug wires stay thick all the way.
- **Neck-down is fine.** A thick wire may get thin for the last millimetre to fit a small pin. That short piece is cooled by the copper around it.

Osprey's battery wire is only 0.4 mm because this board takes about 1 A at most: the big motor current flows through the separate speed controller and never comes here.

## Tell KiCad once: net classes

You should not pick the width for every wire. Open **File > Board Setup > Net Classes** and make groups:

![net classes](images/kicad_net_classes.png)

For the practice board:

| Class | Track | Clearance | Via / hole | Nets |
|---|---|---|---|---|
| Default | 0.25 mm | 0.2 mm | 0.6 / 0.3 mm | all signals |
| Power | 0.6 mm | 0.2 mm | 0.8 / 0.4 mm | `+5V`, `+3V3`, `GND` |

Click **+** to add a class, then add a line per net in the lower table. Now KiCad picks the right width by itself.

## The factory's limits

**Clearance** is the smallest gap between two different wires. Too small and the factory might leave copper between them.

Look up what your factory can make ([example: JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities)) and type it in **Board Setup > Constraints**:

![constraints](images/kicad_constraints.png)

**The thinking rule:** never design *at* the limit unless you must. If the factory can make 0.1 mm, use 0.2 mm. Fewer boards fail.

Next: [placement](08-placement.md)
