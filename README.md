# micro:bit puzzle tiles: traffic light + servo barrier

Two small PCBs that fit together like jigsaw pieces and are soldered across
castellated half-holes, to make one bigger board.

![top](png/top.png)

## Guide

- **Web page:** [abourdim.github.io/mbit_puzzle_tiles](https://abourdim.github.io/mbit_puzzle_tiles/) shows an animated assembly, the joint drawn to scale, design rules and troubleshooting. Its source is [`docs/index.html`](docs/index.html).
- **Joint guide:** how the puzzle lock and castellated half-holes work, how to solder a joint, and how to design a tile that fits.
  - Markdown: [`JOINT_GUIDE.md`](JOINT_GUIDE.md)
  - HTML: [abourdim.github.io/mbit_puzzle_tiles/joint-guide.html](https://abourdim.github.io/mbit_puzzle_tiles/joint-guide.html)
  - Editable doc: [Puzzle lock and castellated joints for micro:bit tiles](https://claude.ai/artifact/AWEHvGLzrvpWwZLDMA5Cen)

| Tile | What's on it | Size |
|---|---|---|
| **A: FEU / traffic light** | 3× 5 mm LEDs (red, yellow, green) + resistors. Screws onto the micro:bit's 5 rings with M3 screws. | 52 × 50 mm |
| **B: SERVO** | SG90 servo header, 4×AA screw terminal, 470 µF capacitor. | 48 × 39 mm |

## How the tiles join

- Each joint has a **jigsaw knob** on one side and a matching **socket** (0.15 mm play) on the other.
- On every joint, 4 **castellated half-holes** line up: `GND · 3V · P2 · GND`. Put a blob of solder across each pair.
- Tile B has the same knob and pads on its right edge, so you can add more tiles later (button, buzzer...).

## micro:bit connection (rings only)

The tile goes under the micro:bit's bottom edge (11 mm overlap). M3 screws go through the
5 rings, with the nuts on the back of the tile. The metal screw makes the electrical contact.

| Ring | Used for |
|---|---|
| P0 | red **and** green LED (tri-state trick, see below) |
| P1 | yellow LED |
| P2 | servo signal (passed to tile B) |
| 3V | green LED supply, passed to the next tile |
| GND | ground |

- Ring positions come from Kitronik's micro:bit V1.5 mechanical drawing: Ø4 mm holes, 7 mm above the
  bottom edge, at x = 4.5 / 14.5 / 26 / 37.5 / 47.5 mm. The micro:bit Foundation says V2 accessories that use the
  rings still fit. The tile's holes are **slotted ±0.5 mm sideways** anyway, so V1 and V2 both fit.
- No copper on the top side under the micro:bit, so its small 1.27 mm edge pins can't short.

### Red + green on one pin

```
3V ──[100Ω]──►|── P0      green: lights when P0 = LOW
P0 ──[220Ω]──►|── GND     red:   lights when P0 = HIGH
```
When P0 is set as an input (floating), both LEDs are off: the two of them in series need about 4 V, and the micro:bit only gives 3.3 V.

## Servo power

The SG90 runs from **its own 4×AA pack** on tile B (screw terminal, `- +`). The pack's ground is shared
with the micro:bit through the joint. **Never connect the pack to the micro:bit's 3V ring.**

## MakeCode program (JavaScript tab)

```javascript
function red() { pins.digitalWritePin(DigitalPin.P0, 1) }
function green() { pins.digitalWritePin(DigitalPin.P0, 0) }
function redGreenOff() {
    pins.digitalReadPin(DigitalPin.P0)               // P0 becomes an input
    pins.setPull(DigitalPin.P0, PinPullMode.PullNone) // floating = both off
}
function yellow(on: number) { pins.digitalWritePin(DigitalPin.P1, on) }

basic.forever(function () {
    yellow(0); green()                     // GREEN: barrier open
    pins.servoWritePin(AnalogPin.P2, 90)
    basic.pause(5000)
    redGreenOff(); yellow(1)               // YELLOW
    basic.pause(2000)
    yellow(0); red()                       // RED: barrier closed
    pins.servoWritePin(AnalogPin.P2, 0)
    basic.pause(5000)
})
```

## Parts (BOM)

| Ref | Part | Qty |
|---|---|---|
| D1, D2, D3 | 5 mm LED: red, yellow, green | 3 |
| R1, R2 | 220 Ω resistor, 1/4 W | 2 |
| R3 | 100 Ω resistor, 1/4 W (green LED) | 1 |
| C1 | 470 µF / 10 V electrolytic, 8 mm, 3.5 mm pitch | 1 |
| J1 | 1×3 pin header, 2.54 mm (SG90 servo) | 1 |
| J2 | 2-pole screw terminal, 5.08 mm | 1 |
| | SG90 servo + popsicle-stick barrier arm | 1 |
| | 4×AA battery holder | 1 |
| | M3 × 8 mm screws + nuts | 5 |

## Files

| Path | Contents |
|---|---|
| `gen_tiles.py` | Generator script (KiCad 9 `pcbnew` Python API). Change a number, run it again. |
| `tile_A_feu/` | Tile A board |
| `tile_B_servo/` | Tile B board |
| `3dmodels/` | Simplified micro:bit and M3 screw + nut 3D models shown on tile A, and the scripts that make them |
| `preview/` | Both tiles side by side (preview only, not for ordering) |
| `png/` | Rendered previews |

Rebuild the boards and run the design check:

```bash
python3 gen_tiles.py .
kicad-cli pcb drc tile_A_feu/tile_A_feu.kicad_pcb
kicad-cli pcb drc tile_B_servo/tile_B_servo.kicad_pcb
```

Both boards pass DRC with 0 errors and 0 unconnected pads.

## Ordering notes

- Order each tile as a **separate design** and tick **castellated holes** (JLCPCB/PCBWay charge a bit more for them).
- Before ordering, print `png/top.png` at 1:1 or measure your micro:bit to check the ring positions.
- Gerbers are not in this repo yet.
