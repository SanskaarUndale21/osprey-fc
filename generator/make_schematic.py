#!/usr/bin/env python3
"""Write hardware/osprey_fc.kicad_sch from design.py (KiCad 9 format)."""
import math
import os
import re
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from design import PARTS, POWER_FLAGS, POWER_SYMBOLS, SECTIONS  # noqa: E402

SYMDIR = os.environ.get("KICAD9_SYMBOL_DIR", "/usr/share/kicad/symbols")
OUT = os.path.join(HERE, "..", "hardware")
NS = uuid.UUID("6f1b6a52-1f0e-4a57-9d2c-0d5e6d7c8b9a")
G = 1.27


def uid(*k):
    return str(uuid.uuid5(NS, "/".join(map(str, k))))


ROOT = uid("root")


# ------------------------------------------------------------------ symbol library
def block(text, i):
    depth, in_str, j = 0, False, i
    while True:
        c = text[j]
        if in_str:
            if c == "\\":
                j += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1


_files, _cache = {}, {}


def symbol(lib_id):
    """Flattened symbol text (inheritance resolved) and its pins {number: (name, type, x, y, angle)}."""
    if lib_id in _cache:
        return _cache[lib_id]
    lib, name = lib_id.split(":")
    if lib not in _files:
        _files[lib] = open(os.path.join(SYMDIR, lib + ".kicad_sym"), encoding="utf8").read()
    t = _files[lib]
    own = block(t, t.index(f'(symbol "{name}"'))
    m = re.search(r'\(extends "([^"]+)"\)', own)
    if m:
        parent = m[1]
        body = block(t, t.index(f'(symbol "{parent}"'))
        for p in re.finditer(r'\(property "([^"]+)"', own):
            new = block(own, p.start())
            q = re.search(r'\(property "' + re.escape(p[1]) + '"', body)
            if q:
                body = body.replace(block(body, q.start()), new, 1)
        body = body.replace(f'(symbol "{parent}_', f'(symbol "{name}_').replace(f'(symbol "{parent}"', f'(symbol "{name}"', 1)
    else:
        body = own
    pins = {}
    for p in re.finditer(r"\(pin (\w+) \w+", body):
        b = block(body, p.start())
        at = re.search(r"\(at ([-\d.]+) ([-\d.]+) (\d+)\)", b)
        pins[re.search(r'\(number "([^"]*)"', b)[1]] = (
            re.search(r'\(name "([^"]*)"', b)[1], p[1], float(at[1]), float(at[2]), int(at[3]))
    _cache[lib_id] = body.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1), pins
    return _cache[lib_id]


# ------------------------------------------------------------------ drawing primitives
items, used = [], {}
FONT = "(effects (font (size 1.27 1.27)){})"


def prop(name, value, x, y, hide=False, justify=None, size=1.27, ang=0):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if hide else ""
    return f'(property "{name}" "{value}" (at {x:.2f} {y:.2f} {ang}) (effects (font (size {size} {size})){j}{h}))'


def place(ref, lib_id, value, x, y, fp="", mpn="", rot=0, on_board=True, ref_at=None, val_at=None, hide_ref=False, justify=None):
    text, pins = symbol(lib_id)
    used[lib_id] = text
    power = lib_id.startswith("power:")
    ang = 90 if rot in (90, 270) and not power else 0        # keep names horizontal on rotated parts
    if rot == 90 and not power and justify == "left":
        justify = "right"                                     # KiCad mirrors the anchor for this angle
    ref_at, val_at = ref_at or (x, y - 5), val_at or (x, y + 5)
    ps = " ".join(f'(pin "{n}" (uuid "{uid(ref, "pin", n)}"))' for n in pins)
    extra = prop("MPN", mpn, x, y, hide=True) if mpn else ""
    items.append(
        f'(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (exclude_from_sim no) '
        f'(in_bom {"no" if power or ref[0] == "H" or ref[:2] == "TP" else "yes"}) (on_board yes) (dnp no) (uuid "{uid(ref)}") '
        + prop("Reference", ref, *ref_at, hide=hide_ref, justify=justify, ang=ang)
        + prop("Value", value, *val_at, justify=justify, hide=lib_id == "power:PWR_FLAG", ang=ang)
        + prop("Footprint", fp, x, y, hide=True) + prop("Datasheet", "", x, y, hide=True) + prop("Description", "", x, y, hide=True)
        + extra + ps + f'(instances (project "osprey_fc" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')


count = {"PWR": 0, "FLG": 0}


def wire(x0, y0, x1, y1):
    items.append(f"(wire (pts (xy {x0:.2f} {y0:.2f}) (xy {x1:.2f} {y1:.2f})) (stroke (width 0) (type default)) "
                 f'(uuid "{uid("w", x0, y0, x1, y1)}"))')


def label(net, x, y, direction):
    """Attach a net to a point; direction is where free space lies: l r u d."""
    if net in POWER_SYMBOLS and direction in "lr":
        ang, just = ((180, "right") if direction == "l" else (0, "left"))
        items.append(f'(global_label "{net}" (shape passive) (at {x:.2f} {y:.2f} {ang}) (effects (font (size 1.27 1.27)) '
                     f'(justify {just})) (uuid "{uid("g", net, x, y)}"))')
        return
    if net in POWER_SYMBOLS:
        count["PWR"] += 1
        up = net != "GND"
        rot = {"d": 180 if up else 0, "u": 0 if up else 180, "l": 90 if up else 270, "r": 270 if up else 90}[direction]
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[direction]
        reach = 4.6 if direction in "ud" else 5.6
        place(f"#PWR{count['PWR']:03d}", f"power:{POWER_SYMBOLS[net]}", net, x, y, rot=rot, hide_ref=True,
              val_at=(x + dx * reach, y + dy * reach))
        return
    ang, just = {"l": (180, "right"), "r": (0, "left"), "u": (90, "left"), "d": (270, "right")}[direction]
    items.append(f'(label "{net}" (at {x:.2f} {y:.2f} {ang}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) '
                 f'(uuid "{uid("l", net, x, y)}"))')


OUTWARD = {0: "l", 180: "r", 90: "d", 270: "u"}
STEP = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}


def part(ref, x, y, stub=2, rot=0, skip=(), **kw):
    """Place a part and connect every pin through a short wire to a net label."""
    p = PARTS[ref]
    x, y = round(x / G) * G, round(y / G) * G
    place(ref, p["lib"], p["value"], x, y, p["fp"], p["mpn"], rot=rot, **kw)
    done, ends = set(), []
    c, sn = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
    for n, (_, typ, px, py, ang) in symbol(p["lib"])[1].items():
        ax, ay = x + px * c - py * sn, y - (px * sn + py * c)
        net = p["nets"].get(n)
        if (round(ax, 2), round(ay, 2)) in done:
            continue
        done.add((round(ax, 2), round(ay, 2)))
        if net is None:
            if typ != "no_connect":
                items.append(f'(no_connect (at {ax:.2f} {ay:.2f}) (uuid "{uid("nc", ref, n)}"))')
            continue
        d = OUTWARD[(ang + rot) % 360]
        reach = stub + 7 if ref[0] == "J" and d in "lr" and net in POWER_SYMBOLS else stub
        bx, by = ax + STEP[d][0] * G * reach, ay + STEP[d][1] * G * reach
        wire(ax, ay, bx, by)
        if net in skip:
            continue
        # neighbouring power pins on the same net share one symbol
        near = [e for e in ends if e[0] == net and e[3] == d and net in POWER_SYMBOLS and d in "ud"
                and abs(e[1] - bx) < 2.6 and abs(e[2] - by) < 0.01]
        if near:
            wire(near[0][1], near[0][2], bx, by)
        else:
            label(net, bx, by, d)
        ends.append((net, bx, by, d))


# ------------------------------------------------------------------ page layout (A3, millimetres)
BOX = {  # section: (x, y, width, height)
    "USB-C": (13, 12, 101, 86), "Power input": (118, 12, 117, 86), "5 V supply": (239, 12, 171, 52),
    "3.3 V supply": (239, 67, 171, 52), "Processor": (13, 101, 222, 125), "Motion sensor": (239, 122, 88, 70),
    "Barometer": (330, 122, 80, 70), "Motors (4-in-1 ESC)": (13, 229, 139, 57), "Receiver and GPS": (155, 229, 80, 57),
    "Buzzer and lights": (239, 195, 128, 56), "Mounting": (370, 195, 40, 56)}
# main parts by hand, offsets from the section corner; last two numbers place the name
AT = {"J1": (32, 42, -10, -22), "U1": (78, 34, 4, -11), "U2": (32, 26, -7.5, -9), "U3": (32, 26, -7.5, -9),
      "U4": (66, 62, 14, -36), "U5": (45, 25, 6, -17), "U6": (40, 25, 8, -15), "J2": (27, 28, -1, -14),
      "J3": (24, 22, -1, -9), "J4": (60, 26, -1, -11), "J5": (25, 22, -1, -6), "Q1": (46, 30, 3.6, 2.6)}
# rows of two-terminal parts: section -> (first x, y, pitch, rotation, refs)
ROWS = {"USB-C": [(56, 68, 16, 0, ["R1", "R2", "R19"])],
        "Power input": [(12, 32, 17, 90, ["D1", "D2"]), (46, 32, 17, 270, ["D3"]), (66, 32, 17, 0, ["R7", "R8", "C20"])],
        "5 V supply": [(66, 27, 17, 0, ["C1", "C2", "C3", "L1", "C4", "C5"])],
        "3.3 V supply": [(66, 27, 17, 0, ["C6", "C7", "C8", "L2", "C9", "C10"])],
        "Processor": [(130, 34, 18, 0, ["C12", "C13", "R3", "C14", "R4"]), (134, 82, 38, 0, ["SW1", "SW2"]), (200, 78, 13, 0, ["TP1", "TP2"])],
        "Motion sensor": [(12, 54, 24, 0, ["C15", "C16", "C17"])],
        "Barometer": [(14, 50, 21, 0, ["C18", "R5", "R6"])],
        "Motors (4-in-1 ESC)": [(50, 28, 15, 0, ["R9", "R10", "R11", "R12", "R13", "C21"])],
        "Buzzer and lights": [(64, 28, 0, 270, ["D4"]), (77, 28, 9, 0, ["R14", "R15"]) , ],
        "Mounting": [(5, 24, 9, 0, ["H1", "H2", "H3", "H4"])]}

for name, (bx, by, w, h) in BOX.items():
    items.append(f"(rectangle (start {bx} {by}) (end {bx + w} {by + h}) (stroke (width 0.2) (type default) (color 120 120 120 1)) "
                 f'(fill (type none)) (uuid "{uid("box", name)}"))')
    items.append(f'(text "{name}" (exclude_from_sim no) (at {bx + 2} {by + 4} 0) (effects (font (size 2.2 2.2) (bold yes)) (justify left)) '
                 f'(uuid "{uid("t", name)}"))')
    if SECTIONS[name]:
        width = int((w - 4) / 1.25)
        lines, cur = [], ""
        for word in SECTIONS[name].split():
            if len(cur) + len(word) + 1 > width:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        lines.append(cur)
        items.append(f'(text "{chr(92) + "n"}" (exclude_from_sim no) (at 0 0 0))'.replace('"\\n"', '"' + "\\n".join(lines) + '"')
                     .replace("(at 0 0 0)", f"(at {bx + 2} {by + h - 1.5} 0) (effects (font (size 1.4 1.4) (italic yes)) (justify left bottom))")
                     [:-1] + f' (uuid "{uid("n", name)}"))')

placed = set()
for ref, (dx, dy, tx, ty) in AT.items():
    bx, by, *_ = BOX[PARTS[ref]["section"]]
    part(ref, bx + dx, by + dy, ref_at=(bx + dx + tx, by + dy + ty), val_at=(bx + dx + tx, by + dy + ty + 2.4), justify="left")
    placed.add(ref)
for sec, rows in ROWS.items():
    bx, by, *_ = BOX[sec]
    for x0, y0, pitch, rot, refs in rows:
        for i, ref in enumerate(refs):
            x, y = bx + x0 + i * pitch, by + y0
            if ref[:2] == "SW":
                kw = dict(ref_at=(x, y - 5.5), val_at=(x, y + 3))
            elif ref[0] == "H":
                kw = dict(ref_at=(x, y - 7), val_at=(x, y - 4.8))
            elif ref[:2] == "TP":
                kw = dict(ref_at=(x, y - 7), val_at=(x, y - 4.8))
            else:
                kw = dict(ref_at=(x + 2.8, y - 1.3), val_at=(x + 2.8, y + 1.3), justify="left")
            part(ref, x, y, rot=rot, **kw)
            placed.add(ref)
# LEDs with their resistors, one column each
bx, by, *_ = BOX["Buzzer and lights"]
for i, (r, d) in enumerate((("R16", "D5"), ("R17", "D6"), ("R18", "D7"))):
    x, y = round((bx + 96 + i * 11.5) / G) * G, round((by + 20) / G) * G
    mid = PARTS[d]["nets"]["2"]
    part(r, x, y, skip=(mid,), ref_at=(x + 1.8, y - 1), val_at=(x + 1.8, y + 1.2), justify="left")
    label(mid, x, y + 3.81 + 2 * G, "r")
    part(d, x, y + 2 * 3.81 + 4 * G, rot=90, skip=(mid,), ref_at=(x + 2.8, y + 12), val_at=(x + 2.8, y + 14.4), justify="left")
    placed.update((r, d))
missing = set(PARTS) - placed
assert not missing, f"not placed: {missing}"

# tell the electrical rules checker which nets are driven through passive parts
bx, by, *_ = BOX["Power input"]
for i, net in enumerate(POWER_FLAGS):
    count["FLG"] += 1
    x, y = round((bx + 12 + i * 18) / G) * G, round((by + 62) / G) * G
    place(f"#FLG{count['FLG']:02d}", "power:PWR_FLAG", "PWR_FLAG", x, y, hide_ref=True)
    wire(x, y, x, y + 2 * G)
    label(net, x, y + 2 * G, "d")

libs = "\n".join(t for t in used.values())
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "osprey_fc.kicad_sch"), "w", encoding="utf8") as f:
    f.write(f'(kicad_sch (version 20250114) (generator "osprey_generator") (generator_version "9.0") (uuid "{ROOT}") (paper "A3")\n'
            '(title_block (title "Osprey FC") (rev "A") (comment 1 "Open-source drone flight controller based on the ESP32-S3"))\n'
            f"(lib_symbols\n{libs}\n)\n" + "\n".join(items)
            + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no))\n')
print(f"{len(PARTS)} parts written")
