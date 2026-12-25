# 10. Ground pours and vias

Now fill the empty space with ground.

## Draw the zone

1. Press **Ctrl+Shift+Z** and click just inside a corner of the board. This window opens:

![zone](images/kicad_zone.png)

2. Tick **both** `F.Cu` and `B.Cu` on the left.
3. Choose **GND** in the middle. If you leave `<no net>`, the copper is joined to nothing and helps nobody.
4. Press OK and click the other corners. Double-click to finish.
5. Press **B** to fill. After you move or draw anything, press **B** again.

![finished](images/kicad_finished.png)

KiCad leaves a gap around every wire that is not ground.

## Thermal relief: why ground pads look like a wheel

![thermal relief](images/thermal_relief.png)

A pad joined fully to a big copper sheet is hard to solder: the sheet sucks away all the heat of your iron. Four thin bridges carry the current but keep the heat in. KiCad does this by default.

Use a **solid** joint only where you need strength or cooling: a hot chip's belly, or the metal shell of a USB plug. You can set it per pad, in the pad's properties.

## Vias

- **A via per ground pad.** On the practice board, both capacitors, the regulator and the LED have their own via, close to the pad. A short road to ground is a good road.
- **Do not put a normal via inside a solder pad.** Solder can flow down the hole and leave the part dry. Put it just beside the pad.
- **Power needs several.** A normal small via is fine for about 1 A. Use two or more side by side for main power. KiCad's calculator also has a **Via Size** page.
- **Changing layers?** When a fast wire dives to the other side, put a ground via next to it, so that the way back can dive too.

## Stitching

The extra dots spread over the board are **stitching vias**. They sew the top and bottom ground together so that both act as one. Place them with **Ctrl+Shift+V**. Every 5 to 10 mm is a good habit, and more along the edges.

## Look for islands and necks

Hide the top layer and look only at ground:

- Is it one big piece?
- Did a row of vias cut a long slot into it? Move some apart so copper flows between them.
- Is there a corner connected by only a thin neck? Add a via there.

Next: [special wires](11-special-wires.md)
