#!/usr/bin/env python3
"""
Checks that KiCad's own rule checkers cannot make, because they need to know what the parts are.
Run with KiCad's Python.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "generator"))
from design import PARTS  # noqa: E402
from make_board import EDGE, OFF  # noqa: E402
from make_schematic import symbol  # noqa: E402

board = pcbnew.LoadBoard(os.path.join(HERE, "..", "hardware", "osprey_fc.kicad_pcb"))
mm = pcbnew.ToMM
failures = []


def check(name, ok, detail=""):
    print(f"  [{' OK ' if ok else 'FAIL'}] {name} {detail}")
    if not ok:
        failures.append(name)


def pads(ref):
    return {p.GetNumber(): p for p in board.FindFootprintByReference(ref).Pads()}


# 1. each processor signal is on the pin the firmware will expect, found by the pin's own name
want = {"IO10": "IMU_CS", "IO11": "IMU_MOSI", "IO12": "IMU_SCK", "IO13": "IMU_MISO", "IO14": "IMU_INT", "IO8": "I2C_SDA",
        "IO9": "I2C_SCL", "IO4": "M1_MCU", "IO5": "M2_MCU", "IO6": "M3_MCU", "IO7": "M4_MCU", "IO1": "VBAT_ADC", "IO2": "CURR_ADC",
        "IO21": "ESC_TELEM", "IO15": "GPS_TX", "IO16": "GPS_RX", "IO17": "RC_TX", "IO18": "RC_RX", "IO38": "BUZZER",
        "IO47": "LED_RED", "IO48": "LED_BLUE", "USB_D-": "USB_D-", "USB_D+": "USB_D+", "EN": "EN", "IO0": "BOOT"}
names = {v[0]: k for k, v in symbol("RF_Module:ESP32-S3-WROOM-1")[1].items()}
u4 = pads("U4")
wrong = [n for n, net in want.items() if u4[names[n]].GetNetname() != "/" + net]
check("processor pin map", not wrong, str(wrong or f"{len(want)} signals"))

# 2. boot-configuration pins are left alone, and pins used by PSRAM variants are free
quiet = [n for n in ("IO3", "IO45", "IO46", "IO35", "IO36", "IO37") if not u4[names[n]].GetNetname().startswith("unconnected")]
check("strapping and PSRAM pins unused", not quiet, str(quiet or ""))

# 3. every pin name printed on the back sits behind the right pin
label = {"BAT": "/VBAT", "GND": "GND", "CUR": "/CURR", "TLM": "/ESC_TELEM", "5V": "+5V", "SDA": "/I2C_SDA", "SCL": "/I2C_SCL",
         "BZ-": "/BUZ-", "M1": "/M1", "M2": "/M2", "M3": "/M3", "M4": "/M4"}
texts = [t for t in board.GetDrawings() if isinstance(t, pcbnew.PCB_TEXT) and t.GetLayer() == pcbnew.B_SilkS]
good = 0
for ref, tx, rx in (("J2", "", ""), ("J3", "/RC_TX", "/RC_RX"), ("J4", "/GPS_TX", "/GPS_RX"), ("J5", "", "")):
    for num, pad in pads(ref).items():
        if num == "MP":
            continue
        q = pad.GetPosition()
        near = min(texts, key=lambda t: (t.GetPosition() - q).EuclideanNorm())
        expect = {**label, "TX": tx, "RX": rx}.get(near.GetText())
        good += expect == pad.GetNetname()
check("printed connector labels", good == 20, f"{good} of 20")

# 4. nothing but ground on the ground plane, and it is not cut by tracks
inner = [t for t in board.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() in (pcbnew.In1_Cu, pcbnew.In2_Cu)]
check("no tracks on the inner planes", not inner)

# 5. no copper under the antenna: it must lie entirely past the board edge
u4fp = board.FindFootprintByReference("U4")
keepout = max(mm(z.GetBoundingBox().GetBottom()) for z in u4fp.Zones())
check("antenna clear of the board", keepout <= EDGE[1] + OFF[1] + 0.01, f"keep-out ends at {keepout - OFF[1]:.2f}, edge at {EDGE[1]}")

# 6. bypass capacitors are close to the pins they serve
for ref, pin, cap in (("U5", "8", "C15"), ("U5", "5", "C17"), ("U6", "8", "C18"), ("U2", "3", "C2"), ("U3", "3", "C7"), ("U4", "2", "C13")):
    p, c = pads(ref)[pin].GetPosition(), board.FindFootprintByReference(cap).GetPosition()
    dist = mm(int((p - c).EuclideanNorm()))
    check(f"{cap} near {ref} pin {pin}", dist < 3.0, f"{dist:.1f} mm")

# 7. supply arithmetic
vbat = 16.8
check("battery divider within ADC range", vbat * 10 / 110 < 3.0, f"{vbat} V reads {vbat * 10 / 110:.2f} V")
check("protection diode below regulator limit", 29.2 < 35, "SMAJ18A clamps at 29.2 V, AP632xx rated 35 V")
for name, out in (("5 V", 5.0), ("3.3 V", 3.3)):
    ripple = out * (1 - out / vbat) / (4.7e-6 * 1.1e6)
    check(f"{name} inductor ripple", ripple < 0.4 * 2, f"{ripple:.2f} A of 2 A")

check("all parts placed", {f.GetReference() for f in board.GetFootprints()} == set(PARTS), f"{len(PARTS)} parts")
sys.exit(f"{len(failures)} checks failed" if failures else 0)
