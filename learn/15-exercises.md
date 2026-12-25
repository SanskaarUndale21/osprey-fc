# 15. Exercises

Try first, then open the answer.

**1.** A wire feeds a motor driver with 2 A on the top layer. A second wire tells it "on" or "off". How wide is each?

<details><summary>Answer</summary>
The power wire needs at least 0.78 mm (lesson 7), so draw 1.5 mm or a filled area. The on/off wire is a signal: 0.2 or 0.25 mm.
</details>

**2.** On a 2-layer board, a friend routes 12 long wires on the bottom, all through the ground sheet. The board works, but the radio is bad. Why?

<details><summary>Answer</summary>
The wires cut the ground into strips. Return currents take long detours, and the big loops act like antennas. Move the wires to the top and leave only short crossings on the bottom.
</details>

**3.** Where does a 100 nF capacitor for a chip belong: beside the power plug, or beside the chip?

<details><summary>Answer</summary>
Beside the chip's power pin, under 3 mm away. It is a glass of water for that chip only.
</details>

**4.** Why is ground on layer 2 and not on layer 3?

<details><summary>Answer</summary>
The parts and the fast wires are on layer 1. Layer 2 is the closest to them, so the loops are smallest.
</details>

**5.** The regulator on the practice board gives 0.6 A at most. Why does this course tell you to plan for 0.2 A?

<details><summary>Answer</summary>
Heat. It burns 1.7 V. At 0.6 A that is about 1 W in a part the size of a rice grain, which would heat it by almost 190 °C without extra cooling. At 0.2 A it is 0.34 W and about 60 °C.
</details>

**6. In KiCad.** Open `practice/2-placed` and route it yourself. Do not look at `3-routed` until **Unrouted** shows only ground connections.

**7. In KiCad.** Open `practice/4-finished`. Delete the ground zone on the bottom only, press **B** and run DRC. What changes, and does the board still work?

<details><summary>Answer</summary>
DRC gives 11 warnings: every via now leads to a layer with no copper. But nothing is unconnected, because the top zone and the wires do the job. But signals now have no solid ground sheet below them. For a button and a light nobody would notice. For a fast chip you would.
</details>

**8. Make it yours.** Add a second LED with its own resistor that is always on, as a power light. Start in the schematic, press **F8**, place, route, press **B**, run DRC.

**9. Think.** Design on paper a board that waters a plant: a soil sensor, a small pump (0.5 A) and a battery. Answer the six questions of lesson 3.

<details><summary>One possible answer</summary>
Blocks: battery, supply, small processor, sensor plug, pump switch (a transistor, plus a diode against the pump's kick), pump plug. The pump wire: 0.5 A needs 0.12 mm at least, so draw 0.5 mm or more. Two layers are enough if there is no radio. Place the pump switch near the battery and the pump plug, far from the sensor wire.
</details>

Next: [cheat sheet and A to Z](16-cheat-sheet.md)
