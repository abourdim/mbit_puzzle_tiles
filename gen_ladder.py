#!/usr/bin/env python3
"""
micro:bit ladder: 7 generic boards that chain downwards (KiCad pcbnew API).

  board_1_base   : screws onto the micro:bit V2's 5 rings (M3)
  board_2_lights : 3x 5 mm LED, pins chosen with solder jumpers
  board_3_servo  : SG90 screwed into a cut-out, own 6 V terminal, pin by jumper
  board_4_servo90: the same with the servo upright, at 90 degrees
  board_5_oled   : 0.96 inch 128x64 SSD1306 I2C screen, SDA and SCL by jumper
  board_6_joystick: Xbox 360 analog stick, X, Y and button by jumper
  board_7_buttons: five 12 mm buttons on ONE pin, through a voltage divider

Both servo boards have a Schottky diode (1N5819) in series with the battery's +,
so swapped battery wires do nothing instead of killing the servo and capacitor.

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

BASE_H, LIGHTS_H, SERVO_H, SERVO90_H, OLED_H, JOY_H, KEYS_H = \
    13.6, 16.0, 24.0, 38.0, 36.8, 24.2, 41.5      # y of each board's bottom seam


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

    def jumper(self, ref, x, y, nets, common, flip=False):
        """Pin selector: a common bar on top, one pad per pin below it.
        One blob of solder joins the bar to the chosen pin. flip: bar at the bottom."""
        fp = pcbnew.FOOTPRINT(self.board)
        fp.SetReference(ref)
        fp.SetValue("pin select")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES
                         | pcbnew.FP_ALLOW_SOLDERMASK_BRIDGES)
        fp.SetPosition(g.P(x, y))
        k = -1 if flip else 1
        pads = [("C", 0.0, -0.7 * k, 5.2, 1.0, common)]
        pads += [(str(i + 1), (i - 1) * 1.9, 0.7 * k, 1.4, 1.2, n) for i, n in enumerate(nets)]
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

    def window(self, x0, y0, x1, y1, q):
        """Rectangular cut-out with rounded corners."""
        self.edge_line((x0 + q, y0), (x1 - q, y0))
        self.corner(x1 - q, y0 + q, q, "tr")
        self.edge_line((x1, y0 + q), (x1, y1 - q))
        self.corner(x1 - q, y1 - q, q, "br")
        self.edge_line((x1 - q, y1), (x0 + q, y1))
        self.corner(x0 + q, y1 - q, q, "bl")
        self.edge_line((x0, y1 - q), (x0, y0 + q))
        self.corner(x0 + q, y0 + q, q, "tl")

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


# ================================================== shared by both servo boards
def servo_plug(b: Ladder):
    """Top left corner: servo plug, pin jumper, and P0/P1/P2 to the jumper."""
    # 1 GND (brown), 2 V+ (red), 3 signal (orange)
    j1 = b.footprint("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical",
                     "J1", 6.76, 4.6, rot=90, value="SERVO")
    for i, n in enumerate(("GND", "VS", "SIG")):
        b.setnet(j1, i + 1, n)
    b.jumper("JP1", 17.5, 4.9, ("P0", "P1", "P2"), "SIG")
    b.track([(17.5, 4.2), (12.24, 4.2), (11.84, 4.6)], "SIG", F)
    b.via(15.0, 6.6, "P0")
    b.track([(15.0, 6.6), (15.6, 6.0), (15.6, 5.6)], "P0", F)
    b.via(20.5, 6.6, "P1")
    b.track([(20.5, 6.6), (17.9, 6.6), (17.5, 6.2), (17.5, 5.6)], "P1", F)
    b.via(21.9, 5.6, "P2")
    b.track([(21.9, 5.6), (19.4, 5.6)], "P2", F)
    for x, t in ((6.76, "-"), (9.3, "+"), (11.84, "S")):
        b.text(t, x, 2.3, 1.0, bold=True)
    for i, t in enumerate(("P0", "P1", "P2")):
        b.text(t, 15.6 + 1.9 * i, 6.75, 0.8)
    b.text("SERVO: P2", 17.5, 2.9, 0.9, bold=True)


def servo_power(b: Ladder, jx, jy, cx, cy, dx, dy):
    """Battery terminal (+ below, - above), capacitor, and the diode: current
    only flows from the terminal's + (BAT) to the servo's + (VS)."""
    j2 = b.footprint("TerminalBlock_Phoenix",
                     "TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal",
                     "J2", jx, jy, rot=90, value="4xAA")
    c1 = b.footprint("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C1", cx, cy,
                     rot=90, value="470uF 10V")
    # pad 1 = cathode (the stripe) at (dx, dy), the anode 7.62 mm above it
    d1 = b.footprint("Diode_THT", "D_DO-41_SOD81_P7.62mm_Horizontal", "D1", dx, dy,
                     rot=90, value="1N5819")
    for fp, nets in ((c1, ("VS", "GND")), (j2, ("BAT", "GND")), (d1, ("VS", "BAT"))):
        for i, n in enumerate(nets):
            b.setnet(fp, i + 1, n)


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

    servo_plug(b)
    servo_power(b, 43.5, 5.47, 34.25, 5.25, 45.4, 17.3)

    # bus, around both ends of the servo (B.Cu)
    b.track([(15.0, 0), (15.0, 7.25), (8.4, 7.25), (8.4, 21.95), (15.0, 21.95), (15.0, h)],
            "P0", B, 0.3)
    b.track([(20.5, 0), (20.5, 7.75), (9.2, 7.75), (9.2, 21.45), (20.5, 21.45), (20.5, h)],
            "P1", B, 0.3)
    b.track([(31.5, 0), (31.5, 7.75), (42.5, 7.75), (42.5, 21.45), (31.5, 21.45), (31.5, h)],
            "P2", B, 0.3)
    b.track([(37.0, 0), (37.0, 7.2), (43.05, 7.2), (43.05, 21.95), (37.0, 21.95), (37.0, h)],
            "3V", B, 0.3)
    b.track([(9.5, 0), (9.5, 1.5), (6.76, 4.24), (6.76, 7.0), (6.6, 7.16), (6.6, 21.1),
             (9.5, h)], "GND", B, 0.6)
    b.track([(42.5, 0), (42.5, 1.5), (43.5, 2.5), (43.5, 2.93)], "GND", B, 0.6)
    b.track([(43.5, 2.93), (45.05, 2.93), (45.05, 6.8), (43.75, 8.1)], "GND", B, 0.35)
    b.track([(43.75, 8.1), (43.75, 22.75), (42.5, h)], "GND", B, 0.6)
    b.track([(9.5, h), (9.5, 22.9), (10.4, 22.0), (41.6, 22.0), (42.5, 22.9), (42.5, h)],
            "GND", F, 0.8)
    b.track([(34.25, 2.75), (43.5, 2.75)], "GND", F, 0.6)
    # servo supply (F.Cu): terminal -> diode -> capacitor -> plug
    b.track([(43.5, 5.47), (45.4, 7.37), (45.4, 9.68)], "BAT", F, 0.8)
    b.track([(45.4, 17.3), (43.0, 14.9), (43.0, 8.4), (42.175, 7.575),
             (12.275, 7.575), (9.3, 4.6)], "VS", F, 0.7)
    b.track([(34.25, 7.575), (34.25, 5.25)], "VS", F, 0.7)
    b.track([(31.5, 7.4), (22.6, 7.4), (21.9, 6.7), (21.9, 5.6)], "P2", B, 0.25)

    b.text("+", 39.6, 5.6, 1.1, bold=True)
    b.text("-", 39.6, 2.9, 1.1, bold=True)
    b.text("6V NOT 3V", CX, 22.0, 1.0, bold=True)
    b.bus_names(22.2, BS, 0.8)
    b.text("3 SERVO", CX, 22.2, 1.0, layer=BS, bold=True)


# ================================================= board 4: servo upright, 90 deg
def servo90(b: Ladder):
    h = SERVO90_H
    b.joint_edge(0.0, socket=True)
    b.edge_line((X1, 0), (X1, h))
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 0))

    # board 3's cut-out turned 90 degrees: shaft at the bottom. Right of the middle,
    # so the upper ear screw sits beside the socket and the board can stay short
    sx, sy = 33.0, 20.8
    b.window(sx - g.SV_H / 2, sy - g.SV_W / 2, sx + g.SV_H / 2, sy + g.SV_W / 2, g.SV_R)
    b.servo_fp("SV1", sx, sy).SetOrientationDegrees(180 + 90)
    b.window(8.6, 11.2, 23.5, 33.0, 2.0)               # only to save weight

    servo_plug(b)
    servo_power(b, 43.5, 5.47, 43.3, 12.45, 45.4, 24.1)

    # bus (B.Cu): P0 and P1 between window and servo, P2 3V GND right of the servo
    b.track([(9.5, 0), (9.5, 1.5), (6.76, 4.24), (6.76, 35.26), (9.5, h)], "GND", B, 0.6)
    b.track([(15.0, 0), (15.0, 8.9), (16.0, 9.9), (24.4, 9.9), (25.3, 10.8), (25.3, 33.2),
             (24.1, 34.4), (16.0, 34.4), (15.0, 35.4), (15.0, h)], "P0", B, 0.3)
    b.track([(20.5, 0), (20.5, 8.6), (21.1, 9.2), (25.0, 9.2), (25.95, 10.15), (25.95, 33.5),
             (24.4, 35.05), (21.3, 35.05), (20.5, 35.85), (20.5, h)], "P1", B, 0.3)
    b.track([(31.5, 0), (31.5, 2.9), (38.85, 2.9), (39.85, 3.9), (39.85, 32.9), (37.25, 35.5),
             (35.9, 35.5), (34.3, 37.1), (32.4, 37.1), (31.5, h)], "P2", B, 0.3)
    b.track([(31.5, 2.9), (30.2, 4.2), (30.2, 7.2), (29.5, 7.9), (23.0, 7.9), (21.9, 6.8),
             (21.9, 5.6)], "P2", B, 0.25)
    b.track([(37.0, 0), (37.0, 1.7), (37.5, 2.2), (39.7, 2.2), (40.5, 3.0), (40.5, 34.5),
             (37.0, h)], "3V", B, 0.3)
    b.track([(42.5, 0), (42.5, 1.5), (43.5, 2.5), (43.5, 2.93), (41.6, 2.93), (41.6, 37.1),
             (42.5, h)], "GND", B, 0.6)
    b.track([(43.3, 9.95), (41.6, 9.95)], "GND", B, 0.6)
    # GND and the servo supply, side by side from right to left above the servo (F.Cu)
    b.track([(43.5, 2.93), (41.0, 2.93), (39.82, 1.75), (30.5, 1.75), (29.6, 2.65), (29.6, 6.8),
             (28.9, 7.5), (13.9, 7.5)], "GND", F, 0.6)
    b.via(13.9, 7.5, "GND")
    b.track([(13.9, 7.5), (12.9, 8.5), (6.76, 8.5)], "GND", B, 0.6)
    b.track([(43.5, 5.47), (45.4, 7.37), (45.4, 16.48)], "BAT", F, 0.8)
    b.track([(45.4, 24.1), (43.3, 22.0), (43.3, 12.45)], "VS", F, 0.7)
    b.track([(43.3, 12.45), (40.6, 9.75), (40.6, 4.0), (39.3, 2.7), (31.3, 2.7), (30.5, 3.5),
             (30.5, 7.7), (29.8, 8.4), (13.1, 8.4), (9.3, 4.6)], "VS", F, 0.6)

    b.text("+", 39.6, 5.6, 1.1, bold=True)
    b.text("-", 38.3, 4.2, 1.1, bold=True)
    b.text("6V NOT 3V", 6.8, 22.0, 1.0, bold=True, rot=90)
    for x, net in BUS:                               # P2 moved beside the ear screw
        b.text(net, 29.3 if net == "P2" else x, h - 1.8, 0.8, layer=BS, bold=True)
    b.text("4 SERVO 90", 15.5, 34.5, 1.0, layer=BS, bold=True)


# ============================================================= board 5: screen
OLED_MODEL = "${KIPRJMOD}/../3dmodels/oled_096.step"


def oled(b: Ladder):
    """0.96 inch module, 27.3 x 27.8 mm, 4-pin row 1.5 mm from its top edge, M2
    holes 1.9 mm from its edges (same module as github.com/abourdim/oled_boards)."""
    h = OLED_H
    b.joint_edge(0.0, socket=True)
    b.edge_line((X1, 0), (X1, h))
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 0))
    b.window(10.2, 12.4, 41.8, 29.3, 2.0)            # behind the screen, saves weight

    py = 8.3                                         # just below the socket
    j1 = b.footprint("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical",
                     "J1", CX - 3.81, py, rot=90, value="OLED 0.96in 128x64")
    b.set_model(j1, OLED_MODEL)
    for i, n in enumerate(("GND", "3V", "SCL", "SDA")):
        b.setnet(j1, i + 1, n)
    for i, x in enumerate((CX - 11.75, CX + 11.75)):
        fp = pcbnew.FootprintLoad(os.path.join(g.FP_LIB, "MountingHole.pretty"),
                                  "MountingHole_2.2mm_M2")
        fp.SetReference(f"H{i + 1}")
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(g.P(x, py - 1.5 + 27.8 - 1.9))
        b.board.Add(fp)
    b.jumper("JP1", 12.6, 4.9, ("P2", "P1", "P0"), "SCL")
    b.jumper("JP2", 36.4, 4.9, ("P0", "P1", "P2"), "SDA")

    # bus (B.Cu) in the two side rails
    b.track([(9.5, 0), (9.5, 2.2), (6.2, 5.5), (6.2, 33.5), (9.5, h)], "GND", B, 0.6)
    b.track([(15.0, 0), (15.0, 10.4), (8.6, 10.4), (8.0, 11.0), (8.0, 34.0), (9.3, 35.3),
             (14.3, 35.3), (15.0, 36.0), (15.0, h)], "P0", B, 0.3)
    b.track([(20.5, 0), (20.5, 11.05), (9.8, 11.05), (9.2, 11.65), (9.2, 29.2), (9.95, 29.95),
             (19.7, 29.95), (20.5, 30.75), (20.5, h)], "P1", B, 0.3)
    b.track([(31.5, 0), (31.5, 5.0), (32.6, 6.1), (32.6, 11.7), (42.2, 11.7), (42.8, 12.3),
             (42.8, 29.2), (42.05, 29.95), (32.3, 29.95), (31.5, 30.75), (31.5, h)],
            "P2", B, 0.3)
    b.track([(37.0, 0), (37.0, 10.4), (43.5, 10.4), (44.1, 11.0), (44.1, 33.9), (42.7, 35.3),
             (37.7, 35.3), (37.0, 36.0), (37.0, h)], "3V", B, 0.4)
    b.track([(42.5, 0), (42.5, 2.2), (45.8, 5.5), (45.8, 33.5), (42.5, h)], "GND", B, 0.6)
    b.track([(9.5, h), (9.5, 36.0), (10.4, 35.1), (41.6, 35.1), (42.5, 36.0), (42.5, h)],
            "GND", F, 0.5)
    # P0, P1, P2 to both jumpers: three lanes below the pins (F.Cu)
    for net, y, xl, xv, xr in (("P0", 10.4, 14.5, 15.0, 34.5), ("P1", 11.05, 12.6, 20.5, 36.4),
                               ("P2", 11.7, 10.7, 32.6, 38.3)):
        b.track([(xl, 5.6), (xl, y), (xr, y), (xr, 5.6)], net, F)
        b.via(xv, y, net)
    # jumper bars -> screen
    b.track([(12.6, 4.2), (17.5, 4.2), (17.5, 9.1), (18.15, 9.75), (26.7, 9.75), (27.27, 9.18),
             (27.27, py)], "SCL", F)
    b.track([(36.4, 4.2), (32.6, 4.2), (32.6, 7.0), (31.3, py), (29.81, py)], "SDA", F)
    # power
    b.via(9.5, 2.2, "GND")
    b.track([(9.5, 2.2), (18.6, 2.2), (19.2, 2.8), (19.2, 7.6), (19.9, py), (22.19, py)],
            "GND", F, 0.4)
    b.via(37.0, 2.2, "3V")
    b.track([(37.0, 2.2), (31.2, 2.2), (30.6, 2.8), (30.6, 5.6)], "3V", F, 0.4)
    b.via(30.6, 5.6, "3V")
    b.track([(30.6, 5.6), (30.6, 6.1), (31.4, 6.9), (31.4, 9.2), (30.85, 9.75), (25.4, 9.75),
             (24.73, 9.08), (24.73, py)], "3V", B, 0.4)

    for x0, names in ((10.7, ("P2", "P1", "P0")), (34.5, ("P0", "P1", "P2"))):
        for i, t in enumerate(names):
            b.text(t, x0 + 1.9 * i, 6.75, 0.8)
    b.text("SCL: P1", 12.6, 2.95, 0.9, bold=True)
    b.text("SDA: P0", 36.4, 2.95, 0.9, bold=True)
    for i, t in enumerate(("GND", "VCC", "SCL", "SDA")):
        for layer in (FS, BS):
            b.text(t, CX - 3.81 + 2.54 * i, 11.0, 0.8, layer=layer, bold=True)
    b.bus_names(h - 1.9, BS, 0.8)
    b.text("5 OLED 128x64", CX, 32.0, 1.0, layer=BS, bold=True)


# =========================================================== board 6: joystick
JOY_MODEL = "${KIPRJMOD}/../3dmodels/joystick_xbox360.step"


def joystick_fp(b: Ladder, ref, x, y, nets):
    """Xbox 360 type stick (ALPS RKJXP1224 and copies, also SparkFun COM-09032),
    push switch on the left, X potentiometer at the bottom, Y at the right.
    The two published footprints differ by up to 0.6 mm: holes are at the middle
    of both and a little larger, with a slot for the inner switch pins."""
    fp = pcbnew.FOOTPRINT(b.board)
    fp.SetReference(ref)
    fp.SetValue("Xbox 360 joystick")
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetPosition(g.P(x, y))
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    for i, (px, py, d, slot, size, net) in enumerate((
            (-2.52, 9.98, 1.1, 0, 1.7, "3V"), (0.0, 9.98, 1.1, 0, 1.7, "X"),
            (2.52, 9.98, 1.1, 0, 1.7, "GND"),
            (9.98, -2.52, 1.1, 0, 1.7, "GND"), (9.98, 0.0, 1.1, 0, 1.7, "Y"),
            (9.98, 2.52, 1.1, 0, 1.7, "3V"),
            (-7.94, 3.21, 1.2, 0.5, 1.9, "SW"), (-12.72, 3.21, 1.3, 0, 1.9, "GND"),
            (-7.94, -3.21, 1.2, 0.5, 1.9, ""), (-12.72, -3.21, 1.3, 0, 1.9, ""),
            (-6.65, -7.71, 1.6, 0, 2.4, ""), (6.65, -7.71, 1.6, 0, 2.4, ""),
            (-6.65, 7.71, 1.6, 0, 2.4, ""), (6.65, 7.71, 1.6, 0, 2.4, ""))):
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pad.SetShape(pcbnew.PAD_SHAPE_OVAL if slot else pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetSize(VECTOR2I(FromMM(size + slot), FromMM(size)))
        if slot:
            pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
        pad.SetDrillSize(VECTOR2I(FromMM(d + slot), FromMM(d)))
        pad.SetLayerSet(pad.PTHMask())
        pad.SetNumber(str(i + 1))
        fp.Add(pad)
        pad.SetPosition(g.P(x + px, y + py))
        if hasattr(pad, "SetPos0"):
            pad.SetPos0(VECTOR2I(FromMM(px), FromMM(py)))
        if net:
            pad.SetNet(b.net(net))
    b.set_model(fp, JOY_MODEL)
    b.board.Add(fp)


def joystick(b: Ladder):
    h, cy = JOY_H, 12.0
    b.joint_edge(0.0, socket=True)
    b.edge_line((X1, 0), (X1, h))
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 0))
    joystick_fp(b, "JS1", CX, cy, None)
    b.jumper("JP1", 8.6, 5.0, ("P2", "P1", "P0"), "SW")
    b.jumper("JP2", 41.5, 5.0, ("P2", "P1", "P0"), "Y")
    b.jumper("JP3", 8.6, 18.6, ("P2", "P1", "P0"), "X", flip=True)

    # bus (B.Cu), around the stick's pins
    b.track([(9.5, 0), (9.5, h)], "GND", B, 0.6)
    b.track([(15.0, 0), (15.0, h)], "P0", B, 0.3)
    b.track([(20.5, 0), (20.5, 1.6), (22.2, 3.3), (22.2, 20.7), (20.5, 22.4), (20.5, h)],
            "P1", B, 0.3)
    b.track([(31.5, 0), (31.5, 1.6), (29.8, 3.3), (29.8, 20.7), (31.5, 22.4), (31.5, h)],
            "P2", B, 0.3)
    b.track([(37.0, 0), (37.0, 7.0), (38.2, 8.2), (38.2, 15.8), (37.0, 17.0), (37.0, h)],
            "3V", B, 0.4)
    b.track([(42.5, 0), (42.5, h)], "GND", B, 0.6)
    # pins to the two jumpers on the left
    b.track([(6.7, 5.7), (6.7, 17.9)], "P2", F)
    b.track([(6.7, 11.6), (29.8, 11.6)], "P2", F)
    b.via(29.8, 11.6, "P2")
    for y0, yp, y1 in ((5.7, 10.95, 10.3), (17.9, 12.25, 12.9)):
        b.track([(8.6, y0), (8.6, yp), (22.2, yp)], "P1", F)
        b.via(22.2, yp, "P1")
        b.track([(10.5, y0), (10.5, y1), (15.0, y1)], "P0", F)
        b.via(15.0, y1, "P0")
    # and to the one on the right, below the socket
    b.via(29.8, 6.75, "P2")
    b.track([(29.8, 6.75), (39.6, 6.75), (39.6, 5.7)], "P2", F)
    b.via(22.2, 7.4, "P1")
    b.track([(22.2, 7.4), (41.5, 7.4), (41.5, 5.7)], "P1", F)
    b.via(15.0, 7.0, "P0")
    b.track([(15.0, 7.0), (19.0, 7.0), (20.05, 8.05), (43.4, 8.05), (43.4, 5.7)], "P0", F)
    # stick -> jumper bars
    b.track([(35.98, cy), (44.8, cy), (45.7, 11.1), (45.7, 5.4), (44.6, 4.3), (41.5, 4.3)],
            "Y", F)
    b.track([(8.6, 19.3), (11.2, 19.3), (13.5, 21.6), (21.9, 21.6), (22.3, 22.0), (22.3, 22.75),
             (22.75, 23.2), (25.6, 23.2), (26.0, 22.8), (26.0, 21.98)], "X", F)
    b.track([(18.06, 15.21), (16.9, 14.05), (16.2, 13.35), (16.2, 4.3)], "SW", B)
    b.via(16.2, 4.3, "SW")
    b.track([(16.2, 4.3), (8.6, 4.3)], "SW", F)
    # power
    b.track([(35.98, 14.52), (38.2, 14.52)], "3V", B, 0.4)
    b.via(37.0, 18.0, "3V")
    b.track([(37.0, 18.0), (36.5, 17.5), (24.3, 17.5), (23.48, 18.32), (23.48, 21.98)],
            "3V", F, 0.4)
    b.track([(35.98, 9.48), (42.5, 9.48)], "GND", F, 0.4)
    b.via(42.5, 9.48, "GND")
    b.track([(28.52, 21.98), (42.5, 21.98)], "GND", F, 0.4)
    b.via(42.5, 21.98, "GND")
    b.track([(13.28, 15.21), (9.5, 15.21)], "GND", B, 0.4)
    b.track([(13.28, 15.21), (14.67, 16.6), (42.5, 16.6)], "GND", F, 0.4)
    b.via(42.5, 16.6, "GND")

    for cx, y in ((8.6, 6.95), (41.5, 6.95), (8.6, 16.65)):
        for i, t in enumerate(("P2", "P1", "P0")):
            b.text(t, cx + (i - 1) * 1.9, y, 0.8)
    b.text("BTN", 8.6, 2.9, 0.9, bold=True)
    b.text("Y: P1", 41.5, 2.9, 0.9, bold=True)
    b.text("X: P0", 8.6, 20.8, 0.9, bold=True)
    b.bus_names(h - 1.9, BS, 0.8)
    b.text("6 JOYSTICK", CX, 18.5, 1.0, layer=BS, bold=True)


# ============================================================ board 7: buttons
# voltage divider: 10k from KEY to 3V, each button connects KEY to GND through its
# resistor. Readings of a 10-bit ADC: centre 0, up 184, left 414, right 614, down 814,
# nothing pressed 1023.
def button(b: Ladder, ref, x, y, upright, pads):
    """12 x 12 mm button centred on (x, y). pads: nets of its 4 pins, left/right and
    top/bottom: (TL, TR, BL, BR). None = not used (joined to its twin inside)."""
    k = (x - 2.5, y + 6.25) if upright else (x - 6.25, y - 2.5)
    fp = b.footprint("Button_Switch_THT", "SW_PUSH-12mm", ref, *k, rot=90 if upright else 0,
                     value="12x12 mm")
    for item in list(fp.GraphicalItems()):       # neighbours sit closer than its courtyard
        if item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.F_SilkS):
            fp.Remove(item)
    for p in fp.Pads():
        px, py = pcbnew.ToMM(p.GetPosition().x) - g.OX, pcbnew.ToMM(p.GetPosition().y) - g.OY
        net = pads[(px > x) + 2 * (py > y)]
        if net:
            p.SetNet(b.net(net))


def buttons(b: Ladder):
    h = KEYS_H
    b.joint_edge(0.0, socket=True)
    b.edge_line((X1, 0), (X1, h))
    b.joint_edge(h, socket=False)
    b.edge_line((X0, h), (X0, 0))
    up, mid, down = 7.9, 21.1, 34.3
    button(b, "SW1", CX, up, False, (None, "K_UP", "KEY", "KEY"))
    button(b, "SW2", 13.4, mid, True, (None, "KEY", "K_LEFT", "KEY"))
    button(b, "SW3", CX, mid, True, ("KEY", "GND", "KEY", None))
    button(b, "SW4", 38.6, mid, True, ("KEY", None, "KEY", "K_RIGHT"))
    button(b, "SW5", CX, down, False, ("KEY", "KEY", "K_DOWN", None))
    for ref, x, y, rot, val, n1, n2 in (
            ("R1", 39.2, 9.0, 0, "10k", "KEY", "3V"), ("R2", 39.2, 5.4, 0, "2k2", "K_UP", "GND"),
            ("R3", 10.9, 31.5, -90, "6k8", "K_LEFT", "GND"),
            ("R4", 41.1, 31.5, -90, "15k", "K_RIGHT", "GND"),
            ("R5", 15.6, 36.8, 180, "39k", "K_DOWN", "GND")):
        fp = b.footprint("Resistor_SMD", "R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
                         ref, x, y, rot=rot, value=val, model="R_1206_3216Metric")
        b.setnet(fp, 1, n1)
        b.setnet(fp, 2, n2)
    b.jumper("JP1", 10.6, 4.4, ("P2", "P1", "P0"), "KEY")

    # bus (B.Cu), between the buttons' pins
    b.track([(9.5, 0), (9.5, 9.0), (7.4, 11.1), (7.4, 32.0), (9.5, 34.1), (9.5, h)], "GND", B, 0.6)
    b.track([(15.0, 0), (15.0, 11.0), (13.4, 12.6), (13.4, 29.6), (15.0, 31.2), (15.0, h)],
            "P0", B, 0.3)
    b.track([(20.5, 0), (20.5, 1.8), (22.15, 3.45), (22.15, 38.7), (20.5, 40.35), (20.5, h)],
            "P1", B, 0.3)
    b.track([(31.5, 0), (31.5, 1.8), (29.85, 3.45), (29.85, 38.7), (31.5, 40.35), (31.5, h)],
            "P2", B, 0.3)
    b.track([(37.0, 0), (37.0, 10.5), (38.6, 12.1), (38.6, 29.6), (37.0, 31.2), (37.0, h)],
            "3V", B, 0.4)
    b.track([(42.5, 0), (42.5, 9.0), (44.6, 11.1), (44.6, 32.0), (42.5, 34.1), (42.5, h)],
            "GND", B, 0.6)
    # jumper
    for net, x, y, xv in (("P0", 12.5, 7.2, 15.0), ("P1", 10.6, 7.85, 22.15),
                          ("P2", 8.7, 8.5, 29.85)):
        b.track([(x, 5.1), (x, y), (xv, y)], net, F)
        b.via(xv, y, net)
    b.track([(10.6, 3.7), (16.6, 3.7)], "KEY", F)
    b.via(16.6, 3.7, "KEY")
    b.track([(16.6, 3.7), (17.3, 4.4), (17.3, 13.45), (15.9, 14.85)], "KEY", B)
    # KEY joins one side of all five buttons (F.Cu)
    b.track([(15.9, 14.85), (15.9, 27.35)], "KEY", F)
    b.track([(15.9, 14.85), (23.5, 14.85), (23.5, 29.0), (20.7, 31.8), (19.75, 31.8)], "KEY", F)
    b.track([(19.75, 14.85), (19.75, 10.4), (32.25, 10.4), (33.65, 9.0), (37.65, 9.0)], "KEY", F)
    b.track([(19.75, 31.8), (32.25, 31.8), (36.1, 27.95), (36.1, 14.85)], "KEY", F)
    # each button to its resistor, resistors to GND
    b.track([(32.25, 5.4), (37.65, 5.4)], "K_UP", F)
    b.track([(40.75, 5.4), (42.5, 5.4)], "GND", F)
    b.via(42.5, 5.4, "GND")
    b.track([(10.9, 27.35), (10.9, 29.95)], "K_LEFT", F)
    b.track([(10.9, 33.05), (9.5, 34.45)], "GND", F)
    b.via(9.5, 34.45, "GND")
    b.track([(41.1, 27.35), (41.1, 29.95)], "K_RIGHT", F)
    b.track([(41.1, 33.05), (42.5, 34.45)], "GND", F)
    b.via(42.5, 34.45, "GND")
    b.track([(19.75, 36.8), (17.15, 36.8)], "K_DOWN", F)
    b.track([(14.05, 36.8), (9.5, 36.8)], "GND", F)
    b.via(9.5, 36.8, "GND")
    b.track([(28.5, 14.85), (28.5, 14.2), (30.3, 12.4), (44.6, 12.4)], "GND", F)
    b.via(44.6, 12.4, "GND")
    b.track([(40.75, 9.0), (40.75, 10.3), (40.05, 11.0), (37.5, 11.0)], "3V", F)
    b.via(37.5, 11.0, "3V")
    b.track([(9.5, h), (9.5, 40.0), (10.3, 39.2), (41.7, 39.2), (42.5, 40.0), (42.5, h)],
            "GND", F, 0.5)

    for i, t in enumerate(("P2", "P1", "P0")):
        b.text(t, 8.7 + 1.9 * i, 6.3, 0.8)
    b.text("KEYS: P0", 10.6, 2.4, 0.9, bold=True)
    for t, x, y, rot in (("2k2", 39.2, 3.6, 0), ("10k", 39.2, 7.2, 0), ("6k8", 8.9, 31.5, 90),
                         ("15k", 43.1, 31.5, 90), ("39k", 15.6, 34.9, 0)):
        b.text(t, x, y, 0.8, rot=rot)
    b.bus_names(h - 1.9, BS, 0.8)
    b.text("7 BUTTONS", CX, 36.0, 1.0, layer=BS, bold=True)
    for t, x, y in (("UP", CX, up), ("LEFT", 13.4, mid), ("MID", CX, mid), ("RIGHT", 38.6, mid),
                    ("DOWN", CX, down)):
        b.text(t, x, y + (1.5 if t == "UP" else 0), 1.0, layer=FS, bold=True)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, build in (("board_1_base", base), ("board_2_lights", lights),
                        ("board_3_servo", servo), ("board_4_servo90", servo90),
                        ("board_5_oled", oled), ("board_6_joystick", joystick),
                        ("board_7_buttons", buttons)):
        b = Ladder().at(0)
        build(b)
        b.save(os.path.join(out, name, name + ".kicad_pcb"))
    # preview only: the ladder, boards pulled 7.5 mm apart
    b, gap = Ladder(), 7.5
    base(b.at(0))
    lights(b.at(BASE_H + gap))
    servo(b.at(BASE_H + LIGHTS_H + 2 * gap))
    servo90(b.at(BASE_H + LIGHTS_H + SERVO_H + 3 * gap))
    oled(b.at(BASE_H + LIGHTS_H + SERVO_H + SERVO90_H + 4 * gap))
    joystick(b.at(BASE_H + LIGHTS_H + SERVO_H + SERVO90_H + OLED_H + 5 * gap))
    buttons(b.at(BASE_H + LIGHTS_H + SERVO_H + SERVO90_H + OLED_H + JOY_H + 6 * gap))
    path = os.path.join(out, "ladder_preview", "ladder_preview.kicad_pcb")
    b.save(path)
    with open(path, encoding="utf-8") as f:                    # taller than an A4 sheet
        text = f.read().replace('(paper "A4")', '(paper "A3" portrait)', 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
