"""Picture of a board window: front red, back blue, vias green, with names. usage: SERVER_PYTHON zoom.py BOARD x0 y0 x1 y1 | python3 zoom.py - OUT.png"""
import sys, json
if sys.argv[1] != '-':
    import pcbnew
    b = pcbnew.LoadBoard(sys.argv[1]); m = pcbnew.ToMM; w = list(map(float, sys.argv[2:6])); o = dict(w=w, t=[], v=[], p=[], z=[])
    for t in b.GetTracks():
        n = t.GetNetname().split('/')[-1]; s = t.GetStart(); e = t.GetEnd()
        if t.Type() == pcbnew.PCB_VIA_T: o['v'].append((m(s.x), m(s.y), m(t.GetWidth(pcbnew.F_Cu)), n))
        else: o['t'].append((m(s.x), m(s.y), m(e.x), m(e.y), m(t.GetWidth()), int(t.GetLayer() == pcbnew.B_Cu), n))
    for f in b.GetFootprints():
        for p in f.Pads():
            q = p.GetBoundingBox(); o['p'].append((m(q.GetLeft()), m(q.GetTop()), m(q.GetRight()), m(q.GetBottom()), f'{f.GetReference()}.{p.GetNumber()}', p.GetNetname().split('/')[-1][:9]))
    print(json.dumps(o))
else:
    from PIL import Image, ImageDraw
    o = json.load(sys.stdin); x0, y0, x1, y1 = o['w']; k = 1500 / (x1 - x0); im = Image.new('RGB', (1500, int((y1 - y0) * k)), 'white'); d = ImageDraw.Draw(im); X = lambda v: (v - x0) * k; Y = lambda v: (v - y0) * k
    for i in range(int(x0), int(x1) + 1): d.line((X(i), 0, X(i), 9999), '#ddd'); d.text((X(i) + 2, 0), str(i), '#080')
    for i in range(int(y0), int(y1) + 1): d.line((0, Y(i), 9999, Y(i)), '#ddd'); d.text((0, Y(i)), str(i), '#080')
    for a, b_, c, e, *r in o['p']: d.rectangle((X(a), Y(b_), X(c), Y(e)), '#e8d8b0', '#777')
    for lay, col in ((1, '#4a90e2'), (0, '#e04545')):
        for a, b_, c, e, w, l, n in o['t']:
            if l == lay: d.line((X(a), Y(b_), X(c), Y(e)), col, max(1, round(w * k * (.9 if l == 0 else 1))))
    for x, y, w, n in o['v']: d.ellipse((X(x - w / 2), Y(y - w / 2), X(x + w / 2), Y(y + w / 2)), '#5c5'); d.text((X(x) - 14, Y(y) - 5), n[:7], 'black')
    for a, b_, c, e, r, n in o['p']: d.text((X(a) + 2, Y((b_ + e) / 2) - 10), r, 'black'); n and d.text((X(a) + 2, Y((b_ + e) / 2)), n, '#444')
    im.save(sys.argv[2])
