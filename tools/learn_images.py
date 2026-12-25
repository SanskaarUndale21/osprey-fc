#!/usr/bin/env python3
"""Teaching figures for learn/. Numbers come from formulas or from the real board file. Run with KiCad's Python."""
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pcbnew
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

OUT = "learn/images"
INK, SOFT, CU, GND, PWR, BOT = "#1f2933", "#5b6770", "#c4632d", "#3b7a57", "#c08a1e", "#2f62a8"
GOOD, BAD, FR4 = "#2e7d4f", "#b3261e", "#e6dfc3"
plt.rcParams.update({"font.size": 11.5, "text.color": INK, "axes.edgecolor": SOFT, "axes.labelcolor": INK,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False})
MM = pcbnew.ToMM


def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=110, facecolor="white", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def blank(w, h, xl, yl, n=1):
    fig, ax = plt.subplots(1, n, figsize=(w, h))
    for a in np.atleast_1d(ax):
        a.set_xlim(*xl)
        a.set_ylim(*yl)
        a.set_aspect("equal")
        a.axis("off")
    return fig, ax


def arrow(a, p, q, c=INK, lw=2, style="-|>", curve=0.0):
    a.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=15, color=c, lw=lw, connectionstyle=f"arc3,rad={curve}", zorder=6))


def steps():
    names = [("1  Think", "what must it do?"), ("2  Schematic", "what joins what?"), ("3  Footprints", "how big is each part?"),
             ("4  Rules", "what can be made?"), ("5  Place", "where does it sit?"), ("6  Route", "draw the copper"),
             ("7  Check", "find the mistakes"), ("8  Order", "send the files")]
    fig, a = blank(12.5, 4.6, (0, 12.6), (0, 4.5))
    share = [1, 1, 0, 0, 2, 0, 0, 0]
    for i, (t, s) in enumerate(names):
        x, y = 0.1 + (i % 4) * 3.15, 2.7 if i < 4 else 0.4
        a.add_patch(FancyBboxPatch((x, y), 2.65, 1.35, boxstyle="round,pad=0,rounding_size=0.12", fc="#f6d9a8" if share[i] else "#dfe8f1", ec=INK, lw=1.2))
        a.text(x + 1.32, y + 0.88, t, ha="center", va="center", fontweight="bold", fontsize=14)
        a.text(x + 1.32, y + 0.42, s, ha="center", va="center", color=SOFT)
        if i % 4 < 3:
            arrow(a, (x + 2.68, y + 0.68), (x + 3.12, y + 0.68))
    arrow(a, (10.9, 2.65), (1.5, 1.8), lw=1.6, curve=0.0)
    a.text(0.1, 0.03, "Orange: where good designers spend most of their time.", color=SOFT)
    save(fig, "steps")


def widths():
    """IPC-2221: I = 0.048 dT^0.44 A^0.725 (outer layers), 0.024 inside. A in square mils."""
    w = np.linspace(0.05, 3, 300)
    fig, a = plt.subplots(figsize=(9.5, 5.2))
    for k, dt, c, ls, lab in ((0.048, 10, CU, "-", "outside layer, 10 °C warmer"), (0.024, 10, GND, "--", "inside layer, 10 °C warmer")):
        area = (w / 0.0254) * (0.035 / 0.0254)
        i = k * dt ** 0.44 * area ** 0.725
        a.plot(w, i, color=c, lw=2.4, ls=ls)
        a.text(3.03, i[-1], lab, va="center", color=INK, fontsize=11)
    f = lambda x: 0.048 * 10 ** 0.44 * ((x / 0.0254) * (0.035 / 0.0254)) ** 0.725
    for x, t, dx, dy in ((0.16, "0.16 mm: signals on this board", -0.06, 3.9), (0.4, "0.4 mm: power on this board", -0.16, 2.1)):
        a.plot(x, f(x), "o", ms=9, color=INK, zorder=5)
        a.annotate(f"{t}\nsafe up to {f(x):.1f} A", (x, f(x)), (x + dx, f(x) + dy), va="center", arrowprops=dict(arrowstyle="-", color=SOFT, relpos=(0.08, 0)))
    a.set(xlabel="track width (mm), normal 35 µm copper", ylabel="current it can carry (A)", xlim=(0, 3), ylim=(0, 6))
    a.grid(color="#e8ebee")
    save(fig, "track_width")
    print("ampacity 0.16/0.25/0.4/0.6/1.0:", [round(float(f(x)), 2) for x in (0.16, 0.25, 0.4, 0.6, 1.0)])


def pipe():
    fig, ax = blank(12, 3.7, (0, 6), (0, 3.4), 2)
    for a, w, t, s, c in ((ax[0], 1.5, "Thick: power", "Lots of current. Wide road, no traffic jam, stays cool.", CU),
                          (ax[1], 0.35, "Thin: signal", "Almost no current, only a message. Thin saves space.", BOT)):
        a.add_patch(Rectangle((0.2, 1.7 - w / 2), 5.6, w, color=c, alpha=0.85))
        n = 4 if w > 1 else 1
        for r in range(n):
            y = 1.7 + (r - (n - 1) / 2) * 0.36
            for x in np.linspace(0.7, 5.3, 7 if n > 1 else 3):
                a.add_patch(Circle((x, y), 0.09, color="white", zorder=4))
        a.text(0.2, 3.0, t, fontweight="bold", fontsize=15)
        a.text(0.2, 0.35, s, color=SOFT)
    save(fig, "thick_thin")


def return_path():
    fig, ax = blank(13, 4.7, (0, 10), (0, 6.6), 2)
    for a, split in zip(ax, (False, True)):
        a.add_patch(Rectangle((0.3, 0.8), 9.4, 4.2, color=GND, alpha=0.35))
        if split:
            a.add_patch(Rectangle((4.7, 0.8), 0.6, 3.5, color="white"))
            a.text(5, 1.1, "gap", ha="center", color=SOFT, fontsize=11)
        a.plot([1.2, 8.8], [2.2, 2.2], color=CU, lw=5, solid_capstyle="round")
        a.add_patch(Circle((1.2, 2.2), 0.22, color=INK, zorder=5))
        a.add_patch(Circle((8.8, 2.2), 0.22, color=INK, zorder=5))
        path = [(8.8, 1.9), (1.2, 1.9)] if not split else [(8.8, 2.55), (5.6, 2.75), (5.45, 4.65), (4.55, 4.65), (4.4, 2.75), (1.2, 2.55)]
        for p, q in zip(path, path[1:]):
            a.plot(*zip(p, q), color="white", lw=2.6, ls=(0, (3, 2)), zorder=4)
        a.set_title("Unbroken ground" if not split else "Ground with a gap", loc="left", fontweight="bold", color=BAD if split else GOOD, fontsize=14)
        a.text(0.3, 5.4, "The way back hides right under the wire." if not split else "The way back must walk around. Big loop = antenna.", color=SOFT)
    a = ax[0]
    a.text(1.0, 0.15, "copper colour: signal going out     white dashes: current coming back", color=SOFT, fontsize=11)
    save(fig, "return_path")


def stackup():
    fig, a = blank(12.5, 5.6, (0, 14), (0, 6.3))
    # not to scale vertically: copper is drawn thicker than life
    rows = [("1  Top", "parts + signals", CU, 5.0), ("2  GND", "solid ground", GND, 4.05), ("3  PWR", "solid 3.3 V", PWR, 1.75), ("4  Bottom", "signals", BOT, 0.8)]
    a.add_patch(Rectangle((2.5, 0.8), 7.5, 4.5, color=FR4))
    for n, s, c, y in rows:
        a.text(2.3, y + 0.15, n, ha="right", va="center", fontweight="bold")
        a.text(10.2, y + 0.15, s, va="center", color=SOFT)
        if n[0] in "14":
            for x, w in ((2.6, 0.7), (3.7, 0.35), (4.45, 0.35), (6.5, 0.9), (8.9, 0.9)):
                a.add_patch(Rectangle((x, y), w, 0.3, color=c))
        else:
            a.add_patch(Rectangle((2.5, y), 7.5, 0.3, color=c))
    def via(x, joins, c):
        for _, _, _, y in rows[1:3]:
            a.add_patch(Rectangle((x - 0.32, y - 0.02), 0.64, 0.34, color=FR4))
        a.add_patch(Rectangle((x - 0.17, 0.8), 0.34, 4.5, color=c, zorder=3))
        a.add_patch(Rectangle((x - 0.08, 0.8), 0.16, 4.5, color="white", zorder=4))
        for i in joins:
            _, _, col, y = rows[i]
            a.add_patch(Rectangle((x - 0.35, y), 0.7, 0.3, color=col, zorder=3))
            a.add_patch(Rectangle((x - 0.08, y - 0.02), 0.16, 0.34, color="white", zorder=4))
    via(5.6, (0, 1, 3), GND)
    via(8.1, (0, 2, 3), PWR)
    a.text(5.6, 5.55, "ground via", ha="center", fontsize=11)
    a.text(8.1, 5.55, "3.3 V via", ha="center", fontsize=11)
    a.text(6.25, 0.25, "Side view. Copper is drawn much thicker than real: the board is 1.6 mm, the copper only 0.035 mm or less.", ha="center", color=SOFT, fontsize=11)
    save(fig, "stackup")


def layer_choice():
    opts = [("Signal\nSignal\nGND\n3.3 V", "Layer 1 is far from ground", BAD), ("Signal\nGND\nSignal\n3.3 V", "Wires cut up the inside", BAD),
            ("Signal\nGND\n3.3 V\nSignal", "Our choice", GOOD), ("Signal\nGND\nGND\nSignal", "Also great: 3.3 V by thick wires", GOOD)]
    col = {"Signal": CU, "GND": GND, "3.3 V": PWR}
    fig, ax = blank(13, 3.9, (0, 4), (0, 4.6), 4)
    for a, (o, note, c) in zip(ax, opts):
        for i, l in enumerate(o.split("\n")):
            a.add_patch(Rectangle((0.2, 3.5 - i * 0.85), 3.6, 0.62, color=col[l]))
            a.text(2, 3.81 - i * 0.85, l, ha="center", va="center", color="white", fontweight="bold")
        a.text(2, 0.3, ("✓  " if c == GOOD else "✗  ") + note, ha="center", color=c, fontweight="bold", fontsize=11, family="DejaVu Sans")
    save(fig, "layer_choice")


def corners():
    fig, ax = blank(12, 3.6, (0, 5), (0, 4.4), 4)
    shapes = [([(0.5, 1), (3.8, 1), (3.8, 3.4)], "90° corner", "works, looks untidy", SOFT), ([(0.5, 1), (2.8, 1), (3.8, 2), (3.8, 3.4)], "45° corners", "normal choice", GOOD),
              ([(0.5, 1), (3.8, 1), (1.4, 3.2)], "Sharp corner", "avoid", BAD), ([(0.5, 1), (0.5, 1)], "Neck-down", "wide, then narrow at the pin", GOOD)]
    for a, (p, t, s, c) in zip(ax, shapes):
        if t == "Neck-down":
            a.add_patch(Polygon([(0.4, 1.3), (2.6, 1.3), (2.9, 1.65), (4.2, 1.65), (4.2, 2.05), (2.9, 2.05), (2.6, 2.4), (0.4, 2.4)], color=CU))
            a.add_patch(Rectangle((3.6, 1.6), 0.9, 0.5, color=INK))
        else:
            a.plot(*zip(*p), color=CU, lw=13, solid_joinstyle="miter", solid_capstyle="butt")
        a.text(0.4, 4.0, t, fontweight="bold")
        a.text(0.4, 0.15, s, color=c, fontweight="bold")
    save(fig, "corners")


def decoupling():
    fig, ax = blank(12.5, 4.2, (0, 10), (0, 6), 2)
    for a, far in zip(ax, (False, True)):
        a.add_patch(Rectangle((1, 1.5), 2.6, 2.8, color=INK))
        a.text(2.3, 2.9, "chip", color="white", ha="center", va="center", fontweight="bold")
        for y in (2.0, 3.8):
            a.add_patch(Rectangle((3.6, y - 0.15), 0.5, 0.3, color="#9aa5ae"))
        x = 8.2 if far else 4.9
        a.plot([4.0, x], [3.8, 3.8], color=CU, lw=4)
        a.plot([4.0, x], [2.0, 2.0], color=GND, lw=4)
        a.add_patch(Rectangle((x - 0.3, 1.8), 0.6, 0.55, color="#9aa5ae"))
        a.add_patch(Rectangle((x - 0.3, 3.45), 0.6, 0.55, color="#9aa5ae"))
        a.add_patch(Rectangle((x - 0.3, 2.35), 0.6, 1.1, color="#a9784f"))
        a.add_patch(Rectangle((4.1, 2.1), x - 4.4, 1.6, color=BAD if far else GOOD, alpha=0.15))
        a.set_title("Far away" if far else "Right beside the pins", loc="left", fontweight="bold", color=BAD if far else GOOD, fontsize=14)
        a.text(0.9, 0.6, "Big loop: the help arrives late." if far else "Small loop: instant help.", color=SOFT)
    save(fig, "decoupling")


def thermal():
    fig, ax = blank(11.5, 4.2, (-3, 3), (-3.2, 3), 2)
    for a, solid in zip(ax, (True, False)):
        a.add_patch(Rectangle((-2.7, -2.5), 5.4, 5, color=GND, alpha=0.75))
        if not solid:
            a.add_patch(Circle((0, 0), 1.35, color="white"))
            for ang in (0, 90):
                w, h = (3, 0.42) if ang == 0 else (0.42, 3)
                a.add_patch(Rectangle((-w / 2, -h / 2), w, h, color=GND, alpha=0.75, lw=0))
        a.add_patch(Circle((0, 0), 0.95, color=CU, zorder=3))
        a.add_patch(Circle((0, 0), 0.42, color="white", zorder=4))
        a.set_title("Solid joint" if solid else "Thermal relief", loc="left", fontweight="bold", fontsize=14)
        a.text(-2.7, -3.05, "Strong, but steals the iron's heat" if solid else "Four thin bridges: easy to solder", color=SOFT)
    save(fig, "thermal_relief")


def load(path="hardware/osprey_fc.kicad_pcb"):
    return pcbnew.LoadBoard(path)


def draw(a, b, box, style, layer=pcbnew.F_Cu, pads=True, zones=()):
    """Draw real tracks and pads. style(net, width) -> colour or None."""
    for z in b.Zones():
        c = dict(zones).get(z.GetNetname())
        if c and z.IsOnLayer(layer) and z.GetAssignedPriority() > 0:
            p = z.GetFilledPolysList(layer)
            for i in range(p.OutlineCount()):
                o = p.Outline(i)
                a.add_patch(Polygon([(MM(o.CPoint(k).x) - 100, MM(o.CPoint(k).y) - 100) for k in range(o.PointCount())], color=c, lw=0, zorder=2))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            continue
        w = MM(t.GetWidth())
        c = style(t.GetNetname(), w)
        if c is None or not t.IsOnLayer(layer):
            continue
        p, q = [np.array((MM(v.x) - 100, MM(v.y) - 100)) for v in (t.GetStart(), t.GetEnd())]
        d = q - p
        n = np.linalg.norm(d)
        u = np.array((-d[1], d[0])) / n * w / 2 if n else np.array((w / 2, 0))
        a.add_patch(Polygon([p + u, q + u, q - u, p - u], color=c, lw=0, zorder=3))
        for v in (p, q):
            a.add_patch(Circle(v, w / 2, color=c, lw=0, zorder=3))
    if pads:
        for q in b.GetPads():
            if q.IsOnLayer(layer):
                bb = q.GetBoundingBox()
                c = style(q.GetNetname(), 9) if q.GetNetname() in dict(zones) else None
                a.add_patch(Rectangle((MM(bb.GetLeft()) - 100, MM(bb.GetTop()) - 100), MM(bb.GetWidth()), MM(bb.GetHeight()), color=c or "#b9c1c7", lw=0, zorder=2.5 if not c else 3))
    a.set_xlim(box[0], box[2])
    a.set_ylim(box[3], box[1])
    a.set_aspect("equal")
    a.axis("off")


def real_widths(b):
    fig, a = plt.subplots(figsize=(9.5, 9.2))
    a.add_patch(FancyBboxPatch((-22.5, -20.5), 45, 44.5, boxstyle="round,pad=0,rounding_size=3", fc="#f4f6f3", ec=SOFT))
    planes = ("GND", "+3V3")
    draw(a, b, (-23, -21, 23, 24.5), lambda n, w: None if n in planes else (CU if w >= 0.4 else BOT))
    a.set_title("Real top-layer wires on Osprey FC", loc="left", fontweight="bold", fontsize=14)
    a.plot([], [], color=CU, lw=6, label="0.4 mm: battery, 5 V, USB power")
    a.plot([], [], color=BOT, lw=2.5, label="0.16 mm: signals")
    a.legend(loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.06), fontsize=12)
    save(fig, "real_widths")


def buck(b):
    fig, a = plt.subplots(figsize=(10.5, 8.2))
    col = {"/VIN": BAD, "/SW5": PWR, "+5V": CU}
    draw(a, b, (-22.2, -0.6, -8.4, 11), lambda n, w: col.get(n), zones=tuple(col.items()))
    names = {"U2": "U2", "L1": "L1 coil", "C1": "C1", "C2": "C2", "C3": "C3", "C4": "C4", "C5": "C5"}
    for r, t in names.items():
        f = b.FindFootprintByReference(r)
        q = f.GetPosition()
        a.text(MM(q.x) - 100, MM(q.y) - 100, t, ha="center", va="center", fontweight="bold", fontsize=12, zorder=9,
               bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=INK, lw=0.8))
    for c, t in ((BAD, "power in (VIN)"), (PWR, "switching wire (SW): noisy, kept tiny"), (CU, "5 V out")):
        a.plot([], [], color=c, lw=8, label=t)
    a.legend(loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.07), fontsize=11.5)
    a.set_title("The real 5 V supply, zoomed in", loc="left", fontweight="bold", fontsize=14)
    save(fig, "buck_layout")


def usb(b):
    fig, a = plt.subplots(figsize=(9.5, 7))
    draw(a, b, (-19.5, -11.6, -6.5, -0.8), lambda n, w: {"/USB_D+": CU, "/USB_D-": BOT}.get(n))
    length = {n: sum(MM(t.GetLength()) for t in b.GetTracks() if t.GetNetname() == n and t.Type() != pcbnew.PCB_VIA_T) for n in ("/USB_D+", "/USB_D-")}
    a.plot([], [], color=CU, lw=5, label=f"D+  {length['/USB_D+']:.0f} mm of copper")
    a.plot([], [], color=BOT, lw=5, label=f"D−  {length['/USB_D-']:.0f} mm of copper")
    a.legend(loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.09), fontsize=12)
    a.set_title("What the autorouter did to the USB pair", loc="left", fontweight="bold", fontsize=14)
    save(fig, "usb_pair")
    print("usb", length)


def placement():
    fig, ax = blank(12.8, 5, (0, 10), (0, 7.4), 2)
    blocks = {"plug": (0.9, 1.4), "supply": (1.7, 1.5), "chip": (2.1, 2.1), "sensor": (1.2, 1.2), "out": (0.9, 1.6)}
    good = {"plug": (0.2, 2.6), "supply": (2.0, 2.55), "chip": (4.8, 2.2), "sensor": (5.3, 5.1), "out": (8.8, 2.5)}
    bad = {"plug": (6.2, 0.4), "supply": (0.6, 4.7), "chip": (6.9, 4.4), "sensor": (2.6, 4.9), "out": (0.5, 0.6)}
    colour = {"plug": "#d9dde0", "supply": "#f6d9a8", "chip": "#c9dcf2", "sensor": "#cfe8d5", "out": "#d9dde0"}
    for a, pos, t, c in zip(ax, (bad, good), ("First, a mess", "Then, a flow"), (BAD, GOOD)):
        a.add_patch(FancyBboxPatch((0.05, 0.1), 9.9, 6.5, boxstyle="round,pad=0,rounding_size=0.3", fc="#f4f6f3", ec=SOFT))
        mid = {k: (pos[k][0] + blocks[k][0] / 2, pos[k][1] + blocks[k][1] / 2) for k in pos}
        for p, q in (("plug", "supply"), ("supply", "chip"), ("chip", "sensor"), ("chip", "out")):
            for d in (-0.15, 0.15):
                a.plot([mid[p][0] + d, mid[q][0] + d], [mid[p][1] + d, mid[q][1] + d], color=SOFT, lw=1.1)
        for k, (x, y) in pos.items():
            a.add_patch(Rectangle((x, y), *blocks[k], fc=colour[k], ec=INK, zorder=4))
            a.text(*mid[k], k, ha="center", va="center", zorder=5, fontweight="bold", fontsize=11)
        a.set_title(t, loc="left", fontweight="bold", color=c, fontsize=14)
    save(fig, "placement")


if __name__ == "__main__":
    steps(); widths(); pipe(); return_path(); stackup(); layer_choice(); corners(); decoupling(); thermal(); placement()
    B = load()
    real_widths(B); buck(B); usb(B)
