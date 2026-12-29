# Ordering APOLLO 2 rev A at JLCPCB

Order `jlcpcb_revA`, exported on 29 December 2026 after the owner approved the look. Nothing has been uploaded or ordered.

| Form field | File |
| --- | --- |
| Gerber file | `jlcpcb_revA/apollo-pedal_gerbers.zip` |
| BOM file | `jlcpcb_revA/apollo-pedal_BOM_JLCPCB.csv` |
| CPL file | `jlcpcb_revA/apollo-pedal_CPL_JLCPCB.csv` |

## Know this first

- **No board of this design exists yet.** The circuit was checked on paper and by software, not measured. Order the smallest number: 5 boards, 2 of them assembled.
- **The processor's driver code is not written.** Until it is, a finished board shows 3.3 V and answers as a USB bootloader, but the audio part stays off and the guitar only passes through.

## Board settings

| Option | Choose |
| --- | --- |
| Layers, size | 4, 100 x 62 mm |
| Thickness | 1.6 mm |
| Colour, silkscreen | black (matte black only if it is offered together with assembly), white |
| Finish | HASL, lead-free |
| Outer / inner copper | 1 oz / 0.5 oz |
| Stackup | JLC04161H-7628 |
| Via covering | tented |
| Smallest via | 0.25 mm hole, 0.5 mm pad. JLCPCB's page names a surcharge only for pads below 0.45 mm |
| Mark on PCB | remove mark |
| Confirm production file | yes |

Remark to paste:

```text
The bare copper border on both sides, its open 0.5 mm vias and the bare copper lettering "APOLLO 2" on the back are intended. Please keep them free of solder mask. Please do not place tooling holes or marks in the border.
```

## Assembly settings

| Option | Choose |
| --- | --- |
| Type, side | Economic, top side |
| Quantity | 2 |
| Tooling holes | added by JLCPCB |
| Confirm parts placement | yes |

If the form refuses Economic, take Standard: the files stay the same.

## Look at this in the placement preview

KiCad and JLCPCB can count rotation differently. With the jacks at the top:

| Part | Must be |
| --- | --- |
| U301, U201, U202, U303 | pin 1 at the upper left |
| U203, U302 | pin 1 at the lower left |
| U401 | pin 1 at the upper left |
| K201 | pin 1 at the lower left; the line on the relay is on the left |
| D102, D105, D201, D404 | cathode stripe on the left |
| U101, U103, U104 | pin 1 at the upper left |
| J302, J405 | opening towards the upper edge |

- **J302 (USB-C) and J405 (MIDI) reach the board edge**, J405 by 0.7 mm beyond it. JLCPCB's pages do not say how near an assembled part may be. If they ask, choose edge rails, or leave J405 out and solder it yourself.
- **J302:** a plastic peg hole and a slot of the socket are 0.35 mm apart, below the 0.45 mm on JLCPCB's page. It is KiCad's standard footprint for this socket.

## Cost, 29 December 2026

In USD, before shipping and import tax.

| | 2 assembled | 5 assembled |
| --- | --- | --- |
| Parts, 25.66 per board | 51 | 128 |
| Fees for 17 Extended parts | 52 | 52 |
| Setup and stencil (price of 22 December) | 10 | 10 |
| Solder joints (495 per board), X-ray if asked | see form | see form |
| 5 bare boards | see form | see form |

Not included: the parts below, footswitches, display, enclosure (1590BB, fit not checked), charger.

## Solder yourself

| Side | Parts |
| --- | --- |
| Jacks' side | J201, J202, J404: Neutrik NMJ6HCD2; J301: 6-pin header, 2.54 mm |
| Knobs' side | RV401 to RV404: Alpha RD901F-40, 10k linear; SW401: Alps EC11E with switch; J401: 4-pin header; D401, D402: 3 mm lights |

Two PH 2-pin cables go from J402 and J403 to momentary footswitches.

## Checks at export

| Check | Result |
| --- | --- |
| Schematic rules | 0 errors, 0 warnings; 541 of 541 pins as intended |
| Board rules | 0 errors, 0 open connections |
| Warnings accepted | 32: printed outlines over the edge or bare metal, one text overlap |
| Parts | all 52 numbers found, stock enough for 5 boards |
| Package | PASS; 146 parts placed, none missing |
| Gerber pictures | [front](revA_gerber_front.png), [back](revA_gerber_back.png): same as the approved look, 100.00 x 62.00 mm |
| Component hole rings | 0.2 mm or more |

KiCad's comparison of board and schematic also lists 130 messages about names of unconnected or unnamed nets and the 4 screw holes; a pin-by-pin comparison found no difference.

When the boards arrive: [first power-up](../../docs/first-power-up.md).

Sources, read on 29 December 2026: https://jlcpcb.com/capabilities/pcb-capabilities, https://jlcpcb.com/capabilities/pcb-assembly-capabilities, https://jlcpcb.com/help/article/pcb-assembly-faqs
