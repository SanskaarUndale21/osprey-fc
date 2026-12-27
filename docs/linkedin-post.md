# LinkedIn post, part 1: the flight controller

Post this one first. [Part 2 is about the ESC](https://github.com/SanskaarUndale21/osprey-esc/blob/main/docs/linkedin-post.md).

**How to post:** press the copy button on the box below, paste it into LinkedIn, and attach the video [`osprey_fc.mp4`](video/osprey_fc.mp4) (download it first).

```text
A drone is not one machine. It is a small ecosystem of boards that have to trust each other.

I wanted to understand that ecosystem from the inside. So instead of buying the electronics, I started designing them.

Part 1: the brain.

Every drone has a flight controller. It feels the tilt, compares it with what the pilot wants, and corrects the speed of four motors, again and again, many times per second. Without it, a quadcopter flips over almost at once.

Meet Osprey FC, my open-source flight controller:

🔹 ESP32-S3 processor, two cores at 240 MHz, with WiFi and Bluetooth
🔹 Gyroscope and accelerometer on their own fast bus
🔹 Barometer for height
🔹 Runs from a 2S to 4S battery or USB-C
🔹 Plugs for receiver, GPS, buzzer and a 4-in-1 motor controller
🔹 67 parts on a 45 x 44.5 mm, four-layer board, with a 3D-printable case

What surprised me: the hard part is not connecting the pins. It is deciding where things go.

▪️ The antenna hangs over the edge, because copper near it weakens the radio.
▪️ The motion sensor sits near the centre, away from the noisy power coils.
▪️ One whole layer is nothing but ground, because every signal needs a clean way back.

The board is described in code and checked automatically on every change: electrical rules, design rules, and 23 checks of its own. Current result: 0 errors.

And because I know how confusing the first PCB feels, the repo includes a free KiCad course in simple words. 34 lessons, from "what is a PCB?" to this complete board. By mouse, no coding needed.

To be honest about where it stands: the design is finished, but it has not been built or flown yet, and the firmware is still to come. If you design hardware, I would love your review before I order the first one.

🎥 The video shows the board in 3D, then the schematic, the routing and all four layers.

🔗 Project: https://github.com/SanskaarUndale21/osprey-fc
📚 Free course: https://github.com/SanskaarUndale21/osprey-fc/tree/main/learn

But a brain cannot spin a propeller. In part 2: the muscle, a board that has to switch 40 amps without burning itself.

What would you check first on this board?

#PCBDesign #KiCad #Drones #EmbeddedSystems #OpenSourceHardware #ESP32 #Electronics
```
