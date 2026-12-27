#!/usr/bin/env python3
"""Makes docs/video/<name>.mp4 and preview.gif from the KiCad files: 3D, schematic, routing, layers, 3D again.
Run from the repository root with KiCad's Python. Needs numpy, Pillow, pdftoppm, and ffmpeg (or FFMPEG=/path/to/ffmpeg).
  tools/video.py frames      render the 3D frames with KiCad (about 15 minutes, continues where it stopped)
  tools/video.py stills DIR  a few sample pictures, to check the look
  tools/video.py film        put everything together
Texts are in tools/video.json."""
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

C = json.load(open("tools/video.json"))
PCB, W, H, FPS = C["board"], 1920, 1080, 24
FR, TURN, TILT = "build/video", 240, 48            # one full turn is 10 s; the tilt from flat to 3D takes 2 s
BG, INK, SOFT, HOT = (13, 19, 26), (240, 243, 246), (160, 172, 184), (255, 176, 59)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
Image.MAX_IMAGE_PIXELS = None


def font(size, bold=False):
    return ImageFont.truetype(FONT % ("-Bold" if bold else ""), size)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- 3D
def frames():
    os.makedirs(FR, exist_ok=True)
    jobs = [(f"{FR}/turn_{i:03}.png", f"-50,0,{(35 + 360 * i / TURN) % 360:.2f}") for i in range(TURN)]
    jobs += [(f"{FR}/tilt_{i:03}.png", f"{-50 * ease(i / TILT):.2f},0,{35 * ease(i / TILT):.2f}") for i in range(TILT)]

    def one(job):
        out, rot = job
        if not os.path.exists(out):
            tmp = out.replace(".png", ".part.png")
            subprocess.run(["kicad-cli", "pcb", "render", "-o", tmp, "-w", str(W), "--height", str(H), "--quality", "basic", "--perspective",
                            "--zoom", str(C["zoom"]), "--background", "transparent", "--rotate", rot, PCB], check=True, stdout=subprocess.DEVNULL)
            os.rename(tmp, out)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(one, jobs))


def backdrop():
    y, x = np.mgrid[0:H, 0:W]
    glow = np.clip(1 - np.hypot((x - W * .5) / (W * .6), (y - H * .5) / (H * .75)), 0, 1)[..., None] ** 1.3
    return Image.fromarray((np.array(BG) + glow * np.array([26, 36, 46])).astype(np.uint8))


BACK = backdrop()


def render3d(name):
    im = BACK.copy()
    m = Image.open(f"{FR}/{name}.png").convert("RGBA")
    im.paste(m, ((W - m.width) // 2, (H - m.height) // 2 - 70), m)       # a little up, to clear the caption
    return im


def caption(im, title, text, alpha=1.0):
    """Dark band at the bottom with a title and one line of text."""
    band = Image.new("RGBA", (W, 150), BG + (int(225 * alpha),))
    d = ImageDraw.Draw(band)
    d.rectangle([0, 0, 10, 150], fill=HOT + (int(255 * alpha),))
    d.text((60, 24), title, font=font(44, True), fill=INK + (int(255 * alpha),))
    d.text((60, 88), text, font=font(30), fill=SOFT + (int(255 * alpha),))
    im = im.convert("RGBA")
    im.alpha_composite(band, (0, H - 150))
    return im.convert("RGB")


def intro():
    for i in range(TURN):
        im = render3d(f"turn_{i:03}")
        step = min(len(C["intro"]) - 1, i * len(C["intro"]) // TURN)
        local = i - step * TURN / len(C["intro"])
        yield caption(im, *C["intro"][step], alpha=ease(local / 10))


def ending():
    for i in range(TILT):
        yield render3d(f"tilt_{i:03}")
    n = 110
    for i in range(n):
        yield caption(render3d(f"turn_{i:03}"), *C["end"], alpha=ease(i / 12))


# ---------------------------------------------------------------- schematic
def schematic():
    subprocess.run(["kicad-cli", "sch", "export", "pdf", "-o", f"{FR}/sch.pdf", C["schematic"]], check=True, stdout=subprocess.DEVNULL)
    dpi, k = 360, 360 / 25.4
    for no, sheet in enumerate(C["sheets"], 1):
        base = f"{FR}/sheet{no}"
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(no), "-l", str(no), "-singlefile", f"{FR}/sch.pdf", base], check=True)
        sheet_im = Image.open(base + ".ppm").convert("RGB")
        edge = round(150 * k)                               # free paper around the page, so the camera never leaves it
        page = Image.new("RGB", (sheet_im.width + 2 * edge, sheet_im.height + 2 * edge), sheet_im.getpixel((3, 3)))
        page.paste(sheet_im, (edge, edge))
        found = {t: tuple(map(float, r)) for *r, t in re.findall(
            r'\(rectangle \(start ([\d.]+) ([\d.]+)\) \(end ([\d.]+) ([\d.]+)\).*?\n\(text "([^"]+)"', open(sheet["file"]).read())}
        free = H - 150                                      # height above the caption

        def view(r, pad):
            w = max(r[2] - r[0] + pad, (r[3] - r[1] + pad) * W / free)
            return (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, math.log(w)

        def shot(v):
            w = math.exp(v[2])
            h = w * free / W
            box = [edge + q * k for q in (v[0] - w / 2, v[1] - h / 2, v[0] + w / 2, v[1] + h / 2)]
            im = Image.new("RGB", (W, H), (245, 244, 239))
            im.paste(page.transform((W, free), Image.AFFINE, ((box[2] - box[0]) / W, 0, box[0], 0, (box[3] - box[1]) / free, box[1]),
                                    Image.BICUBIC, fillcolor=(245, 244, 239)) if w * k <= W * 1.3 else
                     page.crop([int(b) for b in box]).resize((W, free), Image.LANCZOS), (0, 0))
            return im
        whole = view((min(r[0] for r in found.values()), min(r[1] for r in found.values()),
                      max(r[2] for r in found.values()), max(r[3] for r in found.values())), 8)
        stops = [(whole, sheet["title"], sheet["text"], 60)] + [(view(found[b[0]], 8), b[0], b[1], b[2] if len(b) > 2 else 50) for b in sheet["blocks"]]
        last = stops[0][0]
        for v, title, text, hold in stops:
            for i in range(20 if v != last else 0):
                t = ease((i + 1) / 20)
                lift = math.sin(math.pi * t) * .18
                yield caption(shot([a + (b - a) * t + (lift if n == 2 else 0) for n, (a, b) in enumerate(zip(last, v))]), title, text, ease(i / 12))
            still = caption(shot(v), title, text)
            for _ in range(hold):
                yield still
            last = v


# ---------------------------------------------------------------- board
SS, SIDE = 2, 1000                                          # drawn at double size, then made smaller
COL = {"F.Cu": (200, 52, 52), "In1.Cu": (127, 200, 127), "In2.Cu": (206, 125, 44), "B.Cu": (77, 127, 196)}   # KiCad's own colours
DARK, VIA, AIR, EDGE = (0, 16, 35), (227, 183, 46), (90, 200, 215), (208, 210, 205)


class Board:
    def __init__(self):
        import pcbnew
        self.p, b = pcbnew, pcbnew.LoadBoard(PCB)
        self.b, box = b, b.GetBoardEdgesBoundingBox()
        self.k = SIDE * SS * .97 / max(box.GetWidth(), box.GetHeight())
        c = box.GetCenter()
        self.xy = lambda v: ((v.x - c.x) * self.k + SIDE * SS / 2, (v.y - c.y) * self.k + SIDE * SS / 2)
        self.id = {n: b.GetLayerID(n) for n in COL}
        self.pads = [p for f in b.GetFootprints() for p in f.Pads()]
        self.tracks = [t for t in b.GetTracks()]
        planes = {z.GetNetname() for z in b.Zones() if z.GetLayer() in (self.id["In1.Cu"], self.id["In2.Cu"])}
        nets = {}
        for t in self.tracks:
            nets.setdefault(t.GetNetname(), []).append(t)
        size = {n: sum(t.GetLength() for t in v if t.Type() != pcbnew.PCB_VIA_T) for n, v in nets.items()}
        self.order = sorted((n for n in nets if n not in planes), key=lambda n: size[n]) + [n for n in nets if n in planes]
        self.nets = nets
        spots = {}
        for p in self.pads:
            if p.GetNetname() and p.GetNetname() not in planes:
                spots.setdefault(p.GetNetname(), []).append(self.xy(p.GetPosition()))
        self.air = {n: self.tree(v) for n, v in spots.items()}

    @staticmethod
    def tree(pts):
        """Shortest set of straight lines that joins all pads of a net."""
        out, inside, rest = [], [pts[0]], pts[1:]
        while rest:
            a, c = min(((a, c) for a in inside for c in rest), key=lambda q: math.dist(*q))
            out.append((a, c))
            inside.append(c)
            rest.remove(c)
        return out

    def poly(self, d, ps, fill):
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            d.polygon([self.xy(o.CPoint(j)) for j in range(o.PointCount())], fill=fill)
            for h in range(ps.HoleCount(i)):
                o2 = ps.Hole(i, h)
                d.polygon([self.xy(o2.CPoint(j)) for j in range(o2.PointCount())], fill=0)

    def mask(self):
        return Image.new("L", (SIDE * SS, SIDE * SS), 0)

    def draw_pads(self, d, layer):
        for p in self.pads:
            if p.IsOnLayer(self.id[layer]):
                ps = self.p.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, self.id[layer], 0, 5000, self.p.ERROR_INSIDE)
                self.poly(d, ps, 255)

    def track(self, d, t, part=1.0, fill=255):
        a, c, w = self.xy(t.GetStart()), self.xy(t.GetEnd()), max(2, t.GetWidth() * self.k)
        c = (a[0] + (c[0] - a[0]) * part, a[1] + (c[1] - a[1]) * part)
        d.line([a, c], fill=fill, width=round(w))
        for q in (a, c):
            d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=fill)

    def via(self, d, t, fill=255):
        x, y = self.xy(t.GetPosition())
        r = t.GetWidth(self.id["F.Cu"]) * self.k / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def outline(self, im):
        d = ImageDraw.Draw(im)
        for s in self.b.GetDrawings():
            if s.GetLayer() == self.p.Edge_Cuts:
                ps = self.p.SHAPE_POLY_SET()
                s.TransformShapeToPolygon(ps, self.p.Edge_Cuts, 0, 5000, self.p.ERROR_INSIDE)
                self.poly(d, ps, EDGE)
                if ps.HoleCount(0):
                    self.poly_hole(d, ps)

    def drills(self, im):
        d = ImageDraw.Draw(im)
        for p in self.pads:
            h = p.GetDrillSize()
            if h.x:
                x, y = self.xy(p.GetPosition())
                d.ellipse([x - h.x * self.k / 2, y - h.y * self.k / 2, x + h.x * self.k / 2, y + h.y * self.k / 2], fill=DARK)

    def poly_hole(self, d, ps):
        for i in range(ps.OutlineCount()):
            for h in range(ps.HoleCount(i)):
                o = ps.Hole(i, h)
                d.polygon([self.xy(o.CPoint(j)) for j in range(o.PointCount())], fill=DARK)

    def copper(self, layer):
        """Everything on one copper layer, as a finished mask."""
        m = self.mask()
        d = ImageDraw.Draw(m)
        for z in self.b.Zones():
            if z.IsOnLayer(self.id[layer]) and not z.GetIsRuleArea():
                self.poly(d, z.GetFilledPolysList(self.id[layer]), 255)
        self.draw_pads(d, layer)
        for t in self.tracks:
            if t.Type() == self.p.PCB_VIA_T:
                self.via(d, t)
            elif t.GetLayer() == self.id[layer]:
                self.track(d, t)
        return m


def frame(board_im, title, lines, count=()):
    im = Image.new("RGB", (W, H), DARK)
    im.paste(board_im.resize((SIDE, SIDE), Image.LANCZOS), (W - SIDE - 50, (H - SIDE) // 2))
    d = ImageDraw.Draw(im)
    d.rectangle([60, 250, 70, 330], fill=HOT)
    d.text((95, 256), title, font=font(54, True), fill=INK)
    for i, t in enumerate(lines):
        d.text((95, 370 + i * 48), t, font=font(32), fill=SOFT)
    for i, (n, what) in enumerate(count):
        d.text((95, 640 + i * 90), str(n), font=font(60, True), fill=HOT)
        d.text((330, 660 + i * 90), what, font=font(32), fill=SOFT)
    return im


def routing():
    B = Board()
    size = (SIDE * SS, SIDE * SS)
    solid = {n: Image.new("RGB", size, c) for n, c in COL.items()}
    pads = {}
    for n in ("F.Cu", "B.Cu"):
        pads[n] = B.mask()
        B.draw_pads(ImageDraw.Draw(pads[n]), n)
    empty = Image.new("RGB", size, DARK)
    B.outline(empty)
    via_col, air_col = Image.new("RGB", size, VIA), Image.new("RGB", size, AIR)
    masks = {n: pads[n].copy() for n in pads}
    vias = B.mask()
    pen, vpen = {n: ImageDraw.Draw(m) for n, m in masks.items()}, ImageDraw.Draw(vias)

    def compose(done, live=()):
        im = empty.copy()
        im.paste(solid["B.Cu"], (0, 0), masks["B.Cu"].point(lambda v: v * 8 // 10))
        im.paste(solid["F.Cu"], (0, 0), masks["F.Cu"].point(lambda v: v * 9 // 10))
        im.paste(via_col, (0, 0), vias)
        B.drills(im)
        air = B.mask()
        d = ImageDraw.Draw(air)
        for n, lines in B.air.items():
            if n not in done:
                for a, c in lines:
                    d.line([a, c], fill=130, width=2)
        im.paste(air_col, (0, 0), air)
        d = ImageDraw.Draw(im)
        for t in live:
            if t.Type() != B.p.PCB_VIA_T:
                B.track(d, t, fill=(255, 236, 170))
        return im
    r = C["routing"]
    total = len(B.air)
    still = frame(compose(set()), *r["start"], [(len(list(B.b.GetFootprints())), "parts"), (total, "nets to connect")])
    for _ in range(62):
        yield still
    steps = [(n, t) for n in B.order for t in sorted(B.nets[n], key=lambda t: (t.GetStart().x, t.GetStart().y))]
    left = {n: len(v) for n, v in B.nets.items()}
    N, at, done, nv, nt = 230, 0, set(), 0, 0
    for i in range(N):
        goal, live = round(len(steps) * ease((i + 1) / N) ** .9), []
        while at < goal:
            n, t = steps[at]
            if t.Type() == B.p.PCB_VIA_T:
                B.via(vpen, t)
                nv += 1
            else:
                B.track(pen[B.b.GetLayerName(t.GetLayer())], t)
                nt += 1
            left[n] -= 1
            if not left[n]:
                done.add(n)
            live.append(t)
            at += 1
        yield frame(compose(done, live), *r["wires"], [(nt, "track pieces"), (nv, "vias (holes)")])
    # nets that are joined only by filled copper have no tracks; they are finished by the pours
    copper = {n: B.copper(n) for n in COL}
    before = compose(set(B.air))
    for n, (title, lines) in zip(COL, r["layers"]):
        im = empty.copy()
        im.paste(solid[n], (0, 0), copper[n].point(lambda v: v * 9 // 10))
        B.drills(im)
        holes = ImageDraw.Draw(im)
        for t in B.tracks:
            if t.Type() == B.p.PCB_VIA_T:
                x, y = B.xy(t.GetPosition())
                q = t.GetDrillValue() * B.k / 2
                holes.ellipse([x - q, y - q, x + q, y + q], fill=DARK)
        for i in range(14):
            yield frame(Image.blend(before, im, ease((i + 1) / 14)), title, lines)
        still = frame(im, title, lines)
        for _ in range(52):
            yield still
        before = im


# ---------------------------------------------------------------- film
def fade(parts, n=12):
    """Play the parts one after the other with a short cross-fade between them."""
    tail = []
    for part in parts:
        old, tail, i = tail, [], 0
        for im in part():
            if i < len(old):
                im = Image.blend(old[i], im, ease((i + 1) / (n + 1)))
            i += 1
            tail.append(im)
            if len(tail) > n:
                yield tail.pop(0)
    yield from tail


def film():
    ff, out = os.environ.get("FFMPEG", "ffmpeg"), f"docs/video/{C['name']}.mp4"
    os.makedirs("docs/video", exist_ok=True)
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", str(C.get("crf", 27)), "-threads", "2", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = 0
    for im in fade([intro, schematic, routing, ending]):
        p.stdin.write(im.tobytes())
        n += 1
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg failed")
    # small moving preview for the README: every third frame of the turn
    pics = [render3d(f"turn_{i:03}").resize((640, 360), Image.LANCZOS) for i in range(0, TURN, 3)]
    some = Image.new("RGB", (640, 360 * 8))                 # colours from the whole turn, not only from its start
    for i in range(8):
        some.paste(pics[i * len(pics) // 8], (0, 360 * i))
    pal = some.quantize(200, method=Image.FASTOCTREE)
    pics = [q.quantize(palette=pal, dither=Image.NONE) for q in pics]
    pics[0].save("docs/video/preview.gif", save_all=True, append_images=pics[1:], duration=120, loop=0, optimize=True)
    print(f"{out}: {n / FPS:.0f} s, {os.path.getsize(out) / 1e6:.1f} MB; preview {os.path.getsize('docs/video/preview.gif') / 1e6:.1f} MB")


def stills(where):
    os.makedirs(FR, exist_ok=True)
    for name, part, every in (("sch", schematic, 70), ("route", routing, 75)):
        for i, im in enumerate(part()):
            if i % every == 40:
                im.save(f"{where}/{name}_{i:04}.png")


if __name__ == "__main__":
    {"frames": frames, "film": film, "stills": lambda: stills(sys.argv[2])}[sys.argv[1]]()
