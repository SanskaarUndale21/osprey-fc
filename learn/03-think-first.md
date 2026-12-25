# 3. Think first

Do this on paper, before opening KiCad. An hour here saves days later.

## Question 1: what must it do?

One or two sentences, no part names.

> *Practice board:* take 5 V, give a clean 3.3 V, and light an LED when I press a button.
>
> *Osprey FC:* feel how a drone is tilting and tell four motors how to correct it. Run from a 2 to 4 cell battery. Fit the standard drone holes.

## Question 2: what are the blocks?

Draw boxes and arrows. This is the Osprey one:

![blocks](../docs/images/blocks.png)

Two kinds of arrows matter: **where power flows** and **where messages flow**. This drawing later becomes your placement, so do not skip it.

## Question 3: how much current does each block need?

This is the **power budget**. It decides your regulator, your plug and, later, how thick each wire is.

| Practice board | Current |
|---|---|
| LED | 0.0014 A |
| Whatever you plug into J2 | up to 0.2 A (our own choice, because of heat) |
| **Total, with some spare** | **0.3 A** |

For each block, look in the datasheet for the **peak** current, not the average. The ESP32-S3 on the Osprey board can pull 0.355 A in a short WiFi burst, though it usually needs much less.

## Question 4: which parts?

Pick each main chip by asking:

1. Does it do the job, with some room to spare?
2. Can I buy it today, and in a year?
3. Can I solder it? For your first boards, choose parts with visible legs, and resistors of size 0805. (0402, used on Osprey, is half as long and needs a microscope or a factory.)
4. **What does its datasheet ask for?** Nearly every datasheet has a "typical application circuit". Copy it. The people who made the chip already solved that part for you.

*Practice board:* the AP2112K-3.3 regulator. Its datasheet asks for a 1 µF capacitor on each side, so that is exactly what we draw.

## Question 5: how big, and what shape?

Do holes or plugs have to be in fixed places? For Osprey, drones use a 30.5 x 30.5 mm hole pattern, so that was fixed before anything else.

## Question 6: how many layers?

- **2 layers**: simple, slow or small. The practice board.
- **4 layers**: a fast processor, radio, USB, a switching supply, or many wires in a small space. Osprey.

If you are unsure and the board has a modern fast chip, choose 4. It costs a little more and removes many problems. Lesson 6 explains why.

Next: [draw the schematic](04-schematic.md)
