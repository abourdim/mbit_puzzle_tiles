<a href="https://workshop-diy.org"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/logo_wdiy_white.svg"><img src="docs/img/logo_wdiy.svg" alt="Workshop DIY" width="200"></picture></a>

powered by [workshop-diy.org](https://workshop-diy.org)

# Puzzle lock and castellated joints for micro:bit tiles

Updated Jan 1, 2027

This guide covers the two-tile version. The ladder boards use the same knob with 6 half-holes: see [The ladder boards](#the-ladder-boards).

## How the joint works

Two tiles become one board through a joint that does two separate jobs. A **jigsaw knob** holds the tiles in position, and **4 castellated half-holes** carry the signals across the seam once they are soldered.

- **Mechanical:** the knob on one tile drops into a matching socket on the next. It stops the tiles sliding apart or shifting along the seam, so the solder never has to hold them in place.
- **Electrical:** each tile has half a plated hole on the seam. Two halves line up into one round pad, and a blob of solder across it joins the two tiles.
- **Same on every tile:** every joint uses the same knob shape and the same 4 signals in the same order (GND, 3V, P2, GND). A tile with a socket fits any free knob on the same side, like Lego.

The design files are in the [mbit\_puzzle\_tiles](https://github.com/abourdim/mbit_puzzle_tiles) repo. Tile A (traffic light) has a knob on both sides of its LEDs. Tile B (servo) has a socket on its right edge and locks onto the left knob, under the micro:bit. The knob on the right is free for another tile.

## The puzzle lock

The knob is a round head on a narrow neck, cut into the board outline. The socket is the same shape grown by 0.15 mm on every side, so the knob drops in from above with a little play.

Because the head is wider than the neck, the knob can’t slide out of the socket sideways. Pulling the tiles apart in the plane of the board doesn’t work either. The only way in or out is straight up and down, like a jigsaw piece.

| Part | Knob | Socket |
| --- | --- | --- |
| Neck width | 4.0 mm | 4.3 mm |
| Head diameter | 5.6 mm | 5.9 mm |
| Head centre from the seam | 3.9 mm | 3.9 mm |
| Reach past the seam | 6.7 mm | 6.85 mm |
| Position on the edge | centre of the joint | centre of the joint |

The knob sits in the middle of the joint, with 2 half-holes above it and 2 below. The half-holes are 4.5 and 7.5 mm from the knob’s centre line, so the knob also lines the pads up: when the knob is in, every half-hole meets its partner.

*Drawing: the joint to scale is on the [guide page](https://abourdim.github.io/mbit_puzzle_tiles/#joint).*

Tile A’s knob fills tile B’s socket. Each pair of half-holes straddles the seam and becomes one round pad when soldered.

## Castellated half-holes

A castellated hole is a plated through-hole drilled right on the board edge. When the fab cuts the board outline through it, half of the plated hole stays: a small copper half-pipe on the edge, joined to a pad on the top and bottom copper layers.

On these tiles each half-hole is a 2.2 mm copper pad around a 1.2 mm plated drill, with its centre exactly on the seam. Tile A keeps one half and tile B keeps the other. When the tiles meet, the two halves form one round pad that solder fills easily.

| Pad | Distance from the knob’s centre line | Signal | Used for |
| --- | --- | --- | --- |
| 1 | 7.5 mm above | GND | ground |
| 2 | 4.5 mm above | 3V | micro:bit 3.3 V, passed along for future tiles |
| 3 | 4.5 mm below | P2 | servo signal |
| 4 | 7.5 mm below | GND | second ground, so each joint has two ground paths |

The servo’s 6 V supply never crosses a joint. It stays on tile B, between the battery terminal, the 470 µF capacitor and the servo header, so the large servo current doesn’t flow through the solder joints or the micro:bit.

## Assembling a joint

Join the tiles before soldering the tall parts (LEDs, capacitor, terminal), while the boards still lie flat on the table.

1. **Dry fit.** Lay both tiles top side up on a flat table and drop the socket over the knob. The edges should touch along the whole seam.
   - Too tight: file the knob’s round edge lightly, then try again.
2. **Hold it.** Put a strip of masking tape across the seam on the top side, away from the half-holes, so nothing moves while you solder.
3. **Solder the back.** Turn the pair over. Heat both half-holes of one pair at once with the side of the iron tip, then feed solder until it fills the round pad and bridges the seam. Do all 4 pads.
4. **Solder the front.** Remove the tape, turn the pair back over, and solder the same 4 pads on the top side. Two sides make the joint much stronger.
5. **Check with a multimeter** (continuity mode):
   - each pair beeps across the seam (tile A’s pad to tile B’s pad);
   - 3V does not beep to GND, and P2 does not beep to GND or 3V.
6. **Then solder the parts** on each tile as usual, and screw the servo into tile B last.

*Animation: the assembly steps are animated on the [guide page](https://abourdim.github.io/mbit_puzzle_tiles/#assemble).*

To take a joint apart, heat each pair and pull the solder away with desoldering braid. Then lift tile B straight up off the knob.

## Designing a new tile that fits

A new tile fits the chain if it copies the joint exactly: same knob, same pad positions, same signal order.

**Rules**

- For tile A’s free right knob: a socket on the left edge, and a knob on the right edge if more tiles may follow. A tile for the left side is the mirror image.
- The knob’s centre line in the middle of the joint, with the 4 half-holes 7.5 and 4.5 mm above and below it, in the order GND, 3V, P2, GND from top to bottom.
- If more tiles may follow, pass every signal straight through to the far edge, even the ones the tile doesn’t use.
- Keep parts and copper away from the knob area. On a socket tile the knob reaches 6.85 mm past the seam.
- Keep tracks at least 0.3 mm from the outline. Only the castellated pads may sit on the edge.
- Square corners on the seam side, so the two edges touch along their whole length. Round the outer corners.

**In KiCad**

- Draw the outline on Edge.Cuts with the seam line running exactly through the centres of the castellated holes.
- Mark each edge pad as castellated (pad properties, fabrication property “Castellated pad”). KiCad then doesn’t flag it for touching the edge.
- In the repo, [gen\_tiles.py](https://github.com/abourdim/mbit_puzzle_tiles/blob/main/gen_tiles.py) already does this: `knob_edge()` draws a knob or a socket, `pad_fp(..., castellated=True)` places a half-hole, and the `JOINT` list holds the 4 pad positions and signals.

**Ordering**

- Order each tile as its own design, not as a panel.
- Tick the **castellated holes** option. It costs extra at JLCPCB and PCBWay. Without it, the plating in the half-holes can tear off when the edge is cut.
- Order every tile 1.0 mm thick, so the seam is flush and the solder bridges evenly.

## The ladder boards

The repo also has a ladder of 8 generic boards: base, lights, servo, servo upright, screen, joystick, buttons, and robot. They chain downwards and use the same knob and socket, but with 6 half-holes instead of 4, so **ladder boards and tiles don’t fit each other**.

| | Two tiles | Ladder |
| --- | --- | --- |
| Direction | side by side | downwards: socket on the top edge, knob on the bottom edge |
| Half-holes | 4 | 6 |
| Distance from the knob’s centre line | 4.5 and 7.5 mm | 5.5, 11 and 16.5 mm |
| Signals, in order | GND, 3V, P2, GND | GND, P0, P1, knob, P2, 3V, GND |
| Board width at the joint | depends on the tile | 42 mm |

- **Pins:** each function has a small bar with three pads, P0, P1 and P2. Join the bar to one pad with a blob of solder.
- **Diode:** both servo boards have a 1N5819 diode in series with the battery’s +. If the battery wires are swapped, no current flows and nothing breaks. Its stripe goes to the letter K. The two tiles have no diode.
- **Screen and joystick:** their two wires (SDA and SCL, or X and Y) each have a pin bar too. By default both boards use P0 and P1, the pins of the lights, so choose one of the three.
- **Buttons:** its five buttons share one pin through a voltage divider: P0 by default, or P2 next to a screen.
- **Robot:** always the last board, because it has no knob. Its left motor is on P0 and its right motor on P1 by default. It runs on 2 AAA cells, 3 V only. One version has parts with legs, for kids, and a lighter one has SMD parts.
- **New board:** `joint_edge()` in [gen\_ladder.py](https://github.com/abourdim/mbit_puzzle_tiles/blob/main/gen_ladder.py) draws this joint, and `jumper()` places the pin selector.

Assembly and troubleshooting are the same as for the tiles. Kids can follow every step in the [3D lesson](https://abourdim.github.io/mbit_puzzle_tiles/learn.html).

## Limits and troubleshooting

The joint is strong in the plane of the board but weak against bending: the knob only stops sliding, and only the solder resists folding the tiles along the seam. For a kit that children handle, screw the chain onto a backing plate or a piece of cardboard.

| Problem | Likely cause | Fix |
| --- | --- | --- |
| Knob won’t drop into the socket | Rough or slightly large edge from routing | File the knob’s round edge lightly |
| Gap along the seam | Burr on an edge, or tape under a board | Sand the burr flat, lay both tiles on a flat table |
| Solder won’t bridge the seam | Only one half-hole heated | Touch both halves with the side of the tip, add more solder |
| A pair doesn’t beep across the seam | Cold or cracked joint | Reheat both sides until the solder flows |
| Two neighbouring pads beep together | Solder bridge between pads | Remove the extra with desoldering braid |
| Joint cracks after handling | Tiles were bent along the seam | Resolder both sides, add a backing plate |
