# First power-up

Nothing here has been done yet: rev A exists only as files.

## 1. Solder by hand

JLCPCB fits the surface-mount parts. These come separately:

| Side | Parts |
| --- | --- |
| Parts side | J201, J202, J404 (Neutrik NMJ6HCD2), J301 (6-pin header) |
| Panel side | RV401 to RV404 (10k linear, 9 mm), SW401 (encoder with switch), J401 (4-pin header), D401, D402 (3 mm lights) |

Check the pin order of the display before soldering it.

## 2. Without a guitar

1. Look at the diodes, U301, U203 and U303: pin 1 and stripe as in the picture of the parts side.
2. Resistance from TP107 to TP101, TP102, TP103 and TP104: no short.
3. Computer or plain 5 V charger: TP101 about 5 V, TP103 3.3 V, TP102, TP104 and TP106 0 V.
4. Hold BOOT, tap RESET: the computer finds "STM32 BOOTLOADER".
5. Then a PD charger that offers 9 V. TP101 must show 9 V, never more. The other points follow once the firmware runs:

| Point | Expected |
| --- | --- |
| TP101 | 8.5 to 9.4 V |
| TP102 | about 0.3 V below TP101 |
| TP103 | 3.3 V |
| TP104 | 5.0 V |
| TP106 | 3.3 V |
| TP201 | 3.3 V |

TP104 has no printed name: it is the round pad between D403 and the display header, next to the processor.

## 3. With a guitar

1. No power: IN passes to OUT.
2. Power on: still bypass, no thump.

## 4. Measure, then write the values here

| What | Expected | Measured |
| --- | --- | --- |
| Supply current at 9 V, effect on | below 250 mA (estimate) | |
| Gain with effect on, dry | 0 dB, +-0.5 dB | |
| Loudest input before clipping | 5.6 Vpp | |
| Response at 20 Hz and 20 kHz | within 1 dB | |
| Noise at the output, input shorted | not predicted | |
| Noise with at least three different chargers, and with a power bank | no audible difference | |
| Tone at 350 kHz divided down into the audio band | none audible | |
| Processor time per 1 ms block, reverb | below 0.5 ms | |
| Fit in the enclosure (1590BB) | not checked against a real one | |
