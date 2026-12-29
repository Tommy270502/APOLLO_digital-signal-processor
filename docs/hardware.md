# Hardware

Five schematic sheets: overview, power, audio, processor, controls. PDF: [apollo2_schematic.pdf](../hardware/renders/apollo2_schematic.pdf).

## Signal path

```text
IN -> relay -> buffer, 1.1 Mohm -> x0.5, 48 kHz low-pass -> codec -> STM32H743
                                                                         |
OUT <- relay <- x1.5, 39 kHz low-pass <- codec <-------------------------'
        \___ relay released: IN goes straight to OUT ___/
```

- Loudest input before clipping: 5.6 Vpp. Overall gain 1, polarity kept.
- Codec PCM3060, I2C address 0x46. Op-amps OPA1678.
- The relay (Omron G6K) is released in bypass, at start-up and without power.

## Supply

| Rail | Made by | Feeds | Test point |
| --- | --- | --- | --- |
| VBUS | USB-C charger: 5 V, then 9 V | power delivery chip U303 | |
| VIN | VBUS after fuse F101 and clamp D102 | 3.3 V converter, audio switch | TP101 |
| +3V3 (3.31 V) | TPS54308, fixed 350 kHz | processor, display, controls, relay | TP103 |
| +9V | VIN through Q101, closed by the processor | audio part | |
| +9VA | +9V through 10 ohm and 32 uF | op-amps, analog 5 V | TP102 |
| +5VA | LP2985 | codec, analog part | TP104 |
| +3.3VA | LP5907, from +5VA | codec, digital part | TP106 |
| VBIAS (3.3 V) | divider and op-amp | centre of the audio signal | TP201 |
| GND | | | TP107 |

- The converter runs at a fixed frequency because one that skips pulses can whistle in the audio band.
- The codec's 3.3 V is made from its own 5 V, so neither can be there alone. The PCM3060 data sheet asks for this to avoid latch-up.
- There is no other supply input. U303 (HUSB238) asks the charger for 9 V, 1.25 A. R310 + R311 (6.1k) choose the voltage.

| Plugged into | What happens |
| --- | --- |
| charger with PD, 9 V and at least 1.25 A | everything runs |
| charger or computer without 9 V | processor, display and update run; audio part off, pedal in bypass |
| nothing | bypass |

- The firmware measures VIN (PA3) and closes Q101 only between 8 and 11 V, then starts the codec, then the relay.
- Q101 closes in about 1 ms, so the charger does not see the empty capacitors behind it as a short.
- U302 protects the data lines and is tied to 3.3 V. Tied to VBUS, as in 5 V designs, it would clamp the 9 V.
- U303 also sits on the display's I2C bus (address 0x08); the firmware can read there what the charger offers.
- Chargers can put noise on the ground of an audio device. How quiet the pedal is with real chargers has to be measured.

## Connections

| Ref | What | Note |
| --- | --- | --- |
| J201, J202 | guitar IN, OUT, 6.35 mm | |
| J404 | expression pedal, 6.35 mm TRS | tip = wiper, ring = supply |
| J405 | MIDI IN, 3.5 mm TRS type A | isolated |
| J302 | USB-C | supply (PD, 9 V), firmware, settings |
| J402, J403 | footswitches: bypass, tap | momentary, JST PH 2-pin cable |
| J401 | display, 0.96 inch SSD1306, I2C | GND, VCC, SCL, SDA: some modules swap the first two |
| J301 | SWD | 1 3V3, 2 SWCLK, 3 GND, 4 SWDIO, 5 NRST, 6 SWO |

## Processor pins

| Function | Pins |
| --- | --- |
| Codec audio (SAI1) | PE2 clock, PE4 frame, PE5 bit clock, PE6 to codec, PE3 from codec |
| Codec control | PB8, PB9 I2C; PE1 reset |
| Knobs 1 to 4 | PC0, PC1, PA0, PA1 |
| Expression, supply measurement | PA2, PA3 (27k / 127k) |
| Audio supply on | PC10 |
| Display | PB10, PB11 |
| Encoder A, B, switch | PD12, PD13, PD11 |
| Footswitches, lights, relay | PD14, PD15; PC6, PC7; PD10 |
| MIDI in | PD6 |
| USB, SWD | PA11, PA12; PA13, PA14, PB3 |

## Board

| Layer | Use |
| --- | --- |
| 1 | parts, signals, ground |
| 2 | ground, unbroken |
| 3 | VIN, 9 V and 3.3 V areas; ground under the audio part |
| 4 | signals, ground; knobs, encoder, display and lights are fitted on this side |

- Stack-up JLC04161H-7628. One track width per class, enforced by a rule: signals 0.15, audio 0.2, supply 0.3, USB 0.28 mm.
- Exposed-copper border on both sides: 1.45 mm wide, tied to ground by 125 open vias every 2.5 mm.
- No via lies in a surface-mount pad.
- Side view: jacks and chips face the lid, knobs and display face the panel. IN is on the player's right.

## 3D models

KiCad's own library ships no model for seven part types here. They are in [Apollo.3dshapes](../hardware/libraries/Apollo.3dshapes),
made by [make_3d_models.py](../hardware/tools/make_3d_models.py) from the footprint outlines. Heights and shaft lengths are typical values:
check them against the real parts before cutting an enclosure. The display module and the knob caps are not modelled.

## Changing the board

The scripts in [hardware/tools](../hardware/tools) hold the coordinates and reasons. They call a KiCad MCP server, so
running them needs that server
and, for the shell scripts, `KICAD_CALLS` set to a program that runs a call list. Opening the project in KiCad 10 needs nothing else.
`board_check.py`, `via_in_pad.py` and `board_drc.sh` check a finished board.
