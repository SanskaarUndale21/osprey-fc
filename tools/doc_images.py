#!/usr/bin/env python3
"""Pictures for docs/: schematic sections, copper layers, a labelled board map and a block diagram.
Run from the repository root with KiCad's Python after `make board`. Needs numpy, Pillow, matplotlib."""
import os
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch
from PIL import Image

sys.path.insert(0, "generator")
from make_schematic import BOX  # noqa: E402
from placement import EDGE, P  # noqa: E402

OUT, SCH, PCB = "docs/images", "hardware/osprey_fc.kicad_sch", "hardware/osprey_fc.kicad_pcb"
TMP = tempfile.mkdtemp()
INK, SOFT = "#1f2933", "#5b6770"
plt.rcParams.update({"font.size": 11, "text.color": INK})


def run(*a):
    subprocess.run(a, check=True, stdout=subprocess.DEVNULL)


def png(pdf, dpi):
    run("pdftoppm", "-r", str(dpi), "-png", "-singlefile", pdf, pdf[:-4])
    return Image.open(pdf[:-4] + ".png").convert("RGB")


def sections():
    pdf = f"{TMP}/sch.pdf"
    run("kicad-cli", "sch", "export", "pdf", "-o", pdf, SCH)
    page, k = png(pdf, 220), 220 / 25.4
    for name, (x, y, w, h) in BOX.items():
        slug = name.lower().split(" (")[0].replace(" ", "_").replace(".", "_").replace("-", "_")
        page.crop([int(v * k) for v in (x - 0.5, y - 0.5, x + w + 0.5, y + h + 0.5)]).save(f"{OUT}/sch_{slug}.png", optimize=True)


LAYERS = [("F.Cu", "1  Top: parts and wires", "#b3402a"), ("In1.Cu", "2  GND: solid ground", "#3b7a57"),
          ("In2.Cu", "3  PWR: solid 3.3 V", "#c08a1e"), ("B.Cu", "4  Bottom: more wires", "#2f62a8")]


def copper():
    """Each layer as a mask: True where there is copper. Cropped to the board outline."""
    masks = []
    for name, _, _ in LAYERS:
        pdf = f"{TMP}/{name}.pdf"
        run("kicad-cli", "pcb", "export", "pdf", "--mode-single", "--black-and-white", "-l", name, "-o", pdf, PCB)
        im, k = png(pdf, 500), 500 / 25.4
        box = [int((100 + v) * k) for v in EDGE]
        masks.append(np.asarray(im.crop(box).convert("L")) < 128)
    return masks


def tint(mask, colour):
    rgb = np.array(matplotlib.colors.to_rgb(colour))
    return np.where(mask[..., None], rgb, np.array(matplotlib.colors.to_rgb("#eef0ec")))


def layers(masks):
    fig, ax = plt.subplots(2, 2, figsize=(11, 11.4))
    for a, m, (_, title, c) in zip(ax.flat, masks, LAYERS):
        a.imshow(tint(m, c), interpolation="antialiased")
        a.set_title(title, loc="left", fontweight="bold", fontsize=14)
        a.axis("off")
    fig.tight_layout()
    fig.savefig(f"{OUT}/layers.png", dpi=110)
    plt.close(fig)


def sandwich(masks):
    """The four sheets pulled apart, seen from the side."""
    w, h, step = 900, 330, 210
    canvas = Image.new("RGB", (1500, h + 3 * step + 40), "white")
    for i in (3, 2, 1, 0):
        m, (_, _, c) = masks[i], LAYERS[i]
        im = Image.fromarray((tint(m, c) * 255).astype("uint8")).resize((w, w), Image.LANCZOS).convert("RGBA")
        shear = 260
        # map output pixel (x, y) back to the flat picture: lean to the right and squash
        k = w / h
        flat = im.transform((w + shear, h), Image.AFFINE, (1, shear / h, -shear, 0, k, 0), Image.BICUBIC)
        canvas.paste(flat, (20, 20 + i * step), flat)
    fig, ax = plt.subplots(figsize=(11, 11 * canvas.height / canvas.width))
    ax.imshow(canvas)
    for i, (_, title, c) in enumerate(LAYERS):
        y = 20 + i * step + 90
        ax.text(1205, y, title.split(":")[0], fontsize=15, fontweight="bold", va="center")
        ax.text(1205, y + 42, title.split(": ")[1], fontsize=12.5, color=SOFT, va="center")
    ax.axis("off")
    fig.tight_layout(pad=0.3)
    fig.savefig(f"{OUT}/layer_sandwich.png", dpi=110)
    plt.close(fig)


# picture of the board with every block named: (label, points it covers, where the label goes)
MAP = [("USB-C plug", "J1", (-31, -8)), ("Static protection", "U1", (-31, -14)), ("5 V supply", "U2 L1", (-31, 4)),
       ("Battery and motors", "J2", (-31, 21)), ("Spike and reverse-flow diodes", "D3 D1 D2", (-31, 14.5)),
       ("Processor + WiFi", "U4", (31, -17)), ("Reset and boot buttons", "SW1 SW2", (31, -11)), ("GPS plug", "J4", (31, -5)),
       ("Buzzer plug", "J5", (31, 0.5)), ("3.3 V supply", "U3 L2", (31, 5)), ("Lights", "D5 D6 D7", (31, 10)),
       ("Motion sensor", "U5", (-31, 9)), ("Height sensor", "U6", (31, 15)), ("Receiver plug", "J3", (31, 21))]


def board_map():
    raw = f"{TMP}/top.png"
    run("kicad-cli", "pcb", "render", "--side", "top", "-w", "1600", "--height", "1600", "--zoom", "0.92", "--background", "transparent", "-o", raw, PCB)
    im = Image.open(raw).convert("RGBA")
    solid = np.asarray(im)[..., 3] > 128                      # the board's own outline gives the scale
    cols, rows = np.where(solid.any(0))[0], np.where(solid.any(1))[0]
    s = (cols[-1] - cols[0]) / (EDGE[2] - EDGE[0])            # pixels per millimetre
    left, bottom = cols[0] - EDGE[0] * s, rows[-1] - EDGE[3] * s
    fig, ax = plt.subplots(figsize=(13, 5.9))
    ax.imshow(im, extent=((0 - left) / s, (im.width - left) / s, (im.height - bottom) / s, (0 - bottom) / s))
    for name, refs, (lx, ly) in MAP:
        pts = np.array([P[r][:2] for r in refs.split()])
        x, y = pts.mean(0)
        ax.annotate(name, (x, y), (lx, ly), ha="right" if lx < 0 else "left", va="center", fontsize=12.5, fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color="#e4572e", lw=1.6, shrinkB=0))
        ax.plot(x, y, "o", ms=8, color="#e4572e", mec="white", mew=1.5)
    ax.set_xlim(-54, 54)
    ax.set_ylim(25.5, -23)
    ax.axis("off")
    fig.tight_layout(pad=0.2)
    fig.savefig(f"{OUT}/board_map.png", dpi=110)
    plt.close(fig)


def blocks():
    fig, ax = plt.subplots(figsize=(13, 7))
    power, brain, sense, plug = "#f6d9a8", "#c9dcf2", "#cfe8d5", "#e6e6e6"

    def box(x, y, w, h, title, sub, c):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc=c, ec=INK, lw=1.2))
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center", fontweight="bold", fontsize=12)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=10, color=SOFT)

    def arrow(a, b, text="", both=False, at=(0, 0), c=INK):
        ax.annotate("", b, a, arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=c, lw=1.8, shrinkA=2, shrinkB=2))
        if text:
            ax.text((a[0] + b[0]) / 2 + at[0], (a[1] + b[1]) / 2 + at[1], text, fontsize=10, color=SOFT, ha="center", va="center")

    red = "#b3402a"
    box(0, 5.2, 2.2, 1, "Battery", "7 to 16.8 V", plug)
    box(0, 3.6, 2.2, 1, "USB-C", "5 V", plug)
    box(3.2, 4.4, 2.2, 1, "Two diodes", "higher one wins", power)
    box(6.4, 5.2, 2.2, 1, "5 V supply", "U2", power)
    box(6.4, 3.6, 2.2, 1, "3.3 V supply", "U3", power)
    box(10.3, 5.2, 3.2, 1, "Receiver, GPS, buzzer", "powered by 5 V", plug)
    arrow((2.2, 5.7), (3.2, 5.1), c=red)
    arrow((2.2, 4.1), (3.2, 4.7), c=red)
    arrow((5.4, 5.1), (6.4, 5.7), c=red)
    arrow((5.4, 4.7), (6.4, 4.1), c=red)
    arrow((8.6, 5.7), (10.3, 5.7), c=red)
    box(5.4, 0.9, 4.2, 1.5, "ESP32-S3 processor", "reads, thinks, commands", brain)
    arrow((7.5, 3.6), (7.5, 2.4), c=red)
    box(0.4, 2.0, 2.9, 1, "Motion sensor", "am I tilting?", sense)
    box(0.4, 0.4, 2.9, 1, "Height sensor", "am I climbing?", sense)
    arrow((3.3, 2.5), (5.4, 1.95), "SPI, fast", True, (0, 0.32))
    arrow((3.3, 0.9), (5.4, 1.3), "I2C", True, (0, -0.3))
    box(11.2, 2.0, 2.9, 1, "Speed controller", "drives 4 motors", plug)
    box(11.2, 0.4, 2.9, 1, "Receiver, GPS", "pilot, position", plug)
    arrow((9.6, 1.95), (11.2, 2.5), "M1 to M4", at=(-0.15, 0.32))
    arrow((9.6, 1.3), (11.2, 0.9), "serial", True, (0, -0.3))
    ax.plot([0, 0.5], [-0.35, -0.35], color=red, lw=2.5)
    ax.text(0.65, -0.35, "power", va="center", fontsize=11)
    ax.plot([2, 2.5], [-0.35, -0.35], color=INK, lw=2.5)
    ax.text(2.65, -0.35, "signals", va="center", fontsize=11)
    ax.set_xlim(-0.2, 14.3)
    ax.set_ylim(-0.7, 6.5)
    ax.axis("off")
    fig.tight_layout(pad=0.3)
    fig.savefig(f"{OUT}/blocks.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    sections()
    m = copper()
    layers(m)
    sandwich(m)
    board_map()
    blocks()
