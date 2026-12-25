# 2. The electricity you need

You need only a few ideas. Think of water in pipes.

- **Voltage** (volts, V) is pressure.
- **Current** (amperes, A) is how much water flows.
- **Resistance** (ohms, Ω) is how narrow the pipe is.

They are tied together: `voltage = current x resistance`.

**Example.** On the practice board the LED gets 3.3 V through a 1000 Ω resistor. A red LED uses about 1.9 V itself, so 1.4 V is left for the resistor. The current is 1.4 / 1000 = 0.0014 A. That is plenty to see it glow.

## Ground: the most important idea in this course

Current never just "goes to" a part. It goes there **and comes back**. The way back is called **ground** (GND), and we call its voltage 0 V.

So every wire you draw is only half of the road. Ask yourself each time: **"how does the current get back?"** Most bad boards are bad because someone forgot this question.

## Power becomes heat

`power = voltage x current`, in watts. If a small part burns more than about half a watt, it gets hot and you need a plan for the heat.

**Example.** The practice regulator turns 5 V into 3.3 V by burning the other 1.7 V. At 0.2 A that is 0.34 W. Its [datasheet](https://www.diodes.com/assets/Datasheets/AP2112.pdf) says 184 °C per watt without extra cooling, so it gets about 60 °C warmer than the room: hot to touch, but allowed. At its limit of 0.6 A it would burn 1 W and overheat.

## The parts

| Part | Letter | What it does |
|---|---|---|
| Resistor | R | limits current, divides voltage |
| Capacitor | C | a tiny water tank: gives a quick sip when a chip is suddenly thirsty |
| Coil (inductor) | L | a heavy wheel: keeps current steady |
| Diode, LED | D | a one-way door; an LED also glows |
| Transistor | Q | a switch that a small signal can flip |
| Chip | U | many transistors in one package |
| Connector | J | a plug |
| Button | SW | a switch for your finger |

Next: [think first](03-think-first.md)
