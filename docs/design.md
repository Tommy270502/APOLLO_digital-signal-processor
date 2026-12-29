# APOLLO 2: programmable guitar effects pedal

Date: 2026-12-29. Asked for by the owner: a guitar effects pedal, assembled by JLCPCB,
powered by USB-C Power Delivery, with an exposed copper edge and stitching vias. Everything else below was left to the builder and is marked as such by being here; correct
anything that is wrong.

## Intent

Turn APOLLO from a DSP demonstration board into an instrument: plug in a guitar,
choose an effect, turn knobs, play. The board must be orderable from JLCPCB with
their parts, and the firmware must stay open and hackable over USB.

**Goals**

- Quiet, high-impedance guitar input and true bypass that also works unpowered.
- Enough memory and speed for delay, reverb and drive at 48 kHz.
- Every surface-mount part has a verified LCSC number and is placed by JLCPCB.
- Reuse the existing filter code, its host tests and the command interface.

**Non-goals for this revision:** stereo, battery operation, Bluetooth, a phone app.

**Anti-goals:** audible switching noise; a pedal that mutes the guitar when power
is lost; features claimed in the documentation that nobody has tested.

## Approaches considered

| Approach | Gain | Cost | Decision |
| --- | --- | --- | --- |
| STM32H743 + PCM3060 on one board | 1 MB internal RAM, no external memory; same STM32 tools as before | about USD 16 for the two chips | **chosen** |
| Ready-made DSP module on a carrier | least risk | not a new APOLLO; module bought and fitted separately | rejected |
| RP2350B + PSRAM + codec | cheapest | new toolchain, slower delay memory, less floating-point speed | rejected |

## Signal path

```text
IN -> relay -> 1.1 Mohm buffer -> x0.5 low-pass -> ADC | STM32H743 | DAC -> x1.5 low-pass -> relay -> OUT
        \_______________________ true bypass (relay released) ______________________/
```

- Input accepts 5.6 Vpp before clipping (2.8 of the codec's 3.0 Vpp full scale).
- Total gain is 1. Both filter stages invert, so polarity is kept.
- Relay released = bypass. Losing power therefore gives a dry signal.

## Controls and connections

| Item | Use |
| --- | --- |
| 4 knobs | three effect parameters and mix |
| Encoder with switch, 128 x 64 OLED | choose effect |
| 2 footswitches with LEDs | bypass; tap tempo |
| 6.35 mm IN, OUT, EXP | guitar, amplifier, expression pedal |
| 3.5 mm TRS MIDI IN (type A), isolated | effect, knobs, tempo |
| USB-C | supply (Power Delivery, 9 V), firmware update without a programmer, command interface |

## Power

- Powered by USB-C Power Delivery (owner's request, 2026-12-29). Dropping the 9 V jack was the designer's call.
  HUSB238 asks for 9 V at 1.25 A without firmware. Resettable fuse, TVS.
- 3.3 V: TPS54308 straight from 5 or 9 V, chosen because it switches at a fixed 350 kHz at every
  load. It also feeds the relay (3 V coil).
- The audio part gets 9 V through a switch that the processor closes only between 8 and 11 V.
- Analog 5 V: separate LP2985 from filtered 9 V. The codec's 3.3 V comes from that
  5 V rail, as the PCM3060 datasheet asks (section "Power Supply Pins"), to avoid latch-up.
- A computer or charger without 9 V powers only the digital part, enough to flash and configure; the pedal stays in bypass.

## Mechanics

- Fits a 1590BB enclosure (about 119 x 94 x 34 mm) in landscape.
- Board 100 x 62 mm, 4 layers, matte black with an exposed, stitched border. Surface-mount parts, jacks and USB on the
  side facing the lid; knobs, encoder, display and LEDs on the side facing the panel.
- Footswitches are fixed to the enclosure and plug in with two-wire cables.
- Jacks, knobs, encoder, LEDs and display header are soldered by hand.

## Acceptance

1. ERC and DRC report no errors; every pin of the netlist is compared with the intended list.
2. Every assembled part has an LCSC number, stock and a matching footprint.
3. The JLCPCB package verifies as PASS after the owner approved the look.
4. Host tests pass; firmware claims are limited to what was run.
5. Noise, gain and bypass are listed as measurements to make on the first board.
