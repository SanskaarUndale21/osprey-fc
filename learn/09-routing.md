# 9. Routing: drawing the wires

First, get to know the window:

![window](images/kicad_window.png)

1. The board
2. Select tool (press **Esc** to come back to it)
3. Route a track (**X**)
4. Draw a filled zone (**Ctrl+Shift+Z**)
5. The layers: click a name to work on that layer, click the eye to hide it
6. Tools such as Update PCB and the rule checker
7. Counts. **Unrouted** must reach 0

## How to draw one wire

1. Move the mouse over a pad and press **X**.
2. Move. KiCad shows the way and avoids other copper by itself.
3. Click to fix a corner. Click the target pad to finish.

![routing](images/kicad_routing.png)

See the bottom line: `Track Width: 0.6000 mm (from netclass 'Power')`. That is your work from lesson 7. KiCad knows this is a power wire.

**To change layers**, press **V** while drawing. KiCad drops a via and continues on the other side.

| Key | While routing |
|---|---|
| **/** | bend the other way |
| **V** | via, go to the other layer |
| **W** / **Shift+W** | next or previous width |
| **Esc** | give up this wire |
| **D** | (on a finished wire) drag it, keeping its 45° corners |
| **U** | (on a finished wire) select the whole connection, then **Delete** removes it |

## Which wire first?

Not left to right. **The hardest and most important first**, while there is still space:

1. **The power supply's small loops** (input capacitor, chip, coil)
2. **Capacitors to their pins**
3. **Fast or delicate wires**: USB, the clock wire of a fast sensor, antennas
4. **Main power wires**, thick
5. **Slow signals**: buttons, lights, serial
6. **Ground** last, because the filled zone will do most of it

## How to think while drawing

- **Short and direct.** A wire picks up less noise and loses less voltage when it is short.
- **Few vias on fast wires.** Slow wires may use as many as they need.
- **One direction per layer.** If wires on the top run mostly left to right, let those on the bottom run mostly up and down. Then they cross without blocking each other.
- **Stay above solid ground.** Never let a fast wire cross a gap in the ground below it.
- **Leave space.** Do not squeeze two wires together when there is room.

## Corners

![corners](images/corners.png)

Use 45° corners. A 90° corner will not break an ordinary board, that is an old story, but 45° is shorter and is what everyone expects. Avoid sharp angles, where etching liquid can collect.

## The practice board, routed

![routed](images/kicad_routed.png)

- The 5 V wire goes straight from the plug, *through the capacitor's pad*, to the chip. Power should reach the tank first and then the chip.
- EN (pin 3) only needs a thin wire. It is a signal: "stay on".
- The button's pads with the same number are joined, because this board needs that wire even if the button joins them inside.

## What about the autorouter?

An **autorouter** draws the wires for you. Osprey's signal wires were made by one, [Freerouting](https://github.com/freerouting/freerouting). It is quick, but it only knows "join A to B". It does not know *why*. Look at what it did with USB:

![usb pair](images/usb_pair.png)

These two wires should run side by side, like twins holding hands. The autorouter sent one of them for a walk around the plug, so it became twice as long. At this USB speed (12 Mbit/s) that still works, but a person would have done better.

**Good practice:** draw power, USB, clocks and capacitors yourself. Let a tool help only with the boring rest, then read its work.

Next: [ground pours and vias](10-ground-and-vias.md)
