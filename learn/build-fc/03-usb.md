# 3. USB

![USB schematic](../../docs/images/sch_usb_c.png)

## The job

Let a computer load programs, and power the board on your desk without a battery.

## How it works

USB-C has 16 contacts here, but only a few ideas:

- **VBUS**: 5 V from the computer.
- **D+ and D-**: the data, as a pair. They appear twice, once for each way you can insert the plug, so we join the twins.
- **CC1 and CC2**: "who are you?" pins. A USB-C charger gives **no power** until it sees a 5.1 kΩ resistor to ground there. This is the most forgotten part in beginners' USB-C boards.

## The thinking

- **R1 and R2: why two resistors, not one shared?** Because only one CC pin is used, depending on how the plug is turned. If you join both, some cables confuse the charger.
- **U1: why a protection chip?** You touch this plug. A spark from a finger is thousands of volts. U1 leads it to ground before it reaches the processor.
- **R19: why?** Look at the next block: a diode there leaks a tiny current backward into VBUS when only the battery is connected. With nowhere to go, the voltage would creep above the 5.25 V that U1 is made for. R19 gives the leak a way out. *This was missing at first and was found only by reading the datasheet.*

## Draw it

Press **A** for each part.

<!-- parts: J1 U1 R1 R2 R19 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| J1 | `USB_C_Receptacle_USB2.0_16P` | USB-C | `USB_C_Receptacle_HRO_TYPE-C-31-M-12` |
| U1 | `USBLC6-2SC6` | USBLC6-2SC6 | `SOT-23-6` |
| R1 | `R` | 5.1k | `R_0402_1005Metric` |
| R2 | `R` | 5.1k | `R_0402_1005Metric` |
| R19 | `R` | 1k | `R_0402_1005Metric` |
<!-- end -->

Now give every pin a name. Press **L**, type the name, and drop it on a short wire at the pin. **Same name means joined**, so you do not draw long lines. For `GND` use the power symbol (**P**).

<!-- wires: J1 U1 R1 R2 R19 -->
| Part | Pin | Goes to |
|---|---|---|
| J1 | A1, A12, B1, B12, S1 (GND, SHIELD) | `GND` |
| J1 | A4, A9, B4, B9 (VBUS) | `VBUS` |
| J1 | A5 (CC1) | `CC1` |
| J1 | B5 (CC2) | `CC2` |
| J1 | A6, B6 (D+) | `USB_D+` |
| J1 | A7, B7 (D-) | `USB_D-` |
| U1 | 1, 6 (I/O1) | `USB_D-` |
| U1 | 3, 4 (I/O2) | `USB_D+` |
| U1 | 5 (VBUS) | `VBUS` |
| U1 | 2 (GND) | `GND` |
| R1 | 1 | `CC1` |
| R1 | 2 | `GND` |
| R2 | 1 | `CC2` |
| R2 | 2 | `GND` |
| R19 | 1 | `VBUS` |
| R19 | 2 | `GND` |
<!-- end -->

The two SBU pins (A8, B8) are not used: press **Q** and click them.

**Look at U1:** each data line enters on one side and leaves on the other (pins 1 and 6, pins 3 and 4). The wire can run *through* the chip. That is no accident; the maker made it so that your layout is easy.

## On the board

![USB on the board](images/block_usb.png)

- J1 sits **on the left edge** and sticks out a little, so a cable fits.
- U1 comes **directly after the plug**. A spark must meet the guard before the house.
- The processor's USB pins are on its left side, facing the plug.

**What could be better:** D+ makes a tour around the plug and is 26 mm long, while D- is 12 mm. An autorouter did that. At this USB speed (12 Mbit/s) it still works, but when you draw it by hand, keep the two side by side and equal. You can beat this board here.

Next: [4. Power input](04-power-input.md)
