# draw.sh SHEET...: each sheet on its own copy, in parallel
P=$(cd "$(dirname "$0")/.." && pwd); S=${APOLLO_WORK:-/tmp/apollo-work}; K=${KICAD_CALLS:?set it to the script that runs the call lists on a KiCad MCP server}
[ -d $S/base ] || cp -r $P $S/base
for n in "$@"; do ( rm -rf $S/w/$n $S/w/$n.json $S/w/$n.log; cp -r $S/base $S/w/$n; sed -i "s#$S/base#$S/w/$n#g" $S/w/$n/apollo-pedal/sym-lib-table; cd $P/tools
 python3 draw_${n}_sheet.py $S/w/$n/apollo-pedal/$n.kicad_sch $S/w/$n.json > $S/w/$n.log 2>&1 || { echo "SCRIPT FAILED $n"; exit; }
 timeout 100 python3 $K run $S/w/$n.json >> $S/w/$n.log 2>&1; echo "exit $?" >> $S/w/$n.log ) & done; wait
