#!/usr/bin/env python3
"""0.96 inch 128x64 I2C OLED module on its 4-pin header (3D view only).

Origin: pin 1 (GND) on the board's top surface, for KiCad's 1x04 pin header
footprint. Module 27.3 x 27.8 mm, pin row 1.5 mm from its top edge.

Usage: pip install cadquery ; python3 gen_oled_model.py oled_096.step
"""
import sys
import cadquery as cq

W, H, ROW, INSET, STAND, T = 27.3, 27.8, 1.5, 1.9, 2.5, 1.2
MX, TOP = 3.81, ROW                     # module centre x and top edge, from pin 1


def box(x, y, z, w, d, h):
    return cq.Workplane("XY").box(w, d, h, centered=(True, True, False)).translate((x, y, z))


pcb = box(MX, TOP - H / 2, STAND, W, H, T)
for sx in (-1, 1):
    for y in (TOP - INSET, TOP - H + INSET):
        pcb = pcb.cut(cq.Workplane("XY").circle(1.1).extrude(9).translate((MX + sx * (W / 2 - INSET), y, 0)))
glass = box(MX, TOP - 14.6, STAND + T, 26.7, 19.3, 1.4)
lit = box(MX, TOP - 13.2, STAND + T + 1.4, 21.7, 10.9, 0.02)
plastic = box(MX, 0, 0, 10.16, 2.5, STAND)
pins = None
for i in range(4):
    p = box(2.54 * i, 0, -3.0, 0.64, 0.64, 8.0)
    pins = p if pins is None else pins.union(p)

a = cq.Assembly(name="oled_096")
for name, s, c in (("pcb", pcb, (0.06, 0.15, 0.45)), ("glass", glass, (0.05, 0.05, 0.06)),
                   ("display", lit, (0.16, 0.42, 0.60)), ("header", plastic, (0.08, 0.08, 0.08)),
                   ("pins", pins, (0.86, 0.68, 0.25))):
    a.add(s.rotate((0, 0, 0), (0, 0, 1), -90), name=name, color=cq.Color(*c))
a.export(sys.argv[1] if len(sys.argv) > 1 else "oled_096.step")
