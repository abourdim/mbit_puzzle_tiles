#!/usr/bin/env python3
"""M3 x 8 mm pan-head screw + nut, as mounted on a tile ring hole (3D view only).

Origin: ring centre on the tile's top surface, z up. The head sits on the
micro:bit, the nut on the back of the tile. Threads are not modelled.

Usage: pip install cadquery ; python3 gen_screw_model.py screw_m3x8_nut.step
"""
import sys
import cadquery as cq

MB_TOP = 1.65          # micro:bit thickness + the 0.05 mm gap it is drawn with
TILE = 1.6             # tile thickness
LENGTH, HEAD_D, HEAD_H = 8.0, 5.5, 2.0
NUT_AF, NUT_H = 5.5, 2.4

shaft = cq.Workplane("XY").circle(1.5).extrude(-LENGTH).translate((0, 0, MB_TOP))
head = (cq.Workplane("XY").circle(HEAD_D / 2).extrude(HEAD_H)
        .faces(">Z").edges().fillet(0.8))
for w, d in ((3.0, 0.6), (0.6, 3.0)):      # cross recess
    head = head.cut(cq.Workplane("XY").box(w, d, 1.2, centered=(True, True, False))
                    .translate((0, 0, HEAD_H - 1.2)))
screw = shaft.union(head.translate((0, 0, MB_TOP)))
nut = (cq.Workplane("XY").polygon(6, NUT_AF / 0.8660254).circle(1.5).extrude(-NUT_H)
       .translate((0, 0, -TILE - 0.05)))

a = cq.Assembly(name="screw_m3x8_nut")
a.add(screw, name="screw", color=cq.Color(0.72, 0.73, 0.75))
a.add(nut, name="nut", color=cq.Color(0.62, 0.63, 0.65))
a.export(sys.argv[1] if len(sys.argv) > 1 else "screw_m3x8_nut.step")
