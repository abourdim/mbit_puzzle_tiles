<a href="https://workshop-diy.org"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/logo_wdiy_white.svg"><img src="docs/img/logo_wdiy.svg" alt="Workshop DIY" width="200"></picture></a>

powered by [workshop-diy.org](https://workshop-diy.org)

# micro:bit puzzle tiles: traffic light + servo barrier

**For kids: [the 3D lesson](https://abourdim.github.io/mbit_puzzle_tiles/learn.html)** shows how to click the boards together, solder, mount the
servo and micro:bit, and program it with blocks.

Small PCBs that fit together like jigsaw pieces to make one bigger board.

Three versions:

- **Plug-in ladder** (`plug_*`): 12 generic boards that plug and unplug with 2.54 mm pin headers. Cheapest boards to order.
- **Soldered ladder** (`board_*`): boards 1 to 8, joined by solder across castellated half-holes. Smaller, flatter, and permanent.
- **Two tiles**: the compact version, also soldered.

## The plug-in ladder: no castellated holes

<img src="png/plug_ladder.png" alt="The plug-in ladder boards" width="700">

| Board | Size | Bare weight (calculated) |
|---|---|---|
| `plug_1_base/` | 50 × 21 mm | 1.6 g |
| `plug_2_lights/` | 42 × 17.8 mm | 1.4 g |
| `plug_3_servo/` | 42 × 29.6 mm | 1.7 g |
| `plug_4_servo90/` | 42 × 38 mm | 2.1 g |
| `plug_5_oled/` | 42 × 43.8 mm | 2.6 g |
| `plug_6_joystick/` | 42 × 29.4 mm | 2.3 g |
| `plug_7_buttons/` | 42 × 39.6 mm | 3.1 g |
| `plug_8_robot_tht/` (for kids) | 55 × 77 mm | 5.7 g |
| `plug_8_robot/` (SMD) | 55 × 77 mm | 5.5 g |
| `plug_9_lipo/`, one 18650 cell | 42 × 86.8 mm | 6.7 g |
| `plug_10_neopixel/`, 8 NeoPixels around a pen hole | 42 × 32.6 mm | 2.3 g |
| `plug_11_battery90/`, board 9 with the cell across | 81 × 46 mm | 6.5 g |
| `plug_12_robot_lion/`, robot on one 18650 cell | 81 × 78 mm | 8.7 g |

Sizes leave out the puzzle tab and the pins, weights leave out all parts. Order them **1.0 mm thick**, with normal holes.

**The joint.** Two right-angle 1×3 pin headers on the top edge, two right-angle 1×3 sockets on the bottom edge, and a
5 × 4 mm puzzle tab between them. From left to right: `GND · P0 · P1 · [tab] · P2 · 3V · GND`. Slide the boards together
in one flat line, pull them straight to unplug. The two groups
are not at the same distance from the middle, so a board turned over does not fit.
Plug-in boards and soldered boards don't fit together.

**Headers to buy**, all 2.54 mm, single row, **right angle**, 3 pins:

| Board | Pin headers (top) | Sockets (bottom) |
|---|---|---|
| Base | – | 2 |
| Every other board | 2 | 2 |

Solder the headers flat on the board and flush with its edge. The other parts and the pin jumpers are the same as for the
soldered ladder below. On the joystick board the jumper pads are in the order P0, P1, P2.

**Unplug only with the power off.** On the robot and battery boards the top pins carry 3 V when the switch is on. Only friction holds the boards, so lay a long ladder flat on a table.

### Battery boards (9, 11 and 12)

Same circuit on all three. The parts sit in outlined groups, one per job.

- **Cell:** one 18650 in its holder, **or** one LiPo on the JST-PH or the screw terminal. Never two at once.
- **Holder:** the same place takes one of three types. Match the `+` of the holder to the `+` on the board.
  - A, MYOUNG BH-18650-A1AJ006 (LCSC C5290175): flat pins 70 mm apart, in the two long slots.
  - B, MYOUNG BH-18650-A1BJ033 (LCSC C49215505): pins 72 mm apart, in the two small holes.
  - C, the common ABS holder with pins about 72.9 mm apart: the same small holes. Not checked with a real one yet.
- **Charging:** USB-C, 6 pins. The IP5306-I2C charges at up to about 2 A, so use a good cell of 2000 mAh or more.
  A program can lower the current over I2C (address 0x75): bridge the SCL and SDA jumpers first (board 12 has two solder pads instead). Don't leave it charging alone.
- **3 V for the ladder:** AP2112K-3.3, then a diode. The switch (SS12D10G5, LCSC C7431054) turns it on and off.
- **5 V:** on the 2-pin header, started with the `5V ON` button. It switches itself off when almost nothing uses it.
- **Protection:** DW01A + FS8205A against a flat, overfull or shorted cell, and AO3401A against a cell put in backwards.

An adult solders this board and checks it with a meter before the first cell goes in.

### Robot on one 18650 cell (12)

Board 8's robot with the battery circuit above, all SMD. The cell lies across behind the wheels, and the ball caster is turned
90° under it. The motors run straight from the cell, at 3.0 to 4.2 V, so check that yours accept 4.2 V. Forwards only.
Left motor on P0, right motor on P1, unless you move the jumpers.

### NeoPixel board (10)

Eight 5050 NeoPixels in a ring around a 12 mm hole for a felt pen. Choose the data pin with the `DATA` jumper.
For full brightness bridge `POWER` to 5V and run two wires from the 5 V header of a battery board to `5V IN`.
Never bridge 5V and 3V together.

Made by `gen_plug.py`, with the tracks drawn by `plug_router.cpp` and kept in `plug_routes.json`.

## The soldered ladder: 8 generic boards

<img src="png/ladder_front.png" alt="The eight ladder boards" width="380">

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
| `board_8_robot_tht/` | Robot for kids to solder: 2 N20 motors, ball caster, 2 AAA cells. Always the last board | 55 × 62 mm | 4.7 g |
| `board_8_robot/` | The same robot, lighter, with SMD parts | 55 × 62 mm | 4.5 g |

Sizes leave out the knob. Order all boards **1.0 mm thick** with **castellated holes**.

**The joint.** Socket on the top edge, knob on the bottom edge, and 6 half-holes from left to right:
`GND · P0 · P1 · [knob] · P2 · 3V · GND`, at 5.5, 11 and 16.5 mm on each side of the knob's centre.
Every board passes all 6 straight through, except the robot, which ends the ladder. These boards don't fit the two-tile version below.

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
| Robot, `LEFT` and `RIGHT` (instead of the lights) | P0 and P1 |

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
| 2 Lights | 5 mm LEDs: 1 red, 1 yellow, 1 green; resistors SMD 0805: 2 × 220 Ω, 1 × 100 Ω (green) |
| 3 Servo, or 4 Servo 90° (each) | SG90 servo; 2 M2 × 8 mm screws + nuts; 1N5819 diode; 470 µF / 10 V capacitor, 6.3 mm wide, 2.5 mm pitch; 1×3 pin header 2.54 mm; 2-pole screw terminal 2.54 mm; 4×AA battery holder |
| 5 Screen | 0.96" 128 × 64 SSD1306 I2C module with its 4-pin header; 2 M2 × 8 mm screws + nuts |
| 6 Joystick | Xbox 360 type analog stick; thumb cap |
| 7 Buttons | 5 push buttons 12 × 12 mm with caps; resistors SMD 0805: 2.2 kΩ, 6.8 kΩ, 10 kΩ, 15 kΩ, 39 kΩ |
| 8 Robot, both versions | 2 N20 gear motors, **3 V** type, with M2 brackets and 43 × 19 mm wheels; W420 ball caster; 2 M3 × 6.5 mm spacers; 2 M3 × 4 mm screws (top) and 2 M3 × 5 mm (caster); 4 M2 × 6 mm screws + nuts; 2×AAA holder Keystone 2468; slide switch SK12D07VG4; 470 µF / 10 V capacitor, 6.3 mm wide; 2 zip ties, 2.5 mm wide, 150 mm long, reusable |
| 8 Robot, kids' version (`_tht`), add | 2 BC337-40 (or 2N2222) transistors; 2 × 470 Ω resistors, 1/4 W; 3 1N5819 diodes |
| 8 Robot, SMD version, add | 2 AO3400A; 1 AO3401A; 3 B5819W (SOD-123); resistors SMD 0805: 2 × 100 Ω, 2 × 100 kΩ |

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

| Button | Resistor (SMD 0805) | Reading, calculated | Use this range |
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

**Robot.** Board 8 ends the ladder and turns the micro:bit into a small robot: two N20 motors and a ball caster under the board, two AAA
cells on top. There are two versions of the same size. `board_8_robot_tht` has only parts with legs, for children to solder.
`board_8_robot` is lighter and uses SMD parts.

<img src="png/board_8_robot_tht.png" alt="Robot board, version for kids: finished robot, parts to solder, bare board and parts list" width="760">

- **3 V only: 2 alkaline AAA cells.** Never a LiPo or a 6 V pack, there is no regulator. Rechargeable AAA (2 × 1.2 V) are too weak.
- `LEFT` goes to P0 and `RIGHT` to P1 by default, the pins of the lights, screen and joystick. P2 stays free.
- **Forwards only.** 1023 is full speed, 0 is stop. To turn left, stop the left wheel. If a wheel turns backwards, swap its two wires.
- Use the 3 V type of N20. A 6 V motor runs at about half speed. Use small N20s: strong ones overload the diodes and transistors.
- Switch the robot **off** before plugging in the USB cable.
- Solder all small parts before you fix the motors, the caster and the battery holder: they cover the joints. The caster and
  motor sizes are the ones of [4wd_camera_robot_neo](https://github.com/abourdim/4wd_camera_robot_neo).
- Use reusable zip ties, or you must cut them to change the cells. Tighten them gently, the board is thin.
- By calculation, the robot stays stable with one short board (lights or joystick) between the base and the robot. With the screen it may tip forwards.
- **2N2222 instead of BC337-40:** match its legs to the letters C, B, E on the board. A PN2222A has the order E B C, so its flat side goes to
  the right. A P2N2222A has the order C B E, so its flat side goes to the left, as drawn.

Cells put in backwards do no harm by design: Q3 blocks them on the SMD version, and on the other one only a few mA can flow.
Not tested on a real robot yet.

```javascript
basic.forever(function () {        // drive in a square
    pins.analogWritePin(AnalogPin.P0, 1023)     // both wheels: forwards
    pins.analogWritePin(AnalogPin.P1, 1023)
    basic.pause(2000)
    pins.analogWritePin(AnalogPin.P0, 0)        // left wheel stops: turn left
    basic.pause(1000)
})
```

Made by `gen_ladder.py`. `ladder_preview/` shows the eight boards (robot in SMD) together and is not for ordering.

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
| **A: FEU / traffic light** | 3× 5 mm LEDs (red, yellow, green) + 0805 resistors. Screws onto the micro:bit's 5 rings with M3 screws. | 51 × 29 mm, L-shaped, about 1.3 g bare |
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
| R1, R2 | 220 Ω resistor, SMD 0805 | 2 |
| R3 | 100 Ω resistor, SMD 0805 (green LED) | 1 |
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
| `plug_1_base/` … `plug_12_robot_lion/` | The plug-in ladder, one KiCad board each |
| `gen_plug.py`, `plug_router.cpp`, `plug_routes.json` | Generator, router and tracks of the plug-in ladder |
| `gen_ladder.py` | Generator for the ladder boards (uses `gen_tiles.py`, and `logo_silk.json` for the logo on the robot) |
| `board_1_base/` to `board_8_robot_tht/` | The ladder boards, one KiCad project each |
| `ladder_preview/` | All eight ladder boards together (preview only, not for ordering) |
| `gen_tiles.py` | Generator script (KiCad 9 `pcbnew` Python API). Change a number, run it again. |
| `tile_A_feu/` | Tile A board |
| `tile_B_servo/` | Tile B board |
| `lesson/` | Source of the 3D lesson; `build.py` writes `docs/learn.html` |
| `3dmodels/` | Simplified micro:bit V2, M3 screw + nut, SG90 servo, OLED and joystick 3D models with the scripts that make them, and the robot's motor, bracket, wheel, caster and spacers |
| `preview/` | Both tiles side by side (preview only, not for ordering) |
| `png/` | Rendered previews |

Rebuild the boards and run the design check:

```bash
python3 gen_ladder.py .
python3 gen_plug.py .
for b in board_*/*.kicad_pcb; do kicad-cli pcb drc "$b"; done

python3 gen_tiles.py .
kicad-cli pcb drc tile_A_feu/tile_A_feu.kicad_pcb
kicad-cli pcb drc tile_B_servo/tile_B_servo.kicad_pcb
```

Both tiles and all ladder boards, both robots included, pass DRC with 0 errors and 0 unconnected pads.

## Ordering notes

- Order each tile as a **separate design** and tick **castellated holes** (JLCPCB/PCBWay charge a bit more for them).
- Order both tiles **1.0 mm thick**. All tiles in a chain need the same thickness.
- This joint is smaller than the first version (up to commit `54d894b`). Old and new tiles don't fit each other.
- Before ordering, print tile A from KiCad at 1:1 and lay your micro:bit on it to check the ring positions.
- Gerbers are not in this repo yet.
