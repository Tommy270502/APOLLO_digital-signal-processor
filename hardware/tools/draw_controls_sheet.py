import sys; from sheetlib import *
s = Sheet(sys.argv[1], 400); R, c, part, net, rail, nc = s.R, s.c, s.part, s.net, s.rail, s.nc
s.block('Knobs', 15.24, 30.48, '10k linear. Supplied from VDDA, the reference of the converter. 1k and 100 nF remove scratch noise above 1.6 kHz.')
for i in range(4):
    x = 27.94 + i * 45.72; p = part('Device:R_Potentiometer', f'RV{401 + i}', '10k lin', x, 60.96, 'Potentiometer_THT:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical', hand=True); r = R('1k', x + 12.7, 60.96, 90); k = c('100n', x + 22.86, 68.58)
    rail('VDDA', x, 57.15, f'{p}.1'); net(None, f'{p}.2', f'{r}.1'); net(f'POT{i + 1}', f'{r}.2', f'{k}.1'); net('GND', f'{p}.3', f'{k}.2')
s.block('Encoder', 208.28, 30.48, 'Turn: choose effect. Press: the TIME knob sets the delay again after tap tempo. 10k and 10 nF: 0.1 ms.')
e = part('Device:RotaryEncoder_Switch_MP', 'SW', 'EC11E', 248.92, 63.5, 'Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm', hand=True)
for i, (n, p) in enumerate((('ENC_A', 'A'), ('ENC_B', 'B'), ('ENC_SW', 'S1'))):
    x = 281.94 + 25.4 * i; r = R('10k', x, 53.34); k = c('10n', x, 68.58); rail('+3V3', x, 49.53, f'{r}.1'); net(n, f'{r}.2', f'{k}.1'); net(n, f'{e}.{p}', style='label'); net('GND', f'{k}.2', style='power')
net('GND', f'{e}.C', f'{e}.S2', f'{e}.MP', style='power')
s.block('Display: 0.96 inch, 128 x 64, I2C', 15.24, 101.6, 'Pin order of the module: GND, VCC, SCL, SDA. Some makers swap the first two: check before soldering.')
o = part('Connector_Generic:Conn_01x04', 'J', 'OLED', 71.12, 132.08, 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical', hand=True); k = c('10u', 25.4, 132.08); r1 = R('4.7k', 38.1, 129.54); r2 = R('4.7k', 48.26, 129.54)
rail('+3V3', 25.4, 125.73, f'{k}.1'); s.XC += [('batch_add_wires', dict(wires=[[[25.4, 125.73], [25.4, 128.27]]]))]; rail('+3V3', 38.1, 125.73, f'{r1}.1'); rail('+3V3', 48.26, 125.73, f'{r2}.1')
net('OLED_SCL', f'{r1}.2', style='label'); net('OLED_SDA', f'{r2}.2', style='label'); net('OLED_SCL', f'{o}.3', style='label'); net('OLED_SDA', f'{o}.4', style='label'); net('+3V3', f'{o}.2', style='power'); net('GND', f'{o}.1', style='power'); net('GND', f'{k}.2', style='power')
s.block('Footswitches', 124.46, 101.6, 'Momentary switches in the enclosure, on two-wire cables.\nLeft: tap tempo. Right: effect on / bypass.')
for i in (0, 1):
    x = 134.62 + i * 55.88; j = part('Connector_Generic:Conn_01x02', 'J', 'B2B-PH-SM4-TB', x, 137.16, 'Connector_JST:JST_PH_B2B-PH-SM4-TB_1x02-1MP_P2.00mm_Vertical', mirrorY=True); q = R('10k', x + 12.7, 129.54); r = R('1k', x + 22.86, 137.16, 90); k = c('100n', x + 33.02, 144.78)
    rail('+3V3', x + 12.7, 125.73, f'{q}.1'); net(None, f'{j}.1', f'{q}.2', f'{r}.1'); net(f'FS{i + 1}', f'{r}.2', f'{k}.1'); net('GND', f'{j}.2', f'{k}.2')
s.block('Panel lights', 251.46, 101.6, '3 mm lights through the panel, about 1 mA.')
for i in (0, 1):
    x = 276.86 + 45.72 * i; r = R('1k', x, 132.08, 90); d = part('Device:LED', 'D', 'LED 3 mm', x + 15.24, 132.08, 'LED_THT:LED_D3.0mm', 180, hand=True); net(f'LED{i + 1}', f'{r}.1', style='label'); net(None, f'{r}.2', f'{d}.2'); net('GND', f'{d}.1')
s.block('Expression pedal', 15.24, 172.72, 'Usual wiring: tip = wiper, ring = supply. 470 ohm limits the current when a plain cable shorts the ring.\nBAT54S keeps the pin between ground and 3.3 V.')
j = part('Apollo:NMJ6HCD2', 'J', 'NMJ6HCD2', 27.94, 208.28, 'Connector_Audio:Jack_6.35mm_Neutrik_NMJ6HCD2_Horizontal', hand=True); a = R('470', 53.34, 198.12); b = R('1k', 68.58, 208.28, 90); g = R('100k', 58.42, 218.44)
b_ = part('Diode:BAT54S', 'D', 'BAT54S', 91.44, 208.28, 'Package_TO_SOT_SMD:SOT-23'); k = c('100n', 109.22, 215.9)
rail('VDDA', 53.34, 194.31, f'{a}.1'); net('EXP_RING', f'{a}.2', f'{j}.R', style='label'); net('EXP_TIP', f'{j}.T'); net('EXP_TIP', f'{g}.1', f'{b}.1', at=(64.77, 208.28, 180)); net('EXP', f'{b}.2', f'{b_}.3', f'{k}.1', style='label'); net('GND', f'{b_}.1', style='power'); net('+3V3', f'{b_}.2', style='power'); net('GND', f'{g}.2', style='power'); net('GND', f'{k}.2', style='power'); net('GND', f'{j}.S', f'{j}.SN', style='power'); nc(j, 'TN', 'RN')
s.block('MIDI input, 3.5 mm TRS type A', 154.94, 172.72, 'Ring = DIN pin 4, tip = DIN pin 5. Isolated by H11L1, which needs 1.6 mA to switch.\nThe cable shield stays open at the receiver, as the MIDI standard asks.')
j = part('Connector_Audio:AudioJack4', 'J', 'PJ-320D', 167.64, 208.28, 'Connector_Audio:Jack_3.5mm_PJ320D_Horizontal'); r = R('220 0603', 193.04, 203.2, 90); d = part('Diode:1N4148W', 'D', '1N4148W', 208.28, 208.28, 'Diode_SMD:D_SOD-123', 270)
u = part('Isolator:H11L1', 'U', 'H11L1S', 231.14, 208.28, 'Package_DIP:SMDIP-6_W9.53mm'); p = R('1k', 256.54, 200.66); k = c('100n', 269.24, 203.2)
net('MIDI_4', f'{j}.R1', f'{r}.1', style='label'); net('MIDI_A', f'{r}.2', f'{d}.1', f'{u}.1'); net('MIDI_5', f'{j}.T', f'{d}.2', f'{u}.2', style='label'); nc(j, 'S', 'R2'); s.open(u, '3')
rail('+3V3', 256.54, 196.85, f'{p}.1'); rail('+3V3', 269.24, 199.39, f'{k}.1'); net('+3V3', f'{u}.6', style='power'); net('MIDI_RX', f'{u}.4', f'{p}.2', style='label'); net('GND', f'{u}.5', style='power'); net('GND', f'{k}.2', style='power')
I, O, Z = 'input', 'output', 'bidirectional'
s.ports(299.72, 172.72, [('POT1', O), ('POT2', O), ('POT3', O), ('POT4', O), ('EXP', O), ('ENC_A', O), ('ENC_B', O), ('ENC_SW', O), ('FS1', O), ('FS2', O), ('OLED_SCL', I), ('OLED_SDA', Z), ('LED1', I), ('LED2', I), ('MIDI_RX', O)])
s.write(sys.argv[2])
