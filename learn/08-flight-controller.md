# Lesson 8: What a flight controller does

A quadcopter cannot fly by itself. Four motors are never exactly equal, so it would flip over at once. A computer has to correct it hundreds or thousands of times per second.

## The loop

1. **Measure.** The gyroscope reports how fast the drone is turning. The accelerometer shows which way is down.
2. **Compare** with what the pilot wants.
3. **Correct** by speeding up some motors and slowing others.
4. Repeat.

## The correction: PID

For each axis, the correction is a sum of three parts:

- **P**: in proportion to the present error
- **I**: in proportion to errors built up over time, such as a constant side wind
- **D**: opposing fast change, which stops it overshooting

## How the board serves this

- The motion sensor has a private, fast connection and an interrupt wire that says "new data".
- It sits near the centre, so that turning does not look like movement.
- Digital motor commands leave through four pins next to one another.
- The barometer helps to hold height, and GPS helps to hold position.

## Not included

This project is the hardware. Firmware still has to be written or adapted.

Next: [Exercises](09-exercises.md)
