<a href="https://workshop-diy.org"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/logo_wdiy_white.svg"><img src="docs/img/logo_wdiy.svg" alt="Workshop DIY" width="200"></picture></a>

powered by [workshop-diy.org](https://workshop-diy.org)

# micro:bit puzzle tiles: traffic light + servo barrier

**For kids: [the 3D lesson](https://abourdim.github.io/mbit_puzzle_tiles/learn.html)** shows how to click the boards together, solder, mount the
servo and micro:bit, and program it with blocks.

Small PCBs that fit together like jigsaw pieces and are soldered across
castellated half-holes, to make one bigger board.

Two versions: a **ladder** of 7 generic boards that you can keep extending, and a compact **two-tile** version.

## The ladder: 7 generic boards

<img src="png/ladder_front.png" alt="The seven ladder boards" width="380">

Boards that chain downwards, all with the same joint, so you can keep adding boards at the bottom.

| Board | What it does | Size | Bare weight (calculated) |
|---|---|---|---|
| `board_1_base/` | Screws onto the micro:bit V2's 5 rings | 50 × 12 mm | 1.0 g |
| `board_2_lights/` | Red, yellow and green LED | 42 × 16 mm | 1.2 g |
| `board_3_servo/` | SG90 in a cut-out, servo plug, its own 6 V terminal | 42 × 24 mm | 1.3 g |
| `board_4_servo90/` | The same as board 3, with the servo upright (90°) | 42 × 38 mm | 1.8 g |
| `board_5_oled/` | 0.96" OLED screen, 128 × 64, SDA and SCL by jumper | 42 × 37 mm | 1.9 g |
| `board_6_joystick/` | Xbox 360 type analog stick: X, Y and button by jumper | 42 × 24 mm | 1.9 g |
| `board_7_buttons/` | Five 12 × 12 mm buttons on one pin (voltage divider) | 42 × 42 mm | 3.2 g |

Sizes leave out the knob. Order all boards **1.0 mm thick** with **castellated holes**.

**The joint.** Socket on the top edge, knob on the bottom edge, and 6 half-holes from left to right:
`GND · P0 · P1 · [knob] · P2 · 3V · GND`, at 5.5, 11 and 16.5 mm on each side of the knob's centre.
Every board passes all 6 straight through. These boards don't fit the two-tile version below.

**Choosing pins.** Each function has a solder jumper: a bar with three pads under it, P0, P1 and P2. Bridge the bar
to **one** pad with a blob of solder. Nothing works until you do. For the program in this README:

| Jumper | Solder to |
|---|---|
| Lights, `R+G` | P0 |
| Lights, `Y` | P1 |
| Servo | P2 |
| Screen, `SDA` and `SCL` (instead of the lights) | P0 and P1 |
| Joystick, `X` and `Y` (instead of the lights) | P0 and P1 |
| Buttons, `KEYS` (instead of red and green) | P0 |

**How many boards?** As many as you like, but they share three signal pins. Two boards on the same pin do the same
thing. Don't solder a servo to the same pin as a light. Support long ladders with a backing plate, because the seams
are weak against bending.

**Assembly.** Solder the joints first, then the resistors, LEDs, diode, capacitor, plug and terminal, then screw
in the servo (two M2 × 8 mm screws and nuts). The parts for each board are in the next table.
**Never connect the 6 V pack to 3V.**

**Parts for each board.** Order only the lines for the boards you build.

| Board | Parts |
|---|---|
| 1 Base | 5 M3 × 6 mm screws + nuts |
| 2 Lights | 5 mm LEDs: 1 red, 1 yellow, 1 green; resistors SMD 1206: 2 × 220 Ω, 1 × 100 Ω (green) |
| 3 Servo, or 4 Servo 90° (each) | SG90 servo; 2 M2 × 8 mm screws + nuts; 1N5819 diode; 470 µF / 10 V capacitor, 6.3 mm wide, 2.5 mm pitch; 1×3 pin header 2.54 mm; 2-pole screw terminal 2.54 mm; 4×AA battery holder |
| 5 Screen | 0.96" 128 × 64 SSD1306 I2C module with its 4-pin header; 2 M2 × 8 mm screws + nuts |
| 6 Joystick | Xbox 360 type analog stick; thumb cap |
| 7 Buttons | 5 push buttons 12 × 12 mm with caps; resistors SMD 1206: 2.2 kΩ, 6.8 kΩ, 10 kΩ, 15 kΩ, 39 kΩ |

**Protection diode.** Both servo boards have D1, a **1N5819** Schottky diode (40 V, 1 A, through-hole, DO-41), in series
with the battery's +. If the battery wires are swapped, no current flows and the servo and capacitor are safe. Turn its
stripe to the letter K, away from the terminal. It takes about 0.4 to 0.6 V, so the servo gets about 5.5 V from 4 fresh AA
alkaline batteries. Rechargeable AA cells (4 × 1.2 V) leave only about 4.4 V, a little under the 4.8 V the SG90 is rated for. The
two-tile version has no diode.

**Screen.** Board 5 holds the usual 0.96" 128 × 64 SSD1306 I2C module (27.3 × 27.8 mm, pins in the order **GND VCC SCL SDA**,
the same one as in [oled_boards](https://github.com/abourdim/oled_boards)). Some modules start with VCC: they don't fit. Solder it on its
pin header and hold it with two M2 screws. It relies on the module's own I2C pull-up resistors, which almost all modules have.

- The ladder doesn't carry the micro:bit's own I2C pins (P19, P20), so the jumpers choose two of P0, P1 and P2. Default: `SDA` on P0,
  `SCL` on P1, and the servo stays on P2.
- The lights use P0 and P1 too. Use the screen instead of board 2, or leave the lights' jumpers open.
- Put it below a servo board, so the barrier doesn't hide it.

In MakeCode (micro:bit V2), add two extensions by their address: `https://github.com/tinkertanker/pxt-oled-ssd1306` draws on the
screen, `https://github.com/bsiever/microbit-pxt-i2cpins` moves I2C to other pins. Set the pins before `OLED.init`:

```javascript
i2crr.setI2CPins(DigitalPin.P0, DigitalPin.P1)   // SDA, SCL
OLED.init(128, 64)
basic.forever(function () {
    OLED.clear()
    pins.servoWritePin(AnalogPin.P2, 90)
    OLED.writeStringNewLine("GO!")
    basic.pause(5000)
    OLED.clear()
    pins.servoWritePin(AnalogPin.P2, 0)
    OLED.writeStringNewLine("STOP")
    basic.pause(5000)
})
```

**Joystick.** Board 6 takes a bare Xbox 360 type analog stick (ALPS RKJXP1224 and its copies, 10 kΩ), soldered straight on the board, with
the push switch on the left and the potentiometers on the right and at the bottom. A thumb cap is sold separately. Sticks for PS4 and
Xbox One (ALPS RKJXV) are smaller and **don't fit**.

- `X` goes to P0 and `Y` to P1 by default, powered from 3V. Lights, screen and joystick all use P0 and P1: choose one of them per ladder.
- The button (`BTN`) pulls its pin to GND. Its jumper is open by default. If you use it, set that pin's pull to *up*.
- The holes fit both published footprints, [SparkFun's](https://github.com/sparkfun/SparkFun-KiCad-Libraries) and
  [the Xbox 360 stick adapter's](https://github.com/Magommo/Xbox-360-Controller-Thumbstick-Adapter). Print
  [`template_1to1.pdf`](board_6_joystick/template_1to1.pdf) at 100 % and try your stick on the paper before ordering.

```javascript
basic.forever(function () {        // stick left / right moves the barrier
    pins.servoWritePin(AnalogPin.P2, Math.map(pins.analogReadPin(AnalogPin.P0), 0, 1023, 0, 90))
    basic.pause(20)
})
```

**Buttons.** Board 7 has five 12 × 12 mm push buttons in a cross. They share **one** analog pin through a voltage divider: 10 kΩ from
the pin to 3V, and each button connects the pin to GND through its own resistor. Jumper `KEYS`: P0 by default, or P2 next to a screen.

| Button | Resistor (SMD 1206) | Reading, calculated | Use this range |
|---|---|---|---|
| Middle | none, straight to GND | 0 | 0 to 92 |
| Up | R2 2.2 kΩ | 184 | 93 to 298 |
| Left | R3 6.8 kΩ | 414 | 299 to 513 |
| Right | R4 15 kΩ | 614 | 514 to 714 |
| Down | R5 39 kΩ | 814 | 715 to 918 |
| None | R1 10 kΩ to 3V | 1023 | 919 and up |

Normal 5 % resistors are fine. Press one button at a time: two together give a lower reading that can look like another button.

```javascript
basic.forever(function () {        // up opens the barrier, down closes it
    const key = pins.analogReadPin(AnalogPin.P0)
    if (key > 92 && key < 299) pins.servoWritePin(AnalogPin.P2, 90)
    if (key > 714 && key < 919) pins.servoWritePin(AnalogPin.P2, 0)
    basic.pause(20)
})
```

Made by `gen_ladder.py`. `ladder_preview/` shows the seven boards together and is not for ordering.

---

# Two-tile version

The more compact version: two tiles that sit under the micro:bit in one row.

![The two tiles](png/top.png)

## Guide

- **Web page:** [abourdim.github.io/mbit_puzzle_tiles](https://abourdim.github.io/mbit_puzzle_tiles/) shows an animated assembly, the joint drawn to scale, design rules and troubleshooting. Its source is [`docs/index.html`](docs/index.html).
- **Joint guide:** how the puzzle lock and castellated half-holes work, how to solder a joint, and how to design a tile that fits.
  - Markdown: [`JOINT_GUIDE.md`](JOINT_GUIDE.md)
  - HTML: [abourdim.github.io/mbit_puzzle_tiles/joint-guide.html](https://abourdim.github.io/mbit_puzzle_tiles/joint-guide.html)
  - Editable doc: [Puzzle lock and castellated joints for micro:bit tiles](https://claude.ai/artifact/AWEHvGLzrvpWwZLDMA5Cen)

| Tile | What's on it | Size |
|---|---|---|
| **A: FEU / traffic light** | 3× 5 mm LEDs (red, yellow, green) + 1206 resistors. Screws onto the micro:bit's 5 rings with M3 screws. | 51 × 29 mm, L-shaped, about 1.3 g bare |
| **B: SERVO** | SG90 servo screwed straight into a cut-out, servo header, 4×AA screw terminal, 470 µF capacitor. | 40 × 19 mm, about 0.8 g bare |

Sizes leave out the knob. The boards are **1.0 mm thick** to keep them light. Weights are calculated from the
board area, without parts.

## How the tiles join

- Each joint has a **jigsaw knob** on one side and a matching **socket** (0.15 mm play) on the other.
- On every joint, 4 **castellated half-holes** line up: `GND · 3V · P2 · GND`. Put a blob of solder across each pair.
- Tile A has a knob on **both** sides of its LEDs. Tile B locks onto the **left** one, so it sits under the micro:bit,
  level with the LEDs. The right one is free for another tile later (button, buzzer...).

## micro:bit connection (rings only)

The tile goes under the micro:bit's bottom edge (about 9 mm overlap). M3 screws go through the
5 rings, with the nuts on the back of the tile. The metal screw makes the electrical contact.

| Ring | Used for |
|---|---|
| P0 | red **and** green LED (tri-state trick, see below) |
| P1 | yellow LED |
| P2 | servo signal (passed to tile B) |
| 3V | green LED supply, passed to the next tile |
| GND | ground |

- **Made for the micro:bit V2.** Ring positions come from its official
  [assembly drawing](https://tech.microbit.org/docs/hardware/assets/Microbit_V2_Assembly.pdf): Ø4 mm holes, 6.86 mm above the
  bottom edge, at x = 4.21 / 14.37 / 25.80 / 37.23 / 47.39 mm on a 51.6 mm wide board.
- The V2 has small parts on its back, down to about 9.8 mm above the bottom edge. Tile A stops about 0.5 mm below them.
  Before tightening the screws, check that the tile lies flat and touches none of them.
- The holes are **slotted ±0.5 mm sideways**, so a V1.5 should fit too.
- No copper on the top side under the micro:bit, so its small 1.27 mm edge pins can't short.

### Red + green on one pin

```
3V ──[100Ω]──►|── P0      green: lights when P0 = LOW
P0 ──[220Ω]──►|── GND     red:   lights when P0 = HIGH
```
When P0 is set as an input (floating), both LEDs are off: the two of them in series need about 4 V, and the micro:bit only gives 3.3 V.

## Mounting the servo

- The cut-out is 23.5 × 12.6 mm, for SG90 bodies up to 23.1 × 12.2 mm. Ear holes are 28 mm apart, slotted ±0.3 mm.
  Clones vary, so **measure your servo** before ordering.
- Push the plug and cable through first, then the servo, from the **front**. Its ears rest on the board.
  Fix it with two M2 × 8 mm screws and nuts.
- Put the shaft on the **left**, away from the LEDs. The barrier arm points left when closed. It swings up in front of
  the micro:bit, or down if you swap 90 and 0 in the program and turn the arm around.
- The servo body sticks out about 15 mm behind the board. Solder the joint and the other parts first.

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

## Parts (BOM), two-tile version

| Ref | Part | Qty |
|---|---|---|
| D1, D2, D3 | 5 mm LED: red, yellow, green | 3 |
| R1, R2 | 220 Ω resistor, SMD 1206 | 2 |
| R3 | 100 Ω resistor, SMD 1206 (green LED) | 1 |
| C1 | 470 µF / 10 V electrolytic, 6.3 mm wide, 2.5 mm pitch | 1 |
| J1 | 1×3 pin header, 2.54 mm (SG90 servo) | 1 |
| J2 | 2-pole screw terminal, 2.54 mm pitch (Phoenix MPT 0,5/2-2,54) | 1 |
| | SG90 servo + popsicle-stick barrier arm | 1 |
| | M2 × 8 mm screws + nuts, for the servo | 2 |
| | 4×AA battery holder | 1 |
| | M3 × 6 mm screws + nuts, bare aluminium (see below) | 5 |

### Lightest build

The screws and nuts weigh more than both boards, so they matter most. Calculated from their size:

| 5 × M3 × 6 mm screw + nut | Weight |
|---|---|
| steel | about 5 g |
| aluminium | about 1.8 g |

- Use **bare** aluminium. The screws carry the signals, and a coloured (anodised) coating doesn't conduct.
  Aluminium threads strip easily, so tighten gently. Steel works too, it is just heavier.
- Leave out the screw terminal J2 and solder the battery wires into its two holes. Glue or tie the wires
  down so they can't pull on the pads.

## Files

| Path | Contents |
|---|---|
| `gen_ladder.py` | Generator for the seven ladder boards (uses `gen_tiles.py`) |
| `board_1_base/` to `board_7_buttons/` | The ladder boards, one KiCad project each |
| `ladder_preview/` | All seven ladder boards together (preview only, not for ordering) |
| `gen_tiles.py` | Generator script (KiCad 9 `pcbnew` Python API). Change a number, run it again. |
| `tile_A_feu/` | Tile A board |
| `tile_B_servo/` | Tile B board |
| `lesson/` | Source of the 3D lesson; `build.py` writes `docs/learn.html` |
| `3dmodels/` | Simplified micro:bit V2, M3 screw + nut, SG90 servo, OLED and joystick 3D models, and the scripts that make them |
| `preview/` | Both tiles side by side (preview only, not for ordering) |
| `png/` | Rendered previews |

Rebuild the boards and run the design check:

```bash
python3 gen_ladder.py .
for b in board_*/*.kicad_pcb; do kicad-cli pcb drc "$b"; done

python3 gen_tiles.py .
kicad-cli pcb drc tile_A_feu/tile_A_feu.kicad_pcb
kicad-cli pcb drc tile_B_servo/tile_B_servo.kicad_pcb
```

Both tiles and all seven ladder boards pass DRC with 0 errors and 0 unconnected pads.

## Ordering notes

- Order each tile as a **separate design** and tick **castellated holes** (JLCPCB/PCBWay charge a bit more for them).
- Order both tiles **1.0 mm thick**. All tiles in a chain need the same thickness.
- This joint is smaller than the first version (up to commit `54d894b`). Old and new tiles don't fit each other.
- Before ordering, print tile A from KiCad at 1:1 and lay your micro:bit on it to check the ring positions.
- Gerbers are not in this repo yet.
