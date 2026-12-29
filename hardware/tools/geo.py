"""Pad extents of the big parts. usage: geo.py BOARD [REF...]"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    if len(sys.argv) > 2 and f.GetReference() not in sys.argv[2:]: continue
    p = [(q.GetNumber(), round(mm(q.GetPosition().x), 2), round(mm(q.GetPosition().y), 2)) for q in f.Pads()]; print(f.GetReference(), f.GetLayerName(), f.GetOrientationDegrees(), p[:8])
