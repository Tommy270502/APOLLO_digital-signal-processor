# APOLLO 2

A programmable guitar effects pedal. Plug in a guitar, choose an effect, turn four knobs, play.
Everything is open: schematic, board, effects and tests.

![Parts side](hardware/renders/apollo2_angle.png)

![Panel side](hardware/renders/apollo2_panel_angle.png)

| | |
| --- | --- |
| Sound | 24 bit, 48 kHz, mono, 1 ms blocks |
| Processor | STM32H743, 480 MHz, 1 MB RAM |
| Effects | drive, tremolo, chorus, delay (up to 2 s), reverb |
| Controls | 4 knobs, encoder, 128 x 64 display, 2 footswitches, expression pedal, MIDI (3.5 mm TRS type A) |
| Bypass | relay; the guitar passes even without power |
| Supply | USB-C charger with Power Delivery that offers **9 V, 1.25 A or more** (most from 18 W) |
| Update | the same USB-C port, no programmer needed |
| Board | 100 x 62 mm, 4 layers, matte black, exposed silver border |

## Status, 29 December 2026

| Part | State |
| --- | --- |
| Schematic | done; ERC 0 errors, 0 warnings; every pin compared with the intended list |
| Board, rev A | done; DRC 0 errors, nothing unconnected; **never built or measured** |
| Order files | [ready, with order guide](hardware/production/README.md); nothing ordered yet |
| Effects and control logic | done; host tests pass |
| Start-up and driver code for the STM32H743 | **not written yet**; a first board cannot make sound until it is |

## Where to find what

| Path | Content |
| --- | --- |
| [docs/hardware.md](docs/hardware.md) | how the circuit works, connectors, test points, supply |
| [docs/effects.md](docs/effects.md) | effects, knobs, MIDI, tests |
| [docs/first-power-up.md](docs/first-power-up.md) | hand soldering, first tests, what to measure |
| [docs/design.md](docs/design.md) | what was decided, and why |
| [hardware/apollo-pedal](hardware/apollo-pedal) | KiCad 10 project |
| [hardware/production](hardware/production/README.md) | files and guide for ordering at JLCPCB |
| [hardware/tools](hardware/tools) | scripts that draw the sheets, place and route |
| [firmware](firmware) | effects, control logic, tests |
| [legacy](legacy) | the first APOLLO: STM32F401 signal-processing board and its firmware |

## Try the code

```bash
make -C firmware test sanitize
```
