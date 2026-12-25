# The circuit, piece by piece

This page explains the whole circuit in plain words. You can follow along by opening `hardware/osprey_fc.kicad_pro` in KiCad.

## The big picture

A drone is always about to fall over. This board is its sense of balance and its brain: it feels the tilt, decides what to do, and tells the four motors.

![blocks](images/blocks.png)

Here is where each piece sits on the real board:

![board map](images/board_map.png)

## How to read the drawings

- A **green line** is a wire.
- **The same name means the same wire.** `VIN` in one box is joined to `VIN` in every other box, even with no line drawn.
- The small **triangle pointing down** is ground, the 0 V that everything is measured from.
- An **arrow pointing up** is a supply: +5V or +3V3 (3.3 V).
- A small **blue cross** means "not used, on purpose".
- R is a resistor, C a capacitor, L a coil, D a diode, U a chip, J a plug.

## 1. USB-C: for programming

![USB](images/sch_usb_c.png)

- **J1** is the socket. `USB_D+` and `USB_D-` carry data. `VBUS` carries 5 V.
- **R1, R2** tell the computer "I am a device, please give me 5 V". Without them, many USB-C chargers and cables give nothing.
- **U1** is a bodyguard. A spark from your finger goes into U1 instead of the processor.
- **R19** drains the tiny current that leaks backward through D2 when only the battery is connected. Without it, that leak could slowly push the empty USB side above the 5 V that U1 is made for.

## 2. Power input: battery or USB

![power input](images/sch_power_input.png)

- **D1, D2** are one-way doors, one for the battery and one for USB. Both lead to `VIN`. The higher voltage gets through, and neither source can push into the other.
- **D3** is a safety valve. Motors kick short voltage spikes back into the battery wires, and D3 swallows them.
- **R7, R8** divide the battery voltage by 11, so the processor can measure it safely: 16.8 V becomes 1.53 V.
- **C20** steadies that measurement.

The six diamonds below are not parts. They tell KiCad's checker which wires carry power.

## 3. The two supplies

![5 V supply](images/sch_5_v_supply.png)
![3.3 V supply](images/sch_3_3_v_supply.png)

The battery gives 7 to 16.8 V, but the chips need exactly 3.3 V, and the receiver and GPS need 5 V.

Imagine filling a bucket by switching a tap on and off very fast. **U2** and **U3** are the tap, switching 1.1 million times per second. The coil (**L1**, **L2**) and the output capacitors (**C4, C5**, **C9, C10**) are the bucket that turns the bursts into a smooth flow. This wastes far less energy than burning off the extra voltage as heat.

- **C1, C2** (and **C6, C7**) are a small reserve right beside the tap.
- **C3** (and **C8**) helps the chip open its internal switch.

## 4. The brain

![processor](images/sch_processor.png)

- **U4** is an ESP32-S3: two processors, WiFi and Bluetooth in one metal can.
- **C12, C13** are its private energy reserve, because WiFi draws current in sudden gulps.
- **R3, C14** hold the chip in reset for a moment at power-on, until the voltage is steady.
- **SW1** restarts it. Holding **SW2** while restarting lets you load new firmware.
- **TP1, TP2** are bare pads for reading debug messages.

## 5. The sense of balance

![motion sensor](images/sch_motion_sensor.png)

**U5** feels rotation and acceleration. It has its own fast connection to the processor (four `IMU_` wires), plus `IMU_INT`, which says "a new reading is ready". C15, C16 and C17 are the reserve capacitors its datasheet asks for.

## 6. The sense of height

![barometer](images/sch_barometer.png)

Air gets thinner as you go up. **U6** measures air pressure finely enough to notice a change of about a metre. It talks over two shared wires, `I2C_SDA` and `I2C_SCL`. **R5, R6** pull those wires up to 3.3 V, because devices on this kind of bus can only pull them down.

## 7. Motors

![motors](images/sch_motors.png)

The board does not drive motors directly. It sends commands to a separate **speed controller (ESC)**, which handles the large currents.

- **J2** is the plug. The battery comes in here too.
- **R9 to R12** soften the edges of the signals so they do not echo along the cable.
- **R13, C21** smooth the "how much current are the motors using" signal.

## 8. Receiver and GPS

![receiver and GPS](images/sch_receiver_and_gps.png)

**J3** goes to the radio that hears the pilot. **J4** goes to a GPS with a compass. TX means "this board talks", RX means "this board listens", so RX goes to the other device's TX.

## 9. Buzzer and lights

![buzzer](images/sch_buzzer_and_lights.png)

- The processor is too weak to power a buzzer, so it controls **Q1**, an electronic switch.
- **D4** gives the buzzer's coil current somewhere to go when it switches off.
- **R15** keeps the buzzer silent while the processor is still starting.
- Green means "power on". Blue and red are controlled by the firmware. **R16 to R18** limit the current through the lights.

Next: [the four layers](layers.md)
