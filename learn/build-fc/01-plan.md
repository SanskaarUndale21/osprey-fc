# 1. Plan

No KiCad yet. Paper and pencil.

## What must it do?

A drone is always falling over. Something must feel it tilt and correct the four motors, hundreds of times per second. From that one sentence comes a list:

| It must... | So it needs... |
|---|---|
| feel tilting and turning | a motion sensor |
| know its height | an air pressure sensor |
| think fast | a processor |
| command four motors | four outputs to a speed controller (ESC) |
| hear the pilot | a plug for a radio receiver |
| know where it is | a plug for a GPS |
| run from the drone's battery | power supplies |
| be programmed from a computer | USB |
| tell a person what is wrong | a buzzer and lights |

Notice what is **not** on the list: driving the motors. Motors take tens of amperes. That belongs on another board, the ESC, far away from the delicate sensors. Deciding what to leave out is half of planning.

## Choosing the main parts

| Part | Chosen | Why |
|---|---|---|
| Processor | ESP32-S3-WROOM-1 | fast, has WiFi and USB inside, sold as a ready module with its antenna, so no radio design is needed |
| Motion sensor | IIM-42652 | reads turning and acceleration, up to 24 MHz SPI |
| Pressure sensor | BMP280 | cheap, common, notices about a metre |
| Supplies | AP63205 and AP63203 | up to 32 V in, few extra parts, output fixed at 5 V and 3.3 V |
| Plugs | JST SH, 1 mm | what drone parts use |

**The thinking:** a flight controller for you to learn from should use parts with good datasheets that others have used before.

## How much current?

| From 3.3 V | Peak |
|---|---|
| ESP32-S3 while sending WiFi | 0.355 A |
| Both sensors, lights | about 0.01 A |
| **Plan for** | **0.5 A** |

| From 5 V (typical guesses, check your own parts) | |
|---|---|
| Receiver | 0.1 A |
| GPS | 0.1 A |
| Buzzer | 0.1 A |
| **Plan for** | **0.5 A** |

Both supplies can do more, so there is room to spare. Together that is about 4.2 W. From an empty 2-cell battery (7 V), with some loss, this pulls about 0.7 A. That number decides the plug (1 A per pin: fits) and the wire width (0.4 mm carries 1.2 A: fits).

## The shape

Drones have screw holes in a 30.5 x 30.5 mm square, for M3 screws. That is a fixed fact, so the holes come first and the board grows around them: 45 x 44.5 mm.

## How many layers?

Radio, two switching supplies, a sensitive sensor and 67 parts on a board smaller than a matchbox: **four**. [Why, in detail](../06-layers.md).

Next: [2. Project](02-project.md)
