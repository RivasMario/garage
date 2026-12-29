# overlaps closed, and along the opening movement
def rotv(g,c,deg):   # forward -> down -> rearward about the hinge direction
    a=math.radians(deg);co,si=math.cos(a),math.sin(a);s,w=c;return g.transform(np.array([[co,0,-si,s-co*s+si*w],[0,1,0,0],[si,0,co,w-si*s-co*w]],float))
names=[n for n in OBJ];bad=0
for i,a in enumerate(names):
    for b in names[i+1:]:
        x=OBJ[a]['world']^OBJ[b]['world'];vol=x.volume()
        if vol>1e-5:
            bb=np.array(x.bounding_box()).reshape(2,3);L=(bb.mean(0)-C0)@R;print(f'OVERLAP {a} {b} {vol:.5f} cm3 at s,v,w {L.round(2)} size {(bb[1]-bb[0]).round(2)}');bad+=1
print('OVERLAPS closed',bad)
Pc=np.array(P)
def popen(d):
    a=math.radians(d);v=Pc-np.array(H);return np.array([H[0]+math.cos(a)*v[0]-math.sin(a)*v[1],H[1]+math.sin(a)*v[0]+math.cos(a)*v[1]])
for d in range(15,int(OPEN)+1,15):
    h=rotv(LOCAL['roof_latch_handle'],H,d);k=popen(d)-Pc;hk=HOOK*d/OPEN
    grp=[(n,rotv(LOCAL[n],P,hk).translate((k[0],0,k[1]))) for n in('roof_latch_hook','roof_latch_nut','roof_latch_protector')]
    for n,g in [('roof_latch_handle',h)]+grp:
        for q in('roof_latch_base','roof_latch_pins','roof_latch_lock','roof_latch_screws','roof_striker','roof_cap','roof_striker_bolts')+(('roof_latch_handle',) if n!='roof_latch_handle' else ()):
            o=h if q=='roof_latch_handle' else rotv(LOCAL[q],BP,PRESS) if q=='roof_latch_lock' else LOCAL[q];x=g^o
            if x.volume()>2e-4:bb=np.array(x.bounding_box()).reshape(2,3);print(f'MOVE {d} {n} {q} {x.volume():.4f} mid {bb.mean(0).round(2)} size {(bb[1]-bb[0]).round(2)}')
        x=tocar(g)^OBJ['roof_bow']['world']
        if x.volume()>1e-4:print('MOVE',d,n,'bow',round(x.volume(),4))
x=tocar(rotv(LOCAL['roof_latch_lock'],BP,PRESS))^OBJ['roof_bow']['world'];print('pressed lock in bow',round(x.volume(),5))
x=rotv(LOCAL['roof_latch_lock'],BP,PRESS)^LOCAL['roof_latch_base'];print('pressed lock in base',round(x.volume(),5))
print('MOVEMENT checked')
# every joint: do the two parts meet there? every part: does it have a joint?
miss=[n for n in OBJ if not any(n in(j['a'],j['b']) for j in JT.values())];print('PARTS WITHOUT A JOINT',miss)
W_={n:d['world'] for n,d in OBJ.items()};nb=0
for i,j in JT.items():
    if not(j['a'] in OBJ and j['b'] in OBJ):print('OUTSIDE',i,j['a'],j['b'],j['at']);continue
    a,b=W_[j['a']],W_[j['b']];sz=j['size'];r=max(sz if isinstance(sz,list) else [sz])*.75+.25
    B=M.cube((2*r,)*3,True).translate(tuple(j['at']));x,y=a^B,b^B
    if x.is_empty() or y.is_empty():print('JOINT EMPTY',i,x.is_empty(),y.is_empty());nb+=1;continue
    g=x.min_gap(y,1.);t_=j.get('gap',.03)
    if g>t_+.012:print('JOINT GAP',i,round(g,3));nb+=1
    if j.get('through') in W_ and (W_[j['through']]^B).min_gap(b,1.)>.04:print('JOINT GAP through',i)
print('JOINTS',len(JT),'driver side and middle, bad',nb)
# nothing stays loose: contact graph from header and bow
seen={'roof_bow','roof_striker'};go=True
while go:
    go=False
    for n in OBJ:
        if n not in seen and any(W_[n].min_gap(W_[k],.1)<.035 for k in seen):seen.add(n);go=True
print('LOOSE',[n for n in OBJ if n not in seen])
def clear(a,b):return round(W_[a].min_gap(W_[b],3.),3)
print('CLEARANCE cap to cup',clear('roof_cap','roof_striker'),'handle to base',clear('roof_latch_handle','roof_latch_base'),'handle to striker',clear('roof_latch_handle','roof_striker'),'cap to bow',clear('roof_cap','roof_bow'),'hook to cap',clear('roof_latch_hook','roof_cap'))
for n in OBJ:
    q=sorted(OBJ[n]['world'].decompose(),key=lambda g:-g.volume())
    if len(q)>1:print('PIECES',n,[(round(g.volume(),3),np.round(g.bounding_box(),1).tolist()) for g in q])
