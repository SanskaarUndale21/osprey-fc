# 6. Layers: why one is ground, and which one is for signals

Osprey has four copper layers. This is what they really look like:

![four layers](../docs/images/layers.png)

## Why give a whole layer to ground?

**Reason 1: every signal needs a way back.** Lesson 2 said that current goes out *and* comes back. Fast signals are picky: they want to return **directly underneath their own wire**, because that is the easiest path for them.

![return path](images/return_path.png)

With a full sheet of ground below, the way back is always there. The current goes out and back in a very thin loop, and a thin loop makes almost no noise. If the ground has a gap, the current must walk around it. The loop becomes large, and a large loop **is an antenna**: it disturbs the radio and the sensors, and it picks up noise from outside.

**Reason 2: it is easy.** Any part that needs ground just drops down through a via. You do not have to draw dozens of ground wires.

**Reason 3: heat.** A big copper sheet spreads heat from hot chips.

## Why is ground layer 2, directly under the top?

Because the parts and the most sensitive wires are on layer 1, and ground should be as close to them as possible.

![choices](images/layer_choice.png)

- **Signal, Signal, GND, 3.3 V**: the top wires are two floors away from ground. Bigger loops.
- **Signal, GND, Signal, 3.3 V**: signals inside are hard to reach and repair, and they take the place of a full power sheet.
- **Signal, GND, 3.3 V, Signal**: *Osprey's choice.* Parts get ground just below, and power is everywhere.
- **Signal, GND, GND, Signal**: just as good, and many experts like it even more, because the bottom wires also sit right beside ground. You then draw 3.3 V as thick wires.

## Why is layer 3 power?

Nearly every chip needs 3.3 V. On its own sheet, each one simply drops down to it. The price is that wires on the bottom layer have power beside them instead of ground. That is fine for slow signals, so **put the fast, important wires on the top**, next to ground.

## So which wires go where?

| Layer | Put here | Do not |
|---|---|---|
| 1 Top | parts, short wires, fast wires, power supply wires | leave long detours |
| 2 GND | nothing but ground | **ever cut it with a wire** |
| 3 Power | one big 3.3 V area (others can share if needed) | run signals |
| 4 Bottom | slow wires that must cross the top ones | put fast wires here without a reason |

## With only 2 layers

Put parts and nearly all wires on the top. Keep the **bottom as one ground sheet** as complete as you can. If you must use the bottom to cross under something, make that piece short. The practice board does this perfectly: its bottom is ground only.

## In KiCad

Open **File > Board Setup > Physical Stackup** and choose the number of copper layers. This is Osprey:

![stackup](images/stackup.png)
![KiCad stackup](images/kicad_stackup.png)

You can rename the inner layers in **Board Editor Layers** (`GND.Cu`, `PWR.Cu`) and set their type to *power plane*, so you never route there by accident.

The distances in this window are KiCad's starting values. Real factories usually put layers 1 and 2 much closer together, which is even better for you. When spacing matters, copy the numbers from the factory's website.

Next: [rules and wire width](07-rules-and-width.md)
