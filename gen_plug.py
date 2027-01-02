#!/usr/bin/env python3
"""
micro:bit ladder, plug-in version: the boards of gen_ladder.py, joined by 2.54 mm
right-angle pin headers instead of castellated (soldered) half-holes.

  plug_1_base ... plug_8_robot, plug_8_robot_tht

The joint, the same on every board (42 mm wide):
  top edge    : 2 right-angle 1x3 pin headers (pins point up, towards the micro:bit)
  bottom edge : 2 right-angle 1x3 sockets, so the live side never has bare pins
  contacts    : GND P0 P1 | P2 3V GND
  puzzle tab  : 5 x 4 mm, straight sides, so that the boards slide together flat
The left group sits half a pitch further out than the right one: a board turned
over does not fit.

Parts are placed here; plug_router.cpp draws the tracks. The result is kept in
plug_routes.json, so the boards come out the same every time.

Usage: python3 gen_plug.py <outdir>                 tracks from plug_routes.json
       python3 gen_plug.py <outdir> --route [name]  route again (needs g++)
"""
import gc
import json
import math
import os
import subprocess
import sys

import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

import gen_ladder as L
import gen_tiles as g

HERE = os.path.dirname(os.path.abspath(__file__))
F, B, FS, BS = L.F, L.B, L.FS, L.BS
CX, X0, X1 = L.CX, L.X0, L.X1

XL, XR = (7.96, 10.5, 13.04), (37.69, 40.23, 42.77)        # pins of the two groups
PINS = list(zip(XL + XR, ("GND", "P0", "P1", "P2", "3V", "GND")))
TAB_R, TAB_L, TAB_GAP = 2.5, 4.0, 0.2
HEAD_Y, SOCK_Y = 4.1, 10.1                                  # pad row to the board's edge
R08 = "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
WIDTH = {"GND": 0.5, "3V": 0.4, "VS": 0.7, "BAT": 0.8}


class Plug(L.Ladder):
    def __init__(self):
        super().__init__()
        self.novia, self.block = [], []

    def seam(self, y, notch):
        k = TAB_GAP if notch else 0
        r, d = TAB_R + k, TAB_L + k
        self.edge_line((X0, y), (CX - r, y))
        self.edge_line((CX - r, y), (CX - r, y + d - r))
        self.edge_arc((CX - r, y + d - r), (CX, y + d), (CX + r, y + d - r))
        self.edge_line((CX + r, y + d - r), (CX + r, y))
        self.edge_line((CX + r, y), (X1, y))

    def row(self, y, kind, ref):
        """Two right-angle 1x3 rows: 'PinHeader' on a top edge, 'PinSocket' on a bottom one."""
        py = y + HEAD_Y if kind == "PinHeader" else y - SOCK_Y
        for side, xs, nets in (("L", XL, ("GND", "P0", "P1")), ("R", XR, ("P2", "3V", "GND"))):
            fp = self.footprint(f"Connector_{kind}_2.54mm", f"{kind}_1x03_P2.54mm_Horizontal",
                                ref + side, xs[0], py, rot=90, value=f"{kind} 1x3 right angle")
            for item in list(fp.GraphicalItems()):           # the library draws over the edge
                if item.GetLayer() == FS:
                    item.SetLayer(pcbnew.Dwgs_User)
            for i, n in enumerate(nets):
                self.setnet(fp, i + 1, n)
            if kind == "PinSocket":
                a, c, t = xs[0] - 1.27, xs[2] + 1.27, py + 1.6
                for p, q in (((a, t), (c, t)), ((a, t), (a, y - 0.35)), ((c, t), (c, y - 0.35))):
                    self.silk_line(p, q, 0.12)

    def outline(self, h):
        self.seam(0.0, True)
        self.edge_line((X1, 0), (X1, h))
        self.seam(h, False)
        self.edge_line((X0, h), (X0, 0))
        self.row(0.0, "PinHeader", "JT")
        self.row(h, "PinSocket", "JB")

    def text(self, s, x, y, size=1.2, layer=pcbnew.F_SilkS, bold=False, dx=0.0, rot=0):
        super().text(s, x, y, size, layer=layer, bold=bold, dx=dx, rot=rot)
        w, h = len(s) * size * 0.45, size * 0.6
        self.novia.append((x, y, h, w) if rot else (x, y, w, h))

    def jumper_text(self, x, y, title, names, size=0.9, k=1):
        """Title at the bar, pin names at the pads, for a jumper at (x, y). k=-1: flipped."""
        self.text(title, x, y - 1.85 * k, size, bold=True)
        for i, n in enumerate(names):
            self.text(n, x + 1.9 * (i - 1), y + 1.95 * k, 0.8)

    def group(self, name, edge, inner, y0, y1, size=0.8):
        """Outline around parts with the same function, open at x = edge, named on its top line."""
        mid, half = (edge + inner) / 2, len(name) * size * 0.45 + 0.2
        a, c = sorted((edge, inner))
        for p, q in (((a, y0), (mid - half, y0)), ((mid + half, y0), (c, y0)), ((inner, y0), (inner, y1)), ((a, y1), (c, y1))):
            if q[0] - p[0] > 0.2 or q[1] - p[1] > 0.2:
                self.silk_line(p, q, 0.2)
        self.text(name, mid, y0, size, bold=True)

    def box(self, name, a, c, y0, y1, size=0.8):
        """Closed outline around parts with the same function, named on its top line."""
        mid, half = (a + c) / 2, len(name) * size * 0.45 + 0.2
        for p, q in (((a, y0), (mid - half, y0)), ((mid + half, y0), (c, y0)), ((a, y0), (a, y1)), ((c, y0), (c, y1)),
                     ((a, y1), (c, y1))):
            if q[0] - p[0] > 0.2 or q[1] - p[1] > 0.2:
                self.silk_line(p, q, 0.2)
        self.text(name, mid, y0, size, bold=True)

    def pin_names(self, y, layers=(FS, BS)):
        for x, n in PINS:
            for layer in layers:
                self.text(n, x, y, 0.8, layer=layer, bold=True)

    def logo(self, x, y, k=1.0, layer=BS):
        """Workshop DIY logo, 13 x 7 mm times k, centred on (x, y)."""
        with open(os.path.join(HERE, "logo_silk.json")) as f:
            polys = json.load(f)
        pts = [p for poly in polys for p in poly[0]]
        mx, my = (max(p[i] for p in pts) / 2 + min(p[i] for p in pts) / 2 for i in (0, 1))
        m = -k if layer == BS else k
        for poly in polys:
            ps = pcbnew.SHAPE_POLY_SET()
            for i, ring in enumerate(poly):
                chain = pcbnew.SHAPE_LINE_CHAIN()
                for px, py in ring:
                    chain.Append(g.P(x + m * (px - mx), y + k * (py - my)))
                chain.SetClosed(True)
                ps.AddHole(chain) if i else ps.AddOutline(chain)
            ps.Fracture(pcbnew.SHAPE_POLY_SET.PM_FAST)
            s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_POLY)
            s.SetPolyShape(ps)
            s.SetFilled(True)
            s.SetWidth(0)
            s.SetLayer(layer)
            self.board.Add(s)
        self.novia.append((x, y, 6.5 * k, 3.5 * k))

    # ------------------------------------------------------------- routing
    def route(self, widths, tries):
        T = lambda p: (ToMM(p.x) - g.OX, ToMM(p.y) - g.OY)
        edges, items, names = [], [], {}
        nid = lambda n: names.setdefault(n, len(names)) if n else -1
        for d in self.board.GetDrawings():
            if d.GetLayer() != pcbnew.Edge_Cuts:
                continue
            pts = [T(d.GetStart()), T(d.GetEnd())]
            if d.GetShape() == pcbnew.SHAPE_T_ARC:
                c, r = T(d.GetCenter()), ToMM(d.GetRadius())
                a0, am, a1 = (math.atan2(p[1] - c[1], p[0] - c[0])
                              for p in (T(d.GetStart()), T(d.GetArcMid()), T(d.GetEnd())))
                near = lambda a, z: (a - z + math.pi) % (2 * math.pi) - math.pi + z
                am = near(am, a0)
                a1 = near(a1, am)
                pts = [(c[0] + r * math.cos(a0 + (a1 - a0) * i / 16),
                        c[1] + r * math.sin(a0 + (a1 - a0) * i / 16)) for i in range(17)]
            edges += [(0, *p, *q, 0, 3, -1, 0) for p, q in zip(pts, pts[1:])]
        for p in self.board.GetPads():
            if not p.IsOnCopperLayer() and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                continue                                         # paste only
            (x, y), bb = T(p.GetPosition()), p.GetBoundingBox()
            w, h, s = ToMM(bb.GetWidth()) / 2, ToMM(bb.GetHeight()) / 2, p.GetShape()
            kind = {pcbnew.PAD_ATTRIB_PTH: 1, pcbnew.PAD_ATTRIB_NPTH: 2}.get(p.GetAttribute(), 0)
            lay, n = (3 if kind else p.IsOnLayer(F) + 2 * p.IsOnLayer(B)), nid(p.GetNetname())
            turn = p.GetOrientation().AsDegrees() % 90
            if 1 < turn < 89:                                    # turned pad: a fat line
                pw, ph, a = ToMM(p.GetSize().x) / 2, ToMM(p.GetSize().y) / 2, math.radians(p.GetOrientation().AsDegrees())
                k = pw - ph + 0.15
                u, v, r = k * math.cos(a), -k * math.sin(a), ph + 0.1
                items.append((0, x - u, y - v, x + u, y + v, r, lay, n, kind))
            elif s in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL):
                r = min(w, h)
                items.append((0, x - w + r, y - h + r, x + w - r, y + h - r, r, lay, n, kind))
            else:
                items.append((1, x, y, w, h, 0, lay, n, kind))
        for t in self.board.GetTracks():
            a, c = T(t.GetStart()), T(t.GetEnd())
            via = t.GetClass() == "PCB_VIA"
            items.append((0, *a, *c, ToMM(t.GetWidth()) / 2, 3 if via else 1 if t.GetLayer() == F else 2,
                          nid(t.GetNetname()), 1 if via else 0))
        xs, ys = [v for e in edges for v in e[1:5:2]], [v for e in edges for v in e[2:5:2]]
        x0, y0 = math.floor(min(xs)), math.floor(min(ys))
        nx, ny = int((max(xs) - x0) * 10) + 2, int((max(ys) - y0) * 10) + 2
        net = list(names)
        rows = [f"{x0} {y0} {nx} {ny} {len(net)} {tries}",
                " ".join(str(widths.get(n, 0.25)) for n in net)]
        boxes = lambda v, lay: [(1, *q[:4], 0, q[4] if len(q) > 4 else lay, nid(q[5]) if len(q) > 5 else -1, 0) for q in v]
        for group in (items, edges, boxes(self.novia, 3), boxes(self.block, 3)):
            rows.append(str(len(group)))
            rows += [" ".join(map(str, i)) for i in group]
        exe = "/tmp/plug_router"
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, os.path.join(HERE, "plug_router.cpp")], check=True)
        r = subprocess.run([exe], input="\n".join(rows), capture_output=True, text=True)
        print("  ", r.stderr.strip().split("\n")[-1], "| nets", dict(enumerate(net)) if r.returncode else "")
        if r.returncode:
            return None
        out = []
        for line in r.stdout.split("\n"):
            q = line.split()
            if q:
                out.append([q[0], net[int(q[1])], *map(float, q[2:])])
        return out

    def draw(self, routes):
        for kind, net, *v in routes:
            if kind == "S":
                self.track([v[:2], v[2:4]], net, B if v[4] else F, v[5])
            else:
                self.via(*v, net)


def push_button(b, ref, x, y, upright, pads):
    """As gen_ladder.button(); its drawings are moved to a side layer, not removed (KiCad 7 crashes)."""
    k = (x - 2.5, y + 6.25) if upright else (x - 6.25, y - 2.5)
    fp = b.footprint("Button_Switch_THT", "SW_PUSH-12mm", ref, *k, rot=90 if upright else 0, value="12x12 mm")
    for item in fp.GraphicalItems():                             # neighbours sit closer than its courtyard
        if item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.F_SilkS):
            item.SetLayer(pcbnew.Dwgs_User)
    for p in fp.Pads():
        net = pads[(ToMM(p.GetPosition().x) - g.OX > x) + 2 * (ToMM(p.GetPosition().y) - g.OY > y)]
        if net:
            p.SetNet(b.net(net))


def putter(b):
    def put(lib, name, ref, x, y, rot, val, nets, model=""):
        fp = b.footprint(lib, name, ref, x, y, rot=rot, value=val, model=model)
        for i, n in enumerate(nets):
            b.setnet(fp, i + 1, n)
        return fp
    return put


# ============================================================== 1: base
def base(b):
    h, top, x0, x1, r, rt = 22.4, 1.5, 1.2, 50.8, 2.0, 0.8      # sockets start below the micro:bit
    x = x0 + r
    for a, e, bot in g.NOTCHES:
        rb = min(1.3, bot - top - rt - 0.1)
        b.edge_line((x, top), (a - rt, top))
        b.corner(a - rt, top + rt, rt, "tr")
        b.edge_line((a, top + rt), (a, bot - rb))
        b.corner(a + rb, bot - rb, rb, "bl")
        b.edge_line((a + rb, bot), (e - rb, bot))
        b.corner(e - rb, bot - rb, rb, "br")
        b.edge_line((e, bot - rb), (e, top + rt))
        b.corner(e + rt, top + rt, rt, "tl")
        x = e + rt
    b.edge_line((x, top), (x1 - r, top))
    b.corner(x1 - r, top + r, r, "tr")
    b.edge_line((x1, top + r), (x1, 8.5))
    b.corner(49.0, 8.5, 1.8, "br")
    b.corner(49.0, 12.3, 2.0, "tl")
    b.edge_line((X1, 12.3), (X1, h))
    b.seam(h, False)
    b.edge_line((X0, h), (X0, 12.3))
    b.corner(3.0, 12.3, 2.0, "tr")
    b.corner(3.0, 8.5, 1.8, "bl")
    b.edge_line((x0, 8.5), (x0, top + r))
    b.corner(x0 + r, top + r, r, "tl")
    for name, rx in g.RINGS:
        fp = b.pad_fp("H_" + name, rx, g.RING_Y, name, g.RING_PAD, g.RING_DRILL, slot=g.RING_SLOT)
        b.set_model(fp, g.SCREW_MODEL)
        b.block.append((rx, 3.7, 3.5, 3.7, 2, name))             # other nets stay clear of the nuts
        b.text(name, rx, 8.4, 1.0, layer=BS, bold=True)
    b.model_fp("MB1", "micro:bit V2", CX, g.MB_BOTTOM, g.MICROBIT_MODEL, z=0.05)
    b.block.append((CX, 5.0, 26.0, 6.1, 1))                      # no top copper under the micro:bit
    b.row(h, "PinSocket", "JB")
    b.logo(CX, 16.6, 1.0, FS)
    b.text("powered by workshop-diy.org", CX, 21.2, 0.8, bold=True)
    b.pin_names(14.4, (BS,))
    b.text("1 BASE", CX, 17.5, 1.2, layer=BS, bold=True)


# ============================================================ 2: lights
def lights(b):
    h = 17.8
    b.outline(h)
    put = putter(b)
    for i, (x, col, sf, k, a, top, val) in enumerate((
            (18.95, "RED", "", "GND", "RED_A", "RG", "220"),
            (25.65, "YELLOW", "_Yellow", "GND", "YEL_A", "Y", "220"),
            (32.35, "GREEN", "_Green", "RG", "GRN_A", "3V", "100"))):
        put("LED_THT", "LED_D5.0mm", f"D{i + 1}", x - 1.27, 9.5, 0, col, (k, a), "LED_D5.0mm" + sf)
        put("Resistor_SMD", R08, f"R{i + 1}", x, 14.8, 0, val, (top, a), "R_0805_2012Metric")
        if i < 2:
            b.text(val, x + 3.35, 14.8, 0.8)
    b.text("100", 35.3, 13.0, 0.8, rot=90)
    b.jumper("JP1", 17.95, 2.95, ("P2", "P1", "P0"), "RG")
    b.jumper("JP2", 33.25, 2.95, ("P0", "P1", "P2"), "Y")
    b.jumper_text(17.95, 2.95, "R+G: P0", ("P2", "P1", "P0"), 0.8)
    b.jumper_text(33.25, 2.95, "Y: P1", ("P0", "P1", "P2"), 0.8)
    b.pin_names(5.9)
    b.logo(CX, 13.6, 0.85)
    b.text("2 LIGHTS", CX, 6.9, 1.1, layer=BS, bold=True)


# ================================================== both servo boards
def servo_parts(b, j1, jp, j2, c1, d1):
    """Servo plug, pin jumper, battery terminal, capacitor, and the diode: current only
    flows from the terminal's + (BAT) to the servo's + (VS). Each is (x, y, rotation)."""
    put = putter(b)
    put("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "J1", *j1[:2], j1[2],
        "SERVO", ("GND", "VS", "SIG"))                          # brown, red, orange
    b.jumper("JP1", *jp, ("P0", "P1", "P2"), "SIG")
    b.jumper_text(*jp, "SERVO: P2", ("P0", "P1", "P2"), 0.8)
    put("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal",
        "J2", *j2, "4xAA", ("BAT", "GND"))
    put("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C1", *c1, "470uF 10V", ("VS", "GND"))
    put("Diode_THT", "D_DO-41_SOD81_P7.62mm_Horizontal", "D1", *d1, "1N5819", ("VS", "BAT"))


def servo(b):
    h, sx, sy = 29.6, 22.0, 11.8
    b.outline(h)
    b.window(sx - g.SV_W / 2, sy - g.SV_H / 2, sx + g.SV_W / 2, sy + g.SV_H / 2, g.SV_R)
    b.servo_fp("SV1", sx, sy)
    servo_parts(b, (16.9, 21.3, 90), (17.95, 2.95), (43.5, 11.2, 90), (29.4, 22.0, 0), (17.2, 27.0, 0))
    for x, t in ((16.9, "-"), (19.44, "+"), (21.98, "S")):
        b.text(t, x, 23.6, 1.0, bold=True)
    b.text("+", 39.3, 11.9, 1.1, bold=True)
    b.text("-", 39.3, 7.6, 1.1, bold=True)
    b.text("6V NOT 3V", 43.5, 15.4, 0.8, bold=True)
    b.pin_names(21.3, (BS,))
    b.logo(10.0, 24.9, 0.7)
    b.text("3 SERVO", 21.0, 24.3, 1.0, layer=BS, bold=True)


def servo90(b):
    h, sx, sy = 38.0, 25.4, 21.3
    b.outline(h)
    b.window(sx - g.SV_H / 2, sy - g.SV_W / 2, sx + g.SV_H / 2, sy + g.SV_W / 2, g.SV_R)
    b.servo_fp("SV1", sx, sy).SetOrientationDegrees(180 + 90)
    servo_parts(b, (7.6, 9.2, 90), (17.95, 2.95), (43.5, 11.6, 90), (36.0, 12.4, 90), (45.0, 23.4, 90))
    for x, t in ((7.6, "-"), (10.14, "+"), (12.68, "S")):
        b.text(t, x, 7.1, 1.0, bold=True)
    b.window(7.6, 12.6, 16.6, 25.0, 1.5)                        # only to save weight
    b.window(34.4, 17.4, 41.6, 25.0, 1.5)
    b.text("+", 39.3, 12.3, 1.1, bold=True)
    b.text("-", 39.3, 8.0, 1.1, bold=True)
    b.text("6V NOT 3V", 6.2, 18.5, 0.8, bold=True, rot=90)
    b.pin_names(26.4, (BS,))
    b.logo(11.9, 33.4, 0.95)
    b.text("4 SERVO 90", 39.6, 33.4, 1.1, layer=BS, bold=True)


# ============================================================ 5: screen
def oled(b):
    h, py = 43.8, 5.75
    b.outline(h)
    put = putter(b)
    j1 = put("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical", "J1", CX - 3.81, py, 90,
             "OLED 0.96in 128x64", ("GND", "3V", "SCL", "SDA"))
    b.set_model(j1, L.OLED_MODEL)
    for i, x in enumerate((CX - 11.75, CX + 11.75)):
        fp = pcbnew.FootprintLoad(os.path.join(g.FP_LIB, "MountingHole.pretty"), "MountingHole_2.2mm_M2")
        fp.SetReference(f"H{i + 1}")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(g.P(x, py - 1.5 + 27.8 - 1.9))
        b.board.Add(fp)
        b.block.append((x, 30.15, 2.6, 2.6, 2))                   # nut
    b.window(14.0, 9.8, 38.0, 26.6, 2.0)                        # behind the screen, saves weight
    b.window(15.6, 35.4, 22.6, 41.0, 1.0)
    b.window(29.4, 35.4, 35.2, 41.0, 1.0)
    b.jumper("JP1", 8.6, 9.0, ("P2", "P1", "P0"), "SCL")
    b.jumper("JP2", 43.4, 9.0, ("P0", "P1", "P2"), "SDA")
    b.jumper_text(8.6, 9.0, "SCL: P1", ("P2", "P1", "P0"), 0.8)
    b.jumper_text(43.4, 9.0, "SDA: P0", ("P0", "P1", "P2"), 0.8)
    for i, t in enumerate(("GND", "VCC", "SCL", "SDA")):
        for layer in (FS, BS):
            b.text(t, CX - 3.81 + 2.54 * i, 8.1, 0.8, layer=layer, bold=True)
    b.pin_names(35.5, (BS,))
    b.logo(CX, 31.0, 1.0)
    b.text("5 OLED", 9.0, 7.0, 1.0, layer=BS, bold=True)


# ========================================================== 6: joystick
def joystick(b):
    h, x, y = 29.4, 25.6, 13.2
    b.outline(h)
    L.joystick_fp(b, "JS1", x, y, None)
    for ref, jx, jy, net, t, k in (("JP1", 8.4, 8.9, "SW", "BTN", 1), ("JP3", 8.4, 15.6, "X", "X: P0", -1),
                                   ("JP2", 42.6, 10.5, "Y", "Y: P1", 1)):
        names = ("P0", "P1", "P2")
        b.jumper(ref, jx, jy, names, net, flip=k < 0)
        b.jumper_text(jx, jy, t, names, k=k)
    b.pin_names(6.0)
    b.logo(CX - 0.4, 13.2, 0.9)
    b.text("6 JOYSTICK", CX, 26.3, 1.1, layer=BS, bold=True)


# =========================================================== 7: buttons
def buttons(b):
    h, up, mid, down = 39.6, 6.9, 20.1, 33.3
    b.outline(h)
    push_button(b, "SW1", CX, up, False, (None, "K_UP", "KEY", "KEY"))
    push_button(b, "SW2", 13.4, mid, True, (None, "KEY", "K_LEFT", "KEY"))
    push_button(b, "SW3", CX, mid, True, ("KEY", "GND", "KEY", None))
    push_button(b, "SW4", 38.6, mid, True, ("KEY", None, "KEY", "K_RIGHT"))
    push_button(b, "SW5", CX, down, False, ("KEY", "KEY", "K_DOWN", None))
    put = putter(b)
    for ref, x, y, rot, val, nets, tx, ty, tr in (
            ("R1", 40.2, 11.0, 0, "10k", ("KEY", "3V"), 36.9, 11.0, 0),
            ("R2", 40.2, 7.9, 0, "2k2", ("K_UP", "GND"), 36.9, 7.9, 0),
            ("R3", 17.2, 30.2, -90, "6k8", ("K_LEFT", "GND"), 15.4, 29.6, 90),
            ("R4", 34.8, 31.0, -90, "15k", ("K_RIGHT", "GND"), 34.8, 28.5, 0),
            ("R5", 17.2, 35.6, 90, "39k", ("K_DOWN", "GND"), 15.4, 35.6, 90)):
        put("Resistor_SMD", R08, ref, x, y, rot, val, nets, "R_0805_2012Metric")
        b.text(val, tx, ty, 0.8, rot=tr)
    b.jumper("JP1", 10.5, 9.0, ("P2", "P1", "P0"), "KEY")
    b.jumper_text(10.5, 9.0, "KEYS: P0", ("P2", "P1", "P0"))
    for t, x, y in (("UP", CX, up + 1.5), ("LEFT", 13.4, mid), ("MID", CX, mid), ("RIGHT", 38.6, mid),
                    ("DOWN", CX, down)):
        b.text(t, x, y, 1.0, bold=True)
    b.pin_names(31.7, (BS,))
    b.logo(CX, 33.3, 0.72)
    b.text("7 BUTTONS", CX, 7.0, 1.1, layer=BS, bold=True)


# ============================================================= 8: robot
class PlugRobot(Plug):
    """Builds gen_ladder's robots with both joints, so a board can also plug in behind them.
    Longer tail for the sockets; switch C7431054 on the left, capacitor on the right edge; every
    track near the two joints is drawn again."""
    CUT, LOW, H = 9.8, 57.6, 77.2
    MOVE = {"LEFT: P0": (17.95, 1.1, 0.8), "RIGHT: P1": (33.25, 1.1, 0.8)}

    def joint_edge(self, y, socket):
        self.seam(y, True)
        self.row(y, "PinHeader", "JT")

    def jumper(self, ref, x, y, nets, common, flip=False):
        x = 17.95 if x < CX else 33.25
        super().jumper(ref, x, 2.95, nets, common)
        for i, n in enumerate(nets):
            Plug.text(self, n, x + 1.9 * (i - 1), 4.9, 0.8)

    def text(self, s, x, y, size=1.2, layer=pcbnew.F_SilkS, bold=False, dx=0.0, rot=0):
        if s in self.MOVE:
            x, y, size = self.MOVE[s]
        elif s in ("ON", "OFF") or s in ("P0", "P1", "P2") and abs(y - 6.75) < 0.01:
            return
        elif s in ("powered by", "workshop-diy.org") and layer == BS:
            x, y = 12.2, y + 1.3
        super().text(s, x, y, size, layer=layer, bold=bold, dx=dx, rot=rot)

    def footprint(self, lib, name, ref, x, y, **kw):
        if ref == "C1":
            x, y, kw["rot"] = 46.9, 59.0, 90
        return super().footprint(lib, name, ref, x, y, **kw)

    def old(self, p, q, net):
        """Is this one of the tracks to draw again?"""
        if min(p[1], q[1]) < self.CUT or net == "BATP":
            return True
        return max(p[1], q[1]) > self.LOW and not p[0] == q[0] == 32.35      # keep: battery -

    def track(self, pts, net, layer, width=g.TW_SIG, dx=0.0):
        for p, q in zip(pts, pts[1:]):
            if getattr(self, "done", False) or not self.old(p, q, net):
                super().track([p, q], net, layer, width, dx)

    def via(self, x, y, net, dx=0.0):
        if getattr(self, "done", False) or y >= 10.0:
            super().via(x, y, net, dx)


def robots(build):
    def f(b):
        keep = L.logo, L.shape, L.slide_switch

        def shape(bb, pts, closed=True):
            if not closed:                                       # the outline: longer tail
                half = [(x - CX, y, r) for x, y, r in pts[:len(pts) // 2 - 2]]
                half += [(24.3, 69.0, 1.5), (21.0, 72.6, 0.8), (21.0, b.H, 0)]
                pts = [(CX + u, y, r) for u, y, r in half] + [(CX - u, y, r) for u, y, r in half[::-1]]
                n = len(half)
                keep[1](bb, pts[:n], closed=False)
                keep[1](bb, pts[n:], closed=False)
                return
            keep[1](bb, pts, closed)

        def switch(bb, ref, x, y, nets):
            top_switch(bb, ref, 5.4, 59.2, 270, nets)
            for t, ty in (("OFF", 54.9), ("ON", 63.9)):
                Plug.text(bb, t, 9.7, ty, 0.8, bold=True, rot=90)

        L.logo = lambda bb, x, y, layer: bb.logo(39.4, 8.0, 0.72, layer)
        L.shape, L.slide_switch = shape, switch
        try:
            build(b)
        finally:
            L.logo, L.shape, L.slide_switch = keep
        b.seam(b.H, False)
        b.row(b.H, "PinSocket", "JB")
        b.window(15.8, 66.0, 22.4, 75.0, 1.0)                    # only to save weight
        b.window(29.6, 66.0, 36.2, 75.0, 1.0)
        b.pin_names(6.0, (FS,))
        b.pin_names(69.2, (BS,))
        b.block.append((CX, 17.0, 30.0, 6.1, 2))                 # the motors touch the back here
        b.done = True
    return f


ROBOT_W = {"GND": 0.4, "3V": 0.5, "BATP": 0.8, "SWO": 0.8, "VM": 0.8}
# ==================================================== 9: LiPo battery
def nets_by_name(b, fp, table):
    """table: {"A4 A9": "VBUS"}; every pad with that number gets the net."""
    want = {n: net for names, net in table.items() for n in names.split()}
    for p in fp.Pads():
        if want.get(p.GetNumber()):
            p.SetNet(b.net(want[p.GetNumber()]))


def usb_c6(b, ref, x, y, rot):
    """6-pin USB-C for power only, HRO TYPE-C-31-M-17 (LCSC C283540), opening towards +y.
    Long pads for hand soldering, as in the 4wd_camera_robot_neo board."""
    fp = pcbnew.FOOTPRINT(b.board)
    fp.SetReference(ref)
    fp.SetValue("USB-C 6 pin")
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetPosition(g.P(x, y))
    rows = [(n, px, -3.48, w, 2.2, 0, net) for n, px, w, net in (
        ("B12", -2.75, 0.9, "GND"), ("B9", -1.52, 0.8, "VBUS"), ("A5", -0.5, 0.7, "CC1"),
        ("B5", 0.5, 0.7, "CC2"), ("A9", 1.52, 0.8, "VBUS"), ("A12", 2.75, 0.9, "GND"))]
    rows += [("S1", sx, sy, 1.5, 2.4, 1, "GND") for sx in (-4.32, 4.32) for sy in (-3.0, 0.8)]
    for num, px, py, w, h, tht, net in rows:
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH if tht else pcbnew.PAD_ATTRIB_SMD)
        pad.SetShape(pcbnew.PAD_SHAPE_OVAL if tht else pcbnew.PAD_SHAPE_RECT)
        pad.SetSize(VECTOR2I(FromMM(w), FromMM(h)))
        if tht:
            pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
            pad.SetDrillSize(VECTOR2I(FromMM(0.5), FromMM(1.2)))
        pad.SetLayerSet(pad.PTHMask() if tht else pad.SMDMask())
        pad.SetNumber(num)
        fp.Add(pad)
        pad.SetPosition(g.P(x + px, y + py))
        if hasattr(pad, "SetPos0"):
            pad.SetPos0(VECTOR2I(FromMM(px), FromMM(py)))
        pad.SetNet(b.net(net))
    b.board.Add(fp)
    fp.SetOrientationDegrees(rot)
    return fp


def top_switch(b, ref, x, y, rot, nets):
    """SS12D10G5 slide switch (LCSC C7431054, 2 A): lever on top, 3 flat pins 0.8 x 1.3 mm, 4.8 mm apart,
    body 12.7 x 6.7 mm. The middle pin is the common one. Centred on (x, y)."""
    fp = pcbnew.FOOTPRINT(b.board)
    fp.SetReference(ref)
    fp.SetValue("SS12D10G5")
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fp.SetPosition(g.P(x, y))
    for i, net in enumerate(nets):
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pad.SetShape(pcbnew.PAD_SHAPE_OVAL)
        pad.SetSize(VECTOR2I(FromMM(2.0), FromMM(3.2)))
        pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
        pad.SetDrillSize(VECTOR2I(FromMM(1.1), FromMM(2.3)))
        pad.SetLayerSet(pad.PTHMask())
        pad.SetNumber(str(i + 1))
        fp.Add(pad)
        pad.SetPosition(g.P(x + 4.8 * (i - 1), y))
        if hasattr(pad, "SetPos0"):
            pad.SetPos0(VECTOR2I(FromMM(4.8 * (i - 1)), 0))
        if net:
            pad.SetNet(b.net(net))
    b.board.Add(fp)
    fp.SetOrientationDegrees(rot)
    w, d = (6.45, 3.45) if rot % 180 == 0 else (3.45, 6.45)
    c = [(x - w, y - d), (x + w, y - d), (x + w, y + d), (x - w, y + d)]
    for p, q in zip(c, c[1:] + c[:1]):
        b.silk_line(p, q, 0.12)


def cell_holder(b, x, y, rot, middle=True):
    """One place for three 18650 holders, centred on (x, y), pad 1 = +. Fit ONE of them:
    A  MYOUNG BH-18650-A1AJ006 (C5290175): 75.5 x 21 mm, flat pins 5.1 mm wide, 70 mm apart, in the slots;
    B  MYOUNG BH-18650-A1BJ033 (C49215505): 78.3 x 20.7 mm, pins 1.5 x 0.4 mm, 72 mm apart, in the small holes;
    C  the common ABS holder: pins 72.9 mm apart, same small holes, one M3 hole in the middle.
    B and C sit 3.5 mm further along than A, so that no two holes touch."""
    a, c = -2.45, 1.05                                           # middle of A, middle of B and C
    fp = pcbnew.FOOTPRINT(b.board)
    fp.SetReference("BT1")
    fp.SetValue("18650 holder A, B or C")
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fp.SetPosition(g.P(x, y))
    rows = [(n, a + s * 35.0, (3.0, 8.0), (1.3, 6.0), net) for n, s, net in (("1", -1, "BATIN"), ("2", 1, "BM"))]
    rows += [(n, c + s * 36.2, (3.6, 3.4), (2.2, 1.8), net) for n, s, net in (("1", -1, "BATIN"), ("2", 1, "BM"))]
    rows += [("", c + u, (3.2, 3.2), (3.2, 3.2), "") for u in ((-27.97, 27.97, 0) if middle else (-27.97, 27.97))]
    for n, px, size, drill, net in rows:
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH if n else pcbnew.PAD_ATTRIB_NPTH)
        pad.SetShape(pcbnew.PAD_SHAPE_OVAL if n else pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetSize(VECTOR2I(FromMM(size[0]), FromMM(size[1])))
        if drill[0] != drill[1]:
            pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
        pad.SetDrillSize(VECTOR2I(FromMM(drill[0]), FromMM(drill[1])))
        pad.SetLayerSet(pad.PTHMask() if n else pad.UnplatedHoleMask())
        pad.SetNumber(n)
        fp.Add(pad)
        pad.SetPosition(g.P(x + px, y))
        if hasattr(pad, "SetPos0"):
            pad.SetPos0(VECTOR2I(FromMM(px), 0))
        if net:
            pad.SetNet(b.net(net))
    b.board.Add(fp)
    fp.SetOrientationDegrees(rot)
    m = pcbnew.FP_3DMODEL()                                      # shown in 3D: a holder like B
    m.m_Filename = g.KICAD_MODEL % ("Battery", "BatteryHolder_MPD_BH-18650-PC2")
    m.m_Offset.x = c - 36.0
    fp.Models().push_back(m)
    turn = (lambda u, v: (x + u, y + v)) if rot == 0 else (lambda u, v: (x - v, y + u))      # 0 or 270
    for m, hl, hw in ((a, 37.75, 10.5), (c, 39.15, 10.35)):      # outline of A, outline of B
        k = [turn(m + u * hl, v * hw) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for p, q in zip(k, k[1:] + k[:1]):
            b.silk_line(p, q, 0.12)
    return fp


def battery_parts(b, at, i2c=True):
    """The circuit of both battery boards; at: reference -> (x, y) or (x, y, turn).
    One Li-ion cell: 18650 in its holder, or a LiPo on the JST-PH or screw terminal, never
    two at once. IP5306-I2C: charges over USB-C and makes 5 V. AP2112K-3.3 straight from the
    cell (the IP5306 switches itself off at small loads) feeds 3V through D1. DW01A + FS8205A
    protect the cell, Q1 blocks a cell put in backwards."""
    put0 = putter(b)
    sot, smd = "Package_TO_SOT_SMD", "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
    cap = "C_0805_2012Metric_Pad1.18x1.45mm_HandSolder"

    def put(lib, name, ref, turn, val, nets):
        x, y, r = (*at[ref], 0)[:3]
        return put0(lib, name, ref, x, y, turn + r, val, nets)

    cell_holder(b, *at["BT1"], middle=i2c)
    usb_c6(b, "J1", *at["J1"])
    top_switch(b, "SW1", *at["SW1"], ("", "BAT", "VSYS"))
    u1 = put("Package_SO", "SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias", "U1", 0, "IP5306-I2C", ())
    for p in u1.Pads():
        if p.GetNumber() == "9":
            p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for p in u1.Pads():                                          # thermal vias: 0.3 mm, the usual minimum
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            p.SetDrillSize(VECTOR2I(FromMM(0.3), FromMM(0.3)))
            p.SetSize(VECTOR2I(FromMM(0.6), FromMM(0.6)))
    nets_by_name(b, u1, {"1": "VBUS", "2": "SCL", "3": "SDA", "5": "KEY", "6": "BAT", "7": "SW", "8": "V5", "9": "GND"})
    put("Inductor_SMD", "L_Changjiang_FNR6045S", "L1", 0, "1uH SMNR6045", ("SW", "BAT"))
    put(sot, "SOT-23-5_HandSoldering", "U2", 0, "AP2112K-3.3", ("VSYS", "GND", "VSYS", "", "V33"))
    put(sot, "SOT-23-6_Handsoldering", "U3", 0, "DW01A", ("OD", "CS", "OC", "", "VCC", "BM"))
    put(sot, "SOT-23-6_Handsoldering", "U4", 0, "FS8205A", ("BM", "", "GND", "OC", "", "OD"))
    put(sot, "SOT-23_Handsoldering", "Q1", 0, "AO3401A", ("GND", "BAT", "BATIN"))
    put("Diode_SMD", "D_SOD-123", "D1", 180, "B5819W", ("3V", "V33"))
    for ref, val, nets in (("C1", "10uF", ("VBUS", "GND")), ("C3", "22uF", ("V5", "GND")), ("C4", "22uF", ("V5", "GND")),
                           ("C5", "22uF", ("BAT", "GND")), ("C6", "10uF", ("BAT", "GND")), ("C7", "100nF", ("VCC", "BM")),
                           ("C8", "10uF", ("VSYS", "GND")), ("C9", "10uF", ("V33", "GND"))):
        put("Capacitor_SMD", cap, ref, 0, val, nets)
    for ref, val, nets in (("R1", "5k1", ("CC1", "GND")), ("R2", "5k1", ("CC2", "GND")), ("R3", "2k2", ("SCL", "3V")),
                           ("R6", "2k2", ("SDA", "3V")), ("R4", "100", ("BAT", "VCC")), ("R5", "1k", ("CS", "GND"))):
        put("Resistor_SMD", smd, ref, 0, val, nets)
    put("Connector_JST", "JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal", "J2", 90, "LiPo", ("BATIN", "BM"))
    put("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal", "J3", 90, "LiPo", ("BATIN", "BM"))
    put("Connector_PinSocket_2.54mm", "PinSocket_1x02_P2.54mm_Vertical", "J4", 90, "5V OUT", ("V5", "GND"))
    put("Button_Switch_THT", "SW_PUSH_6mm", "SW2", 0, "5V ON", ("KEY", "GND"))
    if not i2c:
        return
    for ref, x, net, names in (("JP1", 17.95, "SCL", ("P2", "P1", "P0")), ("JP2", 33.25, "SDA", ("P0", "P1", "P2"))):
        b.jumper(ref, x, 2.95, names, net)
        b.text(net, x, 1.1, 0.8, bold=True)


def lipo(b):
    h, lx, rx = 86.8, 9.7, 41.6                                  # left and right column
    b.outline(h)
    battery_parts(b, {
        "BT1": (25.4, 45.5, 270), "J1": (8.7, 12.0, 270), "R1": (lx, 18.15), "R2": (lx, 20.2),
        "SW1": (9.3, 29.7, 270), "C8": (lx, 38.0), "U2": (lx, 41.2), "C9": (lx, 44.4), "D1": (lx, 46.8),
        "R4": (lx, 51.8), "U3": (lx, 55.0), "C7": (lx, 58.2), "R5": (lx, 60.3), "U4": (lx, 63.5), "Q1": (lx, 67.5),
        "J2": (40.75, 11.5), "J3": (43.5, 18.9), "J4": (41.0, 26.4), "C1": (rx, 29.2), "U1": (rx, 33.0), "C3": (rx, 37.2),
        "C4": (rx, 39.2), "L1": (rx, 44.0), "C5": (rx, 48.8), "C6": (rx, 50.8), "R3": (rx, 52.9), "R6": (rx, 54.9),
        "SW2": (38.5, 58.6)})
    for t, x, y, z in (("+", 20.6, 15.0, 2.5), ("-", 20.6, 70.0, 2.5), ("+", 38.4, 11.5, 1.2), ("-", 38.4, 9.3, 1.2), ("+", 39.4, 19.9, 1.2), ("-", 39.4, 16.3, 1.2),
                       ("5V", 41.0, 24.5, 0.8), ("GND", 43.6, 24.5, 0.8), ("5V ON", 41.75, 56.8, 0.8),
                       ("ONLY 1 CELL", 41.0, 68.6, 0.9)):
        b.text(t, x, y, z, bold=True)
    for t, y in (("OFF", 25.4), ("ON", 34.2)):
        b.text(t, 13.7, y, 0.8, bold=True, rot=90)
    # one outline and one name per function, open on the board's edge
    for name, side, y0, y1 in (("USB-C IN", 0, 5.9, 21.3), ("3.3V", 0, 22.0, 48.3), ("PROTECTION", 0, 49.1, 69.4),
                               ("BATTERY", 1, 5.9, 21.9), ("CHARGE + 5V", 1, 22.6, 64.8)):
        edge, inner = (5.4, 14.6) if not side else (46.6, 36.2)
        b.group(name, edge, inner, y0, y1)
    b.pin_names(78.5, (BS,))
    b.logo(25.4, 42.0, 1.3)
    b.text("powered by workshop-diy.org", 25.4, 48.5, 0.8, layer=BS)
    b.text("9 LI-ION", 25.4, 33.0, 1.5, layer=BS, bold=True)


def battery90(b):
    """Board 9 with the cell across: short and wide (80 mm), for a shorter ladder."""
    h, w = 46.0, 40.5
    b.seam(0.0, True)
    b.row(0.0, "PinHeader", "JT")
    right = [(21, 0, 0), (21, 5.2, 0.8), (w, 5.2, 2.0), (w, h, 2.0), (21, h, 0)]
    for s in (1, -1):
        L.shape(b, [(CX + s * u, y, r) for u, y, r in right], closed=False)
    b.seam(h, False)
    b.row(h, "PinSocket", "JB")
    le, re = CX - w, CX + w                                      # the two side edges
    battery_parts(b, {
        "BT1": (CX, 15.7, 0), "J1": (le + 3.7, 32.0, 270), "R1": (-3.9, 29.6), "R2": (-3.9, 31.8),
        "SW1": (-5.2, 41.9, 0), "C8": (2.5, 28.6), "U2": (2.5, 31.8), "C9": (2.5, 35.0), "D1": (2.5, 37.4),
        "U1": (19.0, 31.2), "L1": (28.3, 31.2), "C1": (34.2, 30.4, 90), "C3": (17.0, 35.4), "C4": (21.2, 35.4), "C5": (25.4, 35.4),
        "C6": (29.6, 35.4), "R3": (17.0, 37.7), "R6": (21.2, 37.7), "J4": (16.6, 43.0), "SW2": (28.0, 38.6),
        "R4": (49.8, 29.0), "U3": (49.8, 32.2), "C7": (49.8, 35.4), "R5": (55.0, 29.0), "U4": (55.0, 32.2), "Q1": (55.0, 36.2),
        "J2": (re - 6.25, 32.2), "J3": (re - 3.5, 40.2)})
    for t, x, y, z in (("+", CX - 30.5, 15.7, 2.5), ("-", CX + 24.5, 15.7, 2.5), ("+", re - 8.6, 32.2, 1.2), ("-", re - 8.6, 30.0, 1.2), ("+", re - 7.0, 41.2, 1.2), ("-", re - 7.0, 37.6, 1.2),
                       ("5V", 16.6, 41.1, 0.8), ("GND", 19.3, 41.1, 0.8), ("5V ON", 24.0, 41.1, 0.8),
                       ("ONLY 1 CELL", 52.4, 41.0, 0.8)):
        b.text(t, x, y, z, bold=True)
    for t, x in (("OFF", -12.4), ("ON", 2.1)):
        b.text(t, x, 41.9, 0.8, bold=True, rot=90)
    # outlines: name, left, right, top, bottom
    for name, a, c, y0, y1 in (("USB-C IN", le + 0.5, -1.3, 26.8, 37.0),
                               ("CHARGE + 5V", 14.9, 35.8, 26.8, 45.4), ("PROTECTION", 46.9, 57.6, 26.8, 38.6),
                               ("BATTERY", 58.2, re - 0.5, 26.8, 42.6)):
        b.box(name, a, c, y0, y1)
    b.group("3.3V", -0.6, 5.3, 26.8, 45.7)                       # with the switch: an L shape
    for p, q in (((-0.6, 26.8), (-0.6, 37.7)), ((le + 0.5, 37.7), (-0.6, 37.7))):
        b.silk_line(p, q, 0.2)
    b.pin_names(37.8, (BS,))
    b.logo(CX, 15.0, 1.3)
    b.text("powered by workshop-diy.org", CX, 21.3, 0.9, layer=BS)
    b.text("11 LI-ION 90", 52.0, 23.5, 1.2, layer=BS, bold=True)


# ============================================== 12: robot on one Li-ion cell
def robot_lion(b):
    """Board 8's robot with board 11's battery circuit. The 18650 lies across, behind the wheels; the
    caster sits under it, turned 90 degrees. Motors straight from the cell (3.0 to 4.2 V) behind the
    switch, so the IP5306 can sleep; 3V for the micro:bit from the AP2112K."""
    h, by, w = 77.6, 50.0, 40.5
    le, re = CX - w, CX + w
    b.seam(0.0, True)
    b.row(0.0, "PinHeader", "JT")
    right = [(21, 0, 0), (21, 2.4, 0.8), (24.2, 2.4, 1.0), (27.5, 6.4, 1.5), (27.5, 34.0, 1.5), (32.6, 39.4, 1.5),
             (w, 39.4, 2.0), (w, h, 2.0), (21, h, 0)]
    for s in (1, -1):
        L.shape(b, [(CX + s * u, y, r) for u, y, r in right], closed=False)
    b.seam(h, False)
    b.row(h, "PinSocket", "JB")
    b.window(20.5, 11.6, 31.5, 23.4, 1.0)                        # only to save weight
    for x in (3.5, 32.0):
        b.window(x, 44.0, x + 16.5, 56.0, 1.0)
    n20 = [("bracket_n20_m2.wrl", (0, 0, 0.6), (0, 0, 0)), ("motor_n20.step", (-8.1, 0, -6.0), (0, 90, 0)),
           ("wheel_n20_43x19.step", (-19.9, 0, 0.6), (0, 0, 0))]
    L.mech(b, "M1", "N20 left", 2.0, 17.0, ((0, -9), (0, 9)), 2.2, n20)
    L.mech(b, "M2", "N20 right", 50.0, 17.0, ((0, -9), (0, 9)), 2.2, n20, rot=180)
    L.mech(b, "CST1", "W420 ball caster", CX, 49.5, ((-20, 0), (20, 0)), 3.2,
           [("caster_w420.step", (0, 0, -7.5), (0, 0, 0)), ("standoff_m3_6mm5_pair.wrl", (0, 0, 0.6), (0, 0, 0))], rot=90)
    b.block.append((CX, 17.0, 30.0, 6.1, 2))                     # the motors touch the back here
    for y in (29.5, 69.5):                                       # caster: screw head, spacer
        b.block.append((CX, y, 3.1, 3.1, 3))
    battery_parts(b, {
        "BT1": (CX, by, 0), "SW1": (-5.2, 64.3, 0), "J1": (-7.9, h - 3.7, 0), "R1": (0.8, 71.6), "R2": (0.8, 74.0),
        "C8": (17.0, 29.9), "U2": (17.0, 33.1), "C9": (17.0, 36.3), "D1": (17.0, 38.4),
        "U1": (34.8, 32.4), "L1": (43.9, 32.4), "C1": (49.7, 32.2, 90), "C3": (32.8, 36.6), "C4": (37.0, 36.6), "C5": (41.2, 36.6),
        "C6": (45.4, 36.6), "R3": (32.8, 38.5), "R6": (37.0, 38.5), "SW2": (15.9, 62.3), "J4": (31.0, 65.6),
        "R4": (49.8, 63.3), "U3": (49.8, 66.5), "C7": (49.8, 69.7), "R5": (55.0, 63.3), "U4": (55.0, 66.5), "Q1": (55.0, 70.5),
        "J2": (re - 6.25, 66.5), "J3": (re - 3.5, 74.5)}, i2c=False)
    put = putter(b)
    for s, m, q, d, ra, rb, jp, names in ((1, "A", "Q2", "D2", "R7", "R9", "JP1", ("P2", "P1", "P0")),
                                          (-1, "B", "Q3", "D3", "R8", "R10", "JP2", ("P0", "P1", "P2"))):
        x = CX - 15.0 * s                                        # motor driver, above its motor
        put("Resistor_SMD", R08, ra, x, 9.9, 0, "100", ("S" + m, "G" + m)[::s])
        put("Resistor_SMD", R08, rb, x, 12.2, 0, "100k", ("GND", "G" + m)[::s])
        fp = put("Package_TO_SOT_SMD", "SOT-23_Handsoldering", q, x, 16.0, 270, "AO3400A", ("G" + m, "GND", "M" + m))
        for p in fp.Pads():
            if p.GetNumber() == "2":
                p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        put("Diode_SMD", "D_SOD-123", d, x, 20.3, 0 if s > 0 else 180, "B5819W", ("VSYS", "M" + m))
        for u, net, t in ((17.5, "VSYS", "+"), (14.0, "M" + m, "-")):
            b.pad_fp("W" + m + t, CX - u * s, 25.8, net, 2.2, 1.1)
            b.text(t, CX - (u + 1.9 if t == "+" else u - 1.9) * s, 25.8, 1.0, bold=True)
        jx = CX - 8.05 * s if s > 0 else 33.25
        b.jumper(jp, jx, 2.95, names, "S" + m)
        b.text(("LEFT: P0", "RIGHT: P1")[s < 0], jx, 1.1, 0.8, bold=True)
        for i, n in enumerate(names):
            b.text(n, jx + 1.9 * (i - 1), 4.9, 0.8)
        for k in range(5):                                       # speed stripes on the wings
            y = 11.6 + 2.2 * k
            b.silk_line((CX + s * 24.4, y + 1.4), (CX + s * 26.6, y), 0.45)
    put("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C10", 4.4, 33.6, 0, "470uF 10V", ("VSYS", "GND"))
    for n, y in (("SCL", 31.6), ("SDA", 35.6)):
        b.pad_fp(n, 11.6, y, n, 1.8, 0.9)
        b.text(n, 11.6, y + 1.7, 0.8)
    for t, x, y, z in (("+", CX - 30.5, by, 2.5), ("-", CX + 24.5, by, 2.5), ("+", re - 8.6, 66.5, 1.2), ("-", re - 8.6, 64.3, 1.2),
                       ("+", re - 7.0, 75.5, 1.2), ("-", re - 7.0, 71.9, 1.2), ("5V", 31.0, 63.7, 0.8), ("GND", 33.7, 63.7, 0.8),
                       ("5V ON", 19.2, 69.3, 0.8), ("ONLY 1 CELL", 52.2, 74.8, 0.8)):
        b.text(t, x, y, z, bold=True)
    for t, x in (("OFF", -12.6), ("ON", 2.2)):
        b.text(t, x, 64.3, 0.8, bold=True, rot=90)
    for name, a, c, y0, y1 in (("3.3V", 13.8, 20.4, 28.2, 39.3), ("CHARGE + 5V", 30.0, 51.6, 28.4, 39.3),
                               ("PROTECTION", 46.9, 57.6, 61.1, 72.9), ("BATTERY", 58.2, re - 0.5, 61.1, 76.9)):
        b.box(name, a, c, y0, y1)
    b.text("USB-C IN", 0.6, 76.3, 0.8, bold=True)
    b.pin_names(6.3, (FS,))
    b.pin_names(69.6, (BS,))
    b.logo(39.4, 8.0, 0.72, BS)
    b.text("powered by", 12.2, 6.6, 0.8, layer=BS)
    b.text("workshop-diy.org", 12.2, 8.3, 0.95, layer=BS, bold=True)
    b.text("12 ROBOT LI-ION", CX, 61.8, 1.2, layer=BS, bold=True)


# ======================================= 10: NeoPixels around a pen hole
PEN = 12.0


def neopixel(b):
    """Eight 5050 NeoPixels in a ring around a hole for a felt pen. They need 3.5 V or more:
    5 V comes from the LiPo board, minus 0.7 V in D9 so that the 3 V signal is high enough."""
    h, cy, ring = 32.6, 17.7, 10.15
    b.outline(h)
    put = putter(b)
    b.edge_arc((CX - PEN / 2, cy), (CX, cy - PEN / 2), (CX + PEN / 2, cy))
    b.edge_arc((CX + PEN / 2, cy), (CX, cy + PEN / 2), (CX - PEN / 2, cy))
    for i in range(8):                                           # anticlockwise from the left
        a = math.radians(-90 - 45 * i)
        put("LED_SMD", "LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm", f"D{i + 1}", CX + ring * math.sin(a), cy - ring * math.cos(a),
            90 + 45 * i, "XL-5050RGBC-2812B", ("LEDV", f"DO{i + 1}" if i < 7 else "", "GND", "DIN" if i == 0 else f"DO{i}"))
    put("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "J1", 7.4, 10.9, 90, "5V IN", ("V5", "GND"))
    put("Resistor_SMD", R08, "R1", 8.9, 6.5, 0, "470", ("SIG", "DIN"))
    put("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C1", 7.35, 16.6, 0, "470uF 10V", ("LEDV", "GND"))
    put("Diode_THT", "D_DO-41_SOD81_P7.62mm_Horizontal", "D9", 44.9, 15.9, 90, "1N4007", ("V5D", "V5"))
    C08 = "C_0805_2012Metric_Pad1.18x1.45mm_HandSolder"
    put("Capacitor_SMD", C08, "C2", 41.4, 9.6, 90, "100nF", ("LEDV", "GND"))
    put("Capacitor_SMD", C08, "C3", 41.4, 18.2, 90, "100nF", ("LEDV", "GND"))
    b.jumper("JP1", 17.95, 2.95, ("P2", "P1", "P0"), "SIG")
    b.jumper("JP2", 33.25, 2.95, ("V5D", "", "3V"), "LEDV")
    b.jumper_text(17.95, 2.95, "DATA", ("P2", "P1", "P0"), 0.8)
    b.jumper_text(33.25, 2.95, "POWER", ("5V", "", "3V"), 0.8)
    b.text("5V", 7.4, 9.1, 0.8, bold=True)
    b.text("GND", 10.1, 9.1, 0.8, bold=True)
    b.group("5V IN", 5.4, 12.1, 8.0, 20.2)
    b.group("FILTER", 46.6, 39.9, 6.4, 20.6)
    b.pin_names(24.4, (BS,))
    b.logo(CX, 28.4, 0.85)
    b.text("10 NEOPIXEL", CX, 6.6, 1.0, layer=BS, bold=True)


BOARDS = {
    "plug_1_base": (Plug, base, {}), "plug_2_lights": (Plug, lights, {}),
    "plug_3_servo": (Plug, servo, {}), "plug_4_servo90": (Plug, servo90, {}),
    "plug_5_oled": (Plug, oled, {}), "plug_6_joystick": (Plug, joystick, {}),
    "plug_7_buttons": (Plug, buttons, {}),
    "plug_8_robot": (PlugRobot, robots(L.robot), ROBOT_W),
    "plug_8_robot_tht": (PlugRobot, robots(L.robot_tht), ROBOT_W),
    "plug_9_lipo": (Plug, lipo, {"VBUS": 0.5, "V5": 0.8, "BAT": 0.8, "BATIN": 0.8, "SW": 0.8, "GND": 0.3, "BM": 0.8,
                                 "VSYS": 0.4, "V33": 0.4, "3V": 0.3}),
    "plug_11_battery90": (Plug, battery90, {"VBUS": 0.5, "V5": 0.8, "BAT": 0.8, "BATIN": 0.8, "SW": 0.8, "GND": 0.3, "BM": 0.8,
                                            "VSYS": 0.4, "V33": 0.4, "3V": 0.3}),
    "plug_12_robot_lion": (Plug, robot_lion, {"VBUS": 0.5, "V5": 0.8, "BAT": 0.8, "BATIN": 0.8, "SW": 0.8, "GND": 0.3, "BM": 0.8,
                                              "VSYS": 0.8, "MA": 0.6, "MB": 0.6, "V33": 0.4, "3V": 0.4}),
    "plug_10_neopixel": (Plug, neopixel, {"GND": 0.4, "3V": 0.4, "LEDV": 0.4, "V5": 0.5, "V5D": 0.5}),
}


def pour(path, net):
    """Copper on both faces around the tracks: carries the current back and spreads the heat.
    Done on the saved file, in its own process: the filler crashes on a board still in the making."""
    code = f"""
import pcbnew
from pcbnew import FromMM as mm
b = pcbnew.LoadBoard({path!r})
box = b.GetBoardEdgesBoundingBox()
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNetCode(b.FindNet({net!r}).GetNetCode())
    o = z.Outline()
    o.NewOutline()
    for x, y in ((box.GetLeft(), box.GetTop()), (box.GetRight(), box.GetTop()), (box.GetRight(), box.GetBottom()),
                 (box.GetLeft(), box.GetBottom())):
        o.Append(x, y)
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetThermalReliefGap(mm(0.3))
    z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard({path!r}, b)
"""
    subprocess.run([sys.executable, "-c", code], check=True, stdout=subprocess.DEVNULL)


def main():
    gc.disable()
    args = [a for a in sys.argv[1:] if a != "--route"]
    out, again, only = (args or ["."])[0], "--route" in sys.argv, args[1:]
    store = os.path.join(HERE, "plug_routes.json")
    routes = json.load(open(store)) if os.path.exists(store) else {}
    todo = [n for n in BOARDS if not only or n in only]
    if len(todo) > 1:                                            # one process each
        for n in todo:
            subprocess.run([sys.executable, os.path.abspath(__file__), out, n] + ["--route"] * again, check=True)
        return
    for name in todo:
        cls, build, widths = BOARDS[name]
        print(name)
        b = cls().at(0)
        build(b)
        if again or name not in routes:
            r = b.route({**WIDTH, **widths}, int(os.environ.get("TRIES", "60")))
            if r:
                routes[name] = r
                text = ",\n".join(json.dumps(k) + ": [\n" + ",\n".join(json.dumps(i) for i in v) + "]"
                                  for k, v in sorted(routes.items()))
                open(store, "w").write("{" + text + "}\n")
            else:
                routes.pop(name, None)
        b.draw(routes.get(name, []))
        path = os.path.join(out, name, name + ".kicad_pcb")
        b.save(path)
        if build in (lipo, battery90, robot_lion):
            pour(path, "GND")
        sys.stdout.flush()
        os._exit(0)                                              # pcbnew may crash while Python tidies up


if __name__ == "__main__":
    main()
