# 12. Checking: find it before the factory makes it

A mistake found today costs a minute. After ordering, it costs two weeks.

## 1. The rule checker

**Inspect > Design Rules Checker**, then **Run DRC**.

![drc](images/kicad_drc.png)

This is a real mistake from making this course. The button has four legs, and two of them were not joined. It looked finished. DRC did not agree.

**Violations and unconnected items must be 0.** Tick *Test for parity between PCB and schematic* if your window shows it: it finds boards that no longer match the drawing. Read warnings one by one. Accept one only if you can say why.

## 2. The checks no computer can do

DRC knows your *rules*. It does not know your *intention*. Osprey passed every automatic check and still had four mistakes, found only by reading the datasheets.

Go through this list slowly, best on another day:

**Parts**
- [ ] Every chip's pin numbers compared with its datasheet
- [ ] The exact part I will buy fits the footprint
- [ ] LEDs and diodes point the right way
- [ ] Capacitors can take more voltage than they will see

**Power**
- [ ] I can trace power from the plug to every chip, and ground back
- [ ] Thick wires where the current is
- [ ] A capacitor beside every power pin

**Ground**
- [ ] One solid piece, not cut by wires

**The outside world**
- [ ] Plug pin order matches the cable I will use
- [ ] Every plug, plus and minus is printed on the board
- [ ] Plugs can be reached, and holes are not covered

## 3. Look at it in 3D

Press **Alt+3**. Turn it around. Do parts bump into each other? Is text hidden under a part? Does the plug point outward?

## 4. Ask somebody

Someone who did not draw it sees more. Explain your board aloud, wire by wire. You will often find the mistake yourself while explaining.

Next: [ordering](13-ordering.md)
