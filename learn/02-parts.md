# Lesson 2: The parts on this board

| Part | Letter | What it does |
|---|---|---|
| Resistor | R | Limits current, divides voltage |
| Capacitor | C | Stores a little charge, like a small tank |
| Inductor | L | Resists sudden changes in current, like a heavy flywheel |
| Diode | D | Lets current through one way only |
| Light-emitting diode | D | A diode that glows |
| Transistor | Q | A switch controlled by a voltage |
| Chip | U | Many transistors in one package |
| Connector | J | Joins cables |

## Why so many capacitors?

A chip draws current in quick gulps. The power supply is far away in electrical terms, and the voltage would dip with each gulp. A small capacitor right beside the chip supplies the gulp and refills in between. These are **bypass capacitors**. Almost every power pin of every chip has one, and distance matters: on this board they are all within 3 mm.

## Transistor as a switch

A processor pin can supply only a small current. The buzzer needs more. So the pin controls transistor Q1, and Q1 switches the buzzer.

A magnetic buzzer contains a coil. When it is switched off, the coil tries to keep its current going and creates a high voltage. Diode D4 gives that current a safe loop to die out in.

## Sizes

Parts are named by size: 0402 means about 1.0 x 0.5 mm, 0805 about 2.0 x 1.25 mm. This board uses 0402 for most small parts, which machines place easily. By hand it takes practice and a microscope.

Next: [Reading a schematic](03-schematics.md)
