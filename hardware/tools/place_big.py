"""Connectors, controls and chips at fixed places. usage: place_big.py HARDWARE_DIR OUT.json
Seen from the component side (it faces the lid): rear edge on top, guitar side left. Panel parts sit on B.Cu."""
import json, sys
B = sys.argv[1] + '/apollo-pedal/apollo-pedal.kicad_pcb'
F = {  # ref: x, y, rotation
 # supply entry: socket, fuse, clamp, power delivery chip; then the switch for the audio supply
 'F101': (187.2, 84.4, 0), 'D102': (193.7, 85.2, 0), 'U303': (187.6, 88.4, 0), 'C317': (184.7, 87.6, 270), 'R310': (191.2, 89.0, 0), 'R311': (191.2, 90.1, 180), 'C318': (181.3, 91.2, 0),
 'Q101': (188.0, 97.0, 180), 'C120': (190.9, 97.9, 180), 'R107': (190.9, 99.0, 180), 'R108': (192.9, 97.5, 0), 'Q102': (195.9, 97.5, 180), 'R109': (195.6, 100.4, 180), 'TP101': (194.5, 91.5, 0), 'TP107': (184.2, 98.7, 0),
 'J201': (103.6, 96.7, 90), 'J202': (123.9, 96.7, 90), 'J404': (144.2, 96.7, 90), 'J405': (167.8, 87.6, 270), 'J302': (178.2, 83.65, 180), 
 'K201': (114.5, 109.2, 90), 'U201': (110.5, 118.8, 0), 'U202': (123.5, 118.8, 0), 'U203': (135.5, 114, 90), 'U301': (164, 114.6, 0), 'Y301': (152.2, 114.8, 180),
 'U103': (141.3, 107.6, 0), 'U104': (134.3, 106.2, 0), 'U401': (168.8, 99.2, 0), 'U302': (178.2, 92.3, 90), 'U101': (190.5, 103.7, 0), 'L101': (184.7, 103.7, 180), 
 'C105': (189.84, 106, 0), 'C104': (190.6, 107.9, 0), 'C107': (180.6, 102.2, 90), 'C108': (180.6, 105.6, 270), 
 'C313': (174.3, 109.3, 0), 'C302': (154.8, 112.85, 90), 'C401': (149, 122.4, 180), 'C210': (113.2, 115.5, 0), 'R307': (162, 124.5, 0), 'R308': (164.4, 129.53, 180), 'R101': (194.2, 109.4, 180), 'D105': (174.3, 121.9, 0), 'R106': (177, 121.9, 0), 'TP103': (180.6, 108.8, 0), 'C314': (153.1, 112.4, 0), 'C315': (149.1, 115.65, 180), 'Q201': (122.2, 106, 180), 'R202': (124.7, 106, 90), 'R201': (124.7, 108, 90), 'D201': (105, 105.4, 0), 'J402': (123, 135, 90), 'J403': (142.6, 135, 90), 'J301': (149.2, 138.7, 90), 'SW301': (159, 131.4, 0), 'SW302': (177, 131.4, 0)}
G = {'RV401': (114, 127), 'RV402': (132, 127), 'RV403': (150, 127), 'RV404': (168, 127), 'SW401': (186, 127)}   # shaft centres
t = lambda tool, **a: dict(tool=tool, args=dict(boardPath=B, **a))
mv = {r: dict(x=x, y=y, rotation=a, layer='F.Cu') for r, (x, y, a) in F.items()}
# flipped part, pins towards the front: the shaft lies 7.5 mm behind the pin row, 2.5 mm beside pin 1
mv.update({r: dict(x=x + SX, y=y + 7.5, rotation=ROT, layer='B.Cu') for (r, (x, y)) in G.items() for SX, ROT in [(2.5, 90)]})
mv['J401'] = dict(x=146.19, y=105.6, rotation=270, layer='B.Cu'); mv['D401'] = dict(x=133.27, y=138.7, rotation=0, layer='B.Cu'); mv['D402'] = dict(x=169.27, y=138.7, rotation=0, layer='B.Cu')
json.dump([dict(tool='open_project', args=dict(filename=B.replace('_pcb', '_pro'))), dict(tool='batch_move_components', args=dict(moves=mv))] +
          [dict(tool='add_mounting_hole', args=dict(position=dict(x=x, y=y, unit='mm'), diameter=3.2, padDiameter=3.2)) for x, y in ((104, 138), (196, 138), (104, 110), (196, 113.5))] + [dict(tool='save_project', args={})], open(sys.argv[2], 'w'), indent=1)
