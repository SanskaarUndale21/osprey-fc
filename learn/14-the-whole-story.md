# 14. The whole story: how a real board was thought out

This is the thinking behind Osprey FC, from the first sentence to the final check. Watch how each answer creates the next question.

**"Keep a drone level."** So it needs to feel movement. *One motion sensor, one processor.*

**"The pilot must reach it, and I want WiFi."** *ESP32-S3: the radio is already inside.*

**"What feeds it?"** A drone battery gives 7 to 16.8 V. The chips want 3.3 V. Burning the difference would waste up to 80% as heat. *So a switching supply.* The receiver and GPS want 5 V. *So a second one.*

**"I also want to program it at my desk, without the battery."** *So USB, and two diodes so that battery and USB never fight.*

**"Motors make dirty power."** They kick voltage spikes back. *So a clamp diode right at the battery.*

**"What shape?"** Drones use holes 30.5 mm apart. *That is fixed. The board grows around it.*

**"How many layers?"** Radio, two switching supplies, a delicate sensor and 67 parts in a small square. *Four.*

**"Which layer does what?"** Parts on top want ground close by. *Ground is layer 2, untouched.* Almost everything needs 3.3 V. *That is layer 3.* What cannot cross on top goes to the bottom.

**"What goes where?"**

![board map](../docs/images/board_map.png)

1. Holes in the four corners. They cannot move.
2. The antenna needs free air. *The processor goes to the top edge and hangs over it.*
3. Plugs go to the edges: battery and motors at the bottom, USB left, GPS right.
4. Supplies near the sides, each with its coil and capacitors in one tight group.
5. The sensor near the middle, away from the coils.
6. Small parts beside the pin they help.

**"Which wires are special?"** The supply loops first, with filled copper. Battery and 5 V: 0.4 mm. Everything else is only messages: 0.16 mm.

**"The last two wires do not fit."** The answer was not to squeeze. Two diodes swapped places, and the way was free. *When routing is stuck, fix the placement.*

**"Is it finished?"** The rule checker said yes. The datasheets said no, four times. [Here is what they found.](../docs/design.md#datasheet-review-december-2026)

**"Is it perfect?"** No, and it helps to be honest about it:

- The USB wires should run side by side, but the autorouter separated them.
- It has never been built. Only a real board on a real table proves a design.

## The pattern

Read the bold lines again. Nearly every one is a **question**, not an answer. That is the whole skill:

> What does it need? What could go wrong? How does the current get back? What cannot move?

Next: [exercises](15-exercises.md)
