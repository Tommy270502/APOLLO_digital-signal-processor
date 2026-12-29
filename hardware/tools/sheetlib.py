"""Shared helpers for the sheet scripts. A script describes parts and which pins belong together;
Sheet.write() turns that into tool calls for the KiCad MCP server plus a list of intended nets (.nets)."""
import json
F = {'R': 'Resistor_SMD:R_0402_1005Metric', 'R3': 'Resistor_SMD:R_0603_1608Metric',
     'C': 'Capacitor_SMD:C_0402_1005Metric', 'C3': 'Capacitor_SMD:C_0603_1608Metric',
     'C5': 'Capacitor_SMD:C_0805_2012Metric', 'C6': 'Capacitor_SMD:C_1206_3216Metric'}
B, PR, X = 'Basic', 'Preferred', 'Extended'
UR, SE, TI, FH = 'UNI-ROYAL', 'Samsung Electro-Mechanics', 'Texas Instruments', 'FH Guangdong'
# value on the sheet -> LCSC, MPN, maker, tier. Read from the JLCPCB catalogue on 2026-12-29.
PARTS = {
 '5.1k': ('C25905', '0402WGF5101TCE', UR, B), '10k': ('C25744', '0402WGF1002TCE', UR, B), '100k': ('C25741', '0402WGF1003TCE', UR, B),
 '1k': ('C11702', '0402WGF1001TCE', UR, B), '20k': ('C25765', '0402WGF2002TCE', UR, B), '15k': ('C25756', '0402WGF1502TCE', UR, B),
 '68k': ('C36871', '0402WGF6802TCE', UR, PR), '27k': ('C25771', '0402WGF2702TCE', UR, PR), '33': ('C25105', '0402WGF330JTCE', UR, B),
 '100': ('C25076', '0402WGF1000TCE', UR, B), '470': ('C25117', '0402WGF4700TCE', UR, B), '2.2k': ('C25879', '0402WGF2201TCE', UR, B),
 '4.7k': ('C25900', '0402WGF4701TCE', UR, B), '51k': ('C25794', '0402WGF5102TCE', UR, B), '6.8k': ('C25917', '0402WGF6801TCE', UR, B),
 '2.2M': ('C22938', '0603WAF2204T5E', UR, PR), '220 0603': ('C22962', '0603WAF2200T5E', UR, B), '10 0603': ('C22859', '0603WAF100JT5E', UR, B),
 '100n': ('C1525', 'CL05B104KO5NNNC', SE, B), '1u': ('C52923', 'CL05A105KA5NQNC', SE, B), '10n': ('C15195', 'CL05B103KB5NNNC', SE, B),
 '15p': ('C1548', '0402CG150J500NT', FH, B), '100p': ('C1546', '0402CG101J500NT', FH, B), '2.2u': ('C23630', 'CL10A225KO8NNNC', SE, B),
 '4.7u': ('C19666', 'CL10A475KO8NNNC', SE, B), '10u': ('C19702', 'CL10A106KP8NNNC', SE, B), '10u 25V': ('C15850', 'CL21A106KAYNNNE', SE, B),
 '22u': ('C45783', 'CL21A226MAQNNNE', SE, B), '10u 50V': ('C13585', 'CL31A106KBHNNNE', SE, B),
 '10n C0G': ('C85973', 'GRM1885C1H103JA01D', 'Murata Electronics', X), '330p C0G': ('C1664', 'CL10C331JB8NNNC', SE, B),
 '3.3n C0G': ('C107048', 'CC0603JRNPO9BN332', 'YAGEO', X),
 '10u 2.3A': ('C167967', 'FNR5040S100MT', 'Changjiang', X), '22k': ('C25768', '0402WGF2202TCE', UR, B), 'red': ('C2286', 'KT-0603R', 'Hubei KENTO', B),
 '0.5A 24V PTC': ('C6800589', 'SMD1206B050TF/24', 'Brightking', X), 'SS34': ('C8678', 'SS34', 'MDD', B), 'SS14': ('C2480', 'SS14', 'MDD', B),
 'SMBJ12A': ('C19077565', 'SMBJ12A', 'hongjiacheng', PR), 'BAT54S': ('C7420333', 'BAT54S', 'hongjiacheng', PR), '1N4148W': ('C81598', '1N4148W', 'Semtech', B),
 'AO3400A': ('C20917', 'AO3400A', 'Alpha & Omega', B), 'TPS54308DDCR': ('C168839', 'TPS54308DDCR', TI, X), 'TLV1117LV33DCYR': ('C15578', 'TLV1117LV33DCYR', TI, X),
 'LP2985-50DBVR': ('C74511', 'LP2985-50DBVR', TI, X), 'LP5907MFX-3.3': ('C80670', 'LP5907MFX-3.3/NOPB', TI, X), 'OPA1678IDR': ('C192421', 'OPA1678IDR', TI, X),
 'PCM3060PWR': ('C2651841', 'PCM3060PWR', TI, X), 'STM32H743VIT6': ('C114409', 'STM32H743VIT6', 'STMicroelectronics', X), 'G6K-2F-Y 3V': ('C93168', 'G6K-2F-Y DC3', 'Omron', X),
 'HUSB238_002DD': ('C7471904', 'HUSB238_002DD', 'Hynetek', X), 'AO3401A': ('C15127', 'AO3401A', 'Alpha & Omega', B),
 'TYPE-C-31-M-12': ('C165948', 'TYPE-C-31-M-12', 'Korean Hroparts Elec', X), 'USBLC6-2SC6': ('C7519', 'USBLC6-2SC6', 'STMicroelectronics', X),
 '25 MHz': ('C9006', 'X322525MOB4SI', 'YXC', B), 'H11L1S': ('C78589', 'H11L1S(TA)', 'Everlight', X), 'PJ-320D': ('C431535', 'PJ-320D', 'SHOU HAN', X),
 'TS-1187A': ('C318884', 'TS-1187A-B-A-B', 'XKB Connection', B), 'B2B-PH-SM4-TB': ('C160352', 'B2B-PH-SM4-TB(LF)(SN)', 'JST', X),
 # soldered by hand, not in the assembly order
 'NMJ6HCD2': ('C368502', 'NMJ6HCD2', 'Neutrik', X)}
RAILS = {'VIN': 'power:+VDC', '+9V': 'power:+9V', '+9VA': 'power:+9VA', '+5VA': 'power:+5VA', '+3V3': 'power:+3V3', '+3.3VA': 'power:+3.3VA', 'VDDA': 'power:VDDA', 'VBUS': 'power:VBUS', 'GND': 'power:GND'}


class Sheet:
    def __init__(s, path, base):
        s.path, s.base, s.n = path, base, {}
        s.OP = []; s.C, s.N, s.T, s.NC, s.PS, s.XC, s.E, s.hand, s.g = [], [], [], [], [], [], [], set(), 0

    def ref(s, p):
        s.n[p] = s.n.get(p, s.base) + 1
        return f'{p}{s.n[p]}'

    def part(s, sym, ref, val, x, y, fp=None, rot=0, hand=False, **k):
        if ref[-1].isalpha(): ref = s.ref(ref)
        d = dict(symbol=sym, reference=ref, value=val, position=[x, y], rotation=rot, includePins=False, **k)
        if fp: d['footprint'] = fp
        s.C.append(d)
        if hand: s.hand.add(ref)
        return ref

    def R(s, v, x, y, rot=0): return s.part('Device:R', 'R', v, x, y, F['R3'] if v in ('2.2M', '220 0603', '10 0603') else F['R'], rot)

    def c(s, v, x, y, rot=0):
        size = {'10u': 'C3', '4.7u': 'C3', '2.2u': 'C3', '10u 25V': 'C5', '22u': 'C5', '10u 50V': 'C6'}.get(v, 'C3' if 'C0G' in v else 'C')
        return s.part('Device:C', 'C', v, x, y, F[size], rot)

    def block(s, title, x, y, note=None):
        s.g += 1
        s.T.append(dict(text=title, position=[x, y], fontSize=2.54, bold=True))
        if note: s.T.append(dict(text=note, position=[x, y + 3.81 + 1.9 * note.count('\n')], fontSize=1.27))

    def net(s, name, *pins, at=None, **k):
        """at = (x, y) on the wire: draw the wire without a name and put the label there. Needed when
        the name is already used elsewhere on the sheet, because wire_nets then refuses to join it."""
        s.E.append((name or '~', list(pins)))
        if at:
            if len(pins) > 1: s.N.append(dict(pins=list(pins), g=s.g))
            s.XC.append(('add_schematic_net_label', dict(netName=name, position=list(at[:2]), orientation=at[2] if len(at) > 2 else 0))); return
        if name and len(pins) == 1 and name not in RAILS: k.setdefault('style', 'label')
        s.N.append(dict(pins=list(pins), g=s.g, **({'name': name} if name else {}), **k))

    def top(s, pin):
        """upper end of an upright capacitor: where wire_nets runs a supply line"""
        r, p = pin.split('.')
        c = next((c for c in s.C if c['reference'] == r), None)
        if c and p == '1' and c['symbol'] in ('Device:C', 'Device:C_Polarized') and not c['rotation']: return [c['position'][0], round(c['position'][1] - 3.81, 2)]

    def rail(s, name, x, y, *pins, rot=0, flag=None):
        """pins of one supply joined by a wire; its power symbol (and flag) sit on the capacitor nearest to x"""
        if len(pins) > 1: s.N.append(dict(pins=list(pins), g=s.g))
        s.E.append((name, list(pins)))
        tops = [q for q in map(s.top, pins) if q]
        near = lambda x: min(tops, key=lambda q: abs(q[0] - x)) if tops else None
        at = near(x) if len(pins) > 1 and tops else [x, y]
        s.PS.append(dict(symbol=RAILS[name], value=name, position=at, rotation=rot, includePins=False))
        if flag:
            f = near(flag[0]); s.PS.append(dict(symbol='power:PWR_FLAG', position=flag if f in (None, at) else f, includePins=False))

    def nc(s, ref, *pins): s.NC += [(ref, p) for p in pins]
    def open(s, ref, *pins): s.OP += [(ref, p) for p in pins]  # pins without a chip connection: no mark needed

    def ports(s, x, y, items):
        s.T.append(dict(text='To other sheets', position=[x, y], fontSize=2.54, bold=True))
        for i, (n, shape) in enumerate(items):
            a, b = x + 2.54 + 45.72 * (i // 8), y + 10.16 + 5.08 * (i % 8)
            s.XC += [('batch_add_wires', dict(wires=[[[a, b], [a + 22.86, b]]])), ('add_schematic_net_label', dict(netName=n, position=[a, b])),
                     ('add_schematic_hierarchical_label', dict(text=n, position=[a + 22.86, b], shape=shape, orientation=0))]

    def write(s, out):
        t = lambda tool, **a: dict(tool=tool, args=dict(schematicPath=s.path, **a))
        calls = [t('batch_add_components', components=s.C)]
        for g in sorted({q['g'] for q in s.N}): calls.append(t('wire_nets', nets=[{k: v for k, v in q.items() if k != 'g'} for q in s.N if q['g'] == g]))
        wires = [w for a, b in s.XC if a == 'batch_add_wires' for w in b['wires']]
        calls += [t('batch_add_components', components=s.PS)] + ([t('batch_add_wires', wires=wires)] if wires else []) + [t(a, **b) for a, b in s.XC if a != 'batch_add_wires'] + [t('add_schematic_text', **x) for x in s.T]
        ed = {}
        for c in s.C:
            r = c['reference']
            e = {}
            if c['value'] in PARTS: e['properties'] = dict(zip(('LCSC', 'MPN', 'Manufacturer', 'JLCPCB_Library'), PARTS[c['value']]))
            elif r not in s.hand and not r.startswith('TP'): raise SystemExit(f'no part number for {r} {c["value"]}')
            if r.startswith('TP') or r in s.hand: e.update(inBom=False, inPosFiles=False)
            ed[r] = e
        calls.append(t('batch_edit_schematic_components', components=ed))
        if s.NC: calls.append(t('batch_add_no_connects', pins=[dict(componentRef=a, pinName=b) for a, b in s.NC]))
        calls.append(t('autoplace_schematic_fields'))
        json.dump(calls, open(out, 'w'), indent=1)
        json.dump(dict(rails=s.E, nc=s.NC + s.OP), open(out + '.nets', 'w'), indent=1)
        print(out.rsplit('/', 1)[-1], len(s.C), 'parts', len(s.E), 'nets')
