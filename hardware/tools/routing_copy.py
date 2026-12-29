"""Prepare a THROWAWAY copy for the router: strips that keep tracks and vias out of the exposed border.
usage: routing_copy.py COPY.kicad_pcb   (never the project's own board; the tracks come back with import_ses)"""
import sys, pcbnew
assert '/hardware/' not in sys.argv[1], 'copy only'
b = pcbnew.LoadBoard(sys.argv[1]); w = 2.05; mm = pcbnew.FromMM
for a, c, d, e in ((100, 80, 200, 80 + w), (100, 142 - w, 200, 142), (100, 80 + w, 100 + w, 142 - w), (200 - w, 80 + w, 200, 142 - w)):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False)
    z.SetLayerSet(pcbnew.LSET.AllCuMask(4)); o = z.Outline(); o.NewOutline()
    for x, y in ((a, c), (d, c), (d, e), (a, e)): o.Append(mm(x), mm(y))
    b.Add(z)
if len(sys.argv) > 2:          # second pass: everything already there stays
    for t in b.GetTracks(): t.SetLocked(True)
b.Save(sys.argv[1])
# ground only on the inner plane while routing: every ground pad then gets its own via
b = pcbnew.LoadBoard(sys.argv[1])
for z in [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == 'GND' and not z.IsOnLayer(pcbnew.In1_Cu)]: b.Delete(z)
b.Save(sys.argv[1])
# no via over a surface-mount pad: solder would drain into it
b = pcbnew.LoadBoard(sys.argv[1])
for f in list(b.GetFootprints()):
    for p in f.Pads():
        if p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD: continue
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False)
        z.SetLayerSet(pcbnew.LSET.AllCuMask(4)); o = z.Outline(); o.NewOutline(); q = p.GetBoundingBox(); q.Inflate(mm(0.02))
        for x, y in ((q.GetLeft(), q.GetTop()), (q.GetRight(), q.GetTop()), (q.GetRight(), q.GetBottom()), (q.GetLeft(), q.GetBottom())): o.Append(x, y)
        b.Add(z)
b.Save(sys.argv[1])
