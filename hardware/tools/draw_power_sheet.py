import sys; from sheetlib import *
s = Sheet(sys.argv[1], 100); R, c, part, net, rail = s.R, s.c, s.part, s.net, s.rail
SOT5 = 'Package_TO_SOT_SMD:SOT-23-5'
def at(**k): s.n.update({p: v - 1 for p, v in k.items()})      # next number for a kind of part: numbers of removed parts stay free
# input
s.block('Supply from USB-C', 15.24, 30.48, '5 V after plugging in, 9 V when the charger has agreed (U303).\nF101 and D102 stop a wrong supply. Little capacitance here:\nUSB allows 10 uF on VBUS at plug-in.')
f = part('Device:Polyfuse', 'F', '0.5A 24V PTC', 48.26, 58.42, 'Fuse:Fuse_1206_3216Metric', 90)
at(D=102); z = part('Device:D_Zener', 'D', 'SMBJ12A', 78.74, 68.58, 'Diode_SMD:D_SMB', 270)
net('VBUS', f'{f}.1', style='power'); net('GND', f'{z}.2'); rail('VIN', 78.74, 58.42, f'{f}.2', f'{z}.1', flag=[78.74, 64.77])
# sense
s.block('Supply measurement', 124.46, 30.48, '27k / (100k + 27k): 5 V reads 1.06 V, 9 V reads 1.91 V.\nThe firmware switches the audio part on only when this shows 9 V.')
a = R('100k', 134.62, 58.42); b = R('27k', 134.62, 73.66); at(C=103); cs = c('100n', 147.32, 73.66)
rail('VIN', 134.62, 54.61, f'{a}.1'); net('VIN_SENSE', f'{a}.2', f'{b}.1', f'{cs}.1'); net('GND', f'{b}.2', f'{cs}.2')
# buck
s.block('3.3 V for processor, display and relay', 187.96, 30.48, '0.596 V x (1 + 100k / 22k) = 3.31 V. TPS54308 table 7-2: 10 uH, 44 uF. Works from 4.5 V, so from any USB supply.\nFixed 350 kHz at every load: no whistle in the audio band. EN open = on (section 6.3.5).')
u = part('Regulator_Switching:TPS54308', 'U', 'TPS54308DDCR', 233.68, 66.04, 'Package_TO_SOT_SMD:SOT-23-6')
i1 = c('10u 50V', 195.58, 71.12); i2 = c('1u', 205.74, 71.12)
cb = c('100n', 256.54, 58.42, 90); l = part('Device:L', 'L', '10u 2.3A', 269.24, 63.5, 'Inductor_SMD:L_Changjiang_FNR5040S', 90)
r1 = R('100k', 284.48, 71.12); r2 = R('22k', 284.48, 83.82); o1 = c('22u', 299.72, 71.12); o2 = c('22u', 309.88, 71.12)
rail('VIN', 195.58, 60.96, f'{u}.3', f'{i1}.1', f'{i2}.1'); net('SW', f'{u}.2', f'{l}.1', f'{cb}.2'); net(None, f'{u}.6', f'{cb}.1')
rail('+3V3', 309.88, 63.5, f'{l}.2', f'{r1}.1', f'{o1}.1', f'{o2}.1', flag=[299.72, 63.5]); net('FB', f'{u}.4', f'{r1}.2', f'{r2}.1')
net('GND', f'{u}.1', f'{i1}.2', f'{i2}.2', f'{r2}.2', f'{o1}.2', f'{o2}.2'); s.nc(u, '5')
# audio switch
s.block('Switch for the audio supply', 15.24, 111.76, 'Closed by the processor once 9 V is there, so the audio part never runs from 5 V.\n100k and 100 nF close Q101 in about 1 ms: the capacitors behind it load the charger gently.')
at(R=107); pq = part('Transistor_FET:AO3401A', 'Q', 'AO3401A', 48.26, 142.24, 'Package_TO_SOT_SMD:SOT-23', 180)
g1 = R('100k', 66.04, 137.16); g2 = R('10k', 66.04, 149.86); at(C=120); gc = c('100n', 78.74, 137.16)
nq = part('Transistor_FET:AO3400A', 'Q', 'AO3400A', 63.5, 162.56, 'Package_TO_SOT_SMD:SOT-23'); g3 = R('100k', 48.26, 171.45)
rail('VIN', 78.74, 133.35, f'{pq}.S', f'{g1}.1', f'{gc}.1'); net('AUDIO_GATE', f'{pq}.G', f'{g1}.2', f'{gc}.2', f'{g2}.1', at=(55.88, 142.24)); net('+9V', f'{pq}.D', style='power')
net(None, f'{g2}.2', f'{nq}.D'); net('AUDIO_EN', f'{nq}.G', f'{g3}.1'); net('GND', f'{nq}.S', f'{g3}.2')
# analog
s.block('Quiet supplies for the audio part', 154.94, 111.76, '10 ohm and 32 uF (about 15 uF left at 8 V) filter above 1 kHz, 50 dB at the 350 kHz of the converter. PCM3060, "Power Supply Pins": its 3.3 V is made from its own 5 V,\nso neither can be there alone. U103 lifts the noise pin with 10 nF (LP2985 section on BYPASS).')
at(R=105, C=112, U=103)
rf = R('10 0603', 165.1, 139.7, 90); e = c('22u', 177.8, 149.86); q = c('10u 25V', 187.96, 149.86)
u3 = part('Regulator_Linear:LP2985-5.0', 'U', 'LP2985-50DBVR', 213.36, 142.24, SOT5); bp = c('10n', 231.14, 154.94); v1 = c('10u', 243.84, 149.86); v2 = c('100n', 254, 149.86)
u4 = part('Regulator_Linear:LP5907MFX-3.3', 'U', 'LP5907MFX-3.3', 281.94, 142.24, SOT5); w0 = c('1u', 264.16, 149.86); w1 = c('10u', 304.8, 149.86); w2 = c('100n', 314.96, 149.86)
rail('+9V', 156.21, 139.7, f'{rf}.1'); s.XC += [('batch_add_wires', dict(wires=[[[156.21, 139.7], [161.29, 139.7]]]))]
rail('+9VA', 187.96, 139.7, f'{rf}.2', f'{e}.1', f'{q}.1', f'{u3}.1', f'{u3}.3', flag=[177.8, 139.7])
s.open(u4, '4'); net(None, f'{u3}.4', f'{bp}.1'); rail('+5VA', 254, 139.7, f'{u3}.5', f'{v1}.1', f'{v2}.1', f'{w0}.1', f'{u4}.1', f'{u4}.3')
rail('+3.3VA', 314.96, 139.7, f'{u4}.5', f'{w1}.1', f'{w2}.1')
net('GND', f'{u3}.2', f'{u4}.2', f'{e}.2', f'{q}.2', f'{bp}.2', f'{v1}.2', f'{v2}.2', f'{w0}.2', f'{w1}.2', f'{w2}.2')
# test points
s.block('Power light and test points', 15.24, 190.5)
at(R=106, D=105); rl = R('1k', 25.4, 210.82); led = part('Device:LED', 'D', 'red', 25.4, 226.06, 'LED_SMD:LED_0603_1608Metric', 90)
rail('+3V3', 25.4, 207.01, f'{rl}.1'); net(None, f'{rl}.2', f'{led}.2'); net('GND', f'{led}.1')
for i, (r, n) in enumerate((('TP101', 'VIN'), ('TP102', '+9VA'), ('TP103', '+3V3'), ('TP104', '+5VA'), ('TP106', '+3.3VA'), ('TP107', 'GND'))):
    x = 50.8 + i * 17.78; part('Connector:TestPoint', r, n, x, 215.9, 'TestPoint:TestPoint_Pad_D1.5mm'); rail(n, x, 215.9, f'{r}.1', rot=0 if n == 'GND' else 180)
s.PS += [dict(symbol='power:PWR_FLAG', position=[175.26, 215.9], includePins=False), dict(symbol='power:GND', position=[175.26, 215.9], includePins=False)]
s.PS += [dict(symbol='power:PWR_FLAG', position=[190.5, 215.9], rotation=180, includePins=False), dict(symbol='power:+9V', position=[190.5, 215.9], includePins=False)]
s.ports(203.2, 190.5, [('VIN_SENSE', 'output'), ('AUDIO_EN', 'input')])
s.write(sys.argv[2])
