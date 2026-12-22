# Lesson 4: Power supplies

The battery gives up to 16.8 V and falls as it drains. The processor needs a steady 3.3 V.

## The wasteful way

A **linear regulator** burns off the difference as heat. From 16.8 V to 3.3 V at 0.5 A, that is 13.5 x 0.5 = 6.75 watts of heat, for only 1.65 watts of useful power.

## The efficient way

A **buck converter** connects the output to the input for a moment, then disconnects it, about a million times per second. If it is connected 20% of the time, the average is 20% of the input.

An inductor and capacitors smooth the pulses into a steady voltage. The inductor's current rises while connected and falls while disconnected. That rise and fall is the **ripple**. Little is wasted.

Each converter here has a controller chip (U2, U3), an inductor (L1, L2), and capacitors before and after.

## Layout decides whether it works

During each switch, a large current changes path in billionths of a second. That creates interference in proportion to the area of the loop it flows around. So the input capacitor must sit right at the chip's pins. On this board it is less than 2 mm away.

## Two sources

Two diodes let the battery or the USB cable supply the board, without one pushing current into the other.

Next: [How chips talk](05-buses.md)
