"""Board: 100 x 62 mm, 4 layers. usage: board_setup.py HARDWARE_DIR OUT.json NETLIST"""
import json, re, sys
M = sys.argv[1] + '/apollo-pedal/apollo-pedal'; B = M + '.kicad_pcb'
t = lambda tool, **a: dict(tool=tool, args=dict(boardPath=B, **a))
power = ['VIN', '+9V', '+9VA', '+5VA', '+3V3', '+3.3VA', 'VDDA', 'VBUS', 'GND', '/Power/SW', '/Audio/COIL']
names = set(re.findall(r'\(net\s+\(code "?\d+"?\)\s+\(name "([^"]*)"', open(sys.argv[3]).read()))
audio = sorted(n for n in names if n.startswith(('/Audio/', 'Net-(U201', 'Net-(U202', 'Net-(C20', 'Net-(R20', 'Net-(R21')) and n != '/Audio/COIL' and n not in ('Net-(R201-Pad2)', 'Net-(Q201-G)'))
json.dump([dict(tool='sync_schematic_to_board', args=dict(schematicPath=M + '.kicad_sch', boardPath=B)),
 t('setup_board', size=[100, 62], cornerRadius=3, origin=[100, 80], layers=4, fab='jlcpcb_4layer', groundPour=False),
 t('apply_stackup', recipe='JLC04161H-7628', finish='HAL lead-free', maskColor='Black', overwrite=True),
 t('setup_board', layers=4, fab='jlcpcb_4layer', groundPour=False, classes=[
   dict(name='Default', trackWidth=0.15, clearance=0.15, viaDiameter=0.5, viaDrill=0.25),
   dict(name='Power', nets=power, trackWidth=0.3, clearance=0.15, viaDiameter=0.6, viaDrill=0.3),
   dict(name='Audio', nets=audio, trackWidth=0.2, clearance=0.2, viaDiameter=0.5, viaDrill=0.25)])], open(sys.argv[2], 'w'), indent=1)
