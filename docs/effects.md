# Effects and controls

| Effect | Knob 1 | Knob 2 | Knob 3 | Knob 4 |
| --- | --- | --- | --- | --- |
| DRIVE | gain | tone | level | mix |
| TREMOLO | rate, 0.5 to 12 Hz | depth | shape, sine to square | mix |
| CHORUS | rate | depth | feedback | mix |
| DELAY | time, 20 ms to 1.5 s | repeats | tone | mix |
| REVERB | size | damping | tone | mix |

| Control | Does |
| --- | --- |
| Right footswitch | effect on, or true bypass |
| Left footswitch | tap tempo for the delay |
| Encoder, turn | next or previous effect |
| Encoder, press | the TIME knob sets the delay again |
| Expression pedal | mix |

Switching fades over 10 ms, then the relay moves, so nothing clicks in the digital path. Without 9 V from the charger the pedal stays in bypass.

## MIDI, channel 1

| Message | Does |
| --- | --- |
| Program change 1 to 5 | drive, tremolo, chorus, delay, reverb |
| CC 20 to 23 | knobs 1 to 4; the real knob takes over when it is moved |
| CC 80 | effect on (64 or more) or off |
| CC 81 | tap |
| Clock | sets the delay time to one quarter note |

## Code

| File | Content |
| --- | --- |
| [fx/pedal_fx.c](../firmware/fx/pedal_fx.c) | the effects; no hardware access, no heap; 437 KiB of state for the 512 KiB AXI RAM |
| [app/pedal_app.c](../firmware/app/pedal_app.c) | footswitches, knobs, MIDI, bypass and supply sequence |
| [app/midi.c](../firmware/app/midi.c) | MIDI reader |

The board layer, still to be written, calls `pedal_tick()` every millisecond and `fx_process()` for every block of 48 samples.

## Tests

`make -C firmware test` runs 43 checks on the PC; `sanitize` repeats them with memory and arithmetic checks. They cover every effect at every
knob extreme, clicks when switching, decay of repeats and reverb, tap tempo, the switching order of codec, relay and effect, a charger without 9 V, a supply that is too high or sags, and two million random MIDI bytes.

They do not show how it sounds or how much processor time it needs. Both need a board.
