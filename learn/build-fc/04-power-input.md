# 4. Power input

![power input schematic](../../docs/images/sch_power_input.png)

## The job

Take power from the battery **or** USB, survive the dirt that motors make, and measure how full the battery is.

## How it works

**Two one-way doors.** A diode lets current through in one direction only. D1 comes from the battery, D2 from USB, and both lead to `VIN`. The higher voltage opens its door and the other door stays shut. So you can plug in both at once and nothing fights.

**A safety valve.** Motors that brake push short voltage spikes back into the battery wires. D3 does nothing below 18 V. In a big spike it opens and holds the voltage at about 29 V.

**A small copy of the battery voltage.** The processor can only measure up to about 3 V. R7 and R8 divide the voltage.

## The thinking

- **Why Schottky diodes?** They lose only about 0.5 V instead of 0.7 V or more. Less heat.
- **Why 18 V for D3?** A full 4-cell battery is 16.8 V. The valve must stay shut at 16.8, and it must open before the supplies break at 32. 18 V (holding at 29 V) fits between. *Always check both sides.*
- **Why 100k and 10k?** Divide by (100 + 10) / 10 = 11. So 16.8 V becomes 1.53 V: safe. Big values waste only 0.15 mA.
- **Why C20?** Big resistors make a weak signal. The capacitor is a small tank from which the processor can sip while measuring, and it smooths noise.

> A battery connected backward **destroys** this board: D3 would conduct and burn. The plug fits only one way, but check your cable. Adding protection is a good exercise for you.

## Draw it

<!-- parts: D1 D2 D3 R7 R8 C20 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| D1 | `D_Schottky` | B340A | `D_SMA` |
| D2 | `D_Schottky` | B340A | `D_SMA` |
| D3 | `D_Zener` | SMAJ18A | `D_SMA` |
| R7 | `R` | 100k | `R_0402_1005Metric` |
| R8 | `R` | 10k | `R_0402_1005Metric` |
| C20 | `C` | 100n | `C_0402_1005Metric` |
<!-- end -->

<!-- wires: D1 D2 D3 R7 R8 C20 -->
| Part | Pin | Goes to |
|---|---|---|
| D1 | 1 (K) | `VIN` |
| D1 | 2 (A) | `VBAT` |
| D2 | 1 (K) | `VIN` |
| D2 | 2 (A) | `VBUS` |
| D3 | 1 (K) | `VBAT` |
| D3 | 2 (A) | `GND` |
| R7 | 1 | `VBAT` |
| R7 | 2 | `VBAT_ADC` |
| R8 | 1 | `VBAT_ADC` |
| R8 | 2 | `GND` |
| C20 | 1 | `VBAT_ADC` |
| C20 | 2 | `GND` |
<!-- end -->

On a diode, **pin 1 is K, the side with the line**. Current flows *toward* the line. Read D1 aloud: "from VBAT to VIN". If you read "from VIN to VBAT", it is backward.

## On the board

![power input on the board](images/block_power_input.png)

- The battery arrives at **J2**, the motor plug, at the bottom.
- **D3 is close to the plug**, so spikes meet it first.
- D1 and D2 stand beside it, and VIN goes left and right to the two supplies.
- All of this is **0.4 mm wide**. The thin wire that wanders up to the processor is `VBAT_ADC`: only a measurement, so thin and long is acceptable. Its capacitor would do a better job beside the processor than down here: something to improve in your version.

Next: [5. The two supplies](05-supplies.md)
