P=$(cd "$(dirname "$0")/.." && pwd); S=${APOLLO_WORK:-/tmp/apollo-work}; M=$P/apollo-pedal; C=${KICAD_CLI:-kicad-cli}; mkdir -p $S/v
$C sch export netlist -o $S/v/n.net $M/apollo-pedal.kicad_sch >/dev/null 2>&1 & $C sch erc --format json -o $S/v/erc.json $M/apollo-pedal.kicad_sch >/dev/null 2>&1 & $C sch export pdf -o $S/v/s.pdf $M/apollo-pedal.kicad_sch >/dev/null 2>&1 & wait
python3 $P/tools/check_nets.py $S/v/n.net $S/w/{power,audio,mcu,controls}.json.nets
python3 -I - $S/v/erc.json <<'X'
import json,sys,collections
e=json.load(open(sys.argv[1]));c=collections.Counter()
for s in e['sheets']:
  for v in s['violations']:
    c[v['severity'],v['type']]+=1
    if c[v['severity'],v['type']]<=6: print(s['path'],v['severity'],v['type'],[(i['description'][:70],i['pos']) for i in v['items']][:2])
print(c)
X
for i in 1 2 3 4 5; do pdftoppm -r 95 -png -f $i -l $i $S/v/s.pdf $S/v/p 2>/dev/null & done; wait
