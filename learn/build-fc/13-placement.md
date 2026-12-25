# 13. Placement

The most important lesson of part 2. Take your time: a good evening, not ten minutes.

![order of placement](images/placement_order.png)

## The outline

1. Click the `Edge.Cuts` layer.
2. Draw a rectangle from X 77.5, Y 79.5 to X 122.5, Y 124.0 (press **E** on it to type exact numbers).
3. Right-click it, **Shape Modification > Fillet Lines**, radius 3 mm. Round corners do not catch on things.

These numbers put the middle of the four holes at exactly X 100, Y 100. Now every distance from the centre is easy to read.

## First: what cannot move

Press **E** on a part to type its place, then lock it (right-click, **Locking > Lock**).

<!-- places: H1 H2 H3 H4 J1 J2 J3 J4 J5 U4 -->
| Part | X | Y | Turn |
|---|---|---|---|
| H1 | 84.75 | 84.75 | 0 |
| H2 | 115.25 | 84.75 | 0 |
| H3 | 84.75 | 115.25 | 0 |
| H4 | 115.25 | 115.25 | 0 |
| J1 | 81.15 | 94.70 | 270 |
| J2 | 94.40 | 120.65 | 0 |
| J3 | 104.70 | 120.65 | 0 |
| J4 | 119.15 | 93.45 | 90 |
| J5 | 119.15 | 101.60 | 90 |
| U4 | 100.00 | 86.25 | 0 |
<!-- end -->

**Why there?**

- **Holes**: the drone decides.
- **USB left, motors and receiver at the bottom, GPS and buzzer right**: every plug at an edge, facing out. Imagine all cables plugged in at the same time. Do they hit each other? Can you still reach a screw?
- **Processor at the top**, with its antenna beyond the edge. So the other three edges are free for plugs.

![fixed parts](images/kicad_2_fixed_parts.png)

This is [`steps/2-fixed-parts`](steps/2-fixed-parts). Look at the thin lines: they already tell you where everything else wants to be.

## Then: the supplies

Build each one **beside** the board as a tight group, as in [lesson 5](05-supplies.md): chip, C2, C1, coil, output capacitors. Then move the whole group in.

- Left and right, far apart, so the coils stay away from the middle.
- The three big diodes go between the plug and the supplies, because that is the way power flows.

## Then: the sensors

In the calm middle, below the processor's SPI pins. Turn U5 until the lines to the processor do not cross.

## Last: the small ones

Each beside the pin it helps. Capacitors before resistors. Put them in straight rows: easier to solder, easier to check.

![placed](images/kicad_3_placed.png)

This is [`steps/3-placed`](steps/3-placed). Your version will look different. That is fine: there is no single right answer.

## Before you draw a single wire

- [ ] Follow the power with your finger: plug, D3, D1, supply, coil, capacitor. No jumping back and forth?
- [ ] Is each small capacitor within 3 mm of its pin?
- [ ] Is the motion sensor away from coils and screws?
- [ ] Is nothing in the antenna's area?
- [ ] Press **Alt+3**: does it look like something you could hold, plug and solder?
- [ ] Run DRC: no "courtyards overlap".

## When it will not fit

Everybody gets stuck here. In this order: turn the part, move the group, change processor pins, use a smaller part. Only then make the board bigger.

<details><summary>All 67 positions, if you want to copy them exactly</summary>

<!-- places: all -->
| Part | X | Y | Turn |
|---|---|---|---|
| C1 | 81.80 | 107.75 | 0 |
| C2 | 81.80 | 105.95 | 0 |
| C3 | 83.40 | 101.20 | 0 |
| C4 | 87.20 | 107.00 | 180 |
| C5 | 87.20 | 109.10 | 180 |
| C6 | 105.50 | 107.75 | 0 |
| C7 | 105.50 | 105.95 | 0 |
| C8 | 107.10 | 101.20 | 0 |
| C9 | 110.90 | 107.00 | 180 |
| C10 | 110.90 | 109.10 | 180 |
| C12 | 89.20 | 89.10 | 90 |
| C13 | 89.40 | 82.00 | 90 |
| C14 | 89.40 | 84.10 | 270 |
| C15 | 98.70 | 105.20 | 90 |
| C16 | 97.60 | 107.20 | 0 |
| C17 | 95.10 | 106.90 | 0 |
| C18 | 97.60 | 108.90 | 0 |
| C20 | 110.00 | 112.60 | 0 |
| C21 | 102.80 | 112.60 | 0 |
| D1 | 100.00 | 115.30 | 0 |
| D2 | 107.40 | 115.30 | 0 |
| D3 | 92.60 | 115.30 | 0 |
| D4 | 114.60 | 103.00 | 90 |
| D5 | 120.40 | 107.20 | 180 |
| D6 | 120.40 | 109.00 | 180 |
| D7 | 120.40 | 110.80 | 180 |
| H1 | 84.75 | 84.75 | 0 |
| H2 | 115.25 | 84.75 | 0 |
| H3 | 84.75 | 115.25 | 0 |
| H4 | 115.25 | 115.25 | 0 |
| J1 | 81.15 | 94.70 | 270 |
| J2 | 94.40 | 120.65 | 0 |
| J3 | 104.70 | 120.65 | 0 |
| J4 | 119.15 | 93.45 | 90 |
| J5 | 119.15 | 101.60 | 90 |
| L1 | 87.00 | 103.60 | 0 |
| L2 | 110.70 | 103.60 | 0 |
| Q1 | 112.00 | 98.05 | 0 |
| R1 | 88.80 | 98.30 | 0 |
| R2 | 88.80 | 99.50 | 0 |
| R3 | 89.40 | 86.20 | 90 |
| R4 | 115.00 | 97.80 | 90 |
| R5 | 94.80 | 109.20 | 0 |
| R6 | 92.40 | 109.20 | 0 |
| R7 | 105.20 | 112.60 | 0 |
| R8 | 107.60 | 112.60 | 0 |
| R9 | 91.10 | 112.60 | 0 |
| R10 | 93.40 | 112.60 | 0 |
| R11 | 95.70 | 112.60 | 0 |
| R12 | 98.00 | 112.60 | 0 |
| R13 | 100.40 | 112.60 | 0 |
| R14 | 115.00 | 106.50 | 0 |
| R15 | 115.00 | 107.70 | 0 |
| R16 | 117.60 | 107.20 | 180 |
| R17 | 117.60 | 109.00 | 180 |
| R18 | 117.60 | 110.80 | 180 |
| R19 | 87.00 | 98.21 | 270 |
| SW1 | 112.80 | 90.50 | 0 |
| SW2 | 112.80 | 94.10 | 0 |
| TP1 | 110.90 | 80.65 | 0 |
| TP2 | 113.10 | 80.65 | 0 |
| U1 | 88.35 | 94.70 | 90 |
| U2 | 81.80 | 103.60 | 0 |
| U3 | 105.50 | 103.60 | 0 |
| U4 | 100.00 | 86.25 | 0 |
| U5 | 96.00 | 104.40 | 0 |
| U6 | 100.60 | 108.90 | 0 |
<!-- end -->

</details>

Next: [14. Layers and power copper](14-layers-and-power.md)
