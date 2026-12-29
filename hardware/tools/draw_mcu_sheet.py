import sys; from sheetlib import *
s = Sheet(sys.argv[1], 300); R, c, part, net, rail, nc = s.R, s.c, s.part, s.net, s.rail, s.nc
s.block('STM32H743: 480 MHz, 1 MB RAM', 124.46, 30.48, 'SAI1 on PE2 to PE6 talks to the codec. 33 ohm at the source of each clock keeps the edges calm.')
u = part('MCU_ST_STM32H7:STM32H743VITx', 'U301', 'STM32H743VIT6', 190.5, 137.16, 'Package_QFP:LQFP-100_14x14mm_P0.5mm')
use = {'PE4': 'SAI_FS', 'PE5': 'SAI_SCK', 'PE2': 'SAI_MCLK', 'PE6': 'SAI_SDA', 'PE3': 'I2S_ADC', 'PB8': 'CODEC_SCL', 'PB9': 'CODEC_SDA', 'PE1': 'CODEC_RST', 'PC0': 'POT1', 'PC1': 'POT2', 'PA0': 'POT3', 'PA1': 'POT4',
       'PA2': 'EXP', 'PA3': 'VIN_SENSE', 'PB10': 'OLED_SCL', 'PB11': 'OLED_SDA', 'PD12': 'ENC_A', 'PD13': 'ENC_B', 'PD11': 'ENC_SW', 'PD14': 'FS1', 'PD15': 'FS2', 'PC6': 'LED1', 'PC7': 'LED2', 'PD10': 'RELAY', 'PC10': 'AUDIO_EN', 'PD6': 'MIDI_RX',
       'PA11': 'USB_D_N', 'PA12': 'USB_D_P', 'PA13': 'SWDIO', 'PA14': 'SWCLK', 'PB3': 'SWO', 'PH0': 'XIN', 'PH1': 'XOUT', 'NRST': 'NRST', 'BOOT0': 'BOOT0'}
num = {'PE4': 3, 'PE5': 4, 'PE2': 1, 'PE6': 5, 'PE3': 2, 'PB8': 95, 'PB9': 96, 'PE1': 98, 'PC0': 15, 'PC1': 16, 'PA0': 22, 'PA1': 23, 'PA2': 24, 'PA3': 25, 'PB10': 46, 'PB11': 47, 'PD12': 59, 'PD13': 60, 'PD11': 58, 'PD14': 61, 'PD15': 62,
       'PC6': 63, 'PC7': 64, 'PD10': 57, 'PC10': 78, 'PD6': 87, 'PA11': 70, 'PA12': 71, 'PA13': 72, 'PA14': 76, 'PB3': 89, 'PH0': 12, 'PH1': 13, 'NRST': 14, 'BOOT0': 94}
for p, n in use.items(): net(n, f'{u}.{num[p]}', style='label')
supply = {6, 11, 27, 50, 75, 100, 21, 20, 10, 19, 26, 49, 74, 99, 48, 73}
nc(u, *[str(i) for i in range(1, 101) if i not in supply and i not in num.values()])
net('+3V3', *[f'{u}.{i}' for i in (6, 11, 27, 50, 75, 100)], style='power'); net('GND', *[f'{u}.{i}' for i in (10, 19, 26, 49, 74, 99)], style='power')
net('VDDA', f'{u}.21', f'{u}.20', style='power'); net('VCAP1', f'{u}.48', style='label'); net('VCAP2', f'{u}.73', style='label')
# series resistors
s.block('Codec clock and data', 15.24, 30.48, 'Resistors next to the processor.')
for i, (a, b) in enumerate((('SAI_MCLK', 'I2S_MCLK'), ('SAI_SCK', 'I2S_BCLK'), ('SAI_FS', 'I2S_LRCLK'), ('SAI_SDA', 'I2S_DAC'))):
    r = R('33', 48.26, 50.8 + i * 10.16, 90); net(a, f'{r}.1', style='label'); net(b, f'{r}.2', style='label')
s.block('Codec control bus', 78.74, 30.48)
for i, n in enumerate(('CODEC_SCL', 'CODEC_SDA')):
    r = R('4.7k', 86.36 + 15.24 * i, 53.34); rail('+3V3', 86.36 + 15.24 * i, 49.53, f'{r}.1'); net(n, f'{r}.2', style='label')
# supply caps
s.block('Processor supply', 266.7, 30.48, '100 nF at each VDD pin, 2.2 uF at each VCAP pin (DS12110 table 15).\nVDDA behind 10 ohm and 2.2 uF (7 kHz): it also feeds the knobs, so readings do not depend on the supply.')
cs = [c('10u', 274.32, 58.42)] + [c('100n', 284.48 + 10.16 * i, 58.42) for i in range(6)]
rail('+3V3', 274.32, 54.61, *[f'{x}.1' for x in cs]); net('GND', *[f'{x}.2' for x in cs])
fb = R('10 0603', 281.94, 86.36, 90); a = [c('1u', 294.64, 93.98), c('100n', 304.8, 93.98), c('1u', 314.96, 93.98), c('100n', 325.12, 93.98)]
rail('+3V3', 273.05, 86.36, f'{fb}.1'); s.XC += [('batch_add_wires', dict(wires=[[[273.05, 86.36], [278.13, 86.36]]]))]; rail('VDDA', 325.12, 86.36, f'{fb}.2', *[f'{x}.1' for x in a], flag=[314.96, 86.36]); net('GND', *[f'{x}.2' for x in a])
for i, n in enumerate(('VCAP1', 'VCAP2')):
    x = c('2.2u', 353.06 + 15.24 * i, 93.98); net(n, f'{x}.1', style='label'); net('GND', f'{x}.2', style='power')
# clock
s.block('Clock', 266.7, 114.3, 'Load 12 pF: 2 x (12 - 4) = 16 pF, 15 pF fitted.')
y = part('Device:Crystal_GND24', 'Y', '25 MHz', 292.1, 137.16, 'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm'); x1 = c('15p', 276.86, 144.78); x2 = c('15p', 307.34, 144.78)
net('XIN', f'{y}.1', f'{x1}.1', at=(276.86, 140.97, 180)); net('XOUT', f'{y}.3', f'{x2}.1', at=(307.34, 140.97)); net('GND', f'{y}.2', f'{y}.4', f'{x1}.2', f'{x2}.2')
# reset boot swd
s.block('Reset, boot and debug', 266.7, 165.1, 'Hold BOOT, tap RESET: the pedal appears on USB as a DFU device and takes new firmware, no programmer needed.')
BT = 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A'
r = R('10k', 274.32, 185.42); cn = c('100n', 274.32, 200.66); sw = part('Switch:SW_Push', 'SW', 'TS-1187A', 289.56, 193.04, BT); rail('+3V3', 274.32, 181.61, f'{r}.1'); net('NRST', f'{r}.2', f'{cn}.1', f'{sw}.1', at=(274.32, 196.85, 180)); net('GND', f'{cn}.2', f'{sw}.2', style='power')
sb = part('Switch:SW_Push', 'SW', 'TS-1187A', 320.04, 193.04, BT); rb = R('10k', 332.74, 200.66); net('+3V3', f'{sb}.1', style='power'); net('BOOT0', f'{sb}.2', f'{rb}.1', at=(332.74, 196.85)); net('GND', f'{rb}.2')
h = part('Connector_Generic:Conn_01x06', 'J', 'SWD', 370.84, 193.04, 'Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical', hand=True)
net('+3V3', f'{h}.1', style='power'); net('GND', f'{h}.3', style='power')
for p, n in ((2, 'SWCLK'), (4, 'SWDIO'), (5, 'NRST'), (6, 'SWO')): net(n, f'{h}.{p}', style='label')
# usb
s.block('USB-C: power, firmware, settings', 15.24, 111.76, 'The only supply. VBUS starts at 5 V and rises to 9 V when the charger agrees.\nU302 pin 5 sits on 3.3 V, not on VBUS: it would clamp 9 V.')
j = part('Connector:USB_C_Receptacle_USB2.0_16P', 'J', 'TYPE-C-31-M-12', 30.48, 147.32, 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12'); s.n['U'] = 301
e = part('Power_Protection:USBLC6-2SC6', 'U', 'USBLC6-2SC6', 93.98, 149.86, 'Package_TO_SOT_SMD:SOT-23-6')
net('USB_D_P', f'{j}.A6', f'{j}.B6', f'{e}.1', f'{e}.6', style='label'); net('USB_D_N', f'{j}.A7', f'{j}.B7', f'{e}.3', f'{e}.4', style='label')
net('CC1', f'{j}.CC1', style='label'); net('CC2', f'{j}.CC2', style='label'); cu = c('1u', 81.28, 129.54); ce = c('100n', 111.76, 149.86)
rail('VBUS', 81.28, 125.73, f'{j}.A4', f'{j}.A9', f'{j}.B4', f'{j}.B9', f'{cu}.1', flag=[93.98, 125.73]); s.XC += [('batch_add_wires', dict(wires=[[[81.28, 125.73], [93.98, 125.73]]]))]; net('+3V3', f'{e}.5', style='power'); net('+3V3', f'{ce}.1', style='power')
net('GND', f'{j}.A1', f'{j}.A12', f'{j}.B1', f'{j}.B12', f'{j}.SH', f'{e}.2', f'{cu}.2', f'{ce}.2'); nc(j, 'A8', 'B8')
s.block('USB Power Delivery: asks for 9 V', 15.24, 215.9, 'HUSB238 table 6: 6.04k = 9 V (5.1k + 1k fitted), table 7: ISET to ground = 1.25 A. No 9 V on offer: it stays at 5 V.\nIt brings the 5.1k pull-downs for CC, also without power. D+ and D- belong to the processor. GATE is on at 5 V already, so it is not used.')
g = part('Interface_USB:HUSB238_xxxDD', 'U', 'HUSB238_002DD', 48.26, 243.84, 'Package_DFN_QFN:WDFN-10-1EP_3x3mm_P0.5mm_EP1.8x2.5mm')
r1 = R('5.1k', 88.9, 241.3); r2 = R('1k', 88.9, 254.0)
net('VBUS', f'{g}.1', style='power'); net('CC1', f'{g}.4', style='label'); net('CC2', f'{g}.5', style='label'); net('OLED_SDA', f'{g}.6', style='label'); net('OLED_SCL', f'{g}.7', style='label')
net('VSET', f'{g}.8', style='label'); net('VSET', f'{r1}.1', style='label'); net(None, f'{r1}.2', f'{r2}.1'); net('GND', f'{r2}.2'); net('GND', f'{g}.9', style='power'); net('GND', f'{g}.11', style='power'); nc(g, '2', '3', '10')
I, O, Z = 'input', 'output', 'bidirectional'
s.ports(132.08, 215.9, [('I2S_MCLK', O), ('I2S_BCLK', O), ('I2S_LRCLK', O), ('I2S_DAC', O), ('I2S_ADC', I), ('CODEC_SCL', O), ('CODEC_SDA', Z), ('CODEC_RST', O), ('RELAY', O), ('AUDIO_EN', O), ('VIN_SENSE', I), ('POT1', I), ('POT2', I), ('POT3', I), ('POT4', I), ('EXP', I), ('OLED_SCL', O), ('OLED_SDA', Z), ('ENC_A', I), ('ENC_B', I), ('ENC_SW', I), ('FS1', I), ('FS2', I), ('LED1', O), ('LED2', O), ('MIDI_RX', I)])
s.write(sys.argv[2])
