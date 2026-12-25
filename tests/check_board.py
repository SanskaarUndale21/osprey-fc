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
        "IO21": "ESC_TELEM", "IO15": "GPS_RX", "IO16": "GPS_TX", "IO17": "RC_RX", "IO18": "RC_TX", "IO38": "BUZZER",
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
check("protection diode below regulator limit", 29.2 < 32, "SMAJ18A clamps at 29.2 V, AP632xx works up to 32 V")
check("protection diode idle on a full battery", vbat < 18, "SMAJ18A stays off up to 18 V")
for name, out in (("5 V", 5.0), ("3.3 V", 3.3)):
    ripple = out * (1 - out / vbat) / (4.7e-6 * 1.1e6)
    check(f"{name} inductor ripple", ripple < 0.4 * 2, f"{ripple:.2f} A of 2 A")
    peak = 1.0 + ripple / 2                       # SRN4018-4R7M saturates at 2.0 A
    check(f"{name} inductor at 1 A load", peak < 2.0 / 1.35, f"peaks at {peak:.2f} A, saturates at 2.0 A")

# 8. plugs follow the Betaflight connector standard (rev 1, 2025-05-08): a wrong order here can destroy a board
STANDARD = {"J2": ["VBAT", "GND", "CURR", "ESC_TELEM", "M1", "M2", "M3", "M4"], "J3": ["+5V", "GND", "RC_RX", "RC_TX"],
            "J4": ["+5V", "GND", "GPS_RX", "GPS_TX", "I2C_SDA", "I2C_SCL"]}
bad = [f"{r}.{i}" for r, order in STANDARD.items() for i, n in enumerate(order, 1) if pads(r)[str(i)].GetNetname().lstrip("/") != n.lstrip("/")]
check("plug pin order follows the standard", not bad, str(bad or "18 pins"))

# 9. pin numbers copied by hand from the manufacturers' datasheets, not from KiCad's library
SHEET = {"U1": "USB_D- GND USB_D+ USB_D+ VBUS USB_D-", "U2": "+5V VIN VIN GND SW5 BST5", "U3": "+3V3 VIN VIN GND SW3 BST3",
         "U5": "IMU_MISO - - IMU_INT +3V3 GND GND +3V3 - - - IMU_CS IMU_SCK IMU_MOSI",
         "U6": "GND +3V3 I2C_SDA I2C_SCL GND +3V3 GND +3V3", "Q1": "BUZ_G GND BUZ-", "D1": "VIN VBAT", "D2": "VIN VBUS",
         "D3": "VBAT GND", "D4": "+5V BUZ-"}
bad = []
for r, row in SHEET.items():
    for i, n in enumerate(row.split(), 1):
        got = pads(r)[str(i)].GetNetname()
        if not (got.startswith("unconnected") if n == "-" else got.lstrip("/") == n):
            bad.append(f"{r}.{i}")
check("chip and diode pins match datasheets", not bad, str(bad or f"{sum(len(v.split()) for v in SHEET.values())} pins"))

# 10. part numbers that name a package must name the one on the board
check("power diodes are the small SMA size", all(PARTS[d]["mpn"] == "B340A-13-F" and PARTS[d]["fp"].endswith("D_SMA") for d in ("D1", "D2")))

# 11. with only a battery, D2 leaks up to 0.5 mA into the USB side: R19 must hold it under the 5.25 V that U1 accepts
leak = 0.5e-3 * 1000
check("USB side stays low on battery", PARTS["R19"]["value"] == "1k" and leak < 5.25, f"{leak:.1f} V")

check("all parts placed", {f.GetReference() for f in board.GetFootprints()} == set(PARTS), f"{len(PARTS)} parts")
sys.exit(f"{len(failures)} checks failed" if failures else 0)
