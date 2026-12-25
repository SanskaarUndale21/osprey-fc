# 16. Finish and check

## Fill the outside with ground

One more zone, on `F.Cu` **and** `B.Cu`, net `GND`, clearance 0.2 mm, priority 0. Press **B**.

Two exceptions to the thin spokes (thermal relief): the metal tabs of the **USB plug** get a *solid* connection, because people pull on it. Open the pad's properties and set its pad connection there. R19 has one too, because of a lack of space.

## Sew it together

**Ctrl+Shift+V**: a ground via about every 2.5 mm, wherever there is room. Osprey has about 120 of them. They join the ground on top, inside and at the bottom into one block of metal, and they carry heat away.

## Text that helps

On `F.Silkscreen`: `RST`, `BOOT`, part names, the dot at pin 1.

On `B.Silkscreen`: **the name of every plug pin, right behind that pin**: `BAT GND CUR TLM M1 M2 M3 M4`. When you hold a cable in one hand and a hot iron in the other, you will not open the schematic.

![back](../../docs/images/board_bottom.png)

Also a name and a **revision**: "rev A". There will be a rev B.

## The checker

**Inspect > Design Rules Checker**. Tick the test for schematic parity.

| Message | What to do |
|---|---|
| Missing connection | a wire is not finished, or stops just beside a pad |
| Clearance violation | too close: drag it with **D** |
| Copper too close to the edge | pull the zone or wire inside |
| Silkscreen over copper or cut off by the edge | move the text; harmless but ugly |
| Courtyards overlap | parts would touch: move one |

Goal: **0 errors, 0 unconnected, 0 parity.** That is how Osprey looks.

![finished](images/kicad_6_finished.png)

## What the checker cannot see

This is the list behind Osprey's own tests. Do it by eye:

- [ ] Each processor pin has the signal the firmware expects
- [ ] The forbidden pins (IO3, IO35 to IO37, IO45, IO46) are free
- [ ] No wire on the two inner layers
- [ ] No copper near the antenna
- [ ] Each supply and sensor capacitor is within 3 mm of its pin
- [ ] 16.8 V arrives as less than 3 V at the processor
- [ ] D3 stays shut at 16.8 V and opens before 32 V
- [ ] The coil's peak current is below its limit
- [ ] Every printed name is behind the right pin
- [ ] All 67 parts can be bought, in exactly this package

Then compare with [the four mistakes that were found on this board](../../docs/design.md#datasheet-review-december-2026).

Next: [17. Order, case, first power-on](17-order-and-first-power.md)
