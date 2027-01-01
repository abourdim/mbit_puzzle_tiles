#!/usr/bin/env python3
"""
micro:bit puzzle tiles generator (KiCad 9, pcbnew API).

Tile A "FEU"  : traffic light (3x 5 mm LED). Screws onto the micro:bit's 5 rings
                with M3 screws + nuts. Red and green share P0 (tri-state trick).
Tile B "SERVO": SG90 servo + battery input (4xAA) + 470 uF cap.

Tiles join with a jigsaw knob/socket. On the joint, 4 castellated half-holes
(GND, 3V, P2, GND) line up and are soldered across.

All coordinates are in mm in the "assembled" frame:
  x = 0 at the micro:bit's left edge, y = 0 at the top edge of tile A
  (y grows downwards). The micro:bit's bottom edge lies at y = 11.

micro:bit ring holes (Kitronik mechanical drawing, V1.5; the micro:bit
Foundation says V2 ring-pin accessories are unaffected, holes are slotted
+/-0.5 mm anyway): dia 4 mm,
centre 7 mm above the bottom edge, x = 4.5, 14.5, 26, 37.5, 47.5.

Usage: python3 gen_tiles.py <outdir>
"""
import math
import os
import sys

import pcbnew
from pcbnew import VECTOR2I, FromMM

FP_LIB = "/usr/share/kicad/footprints"
MICROBIT_MODEL = "${KIPRJMOD}/../3dmodels/microbit.step"
SCREW_MODEL = "${KIPRJMOD}/../3dmodels/screw_m3x8_nut.step"
LED_MODEL = "${KICAD9_3DMODEL_DIR}/LED_THT.3dshapes/LED_D5.0mm%s.step"
OX, OY = 40.0, 40.0  # page offset so boards land on the drawing sheet

# ---------------------------------------------------------------- geometry
RING_Y = 4.0
RINGS = [("P0", 4.5), ("P1", 14.5), ("P2", 26.0), ("3V", 37.5), ("GND", 47.5)]
MB_BOTTOM = 11.0          # micro:bit bottom edge (y) on tile A
A_W, A_TOP, A_BOT = 52.0, 0.0, 50.0
B_X0, B_X1, B_TOP, B_BOT = 52.0, 100.0, 11.0, 50.0

# joint (same on every tile edge): castellated pads + knob in the middle
JOINT = [(15.0, "GND"), (21.0, "3V"), (39.0, "P2"), (45.0, "GND")]
KNOB_Y = 30.0
KNOB_NECK = 3.0     # half-width of the neck
KNOB_R = 4.0        # head radius
KNOB_CX = 5.5       # head centre distance from the edge
SOCKET_GAP = 0.15   # clearance for the socket

CAST_PAD, CAST_DRILL = 2.2, 1.2
RING_PAD, RING_DRILL = 5.5, 3.2
RING_SLOT = 1.0   # holes are 1 mm longer sideways: +/-0.5 mm slack for V1/V2 boards
TW_SIG, TW_PWR = 0.4, 0.6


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

    def knob_edge(self, x, y_top, y_bot, dx=0.0, socket=False):
        """Vertical edge at x from y_top down to y_bot with a jigsaw knob
        pointing to +x (knob) or a matching cut-out (socket)."""
        g = SOCKET_GAP if socket else 0.0
        n, r = KNOB_NECK + g, KNOB_R + g
        cx = x + KNOB_CX
        xi = cx - math.sqrt(r * r - n * n)
        y1, y2 = KNOB_Y - n, KNOB_Y + n
        self.edge_line((x, y_top), (x, y1), dx)
        self.edge_line((x, y1), (xi, y1), dx)
        self.edge_arc((xi, y1), (cx + r, KNOB_Y), (xi, y2), dx)
        self.edge_line((xi, y2), (x, y2), dx)
        self.edge_line((x, y2), (x, y_bot), dx)

    def footprint(self, lib, name, ref, x, y, rot=0.0, value="", dx=0.0):
        fp = pcbnew.FootprintLoad(os.path.join(FP_LIB, lib + ".pretty"), name)
        fp.SetReference(ref)
        fp.SetValue(value or name)
        fp.SetPosition(P(x + dx, y))
        fp.SetOrientationDegrees(rot)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        self.board.Add(fp)
        return fp

    def pad_fp(self, ref, x, y, net, size, drill, castellated=False, dx=0.0, slot=0.0):
        """slot > 0: horizontal oblong drill/pad, `slot` mm longer than round."""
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
            pad.SetSize(VECTOR2I(FromMM(size + slot), FromMM(size)))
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
        v.SetDrill(FromMM(0.4))
        v.SetWidth(FromMM(0.8))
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
    # ---- outline: rounded corners except the bottom-right (mates tile B)
    r = 3.0
    b.edge_line((r, A_TOP), (A_W - r, A_TOP))
    b.corner(A_W - r, A_TOP + r, r, "tr")
    b.knob_edge(A_W, A_TOP + r, A_BOT)                 # right edge with knob
    b.edge_line((A_W, A_BOT), (r, A_BOT))
    b.corner(r, A_BOT - r, r, "bl")
    b.edge_line((0, A_BOT - r), (0, A_TOP + r))
    b.corner(r, A_TOP + r, r, "tl")

    # ---- micro:bit ring pads (M3)
    for name, x in RINGS:
        h = b.pad_fp("H_" + name, x, RING_Y, name, RING_PAD, RING_DRILL, slot=RING_SLOT)
        b.set_model(h, SCREW_MODEL)

    # ---- micro:bit, 3D view only (origin: middle of its bottom edge)
    b.model_fp("MB1", "micro:bit", A_W / 2, MB_BOTTOM, MICROBIT_MODEL, z=0.05)

    # ---- castellated joint pads on the right edge
    for i, (y, net) in enumerate(JOINT):
        b.pad_fp(f"JA{i+1}", A_W, y, net, CAST_PAD, CAST_DRILL, castellated=True)

    # ---- LEDs (pad1 = K at origin, pad2 = A at +2.54) and resistors
    leds = [("D1", 19.0, "RED"), ("D2", 30.0, "YELLOW"), ("D3", 41.0, "GREEN")]
    res = [("R1", 19.0, "220"), ("R2", 30.0, "220"), ("R3", 41.0, "100")]
    fp_led, fp_res = {}, {}
    for ref, y, col in leds:
        fp_led[ref] = b.footprint("LED_THT", "LED_D5.0mm", ref, 8.73, y, value=col)
    b.set_model(fp_led["D2"], LED_MODEL % "_Yellow")   # D1 keeps the default red
    b.set_model(fp_led["D3"], LED_MODEL % "_Green")
    for ref, y, val in res:
        # rotated 180 deg: pad1 on the right (x=27.62), pad2 on the left (x=20)
        fp_res[ref] = b.footprint("Resistor_THT",
                                  "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
                                  ref, 27.62, y, rot=180, value=val)

    # nets on component pads
    b.setnet(fp_led["D1"], 1, "GND");  b.setnet(fp_led["D1"], 2, "RED_A")
    b.setnet(fp_led["D2"], 1, "GND");  b.setnet(fp_led["D2"], 2, "YEL_A")
    b.setnet(fp_led["D3"], 1, "P0");   b.setnet(fp_led["D3"], 2, "GRN_A")
    b.setnet(fp_res["R1"], 1, "P0");   b.setnet(fp_res["R1"], 2, "RED_A")
    b.setnet(fp_res["R2"], 1, "P1");   b.setnet(fp_res["R2"], 2, "YEL_A")
    b.setnet(fp_res["R3"], 1, "3V");   b.setnet(fp_res["R3"], 2, "GRN_A")

    # ---- routing.  Under the micro:bit (y < 11) only B.Cu is used, so no
    # top copper touches the micro:bit's small edge strips.
    # resistor -> LED anode (F.Cu)
    for y, net in ((19.0, "RED_A"), (30.0, "YEL_A"), (41.0, "GRN_A")):
        b.track([(20.0, y), (11.27, y)], net, F)
    # P0: ring -> R1 (B.Cu) ; via -> green LED cathode (F.Cu)
    b.track([(4.5, RING_Y), (4.5, 16.0), (27.62, 16.0), (27.62, 19.0)], "P0", B)
    b.via(4.5, 16.0, "P0")
    b.track([(4.5, 16.0), (4.5, 41.0), (8.73, 41.0)], "P0", F)
    # P1: ring -> via -> R2 (F.Cu)
    b.track([(14.5, RING_Y), (14.5, 13.5)], "P1", B)
    b.via(14.5, 13.5, "P1")
    b.track([(14.5, 13.5), (24.0, 13.5), (24.0, 30.0), (27.62, 30.0)], "P1", F)
    # P2: ring -> via -> castellated pad (F.Cu)
    b.track([(26.0, RING_Y), (26.0, 13.5)], "P2", B)
    b.via(26.0, 13.5, "P2")
    b.track([(26.0, 13.5), (31.0, 13.5), (31.0, 39.0), (A_W, 39.0)], "P2", F)
    # 3V: ring -> R3 (B.Cu) ; via -> castellated pad (F.Cu)
    b.track([(37.5, RING_Y), (37.5, 41.0), (27.62, 41.0)], "3V", B, TW_PWR)
    b.via(37.5, 21.0, "3V")
    b.track([(37.5, 21.0), (A_W, 21.0)], "3V", F, TW_PWR)
    # GND: ring -> both castellations -> LED cathodes (B.Cu)
    b.track([(47.5, RING_Y), (47.5, 47.0), (5.5, 47.0), (5.5, 19.0), (8.73, 19.0)],
            "GND", B, TW_PWR)
    b.track([(5.5, 30.0), (8.73, 30.0)], "GND", B, TW_PWR)
    b.track([(47.5, 15.0), (A_W, 15.0)], "GND", B, TW_PWR)
    b.track([(47.5, 45.0), (A_W, 45.0)], "GND", B, TW_PWR)

    # ---- silkscreen
    b.silk_rect(2.0, 13.0, 16.0, 47.6, w=0.3)                  # traffic light housing
    b.text("R", 14.4, 16.2, 1.3, bold=True)
    b.text("Y", 14.4, 27.2, 1.3, bold=True)
    b.text("G", 14.4, 38.2, 1.3, bold=True)
    b.text("220", 23.8, 21.4, 1.0)
    b.text("220", 23.8, 32.4, 1.0)
    b.text("100", 23.8, 43.4, 1.0)
    b.text("FEU / LIGHT", 40.5, 28.0, 1.5, bold=True)
    b.text("micro:bit", 40.5, 31.0, 1.1)
    b.text("P0 R+G  P1 Y", 40.5, 33.2, 0.9)
    b.text("GND", 49.0, 17.4, 0.8)
    b.text("3V", 49.2, 23.4, 0.8)
    b.text("P2", 49.2, 36.6, 0.8)
    b.text("GND", 49.0, 42.6, 0.8)
    b.silk_line((1.0, MB_BOTTOM), (A_W - 1.0, MB_BOTTOM), 0.15)  # micro:bit edge mark
    b.text("micro:bit edge  -  M3 screws", 26.0, 9.6, 0.8)
    for name, x in RINGS:
        b.text(name, x, 9.0, 0.9, layer=pcbnew.B_SilkS)
    b.text("TILE A  FEU / TRAFFIC LIGHT", 26.0, 24.5, 1.4, layer=pcbnew.B_SilkS, bold=True)
    b.text("nuts on this side", 26.0, 35.5, 1.0, layer=pcbnew.B_SilkS)


# ========================================================= tile B: SERVO
def build_B(b: Builder, dx=0.0):
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    r = 3.0
    # outline: socket on the left, knob on the right, outer corners rounded
    b.edge_line((B_X0, B_TOP), (B_X1 - r, B_TOP), dx)
    b.corner(B_X1 - r, B_TOP + r, r, "tr", dx)
    b.knob_edge(B_X1, B_TOP + r, B_BOT - r, dx)
    b.corner(B_X1 - r, B_BOT - r, r, "br", dx)
    b.edge_line((B_X1 - r, B_BOT), (B_X0, B_BOT), dx)
    # left edge with socket, drawn bottom->top is the same set of segments
    b.knob_edge(B_X0, B_TOP, B_BOT, dx, socket=True)

    for i, (y, net) in enumerate(JOINT):
        b.pad_fp(f"JB{i+1}", B_X0, y, net, CAST_PAD, CAST_DRILL, castellated=True, dx=dx)
        b.pad_fp(f"JC{i+1}", B_X1, y, net, CAST_PAD, CAST_DRILL, castellated=True, dx=dx)

    # battery terminal: pin1 = GND (-), pin2 = VS (+)
    j2 = b.footprint("TerminalBlock_Phoenix",
                     "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
                     "J2", 68.0, 30.0, value="4xAA", dx=dx)
    b.setnet(j2, 1, "GND"); b.setnet(j2, 2, "VS")
    # bulk cap, + at (80,30), - at (80,33.5)
    c1 = b.footprint("Capacitor_THT", "CP_Radial_D8.0mm_P3.50mm", "C1", 82.0, 30.0,
                     rot=-90, value="470uF", dx=dx)
    b.setnet(c1, 1, "VS"); b.setnet(c1, 2, "GND")
    # servo header: 1 GND (brown), 2 V+ (red), 3 SIG (orange)
    j1 = b.footprint("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical",
                     "J1", 91.0, 27.46, value="SERVO", dx=dx)
    b.setnet(j1, 1, "GND"); b.setnet(j1, 2, "VS"); b.setnet(j1, 3, "P2")

    # pass-through bus
    b.track([(B_X0, 21.0), (B_X1, 21.0)], "3V", F, TW_PWR, dx)
    b.track([(B_X0, 39.0), (B_X1, 39.0)], "P2", F, TW_SIG, dx)
    b.track([(B_X0, 15.0), (B_X1, 15.0)], "GND", B, TW_PWR, dx)
    b.track([(B_X0, 45.0), (B_X1, 45.0)], "GND", B, TW_PWR, dx)
    b.track([(64.0, 15.0), (64.0, 45.0)], "GND", B, TW_PWR, dx)
    # servo power + signal
    b.track([(73.08, 30.0), (82.0, 30.0), (91.0, 30.0)], "VS", F, 0.8, dx)
    b.track([(91.0, 32.54), (91.0, 39.0)], "P2", F, TW_SIG, dx)
    # grounds
    b.track([(68.0, 30.0), (68.0, 45.0)], "GND", B, 0.8, dx)
    b.track([(82.0, 33.5), (82.0, 45.0)], "GND", B, 0.8, dx)
    b.track([(91.0, 27.46), (91.0, 15.0)], "GND", B, 0.8, dx)

    # silkscreen
    b.text("SERVO", 80.0, 13.6, 1.5, bold=True, dx=dx)
    b.text("-  +", 70.6, 23.6, 1.2, bold=True, dx=dx)
    b.text("4xAA 6V", 70.5, 36.6, 1.0, dx=dx)
    b.text("NOT to 3V!", 76.0, 42.0, 1.0, dx=dx)
    b.text("-", 94.2, 27.46, 1.2, bold=True, dx=dx)
    b.text("+", 94.2, 30.0, 1.2, bold=True, dx=dx)
    b.text("S", 94.2, 32.54, 1.2, bold=True, dx=dx)
    b.text("brown red orange", 84.0, 17.6, 0.8, dx=dx)
    for y, net in JOINT:
        b.text(net, 56.6, y + 2.0, 0.8, dx=dx)
        b.text(net, 96.2, y + 2.0, 0.8, dx=dx)
    b.text("TILE B  SERVO", 76.0, 24.5, 1.4, layer=pcbnew.B_SilkS, bold=True, dx=dx)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    a = Builder(); build_A(a)
    a.save(os.path.join(out, "tile_A_feu", "tile_A_feu.kicad_pcb"))
    bb = Builder(); build_B(bb)
    bb.save(os.path.join(out, "tile_B_servo", "tile_B_servo.kicad_pcb"))
    # preview: both tiles, B pulled 6 mm apart (exploded) and joined
    for name, dx in (("preview_exploded", 6.0),):
        p = Builder(); build_A(p); build_B(p, dx=dx)
        p.save(os.path.join(out, "preview", name + ".kicad_pcb"))


if __name__ == "__main__":
    main()
