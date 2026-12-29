"""Propeller shaft with both universal joints, its flange bolts, the gearbox's rear oil seal, and the driver's side rear drive shaft with boots, clamps and ABS ring.
Manual 533794967 / 533696253 (propeller shaft, 4 bolts, lock washers, nuts), 531431018 (outer joint: order of stub, tooth ring, bell, boot, folded band clamps), 528587353 (clip on the inner stub), photos ref/shafts.jpg, ref/underbody.jpg (green joint housings)."""
from ch import *
import json,numpy as np,manifold3d as m3
from csg import paint,union,cut,rod,rev,prism,cs,place,ball,field,f_prism,f_rev,f_chain,make
mat('shaft_black',(42,43,45),.4,.35,'cast',.08,uvs=.2,coat=.15);mat('shaft_forge',(74,72,70),.52,.5,'cast',.4,uvs=.35);mat('shaft_mach',(176,175,171),.27,.94,'cast',.04,uvs=.5);mat('shaft_weld',(104,101,96),.45,.65,'cast',.3,uvs=.5)
mat('shaft_cup',(128,126,122),.34,.85,'cast',.05,uvs=.5);mat('shaft_clip',(58,57,56),.4,.75);mat('shaft_green',(52,112,86),.45,.1,'cast',.12,uvs=.25,coat=.3);mat('shaft_boot',(30,31,33),.5,0,'rubber',.3,uvs=.25)
mat('shaft_band',(168,167,162),.3,.9,'cast',.05,uvs=.5);mat('shaft_tooth',(120,117,112),.42,.8,'cast',.2,uvs=.4);mat('shaft_race',(150,149,146),.22,.95)
A=lambda *v:np.array(v,float)
unit=lambda v:v/np.linalg.norm(v)
G,P,S,H,DI=hp.GBX,hp.PROP,hp.SHAFT,hp.RH,hp.DIFF
PF,PR=A(*P['front']),A(*P['rear']);D=unit(PR-PF);YY=A(0,1,0);FY=P['flange_y'];TR=P['tube_r']
C0=A(0,S['y'],S['z']);AX=A(1,0,0)
CIRC=m3.CrossSection.circle
def rings(pts,step=2.6,e=.006):
    """extra rings along long cylinders (even shading triangles); every other one a hair smaller so that they survive"""
    o=[]
    for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
        o.append((a,b));n=int(abs(d-b)/step)+1
        if a>.3 and abs(a-c)<.02 and n>1:o+=[(a+(c-a)*i/n-(e if i%2 else 0),b+(d-b)*i/n) for i in range(1,n)]
    return o
def gear(T,r0,r1,a=.25,b=.41):
    """outline with T teeth: crest r1 half width a, root r0 from b on (in tooth pitches)"""
    return[(r*math.cos(2*math.pi*(i+u)/T),r*math.sin(2*math.pi*(i+u)/T)) for i in range(T) for u,r in((-a,r1),(a,r1),(b,r0),(1-b,r0))]
def ringof(pts,name):return paint(pts,name)
# ================================================================ universal joints
EI,EO,ER,CR=2.0,3.5,1.75,1.2                          # fork: inner face, outer face, eye radius, bearing cup radius
def fork(c,w,u,base,rw=1.72,blend=.9,lo=1.95):
    """forged fork: joint middle c, w from the joint to its root, u through the cups; base = (radius, w) outline of the root"""
    v=np.cross(w,u);O=[(ER*math.sin(t),-ER*math.cos(t)) for t in np.linspace(-math.pi/2,math.pi/2,15)]
    O=O+[(rw,3.2),(-rw,3.2)]                                    # (v, w)
    it=[(f_rev([(r if r else -1,h) for r,h in base],c,w,.0),0)]
    for s in(1,-1):it.append((f_prism([(a,b*s) for a,b in O],EO+.25-lo,c+u*s*lo,u*s,v,.22),blend))
    q=max(b for a,b in base);cor=[c+u*a+v*b+w*d for a in(-4.2,4.2) for b in(-4.2,4.2) for d in(-2.2,q+.3)]
    g=field(it,np.min(cor,0),np.max(cor,0),.14,.03)
    g=g^rev([(0,-2.1),(3.62,-2.1),(3.75,-1.9),(3.75,1.2),(3.6,1.75),(3.22,2.75),(3.22,q+.05),(0,q+.05)],c,w,48)
    k=[csg.hull(rod(c+w*.2-v*5,c+w*.2+v*5,EI,28),rod(c-w*4-v*5,c-w*4+v*5,EI,28))]
    for s in(1,-1):
        k+=[rod(c+u*s*EO,c+u*s*5,2.6,28),rod(c+u*s*1.5,c+u*s*4,CR,20),rod(c+u*s*(EO-.1),c+u*s*(EO+.02),CR,20,CR+.12)]
    return paint(cut(g,k),'shaft_forge')
def cclip(c,d,up):
    """snap ring with two eyes, in the eye of the fork outside the cup"""
    t=np.radians(np.linspace(18,342,16));o=[(1.23*math.cos(a),1.23*math.sin(a)) for a in t]+[(.99*math.cos(a),.99*math.sin(a)) for a in t[::-1]]
    e=[(.93*math.cos(a),.93*math.sin(a)) for a in np.radians([24,-24])]
    s=m3.CrossSection.batch_boolean([cs(o)]+[CIRC(.19,8).translate(q) for q in e],m3.OpType.Add)-m3.CrossSection.batch_boolean([CIRC(.075,6).translate(q) for q in e],m3.OpType.Add)
    return paint(place(s.extrude(.12),c,d,up),'shaft_clip')
def cross(c,u1,u2):
    n=unit(np.cross(u1,u2));o=[paint(union([ball(c,1.18,10),rod(c-n*.95,c+n*.95,.8,10)]),'shaft_forge')]
    for u in(u1,-u1,u2,-u2):
        o.append(paint(rod(c+u*.6,c+u*1.7,.98,10,.86),'shaft_forge'))
        o.append(paint(rev([(0,1.62),(1.0,1.62),(1.1,1.7),(1.12,1.96),(0,1.96)],c,u,12),'bushrub'))                # dust seal at the open end of the cup
        o.append(paint(rev([(0,1.9),(CR+.004,1.9),(CR+.004,3.02),(CR-.06,3.08),(.62,3.08),(.5,3.04),(0,3.04)],c,u,20),'shaft_cup'))
        o.append(cclip(c+u*3.07,u,n))
    return union(o)
def weld(c,d,r,h=.3,w=.36,k=26):
    """circular weld bead with the ripples of the pass"""
    R=csg.basis(d);rg=[]
    prof=[(-.1,-w),(.6*h,-.65*w),(h,0),(.6*h,.65*w),(-.1,w)]
    v=[];f=[];n=len(prof);N=k*2
    for i in range(N):
        a=2*math.pi*i/N;z=(1,.86)[i%2];e=A(math.cos(a),math.sin(a),0)
        for a_,b in prof:v.append(c+R@(e*(r+(a_*z if a_>0 else a_))+A(0,0,b+(.03 if i%2 and a_>0 else 0))))
    for i in range(N):
        for j in range(n):
            p,q=i*n+j,i*n+(j+1)%n;s,t=((i+1)%N)*n+j,((i+1)%N)*n+(j+1)%n;f+=[(p,q,t),(p,t,s)]
    v=np.array(v);f=np.array(f)
    if (np.cross(v[f[:,1]]-c,v[f[:,2]]-c)*(v[f[:,0]]-c)).sum()<0:f=f[:,::-1]
    g=csg.M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return paint(g,'shaft_weld')
Z0=A(0,0,1);XT=unit(np.cross(D,Z0))                                # slip yoke and flange yoke have their cups upright, both forks of the tube across: all in phase
# ---- slip yoke: machined tail in the gearbox, open in front, splined inside for the output shaft
gy=G['tail'][1];y0=gy-7.0;w0=PF[1]-y0;YR=1.75;W=-YY
slip=fork(PF,W,Z0,[(0,2.5),(2.75,2.5),(2.95,3.1),(2.75,3.9),(2.2,4.9),(1.95,5.7),(1.95,6.3),(0,6.3)])
q=PF[1]-gy                                                          # gearbox face, seen from the joint
tail=paint(rev([(0,6.0),(1.99,6.0),(1.99,6.55),(1.94,6.62),(YR+.05,6.68),(YR,6.76),(YR,w0-.18),(YR-.14,w0),(0,w0)],PF,W,36),'shaft_mach')
hole=[paint(prism(gear(20,1.12,1.24),2.9,A(PF[0],y0-.1,PF[2]),YY,Z0),'shaft_mach'),rod((PF[0],y0-.1,PF[2]),(PF[0],y0+.55,PF[2]),1.34,24),rod((PF[0],y0+.5,PF[2]),(PF[0],y0+.7,PF[2]),1.34,24,1.12)]
slip=cut(union([slip,tail]),hole)
# ---- tube with a fork welded in at each end
def tubefork(c,w):
    f=fork(c,w,XT,[(0,2.5),(2.95,2.5),(TR-.06,3.0),(TR-.06,4.3),(0,4.3)]);return f
WL=4.05
tb=paint(rev(rings([(0,0),(TR-.05,0),(TR,.06),(TR,np.linalg.norm(PR-PF)-2*WL-.06),(TR-.05,np.linalg.norm(PR-PF)-2*WL),(0,np.linalg.norm(PR-PF)-2*WL)]),PF+D*WL,D,36),'shaft_black')
# balance weight: curved plate held by two projection welds
bw=PR-D*(WL+5.2);sd=unit(A(.55,0,-.83)-D*(A(.55,0,-.83)@D));sv=np.cross(D,sd)
pl=rev([(TR-.03,-1.5),(TR+.14,-1.5),(TR+.17,-1.45),(TR+.17,1.45),(TR+.14,1.5),(TR-.03,1.5)],bw,D,36)^csg.place(cs(rrect(2.5,2.9,.45,4)).extrude(3),bw+sd*2,sd,sv)
dots=[rod(bw+D*k+sd*(TR+.1),bw+D*k+sd*(TR+.24),.36,14,.24) for k in(-.75,.75)]
# ---- rear flange yoke, face on the companion flange
wf=FY-PR[1];TF=.85;er=.85;pc=P['pcd']/2;BA=[45,135,225,315];CF=A(P['rear'][0],FY,DI['pinion'][1])
pos=lambda a,y=FY:A(CF[0]+pc*math.cos(math.radians(a)),y,CF[2]+pc*math.sin(math.radians(a)))
fl=fork(PR,YY,Z0,[(0,2.5),(2.6,2.5),(2.75,3.2),(2.75,wf-.35),(0,wf-.35)],1.4,.6)
sec=[CIRC(3.0,40)]
for a in BA:
    t=math.radians(a);sec.append(m3.CrossSection.batch_hull([CIRC(1.5,20).translate((1.2*math.cos(t),1.2*math.sin(t))),CIRC(er,16).translate((pc*math.cos(t),pc*math.sin(t)))]))
sec=m3.CrossSection.batch_boolean(sec,m3.OpType.Add).offset(.55,m3.JoinType.Round,2,20).offset(-.55,m3.JoinType.Round,2,20).simplify(.012)
pt=lambda s,h,y:place(s.extrude(h),(CF[0],y,CF[2]),YY,Z0)
plate=[pt(sec.offset(-.06,m3.JoinType.Round,2,20),.07,FY-TF),pt(sec,TF-.12,FY-TF+.06),pt(sec.offset(-.05,m3.JoinType.Round,2,20),.07,FY-.07)]
fl=union([fl,paint(union(plate),'shaft_forge')])
k=[rod(pos(a,FY-TF),pos(a,FY-TF-3.4),.86,20) for a in BA]+[rod(pos(a,FY-3),pos(a,FY+1),P['bolt']/2,18) for a in BA]+[rev([(0,.5),(2.3,.5),(2.3,0),(2.2,-.1),(2.2,-1.2),(1.9,-1.5),(0,-1.5)],CF,YY,32)]
fl=fl^csg.Y(200,FY,CF[0],CF[2],9,8)
fl=cut(fl,[paint(z,'shaft_forge') for z in k[:4]]+[paint(z,'shaft_mach') for z in k[4:]])
g=union([union([slip,cross(PF,Z0,XT),tubefork(PF,D),weld(PF+D*WL,D,TR-.02)]).simplify(.028),tb,paint(pl,'shaft_weld'),paint(union(dots),'shaft_weld'),union([weld(PR-D*WL,D,TR-.02),tubefork(PR,-D),cross(PR,Z0,XT),fl]).simplify(.028)])
make('propeller_shaft',g,'shaft_black',col,MATS)
# ---- bolts from behind the companion flange, spring lock washer and nut in front of the flange yoke
TC=.9                                                              # thickness of the companion flange's edge (c_diff.py)
o=[];br=P['bolt']/2
for i,a in enumerate(BA):
    y=FY-TF;p=lambda h:pos(a,h)
    f=1.25/2/math.cos(math.pi/6)
    hexa=lambda lo,hi:rod(p(lo),p(hi),f,6)^rev([(0,lo),(f*.9,lo),(f*1.01,lo+.09),(f*1.01,hi-.09),(f*.9,hi),(0,hi)],p(0),YY,12)
    b=[paint(hexa(FY+TC,FY+TC+.52),'zinc'),paint(rod(p(y-.5),p(FY+TC+.1),br,10),'zinc'),csg.thread(p(y-.4),p(y-1.22),br,.16,'zinc',10)]
    w=rod(p(y),p(y-.2),.68,16)-rod(p(y+.1),p(y-.3),br-.02,8);sl=pos(a,y-.1);t=unit(p(0)-CF*A(1,0,1))
    w=cut(w,[csg.hull(*[ball(sl+t*r+YY*h+np.cross(t,YY)*(h*.7+e),.02,4) for r in(.45,.8) for h in(-.14,.14) for e in(-.035,.035)])])
    b+=[paint(w,'shaft_clip'),paint(hexa(y-.2-.7,y-.2),'zinc')]
    o.append(union(b))
make('propeller_shaft_bolts',union(o).simplify(.004),'zinc',col,MATS)
# ---- the gearbox's rear oil seal: steel case pressed into the bore, lip on the yoke's tail
T=A(*G['tail']);Br=G['bore_r'];e=lambda pts,n:paint(rev(pts,T,YY,24),n)
case=e([(Br-.16,-.9),(Br-.05,-.9),(Br,-.8),(Br,0),(Br+.22,0),(Br+.22,.1),(Br+.17,.13),(Br-.2,.13),(Br-.28,-.12),(2.15,-.12),(2.15,-.24),(Br-.16,-.24)],'shaft_clip')
lip=e([(2.3,-.26),(2.3,.0),(2.02,-.02),(1.9,.16),(1.8,.2),(YR,.14),(1.88,-.2),(YR,-.52),(1.84,-.7),(2.06,-.72),(2.06,-.26)],'bushrub')
make('gearbox_rear_seal',union([case,lip]),'shaft_clip',col,MATS)
# ================================================================ rear drive shaft, driver's side
R=lambda pts,n=64:rev(rings(pts),(0,C0[1],C0[2]),AX,n)
px=lambda r,deg,x:A(x,C0[1]+r*math.cos(math.radians(deg)),C0[2]+r*math.sin(math.radians(deg)))
flat=lambda o,x,h,bev=0:prism(o,h,(x,C0[1],C0[2]),AX,YY,bev)
i0,i1=S['inner_x'];o0,o1=S['outer_x'];IR,OR,BR=S['inner_r'],S['outer_r'],S['bar_r'];r0,r1=S['ring_x'];SX=S['shoulder_x']
GO,GI=OR-.40,IR-.38;RS=OR-.40                                       # boot grooves of outer and inner housing, seat of the tooth ring
bore_=lambda rim,s,n=24:R(sorted([(4.0,rim-s*.3),(4.0,rim),(3.72,rim+s*.28),(3.72,rim+s*4.1),(3.0,rim+s*4.6),(0,rim+s*4.6),(0,rim-s*.3)],key=lambda q:0),n)
def guts(rim,s):
    """inner race, cage and six balls inside a housing whose open end is at x = rim, inside towards s"""
    c=rim+s*1.95;t=lambda pts:R([(r,rim+s*h) for r,h in pts],24);o=[]
    o.append(paint(t([(0,.95),(2.3,.95),(2.62,1.25),(2.62,3.0),(0,3.0)]),'shaft_race'))
    o.append(paint(t([(2.95,.72),(3.4,.72),(3.6,.95),(3.68,1.3),(3.68,3.1),(2.95,3.1)]),'shaft_cup'))
    for i in range(6):o.append(paint(ball(px(3.0,30+60*i,c),.93,10),'shaft_race'))
    o.append(paint(t([(0,.55),(1.52,.55),(1.52,1.0),(0,1.0)]),'shaft_mach'))
    return o
def tracks(rim,s):return[rod(px(3.0,30+60*i,rim-s*.2),px(3.0,30+60*i,rim+s*3.4),.90,10) for i in range(6)]
# ---- inner double offset joint
NB=36                                                               # facets of housings, boots and big clamps: the same, so that they fit
sx=DI['side_x'];st=[]
inn=R([(0,i0+.25),(3.3,i0+.25),(3.4,i0+.33),(3.42,i0+.72),(3.62,i0+.95),(4.12,i0+1.2),(4.45,i0+1.6),(IR,i0+2.2),(IR,i1-3.05),(IR-.1,i1-2.85),(IR-.1,i1-2.72),(GI,i1-2.6),(GI,i1-.7),(GI+.12,i1-.62),(GI+.12,i1-.12),(GI,i1),(0,i1)],NB)
inn=paint(inn,'shaft_green')
inn=cut(inn,[paint(union([bore_(i1,-1)]+tracks(i1,-1)),'shaft_mach')])
JR=DI['seal_r']                                                           # journal the differential's oil seal runs on
st=[paint(R([(0,sx-2.75),(1.5,sx-2.75),(1.62,sx-2.65),(1.62,sx-2.2),(1.8,sx-2.0),(JR-.35,sx-1.9),(JR-.1,sx-1.78),(JR,sx-1.6),(JR,sx+.12),(JR+.14,sx+.27),(0,sx+.27)],36),'shaft_mach'),
    paint(R([(0,sx-5.35),(1.2,sx-5.35),(1.3,sx-5.22),(1.3,sx-2.6),(0,sx-2.6)],24),'shaft_mach')]
tooth=flat(gear(20,1.28,1.43),sx-4.75,1.8)^R([(0,sx-4.8),(1.28,sx-4.8),(1.45,sx-4.6),(1.45,sx-2.95),(1.27,sx-2.75),(0,sx-2.75)],24)
clipr=R([(1.1,sx-5.06),(1.37,sx-5.06),(1.40,sx-5.0),(1.40,sx-4.96),(1.37,sx-4.9),(1.1,sx-4.9)],24)-csg.hull(*[ball(px(r,-90+w,x),.02,4) for r in(1.0,1.6) for w in(-9,9) for x in(sx-5.3,sx-4.84)])
st+=[paint(tooth,'shaft_mach'),paint(clipr,'shaft_clip')]
# wire clip that keeps the balls in the housing (inside, seen with the boot off)
keep=paint(R([(3.5,i1-.52),(3.74,i1-.52),(3.74,i1-.38),(3.5,i1-.38)],24),'shaft_clip')
# ---- shaft with the beads the boots sit on
L1,L2=7.05,8.35                                                     # middles of the small boot ends, from the rims
b1,b2=i1+L1,o0-L2
bar=[(0,i1-1.1),(1.28,i1-1.1),(1.28,i1+.5),(BR,i1+.7)]
for b in(b1,b2):bar+=[(BR,b-.92),(BR+.07,b-.86),(BR+.07,b-.78),(BR,b-.72)] if b==b2 else [(BR,b+.72),(BR+.07,b+.78),(BR+.07,b+.86),(BR,b+.92)]
bar=paint(R(bar+[(BR,o0-.7),(1.28,o0-.5),(1.28,o0+1.1),(0,o0+1.1)],20),'shaft_black')
# ---- outer ball joint: bell, tooth ring seat, shoulder, splined stub, thread
bell=R([(0,o0),(GO,o0),(GO+.12,o0+.12),(GO+.12,o0+.62),(GO,o0+.7),(GO,o0+2.6),(OR-.1,o0+2.72),(OR-.1,o0+2.85),(OR,o0+3.0),(OR,o0+6.5),(OR-.06,o0+6.7),(OR-.1,r0-.08),(OR-.16,r0),(0,r0)],NB)
bell=cut(paint(bell,'shaft_green'),[paint(union([bore_(o0,1)]+tracks(o0,1)),'shaft_mach')])
back=paint(R([(0,r0-.05),(RS,r0-.05),(RS,r1),(RS-.1,r1+.1),(3.0,r1+.18),(2.35,r1+.22),(2.12,r1+.34),(2.0,r1+.55),(2.0,SX-.12),(1.9,SX),(1.5,SX),(1.36,SX+.06),(1.26,SX+.2),(1.26,SX+.5),(0,SX+.5)],44),'shaft_mach')
SEAT=H['hub_face']-.3;TE=S['thread_end'];sr=H['shaft_r']
spl=flat(gear(22,sr-.02,sr+.12,.25,.41),SX+.3,SEAT-SX-.75)^R([(0,SX+.3),(sr-.02,SX+.3),(sr+.13,SX+.5),(sr+.13,SEAT-.62),(sr-.03,SEAT-.45),(0,SEAT-.45)],44)
s=(TE-.18-.1-SEAT-.14)/6;th=[(0,SEAT-.55),(sr-.12,SEAT-.55),(sr-.12,SEAT-.2)]
for i in range(-1,7):
    x=SEAT+.14+s*i;th+=[(sr+.045,x),(sr-.12,x+.5*s)]
th=[q for q in th if q[1]<=TE-.1]+[(sr-.16,TE),(0,TE)]
stub=cut(union([paint(spl,'shaft_mach'),paint(R(th,18),'shaft_mach')]),[
    csg.hull(*[ball(px(1.42,70,x),.30,12) for x in(76.52,TE+.6)]),                                     # keyway the locknut's collar is staked into
    rod(px(0,0,TE-.75),px(0,0,TE+.02),.1,16,.42)])
g=union([inn,keep,*st,*guts(i1,-1),bar,*guts(o0,1),bell,back,stub])
make('rear_drive_shaft',g.simplify(.004),'shaft_black',col,MATS)
# ---- ABS tooth ring, pressed on the bell from the hub side
rr=S['ring_r'];NT=44;ro=paint(flat(gear(NT,rr-.34,rr,.23,.31),r0,r1-r0)-R([(0,r0-1),(RS,r0-1),(RS,r1+1),(0,r1+1)],44),'shaft_tooth')
make('rear_drive_shaft_abs_ring',ro,'shaft_tooth',col,MATS)
# ================================================================ boots and clamps
CW,CT=.74,.09                                                       # clamp width and band thickness
def boot(rim,s,gr,F,L):
    """s = direction from the housing's rim to the shaft's middle; F = crests and valleys (distance from the rim, outer radius)"""
    w=.23;h=CW/2+.12;cuff=lambda r,c:[(r+.34,c-h-.2),(r+.44,c-h-.1),(r+.42,c-h),(r+.33,c-h),(r+.33,c+h),(r+.42,c+h),(r+.44,c+h+.1)]
    B=-1.8;out=[(gr,B-h-.2)]+cuff(gr,B)
    for (a,ra),(b,rb) in zip(F[:-1],F[1:]):
        for t in(0,.28,.7):out.append((ra+(rb-ra)*(.5-.5*math.cos(math.pi*t))**.9 if t else ra,a+(b-a)*t))
    out.append(F[-1][::-1]);c=cuff(BR,L);out+=[c[0]]+c[1:]+[(BR+.36,L+h+.2),(BR,L+h+.2)]
    inn_=[(BR,L-h-.25)]+[(r-w-(.06 if i%2 else 0),a) for i,(a,r) in enumerate(F) if i%2==0 or i==1][::-1]
    inn_=[q for q in inn_ if q[1]<L-h-.3 or q[0]==BR]+[(gr+.2,-.80),(gr,-.96)]
    return paint(R([(r,rim+s*d) for r,d in out+inn_],NB),'shaft_boot')
FO=[(-.75,GO+.42),(.12,4.98),(1.12,3.85),(2.0,4.72),(2.9,3.3),(3.72,4.15),(4.52,2.75),(5.25,3.5),(5.98,2.3),(6.62,2.9),(7.28,1.88)]
FI=[(-.75,GI+.42),(.12,4.85),(1.2,3.65),(2.15,4.4),(3.05,2.95),(3.9,3.6),(4.7,2.3),(5.38,2.85),(5.98,1.88)]
make('rear_drive_shaft_boots',union([boot(i1,1,GI,FI,L1),boot(o0,-1,GO,FO,L2)]),'shaft_boot',col,MATS)
pt3=lambda p:csg.M.cube((.002,)*3).translate(tuple(p))
def clamp(x,r,deg):
    """band clamp: end pulled through, folded back over itself and held by two bent-over ears"""
    ln=min(1.7,r*1.15);k=lambda q:q/r;P_=lambda R_,l:((R_)*math.cos(k(l)),(R_)*math.sin(k(l)));t=CT
    a=np.linspace(0,2*math.pi,NB if r>3 else 20,False);sec=cs([((r+t)*math.cos(q),(r+t)*math.sin(q)) for q in a])-cs([(r*math.cos(q),r*math.sin(q)) for q in a])
    e=.012;ls=np.linspace(-.35*ln,ln,8);lay=cs([P_(r+t-.02,l) for l in ls]+[P_(r+2*t,l) for l in ls[::-1]])
    lb=np.linspace(.2*ln,ln,6);lay2=cs([P_(r+2*t+.015,l) for l in lb]+[P_(r+3*t+.015,l) for l in lb[::-1]])
    lc=P_(r+2*t+.005,ln)
    sec=m3.CrossSection.batch_boolean([sec,lay,lay2,CIRC(1.15*t,8).translate(lc)],m3.OpType.Add)
    d=px(1,deg,0)-A(0,C0[1],C0[2]);g=[place(sec.extrude(CW),A(x-CW/2,C0[1],C0[2]),AX,d)]
    R3=csg.basis(AX,d);w=.34
    m_=lambda u,v,z:A(x,C0[1],C0[2])+R3@A(u,v,z)
    lm=.48*ln;am=k(lm);ur=A(math.cos(am),math.sin(am),0);ut=A(-math.sin(am),math.cos(am),0)
    for s_ in(1,-1):                                                # ear: stands up at the band's edge, bent over the folded end
        def q(rad,l,z):v=ur*rad+ut*l;return m_(v[0],v[1],z)
        z0,z1=s_*(CW/2-.02),s_*(CW/2+.075);top=r+3*t+.02
        g.append(csg.hull(*[pt3(q(a_,b,z)) for a_ in(r+.03,top+.04) for b in(-w/2,w/2) for z in(z0,z1)]))
        g.append(csg.hull(*[pt3(q(a_,b*c_,z)) for a_,z in((top-.02,z1),(top+.07,z1-.03*s_),(top-.02,s_*.08),(top+.045,s_*.08)) for c_ in(1 if abs(z)>.2 else .72,) for b in(-w/2,w/2)]))
    return paint(union(g),'shaft_band')
CL=[(i1-1.8,GI+.33,250),(b1,BR+.33,250),(b2,BR+.33,235),(o0+1.8,GO+.33,235)]
make('rear_drive_shaft_clamps',union([clamp(*c) for c in CL]),'shaft_band',col,MATS)
# ================================================================ joints
def J(a,b,t,at,d,size,src,by):return dict(a=a,b=b,type=t,at=[round(float(v),3) for v in at],dir=[float(v) for v in d],size=round(float(size),3),src=src,by=by)
m1='manual 533794967';m2='manual 531431018'
json.dump({'gearbox_rear_seal.gearbox':J('gearbox','gearbox_rear_seal','plug',T,[0,1,0],2*Br,'estimate','itself'),
 'propeller_shaft.gearbox':J('gearbox','propeller_shaft','plug',T,[0,1,0],2*YR,m1,'itself'),
 'propeller_shaft.flange':J('differential_flange','propeller_shaft','face',CF,[0,-1,0],2*P['flange_r'],m1,['propeller_shaft_bolts']),
 'propeller_shaft_bolts.flange':J('differential_flange','propeller_shaft_bolts','thread',pos(45),[0,-1,0],P['bolt'],m1,'itself'),
 'rear_drive_shaft.differential':J('differential','rear_drive_shaft','plug',(sx,C0[1],C0[2]),[1,0,0],2*JR,'manual 528587353','itself'),
 'rear_drive_shaft.hub':J('rear_hub','rear_drive_shaft','plug',(SX,C0[1],C0[2]),[-1,0,0],2*sr,m2,['rear_hub_locknut']),
 'rear_drive_shaft_boots.outer':J('rear_drive_shaft','rear_drive_shaft_boots','clamp',(o0+1.8,C0[1],C0[2]),[-1,0,0],2*GO,m2,['rear_drive_shaft_clamps']),
 'rear_drive_shaft_boots.inner':J('rear_drive_shaft','rear_drive_shaft_boots','clamp',(i1-1.8,C0[1],C0[2]),[1,0,0],2*GI,'manual 528587353',['rear_drive_shaft_clamps']),
 'rear_drive_shaft_clamps.boots':J('rear_drive_shaft_boots','rear_drive_shaft_clamps','clamp',(o0+1.8,C0[1],C0[2]),[-1,0,0],2*(GO+.33),m2,'itself'),
 'rear_drive_shaft_abs_ring.shaft':J('rear_drive_shaft','rear_drive_shaft_abs_ring','plug',(r0,C0[1],C0[2]),[1,0,0],2*RS,m2,'itself')},open(os.path.join(ROOT,'..','joints2','shafts.json'),'w'),indent=1)
save('shafts')
