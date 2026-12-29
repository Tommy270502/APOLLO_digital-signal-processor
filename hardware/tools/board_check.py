"""Parts outside the outline, pads of different parts touching. usage: board_check.py BOARD"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; e = b.GetBoardEdgesBoundingBox(); bad = 0; P = []
for f in b.GetFootprints():
    if not e.Contains(f.GetPosition()): bad += 1; print('OUTSIDE', f.GetReference(), mm(f.GetPosition().x), mm(f.GetPosition().y))
    P += [(f.GetReference(), p) for p in f.Pads()]
gap = pcbnew.FromMM(0.15)
for i, (r, p) in enumerate(P):
    bb = p.GetBoundingBox(); bb.Inflate(gap)
    for q, o in P[i + 1:]:
        if q == r or not bb.Intersects(o.GetBoundingBox()): continue
        for l in (pcbnew.F_Cu, pcbnew.B_Cu):
            if p.IsOnLayer(l) and o.IsOnLayer(l) and p.GetEffectiveShape(l).Collide(o.GetEffectiveShape(l), gap): bad += 1; print('PADS TOUCH', r, p.GetNumber(), q, o.GetNumber()); break
# reserved for the exposed border: nothing but ground within RING mm of the edge (rounded corners included)
RING = 2.0; o = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o, False); inner = pcbnew.SHAPE_POLY_SET(o); inner.Inflate(-pcbnew.FromMM(RING), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, 5000)
for r, p in P:
    s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu, 0, 5000, pcbnew.ERROR_INSIDE); s.BooleanSubtract(inner)
    if s.OutlineCount() and p.GetNetname() != 'GND': bad += 1; print('IN THE BORDER', r, p.GetNumber(), p.GetNetname(), round(mm(p.GetPosition().x), 2), round(mm(p.GetPosition().y), 2))
print('board_check BAD', bad)
