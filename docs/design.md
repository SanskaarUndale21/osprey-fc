# Design notes

## Power

For a gentler tour, start with [the circuit, piece by piece](circuit.md).

Battery (`VBAT`) and USB (`VBUS`) each pass through a Schottky diode into `VIN`, so whichever is higher supplies the board and neither feeds back into the other.

Spinning motors push short voltage spikes back into the battery wires. D3 clamps them at about 29 V. The regulators work up to 32 V.

Both regulators are fixed-output parts, so the feedback pin connects straight to the output.

| | 5 V | 3.3 V |
|---|---|---|
| Part | AP63205 | AP63203 |
| Coil | 4.7 uH | 4.7 uH |
| Coil ripple at 16.8 V in | 0.68 A | 0.51 A |
| Regulator limit | 2 A | 2 A |

The limits that matter are lower than 2 A. The coils saturate at 2 A, and the regulator's maker asks for a 35% margin, so plan for about 1 A on each supply. Battery power arrives through one JST SH contact, rated 1 A, and the 5 V tracks are 0.4 mm wide. Keep the 5 V load (receiver, GPS, buzzer) under about 1 A. On USB, the 5 V rail will be nearer 4.5 V because of the diode and regulator.

The input diodes leak a little backward: up to 0.5 mA at room temperature, and much more when hot. R19 (1k) drains the leak through D2, which would otherwise lift the unused USB side above the 5.25 V that U1 is rated for. It also draws 5 mA from USB when plugged in.

A battery connected backward is **not** survivable: D3 would conduct and burn.

Battery voltage is divided by 11 before reaching the processor, so 16.8 V reads as 1.53 V.

## Processor pins

| Function | Pins |
|---|---|
| Motion sensor SPI | IO10 select, IO11 data out, IO12 clock, IO13 data in, IO14 interrupt |
| I2C (barometer, compass) | IO8 data, IO9 clock |
| Motors 1 to 4 | IO4, IO5, IO6, IO7 |
| Receiver, GPS, speed controller serial | IO17 in and IO18 out, IO15 in and IO16 out, IO21 in |
| Battery voltage, current | IO1, IO2 |
| Buzzer, blue light, red light | IO38, IO48, IO47 |

IO10 to IO13 are the pins with a direct path to the fast SPI hardware. IO3, IO45 and IO46 affect how the chip starts, so nothing is connected to them. IO35 to IO37 are free because some versions of the module use them internally.

TX and RX on the connectors are named from this board's point of view. The ESC, receiver and GPS plugs use the pin order of the [Betaflight connector standard](https://betaflight.com/assets/files/bf_connector_standard-3b6783361b549f1064e664ef6b6a09ed.pdf). Not every maker follows it, so check your own cable.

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

## Datasheet review, December 2026

The rule checkers only know what the design says, not whether the design is right. So each chip was compared with its manufacturer's datasheet. That found four mistakes, all fixed:

| Found | Risk | Fix |
|---|---|---|
| Diodes D1 and D2 were listed as SS34, which some makers sell only in a larger package | Parts that do not fit the pads | B340A-13-F, which is the size on the board |
| Leakage through D2 had nowhere to go | USB protection chip slowly pushed past its rating on battery | Added R19 |
| Coils labelled 3 A | The listed coil saturates at 2 A | Label corrected, load limit written down |
| Receiver and GPS data pins named the other way round from the standard | A standard cable would join TX to TX | Names swapped. The copper is the same, because the ESP32-S3 can use either pin for either job |

Confirmed as correct: the pin numbers of U1 to U6 and Q1, the ESC plug order, the supply capacitors, and the processor's start-up pins. The tests now hold these pin lists.

One small difference is kept on purpose: the datasheet suggests a 3.9 uH coil for the 3.3 V supply and this board uses 4.7 uH, the same coil as the 5 V supply. That is inside the 2.2 to 10 uH the maker allows.

Datasheets: [AP63203/AP63205](https://www.diodes.com/assets/Datasheets/AP63200-AP63201-AP63203-AP63205.pdf), [ESP32-S3-WROOM-1](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), [IIM-42652](https://cdn.sparkfun.com/assets/4/2/e/d/c/IIM-42652_Datasheet.pdf), [BMP280](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp280-ds001.pdf), [USBLC6-2](https://www.st.com/resource/en/datasheet/usblc6-2.pdf), [AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf), [B340A](https://www.diodes.com/assets/Datasheets/ds30891.pdf), [SMAJ18A](https://www.vishay.com/docs/88390/smaj50a.pdf), [SRN4018](https://www.bourns.com/docs/Product-Datasheets/SRN4018.pdf).

## Accepted warnings

- The barometer's address pin is tied directly to ground, which KiCad flags because the pin can also be an output. This is the connection the datasheet shows for address 0x76.
- KiCad notes that two footprints differ from its library: silkscreen lines beyond the board edge were removed.
