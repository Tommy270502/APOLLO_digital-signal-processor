#!/usr/bin/env python3
"""Join equal sheet pins on the overview: a stub and a label at each pin that has a partner and is not wired yet.
usage: link_overview.py ROOT.kicad_sch OUT.json   (reads the file, writes only the tool calls)"""
import json,re,sys
from collections import defaultdict
R,out=sys.argv[1:3]; s=open(R).read(); pins=defaultdict(list)
for b in re.split(r'\n\s*\(sheet\s',s)[1:]:
    for n,x,y,a in re.findall(r'\(pin "([^"]+)" \w+\s*\(at (\S+) (\S+) (\d+)\)',b): pins[n].append((float(x),float(y),int(a)))
used={(round(float(x),2),round(float(y),2)) for w in re.findall(r'\(wire\s*\(pts\s*(.*?)\)\s*\n?\s*\(stroke',s,re.S) for x,y in re.findall(r'\(xy (\S+) (\S+)\)',w)}
W=[];L=[]
for n,p in pins.items():
    todo=[q for q in p if (round(q[0],2),round(q[1],2)) not in used]
    if len(p)<2 or not todo: continue
    for x,y,a in todo:
        e=x+(2.54 if a==0 else -2.54); W.append([[x,y],[round(e,2),y]]); L.append(dict(netName=n,position=[round(e,2),y],orientation=0 if a==0 else 180))
t=lambda tool,**a:dict(tool=tool,args=dict(schematicPath=R,**a))
json.dump(([t('batch_add_wires',wires=W,snapToPins=False)] if W else [])+[t('add_schematic_net_label',**l) for l in L],open(out,'w'),indent=1); print('stubs',len(W),'signals',len({l['netName'] for l in L}))
