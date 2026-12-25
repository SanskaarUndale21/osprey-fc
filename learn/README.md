# Learn PCB design in KiCad, from zero

This course teaches you to design a circuit board **by hand, with the mouse, in KiCad**. No programming. It explains not only *what to click* but *why*: why one layer is all ground, why this wire is thick and that one is thin, and how a designer thinks from the first idea to the finished order.

You will design this board yourself:

![practice board](images/practice_3d.png)

It takes 5 V in, gives 3.3 V out, and has a button that lights an LED. It has only eight parts, but it uses every step that a big board uses. The big example is the [Osprey FC](../README.md) drone board in this repository.

## Two parts

| | You build | You learn |
|---|---|---|
| **Part 1**, this page | a small practice board, 8 parts | how to use KiCad and how designers think |
| **[Part 2: the whole flight controller](build-fc/README.md)** | the real Osprey FC, 67 parts, block by block | USB, battery, supplies, processor, sensors, motors, GPS, placement, 4 layers, routing, checking, ordering, first power-on |

## The path of part 1

![steps](images/steps.png)

| Lesson | Question it answers |
|---|---|
| [1. What is a PCB?](01-what-is-a-pcb.md) | What am I making? |
| [2. The electricity you need](02-electricity.md) | What do volts, amps and ground mean? |
| [3. Think first](03-think-first.md) | What do I decide before opening KiCad? |
| [4. Draw the schematic](04-schematic.md) | What joins what? |
| [5. Footprints](05-footprints.md) | How big is each part? |
| [6. Layers](06-layers.md) | Why is one layer ground? Which layer is for signals? |
| [7. Rules and wire width](07-rules-and-width.md) | Why is this wire thick and that one thin? |
| [8. Placement](08-placement.md) | Where does each part go? |
| [9. Routing](09-routing.md) | How do I draw the wires, and in which order? |
| [10. Ground pours and vias](10-ground-and-vias.md) | How do I fill the board with ground? |
| [11. Special wires](11-special-wires.md) | What about USB, antennas and power supplies? |
| [12. Checking](12-checking.md) | How do I find my mistakes? |
| [13. Ordering](13-ordering.md) | How do I turn it into a real board? |
| [14. The whole story](14-the-whole-story.md) | How did the thinking go for a real drone board? |
| [15. Exercises](15-exercises.md) | Did I understand it? (With answers) |
| [16. Cheat sheet and A to Z](16-cheat-sheet.md) | What was that shortcut or word again? |
| [17. Courses and videos](17-courses.md) | Where do I go next? |

**Then go on to [part 2: build the whole flight controller](build-fc/README.md).**

Extra: [what a flight controller does](extra-flight-controller.md).

## How to use it

1. Install [KiCad 9](https://www.kicad.org/download/). It is free.
2. Read lessons 1 to 3 without the computer.
3. From lesson 4, build the practice board yourself while you read.
4. If you get stuck, open the finished stage in [`practice/`](practice) and compare:

| Folder | Shows the board after |
|---|---|
| `practice/1-imported` | parts brought in from the schematic |
| `practice/2-placed` | placement |
| `practice/3-routed` | wires drawn |
| `practice/4-finished` | ground filled, all checks passing |

Open the `.kicad_pro` file in each folder.
