# Lesson 3: Reading a schematic

A **schematic** shows what connects to what. It says nothing about where parts sit.

![schematic](../docs/images/schematic.png)

## How to read it

- A line is a wire.
- **Two points with the same name are connected**, even with no line between them. `IMU_SCK` on the processor is the same wire as `IMU_SCK` on the motion sensor.
- The downward triangle is ground. An upward arrow marked +3V3 is the 3.3 V supply.
- A small cross on a pin means "left unconnected on purpose".
- R5 is a part's unique name; 4.7k is its value.

## Try it

Find the ESC connector. Follow `M1` to a resistor, then `M1_MCU` to the processor. Which pin does it reach? (IO4, pin 4 of the module.)

For a tour of every block, see [the circuit, piece by piece](../docs/circuit.md).

## Nets

A set of connected points is a **net**. This board has 49. Everything in board design is about making each net a physical connection without touching any other.

## Rule checking

KiCad checks a schematic for mistakes such as two outputs wired together or a power pin with no supply. It cannot know whether you chose the right part or pin. For that, this project has its own tests in `tests/check_board.py`.

Next: [Power supplies](04-power.md)
