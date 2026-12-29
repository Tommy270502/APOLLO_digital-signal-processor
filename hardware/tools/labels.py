"""Every reference on a free spot beside its part, or hidden and named here. usage: labels.py BOARD OUT.json"""
import sys, json, pcbnew
NM = 1000000; V = lambda p: pcbnew.VECTOR2I(round(p[0]*NM), round(p[1]*NM)); H, TH = 1.0, .15          # text height and stroke in mm
B,OUT=sys.argv[1:3]; b=pcbnew.LoadBoard(B); N=NM; calls=[]
bx=lambda q:(q.GetLeft()/N,q.GetTop()/N,q.GetRight()/N,q.GetBottom()/N); hit=lambda a,c,m:a[0]-m<c[2] and a[2]+m>c[0] and a[1]-m<c[3] and a[3]+m>c[1]
eb=b.GetBoardEdgesBoundingBox(); E=bx(eb); circ=[d for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
stat={}
def body(f):
    # what the part covers, from its fab outline. The big jacks have a narrow rear end: body and rear end count separately
    fab=pcbnew.B_Fab if f.IsFlipped() else pcbnew.F_Fab
    q=[bx(g.GetBoundingBox()) for g in f.GraphicalItems() if g.GetLayer()==fab and g.GetClass()=='PCB_SHAPE']
    if not q: return []
    x0,y0,x1,y1=min(a[0] for a in q),min(a[1] for a in q),max(a[2] for a in q),max(a[3] for a in q)
    return [(x0,y0,x1,y1-2.95),(x0+4.75,y1-2.95,x1-4.75,y1)] if 'NMJ6' in f.GetFPIDAsString() else [(x0,y0,x1,y1)]
gap=lambda a,c:max(a[0]-c[2],c[0]-a[2],0)+max(a[1]-c[3],c[1]-a[3],0)
for silk,cu in((pcbnew.F_SilkS,pcbnew.F_Cu),(pcbnew.B_SilkS,pcbnew.B_Cu)):
    obs=[]
    for f in b.GetFootprints():
        if f.IsFlipped()==(silk==pcbnew.B_SilkS): obs+=[(q,.0) for q in body(f)]
        for p in f.Pads():
            if p.IsOnLayer(cu) or p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: obs.append((bx(p.GetBoundingBox()),.12))
        for g in f.GraphicalItems():
            if g.GetLayer()==silk: obs.append((bx(g.GetBoundingBox()),.08))
    for d in b.GetDrawings():
        if d.GetLayer()==silk: obs.append((bx(d.GetBoundingBox()),.15))
    F=[f for f in b.GetFootprints() if f.Reference().GetLayer()==silk]
    pr=lambda f:(0 if f.GetReference()[0] in 'UJ' or f.GetReference()[:2] in('SW','MK') else 1 if f.GetReference()[0] in 'LDYQFT' else 2,f.GetReference())
    big={f.GetReference():body(f) for f in F if pr(f)[0]==0}
    for f in sorted(F,key=pr):
        r=f.Reference(); ref=f.GetReference()
        if ref.startswith(('MH','H')) and ref[-1:].isdigit() and not ref.startswith('HD'): calls.append(dict(tool='move_footprint_text',args=dict(reference=ref,field='reference',visible=False))); continue
        c=[bx(p.GetBoundingBox()) for p in f.Pads()]+[bx(g.GetBoundingBox()) for g in f.GraphicalItems() if g.GetLayer()==silk]
        if not c: continue
        x0,y0,x1,y1=min(q[0] for q in c),min(q[1] for q in c),max(q[2] for q in c),max(q[3] for q in c); best=None; r.SetVisible(True)
        far=.0 if pr(f)[0] else 1.5
        r.SetTextSize(V((H, H))); r.SetTextThickness(round(TH*NM))
        for ang in(0,90):
            r.SetTextAngle(pcbnew.EDA_ANGLE(float(ang),pcbnew.DEGREES_T)); r.SetPosition(V((0,0))); q=bx(r.GetBoundingBox()); w,h=q[2]-q[0],q[3]-q[1]; ox,oy=(q[0]+q[2])/2,(q[1]+q[3])/2
            for d in(.12,.3,.6,1.,1.5,2.2)[:4 if far==0 else 6]:
                X,Y=(x0+x1)/2,(y0+y1)/2; S=[]
                for k in range(-12,13):
                    ux=X+k/12*(x1-x0+w)/2; uy=Y+k/12*(y1-y0+h)/2; pen=abs(k)*.025
                    S+=[(d+pen,ux,y0-d-h/2),(d+pen,ux,y1+d+h/2),(d+pen+.05,x0-d-w/2,uy),(d+pen+.05,x1+d+w/2,uy)]
                if 'NMJ6' in f.GetFPIDAsString(): S=[(0,x0+2.4,y1-1.5),(0,x1-2.4,y1-1.5)]
                for s,x,y in S:
                    s+=.1*(ang>0)
                    if best and s>=best[0]: continue
                    q=(x-w/2,y-h/2,x+w/2,y+h/2)
                    if q[0]<E[0]+2 or q[1]<E[1]+2 or q[2]>E[2]-2 or q[3]>E[3]-2 or any(hit(q,o,m) for o,m in obs): continue
                    sh=pcbnew.SHAPE_RECT(V((q[0],q[1])),round(w*N),round(h*N))
                    if any(z.GetEffectiveShape().Collide(sh,round(.4*N)) for z in circ): continue
                    if ref in big and any(gap(q,o)<min(gap(q,m) for m in big[ref] or [q]) for k,l in big.items() if k!=ref for o in l): continue  # reads as the other part's name
                    best=(s,x-ox,y-oy,ang,q)
        k='placed' if best else 'hidden'; stat[k]=stat.get(k,0)+1
        if best: obs.append((best[4],.12)); calls.append(dict(tool='move_footprint_text',args=dict(reference=ref,field='reference',x=round(best[1],3),y=round(best[2],3),unit='mm',rotation=best[3],visible=True)))
        else:
            calls.append(dict(tool='move_footprint_text',args=dict(reference=ref,field='reference',visible=False)))
            if pr(f)[0]==0: print('hidden important',ref)
print(stat); json.dump([dict(tool='open_project',args=dict(filename=B.replace('_pcb','_pro')))]+calls+[dict(tool='save_project',args={})],open(OUT,'w'))
