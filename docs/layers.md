# The four layers

The board looks like one green plate, but it is a sandwich: four thin sheets of copper with insulator between them.

![sandwich](images/layer_sandwich.png)

| Layer | Name in KiCad | What it is for |
|---|---|---|
| 1, top | `F.Cu` | The parts are soldered here, and most wires run here |
| 2 | `GND.Cu` | One solid sheet of ground (0 V) |
| 3 | `PWR.Cu` | One solid sheet of 3.3 V |
| 4, bottom | `B.Cu` | Wires that had no room on top |

## Why not just two?

- **Wires cannot cross on the same layer.** One of them must dive to another layer, like a road going under a bridge.
- **Every signal needs a way back.** Current goes out along the wire and returns through ground. With a full sheet of ground right below, the way back is short, so the board makes and picks up less interference. That matters next to a sensitive motion sensor.
- **Power is everywhere.** Any part that needs 3.3 V or ground just drops straight down to the sheet.

## How layers connect

A **via** is a tiny drilled hole with copper on its walls, like an elevator between floors. The small dots all over the pictures are vias. Where a via must not touch a sheet, there is a small ring of empty space around it.

## Each layer, flat

![layers](images/layers.png)

Colour is copper and pale is empty. On the top and bottom, the big coloured areas between wires are ground too.

## See it in KiCad

1. Open `hardware/osprey_fc.kicad_pro` and then the board.
2. In the **Appearance** panel on the right, click a layer name to bring it to the front.
3. Click the eye symbols to hide the others.
4. Press **Alt+3** for the 3D view.
