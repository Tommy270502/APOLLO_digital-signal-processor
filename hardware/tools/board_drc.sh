# board_drc.sh BOARD OUT.json: KiCad design rule check with a short summary
${KICAD_CLI:-kicad-cli} pcb drc --format json --refill-zones --schematic-parity -o $2 $1 >/dev/null 2>&1; python3 - $2 <<'X'
import json,sys,collections as c
d=json.load(open(sys.argv[1]));print(c.Counter((v['severity'][:4],v['type']) for v in d['violations']),'OPEN',len(d['unconnected_items']),'PARITY',c.Counter(v['type'] for v in d['schematic_parity']))
seen=c.Counter()
for v in d['violations']+d['unconnected_items']+d['schematic_parity']:
  seen[v['type']]+=1
  if seen[v['type']]<=(12 if v.get('severity')=='error' else 4): print(v['type'][:18],v['description'][-60:],' + '.join(i['description'][:50]+' %.2f,%.2f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
X
