# Part 2: build the whole flight controller

In [part 1](../README.md) you learned the tools on a tiny board. Here you design the **real thing**: the Osprey FC, all 67 parts, from an empty project to a board you can order. Still only with the mouse.

![board](../../docs/images/board_angle.png)

## The map

![blocks](../../docs/images/blocks.png)

A big board is just small circuits side by side. So you build one block at a time.

| Step | You make | You learn |
|---|---|---|
| [1. Plan](01-plan.md) | a list on paper | how to turn "a drone brain" into parts |
| [2. Project](02-project.md) | an empty 4-layer project with rules | which settings, and why |
| [3. USB](03-usb.md) | plug, protection | CC resistors, spark protection |
| [4. Power input](04-power-input.md) | battery or USB | diodes, spikes, measuring a battery |
| [5. The two supplies](05-supplies.md) | 5 V and 3.3 V | how a switching supply works |
| [6. Processor](06-processor.md) | the brain | reset, boot, choosing pins |
| [7. Motion sensor](07-motion-sensor.md) | sense of balance | SPI |
| [8. Height sensor](08-height-sensor.md) | sense of height | I2C and pull-ups |
| [9. Motors](09-motors.md) | plug to the speed controller | signals on a cable, filters |
| [10. Receiver and GPS](10-receiver-gps.md) | two plugs | serial, RX and TX |
| [11. Buzzer and lights](11-buzzer-lights.md) | beeps and LEDs | a transistor as a switch |
| [12. Finish the schematic](12-finish-schematic.md) | 0 errors, parts on the board | flags, checking |
| [13. Placement](13-placement.md) | every part in its place | what goes first |
| [14. Layers and power copper](14-layers-and-power.md) | ground, 3.3 V, supplies | planes, fills, thick wires |
| [15. Signals](15-signals.md) | all other wires | which wire first |
| [16. Finish and check](16-finish-and-check.md) | ground fill, labels, 0 errors | what the checker cannot see |
| [17. Order, case, first power-on](17-order-and-first-power.md) | files, box, test plan | how not to burn it |

## Stuck? Compare

Each folder holds the board frozen at one moment. Open the `.kicad_pro` file in it.

| Folder | The board after |
|---|---|
| [`steps/1-imported`](steps/1-imported) | lesson 12 |
| [`steps/2-fixed-parts`](steps/2-fixed-parts) | the first half of lesson 13 |
| [`steps/3-placed`](steps/3-placed) | lesson 13 |
| [`steps/4-power-routed`](steps/4-power-routed) | lesson 14 |
| [`steps/5-signals-routed`](steps/5-signals-routed) | lesson 15 |
| [`hardware`](../../hardware) | lesson 16, the finished board |

You can also **start in the middle**. Want to practise only placement? Open step 1 and begin at lesson 13.

## How each block lesson works

1. **The job**: what this block must do
2. **How it works**: in plain words
3. **The thinking**: why this part and this value
4. **Draw it**: parts to add, wires to make
5. **On the board**: where it sits and why

> This board has not been built yet. It passes every check on the computer, but only a real one proves a design.

Start: [1. Plan](01-plan.md)
