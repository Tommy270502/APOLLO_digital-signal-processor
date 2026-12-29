"""Take the router's tracks from its copy: class widths, no slivers, straight pieces joined, corners cut to 45 degrees.
usage: import_routes.py COPY.kicad_pcb OUT.json   (writes 15_routes.json, the finished routing of the board)"""
import sys, json, math, pcbnew
from collections import defaultdict
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
W = {'Default': .15, 'Power': .3, 'USB_90R_DIFF': .28, 'Audio': .2}
thin = 0; S = defaultdict(list); V = []; q = lambda p: (round(mm(p.x), 3), round(mm(p.y), 3)); fixed = set()
pads = defaultdict(list)
for f in b.GetFootprints():
    for p in f.Pads(): pads[p.GetNetname()].append(p)
for t in b.GetTracks():
    n = t.GetNetname()
    if t.IsLocked(): continue
    if t.Type() == pcbnew.PCB_VIA_T: V.append(dict(net=n, at=list(q(t.GetPosition())), sizeMm=round(mm(t.GetWidth(pcbnew.F_Cu)), 3), drillMm=round(mm(t.GetDrillValue()), 3)))
    else:
        a, c = q(t.GetStart()), q(t.GetEnd())
        cls = next(x for x in t.GetNetClassName().split(',') if x in W)
        if mm(t.GetWidth()) < W[cls] - .01 and len(sys.argv) < 4: thin += 1; continue      # too narrow for its class: left to the second pass
        if math.dist(a, c) > .0015: S[(n, b.GetLayerName(t.GetLayer()), W[cls])].append([a, c])
if len(sys.argv) < 4:                    # drawn by hand in route_fixed.py, or left to the second pass because a part moved
    gone = {'/Audio/CODEC_INR', '+9V', '/Processor/NRST'}; near = lambda s, x, y: any(math.dist(e, (x, y)) < .6 for e in s)
    V = [x for x in V if x['net'] not in gone and not (x['net'] == '+3V3' and math.dist(x['at'], (149.95, 117.61)) < .05)]
    for k in list(S):
        if k[0] in gone: del S[k]
        elif k[0] == 'VDDA': S[k] = [s for s in S[k] if not near(s, 154.78, 121.4)]
locked = [t for t in b.GetTracks() if t.IsLocked()]
def anchored(n, l, p):
    lay = b.GetLayerID(l); v = pcbnew.VECTOR2I_MM(*p)
    return any(o.IsOnLayer(lay) and o.HitTest(v) for o in pads[n]) or any(x['net'] == n and math.dist(x['at'], p) < .01 for x in V) or any(o.GetNetname() == n and o.IsOnLayer(lay) and o.HitTest(v) for o in locked)
unit = lambda a, c: ((c[0] - a[0]) / math.dist(a, c), (c[1] - a[1]) / math.dist(a, c))
def on_line(p, s):
    a, c = s; L = math.dist(a, c); k = ((p[0] - a[0]) * (c[0] - a[0]) + (p[1] - a[1]) * (c[1] - a[1])) / L ** 2
    return 0 < k < 1 and math.dist(p, (a[0] + k * (c[0] - a[0]), a[1] + k * (c[1] - a[1]))) < .003
T = []; left = []
for (n, l, w), segs in S.items():
    go = True
    while go:
        go = False; at = defaultdict(list)
        for s in segs: at[s[0]].append(s); at[s[1]].append(s)
        for p, on in at.items():
            if anchored(n, l, p): continue
            if any(p not in s and on_line(p, s) for s in segs): continue      # ends on a straight trunk
            if len(on) == 1:                       # loose end
                if math.dist(*on[0]) < .3: segs.remove(on[0]); go = True; break
                continue
            if len(on) == 3:                       # branch: the two pieces that run straight on become one trunk
                far = [s[1] if s[0] == p else s[0] for s in on]; hitp = next(((i, j) for i, j in ((0, 1), (0, 2), (1, 2)) if sum(x * y for x, y in zip(unit(p, far[i]), unit(p, far[j]))) < -.99995), None)
                if hitp: i, j = hitp; segs.remove(on[i]); segs.remove(on[j]); segs.append([far[i], far[j]]); go = True; break
            if len(on) > 2:
                left.append((n, l, p, 'branch')); continue
            o = [s[1] if s[0] == p else s[0] for s in on]; u, v = unit(p, o[0]), unit(p, o[1]); dot = u[0] * v[0] + u[1] * v[1]
            if dot < -.99995 and o[0] != o[1]:     # straight on: one piece
                segs.remove(on[0]); segs.remove(on[1]); segs.append([o[0], o[1]]); go = True; break
            if dot > -.69:                         # corner sharper than 45 degrees: cut it
                c = min(.5, math.dist(p, o[0]) / 2, math.dist(p, o[1]) / 2)
                if c < .03: left.append((n, l, p, 'corner')); continue
                e = [(round(p[0] + k[0] * c, 3), round(p[1] + k[1] * c, 3)) for k in (u, v)]
                segs.remove(on[0]); segs.remove(on[1]); segs += [[o[0], e[0]], [e[0], e[1]], [e[1], o[1]]]; go = True; break
    T += [dict(net=n, layer=l, widthMm=w, points=[list(a), list(c)]) for a, c in segs if a != c]
# branches redrawn so that they start on a pad and no corner is sharper than 45 degrees: (net, layer, points of the pieces to remove, new line)
REDRAW = [('/EXP', 'F.Cu', [(157.431, 120.194), (157.338, 120.1)], [[(156.325, 120.1), (159.423, 120.1), (159.517, 120.194)], [(157.04, 120.06), (157.431, 120.451), (157.431, 121.972)]]),
 ('/VIN_SENSE', 'F.Cu', [(153.768, 122.22)], [[(153.3, 122.22), (153.768, 122.688), (153.768, 123.377)]]),
 ('/ENC_SW', 'F.Cu', [(180.451, 118.847), (183.5, 118.847), (183.51, 118.837)], [[(179.258, 117.654), (181.604, 120.0), (183.5, 120.0)], [(183.5, 120.0), (183.5, 118.3)]]),
 ('/POT3', 'B.Cu', [(157.268, 119.1)], [[(158.261, 119.1), (158.001, 118.84), (157.528, 118.84), (156.953, 119.415)]]),
 ('/Controls/MIDI_5', 'B.Cu', [(172.615, 95.117)], [[(169.121, 91.624), (169.621, 91.624), (172.615, 94.618), (172.615, 102.473)]]),
 ('+9VA', 'F.Cu', [(113.5, 117.42)], [[(112.72, 116.9), (112.72, 115.5)]])]
if len(sys.argv) < 4:
    T = [t for t in T if not (t['layer'] == 'F.Cu' and (t['net'] == '/POT1' and all(p[0] > 149.95 and 118.5 < p[1] < 121.6 for p in t['points']) and max(p[0] for p in t['points']) > 150.9 or t['net'] == 'GND' and (152.7, 119.88) in [tuple(p) for p in t['points']]))]
    T += [dict(net='/POT1', layer='F.Cu', widthMm=.15, points=p) for p in ([[150.02, 121.46], [149.48, 122.0], [149.48, 122.4]],)] + [dict(net='GND', layer='F.Cu', widthMm=.3, points=p) for p in ([[148.52, 122.4], [147.7, 122.4]], [[151.7, 119.88], [152.5, 119.88]])]
    V += [dict(net='GND', at=p, sizeMm=.6, drillMm=.3) for p in ([147.7, 122.4], [152.5, 119.88])]
    for n, l, pts, new in REDRAW:
        w = next(t['widthMm'] for t in T if t['net'] == n); T = [t for t in T if not (t['net'] == n and t['layer'] == l and any(math.dist(p, q_) < .002 for p in t['points'] for q_ in pts))]
        T += [dict(net=n, layer=l, widthMm=w, points=[list(p) for p in g]) for g in new]
    T.append(dict(net='GND', layer='F.Cu', widthMm=.3, points=[[113.68, 115.5], [114.5, 115.5]])); V.append(dict(net='GND', at=[114.5, 115.5], sizeMm=.6, drillMm=.3))
else:
    T = [t for t in T if not (t['net'] == '/Processor/NRST' and math.dist(*t['points']) < .1) and not (t['net'] == 'GND' and any(math.dist(p, (150.4, 119.511)) < 1.1 for p in t['points']))]
    T = [t for t in T if t['net'] != '+9V' and not (t['net'] == 'GND' and 113 < t['points'][0][0] < 115.5)]; V = [v for v in V if v['net'] != '+9V' and not (v['net'] == 'GND' and 113 < v['at'][0] < 115.5)]
print('dropped as too thin', thin, 'tracks', len(T), 'vias', len(V)); [print('LOOK', *x) for x in sorted(set(left))]
json.dump([dict(tool='route_batch', args=dict(tracks=T, vias=V))], open(sys.argv[2], 'w'), indent=0)
