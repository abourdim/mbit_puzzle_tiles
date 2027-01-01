#!/usr/bin/env python3
"""Simplified micro:bit V2 3D model for the tile previews.

Sizes and positions come from the official assembly drawing
(Microbit_V2_Assembly.pdf on tech.microbit.org). Positions of the chips, the
speaker and the small parts on the back were measured from that drawing, so they
are good to about 0.3 mm. No logos or printing.

Origin: middle of the micro:bit's bottom edge, on its underside.
x to the right, y towards the USB end, z up. Front face (LEDs) up.

Usage: pip install cadquery ; python3 gen_microbit_model.py microbit_v2.step
"""
import sys
import cadquery as cq

W, H, T = 51.6, 42.0, 1.6
RINGS = [4.21, 14.37, 25.80, 37.23, 47.39]   # mm from the left edge
RING_UP, HOLE, RING_OD = 6.86, 4.0, 5.1
CU = 0.05                                    # visible copper thickness

X = lambda x: x - W / 2                      # from the left edge to model x
rx = [X(x) for x in RINGS]
holes = [(x, RING_UP) for x in rx]


def box(x, y, z, w, d, h, rot=0):
    """Box centred on x, y with its bottom at z."""
    b = cq.Workplane("XY").box(w, d, h, centered=(True, True, False))
    return b.rotate((0, 0, 0), (0, 0, 1), rot).translate((x, y, z))


def cyl(x, y, z, r, h):
    return cq.Workplane("XY").circle(r).extrude(h).translate((x, y, z))


def outline(z, h):
    """Board outline with the V2's notches below the rings."""
    b = box(0, H / 2, z, W, H, h).edges("|Z").fillet(3.0)
    for x in rx:
        n = (cq.Workplane("XY").moveTo(x - 1.75, -0.01).lineTo(x - 0.95, 0.8)
             .lineTo(x + 0.95, 0.8).lineTo(x + 1.75, -0.01).close().extrude(h)
             .translate((0, 0, z)))
        b = b.cut(n)
    return b.cut(cq.Workplane("XY", origin=(0, 0, z)).pushPoints(holes)
                 .circle(HOLE / 2).extrude(h))


def contacts(z):
    """Edge contacts: a ring pad per hole, narrow strips between them."""
    s = None
    for x in rx:
        p = cyl(x, RING_UP, z, RING_OD / 2, CU).union(box(x, 3.0, z, 3.9, 6.0, CU))
        s = p if s is None else s.union(p)
    for (a, b), n in zip(zip(rx, rx[1:]), (4, 5, 5, 4)):
        for i in range(n):
            s = s.union(box((a + b) / 2 + (i - (n - 1) / 2) * 1.27, 2.75, z, 1.05, 5.1, CU))
    return s.intersect(outline(z, CU))


def merge(parts):
    return cq.Workplane(obj=cq.Compound.makeCompound([p.val() for p in parts]))


leds = merge([box(X(17.8 + 4 * i), 12.0 + 4 * j, T, 0.9, 1.7, 0.6)
              for i in range(5) for j in range(5)])
btn = merge([box(X(x), 20.96, T, 6, 6, 3.4) for x in (5.86, 45.74)])
caps = merge([cyl(X(x), 20.96, T + 3.4, 1.7, 1.15) for x in (5.86, 45.74)])

# back side
usb = box(X(25.93), H - 2.5, -2.7, 7.6, 5.0, 2.7)
reset = box(X(16.27), H - 3.0, -4.3, 6, 6, 4.3)
jst = box(X(7.0), H - 3.9, -5.5, 7.9, 7.4, 5.5)
chips = merge([box(X(39.6), 25.1, -0.9, 7, 7, 0.9, 45), box(X(10.7), 24.4, -0.9, 5, 5, 0.9, 45)])
speaker = box(X(25.8), 21.7, -3.0, 9, 9, 3.0, 45)
# the lowest small parts, closest to the rings
small = merge([box(X(x), y, -h, w, d, h) for x, y, w, d, h in (
    (48.95, 10.55, 1.5, 0.8, 0.6), (43.8, 10.2, 1.5, 0.8, 0.6), (41.9, 10.2, 1.5, 0.8, 0.6),
    (39.9, 10.7, 1.6, 1.7, 1.0), (45.45, 11.2, 0.8, 1.5, 0.6), (42.7, 12.1, 2.1, 2.1, 0.9))])

a = cq.Assembly(name="microbit_v2")
for name, shape, rgb in [
        ("pcb", outline(CU, T - 2 * CU), (0.06, 0.07, 0.09)),
        ("contacts_front", contacts(T - CU), (0.86, 0.68, 0.25)),
        ("contacts_back", contacts(0), (0.86, 0.68, 0.25)),
        ("leds", leds, (0.85, 0.15, 0.12)),
        ("buttons", btn, (0.75, 0.76, 0.78)),
        ("button_caps", caps, (0.08, 0.08, 0.08)),
        ("usb", usb, (0.75, 0.76, 0.78)),
        ("reset", reset, (0.75, 0.76, 0.78)),
        ("battery_connector", jst, (0.9, 0.88, 0.8)),
        ("chips", chips, (0.1, 0.1, 0.1)),
        ("speaker", speaker, (0.13, 0.13, 0.13)),
        ("small_parts", small, (0.55, 0.45, 0.35))]:
    a.add(shape, name=name, color=cq.Color(*rgb))
a.export(sys.argv[1] if len(sys.argv) > 1 else "microbit_v2.step")
