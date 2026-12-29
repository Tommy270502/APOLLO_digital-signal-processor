"""Vias whose hole or ring reaches into a surface-mount pad (solder drains into them). usage: via_in_pad.py BOARD"""
import sys, pcbnew, collections
b = pcbnew.LoadBoard(sys.argv[1]); n = 0; big = 0; c = collections.Counter(); R = []
P = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T: continue
    for r, p in P:
        l = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        if p.GetEffectiveShape(l).Collide(t.GetPosition(), int(t.GetDrillValue() / 2)):
            n += 1; c[t.GetNetname()] += 1; R.append(f'{r}.{p.GetNumber()}'); break
print('vias in pads', n, dict(c)); print(' '.join(R))
