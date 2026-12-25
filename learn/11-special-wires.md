# 11. Special wires

Most wires are easy. These few need care.

## The switching power supply

A switching supply turns power on and off about a million times per second. Two places are nasty: the **input loop** (capacitor, chip, ground) and the **switching wire** between chip and coil, called SW.

This is Osprey's real 5 V supply:

![buck layout](images/buck_layout.png)

- **C2 and C1 sit right at the input pins** (red). This is the most important loop on the whole board. Keep it tiny.
- **The SW area (yellow) is short and wide enough, but not bigger.** Its voltage jumps all the time, so it shouts like a small radio station.
- **C4 and C5 stand at the coil's exit.**
- **The feedback wire** (the thin arch at the top) measures the output. It starts at the *output*, after the coil, and stays outside the noisy area.

Nearly every regulator datasheet shows a recommended layout. Copy it.

## USB

USB data uses two wires, D+ and D−, that always say the opposite of each other. The receiver looks only at the *difference*, so noise that hits both cancels out. That works only if they stay together:

- side by side, same length, no gap in the ground below
- in KiCad, name the nets with the same name plus `+` and `-` (`USB_D+`, `USB_D-`), then press **6** to draw both at once
- the spark protector goes right behind the plug, so sparks meet it first

## Antennas

An antenna needs empty air. **No copper on any layer** near it, no screws, no battery on top. Put it at the edge, or let it hang over like Osprey does. The module's datasheet shows the forbidden area.

## Motion sensor

Near the middle, away from coils, heat and screws. Screws bend the board a little, and the sensor feels it.

## Wires between chips

| | Wires | Speed | Care needed |
|---|---|---|---|
| UART (serial) | 2 | slow | none. Cross them: TX goes to RX |
| I2C | 2, shared | slow | needs two pull-up resistors, keep under about 20 cm |
| SPI | 4 | fast | keep short, above solid ground, clock wire first |
| Measuring wires | 1 | slow | keep away from noise; put a small capacitor at the chip |

Next: [checking](12-checking.md)
