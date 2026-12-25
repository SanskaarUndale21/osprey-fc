# 6. Processor

![processor schematic](../../docs/images/sch_processor.png)

## The job

Read the sensors, think, command the motors, and talk to everything else.

## How it works

U4 is a ready **module**: a metal can with the processor, memory, crystal and antenna inside. You give it 3.3 V, a clean start and wires. Around it are just a few helpers.

## The thinking

- **C12 (22u) and C13 (100n).** WiFi takes current in sudden gulps, up to 0.355 A. The big tank holds, the small one is quick.
- **R3 and C14: a slow start.** EN is the on switch. When power comes, C14 fills slowly through R3, in about 10k x 1u = 10 ms. So the processor wakes *after* the voltage is steady.
- **SW1 (reset)** pulls EN to ground: restart.
- **SW2 (boot)** pulls IO0 to ground. If that is so during a restart, the chip waits for a new program. **R4** keeps it high the rest of the time.
- **TP1, TP2**: two bare spots for reading messages when nothing else works. Test points are free. Future you will be thankful.

## Choosing the pins

This is real design work. Many pins of the ESP32-S3 can do any job, so you may choose what makes the **wires short**. But first cross out the forbidden ones:

| Pins | Why not |
|---|---|
| IO3, IO45, IO46 | read at start-up to choose modes. Anything connected could stop the board from starting |
| IO35, IO36, IO37 | used inside by some versions of the module |
| IO19, IO20 | USB, fixed |
| IO0 | boot button |

Then place the rest by where they must go:

![pin plan](images/pin_plan.png)

- **Motion sensor: IO10 to IO14**, in the bottom row, straight above the sensor. IO10 to IO13 also have a direct path to the fast SPI hardware inside. Two reasons, one choice.
- **USB** is on the left, facing its plug.
- **Motors: IO4 to IO7**, four neighbours, so four wires can run together.
- **Battery and current: IO1, IO2**, because they can measure voltages, also while WiFi is on.
- The rest took what was free. The GPS wires cross the whole board: not pretty, but serial is slow and does not mind.

**You will change this plan while routing.** That is normal. If two wires cross for no reason, swap the pins in the schematic, press **F8**, and go on. Real designers do this many times.

## Draw it

<!-- parts: U4 C12 C13 C14 R3 R4 SW1 SW2 TP1 TP2 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| U4 | `ESP32-S3-WROOM-1` | ESP32-S3-WROOM-1-N8R2 | `ESP32-S3-WROOM-1` |
| C12 | `C` | 22u 10V | `C_0805_2012Metric` |
| C13 | `C` | 100n | `C_0402_1005Metric` |
| C14 | `C` | 1u | `C_0402_1005Metric` |
| R3 | `R` | 10k | `R_0402_1005Metric` |
| R4 | `R` | 10k | `R_0402_1005Metric` |
| SW1 | `SW_Push` | RESET | `SW_SPST_B3U-1000P` |
| SW2 | `SW_Push` | BOOT | `SW_SPST_B3U-1000P` |
| TP1 | `TestPoint` | TX0 | `TestPoint_Pad_D1.0mm` |
| TP2 | `TestPoint` | RX0 | `TestPoint_Pad_D1.0mm` |
<!-- end -->

<!-- wires: U4 C12 C13 C14 R3 R4 SW1 SW2 TP1 TP2 -->
| Part | Pin | Goes to |
|---|---|---|
| U4 | 1, 40, 41 (GND) | `GND` |
| U4 | 2 (3V3) | `+3V3` |
| U4 | 3 (EN) | `EN` |
| U4 | 27 (IO0) | `BOOT` |
| U4 | 13 (USB_D-) | `USB_D-` |
| U4 | 14 (USB_D+) | `USB_D+` |
| U4 | 18 (IO10) | `IMU_CS` |
| U4 | 19 (IO11) | `IMU_MOSI` |
| U4 | 20 (IO12) | `IMU_SCK` |
| U4 | 21 (IO13) | `IMU_MISO` |
| U4 | 22 (IO14) | `IMU_INT` |
| U4 | 12 (IO8) | `I2C_SDA` |
| U4 | 17 (IO9) | `I2C_SCL` |
| U4 | 4 (IO4) | `M1_MCU` |
| U4 | 5 (IO5) | `M2_MCU` |
| U4 | 6 (IO6) | `M3_MCU` |
| U4 | 7 (IO7) | `M4_MCU` |
| U4 | 39 (IO1) | `VBAT_ADC` |
| U4 | 38 (IO2) | `CURR_ADC` |
| U4 | 23 (IO21) | `ESC_TELEM` |
| U4 | 8 (IO15) | `GPS_RX` |
| U4 | 9 (IO16) | `GPS_TX` |
| U4 | 10 (IO17) | `RC_RX` |
| U4 | 11 (IO18) | `RC_TX` |
| U4 | 31 (IO38) | `BUZZER` |
| U4 | 24 (IO47) | `LED_RED` |
| U4 | 25 (IO48) | `LED_BLUE` |
| U4 | 37 (TXD0) | `UART0_TX` |
| U4 | 36 (RXD0) | `UART0_RX` |
| C12 | 1 | `+3V3` |
| C12 | 2 | `GND` |
| C13 | 1 | `+3V3` |
| C13 | 2 | `GND` |
| C14 | 1 | `EN` |
| C14 | 2 | `GND` |
| R3 | 1 | `+3V3` |
| R3 | 2 | `EN` |
| R4 | 1 | `+3V3` |
| R4 | 2 | `BOOT` |
| SW1 | 1 (1) | `EN` |
| SW1 | 2 (2) | `GND` |
| SW2 | 1 (1) | `BOOT` |
| SW2 | 2 (2) | `GND` |
| TP1 | 1 (1) | `UART0_TX` |
| TP2 | 1 (1) | `UART0_RX` |
<!-- end -->

Put **Q** on every unused pin.

## On the board

![processor on the board](images/block_processor.png)

- **The antenna hangs over the top edge.** Metal near an antenna ruins it, even the copper sheets inside the board. The module's drawing shows a "keep-out" area. Here all of it lies *outside* the board, which is the best place for it.
- C13, C14, R3, C12 stand in a row beside the pins they serve, at the upper left, where 3.3 V and EN are.
- The buttons are on the right, where a finger can reach them.

Next: [7. Motion sensor](07-motion-sensor.md)
