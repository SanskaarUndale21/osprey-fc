# Before you build one

This board has never been manufactured. Treat it as a prototype.

## Check first

1. Read the [datasheet review](design.md#datasheet-review-december-2026). If you replace a part, repeat that check for it.
2. Confirm that the parts are in stock. `fab/parts.csv` lists them. Capacitors and resistors are given by value and size only.
3. Upload `fab/gerbers.zip` to the manufacturer's viewer and look at every layer. Layer order: top, GND, PWR, bottom.
4. Compare the pin order of your speed controller, receiver and GPS cables with the names printed on the back of the board. A swapped battery and ground wire destroys it.
5. Check part rotations in the assembly preview. Manufacturers use different conventions from KiCad.

The board uses 0.15 mm spacing, 0.16 mm tracks and 0.25 mm holes.

## First power-on

1. Without the battery, check with a meter that `VIN`, `5V` and `3.3V` are not shorted to ground.
2. Use a bench supply on the battery pins at 8 V, limited to 0.2 A.
3. Measure 5 V and 3.3 V before connecting anything else.
4. Then connect USB. The processor should appear as a USB device. If not, hold BOOT, press RST, and try again.

## Safety

**Keep propellers off** during all bench work. Lithium batteries can deliver enough current to start a fire if shorted.
