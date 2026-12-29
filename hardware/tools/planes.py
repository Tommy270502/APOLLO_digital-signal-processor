"""Ground plane, supply areas, outer ground pours. Replaces every zone. usage: planes.py HARDWARE_DIR OUT.json"""
import json, sys
B = sys.argv[1] + '/apollo-pedal/apollo-pedal.kicad_pcb'
box = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
z = lambda layer, net, pts, pr, con='thermal', clr=0.2: dict(tool='add_zone', args=dict(boardPath=B, layer=layer, net=net, points=[dict(x=x, y=y) for x, y in pts], unit='mm', clearance=clr, minWidth=0.2, padConnection=con, priority=pr))
full = box(100.3, 80.3, 199.7, 141.7)
json.dump([dict(tool='remove_zone', args=dict(boardPath=B, all=True)),
 z('In1.Cu', 'GND', full, 0),
 # In2: supplies. The USB supply enters at the right, the switched 9 V runs left behind the jacks, 3.3 V beside it and under processor and controls, ground under the audio part
 z('In2.Cu', 'GND', [(100.3, 80.3), (199.7, 80.3), (199.7, 95.3), (144.9, 95.3), (144.9, 103.8), (144.1, 103.8), (144.1, 130.8), (125.8, 130.8), (125.8, 141.7), (100.3, 141.7)], 0),
 z('In2.Cu', 'VIN', [(189.3, 83.2), (197.7, 83.2), (197.7, 109.3), (187.3, 109.3), (187.3, 94.9), (189.3, 94.9)], 4),
 z('In2.Cu', '+9V', [(138, 95.5), (186.9, 95.5), (186.9, 100.3), (144.7, 100.3), (144.7, 113.8), (141.3, 113.8), (141.3, 100.3), (138, 100.3)], 3),
 z('In2.Cu', '+3V3', [(103, 100.9), (186.7, 100.9), (186.7, 109.9), (194, 109.9), (194, 117), (197.7, 117), (197.7, 140.8), (126, 140.8), (126, 131), (144.3, 131), (144.3, 103.4), (103, 103.4)], 1),
 # converter: short, wide copper on the parts' side
 z('F.Cu', '/Power/SW', [(185.9, 101.7), (187.3, 101.7), (188.4, 103.4), (190.05, 103.42), (190.05, 103.98), (188.4, 104.0), (187.3, 105.7), (185.9, 105.7)], 5, 'solid'),
 z('F.Cu', 'VIN', [(188.7, 104.36), (190.0, 104.36), (190.0, 106.35), (189.75, 106.6), (189.75, 108.9), (187.5, 108.9), (187.5, 106.2), (188.7, 105.6)], 5, 'solid'),
 z('F.Cu', 'VIN', [(187.95, 83.5), (192.9, 83.5), (192.9, 87.8), (190.3, 87.8), (190.3, 85.5), (187.95, 85.5)], 5, 'solid'),
 z('F.Cu', '+3V3', [(179.9, 102.6), (183.6, 101.6), (183.6, 105.8), (182.1, 105.8), (179.9, 105.2)], 5, 'solid'),
 z('F.Cu', '+9V', [(184.9, 95.7), (187.6, 95.9), (187.6, 97.5), (184.9, 97.5)], 5, 'solid'),
 # ground pads that the pour reaches from one side only: solid instead of thermal spokes
 *[z('F.Cu', 'GND', box(x - a, y - b, x + a, y + b), 2, 'solid', .15) for x, y, a, b in ((140.16, 107.6, 1.0, .5), (156.32, 117.6, 1.2, .3), (152.7, 117.98, .6, .6), (147.5, 134.5, 1.35, 1.35), (174.95, 87.9, .5, 1.0))],
 z('F.Cu', 'GND', full, 0), z('B.Cu', 'GND', full, 0)], open(sys.argv[2], 'w'), indent=1)
