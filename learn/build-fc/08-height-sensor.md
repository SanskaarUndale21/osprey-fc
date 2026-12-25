# 8. Height sensor

![barometer schematic](../../docs/images/sch_barometer.png)

## The job

Know how high the drone is, so that it can hover.

## How it works

Air gets thinner as you climb, about 12 Pa for every metre near the ground. U6 measures pressure finely enough to notice about one metre.

It uses **I2C**: only two wires, shared by many chips, like a phone line where everybody listens and each has a number.

- `I2C_SCL` is the clock, `I2C_SDA` is the data.
- Each chip has an address. This one is 0x76, because SDO is joined to ground. With SDO at 3.3 V it would be 0x77.
- The compass inside a GPS module sits on the same two wires, with its own number.

## The thinking

- **Why the slow bus here?** Height changes slowly. A few dozen readings per second are enough, so save the pins.
- **Why R5 and R6 (pull-ups)?** On I2C, chips can only pull a wire **down**. Something must pull it back **up** when they let go. Forget these two resistors and nothing works. This is the classic I2C mistake.
- **Why 4.7k?** Smaller is faster but wastes current; bigger is slow. 4.7k is the usual middle at 3.3 V.
- **CSB at 3.3 V** tells this chip "speak I2C, not SPI".

## Draw it

<!-- parts: U6 C18 R5 R6 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| U6 | `BMP280` | BMP280 | `Bosch_LGA-8_2x2.5mm_P0.65mm_ClockwisePinNumbering` |
| C18 | `C` | 100n | `C_0402_1005Metric` |
| R5 | `R` | 4.7k | `R_0402_1005Metric` |
| R6 | `R` | 4.7k | `R_0402_1005Metric` |
<!-- end -->

<!-- wires: U6 C18 R5 R6 -->
| Part | Pin | Goes to |
|---|---|---|
| U6 | 1, 7, 5 (GND, SDO) | `GND` |
| U6 | 2, 6, 8 (CSB, VDDIO, VDD) | `+3V3` |
| U6 | 3 (SDI) | `I2C_SDA` |
| U6 | 4 (SCK) | `I2C_SCL` |
| C18 | 1 | `+3V3` |
| C18 | 2 | `GND` |
| R5 | 1 | `+3V3` |
| R5 | 2 | `I2C_SDA` |
| R6 | 1 | `+3V3` |
| R6 | 2 | `I2C_SCL` |
<!-- end -->

KiCad's checker will give one warning, because SDO is an output that is tied to ground. The datasheet asks for exactly this, so here you may accept it, *because you can say why*.

## On the board

![height sensor on the board](images/block_height.png)

- C18 is about 2 mm away, the two pull-ups are in the same row.
- The chip has a tiny hole in its lid to feel the air. **Never cover it** with glue or lacquer. Many builders put a piece of foam over it against wind from the propellers.

Next: [9. Motors](09-motors.md)
