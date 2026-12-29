import json, sys
P = sys.argv[1]; M = P + '/apollo-pedal'; ROOT = M + '/apollo-pedal.kicad_sch'
t = lambda tool, **a: dict(tool=tool, args=a)
tb = dict(date='2026-12-29', revision='2.0')
calls = [t('create_project', path=M, name='apollo-pedal', paper='A3'),
 t('create_symbol', libraryPath=P + '/libraries/Apollo.kicad_sym', name='NMJ6HCD2', referencePrefix='J', footprint='Connector_Audio:Jack_6.35mm_Neutrik_NMJ6HCD2_Horizontal',
   datasheet='https://www.neutrik.com/en/product/nmj6hcd2', hidePinNames=False,
   pins=[dict(name=n, number=n, type='passive', at=dict(x=10.16, y=y, angle=180), length=2.54) for n, y in (('T', 7.62), ('TN', 5.08), ('R', 2.54), ('RN', 0), ('S', -2.54), ('SN', -5.08))],
   rectangles=[dict(x1=-7.62, y1=10.16, x2=7.62, y2=-7.62, fill='background')]),
 t('register_symbol_library', libraryPath=P + '/libraries/Apollo.kicad_sym', libraryName='Apollo', scope='project', projectPath=M),
 t('set_schematic_title_block', schematicPath=ROOT, title='APOLLO guitar effects pedal: overview', **tb)]
for f, n, title, x, y in (('power', 'Power', 'Power input and rails', 38.1, 50.8), ('audio', 'Audio', 'Guitar input, codec, output, true bypass', 152.4, 50.8),
                          ('mcu', 'Processor', 'Processor, clock, USB, debug', 38.1, 134.62), ('controls', 'Controls', 'Knobs, display, footswitches, expression, MIDI', 266.7, 50.8)):
    calls += [t('create_hierarchical_subsheet', parentSchematicPath=ROOT, subsheetPath=f'{M}/{f}.kicad_sch', sheetName=n, position=dict(x=x, y=y), size=dict(width=71.12, height=40.64)),
              t('set_schematic_title_block', schematicPath=f'{M}/{f}.kicad_sch', title=title, **tb)]
json.dump(calls, open(sys.argv[2], 'w'), indent=1)
