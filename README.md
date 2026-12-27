# Osprey FC

**A drone flight controller board built around the ESP32-S3: four layers, 45 x 44.5 mm, with a 3D-printable case. The whole board is generated from code.**

[![CI](https://github.com/SanskaarUndale21/osprey-fc/actions/workflows/ci.yml/badge.svg)](https://github.com/SanskaarUndale21/osprey-fc/actions/workflows/ci.yml)

[![video: the board turning in 3D](docs/video/preview.gif)](docs/video/osprey_fc.mp4)

**[Watch the video](docs/video/osprey_fc.mp4)** (about a minute, no sound): the board in 3D, the schematic box by box, the routing wire by wire, the four layers.

![board](docs/images/board_angle.png)

## What is on it

| | |
|---|---|
| Processor | ESP32-S3-WROOM-1: two cores at 240 MHz, WiFi, Bluetooth |
| Motion sensor | IIM-42652 gyroscope and accelerometer on its own SPI bus |
| Barometer | BMP280, for height |
| Power in | 2S to 4S battery or USB-C, with a clamp against motor voltage spikes |
| Supplies | Two switching regulators, 5 V and 3.3 V |
| Motors | Four digital outputs, plus current and telemetry from a 4-in-1 speed controller |
| Other connectors | Receiver, GPS with compass, buzzer |
| Mounting | Standard 30.5 x 30.5 mm drone pattern, M3 |

## The matching motor controller

**[Osprey ESC](https://github.com/SanskaarUndale21/osprey-esc)** is the board that drives the four motors. It has the same screw pattern and the same 8-pin plug in the same order (J2 here, J3 there), so the two stack and join with one straight cable. The ESC takes a **3S or 4S** battery, while this board alone also accepts 2S.

## Status

The design is complete and passes every automated check: electrical rules, design rules with 0 errors, all 67 parts matching between schematic and board, and 23 project-specific checks. The chips' pins and ratings were also [compared with their datasheets](docs/design.md#datasheet-review-december-2026). Manufacturing files are generated.

**It has not been built or powered on, and there is no firmware yet.** Have an experienced person review it before ordering, and read [before you build one](docs/building.md).

## How it works

![blocks](docs/images/blocks.png)

New to this? Start here:

1. **[The circuit, piece by piece](docs/circuit.md)**: every part, in plain words
2. **[The four layers](docs/layers.md)**: what is inside the board
3. **[Learn PCB design in KiCad](learn/README.md)**: a full course by hand, no coding

![board map](docs/images/board_map.png)

## Schematic

![schematic](docs/images/schematic.png)

[PDF version](docs/schematic.pdf)

## Board

| Top | Bottom |
|---|---|
| ![top](docs/images/board_top.png) | ![bottom](docs/images/board_bottom.png) |

![layers](docs/images/layer_sandwich.png)

Layout choices, explained in [design notes](docs/design.md):

- The antenna hangs past the board edge, with no copper near it.
- The second layer is unbroken ground.
- The motion sensor sits near the centre, away from the regulators' coils.
- Pin names are printed on the back behind each connector. A test confirms that each label matches the pin under it.

The USB-C connector is on the board but missing from the pictures, because the library has no 3D model for it.

## Case

![case](docs/images/enclosure.png)

A tray and lid held by four M3 screws, with openings for each connector and the antenna. Sizes are set at the top of [`enclosure/case.scad`](enclosure/case.scad). Ready-to-print: [`tray.stl`](enclosure/tray.stl), [`lid.stl`](enclosure/lid.stl).

## Board as code

| File | Holds |
|---|---|
| `generator/design.py` | Every part and which net each pin joins |
| `generator/placement.py` | Where each part sits |
| `generator/make_schematic.py` | Writes the KiCad schematic |
| `generator/make_board.py` | Writes the KiCad board: planes, vias, pours, labels |
| `tests/check_board.py` | Checks that need to know what the parts are |

Signal tracks were routed with the open-source autorouter [Freerouting](https://github.com/freerouting/freerouting); its result is stored in `generator/routing.ses`. Ground and 3.3 V connections are placed by the generator.

```bash
make check     # electrical rules, design rules, 23 board checks
make fab       # Gerbers, drill files, parts list, placement file
make board     # rebuild schematic and board from the generator
make case      # printable case
```

Needs KiCad 9, and OpenSCAD for the case. The files in `hardware/` also open normally in KiCad.

## Learn

**[Learn PCB design in KiCad, from zero](learn/README.md)**: a course done entirely with the mouse. You design a small board yourself and learn the thinking behind it: why one layer is ground, why some wires are thick, what goes where, and in which order.

**[Part 2: build this whole flight controller yourself](learn/build-fc/README.md)**, block by block: USB, battery input, supplies, processor, sensors, motors, receiver, GPS, then placement, layers, routing, checks and first power-on. Board files frozen at each step let you compare or start in the middle.

![practice board](learn/images/practice_3d.png)

## License

MIT
