# fixed tracks + routed tracks onto the project board, fill, check. this is the whole routing; extra call lists as arguments
P=$(cd "$(dirname "$0")/.." && pwd); S=${APOLLO_WORK:-/tmp/apollo-work}; B=$P/apollo-pedal/apollo-pedal.kicad_pcb; cd $P/tools
python3 - $B "$@" <<'X' > $S/run.json
import json,sys
B=sys.argv[1]; J=lambda f:json.load(open(f)); c=[x for x in J('11_place_big.json') if x['tool']!='add_mounting_hole']
r=J('15_routes.json'); r[0]['args']['boardPath']=B; L=c+J('13_planes.json')+J('14_route_fixed.json')+r
for f in ['16_routes.json','23_routes_usb_pd.json','17_border.json','19_stitching.json']+sys.argv[2:]:
  x=J(f)
  for q in x:
    if q['tool']=='route_batch': q['args']['boardPath']=B
  L+=x
json.dump(L+[c[0],dict(tool='refill_zones',args={}),dict(tool='save_project',args={})],sys.stdout)
X
timeout 80 python3 ${KICAD_CALLS:?set it to the script that runs the call lists on a KiCad MCP server} run $S/run.json > $S/v/pl.txt 2>&1; grep -iE 'FAILED|error' -A3 $S/v/pl.txt | cut -c1-300 | head
${KICAD_CLI:-kicad-cli} pcb drc --format json --refill-zones --schematic-parity -o $S/v/d.json $B >/dev/null 2>&1
python3 - $S/v/d.json <<'X'
import json,sys,collections as c
d=json.load(open(sys.argv[1]));print(c.Counter((v['severity'][:4],v['type']) for v in d['violations']),'OPEN',len(d['unconnected_items']),'PARITY',len(d['schematic_parity']))
for v in d['violations']+d['unconnected_items']+d['schematic_parity'][:5]:
  if v['severity']=='error' or v['type'] in('via_dangling','track_dangling'): print(v['type'][:14],v['description'].split('actual')[-1][:40],' + '.join(i['description'][:58]+' %.2f,%.2f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
X
