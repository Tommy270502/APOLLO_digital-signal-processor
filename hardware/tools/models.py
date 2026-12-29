"""Attach the project's own 3D models. usage: models.py BOARD OUT.json, then run OUT.json with the KiCad tools.
Repeat after a board sync that replaces footprints: KiCad's library names models that it does not ship."""
import sys, json
M = {'Jack_6.35mm_Neutrik_NMJ6HCD2': ['J201', 'J202', 'J404'], 'Jack_3.5mm_Shouhan_PJ-320D': ['J405'],
     'USB_C_HRO_TYPE-C-31-M-12': ['J302'], 'JST_PH_B2B-PH-SM4-TB': ['J402', 'J403'], 'Potentiometer_Alpha_RD901F-40': ['RV401', 'RV402', 'RV403', 'RV404'],
     'RotaryEncoder_Alps_EC11E_H20': ['SW401'], 'SW_Push_XKB_TS-1187A': ['SW301', 'SW302']}
L = [dict(tool='add_component_3d_model', args=dict(boardPath=sys.argv[1], reference=r, replaceAll=True,
          modelPath='${KIPRJMOD}/../libraries/Apollo.3dshapes/%s.step' % n)) for n, r in M.items()]
# KiCad has this package only with a slightly smaller pad underneath
L.append(dict(tool='add_component_3d_model', args=dict(boardPath=sys.argv[1], reference=['U303'], replaceAll=True, modelPath='${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/DFN-10-1EP_3x3mm_P0.5mm_EP1.65x2.38mm.step')))
json.dump(L, open(sys.argv[2], 'w'), indent=0)
