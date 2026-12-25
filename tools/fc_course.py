#!/usr/bin/env python3
"""Material for learn/build-fc, all taken from the real design so the lessons cannot drift from it.

fc_course.py            rewrite the step boards, the pictures and the tables inside the lessons
fc_course.py --check    only compare the tables and step boards with the design (used by make check)
Run from the repository root with KiCad's Python."""
import glob
import json
import math
import os
import re
import shutil
import sys

import pcbnew

sys.path.insert(0, "generator")
from design import PARTS  # noqa: E402
from make_schematic import symbol  # noqa: E402
from placement import WIDE  # noqa: E402

COURSE, HW = "learn/build-fc", "hardware/osprey_fc"
IMG, STEPS = f"{COURSE}/images", f"{COURSE}/steps"
MM = pcbnew.ToMM
full = lambda n: n if n in ("GND", "+5V", "+3V3") else "/" + n  # noqa: E731
FIXED = ["H1", "H2", "H3", "H4", "U4", "J1", "J2", "J3", "J4", "J5"]
POWER = {full(n) for n in WIDE} | {"GND", "+3V3", "/BST5", "/BST3"}
STAGES = ["1-imported", "2-fixed-parts", "3-placed", "4-power-routed", "5-signals-routed"]

BLOCKS = {  # name: (parts, nets to colour, show the whole board)
    "usb": ("J1 U1 R1 R2 R19", "VBUS CC1 CC2 USB_D+ USB_D-", False),
    "power_input": ("J2 D1 D2 D3 R7 R8 C20", "VBAT VIN VBUS VBAT_ADC", True),
    "supply_5v": ("U2 C1 C2 C3 L1 C4 C5", "VIN SW5 BST5 +5V", False),
    "supply_3v3": ("U3 C6 C7 C8 L2 C9 C10", "VIN SW3 BST3 +3V3", False),
    "processor": ("U4 C12 C13 C14 R3 R4 SW1 SW2 TP1 TP2", "EN BOOT UART0_TX UART0_RX +3V3", True),
    "motion": ("U5 C15 C16 C17", "IMU_CS IMU_MOSI IMU_SCK IMU_MISO IMU_INT +3V3", False),
    "height": ("U6 C18 R5 R6", "I2C_SDA I2C_SCL +3V3", False),
    "motors": ("J2 R9 R10 R11 R12 R13 C21", "M1 M2 M3 M4 M1_MCU M2_MCU M3_MCU M4_MCU CURR CURR_ADC ESC_TELEM", True),
    "receiver_gps": ("J3 J4", "RC_RX RC_TX GPS_RX GPS_TX I2C_SDA I2C_SCL +5V", True),
    "buzzer_lights": ("J5 Q1 D4 R14 R15 R16 R17 R18 D5 D6 D7", "BUZ- BUZ_G BUZZER LED_BLUE LED_RED LED_G_A LED_B_A LED_R_A", False),
}


# ------------------------------------------------------------------ tables in the lessons
def order(ref):
    return re.sub(r"\d", "", ref), int(re.sub(r"\D", "", ref))


def table_parts(refs):
    rows = ["| Part | Search for | Value | Footprint |", "|---|---|---|---|"]
    for r in refs:
        p = PARTS[r]
        rows.append(f"| {r} | `{p['lib'].split(':')[1]}` | {p['value']} | `{p['fp'].split(':')[1]}` |")
    return rows


def table_wires(refs):
    rows = ["| Part | Pin | Goes to |", "|---|---|---|"]
    for r in refs:
        pins, by_net = symbol(PARTS[r]["lib"])[1], {}
        for n, net in PARTS[r]["nets"].items():
            by_net.setdefault(net, []).append(n)
        for net, ns in by_net.items():
            names = dict.fromkeys(pins[n][0] for n in ns if n in pins and pins[n][0] not in ("~", "") and not pins[n][0].startswith("Pin_"))
            hint = f" ({', '.join(names)})" if names and "Pin" not in " ".join(names) else ""
            rows.append(f"| {r} | {', '.join(ns)}{hint} | `{net}` |")
    return rows


def table_places(refs):
    board = pcbnew.LoadBoard(HW + ".kicad_pcb")
    rows = ["| Part | X | Y | Turn |", "|---|---|---|---|"]
    for r in refs:
        f = board.FindFootprintByReference(r)
        q = f.GetPosition()
        rows.append(f"| {r} | {MM(q.x):.2f} | {MM(q.y):.2f} | {f.GetOrientationDegrees() % 360:.0f} |")
    return rows


MAKE = {"parts": table_parts, "wires": table_wires, "places": table_places}


def tables(check):
    stale, named = [], set()
    for path in sorted(glob.glob(f"{COURSE}/*.md")):
        old = open(path, encoding="utf8").read()

        def fill(m):
            refs = sorted(PARTS, key=order) if m[2] == "all" else m[2].split()
            if m[1] == "parts":
                named.update(refs)
            return f"<!-- {m[1]}: {m[2]} -->\n" + "\n".join(MAKE[m[1]](refs)) + "\n<!-- end -->"
        new = re.sub(r"<!-- (parts|wires|places): (.+?) -->\n.*?<!-- end -->", fill, old, flags=re.S)
        if new != old:
            stale.append(path)
            if not check:
                open(path, "w", encoding="utf8").write(new)
    return stale, sorted(set(PARTS) - named, key=order)


# ------------------------------------------------------------------ step boards
def park(board, refs):
    """Leave parts beside the board, one row per block, the way a freshly imported design is sorted out."""
    x, y, tall, last = 135.0, 25.0, 0.0, None
    for r in refs:
        f = board.FindFootprintByReference(r)
        f.SetOrientationDegrees(0)
        b = f.GetBoundingBox(False)
        w, h = MM(b.GetWidth()) + 1.5, MM(b.GetHeight()) + 2.2
        if x + w > 200 or PARTS[r]["section"] != last:
            x, y, tall = 135.0, y + tall, 0.0
        last = PARTS[r]["section"]
        f.Move(pcbnew.VECTOR2I(pcbnew.FromMM(x) - b.GetLeft(), pcbnew.FromMM(y) - b.GetTop()))
        x, tall = x + w, max(tall, h)


def stage(name):
    board, k = pcbnew.LoadBoard(HW + ".kicad_pcb"), int(name[0])
    ends = {(t.GetNetname(), p.x, p.y) for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T for p in (t.GetStart(), t.GetEnd())}
    for t in list(board.GetTracks()):
        q = t.GetPosition()
        stitching = t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND" and ("GND", q.x, q.y) not in ends
        if k < 4 or stitching or (k == 4 and t.GetNetname() not in POWER):
            board.Delete(t)
    for z in list(board.Zones()):
        outer_ground = z.GetNetname() == "GND" and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)
        if k < 4 or outer_ground:
            board.Delete(z)
    if k < 4:
        for d in list(board.GetDrawings()):
            if k == 1 or d.GetLayer() != pcbnew.Edge_Cuts:
                board.Delete(d)
    if k < 3:
        park(board, [r for r in PARTS if k == 1 or r not in FIXED])
    d = f"{STEPS}/{name}"
    os.makedirs(d, exist_ok=True)
    if k >= 4:
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(f"{d}/osprey_fc.kicad_pcb", board)
    for src in (HW + ".kicad_sch", HW + ".kicad_pro", "hardware/sym-lib-table", "hardware/fp-lib-table"):
        shutil.copy(src, d)


def check_stages():
    """Each step must hold the same schematic, the same parts on the same nets, and no copper the real board lacks."""
    real, bad = pcbnew.LoadBoard(HW + ".kicad_pcb"), []
    pads = lambda b: {(f.GetReference(), p.GetNumber(), p.GetNetname()) for f in b.GetFootprints() for p in f.Pads()}  # noqa: E731
    where = lambda b: {f.GetReference(): (f.GetPosition().x, f.GetPosition().y, f.GetOrientationDegrees() % 360) for f in b.GetFootprints()}  # noqa: E731
    copper = lambda b: {(t.GetNetname(), t.GetLayer(), t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) for t in b.GetTracks()}  # noqa: E731
    for name in STAGES:
        d, k = f"{STEPS}/{name}", int(name[0])
        b = pcbnew.LoadBoard(f"{d}/osprey_fc.kicad_pcb")
        same = open(f"{d}/osprey_fc.kicad_sch").read() == open(HW + ".kicad_sch").read()
        nets = lambda f: json.load(open(f))["net_settings"]["classes"]  # noqa: E731
        same = same and nets(f"{d}/osprey_fc.kicad_pro") == nets(HW + ".kicad_pro")
        at, goal = where(b), where(real)
        placed = [r for r in PARTS if k > 2 or (k == 2 and r in FIXED)]
        if not (same and pads(b) == pads(real) and all(at[r] == goal[r] for r in placed) and copper(b) <= copper(real)):
            bad.append(name)
    return bad


# ------------------------------------------------------------------ pictures
def pictures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon

    ink, soft, front, back, faint, part = "#1f2933", "#5b6770", "#c4632d", "#2f62a8", "#dcdcd4", "#f6d9a8"
    plt.rcParams.update({"font.size": 11.5, "text.color": ink})
    board = pcbnew.LoadBoard(HW + ".kicad_pcb")
    os.makedirs(IMG, exist_ok=True)
    feet = {f.GetReference(): f for f in board.GetFootprints()}
    box = board.GetBoardEdgesBoundingBox()
    edge = [MM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())]

    def rings(poly):
        return [[(MM(o.CPoint(i).x), MM(o.CPoint(i).y)) for i in range(o.PointCount())] for o in (poly.Outline(j) for j in range(poly.OutlineCount()))]

    def outline(a):
        for d in board.GetDrawings():
            if d.GetLayer() == pcbnew.Edge_Cuts:
                s, e = d.GetStart(), d.GetEnd()
                pts = [(MM(s.x), MM(s.y)), (MM(e.x), MM(e.y))]
                if d.GetShape() == pcbnew.SHAPE_T_ARC:
                    c, r, t0 = d.GetCenter(), MM(d.GetRadius()), d.GetArcAngleStart().AsRadians()
                    pts = [(MM(c.x) + r * math.cos(t0 + d.GetArcAngle().AsRadians() * i / 12), MM(c.y) + r * math.sin(t0 + d.GetArcAngle().AsRadians() * i / 12)) for i in range(13)]
                a.plot(*zip(*pts), color=ink, lw=1.5, zorder=1)

    def frame(a, x0, y0, x1, y1):
        a.set_xlim(x0, x1)
        a.set_ylim(y1, y0)
        a.set_aspect("equal")
        a.axis("off")

    def pads(a, refs, colour, z=3, nets=None):
        for r in refs:
            for p in feet[r].Pads():
                on = nets is None or p.GetNetname() in nets
                for ring in rings(p.GetEffectivePolygon(pcbnew.F_Cu)):
                    a.add_patch(Polygon(ring, fc=colour if on else "#b9bbb4", ec="none", zorder=z))

    def bodies(a, refs, colour, z=2, alpha=1.0):
        for r in refs:
            for ring in rings(feet[r].GetCourtyard(pcbnew.F_CrtYd)):
                a.add_patch(Polygon(ring, fc=colour, ec=soft, lw=0.6, zorder=z, alpha=alpha))

    def tracks(a, test, k, colour=None, z=4):
        for t in board.GetTracks():
            if not test(t):
                continue
            s, e = t.GetStart(), t.GetEnd()
            if t.Type() == pcbnew.PCB_VIA_T:
                a.plot(MM(s.x), MM(s.y), "o", ms=max(2.2, 0.5 * k), color="white", mec=colour or ink, mew=1, zorder=z + 2)
                continue
            top = t.GetLayer() == pcbnew.F_Cu
            a.plot([MM(s.x), MM(e.x)], [MM(s.y), MM(e.y)], color=colour or (front if top else back), lw=max(0.8, MM(t.GetWidth()) * k),
                   solid_capstyle="round", zorder=z + (0.5 if top else 0))

    def pours(a, nets, colour, z=2.5):
        for zo in board.Zones():
            if zo.GetNetname() in nets and zo.GetLayer() == pcbnew.F_Cu and zo.GetNetname() != "GND":
                for ring in rings(zo.GetFilledPolysList(pcbnew.F_Cu)):
                    a.add_patch(Polygon(ring, fc=colour, ec="none", alpha=0.45, zorder=z))

    def legend(fig, text="Orange: wire on the top. Blue: wire on the bottom. White dots: vias."):
        fig.text(0.02, 0.005, text, color=soft, fontsize=10.5, va="bottom")

    def save(fig, name):
        fig.savefig(f"{IMG}/{name}.png", dpi=105, facecolor="white", bbox_inches="tight", pad_inches=0.12)
        plt.close(fig)

    for name, (refs, nets, whole) in BLOCKS.items():
        refs, nets = refs.split(), {full(n) for n in nets.split()}
        if whole:
            x0, y0, x1, y1 = edge[0] - 1, edge[1] - 5.8, edge[2] + 1, edge[3] + 1
        else:
            bs = [feet[r].GetBoundingBox(False) for r in refs]
            x0, x1 = min(MM(b.GetLeft()) for b in bs) - 2, max(MM(b.GetRight()) for b in bs) + 2
            y0, y1 = min(MM(b.GetTop()) for b in bs) - 2, max(MM(b.GetBottom()) for b in bs) + 2
        size = 8.6
        w, h = (size, size * (y1 - y0) / (x1 - x0)) if x1 - x0 > y1 - y0 else (size * (x1 - x0) / (y1 - y0), size)
        fig = plt.figure(figsize=(w, h))
        a = fig.add_axes([0, 0.045, 1, 0.955])
        k = w * 72 / (x1 - x0)
        frame(a, x0, y0, x1, y1)
        outline(a)
        others = [r for r in feet if r not in refs]
        bodies(a, others, "#f4f4f0", 1.5)
        pads(a, others, "#c9cac3", 1.8)
        bodies(a, refs, part, 2)
        pours(a, nets, front)
        pads(a, refs, "#8a4a22", 3, nets)
        tracks(a, lambda t: t.GetNetname() in nets, k)
        for r in refs:
            q = feet[r].GetCourtyard(pcbnew.F_CrtYd).BBox().GetCenter()
            a.text(MM(q.x), MM(q.y), r, ha="center", va="center", fontsize=9 if whole and r[0] in "RC" else 11, fontweight="bold", zorder=9,
                   bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))
        legend(fig)
        save(fig, f"block_{name}")

    # the order in which parts are placed
    groups = [("1  Cannot move: holes and plugs", "#7a4fa3", ["H1", "H2", "H3", "H4", "J1", "J2", "J3", "J4", "J5"]), ("2  Processor, antenna over the edge", "#2f62a8", ["U4"]),
              ("3  Supplies, each one tight group", "#c4632d", "U2 C1 C2 C3 L1 C4 C5 U3 C6 C7 C8 L2 C9 C10 D1 D2 D3".split()),
              ("4  Sensors, calm middle", "#2e7d4f", "U5 C15 C16 C17 U6 C18 R5 R6".split())]
    rest = [r for r in feet if not any(r in g[2] for g in groups)]
    groups.append(("5  Small helpers, beside their pin or plug", "#c08a1e", rest))
    fig, a = plt.subplots(figsize=(11.5, 7.6))
    frame(a, edge[0] - 1, edge[1] - 6, edge[2] + 26, edge[3] + 1)
    outline(a)
    for i, (label, c, refs) in enumerate(groups):
        bodies(a, refs, c, 2)
        for r in refs:
            if r[0] in "UJLHD" and not (r[0] == "D" and int(r[1:]) > 3):
                q = feet[r].GetCourtyard(pcbnew.F_CrtYd).BBox().GetCenter()
                a.text(MM(q.x), MM(q.y), r, color="white", ha="center", va="center", fontweight="bold", fontsize=10, zorder=5)
        y = edge[1] + 6 + i * 6
        a.add_patch(Polygon([(edge[2] + 2.5, y - 1.2), (edge[2] + 4.9, y - 1.2), (edge[2] + 4.9, y + 1.2), (edge[2] + 2.5, y + 1.2)], fc=c, zorder=2))
        a.text(edge[2] + 5.8, y, label.split("  ")[0] + "  " + label.split("  ")[1].replace(": ", ":\n").replace(", ", ",\n"), va="center", fontsize=12.5, fontweight="bold")
    save(fig, "placement_order")

    # routing, one kind of wire at a time
    ends = {(t.GetNetname(), p.x, p.y) for t in board.GetTracks() if t.Type() != pcbnew.PCB_VIA_T for p in (t.GetStart(), t.GetEnd())}
    stitching = lambda t: t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == "GND" and ("GND", t.GetStart().x, t.GetStart().y) not in ends  # noqa: E731
    wide = {full(n) for n in WIDE}
    local = {"/SW5", "/SW3", "/BST5", "/BST3"}
    fast = {"/USB_D+", "/USB_D-"} | {n for n in (full(x) for x in "IMU_CS IMU_MOSI IMU_SCK IMU_MISO IMU_INT".split())}
    plane = {"GND", "+3V3"}
    views = [("1  Every GND and 3.3 V pad drops to its sheet", lambda t: t.GetNetname() in plane and not stitching(t), set()),
             ("2  The supplies: short, wide, filled", lambda t: t.GetNetname() in local, {"/VIN", "/SW5", "/SW3", "+5V", "+3V3"}),
             ("3  Main power, 0.4 mm", lambda t: t.GetNetname() in wide - local, {"/VIN", "+5V"}),
             ("4  USB and motion sensor", lambda t: t.GetNetname() in fast, set()),
             ("5  All the slow signals", lambda t: t.GetNetname() not in wide | local | fast | plane, set()),
             ("6  Ground fill, sewn with vias", stitching, set())]
    fig, ax = plt.subplots(2, 3, figsize=(14, 10))
    for a, (title, test, filled) in zip(ax.flat, views):
        frame(a, edge[0] - 0.5, edge[1] - 1, edge[2] + 0.5, edge[3] + 0.5)
        outline(a)
        pads(a, feet, "#c9cac3", 1.8)
        if title[0] == "6":
            for zo in board.Zones():
                if zo.GetNetname() == "GND" and zo.GetLayer() == pcbnew.F_Cu:
                    for ring in rings(zo.GetFilledPolysList(pcbnew.F_Cu)):
                        a.add_patch(Polygon(ring, fc="#8fbfa3", ec="none", zorder=1.2))
        pours(a, filled, front)
        tracks(a, test, 6.4)
        a.set_title(title, loc="left", fontweight="bold", fontsize=12.5)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    legend(fig)
    save(fig, "routing_order")

    # which processor pin was chosen, and where its wire has to go
    kinds = [("Motion sensor", "#2e7d4f", "IMU_CS IMU_MOSI IMU_SCK IMU_MISO IMU_INT", "U5"), ("Motors", "#c4632d", "M1_MCU M2_MCU M3_MCU M4_MCU ESC_TELEM CURR_ADC", "J2"),
             ("USB", "#7a4fa3", "USB_D+ USB_D-", "J1"), ("Receiver", "#2f62a8", "RC_RX RC_TX", "J3"), ("GPS", "#b3402a", "GPS_RX GPS_TX", "J4"),
             ("Height sensor (I2C)", "#c08a1e", "I2C_SDA I2C_SCL", "U6")]
    fig, a = plt.subplots(figsize=(11, 7.8))
    frame(a, edge[0] - 1, edge[1] - 6, edge[2] + 15, edge[3] + 1)
    outline(a)
    bodies(a, feet, "#f4f4f0", 1.5)
    pads(a, feet, "#c9cac3", 1.8)
    for i, (label, c, nets, goal) in enumerate(kinds):
        q = feet[goal].GetCourtyard(pcbnew.F_CrtYd).BBox().GetCenter()
        bodies(a, [goal], c, 2, 0.35)
        for p in feet["U4"].Pads():
            if p.GetNetname() in {full(n) for n in nets.split()}:
                s = p.GetPosition()
                a.plot([MM(s.x), MM(q.x)], [MM(s.y), MM(q.y)], color=c, lw=1.4, zorder=4)
                a.plot(MM(s.x), MM(s.y), "o", ms=6, color=c, zorder=5)
        y = edge[1] + 8 + i * 4
        a.plot([edge[2] + 2, edge[2] + 4], [y, y], color=c, lw=4)
        a.text(edge[2] + 4.8, y, label, va="center", fontsize=12.5)
    save(fig, "pin_plan")


if __name__ == "__main__":
    check = "--check" in sys.argv
    if not check:
        for s in STAGES:
            stage(s)
        pictures()
    stale, missing = tables(check)
    bad = check_stages()
    problems = ([f"old table in {p}" for p in stale] if check else []) + [f"step board {b} differs from the design" for b in bad]
    problems += [f"no lesson lists {r}" for r in missing]
    print("  [FAIL] flight controller course: " + "; ".join(problems) if problems else
          f"  [ OK ] flight controller course: {len(PARTS)} parts, {len(STAGES)} step boards match the design")
    sys.exit(bool(problems))
