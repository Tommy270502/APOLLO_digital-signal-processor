"""Build the 3D models KiCad's library lacks. Run:
OUT=<dir> freecadcmd -c "exec(open('make_3d_models.py').read())"
x, y as in the footprint (y down); converted to the 3D frame (y up) here.
Outlines and pins come from the footprints. Heights marked ~ are typical values, not read from a drawing:
do not use them to cut an enclosure."""
import FreeCAD, Part, Import, os
V=FreeCAD.Vector; OUT=os.environ['OUT']
BLK=(.10,.10,.11,1.); DK=(.17,.17,.18,1.); MET=(.62,.62,.64,1.); CHR=(.80,.80,.82,1.); GLD=(.85,.68,.28,1.); WHT=(.90,.88,.80,1.); GRN=(.10,.33,.22,1.)
def box(x1,y1,x2,y2,z1,z2): return Part.makeBox(abs(x2-x1),abs(y2-y1),z2-z1,V(min(x1,x2),-max(y1,y2),z1))
def cyl(x,y,r,z1,z2): return Part.makeCylinder(r,z2-z1,V(x,-y,z1))
def cylx(x1,x2,y,z,r): return Part.makeCylinder(r,x2-x1,V(x1,-y,z),V(1,0,0))
def cyly(y1,y2,x,z,r): return Part.makeCylinder(r,y2-y1,V(x,-y2,z),V(0,1,0))
def comp(l): return Part.makeCompound(l)
def save(name,parts):
    d=FreeCAD.newDocument('m'); out=[]
    for i,(s,c) in enumerate(parts):
        o=d.addObject('Part::Feature','P%d'%i); o.Shape=s; out.append((o,[c]*len(s.Faces)))
    d.recompute(); Import.export(out,os.path.join(OUT,name+'.step')); b=comp([s for s,_ in parts]).BoundBox
    print('MODEL',name,'x %.2f %.2f  y(down) %.2f %.2f  z %.2f %.2f'%(b.XMin,b.XMax,-b.YMax,-b.YMin,b.ZMin,b.ZMax)); FreeCAD.closeDocument(d.Name)

# Neutrik NMJ6HCD2: 6.35 mm jack, chrome ferrule towards +x; body height ~16, axis at ~8
ax,az=8.115,8.0; bore=cylx(-3,20,ax,az,3.3)
save('Jack_6.35mm_Neutrik_NMJ6HCD2',[(box(-3.91,-.98,16.7,17.21,.3,16).cut(bore),BLK),(box(-6.83,3.77,-3.91,12.46,2,14),BLK),
  (cylx(16.7,19.7,ax,az,5.695).cut(bore),CHR),
  (comp([box(x-.5,y-.25,x+.5,y+.25,-3.2,.5) for x in(0,6.35,12.7) for y in(0,16.23)]),MET)])
# Shouhan PJ-320D, from its drawing: 5.0 high, nose 5.0 diameter and 2.0 long, bore 3.6
b=cylx(-8.3,5,0,2.5,1.8)
save('Jack_3.5mm_Shouhan_PJ-320D',[(box(-6.22,-2.9,5.58,2.9,.02,5.0).cut(b),BLK),(cylx(-8.22,-6.22,0,2.5,2.5).cut(b),BLK),
  (comp([box(x-.5,-4.1,x+.5,-2.85,0,.2) for x in(3.83,-.17,-3.17)]+[box(4.42,2.85,5.42,4.1,0,.2)]+[box(x-.5,-2.95,x+.5,-2.88,.2,2.4) for x in(3.83,-.17,-3.17)]),MET),
  (comp([cyl(x,0,.375,-.65,.05) for x in(-4.78,2.23)]),BLK)])
# JST B2B-PH-SM4-TB: 7.96 x 5.0, ~6 high, opening upwards, solder tails towards +y
body=box(-3.98,-4.25,3.98,.75,.1,6).cut(box(-3.3,-3.75,3.3,.1,1.4,6.1)).cut(box(-1.6,0,1.6,.8,3,6.1))
save('JST_PH_B2B-PH-SM4-TB',[(body,WHT),(comp([box(x-.25,-2.75,x+.25,-2.25,1,5.2) for x in(-1,1)]),MET),
  (comp([box(x-.25,.6,x+.25,3.0,0,.25) for x in(-1,1)]+[box(s*3.0,-3.0,s*4.15,-.5,0,.2) for s in(-1,1)]),MET)])
# Alpha RD901F-40, 9 mm: body 11.35 x 9.5, ~6.8 high; bushing 7.0 (footprint), top ~11.8; shaft 6.0, top ~20
def shaft(cx,cy,z1,z2,flat): return cyl(cx,cy,3,z1,z2).cut(box(cx+1.5,cy-4,cx+4,cy+4,z2-flat,z2+1))
save('Potentiometer_Alpha_RD901F-40',[(box(1,-2.25,12.35,7.25,.3,4.6),GRN),(box(1.1,-2.3,12.3,7.3,4.6,6.8),MET),
  (cyl(7.5,2.5,3.5,6.8,11.8),CHR),(shaft(7.5,2.5,11.8,20,7),MET),
  (comp([box(-.15,y-.4,.15,y+.4,-3,2.6) for y in(0,2.5,5)]+[box(-.15,y-.4,1.1,y+.4,2.3,2.6) for y in(0,2.5,5)]),MET),
  (comp([box(6.8,y-.4,8.2,y+.4,-2.8,5) for y in(-2.3,7.3)]),MET)])
# Alps EC11E with switch, H20: body 12 x 11.6, ~6.5 high; bushing ~7.0 to ~13; shaft 6.0, top 20
save('RotaryEncoder_Alps_EC11E_H20',[(box(1.5,-3.3,13.5,8.3,.3,4.6),BLK),(box(1.4,-3.35,13.6,8.35,4.6,6.5),MET),
  (cyl(7.5,2.5,3.5,6.5,13),CHR),(shaft(7.5,2.5,13,20,7),MET),
  (comp([box(-.15,y-.4,.15,y+.4,-3,1.6) for y in(0,2.5,5)]+[box(-.15,y-.4,1.6,y+.4,1.3,1.6) for y in(0,2.5,5)]
       +[box(14.35,y-.4,14.65,y+.4,-3,1.6) for y in(0,5)]+[box(13.4,y-.4,14.65,y+.4,1.3,1.6) for y in(0,5)]),MET),
  (comp([box(6.5,y-.25,8.5,y+.25,-2.8,5) for y in(-3.1,8.1)]),MET)])
# HRO TYPE-C-31-M-12: shell 8.94 x 7.3, ~3.2 high, opening towards +y
def slot(w,h,y1,y2,z): r=h/2; return box(-w/2+r,y1,w/2-r,y2,z-r,z+r).fuse([cyly(y1,y2,s*(w/2-r),z,r) for s in(-1,1)]).removeSplitter()
save('USB_C_HRO_TYPE-C-31-M-12',[(slot(8.94,3.16,-3.65,3.65,1.6).cut(slot(8.34,2.56,-3.0,3.7,1.6)),MET),(box(-3.35,-3.1,3.35,2.6,1.25,1.95),BLK),
  (comp([box(x-w/2,-4.6,x+w/2,-3.6,0,.2) for x,w in[(s*3.25,.5) for s in(-1,1)]+[(s*2.45,.5) for s in(-1,1)]+[(-1.75+.5*i,.22) for i in range(8)]]),GLD),
  (comp([box(s*4.32-.15,y-.5,s*4.32+.15,y+.5,-1,1.6) for s in(-1,1) for y in(-3.105,1.075)]),MET),
  (comp([cyl(s*2.89,-2.6,.25,-.6,.1) for s in(-1,1)]),BLK)])
print('DONE')  # the push button SW_Push_XKB_TS-1187A.step was made earlier by a script like this
