# 7. Motion sensor

![motion sensor schematic](../../docs/images/sch_motion_sensor.png)

## The job

Feel every turn and tilt. **This is the most important part on the board.** If it is wrong, the drone falls.

## How it works

Inside the chip, tiny pieces of silicon swing on springs. When the drone turns or speeds up they move a little, and the chip measures it: three directions of turning (gyroscope) and three of acceleration.

It talks over **SPI**, a fast four-wire conversation:

| Wire | Says | Direction |
|---|---|---|
| `IMU_CS` | "I am talking to you" | processor to sensor |
| `IMU_SCK` | "next bit... now!" (the clock) | processor to sensor |
| `IMU_MOSI` | the question | processor to sensor |
| `IMU_MISO` | the answer | sensor to processor |
| `IMU_INT` | "a new reading is ready!" (not part of SPI) | sensor to processor |

## The thinking

- **Why SPI and not I2C?** The flight loop needs thousands of readings per second with no waiting. This SPI runs at up to 24 MHz, and the bus belongs to this sensor alone.
- **Why the INT wire?** So the processor does not have to ask "ready? ready? ready?".
- **C15 (100n), C16 (2.2u), C17 (10n).** Exactly the values its datasheet lists: two for VDD, one for VDDIO. When a datasheet gives values, do not be creative.

## Draw it

<!-- parts: U5 C15 C16 C17 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| U5 | `IIM-42652` | IIM-42652 | `Bosch_LGA-14_3x2.5mm_P0.5mm` |
| C15 | `C` | 100n | `C_0402_1005Metric` |
| C16 | `C` | 2.2u | `C_0402_1005Metric` |
| C17 | `C` | 10n | `C_0402_1005Metric` |
<!-- end -->

<!-- wires: U5 C15 C16 C17 -->
| Part | Pin | Goes to |
|---|---|---|
| U5 | 1 (AP_SDO/AP_AD0) | `IMU_MISO` |
| U5 | 14 (AP_SDA/AP_SDIO/AP_SDI) | `IMU_MOSI` |
| U5 | 13 (AP_SCL/AP_SCLK) | `IMU_SCK` |
| U5 | 12 (AP_CS) | `IMU_CS` |
| U5 | 4 (INT1/INT) | `IMU_INT` |
| U5 | 5, 8 (VDDIO, VDD) | `+3V3` |
| U5 | 6, 7 (GND) | `GND` |
| C15 | 1 | `+3V3` |
| C15 | 2 | `GND` |
| C16 | 1 | `+3V3` |
| C16 | 2 | `GND` |
| C17 | 1 | `+3V3` |
| C17 | 2 | `GND` |
<!-- end -->

Pins 2, 3, 10 and 11 say "RESV": reserved. The datasheet allows leaving them open. Pin 9 is not needed either, so it gets **Q**. In this symbol the reserved pins may be hidden.

## On the board

![motion sensor on the board](images/block_motion.png)

- **Near the middle** of the four holes. At the edge, a pure turn would also feel like a sideways push.
- **Far from both coils** (they sit left and right) and far from screws, because a bent board bends the sensor.
- **Straight below the processor's SPI pins.** The clock wire is only 6 mm, with no via.
- C15 and C17 are 1.5 mm from their pins.
- **Remember the direction.** The dot (pin 1) tells the firmware which way is forward. Write it down.

Next: [8. Height sensor](08-height-sensor.md)
