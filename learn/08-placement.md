# 8. Placement: the step that decides everything

![mess and flow](images/placement.png)

Same parts, same connections. On the left, wires cross and power walks across the whole board. On the right, the board reads like a sentence. **Placement is 80% of a good layout.**

## Draw the edge first

1. In the **Layers** list on the right, click `Edge.Cuts`.
2. Choose **Draw Rectangles** in the right toolbar and draw 40 x 22 mm.

That line is where the factory will cut.

## The order to place things

1. **What cannot move.** Screw holes, plugs at the edges, buttons where a finger goes, the antenna at an edge.
2. **The biggest chip**, roughly in the middle. Turn it so that its pins face the things they connect to.
3. **The power supply**, as one tight group, near where power enters.
4. **The small helper parts**, next to the pin they help. Capacitors first.
5. **Everything else.**

Move a part with **M**, turn it with **R**. Watch the thin lines while you turn it: **when they stop crossing, you found the right angle.**

## Capacitors go right beside the pin

![decoupling](images/decoupling.png)

A chip drinks in quick gulps, millions of times per second. The capacitor is its glass of water. If the glass is across the room, it does not help. Aim for under 3 mm.

The thinking is always the same as in lesson 6: **keep the loop small**. Out of the capacitor, into the power pin, out of the ground pin, back into the capacitor.

## Keep enemies apart

| Noisy | Sensitive |
|---|---|
| coils and switching supplies | motion sensors, antennas |
| motor and buzzer wires | microphone and measuring wires |
| anything hot | sensors that react to heat |

On Osprey, the motion sensor sits near the middle, away from both coils and close to the drone's turning point.

## The practice board

![placed](images/kicad_placed.png)

Read it from left to right: 5 V comes in, passes its capacitor, goes through the regulator, passes the output capacitor, and leaves at the right. The button and light are below, out of the way. Nearly no lines cross.

## Before you route, stop

Ask three questions:

- Can I follow the power with my finger without lifting it?
- Is every capacitor beside its pin?
- Can my fingers reach the plugs, the buttons and the soldering points?

If not, move things now. Moving a part is free today and expensive after routing.

Next: [routing](09-routing.md)
