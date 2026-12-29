def lbolt(p,d,r,sr,L,mt='zinc'):
    "light flange bolt: head on p facing d, shank with a few turns of thread"
    p,d=A(p,float),A(d,float);q=lambda h:p+d*h
    k=max(3,int(L/.45));pr=[(0,-L),(sr*.75,-L),(sr*.98,-L+.1)]+[w for i in range(k) for w in((sr,-L+.12+i*(L-.2)/k),(sr*.84,-L+.12+(i+.5)*(L-.2)/k))]+[(sr,-.02),(0,-.02)]
    return C.paint(C.union([C.rod(q(-.03),q(.2*r),r*1.36,10,r*1.26),C.rod(q(.18*r),q(1.15*r),r,6)-C.rod(q(1.0*r),q(1.4*r),r*.5,6,r*.62),C.rev(pr,p,d,7)]),mt)
sh_=shell
# ---- fasteners of the strip
def washer_screw(p,d,L,r=.17,h=.55,mat_='zinc'):
    p,d=A(p,float),A(d,float);d/=np.linalg.norm(d)
    hd=C.rev([(0,-.02),(h,0),(h,.07),(h*.72,.12),(h*.70,.2),(h*.55,.32),(h*.3,.37),(0,.38)],p,d,16)
    hd=hd-C.union([Bx((-.05,-.2,-.16),(.05,.2,1)),Bx((-.2,-.05,-.16),(.2,.05,1))]).transform(np.c_[C.basis(d),p+d*.38])
    return C.union([C.paint(hd,mat_),C.paint(C.rev([(0,-L),(r*.3,-L+.05)]+[w for i in range(5) for w in((r*(1 if i else .8),-L+.25+i*.25),(r*.78,-L+.37+i*.25))]+[(r*.8,.0),(0,.0)],p,d,8),mat_)])
print('WS',[(round(k.volume(),1),[round(v,1) for v in k.bounding_box()]) for k in ws.decompose()],'sc',sc,'gsc',gsc,'end',path[-1]);sp_=sc+SCd*(.02);ws=max(ws.decompose(),key=lambda k:k.volume())
ws=ws-C.rod(A((sc[0]-1.6,*sc[1:])),A((sc[0]+3,*sc[1:])),.2,12)
def topface(sol,p,d):
    "distance along d at which a ray from far outside first meets the solid at p"
    p,d=A(p,float),A(d,float);r=C.rod(p-d*3,p+d*6,.05,6)^sol;v=np.array(r.to_mesh().vert_properties)[:,:3];return ((v-p)@d).max()
hs=topface(ws,sc+A((0,.32,0)),SCd)
ws=ws-C.rod(sc+SCd*(hs-.12),sc+SCd*(hs+2),.52,18)
add('door_weatherstrip',ws,'rubbersh',ang=45)
SP=sc+SCd*(hs-.12);add('door_weatherstrip_screw',washer_screw(SP,SCd,1.6,.17,.42),'zinc',origin=SP)
cl=A((PX-.32,CL[1],CL[2]));d=A((-1.,0,0))
clip=C.union([C.rev([(0,-.02),(.62,0),(.62,.08),(.5,.14),(.42,.16),(.42,.42),(.36,.48),(0,.48)],cl,d,16),C.rev([(0,.05),(.27,.05),(.27,-.45),(.36,-.62),(.3,-.8),(.2,-1.15),(0,-1.25)],cl,d,10)])-C.union([Bx((-.06,-.3,-.18),(.06,.3,1)),Bx((-.3,-.06,-.18),(.3,.06,1))]).transform(np.c_[C.basis(d),cl+d*.48])
add('door_weatherstrip_clip',clip,'d_nylon',origin=cl)
# ---- hinges: door leaf on the front face, pin, pillar leaf
FY=SHUT_FRONT;AX=A((73.5,87.6));PFY=84.6;bolts=[]
def hinge(name,z,s):
    t=.42;q=lambda pts,b_:C.place(C.cs(pts).offset(-b_,JT.Round,2,8).offset(b_,JT.Round,2,16).extrude(1),(0,0,0),(0,0,1),(1,0,0))
    # door leaf: plate with rounded ends, folded arm to the pin
    pl_=C.place(C.cs(fil([(75.2,z-3.1),(79.0,z-3.1),(79.0,z+3.1),(75.2,z+3.1),(74.3,z+2.0),(74.3,z-2.0)],.8,4)).extrude(t),(0,FY,0),(0,-1,0),(1,0,0))
    def ext(p2,z0,z1):return C.cs(p2).extrude(z1-z0).translate((0,0,z0))
    arm=lambda z0,z1:C.union([ext(fil([(74.0,FY-t),(76.4,FY-t),(76.4,FY-t-.02),(75.4,FY-t-.75),(74.2,87.6-.5),(73.5,87.6-.8),(72.8,87.6),(73.5,88.3)],.12,2),z0,z1),C.Z(z0,z1,*AX,.8,16)])
    door=C.union([pl_,arm(z-2.0,z-.72),arm(z+.72,z+2.0)])
    # pillar leaf: middle knuckle, neck and plate facing the pillar (y forward), two bolts
    pf=PFY;body_=C.union([C.Z(z-.69,z+.69,*AX,.8,16),ext(fil([(73.0,88.15),(74.15,88.0),(74.3,pf+.2),(74.3,pf),(72.7,pf),(72.7,pf+.4)],.1,2),z-.69,z+.69),
        C.place(C.cs(fil([(72.6,z-2.9),(76.0,z-2.9),(76.6,z-2.2),(76.6,z+2.2),(76.0,z+2.9),(72.6,z+2.9)],.6,4)).extrude(t),(0,pf+t,0),(0,-1,0),(1,0,0))])
    # step the neck clear of the door plate and ribs on it
    body_=body_+C.hull(Bx((73.0,pf+.1,z-1.5),(74.2,pf+.45,z+1.5)),Bx((73.1,pf+1.3,z-.69),(74.1,pf+1.35,z+.69)))
    pin=C.union([C.Z(z-2.35,z+2.35,*AX,.34,12),C.Z(z+2.0,z+2.3,*AX,.55,14,.48),C.Z(z-2.3,z-2.0,*AX,.48,14,.55)]);C.paint(pin,'zinc')
    c=[C.Y(FY-1,FY+1,77.2,z+e,.36,12) for e in(-2.1,2.1)]+[C.Y(pf-1,pf+1,75.55,z+e,.36,12) for e in(-1.75,1.75)]
    g=C.union([C.cut(C.union([door,body_]),c+[C.Z(z-3,z+3,*AX,.34,12)]),pin])
    add(name,g,'d_inner',origin=(AX[0],AX[1],z))
    for e in(-2.1,2.1):
        p=A((77.2,FY-t,z+e));bolts.append(lbolt(p,(0,-1,0),.52,.33,1.9))
    for e in(-1.75,1.75):
        p=A((75.55,pf+t,z+e));bolts.append(lbolt(p,(0,1,0),.52,.33,1.6))
hinge('door_hinge_upper',HY[0],1);hinge('door_hinge_lower',HY[1],-1)
add('door_hinge_bolts',C.union(bolts),'zinc')
# ---- stay
cx,cz=CK
hou=C.place(C.cs(fil([(cx-1.0,cz-2.45),(cx+1.0,cz-2.45),(cx+1.0,cz+2.45),(cx-1.0,cz+2.45)],.35,3)).extrude(.24),(0,FY-.0,0),(0,-1,0),(1,0,0))      # plate on the outside of the front face
box=C.hull(Bx((cx-.72,FY-.02,cz-1.22),(cx+.72,FY+2.3,cz+1.22)),Bx((cx-.55,FY,cz-1.05),(cx+.55,FY+2.6,cz+1.05)))
def arm_(y):u=(y-84.2)/17.6;return cx-1.1*(u-.3)**2+.05
SP_=PFY+1.05;ys=[SP_,86.6,88,90,92,94,96,98,100,101.6];hw=[.62,.62,.62,.62,.7,.62,.62,.74,.62,.62]
arm=C.loft([[(arm_(y)-.17,y,cz-h),(arm_(y)+.17,y,cz-h),(arm_(y)+.17,y,cz+h),(arm_(y)-.17,y,cz+h)] for y,h in zip(ys,hw)])
stop=C.hull(Bx((arm_(101.2)-.55,100.9,cz-1.0),(arm_(101.2)+.55,101.6,cz+1.0)),Bx((arm_(101.2)-.35,100.7,cz-.8),(arm_(101.2)+.35,101.8,cz+.8)));C.paint(stop,'rubber')
br=C.union([Bx((cx-.75,PFY,cz-1.9),(cx+.75,PFY+.25,cz+1.9)),Bx((cx-.6,PFY+.2,cz+.66),(cx+.6,PFY+1.65,cz+.9)),Bx((cx-.6,PFY+.2,cz-.9),(cx+.6,PFY+1.65,cz-.66))])
pn=C.union([C.Z(cz-1.05,cz+1.05,arm_(SP_),SP_,.22,14),C.Z(cz+.9,cz+1.1,arm_(SP_),SP_,.36,16)]);C.paint(pn,'zinc')
eye=C.Z(cz-.62,cz+.62,arm_(SP_),SP_,.42,18)
slot=C.hull(*[M.cube((.44,.1,1.5),True).translate((arm_(y)+0*y,y,cz)) for y in(89.2,92.3)])
ck=C.cut(C.union([hou,box]),[slot]+[C.Y(FY-1,FY+1,cx,cz+e,.3,10) for e in(-1.85,1.85)])
ck=C.union([ck,arm,eye]);ck=C.union([C.cut(C.union([ck,br]),[C.Y(PFY-1,PFY+.6,cx,cz+e,.3,10) for e in(-1.45,1.45)]),stop,pn])
add('door_check',ck,'d_inner',origin=(arm_(SP_),SP_,cz))
bb=[]
for e in(-1.85,1.85):p=A((cx,FY-.24,cz+e));bb.append(lbolt(p,(0,-1,0),.4,.28,1.5))
for e in(-1.45,1.45):p=A((cx,PFY+.25,cz+e));bb.append(lbolt(p,(0,1,0),.36,.28,1.4))
add('door_check_bolts',C.union(bb),'zinc')
# ---- grommet and harness
gxx,gz=GR
pr=[(0,-3.9),(.62,-3.9),(.86,-3.75),(.92,-3.4),(.72,-3.2),(.98,-2.9),(.76,-2.6),(1.06,-2.3),(.84,-2.0),(1.16,-1.7),(.98,-1.4),(1.3,-1.1),(1.55,-.7),(1.95,-.32),(2.0,-.05),(1.9,0),(1.42,0),(1.42,.16),(1.72,.2),(1.5,.62),(1.25,.72),(.72,.75),(.72,.95),(0,.95)]
gr=C.rev(pr,(gxx,FY,gz),(0,1,0),16)
lo_=C.rod((gxx,FY-7.4,gz),(gxx,FY-3,gz),.5,14);C.paint(lo_,'loom')                         # runs on into the pillar
hi=C.pipe([(gxx,FY+.7,gz),(gxx,FY+1.6,gz),(gxx-.4,FY+2.8,gz+.7),(gxx-.9,FY+3.5,gz+2.0),(gxx-1.1,FY+3.8,gz+3.4)],.5,10,2);C.paint(hi,'loom')      # ends inside the tape of door_harness
add('door_grommet',C.union([gr,lo_,hi]),'rubbersh',ang=40,origin=(gxx,FY,gz))

# ---- strip of the body's front pillar: hat-section sheet, closed by a plate at the back, weld nuts behind the bolts
PT=.16;PB=80.0;Z0,Z1=-41.2,-9.4
hat=fil([(69.4,PB),(70.9,PB),(71.3,PFY),(79.2,PFY),(79.3,PB)],[0,.45,.7,.7,0],3)
lo2=XS([[(a_,b_) for a_,b_ in np.vstack([hat,[(79.3,PB-5),(69.4,PB-5)]])]]);lo2=lo2 if not lo2.is_empty() else C.cs(np.vstack([hat,[(79.3,PB-5),(69.4,PB-5)]]))
sec=(lo2-lo2.offset(-PT,JT.Round,2,24))^XS([[(69.4,PB-PT-.01),(79.3,PB-PT-.01),(79.3,90),(69.4,90)]])
back=XS([[(69.4,PB-2*PT),(79.3,PB-2*PT),(79.3,PB-PT),(69.4,PB-PT)]])
pil=(sec+back).extrude(Z1-Z0).translate((0,0,Z0))
bh=[(75.55,z+e,.36) for z in HY for e in(-1.75,1.75)]+[(cx,cz+e,.3) for e in(-1.45,1.45)]
pil=C.union([pil]+[C.rod((x,PFY-PT+.02,z),(x,PFY-PT-.5,z),r*1.85,6) for x,z,r in bh])
pil=C.cut(pil,[C.Y(PFY-1.2,PFY+1,x,z,r,10) for x,z,r in bh]+[C.Y(PFY-1,PFY+1,gxx,gz,1.0,12)]+[C.Y(PB-1,PB+.5,75.9,z,2.6,18) for z in HY])      # access holes in the closing plate, behind the hinge nuts
pil=pil.warp_batch(lambda v:np.c_[v[:,0]-np.clip((v[:,0]-77.4)/1.8,0,1)*np.clip((v[:,2]+15)/5,0,1)*.7,v[:,1:]])      # stays 1.5 cm inside the fender
C.paint(pil,'d_paint')
pg=C.rev([(.48,-.62),(1.1,-.5),(1.22,-PT),(.99,-PT),(.99,0),(1.4,0),(1.4,.14),(.95,.36),(.48,.4)],(gxx,PFY,gz),(0,1,0),12);C.paint(pg,'rubbersh')
