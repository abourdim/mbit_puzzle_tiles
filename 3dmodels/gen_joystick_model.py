#!/usr/bin/env python3
"""Xbox 360 type analog stick with a thumb cap (simplified, 3D view only).

Origin: stick centre on the board's top surface. Push switch at -x, X
potentiometer at -y (bottom of the board), Y potentiometer at +x.

Usage: pip install cadquery ; python3 gen_joystick_model.py joystick_xbox360.step
"""
import sys
import cadquery as cq


def box(x, y, z, w, d, h):
    return cq.Workplane("XY").box(w, d, h, centered=(True, True, False)).translate((x, y, z))


def cyl(x, y, z, r, h):
    return cq.Workplane("XY").circle(r).extrude(h).translate((x, y, z))


frame = box(0, 0, 0.4, 15.4, 16.4, 11).edges("|Z").fillet(1.0)
pots = box(9.2, 0, 0.4, 3, 11, 10.6).union(box(0, -9.7, 0.4, 11, 3, 10.6))
switch = box(-10.6, 0, 0.4, 5.8, 7.6, 5)
legs = None
for x, y, r in ([(d, -9.98, 0.35) for d in (-2.52, 0, 2.52)] + [(9.98, d, 0.35) for d in (-2.52, 0, 2.52)]
                + [(x, y, 0.4) for x in (-7.94, -12.72) for y in (-3.21, 3.21)]
                + [(x, y, 0.55) for x in (-6.65, 6.65) for y in (-7.71, 7.71)]):
    c = cyl(x, y, -2.6, r, 3.2)
    legs = c if legs is None else legs.union(c)
post = cyl(0, 0, 11, 2.1, 7)
cap = cyl(0, 0, 17, 8.5, 3).edges(">Z").fillet(1.0).union(cyl(0, 0, 13, 4, 4))

a = cq.Assembly(name="joystick_xbox360")
for name, s, c in (("frame", frame, (0.62, 0.63, 0.65)), ("pots", pots, (0.0, 0.52, 0.55)),
                   ("switch", switch, (0.12, 0.12, 0.13)), ("legs", legs, (0.75, 0.75, 0.77)),
                   ("post", post, (0.15, 0.15, 0.16)), ("cap", cap, (0.10, 0.10, 0.11))):
    a.add(s, name=name, color=cq.Color(*c))
a.export(sys.argv[1] if len(sys.argv) > 1 else "joystick_xbox360.step")
