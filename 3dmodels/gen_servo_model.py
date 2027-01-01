#!/usr/bin/env python3
"""Simplified SG90-size servo with its two screws and nuts (3D view only).

Origin: centre of the board cut-out, on the board's top surface, z up. The
ears lie on the board, the body hangs through it, the shaft is at +x, the horn points the same way.
Sizes are typical SG90 values; real servos vary by a few tenths of a mm.

Usage: pip install cadquery ; python3 gen_servo_model.py servo_sg90.step
"""
import sys
import cadquery as cq

L, W = 22.7, 12.0                 # body
BELOW, EAR_T, TOP = 15.9, 2.5, 6.7
EARS, HOLES, SHAFT_X = 32.2, 28.0, L / 2 - 5.9
BOARD = 1.0


def box(x, y, z, w, d, h):
    return cq.Workplane("XY").box(w, d, h, centered=(True, True, False)).translate((x, y, z))


def cyl(x, y, z, r, h):
    return cq.Workplane("XY").circle(r).extrude(h).translate((x, y, z))


body = box(0, 0, -BELOW, L, W, BELOW + TOP)
ears = box(0, 0, 0, EARS, W - 0.2, EAR_T)
for s in (-1, 1):
    ears = ears.cut(cyl(s * HOLES / 2, 0, 0, 1.05, EAR_T))
body = body.union(ears).union(cyl(SHAFT_X, 0, TOP, 5.9, 4.0)).union(cyl(SHAFT_X - 6.0, 0, TOP, 2.6, 4.0))
shaft = cyl(SHAFT_X, 0, TOP + 4.0, 2.3, 2.6)
horn = cyl(SHAFT_X, 0, TOP + 5.2, 3.5, 1.6).union(
    box(SHAFT_X + 9.0, 0, TOP + 5.2, 18.0, 4.5, 1.6).edges("|Z and >X").fillet(2.0))

a = cq.Assembly(name="servo_sg90")
a.add(body, name="body", color=cq.Color(0.12, 0.32, 0.75))
a.add(shaft, name="shaft", color=cq.Color(0.95, 0.95, 0.92))
a.add(horn, name="horn", color=cq.Color(0.95, 0.95, 0.92))
for i, s in enumerate((-1, 1)):
    x = s * HOLES / 2
    screw = cyl(x, 0, EAR_T, 1.9, 1.3).union(cyl(x, 0, EAR_T - 8.0, 1.0, 8.0))
    nut = (cq.Workplane("XY").polygon(6, 4.0 / 0.8660254).circle(1.0).extrude(-1.6)
           .translate((x, 0, -BOARD - 0.05)))
    a.add(screw, name=f"screw{i}", color=cq.Color(0.72, 0.73, 0.75))
    a.add(nut, name=f"nut{i}", color=cq.Color(0.62, 0.63, 0.65))
a.export(sys.argv[1] if len(sys.argv) > 1 else "servo_sg90.step")
