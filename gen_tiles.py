#!/usr/bin/env python3
"""
micro:bit puzzle tiles generator (KiCad 9, pcbnew API).

Compact version: 1.0 mm boards, outlines cut down to what the parts need.

Tile A "FEU"  : traffic light (3x 5 mm LED, 1206 resistors). L-shaped: a thin
                strip under the rings and a block for the LEDs. Screws onto the micro:bit's 5 rings
                with M3 screws + nuts. Red and green share P0 (tri-state trick).
Tile B "SERVO": SG90 servo screwed into a cut-out + battery input (4xAA, 2.54 mm terminal) + 470 uF cap.

Tile B sits under the micro:bit, to the left of tile A's LEDs. Tile A has a
knob on both sides of its LED block: the left one holds tile B, the right one is
free for another tile. On each joint, 4 castellated half-holes (GND, 3V, P2, GND)
line up and are soldered across.

All coordinates are in mm in the "assembled" frame:
  x = 0 at the micro:bit's left edge, y = 0 at the top edge of tile A
  (y grows downwards).

Made for the micro:bit V2 (official assembly drawing Microbit_V2_Assembly.pdf,
tech.microbit.org): board 51.6 x 42 mm, 4 mm ring holes 6.86 mm above the bottom
edge at x = 4.21, 14.37, 25.80, 37.23, 47.39. Small parts on its back reach down
to about 9.8 mm above the edge, so tile A stays below 9.4 mm. The slotted holes
also take a V1.5 (x = 4.5, 14.5, 26, 37.5, 47.5 on a 52 mm board).

Usage: python3 gen_tiles.py <outdir>
"""
import math
import os
import sys

import pcbnew
from pcbnew import VECTOR2I, FromMM

FP_LIB = "/usr/share/kicad/footprints"
MICROBIT_MODEL = "${KIPRJMOD}/../3dmodels/microbit_v2.step"
SCREW_MODEL = "${KIPRJMOD}/../3dmodels/screw_m3x6_nut.step"
SERVO_MODEL = "${KIPRJMOD}/../3dmodels/servo_sg90.step"
KICAD_MODEL = "${KICAD9_3DMODEL_DIR}/%s.3dshapes/%s.step"
OX, OY = 40.0, 40.0  # page offset so boards land on the drawing sheet

# ---------------------------------------------------------------- geometry
THICKNESS = 1.0           # board thickness, the same for every tile
RING_Y = 4.0
MB_X0 = 0.2               # micro:bit left edge (centred on x = 26)
RINGS = [(n, round(MB_X0 + x, 2)) for n, x in
         (("P0", 4.21), ("P1", 14.37), ("P2", 25.80), ("3V", 37.23), ("GND", 47.39))]
MB_BOTTOM = RING_Y + 6.86          # micro:bit bottom edge (y) on tile A
A_X0, A_W, A_TOP, A_BOT = 1.2, 52.0, 1.5, 30.4
STRIP_BOT = 9.7           # lower edge of the strip under the rings
BLOCK_X0 = 37.9           # left edge of the LED block
# notches between the rings (x from, x to, bottom): less weight, and the last one
# clears parts on the micro:bit's back. It is shallow because the 3V track passes.
NOTCHES = [(7.6, 11.4, 6.9), (17.8, 22.8, 6.9), (29.2, 34.2, 6.9), (40.9, 44.3, 3.2)]
B_X0, B_X1, B_TOP, B_BOT = -2.5, BLOCK_X0, 11.1, A_BOT

# servo cut-out in tile B: lying flat, level with the LEDs, shaft on the left
SV_X, SV_Y = 13.9, 20.8           # centre of the cut-out
SV_W, SV_H = 23.5, 12.6           # cut-out (SG90 bodies are up to 23.1 x 12.2)
SV_R = 0.6                        # cut-out corner radius (router bit)
SV_HOLES, SV_DRILL, SV_SLOT = 28.0, 2.2, 0.6   # M2 ear holes, slotted +/-0.3 mm

# joint (same on every tile edge): castellated pads + knob in the middle
KNOB_Y = 20.8
JOINT = [(KNOB_Y - 7.5, "GND"), (KNOB_Y - 4.5, "3V"),
         (KNOB_Y + 4.5, "P2"), (KNOB_Y + 7.5, "GND")]
KNOB_NECK = 2.0     # half-width of the neck
KNOB_R = 2.8        # head radius
KNOB_CX = 3.9       # head centre distance from the edge
SOCKET_GAP = 0.15   # clearance for the socket

CAST_PAD, CAST_DRILL = 2.2, 1.2
RING_PAD, RING_DRILL = (5.2, 4.4), 3.2   # small: away from the edge contacts
RING_MASK = 0.9   # solder mask kept clear of the nut, so it sits on the copper
RING_SLOT = 1.0   # holes are 1 mm longer sideways: +/-0.5 mm slack
TW_SIG, TW_PWR = 0.25, 0.5


def P(x, y):
    return VECTOR2I(FromMM(x + OX), FromMM(y + OY))


class Builder:
    def __init__(self, dx=0.0):
        self.board = pcbnew.BOARD()
        self.nets = {}
        self.dx = dx  # shift applied to tile B (exploded preview)
        ds = self.board.GetDesignSettings()
        ds.m_CopperEdgeClearance = FromMM(0.3)
        ds.SetCopperLayerCount(2)
        ds.SetBoardThickness(FromMM(THICKNESS))

    # -- helpers -----------------------------------------------------------
    def net(self, name):
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.board, name)
            self.board.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def edge_line(self, a, b, dx=0.0):
        s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(a[0] + dx, a[1]))
        s.SetEnd(P(b[0] + dx, b[1]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(FromMM(0.1))
        self.board.Add(s)

    def edge_arc(self, a, m, b, dx=0.0):
        s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(a[0] + dx, a[1]), P(m[0] + dx, m[1]), P(b[0] + dx, b[1]))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(FromMM(0.1))
        self.board.Add(s)

    def corner(self, cx, cy, r, quadrant, dx=0.0):
        """Rounded corner arc. quadrant: 'tl','tr','bl','br'."""
        k = math.sqrt(0.5) * r
        if quadrant == "tl":
            self.edge_arc((cx - r, cy), (cx - k, cy - k), (cx, cy - r), dx)
        elif quadrant == "tr":
            self.edge_arc((cx, cy - r), (cx + k, cy - k), (cx + r, cy), dx)
        elif quadrant == "br":
            self.edge_arc((cx + r, cy), (cx + k, cy + k), (cx, cy + r), dx)
        elif quadrant == "bl":
            self.edge_arc((cx, cy + r), (cx - k, cy + k), (cx - r, cy), dx)

    def knob_edge(self, x, y_top, y_bot, dx=0.0, socket=False, side=1):
        """Vertical edge at x from y_top down to y_bot with a jigsaw knob
        pointing to +x (knob) or a matching cut-out (socket). side=-1: to -x."""
        g = SOCKET_GAP if socket else 0.0
        n, r = KNOB_NECK + g, KNOB_R + g
        cx = x + side * KNOB_CX
        xi = cx - side * math.sqrt(r * r - n * n)
        y1, y2 = KNOB_Y - n, KNOB_Y + n
        self.edge_line((x, y_top), (x, y1), dx)
        self.edge_line((x, y1), (xi, y1), dx)
        self.edge_arc((xi, y1), (cx + side * r, KNOB_Y), (xi, y2), dx)
        self.edge_line((xi, y2), (x, y2), dx)
        self.edge_line((x, y2), (x, y_bot), dx)

    def footprint(self, lib, name, ref, x, y, rot=0.0, value="", dx=0.0,
                  model=""):
        fp = pcbnew.FootprintLoad(os.path.join(FP_LIB, lib + ".pretty"), name)
        fp.SetReference(ref)
        fp.SetValue(value or name)
        fp.SetPosition(P(x + dx, y))
        fp.SetOrientationDegrees(rot)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        self.set_model(fp, KICAD_MODEL % (lib, model or name))
        self.board.Add(fp)
        return fp

    def pad_fp(self, ref, x, y, net, size, drill, castellated=False, dx=0.0, slot=0.0):
        """slot > 0: horizontal oblong drill, `slot` mm longer than round;
        size is then the pad's (width, height)."""
        fp = pcbnew.FOOTPRINT(self.board)
        fp.SetReference(ref)
        fp.SetValue(net)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(P(x + dx, y))
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        if slot > 0:
            pad.SetShape(pcbnew.PAD_SHAPE_OVAL)
            pad.SetSize(VECTOR2I(FromMM(size[0]), FromMM(size[1])))
            pad.SetLocalSolderMaskMargin(FromMM(RING_MASK))
            pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
            pad.SetDrillSize(VECTOR2I(FromMM(drill + slot), FromMM(drill)))
        else:
            pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
            pad.SetSize(VECTOR2I(FromMM(size), FromMM(size)))
            pad.SetDrillSize(VECTOR2I(FromMM(drill), FromMM(drill)))
        pad.SetLayerSet(pad.PTHMask())
        pad.SetNumber("1")
        if castellated:
            pad.SetProperty(pcbnew.PAD_PROP_CASTELLATED)
        fp.Add(pad)
        pad.SetPosition(P(x + dx, y))
        pad.SetNet(self.net(net))
        self.board.Add(fp)
        return fp

    def set_model(self, fp, model, z=0.0):
        """Make `model` the footprint's only 3D model."""
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = model
        m.m_Offset.z = z
        fp.Models().clear()
        fp.Models().push_back(m)

    def model_fp(self, ref, value, x, y, model, z=0.0):
        """Footprint without pads that only shows a 3D model."""
        fp = pcbnew.FOOTPRINT(self.board)
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM
                         | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(P(x, y))
        self.set_model(fp, model, z)
        self.board.Add(fp)
        return fp

    def servo_fp(self, ref, x, y, dx=0.0):
        """Two slotted M2 holes for the servo's ears, plus its 3D model."""
        fp = self.model_fp(ref, "SG90", x + dx, y, SERVO_MODEL)
        for side in (-1, 1):
            pad = pcbnew.PAD(fp)
            pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
            pad.SetShape(pcbnew.PAD_SHAPE_OVAL)
            size = VECTOR2I(FromMM(SV_DRILL + SV_SLOT), FromMM(SV_DRILL))
            pad.SetSize(size)
            pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
            pad.SetDrillSize(size)
            pad.SetLayerSet(pad.UnplatedHoleMask())
            fp.Add(pad)
            pad.SetPosition(P(x + dx + side * SV_HOLES / 2, y))
            if hasattr(pad, "SetPos0"):      # KiCad 7 keeps its own relative position
                pad.SetPos0(VECTOR2I(FromMM(side * SV_HOLES / 2), 0))
        fp.SetOrientationDegrees(180)        # shaft on the left
        return fp

    def setnet(self, fp, padnum, net):
        for p in fp.Pads():
            if p.GetNumber() == str(padnum):
                p.SetNet(self.net(net))
                return p.GetPosition()
        raise KeyError(padnum)

    def track(self, pts, net, layer, width=TW_SIG, dx=0.0):
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(P(a[0] + dx, a[1]))
            t.SetEnd(P(b[0] + dx, b[1]))
            t.SetWidth(FromMM(width))
            t.SetLayer(layer)
            t.SetNet(self.net(net))
            self.board.Add(t)

    def via(self, x, y, net, dx=0.0):
        v = pcbnew.PCB_VIA(self.board)
        v.SetPosition(P(x + dx, y))
        v.SetDrill(FromMM(0.3))
        v.SetWidth(FromMM(0.6))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetNet(self.net(net))
        self.board.Add(v)

    def text(self, s, x, y, size=1.2, layer=pcbnew.F_SilkS, bold=False, dx=0.0, rot=0):
        t = pcbnew.PCB_TEXT(self.board)
        t.SetText(s)
        t.SetPosition(P(x + dx, y))
        t.SetLayer(layer)
        t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
        t.SetTextThickness(FromMM(size * (0.2 if bold else 0.15)))
        if rot:
            t.SetTextAngleDegrees(rot)
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        self.board.Add(t)

    def silk_rect(self, x0, y0, x1, y1, w=0.2, dx=0.0):
        s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_RECTANGLE)
        s.SetStart(P(x0 + dx, y0))
        s.SetEnd(P(x1 + dx, y1))
        s.SetLayer(pcbnew.F_SilkS)
        s.SetWidth(FromMM(w))
        self.board.Add(s)

    def silk_line(self, a, b, w=0.15, dx=0.0, layer=pcbnew.F_SilkS):
        s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(a[0] + dx, a[1]))
        s.SetEnd(P(b[0] + dx, b[1]))
        s.SetLayer(layer)
        s.SetWidth(FromMM(w))
        self.board.Add(s)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pcbnew.SaveBoard(path, self.board)


# =========================================================== tile A: FEU
def build_A(b: Builder):
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    # ---- outline: strip under the rings + LED block (square corners on the seam)
    r, ri = 2.0, 1.0
    x, rt = A_X0 + r, 0.8
    for x0, x1, bot in NOTCHES:
        rb = min(1.3, bot - A_TOP - rt - 0.1)
        b.edge_line((x, A_TOP), (x0 - rt, A_TOP))
        b.corner(x0 - rt, A_TOP + rt, rt, "tr")
        b.edge_line((x0, A_TOP + rt), (x0, bot - rb))
        b.corner(x0 + rb, bot - rb, rb, "bl")
        b.edge_line((x0 + rb, bot), (x1 - rb, bot))
        b.corner(x1 - rb, bot - rb, rb, "br")
        b.edge_line((x1, bot - rb), (x1, A_TOP + rt))
        b.corner(x1 + rt, A_TOP + rt, rt, "tl")
        x = x1 + rt
    b.edge_line((x, A_TOP), (A_W - r, A_TOP))
    b.corner(A_W - r, A_TOP + r, r, "tr")
    b.knob_edge(A_W, A_TOP + r, A_BOT)                 # right edge with knob
    b.edge_line((A_W, A_BOT), (BLOCK_X0, A_BOT))
    b.knob_edge(BLOCK_X0, STRIP_BOT + ri, A_BOT, side=-1)   # left edge, for tile B
    b.corner(BLOCK_X0 - ri, STRIP_BOT + ri, ri, "tr")  # inner corner, rounded
    b.edge_line((BLOCK_X0 - ri, STRIP_BOT), (A_X0 + r, STRIP_BOT))
    b.corner(A_X0 + r, STRIP_BOT - r, r, "bl")
    b.edge_line((A_X0, STRIP_BOT - r), (A_X0, A_TOP + r))
    b.corner(A_X0 + r, A_TOP + r, r, "tl")

    # ---- micro:bit ring pads (M3)
    for name, x in RINGS:
        h = b.pad_fp("H_" + name, x, RING_Y, name, RING_PAD, RING_DRILL, slot=RING_SLOT)
        b.set_model(h, SCREW_MODEL)

    # ---- micro:bit, 3D view only (origin: middle of its bottom edge)
    b.model_fp("MB1", "micro:bit V2", 26.0, MB_BOTTOM, MICROBIT_MODEL, z=0.05)

    # ---- castellated joint pads on both edges of the LED block
    for i, (y, net) in enumerate(JOINT):
        b.pad_fp(f"JL{i+1}", BLOCK_X0, y, net, CAST_PAD, CAST_DRILL, castellated=True)
        b.pad_fp(f"JA{i+1}", A_W, y, net, CAST_PAD, CAST_DRILL, castellated=True)

    # ---- LEDs (pad1 = K, pad2 = A at +2.54) and upright 1206 resistors
    LX, RX = 40.93, 46.7                     # LED cathode x, resistor x
    rows = [(14.3, "D1", "RED", "", "R1", "220"),
            (20.8, "D2", "YELLOW", "_Yellow", "R2", "220"),
            (27.3, "D3", "GREEN", "_Green", "R3", "100")]
    fp = {}
    for y, led, col, suffix, res, val in rows:
        fp[led] = b.footprint("LED_THT", "LED_D5.0mm", led, LX, y, value=col,
                              model="LED_D5.0mm" + suffix)
        # pad1 at the top, pad2 at the bottom
        fp[res] = b.footprint("Resistor_SMD",
                              "R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
                              res, RX, y, rot=-90, value=val, model="R_1206_3216Metric")
    for ref, n1, n2 in (("D1", "GND", "RED_A"), ("D2", "GND", "YEL_A"),
                        ("D3", "P0", "GRN_A"), ("R1", "P0", "RED_A"),
                        ("R2", "P1", "YEL_A"), ("R3", "3V", "GRN_A")):
        b.setnet(fp[ref], 1, n1)
        b.setnet(fp[ref], 2, n2)

    # ---- routing.  Under the micro:bit (y < 11) only B.Cu is used, so no
    # top copper touches the micro:bit's small edge strips. The three signal
    # lanes also stay clear of the nuts (they reach y = 7.2).
    LA = LX + 2.54
    ring = dict(RINGS)
    for y, net in ((14.3, "RED_A"), (20.8, "YEL_A"), (27.3, "GRN_A")):
        b.track([(RX, y + 1.55), (LA, y)], net, F)
    # P0: ring -> green LED cathode (B.Cu) ; via -> R1 (F.Cu)
    b.track([(ring["P0"], RING_Y), (ring["P0"], 9.1), (39.65, 9.1), (39.65, 26.02), (LX, 27.3)], "P0", B)
    b.via(39.65, 11.6, "P0")
    b.track([(39.65, 11.6), (RX, 11.6), (RX, 12.75)], "P0", F)
    # P1: ring -> R2
    b.track([(ring["P1"], RING_Y), (ring["P1"], 8.4), (40.8, 8.4), (40.8, 11.6), (45.3, 11.6),
             (45.3, 18.0)], "P1", B)
    b.via(45.3, 18.0, "P1")
    b.track([(45.3, 18.0), (RX, 19.25)], "P1", F)
    # P2: ring -> castellated pad
    b.track([(ring["P2"], RING_Y), (ring["P2"], 7.7), (41.4, 7.7), (41.4, 10.9), (46.0, 10.9),
             (46.0, 22.0), (45.4, 22.6), (45.4, 23.4)], "P2", B)
    b.via(45.4, 23.4, "P2")
    b.track([(45.4, 23.4), (48.6, 23.4), (50.5, 25.3), (A_W, 25.3)], "P2", F)
    # 3V: ring -> R3 and castellated pad
    b.track([(ring["3V"], RING_Y), (42.5, RING_Y), (42.5, 10.2), (RX, 10.2), (RX, 24.5)],
            "3V", B, TW_PWR)
    b.via(RX, 17.55, "3V")
    b.track([(RX, 17.55), (49.0, 17.55), (50.25, 16.3), (A_W, 16.3)], "3V", F, TW_PWR)
    b.via(RX, 24.5, "3V")
    b.track([(RX, 24.5), (RX, 25.75)], "3V", F, TW_PWR)
    # GND: ring -> both castellations -> LED cathodes (B.Cu)
    b.track([(ring["GND"], RING_Y), (ring["GND"], 13.3), (A_W, 13.3)], "GND", B, 0.6)
    b.track([(50.2, 13.3), (50.2, 28.3), (A_W, 28.3)], "GND", B, 0.6)
    b.track([(50.2, 25.4), (43.1, 25.4), (LX, 23.23), (LX, 14.3)], "GND", B, 0.4)

    # left joint: P2 and 3V between the LEDs, GND from D1 and along the bottom
    b.track([(45.4, 23.4), (44.75, 24.05), (39.15, 24.05), (BLOCK_X0, 25.3)], "P2", F)
    b.track([(RX, 17.55), (46.2, 17.05), (38.9, 17.05), (38.15, 16.3), (BLOCK_X0, 16.3)],
            "3V", F, 0.4)
    b.track([(LX, 14.3), (39.93, 13.3), (BLOCK_X0, 13.3)], "GND", F, 0.4)
    b.track([(50.2, 28.3), (49.2, 29.3), (38.9, 29.3), (BLOCK_X0, 28.3)], "GND", B, 0.5)

    # ---- silkscreen
    for y, t in ((14.3, "R 220"), (20.8, "Y 220"), (27.3, "G 100")):
        b.text(t, 48.9, y, 0.9, rot=90)
    BS = pcbnew.B_SilkS
    for name, x in RINGS:
        b.text(name, x, 8.3, 1.0, layer=BS, bold=True)     # just below the nuts
    b.text("TILE A", 48.9, 20.8, 1.1, layer=BS, bold=True, rot=90)


# ========================================================= tile B: SERVO
def build_B(b: Builder, dx=0.0):
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    r = 2.0
    # outline: one block, socket on the right edge (towards tile A)
    b.edge_line((B_X0 + r, B_TOP), (B_X1, B_TOP), dx)
    b.knob_edge(B_X1, B_TOP, B_BOT, dx, socket=True, side=-1)
    b.edge_line((B_X1, B_BOT), (B_X0 + r, B_BOT), dx)
    b.corner(B_X0 + r, B_BOT - r, r, "bl", dx)
    b.edge_line((B_X0, B_BOT - r), (B_X0, B_TOP + r), dx)
    b.corner(B_X0 + r, B_TOP + r, r, "tl", dx)
    # cut-out for the servo body
    x0, x1, y0, y1 = SV_X - SV_W / 2, SV_X + SV_W / 2, SV_Y - SV_H / 2, SV_Y + SV_H / 2
    q = SV_R
    b.edge_line((x0 + q, y0), (x1 - q, y0), dx)
    b.corner(x1 - q, y0 + q, q, "tr", dx)
    b.edge_line((x1, y0 + q), (x1, y1 - q), dx)
    b.corner(x1 - q, y1 - q, q, "br", dx)
    b.edge_line((x1 - q, y1), (x0 + q, y1), dx)
    b.corner(x0 + q, y1 - q, q, "bl", dx)
    b.edge_line((x0, y1 - q), (x0, y0 + q), dx)
    b.corner(x0 + q, y0 + q, q, "tl", dx)
    b.servo_fp("SV1", SV_X, SV_Y, dx)

    for i, (y, net) in enumerate(JOINT):
        b.pad_fp(f"JB{i+1}", B_X1, y, net, CAST_PAD, CAST_DRILL, castellated=True, dx=dx)

    # bulk cap above the socket, + on the left
    c1 = b.footprint("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C1", 32.15, 14.5,
                     value="470uF 10V", dx=dx)
    b.setnet(c1, 1, "VS"); b.setnet(c1, 2, "GND")
    # battery terminal below the socket, wires from the bottom edge:
    # pin1 = VS (+), pin2 = GND (-)
    j2 = b.footprint("TerminalBlock_Phoenix",
                     "TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal",
                     "J2", 32.6, 26.85, value="4xAA", dx=dx)
    b.setnet(j2, 1, "VS"); b.setnet(j2, 2, "GND")
    # servo header on the lower rail: 1 SIG (orange), 2 V+ (red), 3 GND (brown)
    j1 = b.footprint("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical",
                     "J1", 23.62, 28.75, rot=90, value="SERVO", dx=dx)
    b.setnet(j1, 1, "P2"); b.setnet(j1, 2, "VS"); b.setnet(j1, 3, "GND")

    # servo signal (F.Cu); the 3V joint pad is only there for strength
    b.track([(B_X1, 25.3), (31.0, 25.3), (30.8, 25.5), (30.8, 29.6), (30.475, 29.925),
             (24.045, 29.925), (23.62, 29.5), (23.62, 28.75)], "P2", F, TW_SIG, dx)
    # servo power: terminal -> header, terminal -> capacitor (B.Cu)
    b.track([(32.6, 26.85), (31.35, 25.6), (28.1, 25.6), (26.16, 27.54), (26.16, 28.75)],
            "VS", B, 0.8, dx)
    b.track([(30.3, 25.6), (30.3, 16.35), (32.15, 14.5)], "VS", B, 0.8, dx)
    # ground: terminal -> header (B.Cu) -> capacitor -> joint (F.Cu)
    b.track([(35.14, 26.85), (35.14, 28.395), (31.255, 28.395), (30.9, 28.75),
             (28.7, 28.75)], "GND", B, 0.35, dx)
    b.track([(35.14, 26.85), (36.59, 28.3), (B_X1, 28.3)], "GND", B, 0.6, dx)
    b.track([(28.7, 28.75), (28.7, 27.2), (30.2, 25.7), (30.2, 14.0), (31.6, 12.6),
             (33.95, 12.6), (34.65, 13.3), (34.65, 14.5)], "GND", F, 0.4, dx)
    b.track([(34.65, 13.3), (B_X1, 13.3)], "GND", F, 0.4, dx)

    # silkscreen
    BS = pcbnew.B_SilkS
    b.text("S + -", 19.2, 28.75, 1.0, bold=True, dx=dx)
    b.text("- + S", 19.2, 28.75, 1.0, layer=BS, bold=True, dx=dx)
    b.text("+", 30.15, 24.2, 0.9, bold=True, dx=dx)
    b.text("+", 32.6, 24.9, 0.9, layer=BS, bold=True, dx=dx)
    b.text("-", 35.14, 24.9, 0.9, layer=BS, bold=True, dx=dx)
    b.text("6V NOT 3V", 13.9, 12.8, 1.0, dx=dx)
    b.text("TILE B", 13.9, 12.8, 1.0, layer=BS, bold=True, dx=dx)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    a = Builder(); build_A(a)
    a.save(os.path.join(out, "tile_A_feu", "tile_A_feu.kicad_pcb"))
    bb = Builder(); build_B(bb)
    bb.save(os.path.join(out, "tile_B_servo", "tile_B_servo.kicad_pcb"))
    # preview: both tiles, B pulled 7 mm to the left (exploded) and joined
    for name, dx in (("preview_exploded", -7.0),):
        p = Builder(); build_A(p); build_B(p, dx=dx)
        p.save(os.path.join(out, "preview", name + ".kicad_pcb"))


if __name__ == "__main__":
    main()
