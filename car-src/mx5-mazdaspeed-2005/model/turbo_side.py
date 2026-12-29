"""Turbocharger and wastegate actuator, page 2008. Its joints are in spec/anchors.json.
Estimated: scroll sizes, ribs, bolt counts and sizes at the housing joints, wheel blades, plate, bracket shape."""
from csg import *
from anchors import at
# Everything here is drawn in the turbocharger's own frame, with its flange at (18.7, 37.4, -23.2). SHIFT puts that on the joint exhaust_manifold.turbocharger:
# move the joint to move turbo, actuator and joint pipe together.
AX,AZ=18.7,-30.0;SHIFT=np.array(tuple(at('exhaust_manifold.turbocharger')))-(AX,37.4,-23.2)
Yv=np.array((0,1.,0));c3=lambda y,r=0,a=0:np.array((AX+r*math.cos(a),y,AZ+r*math.sin(a)))
rad=math.radians
def ring(n,r,y,off=0):return [c3(y,r,2*math.pi*(i+off)/n) for i in range(n)]
OUT=np.array((20.9,27.6,-23.9));OD=np.array((-.08,.1,1.0));OD/=np.linalg.norm(OD)      # compressor outlet flange, faces OD
def blades(n,y0,y1,hub,tip,twist,off=0,th=.05,steps=7):
    """hub, tip: radius along the blade from y0 to y1; twist in rad"""
    o=[]
    for i in range(n):
        R=[]
        for k in range(steps+1):
            t=k/steps;y=y0+(y1-y0)*t;a=2*math.pi*(i+off)/n+twist*t*t;rh,rt=hub(t),tip(t);w=lambda r:th/max(r,.3)
            R.append([c3(y,rh,a-w(rh)),c3(y,rt,a-w(rt)*.6),c3(y,rt,a+w(rt)*.6),c3(y,rh,a+w(rh))])
        o.append(loft(R))
    return o
def bend(ps,end,r):
    """curved bore that follows a neck and comes out at end"""
    return pipe(list(ps[::3])+[end],r,32,4)
def seam(sc,rr,mt,k):
    """casting parting line around a scroll"""
    return paint(pipe([p+(p-np.array((AX,p[1],AZ)))/np.linalg.norm(p-np.array((AX,p[1],AZ)))*(r-.015) for p,r in zip(sc,rr)],.075,6,raw=True),mt)
def compressor():
    n=44;a=[rad(45+330*i/n) for i in range(n+1)];sc=[c3(26.6,4.0+.05*i/n,t) for i,t in enumerate(a)];rr=[.95+1.0*(i/n)**.85 for i in range(n+1)]
    e=sc[-1];neck=spline([e,(22.35,26.9,-27.4),OUT-OD*1.7+np.array((.1,-.05,0)),OUT-OD*.5],6)
    body=[(f_scroll(sc,rr,(0,1,0),.97),.1),(f_chain(neck,[1.95]*len(neck)),.5),
      (f_rev([(0,24.3),(2.85,24.3),(2.95,24.6),(3.05,25.2),(3.9,26.0),(4.3,26.5),(4.3,28.2),(0,28.2)],(AX,0,AZ),Yv),.75),
      (f_rev([(3.6,27.75),(5.35,27.75),(5.35,28.55),(3.6,28.55)],(AX,0,AZ),Yv,.03),.35)]
    for t in(100,160,220,280):                                                               # webs from the mouth to the scroll
        body.append((f_chain([c3(24.75,2.75,rad(t)),c3(25.75,4.1,rad(t))],.2),.3))
    body.append((f_chain([(23.2,27.3,-30.6),(24.7,27.3,-30.6)],.6),.4))                            # spare threaded boss beside the outlet                     # bracket bosses
    g=field(body,(11.8,23.6,-37),(25.6,29.5,-22.6),.12)
    g=cut(g,[X(24.95,27,27.3,-30.6,1.2,16),place(M.cube((12,12,8),True).translate((0,0,4)),OUT-OD*.45,OD)]+[Y(28.5,31,AX,AZ,3.6,48)])
    up=(0,1,-.1)
    ears=disc_outline([(0,0,2.75),(-3.05,0,.98),(3.05,0,.98)],40);fl=prism(ears,.97,OUT-OD*.95,OD,up,.07)
    R=basis(OD,up);hs=[OUT+R[:,0]*s for s in(-3.05,3.05)]
    mouth=rev([(0,22.35),(MR,22.35),(MR+.02,22.42),(MR+.09,22.62),(MR+.09,22.8),(MR,22.95),(MR,23.62),(2.72,23.68),(2.8,23.8),(2.8,25),(0,25)],(AX,0,AZ),Yv,72)
    g=paint(union([g,fl,mouth]+[hull(Y(27.8,28.5,x,z,.85,24),Y(27.8,28.5,AX+(x-AX)*.7,AZ+(z-AZ)*.7,1.1,24)) for x,z in BR]),'cast')
    # intake cone down to the wheel, outlet bore
    holes=[paint(rev([(0,22.2),(MR-.22,22.2),(MR-.3,22.6),(2.02,24.6),(1.98,25.6),(1.98,25.9),(2.0,25.95),(3.2,27.55),(3.2,28.0),(0,28.0)],(AX,0,AZ),Yv,72),'alu'),rod(OUT-OD*1.75,OUT+OD,1.62,36),rod(OUT-OD*.6,OUT+OD,1.92,40)]
    holes+=[rod(h-OD*1.6,h+OD,.4,16) for h in hs]
    holes=holes[:1]+[paint(union(holes[1:2]),'bore'),paint(union(holes[2:]),'alu'),paint(place(M.cube((14,14,2),True).translate((0,0,1)),OUT,OD),'alu')]
    ex=[]
    nose=rev([(0,24.75),(.2,24.78),(.36,25.0),(.36,25.2),(.62,25.22),(.7,25.6),(1.0,26.6),(1.75,27.4),(2.9,27.8),(3.05,27.95),(0,27.95)],(AX,0,AZ),Yv,36)
    hub=lambda t:np.interp(t,[0,.35,.75,1],[.6,.85,1.5,2.7]);tip=lambda t:np.interp(t,[0,.2,.5,.8,1],[1.9,1.9,1.92,2.5,3.0])
    wheel=[nose,Y(27.6,29.2,AX,AZ,.7,20),Y(24.55,25.05,AX,AZ,.4,6)]+blades(6,25.35,27.85,hub,tip,1.0)+blades(6,26.1,27.85,lambda t:hub(.3+.7*t),lambda t:tip(.3+.7*t),.85,.55)
    ex.append(paint(union(wheel),'alu'))
    c_,f_=bore((24.95,27.3,-30.6),(1,0,0),.28,1.0);holes.append(c_);ex.append(f_)
    ex.append(seam(sc[3:-7],rr[3:-7],'cast',.97))
    return cut(g,holes),ex,holes[1]
MR=2.42                                                                                      # inlet neck radius, inside air hose No. 4
BR=tuple((AX+6.15*math.cos(a),AZ+6.15*math.sin(a)) for a in(rad(4),rad(50)))                                                            # bracket bolts on the compressor housing
def joint_rings():
    """turbine housing joint: one band clamp with a single T-bolt, as drawn on page 2008. The compressor cover shows no bolts there, so it has a retaining ring only."""
    pr=[(4.42,34.3),(4.55,34.2),(4.9,34.45),(4.98,34.62),(4.98,35.1),(4.9,35.27),(4.55,35.52),(4.42,35.42),(4.72,35.1),(4.72,34.62)]
    band=rev(pr,(AX,0,AZ),Yv,80);a=rad(-8);u=np.array((math.cos(a),0,math.sin(a)));w=np.array((-math.sin(a),0,math.cos(a)));c=np.array((AX,34.86,AZ));e=lambda r,h:c+u*r+w*h
    band=cut(band,[hull(rod(e(4,0)-Yv,e(4,0)+Yv,.22,12),rod(e(6,0)-Yv,e(6,0)+Yv,.22,12))])
    o=[band,union([hull(rod(e(4.86,s*.32),e(4.86,s*.62),.5,20),rod(e(5.42,s*.32),e(5.42,s*.62),.46,20)) for s in(-1,1)])]
    strap=lambda q:rod(c3(34.86,4.93,q)-Yv*.33,c3(34.86,4.93,q)+Yv*.33,.09,8)                      # outer strap, riveted
    arc=np.linspace(a+.35,a+1.5,11);o.append(union([hull(strap(p),strap(q)) for p,q in zip(arc,arc[1:])]))
    o=[paint(union(o),'steel')]
    o+=[paint(rod(e(5.4,-1.0),e(5.4,1.35),.2,14),'zinc'),bolt(e(5.4,-.6),-w,.36),nut(e(5.4,.62),w,.38,.2)]
    return o
def centre():
    b=[(f_rev([(0,28.6),(4.35,28.6),(4.35,29.2),(3.2,29.75),(2.6,30.5),(2.5,31.6),(2.55,32.9),(2.9,33.6),(3.55,34.15),(3.55,35.2),(0,35.2)],(AX,0,AZ),Yv,.05),.3),
       (f_prism(disc_outline([(0,0,1.25),(1.1,0,.85),(-1.1,0,.85)]),5.8,(AX,31.5,-33.0),(0,0,1),(0,1,0),.15),.55),                  # oil gallery, top to bottom
       (f_chain([(16.3,32.6,-28.1),(17.6,32.4,-30)],1.05),.6),                                                                        # coolant inlet
       (f_chain([(21.2,31.86,-30.4),(19.6,31.9,-29.8)],.95),.6),                                                                     # coolant outlet
       (f_chain([(AX-2.2,31.3,-32.0),(AX+2.2,31.3,-32.0)],1.0),.7)]
    for t in(35,145,215,325):b.append((f_chain([c3(29.4,3.3,rad(t)),c3(33.9,2.9,rad(t))],.2),.35))                                  # long ribs
    g=field(b,(13.2,28,-36),(24.2,35.9,-25.6),.12)
    co=np.array((-.894,.045,.447));pi_=np.array((16.3,32.7,-27.2));po=np.array((22.4,31.8,-31.0))
    dr=disc_outline([(0,0,1.25),(1.75,0,.72),(-1.75,0,.72)],24)
    faces=[Z(-28.6,-26.86,AX,31.5,1.12,28),rod(pi_-(0,0,1.5),pi_-(0,0,.16),.95,28),rod(po+co*1.3,po+co*.16,.78,28),
           prism(dr,.8,(AX,31.5,-33.4),(0,0,1),(1,0,0),.06),Y(28.55,29.0,AX,AZ,5.3,72),Y(34.35,35.0,AX,AZ,4.68,72),Y(34.9,35.2,AX,AZ,3.95,48)]
    g=paint(union([g]+faces),'castiron');ex=[]
    ex+=[paint(rev([(4.0,28.62),(5.32,28.62),(5.32,28.74),(4.0,28.74)],(AX,0,AZ),Yv,72),'steel')]
    # casting plug and two core plugs
    ex+=[paint(union([rod(c3(31.9,2.2,rad(200)),c3(31.9,2.95,rad(200)),.62,24),rod(c3(31.9,2.9,rad(200)),c3(31.9,3.2,rad(200)),.4,6)]),'steel')]
    return g,ex
TIN=np.array((AX,37.4,-23.2))                                                                  # turbine inlet flange face
WG=np.array((22.25,0,-31.3))
STUD=((15.55,-27.35),(21.6,-26.95),(15.7,-33.0),(23.0,-33.75))
def turbine():
    n=44;a=[rad(0-325*i/n) for i in range(n+1)];sc=[c3(37.6,3.55-.05*i/n,t) for i,t in enumerate(a)];rr=[2.0-1.0*(i/n) for i in range(n+1)]
    neck=spline([TIN-(0,0,.6),(18.95,37.4,-25.0),(20.9,37.5,-27.3),(22.15,37.6,-29.0),sc[0]],6)
    b=[(f_scroll(sc,rr,(0,1,0),.95),.1),(f_scroll(neck,np.linspace(2.35,2.0,len(neck)),(0,1,0),.95),.7),
       (f_rev([(0,35.0),(4.7,35.0),(4.7,35.7),(4.2,36.3),(3.6,39.2),(3.2,40.4),(3.15,43),(0,43)],(AX,0,AZ),Yv,.05),.7),
       (f_chain([(WG[0]-.4,39.0,WG[2]+.2),(WG[0],41.0,WG[2]),(WG[0],43,WG[2])],[1.5,1.75,1.8]),.9),                                    # wastegate passage
       (f_chain([(22.6,40.9,-32.5),(24.35,40.9,-32.5)],.78),.5)]                                                                      # wastegate shaft boss
    for (x,y,z),d,l in BOSS[1:]:
        p=np.array((x,y,z));d=np.array(d,float);b.append((f_chain([p-d*.2,p-d*l],.72),.55))
    for x,z in STUD:b.append((f_chain([(x,41.6,z),(x,43,z)],.62),.5))
    for t in(205,250):b.append((f_chain([c3(39.0,4.0,rad(t)),c3(42.8,3.35,rad(t))],.22),.45))
    for x in(16.6,20.8):b.append((f_chain([(x,37.4,-24.2),(x+.1,37.5,-26.3)],.25),.6))                                                # webs under the flange
    g=field(b,(12.4,34.5,-37),(25.6,43.6,-23.6),.12)
    g=cut(g,[Y(42.9,46,AX,AZ,12,8),Z(-24.4,-20,AX,37.4,12,8),Y(30,35.0,AX,AZ,12,8)]+[rod(np.array(p),np.array(p)+np.array(d,float)*2,1.6,12) for p,d,l in BOSS[1:]]+[X(24.55,27,40.9,-32.5,1.5)])
    sq=disc_outline([(s*2.62,t*2.62,.9) for s in(-1,1) for t in(-1,1)],24)
    df=disc_outline([(0,0,3.2),(WG[0]-AX,WG[2]-AZ,2.0)],56)
    ef=[prism([(p[0],p[1]) for p in df],.95,(AX,43.6,AZ),(0,-1,0),(1,0,0),.06)]+[Y(42.65,43.6,x,z,.86,28) for x,z in STUD]
    ef+=[hull(Y(42.71,43.54,x,z,.8,20),Y(42.71,43.54,AX+(x-AX)*.5,AZ+(z-AZ)*.5,1.2,20)) for x,z in STUD]
    g=union([g,prism(sq,1.3,TIN,(0,0,-1),(1,0,0),.08)]+ef+[X(24.3,24.75,40.9,-32.5,.66,24),hull(X(23.6,25.3,37.4,-23.95,.72,24),X(20.6,21.2,37.4,-23.95,.72,24),X(21.4,22.0,37.4,-25.0,1.2,24))])
    g=paint(g,'iron');ex=[]
    holes=[paint(union([bend(neck[14::-1],TIN+np.array((0,0,.8)),1.65),Z(-24.0,-22,AX,37.4,1.98,40)]),'iron'),paint(Y(40.6,44,AX,AZ,2.42,48),'iron'),paint(Y(41.2,44,WG[0],WG[2],1.0,32),'iron')]
    holes+=[paint(hull(Y(42.75,44,AX,AZ,2.5,48),Y(42.75,44,WG[0],WG[2],1.35,32)),'castdk'),paint(Y(43.6,45,AX,AZ,9,8),'castdk'),paint(Z(-23.2,-22,AX,37.4,9,8),'castdk')]
    ex.append(paint(ball(neck[13],1.3,16),'bore'));ex.append(seam(sc[2:-3],rr[2:-3],'iron',.95));ex.append(paint(Y(40.45,40.7,AX,AZ,2.5,32),'bore'));ex.append(paint(Y(41.05,41.3,WG[0],WG[2],1.1,24),'bore'))
    # flange bolts from below, studs for the joint pipe
    for s in(-1,1):
        for t in(-1,1):
            x,y=AX+s*2.62,37.4+t*2.62;ex.append(bolt((x,y,-24.5),(0,0,-1),.62));ex.append(paint(Z(-24.6,-23.2,x,y,.42,16),'steel'))
            holes.append(cut(Z(-23.9,-22.9,x,y,.5,18),[Z(-24,-22.8,x,y,.42,16)]))
    studs=[]
    for x,z in STUD:studs+=[paint(Y(42.9,44.2,x,z,.36,14),'steel'),thread((x,44.15,z),(x,45.4,z),.35)]
    
    for p,d,l in BOSS:
        c,f=bore(p,d,.3,1.3);holes.append(c);ex.append(f)
    # turbine wheel, wastegate valve on its seat with the inner arm
    w=[rev([(0,40.4),(.95,40.4),(.72,41.6),(.55,42.15),(.3,42.35),(0,42.38)],(AX,0,AZ),Yv,28)]+blades(10,40.5,42.0,lambda t:.9-.35*t,lambda t:2.28,-.7)+[Y(42.2,42.6,AX,AZ,.34,6)]
    ex.append(paint(union(w),'steel'))
    ex.append(paint(union([Y(42.72,42.98,WG[0],WG[2],1.16,32),Y(42.9,43.25,WG[0],WG[2],.42,20),hull(Y(42.98,43.14,WG[0],WG[2],.42,16),Y(42.98,43.14,WG[0]+.9,WG[2]-.7,.34,16))]),'steel'))
    return g,ex,holes,studs
BOSS=[((25.3,37.4,-23.95),(1,0,0),2.6),((25.65,36.3,-32.4),(1,0,0),3.0),((AX+1.0,38.0,-36.1),(0,0,-1),2.4)]                                 # insulator bolts, turbocharger bracket
def turbo():
    c,ce,cb=compressor();k,ke=centre();t,te,th,ts=turbine()
    core=cut(k,[Y(27,28.55,AX,AZ,9,8)]+[c,cb])
    turb=cut(t,th)
    g=union([core]+[k_-cb for k_ in ke]+[c]+ce+[turb]+te+ts+joint_rings())
    return g
# ---------------- wastegate actuator: canister, bracket, rod with adjuster, lever
CA=np.array((26.2,0,-25.6));CY=8.83                                                               # canister axis, and how far back its front face sits
def actuator():
    ax,az=CA[0],CA[2];g=[];up=(0,CY,0);q0=lambda x,y,z:(ax+x,y+CY,az+z)
    can=[(0,14.85),(.55,14.87),(1.35,15.05),(2.0,15.5),(2.3,16.1),(2.34,16.75),(2.62,16.82),(2.7,16.88),(2.73,16.98),(2.73,17.14),(2.7,17.24),(2.62,17.3),(2.4,17.34),(2.36,18.9),(2.2,19.35),(1.75,19.62),(1.2,19.7),(0,19.7)]
    g.append(paint(rev(can,(ax,CY,az),Yv,64),'zinc'))
    # nipple up to its hose
    g.append(paint(pipe([q0(0,15.3,.3),q0(0,14.35,.9),NIP-ND*.35,NIP+ND*1.0],.42,16),'zinc'));g.append(paint(rod(NIP+ND*.72,NIP+ND*.95,.52,18,.44),'zinc'));nb=paint(rod(NIP+ND*.7,NIP+ND*1.2,.27,16),'bore');g.append(paint(ball(q0(0,15.05,.45),.7,16),'zinc'))
    g.append(paint(union([Y(19.6+CY,20.5+CY,ax,az,.62,24),Y(20.4+CY,20.65+CY,ax,az,.5,20)]),'steel'))
    # stamped bracket: flat plate behind the canister, two bolts into the compressor housing, turned-up edges
    s=.26;y0=28.52;y1=y0+s;pl=[cut(hull(Y(y0,y1,ax,az,2.15,40),*[Y(y0,y1,x,z,.85,24) for x,z in BR]),[Y(20,32,AX,AZ,5.42,72)])]
    (x0,z0),(x1,z1)=BR
    pl.append(hull(Y(y0,y0+.95,x0+.86,z0+.3,.1,10),Y(y0,y0+.95,ax+1.6,az-1.45,.1,10)));pl.append(hull(Y(y0,y0+.95,x1+.35,z1+.8,.1,10),Y(y0,y0+.95,ax-.5,az+2.08,.1,10)))
    g.append(paint(union(pl),'zinc'))
    for x,z in BR:g.append(bolt((x,y1,z),Yv,.5))
    # rod, threaded end, long adjusting nut, jam nuts, eye
    a=np.array((ax,20.6+CY,az));b=PIN-np.array((0,.55,0));d=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a);q=lambda s:a+d*s
    g.append(paint(rod(a-d*.4,q(L-7.2),.27,18),'steel'));g.append(thread(q(L-7.4),q(L-1.0),.27))
    g.append(paint(union([rod(q(L-5.6),q(L-2.7),.5,6),rod(q(L-5.9),q(L-5.55),.44,18),rod(q(L-2.75),q(L-2.4),.44,18)]),'zinc'))
    g+=[paint(rod(q(L-6.55),q(L-6.1),.5,6),'zinc'),paint(rod(q(L-2.1),q(L-1.65),.5,6),'zinc')]
    g.append(paint(cut(union([rod(q(L-1.25),q(L-.3),.34,16),hull(X(PIN[0]-.16,PIN[0]+.16,PIN[1],PIN[2],.56,24),rod(q(L-.5),q(L-.3),.26,12))]),[]),'steel'))
    # lever, shaft end and pins
    sx=24.75;sh=np.array((0,40.9,-32.5));lv=PIN[0]-.46
    g.append(paint(union([hull(X(lv,lv+.28,sh[1],sh[2],.72,24),X(lv,lv+.28,PIN[1],PIN[2],.62,24)),X(24.74,lv+.62,sh[1],sh[2],.4,20),X(lv+.1,lv+.42,sh[1],sh[2],.52,20)]),'steel'))
    g.append(paint(union([X(lv+.05,PIN[0]+.42,PIN[1],PIN[2],.25,16),X(PIN[0]+.18,PIN[0]+.26,PIN[1],PIN[2],.46,20)]),'zinc'))
    return union(g)-nb
NIP=np.array((CA[0],14.2+CY,CA[2]+2.7));ND=-np.array((0,.588,-.809))
PIN=np.array((25.75,40.2,-29.4))
def parts():return [('turbocharger',turbo().translate(tuple(SHIFT)),'castdk'),('wastegate_actuator',actuator().translate(tuple(SHIFT)),'steel')]
if __name__=='__main__':
    for n,g,_ in parts():print(n,g.num_tri(),[round(x,2) for x in g.bounding_box()],[round(s.volume(),3) for s in g.decompose()])
