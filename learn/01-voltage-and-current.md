# Lesson 1: Voltage, current, resistance

Think of water in pipes.

- **Voltage** (volts, V) is pressure. It is always measured between two points.
- **Current** (amperes, A) is how much flows.
- **Resistance** (ohms) is how narrow the pipe is.

They are linked by Ohm's law: `voltage = current x resistance`.

**Example from this board.** The green light has a 1000 ohm resistor in series and runs from 3.3 V. The light itself uses about 2 V, leaving 1.3 V across the resistor. So the current is 1.3 / 1000 = 0.0013 A. Without the resistor, far more current would flow and could destroy the light.

## Ground

One point is chosen as 0 V and called **ground** (GND). Every other voltage is measured from it. Current flows out from the supply, through a part, and back through ground. Without that return path nothing flows.

## Power

`power = voltage x current`, in watts. It becomes heat. A part that drops 10 V while passing 1 A must shed 10 watts, which is too hot to touch. Lesson 4 shows how to avoid that.

## Voltage dividers

Two resistors in a row split a voltage. This board uses 100k and 10k to turn the battery's 16.8 V into 1.53 V, which the processor can measure safely.

Next: [The parts](02-parts.md)
