# 11. Buzzer, lights and screw holes

![buzzer schematic](../../docs/images/sch_buzzer_and_lights.png)

## The job

Beep when the battery is low or the drone is lost in the grass. Show with lights what is going on.

## How it works

A processor pin can give only about 0.02 A. A buzzer wants more, and 5 V. So the pin moves a **switch**: Q1, a transistor (MOSFET). A small voltage on its gate opens a path from the buzzer to ground.

## The thinking

- **Why switch the ground side?** Because then 3.3 V on the gate is enough to open Q1, even though the buzzer runs on 5 V.
- **D4: against the kick.** A buzzer has a coil. When you stop the current suddenly, the coil fights back with a high voltage that could kill Q1. D4 gives this current a round path until it dies out. **Every coil that is switched needs this diode**: relays, motors, buzzers.
- **R15 (10k): silence at the start.** While the processor is still waking up, its pin floats. R15 holds the gate at ground, so there is no scream.
- **R14 (100 Ω)** limits the tiny rush of current into the gate.
- **R16 to R18 (1k) for the lights.** Red: (3.3 - 1.9) / 1000 = 1.4 mA, well visible. Blue needs about 3 V for itself, so only about 0.3 mA is left: dim. If you want it brighter, use a smaller resistor, for example 220 Ω. *Work it out for the LED you really buy.*
- **Green has no processor pin**: it shines whenever 3.3 V exists. If the board seems dead, this light is the first thing to look at.

## Draw it

<!-- parts: J5 Q1 D4 R14 R15 R16 R17 R18 D5 D6 D7 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| J5 | `Conn_01x02_MountingPin` | BUZZER | `JST_SH_SM02B-SRSS-TB_1x02-1MP_P1.00mm_Horizontal` |
| Q1 | `AO3400A` | AO3400A | `SOT-23` |
| D4 | `D` | 1N4148W | `D_SOD-123` |
| R14 | `R` | 100 | `R_0402_1005Metric` |
| R15 | `R` | 10k | `R_0402_1005Metric` |
| R16 | `R` | 1k | `R_0402_1005Metric` |
| R17 | `R` | 1k | `R_0402_1005Metric` |
| R18 | `R` | 1k | `R_0402_1005Metric` |
| D5 | `LED` | GREEN | `LED_0603_1608Metric` |
| D6 | `LED` | BLUE | `LED_0603_1608Metric` |
| D7 | `LED` | RED | `LED_0603_1608Metric` |
<!-- end -->

<!-- wires: J5 Q1 D4 R14 R15 R16 R17 R18 D5 D6 D7 -->
| Part | Pin | Goes to |
|---|---|---|
| J5 | 1 | `+5V` |
| J5 | 2 | `BUZ-` |
| J5 | MP | `GND` |
| Q1 | 1 (G) | `BUZ_G` |
| Q1 | 2 (S) | `GND` |
| Q1 | 3 (D) | `BUZ-` |
| D4 | 1 (K) | `+5V` |
| D4 | 2 (A) | `BUZ-` |
| R14 | 1 | `BUZZER` |
| R14 | 2 | `BUZ_G` |
| R15 | 1 | `BUZ_G` |
| R15 | 2 | `GND` |
| R16 | 1 | `+3V3` |
| R16 | 2 | `LED_G_A` |
| R17 | 1 | `LED_BLUE` |
| R17 | 2 | `LED_B_A` |
| R18 | 1 | `LED_RED` |
| R18 | 2 | `LED_R_A` |
| D5 | 1 (K) | `GND` |
| D5 | 2 (A) | `LED_G_A` |
| D6 | 1 (K) | `GND` |
| D6 | 2 (A) | `LED_B_A` |
| D7 | 1 (K) | `GND` |
| D7 | 2 (A) | `LED_R_A` |
<!-- end -->

For Q1, always compare the pin numbers with the datasheet: gate 1, source 2, drain 3 here. Other transistors in the same package can be different.

## The screw holes

![mounting](../../docs/images/sch_mounting.png)

Holes are parts too, so that nobody forgets them.

<!-- parts: H1 H2 H3 H4 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| H1 | `MountingHole_Pad` | M3 | `MountingHole_3.2mm_M3_Pad_Via` |
| H2 | `MountingHole_Pad` | M3 | `MountingHole_3.2mm_M3_Pad_Via` |
| H3 | `MountingHole_Pad` | M3 | `MountingHole_3.2mm_M3_Pad_Via` |
| H4 | `MountingHole_Pad` | M3 | `MountingHole_3.2mm_M3_Pad_Via` |
<!-- end -->

All four go to `GND`.

## On the board

![buzzer and lights on the board](images/block_buzzer_lights.png)

- Q1 and D4 are close to the buzzer plug, so the kicking loop stays small.
- The lights stand in a row at the right edge, where you can see them.
- **What could be better:** `BUZ_G` passes around D4 and `LED_RED` runs under the lights to the far side. Swapping two resistors would shorten both.

Next: [12. Finish the schematic](12-finish-schematic.md)
