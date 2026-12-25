# 14. Layers and power copper

From now on, copper. This picture is the whole plan for lessons 14 to 16:

![routing order](images/routing_order.png)

## Step 1: the two sheets inside

Press **Ctrl+Shift+Z** and draw a zone a little inside the edge (0.4 mm).

| Layer | Net | Clearance | Priority |
|---|---|---|---|
| `GND.Cu` | `GND` | 0.2 mm | 0 |
| `PWR.Cu` | `+3V3` | 0.2 mm | 0 |

Press **B** to fill.

**Why ground on 2 and 3.3 V on 3?** Ground should be closest to the parts and fast wires, which are on top. 3.3 V is what nearly every chip needs. 5 V goes to only three plugs, so it can be a wire. [The long answer](../06-layers.md).

## Step 2: drop every GND and 3.3 V pad to its sheet

For each such pad: **X**, a very short wire, **V**, done. The via touches the right sheet and passes through a hole in the other.

**Why first, when part 1 said ground last?** With 67 parts, space for vias disappears quickly. Here the *vias* come first. The ground *fill* on the outside still comes last.

- Put the via **beside** the pad, not in it, or it will drink the solder.
- One via for a small part, two for a big one such as the supply chips.
- Count: Osprey has 72 of these.

When this is done, a large share of the thin lines is gone. A good feeling.

## Step 3: the supplies

Where much current flows, do not draw a wire, draw an **area**. Three small zones on `F.Cu` for each supply:

| Zone | About how big | Priority | Joins |
|---|---|---|---|
| `VIN` | 2 x 5 mm | 3 | IN pin, both input capacitors |
| `SW5` / `SW3` | 3.5 x 3 mm | 4 | SW pin, coil |
| `+5V` / `+3V3` | 1.7 x 9 mm | 3 | coil, both output capacitors |

Set **Pad connections** to **Solid**: here you want full contact, not thin spokes.

**What is priority?** Where two zones overlap, the higher number wins and the other makes room. The big ground fill has 0, so it always gives way.

**Why is SW not bigger?** It jumps between 0 and 16.8 V a million times per second. More area is a louder antenna. Just big enough is right.

## Step 4: the main power wires

`VBAT`, `VIN`, `VBUS`, `+5V`. Press **X**: KiCad takes 0.4 mm by itself, thanks to your net class.

1. Plug to D3 to D1: short, on top.
2. `VIN` from the diodes to both supplies.
3. `+5V` from the left supply to the receiver, GPS and buzzer. It is the longest one, 78 mm. It runs around the outside, so it does not cut the board in two.
4. `VBUS` from USB to D2 crosses the board on the bottom.

**Two vias side by side are better for power** than one. Osprey uses single ones on `VIN`, `VBUS` and `+5V`. One via carries about an ampere, so it is enough, but in your version give them two.

![power routed](images/kicad_4_power_routed.png)

This is [`steps/4-power-routed`](steps/4-power-routed). Of 166 connections, 58 are left.

Next: [15. Signals](15-signals.md)
