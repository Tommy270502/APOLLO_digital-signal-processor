"""Exposed-copper border: solid ground band on both faces, one row of open vias, and the mask opening over it.
usage: border.py HARDWARE_DIR SVG OUT.json MASK.json"""
import json, math, sys
B = sys.argv[1] + '/apollo-pedal/apollo-pedal.kicad_pcb'; X0, Y0, X1, Y1, R = 100, 80, 200, 142, 3
def path(d, n=16):          # closed rounded rectangle, d mm inside the outline, clockwise from the top middle
    r = R - d; p = [((X0 + X1) / 2, Y0 + d)]
    for cx, cy, a0 in ((X1 - R, Y0 + R, -90), (X1 - R, Y1 - R, 0), (X0 + R, Y1 - R, 90), (X0 + R, Y0 + R, 180)):
        p += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return p
def half(right, d0, d1):    # one half of the band; the halves overlap by 0.4 mm in the middle of the long sides
    m = (X0 + X1) / 2; o = []
    for d in (d0, d1):
        q = [p for p in path(d) if (p[0] > m if right else p[0] < m)]; e = m - .2 if right else m + .2
        q = [(e, Y0 + d)] + q + [(e, Y1 - d)] if right else [(e, Y1 - d)] + q + [(e, Y0 + d)]
        o += q if d == d0 else q[::-1]
    return [dict(x=round(x, 3), y=round(y, 3)) for x, y in o]
z = lambda l, right, pr: dict(tool='add_zone', args=dict(boardPath=B, layer=l, net='GND', points=half(right, .25, 1.8), unit='mm', clearance=.2, minWidth=.2, padConnection='solid', priority=pr))
zones = [z(l, s, 8 + s) for l in ('F.Cu', 'B.Cu') for s in (0, 1)]
# vias: even pitch along the centre line of the band
c = path(1.025, 40); c.append(c[0]); L = sum(math.dist(a, b) for a, b in zip(c, c[1:])); N = round(L / 2.5); vias = []
for k in range(N):
    s = (k + .5) * L / N
    for a, b in zip(c, c[1:]):
        g = math.dist(a, b)
        if s <= g: vias.append(dict(net='GND', at=[round(a[0] + (b[0] - a[0]) * s / g, 3), round(a[1] + (b[1] - a[1]) * s / g, 3)], sizeMm=.8, drillMm=.5)); break
        s -= g
d = lambda q: 'M' + 'L'.join(f'{x - X0:.3f},{y - Y0:.3f}' for x, y in q) + 'Z'
open(sys.argv[2], 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 62"><path fill="#000" fill-rule="evenodd" d="{d(path(.3))}{d(path(1.75)[::-1])}"/></svg>')
art = [dict(tool='import_svg_logo', args=dict(pcbPath=B, svgPath=sys.argv[2], x=X0 + .3, y=Y0 + .3, width=99.4, layer=l, strokeWidth=0)) for l in ('F.Mask', 'B.Mask')]
json.dump(zones + [dict(tool='route_batch', args=dict(boardPath=B, lock=True, tracks=[], vias=vias))], open(sys.argv[3], 'w'), indent=0)
json.dump(art, open(sys.argv[4], 'w'), indent=0)      # the mask openings: only once per board
print('band', len(zones), 'vias', N, 'pitch %.3f' % (L / N))
