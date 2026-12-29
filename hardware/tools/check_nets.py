#!/usr/bin/env python3
"""Every intended net of the sheet scripts against KiCad's netlist. usage: check_nets.py NETLIST SHEET.json.nets ...
A net passes when it holds exactly the intended pins: a missing pin, an extra pin or a split net is an error."""
import json, re, sys
from collections import defaultdict
s = open(sys.argv[1]).read(); net = {}
pinname = {}
for b in re.split(r'\(net\s+\(code', s)[1:]:
    n = re.search(r'\(name "([^"]*)"', b)[1]
    for r, p, rest in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)([^()]*(?:\([^()]*\)[^()]*)*)', b):
        net[f'{r}.{p}'] = n; f = re.search(r'pinfunction "([^"]*)"', rest)
        if f: pinname.setdefault(f'{r}.{f[1]}', set()).add(f'{r}.{p}'); pinname.setdefault(f'{r}.{re.sub("_[0-9A-Z]+$", "", f[1])}', set()).add(f'{r}.{p}')
def pins(p): return {p} if p in net else pinname.get(p, {p + '?'})
want = defaultdict(set); anon = []; nc = []
for f in sys.argv[2:]:
    d = json.load(open(f)); nc += [f'{a}.{b}' for a, b in d['nc']]
    for n, ps in d['rails']:
        q = set().union(*map(pins, ps))
        if n == '~': anon.append(q)
        else: want[n] |= q
by = defaultdict(set); [by[n].add(p) for p, n in net.items()]
bad = 0
for n, q in list(want.items()) + [('~', q) for q in anon]:
    found = {net.get(p) for p in q}
    if len(found) != 1 or None in found: bad += 1; print('SPLIT', n, {str(k): sorted(p for p in q if net.get(p) == k)[:6] for k in found}); continue
    k = found.pop(); extra = {p for p in by[k] if not p.startswith('#')} - q
    if extra: bad += 1; print('EXTRA', n, k, sorted(extra)[:8])
    if n != '~' and k.rsplit('/', 1)[-1] != n: bad += 1; print('NAME', n, 'is', k)
for p in nc:
    for x in pins(p):
        if x in net and not net[x].startswith('unconnected'): bad += 1; print('NC USED', x, net[x])
seen = set().union(*want.values(), *anon, *map(pins, nc)); lost = sorted(p for p in net if p not in seen and p[0] != '#')
if lost: bad += 1; print('PINS NOBODY PLANNED', lost)
print(f'{len(want) + len(anon)} nets, {len(seen)} pins of {len(net)}, BAD {bad}')
