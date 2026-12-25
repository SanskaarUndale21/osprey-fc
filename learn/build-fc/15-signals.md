# 15. Signals

58 connections to go. The order matters: the picky ones choose first.

| Order | Wires | Why now | How |
|---|---|---|---|
| 1 | `USB_D+`, `USB_D-` | a pair, wants the direct way | press **6**, both together, on top, no vias |
| 2 | `IMU_SCK`, then `MOSI`, `MISO`, `CS`, `INT` | fast | on top, short, ground below |
| 3 | `BST5`, `BST3` | part of the supply | about 1 mm |
| 4 | `I2C_SDA`, `I2C_SCL` | shared by two places | sensor first, then on to the GPS plug |
| 5 | `M1` to `M4` | four neighbours | side by side, like lanes of a road |
| 6 | `VBAT_ADC`, `CURR_ADC` | measurements dislike noise | away from coils and SW |
| 7 | serial, buzzer, lights, buttons, `EN` | do not care | wherever there is room |

## How to think while you do it

- **Top first.** Go to the bottom only to pass under something.
- **Top runs up and down, bottom runs across.** Look at Osprey's GPS wires (blue in step 5 of the picture): they run together, all sideways, on the bottom.
- **Never route on `GND.Cu` or `PWR.Cu`.** You set them to *power plane*, so KiCad helps you.
- **Leave the narrow gaps for whoever needs them.** Between the processor and U1 only a few wires fit.
- **Look at the whole board every ten wires.** Is one area getting full? Send the next wire around it.

## When a wire will not fit

1. Press **U** on the wire that blocks and **Delete**. Draw yours, then draw that one again differently. This is called *rip up and retry*, and even the best do it all day.
2. Swap two processor pins.
3. Move a part. On Osprey, the last two wires did not fit until two diodes changed places.

## Did Osprey do it this way?

Honestly: no. Its signal wires came from an autorouter, and it shows. Compare your work with it:

| Wire | Osprey | You can do better because |
|---|---|---|
| `USB_D+` / `USB_D-` | 26 mm / 12 mm, apart | they should be twins |
| `VBAT_ADC` | 50 mm, two vias | the resistors could stand near the processor |
| `IMU_CS`, `IMU_INT`, `IMU_MISO` | two vias each for a few millimetres | turning the sensor or swapping pins may free them |
| `M2_MCU` | all on top, 41 mm | the other three take other ways; lanes would be tidier |

All of these work at their speeds. But this is the difference between "connected" and "designed".

![signals routed](images/kicad_5_signals_routed.png)

This is [`steps/5-signals-routed`](steps/5-signals-routed). **Unrouted** says 1: the ground side of R19, which the ground fill will take in the next lesson.

Next: [16. Finish and check](16-finish-and-check.md)
