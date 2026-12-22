# Design notes

## Power

Battery (`VBAT`) and USB (`VBUS`) each pass through a Schottky diode into `VIN`, so whichever is higher supplies the board and neither feeds back into the other.

Spinning motors push short voltage spikes back into the battery wires. D3 clamps them at about 29 V. The regulators tolerate 35 V.

Both regulators are fixed-output parts, so the feedback pin connects straight to the output.

| | 5 V | 3.3 V |
|---|---|---|
| Part | AP63205 | AP63203 |
| Coil | 4.7 uH | 4.7 uH |
| Coil ripple at 16.8 V in | 0.68 A | 0.51 A |
| Regulator limit | 2 A | 2 A |

The limits that matter are lower than 2 A. Battery power arrives through one JST SH contact, rated 1 A, and the 5 V tracks are 0.4 mm wide. Keep the 5 V load (receiver, GPS, buzzer) under about 1 A. On USB, the 5 V rail will be nearer 4.5 V because of the diode and regulator.

Battery voltage is divided by 11 before reaching the processor, so 16.8 V reads as 1.53 V.

## Processor pins

| Function | Pins |
|---|---|
| Motion sensor SPI | IO10 select, IO11 data out, IO12 clock, IO13 data in, IO14 interrupt |
| I2C (barometer, compass) | IO8 data, IO9 clock |
| Motors 1 to 4 | IO4, IO5, IO6, IO7 |
| Receiver, GPS, speed controller serial | IO17/18, IO15/16, IO21 |
| Battery voltage, current | IO1, IO2 |
| Buzzer, blue light, red light | IO38, IO48, IO47 |

IO10 to IO13 are the pins with a direct path to the fast SPI hardware. IO3, IO45 and IO46 affect how the chip starts, so nothing is connected to them. IO35 to IO37 are free because some versions of the module use them internally.

TX and RX on the connectors are named from this board's point of view.

## Layers

| Layer | Use |
|---|---|
| 1 (top) | Parts and signals, ground elsewhere |
| 2 | Ground, unbroken |
| 3 | 3.3 V |
| 4 (bottom) | Signals, ground elsewhere |

Fast signals create a return current that flows directly beneath them. A solid ground layer gives it a short path, which reduces interference. The first routing attempt ran signals through the ground layer; the generator now forbids it and a test checks for it.

## Antenna

Metal near an antenna detunes it. The module overhangs the top edge so that the whole keep-out area recommended for the antenna lies off the board. Leave the same space free in whatever the board is mounted in.

## Accepted warnings

- The barometer's address pin is tied directly to ground, which KiCad flags because the pin can also be an output. This is the connection the datasheet shows for address 0x76.
- KiCad notes that two footprints differ from its library: silkscreen lines beyond the board edge were removed.
