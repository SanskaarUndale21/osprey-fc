# 9. Motors

![motors schematic](../../docs/images/sch_motors.png)

## The job

Tell four motors how fast to spin, and hear back how much current they use.

## How it works

One 8-wire plug goes to the **ESC** (electronic speed controller), the board with the big transistors. There is a matching one for this board, with its own lessons: [Osprey ESC](https://github.com/SanskaarUndale21/osprey-esc).

| Pin | Name | Meaning |
|---|---|---|
| 1 | VBAT | the battery, coming **in** from the ESC to power our board |
| 2 | GND | the common ground |
| 3 | CURR | a voltage that says how much current the motors use |
| 4 | ESC_TELEM | the ESC's report: temperature, speed |
| 5 to 8 | M1 to M4 | a digital command for each motor |

## The thinking

- **Why this order?** It follows the [Betaflight connector standard](https://betaflight.com/assets/files/bf_connector_standard-3b6783361b549f1064e664ef6b6a09ed.pdf). A standard means a bought cable fits. *Never invent a pin order if one exists.* Still check your own cable: not every maker follows it.
- **R9 to R12, 47 Ω: why resistors in a signal wire?** A fast edge that runs down a cable bounces at the end, like a wave in a bathtub. The bounce can look like a second signal. A small resistor at the **start** soaks it up.
- **R13 and C21: a filter.** The current signal jumps around with the motors. 1k and 100n let slow changes pass and stop fast noise (above about 1600 Hz).
- **Only signals here, never motor current.** The heavy current flows from the battery through the ESC. Only the battery sense and supply of our board pass through pin 1, rated for 1 A.

## Draw it

<!-- parts: J2 R9 R10 R11 R12 R13 C21 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| J2 | `Conn_01x08_MountingPin` | ESC | `JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal` |
| R9 | `R` | 47 | `R_0402_1005Metric` |
| R10 | `R` | 47 | `R_0402_1005Metric` |
| R11 | `R` | 47 | `R_0402_1005Metric` |
| R12 | `R` | 47 | `R_0402_1005Metric` |
| R13 | `R` | 1k | `R_0402_1005Metric` |
| C21 | `C` | 100n | `C_0402_1005Metric` |
<!-- end -->

<!-- wires: J2 R9 R10 R11 R12 R13 C21 -->
| Part | Pin | Goes to |
|---|---|---|
| J2 | 1 | `VBAT` |
| J2 | 2, MP | `GND` |
| J2 | 3 | `CURR` |
| J2 | 4 | `ESC_TELEM` |
| J2 | 5 | `M1` |
| J2 | 6 | `M2` |
| J2 | 7 | `M3` |
| J2 | 8 | `M4` |
| R9 | 1 | `M1_MCU` |
| R9 | 2 | `M1` |
| R10 | 1 | `M2_MCU` |
| R10 | 2 | `M2` |
| R11 | 1 | `M3_MCU` |
| R11 | 2 | `M3` |
| R12 | 1 | `M4_MCU` |
| R12 | 2 | `M4` |
| R13 | 1 | `CURR` |
| R13 | 2 | `CURR_ADC` |
| C21 | 1 | `CURR_ADC` |
| C21 | 2 | `GND` |
<!-- end -->

`M1_MCU` is the wire **before** the resistor and `M1` the wire **after** it. They are two different nets, so they need two names. If you give both the same name, the resistor is bypassed.

Pin `MP` stands for the plug's metal feet. Join them to ground: they hold the plug when somebody pulls the cable.

## On the board

![motors on the board](images/block_motors.png)

- The plug is at the bottom edge, with the resistors in a neat row above it.
- **What could be better:** resistors against bouncing belong near the *processor*, where the signal starts, and a filter belongs near the pin that *measures*. Here both stand near the plug, because there was space. For wires this short it matters little, but in your version try to do it the right way around.

Next: [10. Receiver and GPS](10-receiver-gps.md)
