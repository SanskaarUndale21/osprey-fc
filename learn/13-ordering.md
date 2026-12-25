# 13. Ordering: from file to real board

## Make the files

A factory wants **Gerber files**: one picture for each layer, plus a **drill file** with every hole.

1. **File > Fabrication Outputs > Gerbers**.
2. Tick all copper layers, both masks, both silkscreens, the paste layers and `Edge.Cuts`.
3. Press **Plot**.
4. In the same window, press **Generate Drill Files...** and generate them into the same folder.
5. Put everything in one zip.

If the factory also solders the parts, it needs two more: the **parts list** (BOM, from the Schematic Editor) and the **placement file** (**File > Fabrication Outputs > Component Placement**).

## Look at them again

Upload the zip to the factory's viewer and look at every layer. Is the outline there? Are the holes there? Is the order of the inner layers right?

## What to choose

| Option | Normal choice |
|---|---|
| Thickness | 1.6 mm |
| Copper | 1 oz (35 µm) outside |
| Finish | HASL is cheap; ENIG (gold) is flat, better for tiny parts |
| Colour | green is usually fastest |
| Amount | 5, the usual minimum |

## When it arrives

1. **Look** at it under good light.
2. **Measure before you solder:** power to ground must not beep on your meter.
3. Solder the **smallest and lowest parts first**, the plugs last.
4. Measure power to ground again.
5. Switch on with a supply that **limits the current** to about 0.1 A.
6. Measure 3.3 V before you connect anything valuable.

The first version of a board almost always has a mistake. That is normal, even for professionals. Write it down, fix it, and call the next one "rev 2".

Next: [the whole story](14-the-whole-story.md)
