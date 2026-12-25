# 12. Finish the schematic

All blocks are drawn. Now make sure that they really are what you think.

## Say where power comes from

KiCad cannot know that a plug brings power. Put a `PWR_FLAG` (press **P**) on each of these: `GND`, `VBUS`, `VBAT`, `VIN`, `+5V`, `+3V3`.

`VIN` needs one because it comes through a diode, and `+5V` and `+3V3` because they come through a coil. KiCad does not see power through those.

## Run the checker

**Inspect > Electrical Rules Checker**. Typical messages, and what they really mean:

| Message | Usually |
|---|---|
| Pin not connected | you forgot a wire, or a **Q** |
| Label connected to only one pin | **a typing mistake!** `IMU_MSIO` and `IMU_MISO` are two different wires |
| Input power pin not driven | a missing `PWR_FLAG` |
| Pins of type output and power output are connected | the pressure sensor's address pin: explained in lesson 8 |

The second one is the big trap of working with names. Read every such message.

## Read it with the datasheets

Take one chip at a time. Put your finger on pin 1 in the datasheet and on pin 1 in your drawing. Go around the whole chip. Boring, and it finds the worst mistakes. On Osprey it found four.

## Send it to the board

1. **Tools > Assign Footprints**: every line must be filled. Compare with the tables in the lessons.
2. In the PCB Editor press **F8**, then **Update PCB**, and click to put the parts down.

Everything lands in one heap. Before you go on, sort it: keep each block together, beside the place where the board will be. This is [`steps/1-imported`](steps/1-imported).

**Handy trick:** with both editors open, select a block in the schematic, and the same parts light up on the board. Then **M** moves them all together.

**Count:** 67 parts. Fewer? Something has no footprint.

Next: [13. Placement](13-placement.md)
