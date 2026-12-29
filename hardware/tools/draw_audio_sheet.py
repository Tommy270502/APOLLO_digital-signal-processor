import sys; from sheetlib import *
s = Sheet(sys.argv[1], 200); R, c, part, net, rail, nc = s.R, s.c, s.part, s.net, s.rail, s.nc
JK = 'Connector_Audio:Jack_6.35mm_Neutrik_NMJ6HCD2_Horizontal'; SO8 = 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'
# jacks and relay
s.block('Jacks and true bypass', 15.24, 30.48, 'Relay released = guitar straight to the amplifier, also without power (G6K data sheet: 3-2 and 6-7 closed at rest).\nAn empty input jack grounds itself.')
ji = part('Apollo:NMJ6HCD2', 'J', 'NMJ6HCD2', 27.94, 60.96, JK, hand=True); jo = part('Apollo:NMJ6HCD2', 'J', 'NMJ6HCD2', 27.94, 93.98, JK, hand=True)
k = part('Relay:G6K-2', 'K', 'G6K-2F-Y 3V', 83.82, 76.2, 'Relay_SMD:Relay_DPDT_Omron_G6K-2F-Y')
net('IN_JACK', f'{ji}.T', f'{k}.3', style='label'); net('OUT_JACK', f'{jo}.T', f'{k}.6', style='label')
net('BYPASS', f'{k}.2', f'{k}.7', style='label'); net('FX_IN', f'{k}.4', style='label'); net('FX_OUT', f'{k}.5', style='label')
net('GND', f'{ji}.S', f'{ji}.SN', f'{ji}.TN'); net('GND', f'{jo}.S', f'{jo}.SN')
nc(ji, 'R', 'RN'); nc(jo, 'R', 'RN', 'TN')
s.block('Relay driver', 124.46, 30.48, 'Coil 3 V, 33 mA, on 3.3 V. D201 takes the coil\'s energy.\nR202 keeps the pedal in bypass while the processor starts.')
q = part('Transistor_FET:AO3400A', 'Q', 'AO3400A', 157.48, 81.28, 'Package_TO_SOT_SMD:SOT-23'); rg = R('100', 142.24, 81.28, 90); rp = R('100k', 149.86, 91.44)
d = part('Diode:1N4148W', 'D', '1N4148W', 160.02, 63.5, 'Diode_SMD:D_SOD-123', 270)
net('RELAY', f'{rg}.1'); net(None, f'{rg}.2', f'{q}.G', f'{rp}.1'); net('COIL', f'{q}.D', f'{d}.2'); net('COIL', f'{k}.8', style='label')
rail('+3V3', 160.02, 55.88, f'{d}.1'); s.XC += [('batch_add_wires', dict(wires=[[[160.02, 55.88], [160.02, 59.69]]]))]
rail('+3V3', 73.66, 66.04, f'{k}.1'); s.XC += [('batch_add_wires', dict(wires=[[[73.66, 66.04], [73.66, 68.58]]]))]
net('GND', f'{q}.S', f'{rp}.2')
# input
s.block('Guitar input: 1.1 Mohm, gain 0.5', 15.24, 116.84, 'R203 and R204 in parallel load the pickup with 1.1 Mohm. 7 Hz high-pass (10 nF), radio filter 1.6 MHz.\nSecond stage as PCM3060 figure 34a: gain 10k / 20k, 48 kHz low-pass, centred on the codec\'s VCOM. 5.6 Vpp in = 2.8 of 3.0 Vpp full scale.')
r1 = R('2.2M', 27.94, 154.94); ci = c('10n C0G', 38.1, 147.32, 90); r2 = R('2.2M', 48.26, 154.94); r3 = R('1k', 58.42, 147.32, 90); cr = c('100p', 68.58, 154.94)
ua = part('Amplifier_Operational:OPA1678', 'U201', 'OPA1678IDR', 86.36, 149.86, SO8, unit=1); part('Amplifier_Operational:OPA1678', 'U201', 'OPA1678IDR', 152.4, 152.4, SO8, unit=2); s.n['U'] = 201
ca = c('10u 25V', 109.22, 149.86, 90); r4 = R('20k', 121.92, 149.86, 90); r5 = R('10k', 152.4, 137.16, 90); cf = c('330p C0G', 152.4, 127, 90); r6 = R('1k', 172.72, 152.4, 90)
net('FX_IN', f'{r1}.1', f'{ci}.1', at=(34.29, 147.32, 180)); net(None, f'{ci}.2', f'{r2}.1', f'{r3}.1'); net(None, f'{r3}.2', f'{cr}.1', 'U201.3')
net('VBIAS', f'{r2}.2', style='label'); net('INBUF', 'U201.1', 'U201.2', f'{ca}.1'); net(None, f'{ca}.2', f'{r4}.1')
net(None, f'{r4}.2', 'U201.6', f'{r5}.1', f'{cf}.1'); net(None, 'U201.7', f'{r5}.2', f'{cf}.2', f'{r6}.1'); net('CODEC_IN', f'{r6}.2'); net('VCOM', 'U201.5', style='label')
net('GND', f'{r1}.2', f'{cr}.2', style='power')
# output
s.block('Output: gain 1.5, unity overall', 15.24, 187.96, 'PCM3060 figure 34c with gain 15k / 10k and a 39 kHz second-order low-pass (-0.3 dB at 20 kHz). Both filter stages invert, so the polarity is kept.\nR213 discharges the output capacitor, so the relay does not click.')
co = c('10u 25V', 30.48, 218.44, 90); r7 = R('10k', 43.18, 218.44, 90); c33 = c('3.3n C0G', 53.34, 226.06); r8 = R('1k', 63.5, 218.44, 90); r9 = R('15k', 78.74, 205.74, 90); c22 = c('330p C0G', 91.44, 210.82, 90)
part('Amplifier_Operational:OPA1678', 'U202', 'OPA1678IDR', 91.44, 220.98, SO8, unit=1); s.n['U'] = 202
cq = c('10u 25V', 119.38, 220.98, 90); ra = R('100', 142.24, 220.98, 90); rb = R('100k', 129.54, 228.6)
net('CODEC_OUT', f'{co}.1', style='label'); net(None, f'{co}.2', f'{r7}.1'); net('MFB', f'{r7}.2', f'{c33}.1', f'{r8}.1', f'{r9}.1'); net(None, f'{r8}.2', 'U202.2', f'{c22}.1')
net('OUTBUF', 'U202.1', f'{r9}.2', f'{c22}.2', f'{cq}.1'); net('VBIAS', 'U202.3', at=(83.82, 218.44, 180)); net(None, f'{cq}.2', f'{rb}.1', f'{ra}.1'); net('FX_OUT', f'{ra}.2')
net('GND', f'{c33}.2', f'{rb}.2', style='power')
# bias
s.block('Bias and op-amp supply', 187.96, 187.96, '9VA x 68k / 168k = 3.3 V at 8.15 V: the middle of the OPA1678 input range\n(0.5 V to V+ - 2 V, data sheet section 6).')
g1 = R('100k', 200.66, 213.36); g2 = R('68k', 200.66, 228.6); g3 = c('10u', 210.82, 228.6)
part('Amplifier_Operational:OPA1678', 'U202', 'OPA1678IDR', 233.68, 220.98, SO8, unit=2)
rail('+9VA', 200.66, 209.55, f'{g1}.1'); net(None, f'{g1}.2', f'{g2}.1', f'{g3}.1', 'U202.5'); net('VBIAS', 'U202.7', 'U202.6', at=(241.3, 220.98)); net('GND', f'{g2}.2', f'{g3}.2', style='power')
tp = part('Connector:TestPoint', 'TP', 'VBIAS', 259.08, 218.44, 'TestPoint:TestPoint_Pad_D1.5mm'); net('VBIAS', f'{tp}.1', style='label')
for i, (u, x) in enumerate((('U201', 279.4), ('U202', 309.88))):
    part('Amplifier_Operational:OPA1678', u, 'OPA1678IDR', x, 220.98, SO8, unit=3); a = c('1u', x + 12.7, 220.98)
    net('+9VA', f'{u}.8', f'{a}.1'); net('GND', f'{u}.4', f'{a}.2')
# codec
s.block('Codec PCM3060: 24 bit, 48 kHz', 215.9, 30.48, 'MODE to ground = I2C, address 0x46 (ADR low). Supply and VCOM capacitors as data sheet figure 33.\nOne clock set for both directions. The unused right input is held at AC ground.')
u = part('Audio:PCM3060', 'U203', 'PCM3060PWR', 299.72, 86.36, 'Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm')
for pins, n in ((('1',), 'CODEC_SCL'), (('2',), 'CODEC_SDA'), (('4', '11'), 'I2S_LRCLK'), (('5', '10'), 'I2S_BCLK'), (('6', '9'), 'I2S_MCLK'), (('12',), 'I2S_DAC'), (('15',), 'CODEC_RST'), (('25',), 'CODEC_IN'), (('3',), 'I2S_ADC'), (('20',), 'CODEC_OUT')):
    net(n, *[f'{u}.{p}' for p in pins], style='label')
ce = c('1u', 259.08, 134.62); net('CODEC_INR', f'{u}.26', f'{ce}.1', style='label'); net('GND', f'{u}.27', f'{u}.28', f'{ce}.2', style='power')
nc(u, '13', '14', '17', '18', '19')
v = [c('100n', 347.98, 101.6), c('10u', 358.14, 101.6)]; net('VCOM', f'{u}.21', *[f'{x}.1' for x in v], at=(347.98, 97.79)); net('GND', *[f'{x}.2' for x in v])
p1 = [c('100n', 233.68, 68.58), c('10u', 243.84, 68.58)]; p2 = [c('100n', 345.44, 63.5), c('10u', 355.6, 63.5)]
rail('+3.3VA', 243.84, 64.77, *[f'{x}.1' for x in p1]); rail('+5VA', 355.6, 59.69, *[f'{x}.1' for x in p2]); net('GND', *[f'{x}.2' for x in p1]); net('GND', *[f'{x}.2' for x in p2])
net('+3.3VA', f'{u}.7', style='power'); net('+5VA', f'{u}.24', style='power'); net('GND', f'{u}.8', f'{u}.16', f'{u}.22', f'{u}.23')
s.ports(325.12, 142.24, [('I2S_MCLK', 'input'), ('I2S_BCLK', 'input'), ('I2S_LRCLK', 'input'), ('I2S_DAC', 'input'), ('I2S_ADC', 'output'), ('CODEC_SCL', 'input'), ('CODEC_SDA', 'bidirectional'), ('CODEC_RST', 'input'), ('RELAY', 'input')])
s.write(sys.argv[2])
