# 10. Receiver and GPS

![receiver and GPS schematic](../../docs/images/sch_receiver_and_gps.png)

## The job

Two plugs: one for the radio that hears the pilot, one for the GPS.

## How it works

Both use **serial** (UART), the simplest conversation there is: one wire to talk, one wire to listen, no clock. Both sides agree on a speed beforehand.

## The thinking

- **RX and TX: the trap.** TX is a mouth and RX is an ear. A mouth must go to an ear. On this board the names are from **our** side: `RC_RX` is *our* ear, so the receiver's TX (its mouth) goes there. Write this rule on your schematic. *Osprey had these names the wrong way round at first, and only a comparison with the connector standard showed it.*
- **5 V for power, 3.3 V for signals.** Most receivers and GPS modules want 5 V and talk with 3.3 V. The ESP32-S3 does **not** survive 5 V on a signal pin, so check your module.
- **Why SDA and SCL on the GPS plug?** Many GPS modules have a compass inside, and it speaks I2C. The compass must be away from the motors' magnetism, so it lives up there on the GPS mast and not on our board.

## Draw it

<!-- parts: J3 J4 -->
| Part | Search for | Value | Footprint |
|---|---|---|---|
| J3 | `Conn_01x04_MountingPin` | RECEIVER | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` |
| J4 | `Conn_01x06_MountingPin` | GPS | `JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal` |
<!-- end -->

<!-- wires: J3 J4 -->
| Part | Pin | Goes to |
|---|---|---|
| J3 | 1 | `+5V` |
| J3 | 2, MP | `GND` |
| J3 | 3 | `RC_RX` |
| J3 | 4 | `RC_TX` |
| J4 | 1 | `+5V` |
| J4 | 2, MP | `GND` |
| J4 | 3 | `GPS_RX` |
| J4 | 4 | `GPS_TX` |
| J4 | 5 | `I2C_SDA` |
| J4 | 6 | `I2C_SCL` |
<!-- end -->

## On the board

![receiver and GPS on the board](images/block_receiver_gps.png)

- The receiver plug is at the bottom, the GPS plug on the right edge. All cables leave toward the outside.
- The 5 V wire is thick all the way, because it carries real current. The data wires are thin.
- The GPS wires run on the bottom, all in one direction, under the processor. Slow signals may do that.

Next: [11. Buzzer and lights](11-buzzer-lights.md)
