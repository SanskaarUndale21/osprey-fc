# 4. Draw the schematic

A **schematic** is a map of connections. It says *what joins what*. It says nothing about where parts will sit.

This is what you are going to draw:

![practice schematic](images/practice_schematic.png)

## Start a project

1. Open KiCad. **File > New Project**, name it `practice`.
2. Double-click `practice.kicad_sch`. The Schematic Editor opens.

## Add the parts

Press **A** and click on the sheet. A search window opens:

![add symbol](images/kicad_add_symbol.png)

Type a name, choose it, press OK, and click to place it. Add these:

| Search for | How many | Then set the value to |
|---|---|---|
| `Conn_01x02` | 2 | 5V IN, 3V3 OUT |
| `AP2112K-3.3` | 1 | (keep) |
| `C` (in Device) | 2 | 1u |
| `R` (in Device) | 1 | 1k |
| `LED` (in Device) | 1 | RED |
| `SW_Push` | 1 | BUTTON |

While moving a part: **R** turns it, **X** and **Y** mirror it. With the mouse over a part, **V** edits its value.

## Add power

Press **P** and search for `+5V`, `+3V3` and `GND`. These little symbols are magic: **every `GND` symbol is joined to every other `GND` symbol**, with no line needed. That keeps the drawing clean.

## Join them

Press **W** to draw a wire. Click a pin, click the next pin.

Then **the reasoning, pin by pin**:

- `J1` pin 1 is 5 V, pin 2 is ground. Power comes in here.
- `C1` sits between 5 V and ground. It is the water tank for the regulator's input.
- `U1` pin 1 (VIN) gets 5 V. Pin 3 (EN, "enable") is its on switch. We tie it to 5 V, so it is always on.
- `U1` pin 4 is not used. Press **Q** and click it. The small cross says "I left this empty on purpose".
- `C2` is the tank for the output.
- From 3.3 V: button, then resistor, then LED, then ground. Current flows only while the button is pressed.

## Two flags for the checker

KiCad asks: "who supplies this power?" A plug could be anything, so KiCad cannot know. Press **P**, find `PWR_FLAG`, and put one on 5 V and one on ground. It means "trust me, power comes in here".

## Bigger drawings: use names

On a big schematic, lines everywhere become spaghetti. Press **L** to put a **label** on a wire. Two wires with the same label are joined. Osprey's sheet uses labels almost everywhere: see [the circuit, piece by piece](../docs/circuit.md).

## Habits of tidy people

- Power enters on the left, results leave on the right.
- Higher voltage at the top, ground at the bottom.
- Draw each capacitor next to the chip it helps, because that is where it must sit on the board too.
- Group the sheet into boxes: power, processor, sensors.

## Check it

**Inspect > Electrical Rules Checker**, then **Run ERC**. Fix every error. It finds forgotten pins and missing power. It cannot tell you that you chose the wrong resistor, so read your drawing once more with the datasheet beside you.

Next: [footprints](05-footprints.md)
