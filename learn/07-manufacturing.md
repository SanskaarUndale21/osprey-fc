# Lesson 7: Checking and manufacturing

## Design rule check

Factories have limits: the thinnest track, the smallest gap, the smallest hole. The **design rule check** compares every shape with them. It also confirms that every net is fully connected and that the board matches the schematic.

This check found real problems along the way, such as parts overlapping and a weak connection on the USB shell.

## Checks a tool cannot make

Suppose the label "5V" were printed next to the ground pin. Every standard check would pass, and someone would destroy their receiver. So a test here compares each printed name with the net of the pin beneath it.

## The files

| File | Purpose |
|---|---|
| Gerbers | One picture per layer |
| Drill files | Position and size of every hole |
| Parts list | What to buy |
| Placement file | Where the assembly machine puts each part |

`make fab` creates all of them.

## Assembly

Solder paste is spread through a stencil onto the pads. A machine places the parts. The board passes through an oven, the paste melts, and the parts are soldered.

Next: [What a flight controller does](08-flight-controller.md)
