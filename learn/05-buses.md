# Lesson 5: How chips talk

| | Wires | Speed | Used here for |
|---|---|---|---|
| **UART** | 2: one each way | slow to medium | Receiver, GPS |
| **I2C** | 2, shared by many devices | slow | Barometer, compass |
| **SPI** | 4 or more | fast | Motion sensor |
| **USB** | 2, as a pair | fast | Computer |

## UART

One wire carries data each way, with a speed agreed in advance. What one side calls transmit (TX), the other calls receive (RX), so the two are crossed over.

## I2C

One wire carries a clock and the other carries data. Each device has a number, its address. The barometer's is 0x76.

Devices can only pull the wires low. The resistors R5 and R6 pull them back up. Without these resistors the bus does nothing.

## SPI

Separate wires for the clock, data out and data in, plus one wire per device to select it. It is faster, and the motion sensor has the bus to itself, because a flight controller reads it thousands of times per second.

## USB

The two data wires carry opposite signals, and the receiver looks at the difference. Interference hits both equally and cancels out. They are routed side by side for that reason.

Next: [From schematic to board](06-layout.md)
