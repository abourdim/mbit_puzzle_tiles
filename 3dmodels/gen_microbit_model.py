#!/usr/bin/env python3
"""Simplified micro:bit (V2-style) 3D model for the tile previews.

Origin: middle of the micro:bit's bottom edge, on its underside.
x to the right, y towards the USB end, z up. Front face (LEDs) up.
Ring positions are the RINGS of gen_tiles.py; the other parts are approximate.

Usage: pip install cadquery ; python3 gen_microbit_model.py microbit.step
"""
import sys
import cadquery as cq

W, H, T = 52.0, 42.0, 1.6
RINGS = [4.5, 14.5, 26.0, 37.5, 47.5]   # mm from the left edge
RING_UP, HOLE = 7.0, 4.0                # height above bottom edge, hole dia
CU = 0.05                               # visible copper thickness

rx = [x - W / 2 for x in RINGS]
holes = [(x, RING_UP) for x in rx]


def box(x, y, z, w, d, h):
    """Box centred on x, y with its bottom at z."""
    return cq.Workplane("XY").box(w, d, h, centered=(True, True, False)).translate((x, y, z))


def cyl(x, y, z, r, h):
    return cq.Workplane("XY").circle(r).extrude(h).translate((x, y, z))


pcb = (box(0, H / 2, CU, W, H, T - 2 * CU).edges("|Z").fillet(3.0)
       .cut(cq.Workplane("XY").pushPoints(holes).circle(HOLE / 2).extrude(T)))


def contacts(z):
    """Edge contacts: a ring pad per hole, narrow strips between them."""
    outline = box(0, H / 2, z, W, H, CU).edges("|Z").fillet(3.0)
    s = None
    for x in rx:
        p = cyl(x, RING_UP, z, 3.2, CU).union(box(x, 3.5, z, 4.6, 7.0, CU))
        s = p if s is None else s.union(p)
    for a, b in zip(rx, rx[1:]):
        n = int((b - a - 4.6 - 0.3) // 1.27)
        for i in range(n):
            s = s.union(box((a + b) / 2 + (i - (n - 1) / 2) * 1.27, 1.9, z, 0.8, 3.6, CU))
    s = s.intersect(outline)
    return s.cut(cq.Workplane("XY").pushPoints(holes).circle(HOLE / 2).extrude(T))


def merge(parts):
    return cq.Workplane(obj=cq.Compound.makeCompound([p.val() for p in parts]))


leds = merge([box(i * 4.0, 23.5 + j * 4.0, T, 0.9, 1.7, 0.6)
              for i in range(-2, 3) for j in range(-2, 3)])
btn = merge([box(s * 20.5, 23.5, T, 6, 6, 3.4) for s in (-1, 1)])
caps = merge([cyl(s * 20.5, 23.5, T + 3.4, 1.7, 0.9) for s in (-1, 1)])

# underside, all well clear of the 11 mm that lies on the tile
usb = box(0, H - 2.4, -2.7, 7.6, 5.6, 2.7)
jst = box(18.5, H - 3.6, -5.6, 8.0, 7.2, 5.6)
chips = merge([box(-13, 28, -0.9, 7, 7, 0.9), box(-1, 27, -0.9, 5, 5, 0.9)])
speaker = box(12, 25, -3.0, 9, 9, 3.0)

a = cq.Assembly(name="microbit")
for name, shape, rgb in [
        ("pcb", pcb, (0.06, 0.07, 0.09)),
        ("contacts_front", contacts(T - CU), (0.86, 0.68, 0.25)),
        ("contacts_back", contacts(0), (0.86, 0.68, 0.25)),
        ("leds", leds, (0.85, 0.15, 0.12)),
        ("buttons", btn, (0.75, 0.76, 0.78)),
        ("button_caps", caps, (0.08, 0.08, 0.08)),
        ("usb", usb, (0.75, 0.76, 0.78)),
        ("battery_connector", jst, (0.9, 0.88, 0.8)),
        ("chips", chips, (0.1, 0.1, 0.1)),
        ("speaker", speaker, (0.13, 0.13, 0.13))]:
    a.add(shape, name=name, color=cq.Color(*rgb))
a.export(sys.argv[1] if len(sys.argv) > 1 else "microbit.step")
