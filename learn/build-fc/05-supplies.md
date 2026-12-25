# 5. The two supplies

![5 V](../../docs/images/sch_5_v_supply.png)
![3.3 V](../../docs/images/sch_3_3_v_supply.png)

## The job

Turn 7 to 16.8 V into exactly 5 V (receiver, GPS, buzzer) and 3.3 V (processor, sensors).

## Why not the simple regulator from part 1?

That one burns the extra voltage as heat. From 16.8 V to 3.3 V at 0.5 A it would burn 13.5 x 0.5 = **6.75 W**. That is a small soldering iron on your drone. A switching supply wastes a small part of that.

## How it works

Imagine filling a bucket while opening and closing a tap very fast. The bucket's level stays steady at a height set by *how long* the tap is open.

- **The chip** (U2, U3) is the tap. It switches 1.1 million times per second.
- **The coil** (L1, L2) keeps the water moving while the tap is closed.
- **The output capacitors** are the bucket.
- For 5 V from 16.8 V the tap is open 5 / 16.8 = 30% of the time.

## The thinking

- **Input capacitors, 10u and 100n.** The chip gulps current from its input in sharp bites. These two must be right there. The big one holds a lot, the small one is quick. *50 V types*, because spikes reach 29 V.
- **The coil, 4.7 uH.** Bigger means smoother but physically larger. The current goes up and down by:

  `(16.8 - 5) x 0.30 / (1.1 MHz x 4.7 uH) = 0.68 A`

  So at 1 A it peaks at 1 + 0.34 = 1.34 A. The coil must stand that: it is good to 2 A. That is why this board promises about 1 A and not the chip's 2 A.
- **The 100n between BST and SW** (C3, C8). The chip's upper switch needs a voltage *higher* than the input to open. This capacitor hops up with SW and gives it.
- **Output capacitors, 2 x 22u.** Straight from the datasheet.
- **EN joined to VIN**: always on.
- **FB joined to the output**: the chip watches its own result and corrects.

## Draw it

Both supplies are the same circuit. Draw the first, then select it all, copy and paste (**Ctrl+C**, **Ctrl+V**), and change the chip and the names. This is what professionals do too: **a solved block gets reused.**

The 5 V supply:

<!-- parts: U2 C1 C2 C3 L1 C4 C5 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| U2 | `AP63205WU` | AP63205WU | `TSOT-23-6` |
| C1 | `C` | 10u 50V | `C_1206_3216Metric` |
| C2 | `C` | 100n 50V | `C_0402_1005Metric` |
| C3 | `C` | 100n 50V | `C_0402_1005Metric` |
| L1 | `L` | 4.7u 2A | `L_Bourns-SRN4018` |
| C4 | `C` | 22u 10V | `C_0805_2012Metric` |
| C5 | `C` | 22u 10V | `C_0805_2012Metric` |
<!-- end -->

<!-- wires: U2 C1 C2 C3 L1 C4 C5 -->
| Part | Pin | Goes to |
|---|---|---|
| U2 | 1 (FB) | `+5V` |
| U2 | 2, 3 (EN, IN) | `VIN` |
| U2 | 4 (GND) | `GND` |
| U2 | 5 (SW) | `SW5` |
| U2 | 6 (BST) | `BST5` |
| C1 | 1 | `VIN` |
| C1 | 2 | `GND` |
| C2 | 1 | `VIN` |
| C2 | 2 | `GND` |
| C3 | 1 | `BST5` |
| C3 | 2 | `SW5` |
| L1 | 1 (1) | `SW5` |
| L1 | 2 (2) | `+5V` |
| C4 | 1 | `+5V` |
| C4 | 2 | `GND` |
| C5 | 1 | `+5V` |
| C5 | 2 | `GND` |
<!-- end -->

The 3.3 V supply:

<!-- parts: U3 C6 C7 C8 L2 C9 C10 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| U3 | `AP63203WU` | AP63203WU | `TSOT-23-6` |
| C6 | `C` | 10u 50V | `C_1206_3216Metric` |
| C7 | `C` | 100n 50V | `C_0402_1005Metric` |
| C8 | `C` | 100n 50V | `C_0402_1005Metric` |
| L2 | `L` | 4.7u 2A | `L_Bourns-SRN4018` |
| C9 | `C` | 22u 10V | `C_0805_2012Metric` |
| C10 | `C` | 22u 10V | `C_0805_2012Metric` |
<!-- end -->

<!-- wires: U3 C6 C7 C8 L2 C9 C10 -->
| Part | Pin | Goes to |
|---|---|---|
| U3 | 1 (FB) | `+3V3` |
| U3 | 2, 3 (EN, IN) | `VIN` |
| U3 | 4 (GND) | `GND` |
| U3 | 5 (SW) | `SW3` |
| U3 | 6 (BST) | `BST3` |
| C6 | 1 | `VIN` |
| C6 | 2 | `GND` |
| C7 | 1 | `VIN` |
| C7 | 2 | `GND` |
| C8 | 1 | `BST3` |
| C8 | 2 | `SW3` |
| L2 | 1 (1) | `SW3` |
| L2 | 2 (2) | `+3V3` |
| C9 | 1 | `+3V3` |
| C9 | 2 | `GND` |
| C10 | 1 | `+3V3` |
| C10 | 2 | `GND` |
<!-- end -->

The voltage rating is part of the value ("10u 50V"). Write it down, or somebody will buy a 6.3 V one.

## On the board

![5 V supply on the board](images/block_supply_5v.png)

This block has the strictest placement of all:

1. **C2 first**, touching distance from the IN and GND pins. Then C1 behind it. This loop switches on and off a million times per second, so every millimetre is an antenna.
2. **L1 right beside SW.** The SW copper is noisy: short and wide enough, not bigger.
3. **C4 and C5 at the coil's exit.**
4. **The FB wire** starts at the output *after* the coil, and goes around the outside, away from SW.

The pale areas are filled copper: more current, less heat. Lesson 14 shows how to draw them.

![3.3 V supply on the board](images/block_supply_3v3.png)

The second one is a copy of the first. Its FB pin has a shortcut: it drops through a via into the 3.3 V sheet on layer 3.

Next: [6. Processor](06-processor.md)
