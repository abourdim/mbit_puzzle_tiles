#!/usr/bin/env python3
"""
micro:bit ladder: 3 generic boards that chain downwards (KiCad pcbnew API).

  board_1_base   : screws onto the micro:bit V2's 5 rings (M3)
  board_2_lights : 3x 5 mm LED, pins chosen with solder jumpers
  board_3_servo  : SG90 screwed into a cut-out, own 6 V terminal, pin by jumper

Every board is 42 mm wide at the joint and hands on the same 6 contacts:
GND P0 P1 P2 3V GND. Socket on the top edge, knob on the bottom edge, so any
board with this joint can be added at the bottom.

Each board is drawn in its own frame (mm): x as on the micro:bit (centre x = 26),
y = 0 at its top seam, growing downwards. The base uses the frame of gen_tiles.py
(rings at y = 4, micro:bit edge at y = 10.86).

Usage: python3 gen_ladder.py <outdir>
"""
import math
import os
import sys

import pcbnew
from pcbnew import VECTOR2I, FromMM

import gen_tiles as g

F, B, FS, BS = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.F_SilkS, pcbnew.B_SilkS

# ------------------------------------------------- the joint (same everywhere)
CX, X0, X1 = 26.0, 5.0, 47.0
JOINT = [(-16.5, "GND"), (-11.0, "P0"), (-5.5, "P1"),
         (5.5, "P2"), (11.0, "3V"), (16.5, "GND")]
BUS = [(CX + dx, net) for dx, net in JOINT]
WIDTH = {"GND": 0.6, "3V": 0.5, "P0": 0.3, "P1": 0.3, "P2": 0.3}

BASE_H, LIGHTS_H, SERVO_H = 13.6, 16.0, 24.0      # y of each board's bottom seam


class Ladder(g.Builder):
    def at(self, y):
        """Following items are drawn y mm further down the page."""
        g.OY = 40.0 + y
        return self

    def joint_edge(self, y, socket):
        """Horizontal seam at y from X0 to X1: knob pointing down, or the
        matching cut-out (socket) below the edge. Plus the 6 half-holes."""
        gap = g.SOCKET_GAP if socket else 0.0
        n, r = g.KNOB_NECK + gap, g.KNOB_R + gap
        cy = y + g.KNOB_CX
        yi = cy - math.sqrt(r * r - n * n)
        self.edge_line((X0, y), (CX - n, y))
        self.edge_line((CX - n, y), (CX - n, yi))
        self.edge_arc((CX - n, yi), (CX, cy + r), (CX + n, yi))
        self.edge_line((CX + n, yi), (CX + n, y))
        self.edge_line((CX + n, y), (X1, y))
        self.count = getattr(self, "count", 0) + 1
        for i, (x, net) in enumerate(BUS):
            self.pad_fp(f"J{self.count}0{i + 1}", x, y, net, g.CAST_PAD, g.CAST_DRILL,
                        castellated=True)

    def jumper(self, ref, x, y, nets, common):
        """Pin selector: a common bar on top, one pad per pin below it.
        One blob of solder joins the bar to the chosen pin."""
        fp = pcbnew.FOOTPRINT(self.board)
        fp.SetReference(ref)
        fp.SetValue("pin select")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES
                         | pcbnew.FP_ALLOW_SOLDERMASK_BRIDGES)
        fp.SetPosition(g.P(x, y))
        pads = [("C", 0.0, -0.7, 5.2, 1.0, common)]
        pads += [(str(i + 1), (i - 1) * 1.9, 0.7, 1.4, 1.2, n) for i, n in enumerate(nets)]
        for num, px, py, w, h, net in pads:
            pad = pcbnew.PAD(fp)
            pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
            pad.SetShape(pcbnew.PAD_SHAPE_RECT)
            pad.SetSize(VECTOR2I(FromMM(w), FromMM(h)))
            ls = pcbnew.LSET()
            ls.AddLayer(pcbnew.F_Cu)
            ls.AddLayer(pcbnew.F_Mask)
            pad.SetLayerSet(ls)
            pad.SetNumber(num)
            fp.Add(pad)
            pad.SetPosition(g.P(x + px, y + py))
            if hasattr(pad, "SetPos0"):
                pad.SetPos0(VECTOR2I(FromMM(px), FromMM(py)))
            pad.SetNet(self.net(net))
        self.board.Add(fp)

    def bus_names(self, y, layer, size=0.9):
        for x, net in BUS:
            self.text(net, x, y, size, layer=layer, bold=True)


# ============================================================== board 1: base
def base(b: Ladder):
    top, x0, x1, r, rt, h = 1.5, 1.2, 50.8, 2.0, 0.8, BASE_H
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
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 12.3))
    b.corner(3.0, 12.3, 2.0, "tr")
    b.corner(3.0, 8.5, 1.8, "bl")
    b.edge_line((x0, 8.5), (x0, top + r))
    b.corner(x0 + r, top + r, r, "tl")

    for name, rx in g.RINGS:
        fp = b.pad_fp("H_" + name, rx, g.RING_Y, name, g.RING_PAD, g.RING_DRILL,
                      slot=g.RING_SLOT)
        b.set_model(fp, g.SCREW_MODEL)
    b.model_fp("MB1", "micro:bit V2", CX, g.MB_BOTTOM, g.MICROBIT_MODEL, z=0.05)

    # Only B.Cu under the micro:bit (y < 10.86), and clear of the nuts (y > 7.2)
    ring, y = dict(g.RINGS), g.RING_Y
    b.track([(ring["P0"], y), (ring["P0"], 8.0), (9.4, 8.0), (15.0, h)], "P0", B, 0.3)
    b.track([(ring["P1"], y), (ring["P1"], h - 20.5 + ring["P1"]), (20.5, h)], "P1", B, 0.3)
    b.track([(ring["P2"], y), (ring["P2"], h - 5.5), (31.5, h)], "P2", B, 0.3)
    b.track([(ring["3V"], y), (ring["3V"], 12.3), (37.0, 12.73), (37.0, h)], "3V", B, 0.5)
    b.track([(ring["GND"], y), (ring["GND"], h - 5.09), (42.5, h)], "GND", B, 0.6)
    b.track([(42.5, h), (42.5, 11.75), (9.5, 11.75), (9.5, h)], "GND", F, 0.6)

    for name, rx in g.RINGS:
        b.text(name, rx, 8.4, 1.0, layer=BS, bold=True)
    b.bus_names(11.75, FS, 0.8)
    b.text("1 BASE", CX, 12.1, 1.0, layer=BS, bold=True)


# ============================================================ board 2: lights
def lights(b: Ladder):
    h = LIGHTS_H
    b.joint_edge(0.0, socket=True)
    b.edge_line((X1, 0), (X1, h))
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 0))
    for x, net in BUS:
        b.track([(x, 0), (x, h)], net, B, WIDTH[net])

    LY, RY = 11.1, 11.5
    d, res = {}, {}
    for ref, kx, rot, col, suffix in (("D1", 10.98, 0, "RED", ""),
                                      ("D2", 27.27, 180, "YELLOW", "_Yellow"),
                                      ("D3", 38.48, 0, "GREEN", "_Green")):
        d[ref] = b.footprint("LED_THT", "LED_D5.0mm", ref, kx, LY, rot=rot, value=col,
                             model="LED_D5.0mm" + suffix)
    for ref, x, val in (("R1", 16.85, "220"), ("R2", 21.5, "220"), ("R3", 44.4, "100")):
        res[ref] = b.footprint("Resistor_SMD", "R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
                               ref, x, RY, rot=-90, value=val, model="R_1206_3216Metric")
    for fp, n1, n2 in ((d["D1"], "GND", "RED_A"), (d["D2"], "GND", "YEL_A"),
                       (d["D3"], "RG", "GRN_A"), (res["R1"], "RG", "RED_A"),
                       (res["R2"], "Y", "YEL_A"), (res["R3"], "3V", "GRN_A")):
        b.setnet(fp, 1, n1)
        b.setnet(fp, 2, n2)
    b.jumper("JP1", 12.6, 4.9, ("P2", "P1", "P0"), "RG")
    b.jumper("JP2", 36.4, 4.9, ("P0", "P1", "P2"), "Y")

    # P0, P1, P2 to both jumpers: three lanes below the socket (F.Cu)
    for net, y, xl, xv, xr in (("P0", 7.35, 14.5, 15.0, 34.5), ("P1", 8.0, 12.6, 20.5, 36.4),
                               ("P2", 8.65, 10.7, 31.5, 38.3)):
        b.track([(xl, 5.6), (xl, y), (xr, y), (xr, 5.6)], net, F)
        b.via(xv, y, net)
    # red + green pin
    b.track([(12.6, 4.2), (18.3, 4.2)], "RG", F)
    b.via(18.3, 4.2, "RG")
    b.track([(18.3, 4.2), (18.3, 13.2), (19.15, 14.05), (19.15, 14.5)], "RG", B)
    b.via(18.3, 9.95, "RG")
    b.track([(18.3, 9.95), (16.85, 9.95)], "RG", F)
    b.via(19.15, 14.5, "RG")
    b.track([(19.15, 14.5), (38.48, 14.5)], "RG", F)
    b.via(38.48, 14.5, "RG")
    b.track([(38.48, 14.5), (38.48, LY)], "RG", B)
    # yellow pin
    b.track([(36.4, 4.2), (33.0, 4.2)], "Y", F)
    b.via(33.0, 4.2, "Y")
    b.track([(33.0, 4.2), (33.0, 9.35)], "Y", B)
    b.via(33.0, 9.35, "Y")
    b.track([(33.0, 9.35), (22.1, 9.35), (21.5, 9.95)], "Y", F)
    # resistors -> LED anodes
    b.track([(16.85, 13.05), (15.47, 13.05), (13.52, LY)], "RED_A", F)
    b.track([(21.5, 13.05), (22.78, 13.05), (24.73, LY)], "YEL_A", F)
    b.track([(44.4, 13.05), (42.97, 13.05), (41.02, LY)], "GRN_A", F)
    # 3V -> R3, GND -> LEDs
    b.via(37.0, 2.3, "3V")
    b.track([(37.0, 2.3), (43.9, 2.3), (44.4, 2.8), (44.4, 9.95)], "3V", F, 0.4)
    b.track([(10.98, LY), (9.5, LY)], "GND", B, 0.4)
    b.track([(27.27, LY), (27.27, 13.0), (27.82, 13.55), (42.5, 13.55)], "GND", F, 0.3)
    b.via(42.5, 13.55, "GND")
    b.via(9.5, 13.8, "GND")                                # joins both GND rails
    b.track([(9.5, 13.8), (9.75, 14.05), (18.0, 14.05), (18.35, 13.7), (19.95, 13.7),
             (20.3, 14.05), (27.0, 14.05), (27.5, 13.55), (27.82, 13.55)], "GND", F)

    for t, x in (("R", 7.4), ("Y", 30.4), ("G", 35.2)):
        b.text(t, x, LY, 1.5, bold=True)
    b.text("220", 19.1, 12.4, 0.8, rot=90)
    b.text("100", 46.0, 11.5, 0.8, rot=90)
    for x0, names in ((10.7, ("P2", "P1", "P0")), (34.5, ("P0", "P1", "P2"))):
        for i, t in enumerate(names):
            b.text(t, x0 + 1.9 * i, 6.75, 0.8)
    b.text("R+G: P0", 12.6, 2.9, 0.9, bold=True)
    b.text("Y: P1", 36.4, 2.9, 0.9, bold=True)
    b.bus_names(2.0, BS)
    b.bus_names(14.0, BS)
    b.text("2 LIGHTS", 13.0, 5.5, 1.2, layer=BS, bold=True)


# ============================================================= board 3: servo
def servo(b: Ladder):
    h = SERVO_H
    b.joint_edge(0.0, socket=True)
    b.edge_line((X1, 0), (X1, h))
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 0))
    # cut-out for an SG90 lying flat, shaft on the left
    sx, sy, q = CX, 14.6, g.SV_R
    x0, x1, y0, y1 = sx - g.SV_W / 2, sx + g.SV_W / 2, sy - g.SV_H / 2, sy + g.SV_H / 2
    b.edge_line((x0 + q, y0), (x1 - q, y0))
    b.corner(x1 - q, y0 + q, q, "tr")
    b.edge_line((x1, y0 + q), (x1, y1 - q))
    b.corner(x1 - q, y1 - q, q, "br")
    b.edge_line((x1 - q, y1), (x0 + q, y1))
    b.corner(x0 + q, y1 - q, q, "bl")
    b.edge_line((x0, y1 - q), (x0, y0 + q))
    b.corner(x0 + q, y0 + q, q, "tl")
    b.servo_fp("SV1", sx, sy)

    # servo plug: 1 GND (brown), 2 V+ (red), 3 signal (orange)
    j1 = b.footprint("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical",
                     "J1", 6.76, 4.6, rot=90, value="SERVO")
    c1 = b.footprint("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C1", 34.25, 5.25,
                     rot=90, value="470uF 10V")
    # battery terminal, wires from the right edge: 1 VS (+), 2 GND (-)
    j2 = b.footprint("TerminalBlock_Phoenix",
                     "TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal",
                     "J2", 43.5, 5.47, rot=90, value="4xAA")
    for fp, nets in ((j1, ("GND", "VS", "SIG")), (c1, ("VS", "GND")), (j2, ("VS", "GND"))):
        for i, n in enumerate(nets):
            b.setnet(fp, i + 1, n)
    b.jumper("JP1", 17.5, 4.9, ("P0", "P1", "P2"), "SIG")

    # bus, around both ends of the servo (B.Cu)
    b.track([(15.0, 0), (15.0, 7.25), (8.4, 7.25), (8.4, 21.95), (15.0, 21.95), (15.0, h)],
            "P0", B, 0.3)
    b.track([(20.5, 0), (20.5, 7.75), (9.2, 7.75), (9.2, 21.45), (20.5, 21.45), (20.5, h)],
            "P1", B, 0.3)
    b.track([(31.5, 0), (31.5, 7.75), (42.8, 7.75), (42.8, 21.45), (31.5, 21.45), (31.5, h)],
            "P2", B, 0.3)
    b.track([(37.0, 0), (37.0, 7.2), (43.6, 7.2), (43.6, 21.95), (37.0, 21.95), (37.0, h)],
            "3V", B, 0.3)
    b.track([(9.5, 0), (9.5, 1.5), (6.76, 4.24), (6.76, 7.0), (6.6, 7.16), (6.6, 21.1),
             (9.5, h)], "GND", B, 0.6)
    b.track([(42.5, 0), (42.5, 1.5), (43.5, 2.5), (43.5, 2.93)], "GND", B, 0.6)
    b.track([(43.5, 2.93), (45.05, 2.93), (45.05, 6.8), (45.4, 7.15)], "GND", B, 0.35)
    b.track([(45.4, 7.15), (45.4, 21.1), (42.5, h)], "GND", B, 0.6)
    b.track([(9.5, h), (9.5, 22.9), (10.4, 22.0), (41.6, 22.0), (42.5, 22.9), (42.5, h)],
            "GND", F, 0.8)
    b.track([(34.25, 2.75), (43.5, 2.75)], "GND", F, 0.6)
    # servo supply (F.Cu): terminal -> capacitor -> plug
    b.track([(43.5, 5.47), (41.395, 7.575), (12.275, 7.575), (9.3, 4.6)], "VS", F, 0.7)
    b.track([(34.25, 7.575), (34.25, 5.25)], "VS", F, 0.7)
    # signal: jumper -> plug, pins -> jumper
    b.track([(17.5, 4.2), (12.24, 4.2), (11.84, 4.6)], "SIG", F)
    b.via(15.0, 6.6, "P0")
    b.track([(15.0, 6.6), (15.6, 6.0), (15.6, 5.6)], "P0", F)
    b.via(20.5, 6.6, "P1")
    b.track([(20.5, 6.6), (17.9, 6.6), (17.5, 6.2), (17.5, 5.6)], "P1", F)
    b.track([(31.5, 7.4), (22.6, 7.4), (21.9, 6.7), (21.9, 5.6)], "P2", B, 0.25)
    b.via(21.9, 5.6, "P2")
    b.track([(21.9, 5.6), (19.4, 5.6)], "P2", F)

    for x, t in ((6.76, "-"), (9.3, "+"), (11.84, "S")):
        b.text(t, x, 2.3, 1.0, bold=True)
    for i, t in enumerate(("P0", "P1", "P2")):
        b.text(t, 15.6 + 1.9 * i, 6.75, 0.8)
    b.text("SERVO: P2", 17.5, 2.9, 0.9, bold=True)
    b.text("+", 39.6, 5.6, 1.1, bold=True)
    b.text("-", 39.6, 2.9, 1.1, bold=True)
    b.text("6V NOT 3V", CX, 22.0, 1.0, bold=True)
    b.bus_names(22.2, BS, 0.8)
    b.text("3 SERVO", CX, 22.2, 1.0, layer=BS, bold=True)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, build in (("board_1_base", base), ("board_2_lights", lights),
                        ("board_3_servo", servo)):
        b = Ladder().at(0)
        build(b)
        b.save(os.path.join(out, name, name + ".kicad_pcb"))
    # preview only: the ladder, boards pulled 7.5 mm apart
    b, gap = Ladder(), 7.5
    base(b.at(0))
    lights(b.at(BASE_H + gap))
    servo(b.at(BASE_H + LIGHTS_H + 2 * gap))
    b.save(os.path.join(out, "ladder_preview", "ladder_preview.kicad_pcb"))


if __name__ == "__main__":
    main()
