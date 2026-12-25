#!/usr/bin/env python3
"""
Build hardware/osprey_fc.kicad_pcb with KiCad's own Python API (run with KiCad's Python).

usage: make_board.py place     parts, outline, planes; writes build/osprey_fc.dsn for the autorouter
       make_board.py finish    import build/osprey_fc.ses, pour ground, stitch, save
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbnew  # noqa: E402
from design import PARTS  # noqa: E402
from make_schematic import ROOT, symbol, uid  # noqa: E402
from placement import EDGE, P, WIDE  # noqa: E402

FPDIR = os.environ.get("KICAD9_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
HW, BUILD = os.path.join(HERE, "..", "hardware"), os.path.join(HERE, "..", "build")
PCB = os.path.join(HW, "osprey_fc.kicad_pcb")
os.makedirs(BUILD, exist_ok=True)
MM = pcbnew.FromMM
OFF = (100.0, 100.0)            # board origin on the KiCad page


def pt(x, y):
    return pcbnew.VECTOR2I(MM(x + OFF[0]), MM(y + OFF[1]))


def project_rules():
    """Net classes and manufacturing limits (within the standard capability of common board houses)."""
    path = os.path.join(HW, "osprey_fc.kicad_pro")
    base = dict(bus_width=12, diff_pair_gap=0.2, diff_pair_via_gap=0.25, diff_pair_width=0.2, line_style=0,
                microvia_diameter=0.3, microvia_drill=0.1, pcb_color="rgba(0, 0, 0, 0.000)",
                schematic_color="rgba(0, 0, 0, 0.000)", wire_width=6)
    json.dump({
        "board": {"design_settings": {
            "rules": {"min_clearance": 0.127, "min_track_width": 0.127, "min_via_diameter": 0.45, "min_through_hole_diameter": 0.2,
                      "min_via_annular_width": 0.1, "min_copper_edge_clearance": 0.25, "min_hole_to_hole": 0.25,
                      "min_hole_clearance": 0.2, "min_text_height": 0.6, "min_text_thickness": 0.08}}},
        "meta": {"filename": "osprey_fc.kicad_pro", "version": 3},
        "net_settings": {"meta": {"version": 4}, "classes": [
            dict(base, name="Default", priority=2147483647, clearance=0.15, track_width=0.16, via_diameter=0.5, via_drill=0.25),
            dict(base, name="Power", priority=0, clearance=0.15, track_width=0.4, via_diameter=0.6, via_drill=0.3)],
            "netclass_patterns": [{"netclass": "Power", "pattern": n if n.startswith("+") else "/" + n} for n in WIDE]},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []}, "sheets": [[ROOT, "Root"]], "text_variables": {}},
        open(path, "w"), indent=1)


def full(net):
    """Net names as KiCad derives them from the schematic: local labels get a leading slash."""
    return net if net in ("GND", "+5V", "+3V3") else "/" + net


def zone(board, net, layer, box, clearance=0.2, priority=0, thermal=True):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(board.FindNet(net))
    z.SetLocalClearance(MM(clearance))
    z.SetMinThickness(MM(0.15))
    z.SetAssignedPriority(priority)
    z.SetThermalReliefGap(MM(0.2))
    z.SetThermalReliefSpokeWidth(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
    x0, y0, x1, y1 = box
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(pt(x, y))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    return z


def text(board, s, x, y, size=1.0, layer=pcbnew.F_SilkS, angle=0, thick=None):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    t.SetTextThickness(MM(thick or size * 0.15))
    t.SetTextAngleDegrees(angle)
    t.SetMirrored(layer == pcbnew.B_SilkS)
    board.Add(t)


def place():
    project_rules()
    if os.path.exists(PCB):
        os.remove(PCB)
    board = pcbnew.NewBoard(PCB)
    board.SetCopperLayerCount(4)
    board.SetLayerName(pcbnew.In1_Cu, "GND.Cu")
    board.SetLayerName(pcbnew.In2_Cu, "PWR.Cu")
    for layer in (pcbnew.In1_Cu, pcbnew.In2_Cu):      # planes only: the autorouter may not use them for signals
        board.SetLayerType(layer, pcbnew.LT_POWER)
    nets = {}
    for p in PARTS.values():
        for n in p["nets"].values():
            if n not in nets:
                nets[n] = pcbnew.NETINFO_ITEM(board, full(n))
                board.Add(nets[n])
    for ref, p in PARTS.items():
        lib, name = p["fp"].split(":")
        fp = pcbnew.FootprintLoad(os.path.join(FPDIR, lib + ".pretty"), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(p["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + uid(ref)))
        if p["mpn"]:
            fp.SetField("MPN", p["mpn"])
            fp.GetFieldByName("MPN").SetVisible(False)
        if ref[0] == "H" or ref[:2] == "TP":
            fp.SetExcludedFromBOM(True)
        x, y, rot = P[ref]
        board.Add(fp)
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)
        pins = symbol(p["lib"])[1]
        for pad in fp.Pads():
            n = pad.GetNumber()
            if n in p["nets"]:
                pad.SetNet(nets[p["nets"][n]])
            elif n in pins:
                pin = pins[n][0].replace("/", "{slash}")
                nc = pcbnew.NETINFO_ITEM(board, f"unconnected-({ref}-{pin}-Pad{n})")
                board.Add(nc)
                pad.SetNet(nc)
        fp.Value().SetVisible(False)
        r = fp.Reference()
        r.SetVisible(ref[0] in "JU" or ref[:2] == "SW")
        r.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
        r.SetTextThickness(MM(0.12))
    x0, y0, x1, y1 = EDGE
    rad = 3.0
    for a, b in (((x0 + rad, y0), (x1 - rad, y0)), ((x1, y0 + rad), (x1, y1 - rad)),
                 ((x1 - rad, y1), (x0 + rad, y1)), ((x0, y1 - rad), (x0, y0 + rad))):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        board.Add(s)
    k = rad * (1 - 0.5 ** 0.5)
    for a, m, b in (((x0, y0 + rad), (x0 + k, y0 + k), (x0 + rad, y0)), ((x1 - rad, y0), (x1 - k, y0 + k), (x1, y0 + rad)),
                    ((x1, y1 - rad), (x1 - k, y1 - k), (x1 - rad, y1)), ((x0 + rad, y1), (x0 + k, y1 - k), (x0, y1 - rad))):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(pt(*a), pt(*m), pt(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        board.Add(s)
    inner = (x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4)
    zone(board, "GND", pcbnew.In1_Cu, inner)
    zone(board, "+3V3", pcbnew.In2_Cu, inner)
    n = fan_out(board)
    pcbnew.SaveBoard(PCB, board)
    print("placed", len(PARTS), "parts,", n, "plane vias")
    export_for_router()


PLANES = {"GND": 2, "+3V3": 1}
BY_HAND = {"R19": [("/VBUS", (-13.0, -2.27), (-12.84, -2.47))]}   # connected in finish(); its ground pad joins the top pour


def fan_out(board):
    """Connect every surface pad of the plane nets to its plane with a short track and a nearby via."""
    pads = list(board.GetPads())
    made, obstacles = 0, []
    via_r, clear = MM(0.25), MM(0.16)
    x0, y0, x1, y1 = EDGE

    def free(a, b, r, own):
        shape = pcbnew.SHAPE_SEGMENT(a, b, int(2 * r))
        for q in pads:
            gap = clear if q.GetNetname() != own.GetNetname() else None
            if gap is not None and q.GetEffectiveShape(pcbnew.F_Cu).Collide(shape, gap):
                return False
            if q.HasHole() and q.GetEffectiveHoleShape().Collide(shape, MM(0.25)):
                return False
        return True

    def clear_of_vias(a, b, r, net):
        for va, vb, vr, vnet in obstacles:
            need = r + vr + (clear if vnet != net else MM(0.02))
            if pcbnew.SEG(a, b).Distance(pcbnew.SEG(va, vb)) < need:
                return False
        return True

    seen = set()
    order = sorted((p for p in pads if p.GetNetname() in PLANES and not p.HasHole()),
                   key=lambda p: p.GetSizeX() * p.GetSizeY())          # tightest pads choose first
    for pad in order:
        ref = pad.GetParentFootprint().GetReference()
        if ref in BY_HAND:
            continue
        if ref == "U4" and pad.GetNumber() == "41":                     # thermal pad has its own vias
            continue
        c, net = pad.GetPosition(), pad.GetNetname()
        if (c.x, c.y) in seen:
            continue
        seen.add((c.x, c.y))
        size = min(pad.GetSizeX(), pad.GetSizeY())
        want = 2 if size > MM(1.0) or (ref in ("U2", "U3") and net == "GND") else 1
        width = min(size, MM(0.4))
        spots = []
        for radius in [0.45 + 0.05 * i for i in range(45)]:
            for k in range(32):
                ang = 2 * math.pi * k / 32
                spots.append((radius, ang))
        got = 0
        for radius, ang in spots:
            v = pcbnew.VECTOR2I(int(c.x + MM(radius) * math.cos(ang)), int(c.y + MM(radius) * math.sin(ang)))
            vx, vy = pcbnew.ToMM(v.x) - OFF[0], pcbnew.ToMM(v.y) - OFF[1]
            if not (x0 + 0.6 < vx < x1 - 0.6 and y0 + 0.6 < vy < y1 - 0.6):
                continue
            ring = pcbnew.SHAPE_SEGMENT(v, v, int(2 * via_r))
            if any(q.GetEffectiveShape(pcbnew.F_Cu).Collide(ring, MM(0.08)) for q in pads if q.GetNetname() == net):
                continue                                                # keep the hole out of solder areas
            if not (free(v, v, via_r, pad) and free(c, v, width / 2, pad)):
                continue
            if not (clear_of_vias(v, v, via_r + MM(0.03), net) and clear_of_vias(c, v, width / 2, net)):
                continue
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(v)
            via.SetWidth(int(2 * via_r))
            via.SetDrill(MM(0.25))
            via.SetNet(pad.GetNet())
            board.Add(via)
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(c)
            t.SetEnd(v)
            t.SetWidth(int(width))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNet(pad.GetNet())
            board.Add(t)
            obstacles.append((v, v, via_r, net))
            obstacles.append((c, v, width / 2, net))
            made += 1
            got += 1
            if got == want:
                break
        if not got:
            raise SystemExit(f"no room for a plane via at {ref} pad {pad.GetNumber()} ({net})")
    return made


def export_for_router():
    """Write the autorouter file. Plane nets are finished, so each of their pads becomes a private net."""
    board = pcbnew.LoadBoard(PCB)
    for z in list(board.Zones()):
        board.Delete(z)
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            a = parent[a]
        return a

    def key(net, p):
        return net, p.x, p.y

    items = []                                   # (item, a point that belongs to it)
    for p in board.GetPads():
        if p.GetNetname() in PLANES:
            k = key(p.GetNetname(), p.GetPosition())
            items.append((p, k))
            if p.GetNumber() == "41":            # the module's thermal pad is drawn as many pieces
                parent[find(k)] = find((p.GetNetname(), "thermal", 0))
    for t in board.GetTracks():
        if t.GetNetname() in PLANES:
            k = key(t.GetNetname(), t.GetStart())
            items.append((t, k))
            parent[find(k)] = find(key(t.GetNetname(), t.GetEnd()))
    private = {}
    for item, k in items:
        root = find(k)
        if root not in private:
            private[root] = pcbnew.NETINFO_ITEM(board, f"{k[0].strip('+')}__{len(private)}")
            board.Add(private[root])
        item.SetNet(private[root])
    tmp = os.path.join(BUILD, "router.kicad_pcb")
    pcbnew.SaveBoard(tmp, board)
    ok = pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(tmp), os.path.join(BUILD, "osprey_fc.dsn"))
    print("autorouter file written:", ok, "with", len(private), "finished plane connections")


def finish():
    """Copy the autorouted tracks onto the real board, pour ground, stitch and save."""
    routed = pcbnew.LoadBoard(os.path.join(BUILD, "router.kicad_pcb"))
    assert pcbnew.ImportSpecctraSES(routed, os.path.join(BUILD, "osprey_fc.ses"))
    board = pcbnew.LoadBoard(PCB)
    for t in list(board.GetTracks()):
        board.Delete(t)
    for t in routed.GetTracks():
        name = t.GetNetname().split("__")[0]
        name = {"3V3": "+3V3"}.get(name, name)
        n = t.Duplicate()
        n.SetParent(board)
        board.Add(n)
        n.SetNet(board.FindNet(name))
    for links in BY_HAND.values():
        for net, a, b in links:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pt(*a))
            t.SetEnd(pt(*b))
            t.SetWidth(MM(0.2))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNet(board.FindNet(net))
            board.Add(t)
    x0, y0, x1, y1 = EDGE
    inner = (x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4)
    zone(board, "GND", pcbnew.F_Cu, inner)
    zone(board, "GND", pcbnew.B_Cu, inner)
    for pad in board.FindFootprintByReference("J1").Pads():
        if pad.GetNumber() == "S1":              # USB shell tabs: solid copper for strength
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for ref in BY_HAND:
        for pad in board.FindFootprintByReference(ref).Pads():
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pour_power(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    print("stitching vias:", stitch(board))
    labels(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)


def pour_power(board):
    """Solid copper for the high-current nets around each regulator, on top of the routed tracks."""
    for ox, oy, out, sw in ((-18.2, 3.6, "+5V", "/SW5"), (5.5, 3.6, "+3V3", "/SW3")):
        zone(board, "/VIN", pcbnew.F_Cu, (ox - 2.4, oy + 0.55, ox - 0.45, oy + 5.4), priority=3, thermal=False)
        zone(board, sw, pcbnew.F_Cu, (ox + 0.75, oy - 2.8, ox + 4.4, oy + 0.45), priority=4, thermal=False)
        zone(board, out, pcbnew.F_Cu, (ox + 5.9, oy - 2.2, ox + 7.6, oy + 6.6), priority=3, thermal=False)


def stitch(board, pitch=2.5):
    """Tie the ground pours together with vias on a grid wherever there is room."""
    gnd, n = board.FindNet("GND"), 0
    items = [i for i in list(board.GetPads()) + list(board.GetTracks())]
    r = MM(0.25)
    x0, y0, x1, y1 = EDGE
    y = y0 + 1.0
    placed = []
    while y < y1 - 0.8:
        x = x0 + 1.0
        while x < x1 - 0.8:
            v = pt(x, y)
            ring = pcbnew.SHAPE_SEGMENT(v, v, int(2 * r))
            ok = all(not i.GetEffectiveShape(l).Collide(ring, MM(0.2)) for i in items for l in (pcbnew.F_Cu, pcbnew.B_Cu)
                     if i.IsOnLayer(l))
            ok = ok and all(not (p.HasHole() and p.GetEffectiveHoleShape().Collide(ring, MM(0.3))) for p in board.GetPads())
            ok = ok and all(z.HitTestFilledArea(l, v, 0) for z in board.Zones() if z.GetNetname() == "GND" and z.GetAssignedPriority() == 0
                            for l in [z.GetFirstLayer()])
            if ok:
                via = pcbnew.PCB_VIA(board)
                via.SetPosition(v)
                via.SetWidth(int(2 * r))
                via.SetDrill(MM(0.25))
                via.SetNet(gnd)
                board.Add(via)
                placed.append(v)
                n += 1
            x += pitch
        y += pitch
    return n


# reference text moved to free space: ref -> (x, y, angle); None hides it
REF_AT = {"J1": (-20.6, -11.9, 0), "U1": None, "U4": (0, 0.1, 0), "SW1": None, "SW2": None, "J2": (-12.9, 21.5, 0), "J3": (9.7, 21.5, 0),
          "J4": (20.9, -12.4, 0), "J5": (20.9, 5.3, 0), "U5": (-7.0, 4.4, 0), "U6": (0.6, 6.7, 0)}


def labels(board):
    x0, y0, x1, y1 = EDGE
    for fp in board.GetFootprints():
        for g in list(fp.GraphicalItems()):      # drop silkscreen that runs over the board edge
            if g.GetLayer() == pcbnew.F_SilkS:
                q = g.GetBoundingBox()
                if (pcbnew.ToMM(q.GetLeft()) - OFF[0] < x0 + 0.15 or pcbnew.ToMM(q.GetRight()) - OFF[0] > x1 - 0.15
                        or pcbnew.ToMM(q.GetTop()) - OFF[1] < y0 + 0.15 or pcbnew.ToMM(q.GetBottom()) - OFF[1] > y1 - 0.15):
                    fp.Delete(g)
        ref = fp.GetReference()
        if ref in REF_AT:
            if REF_AT[ref] is None:
                fp.Reference().SetVisible(False)
            else:
                x, y, ang = REF_AT[ref]
                fp.Reference().SetPosition(pt(x, y))
                fp.Reference().SetTextAngleDegrees(ang)
                fp.Reference().SetKeepUpright(True)
    text(board, "RST", 15.7, -9.5, 0.7, angle=90)
    text(board, "BOOT", 15.7, -5.9, 0.7, angle=90)
    text(board, "OSPREY FC", 0, 8.6, 2.2, pcbnew.B_SilkS)
    text(board, "rev A", 0, 11.2, 1.2, pcbnew.B_SilkS)
    text(board, "ESP32-S3 flight controller", 0, -2, 1.0, pcbnew.B_SilkS)
    # pin names on the back, printed exactly behind each connector pin
    names = {"VBAT": "BAT", "CURR": "CUR", "ESC_TELEM": "TLM", "+5V": "5V", "RC_TX": "TX", "RC_RX": "RX", "GPS_TX": "TX",
             "GPS_RX": "RX", "I2C_SDA": "SDA", "I2C_SCL": "SCL", "BUZ-": "BZ-"}
    for ref, dx, dy, ang in (("J2", 0, -2.65, 90), ("J3", 0, -2.65, 90), ("J4", -2.55, 0, 0), ("J5", -2.55, 0, 0)):
        for pad in board.FindFootprintByReference(ref).Pads():
            if pad.GetNumber() != "MP":
                net = PARTS[ref]["nets"][pad.GetNumber()]
                q = pad.GetPosition()
                text(board, names.get(net, net), pcbnew.ToMM(q.x) - OFF[0] + dx, pcbnew.ToMM(q.y) - OFF[1] + dy, 0.7, pcbnew.B_SilkS, ang)


if __name__ == "__main__":
    {"place": place, "finish": finish}[sys.argv[1]]()
