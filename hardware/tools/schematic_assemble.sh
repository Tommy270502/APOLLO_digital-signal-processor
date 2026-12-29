P=$(cd "$(dirname "$0")/.." && pwd); S=${APOLLO_WORK:-/tmp/apollo-work}; M=$P/apollo-pedal; K=${KICAD_CALLS:?set it to the script that runs the call lists on a KiCad MCP server}; C=${KICAD_CLI:-kicad-cli}
for n in "$@"; do grep -q '^exit 0' $S/w/$n.log && cp $S/w/$n/apollo-pedal/$n.kicad_sch $M/ || echo "SHEET $n FAILED"; done
echo "[{\"tool\":\"sync_sheet_pins\",\"args\":{\"schematicPath\":\"$M/apollo-pedal.kicad_sch\"}}]" > $S/pins.json; timeout 60 python3 $K run $S/pins.json --short | cut -c1-250
python3 $P/tools/link_overview.py $M/apollo-pedal.kicad_sch $S/link.json && timeout 60 python3 $K run $S/link.json --short | grep -E 'FAIL|rror' | head
bash $P/tools/schematic_check.sh
