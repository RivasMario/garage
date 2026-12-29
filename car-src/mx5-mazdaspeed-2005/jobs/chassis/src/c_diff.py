"""Rear differential: cast iron carrier with nose, aluminum cover with its two arms, mounts, companion flange (manual 528646620, 528587353, 528618346; photo rear_subframe)."""
from ch import *
import json
c=csg;D,PR=hp.DIFF,hp.PROP;RY=hp.RY;AX=D['axis'];ZA=AX[2];PX,PZ=D['pinion'];SX=D['side_x'];MX,MY=D['mount'];M0,M1=D['mount_z']
mat('diff_alu',(168,167,162),.5,.7,'cast',.5,uvs=.35);mat('diff_mach',(186,187,186),.32,.9);mat('diff_iron',(74,71,67),.62,.45,'cast',.75,uvs=.35);mat('diff_ironmach',(140,137,131),.36,.85);mat('diff_flange',(112,98,84),.5,.7,'cast',.3,uvs=.4)
# ---- own dimensions
YF=RY-5.9                 # joint face between carrier and cover, square to y
FT=.95;FR=11.75;BC=10.7   # thickness and radius of both flanges, bolt circle
BA=[22.5+45*k for k in range(8)]                                    # 8 bolts: counted in the round inset of manual 528646620
bp=lambda a:(AX[0]+BC*math.sin(math.radians(a)),ZA+BC*math.cos(math.radians(a)))
YN=RY-24.3                # front face of the nose
FY=PR['flange_y'];LX=hp.PPF['gb_x'];LUGZ=D['ppf_z'][1]-4.0         # PPF bolts x; lower face of the lug = upper face of the mounting spacer
EZ0,EZ1=M0+.35,M1-.85     # machined faces of the arm eyes
THREE=True                # manual 528587353: three studs and three nuts at each mount; rear_subframe (c_rsub.py) carries the same pattern
PAT=[(1.9*math.cos(math.radians(a)),1.9*math.sin(math.radians(a))) for a in(-45,75,195)] if THREE else [(0,0)]
STUDS=[(s,MX*s+s*u,MY+v) for s in(1,-1) for u,v in PAT]
W=c.paint
def yrev(pr,x=AX[0],z=ZA,n=72):return c.rev([(r,y-0) for r,y in pr],(x,0,z),(0,1,0),n)
def xrev(pr,s,n=40):return c.rev([(r,h) for r,h in pr],(0,RY,ZA),(s,0,0),n)
def box3(a,b):return c.M.cube(tuple(float(q-p) for p,q in zip(a,b))).translate(tuple(float(p) for p in a))
def mir(g):return g.mirror((1,0,0))
def slab(pts,t,axis,at,rd=.12):
    """rib: outline in the two other axes (cyclic order), t thick, middle at 'at'"""
    P=np.array(pts,float);i,j=[(1,2),(0,2),(0,1)][axis]
    def f(q):
        a=c.poly2(q[:,[i,j]],P)+rd;b=np.abs(q[:,axis]-at)-t/2+rd
        return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-rd
    return f
mx=lambda f:lambda q:f(np.c_[np.abs(q[:,0]),q[:,1:]])               # same shape on both sides
def dec(g,n):
    """quadric reduction to about n triangles: keeps edges and ribs, flattens the rest"""
    r=g.to_mesh64();me=bpy.data.meshes.new('t');me.from_pydata(np.array(r.vert_properties)[:,:3].tolist(),[],np.array(r.tri_verts).tolist());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
    d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,n/len(me.polygons));e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m2=bpy.data.meshes.new_from_object(e)
    o.data=m2;q=c.solid(o);bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.meshes.remove(m2);print('reduced',g.num_tri(),q.num_tri());return max(q.decompose(),key=lambda s:s.volume())
# ================================================================ carrier
rev_y=lambda pr,z:c.f_rev([(r,y) for r,y in pr],(0,0,z),(0,1,0))
core=rev_y([(0,YF),(9.25,YF),(8.85,YF-1.2),(7.9,YF-2.7),(6.3,YF-4.7),(5.0,YF-7),(4.0,YF-9.5),(0,YF-9.5)],ZA)
nose=rev_y([(0,RY-12),(4.7,RY-12),(4.35,RY-17),(3.75,RY-21.2),(3.75,RY-22.4),(4.15,RY-22.7),(4.15,YN-.2),(0,YN-.2)],PZ)
side=[(0,YF),(9.35,YF),(9.35,YF-.9),(3.9,RY-21.6),(0,RY-21.6)]
top=lambda z0,z1,z2:[(YF,z0),(YF,ZA),(z1,ZA),(z1,z2),(YF-.8,z0)]
it=[(core,0),(nose,2.2),
    (mx(slab(side,.75,2,ZA+2.9)),.9),(slab(side,.75,2,ZA-4.6),.9),(slab([(0,YF),(-9.3,YF),(-9.3,YF-.8),(-4.4,RY-11.7),(0,RY-11.7)],.75,2,ZA-4.6),.9),                                             # two ribs along each side
    (mx(slab([(YF,-36.65),(YF,ZA),(RY-15.4,ZA),(RY-15.4,-44.3),(YF-5,-38.5),(YF-.8,-36.65)],.7,0,1.9)),.8),                        # two on top
    (slab([(YF,-55.3),(YF,ZA),(RY-22,ZA),(RY-22,-52.6),(YF-5,-54.4),(YF-.8,-55.3)],.8,0,0),.9),                                  # keel below
    (slab([(YF-.3,ZA+2.9),(YF-.3,ZA-4.6),(YF-6.6,ZA-4.6),(YF-6.6,ZA+2.9)],.6,0,5.6),.5)]     # and the lug for the PPF:
def lug(q):
    P=np.array([(D['ppf_x']-.4,min(D['ppf_y'])-1.7),(-1,min(D['ppf_y'])-1.7),(-1,YF),(-8.4,YF),(D['ppf_x']-.4,RY-10.4)]);a=c.poly2(q[:,:2],P)+.35;b=np.abs(q[:,2]-(LUGZ+D['ppf_z'][1])/2)-2.35+.2
    return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-.3
it+=[(lug,.9)]
g=c.field(it,(-10,YN-.6,-57),(10,YF+.3,-35.5),.14,.004);g=dec(g,5400)
g=W(g,'diff_iron')
fl=W(yrev([(8.4,YF-FT),(FR-.12,YF-FT),(FR,YF-FT+.12),(FR,YF),(8.4,YF)]),'diff_iron')
pads=[W(c.rod((x,YF-FT-.12,z),(x,YF-.2,z),1.02,18),'diff_iron') for x,z in map(bp,BA)]
ped=[W(box3((s*6.3-1.1,YF-1.2,ZA-4.9),(s*6.3+1.1,RY-.05,ZA+4.9)),'diff_iron') for s in(1,-1)]        # bearing saddles reach into the cover
hollow=yrev([(0,YF+.5),(8.5,YF+.5),(8.45,YF-.6),(8.0,YF-1.4),(6.9,YF-2.8),(4.5,YF-4.9),(3.6,YF-7.2),(2.6,YF-8.2),(0,YF-8.2)])
pin=lambda y0,y1,r,n=40:c.Y(y0,y1,PX,PZ,r,n)
yl0,yl1=min(D['ppf_y'])-3.5,RY-11.45
cutf=W(c.Y(YF,YF+9,0,ZA,14,32),'diff_ironmach');cutn=W(c.Y(YN-3,YN,PX,PZ,7,32),'diff_ironmach')
xin=-4.9
cl=[W(box3((-14,yl0,D['ppf_z'][1]),(xin,yl1,-38)),'diff_ironmach'),W(box3((-14,yl0,-56),(xin,yl1,LUGZ)),'diff_ironmach'),W(box3((-14,yl0,-56),(D['ppf_x']+.03,yl1,-38)),'diff_ironmach')]
seats=[W(c.rod((x,YF-FT-3,z),(x,YF-FT-.1,z),1.06,20),'diff_ironmach') for x,z in map(bp,BA)]
body=c.cut(c.union([g,fl]+pads),[cutf]);body=c.cut(body,seats)
YB=RY-22.0                                                          # front of the pinion bearing, the flange's hub rests against it
body=c.cut(body,[hollow,cutn]+cl)
body=c.union([body]+[c.cut(p,[W(c.X(-9,9,RY,ZA,3.6,32),'diff_ironmach')]) for p in ped])
body=c.cut(body,[W(pin(YN-1,YB,3.4),'diff_ironmach'),pin(YB,RY-11,2.6),W(c.union([c.Z(-60,-38,LX,y,.6,18) for y in D['ppf_y']]+[c.Z(LUGZ-1,LUGZ+2.1,LX,sum(D['ppf_y'])/2,.5,16)]),'bore')]
    +[W(c.Y(YF-3,YF+1,x,z,.44,14),'bore') for x,z in map(bp,BA)]+[W(c.Y(RY-3,RY+1,s*6.3,ZA+k*4.25,.42,12),'bore') for s in(1,-1) for k in(1,-1)])
race=W(c.rev([(1.55,YB),(2.1,YB),(2.1,YB+.1),(2.7,YB+.1),(2.75,YB+.9),(2.75,YB+1.6),(1.55,YB+1.6)],(PX,0,PZ),(0,1,0),32),'steel')
OUT={'differential':(c.union([body,race]).simplify(.004),'diff_iron')}
# ================================================================ cover with arms, drawn for x >= 0 and mirrored
xs=[0,6,9.4,12,15,20,24,27.5]
yf=[-5.05,-5.05,-4.75,-1.7,.7,3.4,4.75,4.9];yr=[5.6,6.0,6.7,7.6,8.5,9.3,9.4,9.1]
zt=[-34.9,-34.9,-34.9,-34.95,-35.0,-35.3,-35.62,-35.75];zb=[-44,-43.4,-42.0,-41.2,-40.9,-40.2,-39.5,-39.3];gd=[0,0,0,1.4,1.7,1.45,1.15,1.0]
from scipy.interpolate import PchipInterpolator as PCH
CRV=[PCH(xs,v) for v in(yf,yr,zt,zb,gd)]                                 # soft curves through the stations
def arm(q):
    x=np.abs(q[:,0]);xc=np.clip(x,0,27.5);y=q[:,1]-RY;z=q[:,2];a,b,t,l,g=(f(xc) for f in CRV);rd=.34
    ed=np.maximum(a-y,y-b);dy=ed*.86+rd;dz=np.maximum(z-t,l-z)+rd;dx=x-MX+rd
    box=np.minimum(np.maximum(np.maximum(dy,dz),dx),0)+np.linalg.norm(np.maximum(np.c_[dy,dz,dx],0),axis=1)-rd
    m=(t-1.0+l+.95)/2;hh=(t-1.0-l-.95)/2;A=np.abs(z-m)-hh*np.clip(-ed/g.clip(.01)*-.25+1,.7,1)+.45;B=-ed-g+.45;gr=np.hypot(np.maximum(A,0),np.maximum(B,0))+np.minimum(np.maximum(A,B),0)-.45          # side channels of the I section, drafted
    box=-c.smin(-box,gr,.7)
    for u in(.30,.70):                                              # two long flutes in the top, between raised edges
        v=a+(b-a)*u;w=(b-a)*.115;fl=np.hypot(np.maximum(np.abs(y-v)*.9-w+.55,0),np.maximum(t-z+.12,0))-.55
        fl=np.where(x>21,fl+(x-21)*.4,fl);fl=np.where(x<4,fl+(4-x)*.4,fl);box=-c.smin(-box,fl,.55)
    return box
bowlp=[(0,YF),(10.35,YF),(10.35,RY+.5),(10.0,RY+3),(9.0,RY+6.0),(7.0,RY+8.0),(4,RY+8.8),(0,RY+8.9)]
bowl=rev_y(bowlp,ZA)
eye=c.f_rev([(0,EZ0-.3),(4.45,EZ0-.3),(4.55,EZ0+.95),(4.15,EZ0+1.35),(4.15,EZ1-1.4),(4.55,EZ1-1.0),(4.45,EZ1+.3),(0,EZ1+.3)],(MX,MY,0),(0,0,1))
boss=c.f_rev([(0,5),(4.75,5),(4.5,SX+.3),(0,SX+.3)],(0,RY,ZA),(1,0,0))
web=slab([(YF+.3,ZA+6),(YF+.3,ZA+1),(RY-3.6,ZA+3.6),(RY-1.4,ZA+5.4),(RY+3.4,ZA+6),(RY+3.4,ZA+7)],.9,0,9.7)                  # wall that carries the arm down to the flange
hf=c.field([(arm,0),(bowl,1.3),(web,.8),(boss,.9),(eye,.7)],(-.6,YF-.6,-57),(32.2,RY+12.2,-34),.15,.004);hf=dec(hf,4600)
hf=hf.trim_by_plane((1,0,0),0.) 
hf=W(hf,'diff_alu')
bs=c.spline([(10.7,YF+3,0),(11.05,RY-1,0),(11.2,RY+2,0),(10.75,RY+5,0),(9.6,RY+7.3,0),(7.6,RY+9,0),(4.6,RY+9.85,0),(1.5,RY+10,0)],3)
big=yrev([(0,YF+.4),(10.4,YF+.4)]+[(r,y) for r,y,_ in bs]+[(0,RY+10)],n=72)
FX=[1.35*k for k in range(-6,7)]
fin=lambda x:c.prism([(0-.24,0),(.24,0),(.15,30),(-.15,30)],24,(x,0,0),(0,0,1),(1,0,0))
fins=[]
for x in FX:
    s=box3((x-.17,YF+.3,-60),(x+.17,RY+12,ZA+8.6));fins.append(s)
fins=W((big^c.union(fins)),'diff_alu')
cov=c.union([hf,mir(hf),fins,W(yrev([(9.0,YF),(FR,YF),(FR,YF+FT-.12),(FR-.12,YF+FT),(9.0,YF+FT)]),'diff_alu')]+[W(c.rod((x,YF+.2,z),(x,YF+2.3,z),1.0,16,.85),'diff_alu') for x,z in map(bp,BA)])
FILL=((-4.05,RY+10.2,ZA-3.4),(0,1,0));DRAIN=((0.0,RY+.6,ZA-11.45),(0,0,-1));BR=((-1.8,RY+4.0,-34.35),(0,0,1))
def bos(pd,r,l):p,d=np.array(pd[0]),np.array(pd[1],float);return W(c.union([c.rod(p-d*.12,p,r,28,r-.12),c.rod(p-d*l,p-d*.12,r+.12,28,r)]),'diff_alu')
cov=c.union([cov,bos(FILL,1.85,3.0),bos(DRAIN,1.85,2.2),bos(BR,.95,1.2)])
cov=c.cut(cov,[W(c.Y(YF-9,YF,0,ZA,40,32),'diff_mach'),yrev([(0,YF-.5),(9.25,YF-.5),(9.25,RY+.4),(8.9,RY+2.8),(7.8,RY+4.8),(5.8,RY+6.2),(3.5,RY+6.7),(0,RY+6.8)])]
    +[W(c.union([c.Z(EZ1,EZ1+4,s*MX,MY,5.2,40),c.Z(EZ0-4,EZ0,s*MX,MY,5.2,40)]),'diff_mach') for s in(1,-1)]
    +[W(c.Z(-50,-30,s*MX,MY,3.5,36),'diff_mach') for s in(1,-1)]
    +[W(c.X(s*SX,s*(SX+12),RY,ZA,5.0,48),'diff_mach') for s in(1,-1)]
    +[W(c.union([c.X(s*(SX-1.3),s*(SX+1),RY,ZA,3.6,48),c.X(s*7,s*(SX+1),RY,ZA,3.2,48)]),'diff_mach') for s in(1,-1)]
    +[W(c.Y(YF-1,YF+1.75,x,z,.4,14),'bore') for x,z in map(bp,BA)]
    +[W(c.rod(np.array(p)-np.array(d)*3.4,np.array(p)+np.array(d),r,20),'bore') for (p,d),r in((FILL,.9),(DRAIN,.9),(BR,.45))])
OUT['differential_cover']=(max(cov.decompose(),key=lambda s:s.volume()).simplify(.004),'diff_alu')
# ================================================================ bolts, plugs, breather
bl=[]
for x,z in map(bp,BA):
    y=YF-FT-.1;bl+=[c.union([W(c.union([c.Y(y,y-.11,x,z,.94,18),c.Y(y-.1,y-.24,x,z,.9,18,.76),c.Y(y-.1,y-.8,x,z,.69,6),c.Y(y-.8,y-.88,x,z,.69,6,.58)])-c.Y(y-.74,y-1,x,z,.32,10,.44),'zinc'),W(c.Y(y-.05,YF+.1,x,z,.4,10),'zinc'),c.thread((x,YF+.05,z),(x,YF+1.6,z),.4,.3,'zinc',8)])]
OUT['differential_cover_bolts']=(c.union(bl),'zinc')
def plug(pd,af,r):
    p,d=np.array(pd[0]),np.array(pd[1],float);R=af/math.sqrt(3);q=lambda h:p+d*h
    return c.union([W(c.rod(q(0),q(.15),R*1.12,28),'fcal_copper'),W(c.union([c.rod(q(.15),q(.42),R*1.1,28),c.rod(q(.4),q(1.25),R,6),c.rod(q(1.25),q(1.37),R,6,R*.88)])-c.rod(q(1.0),q(2),R*.55,20,R*.62),'zinc'),c.thread(q(.02),q(-1.5),r,.25,'steel',12)])
mat('fcal_copper',(176,104,62),.4,.9)
OUT['differential_fill_plug']=(plug(FILL,2.3,.9),'zinc');OUT['differential_drain_plug']=(plug(DRAIN,2.3,.9),'zinc')
p=np.array(BR[0]);q=lambda h:p+np.array((0,0,h))
OUT['differential_breather']=(c.union([c.thread(q(-1.1),q(.05),.45,.28,"zinc",10),W(c.union([c.rod(q(0),q(.55),.75,6),c.rod(q(.5),q(1.0),.48,20)]),'zinc'),W(c.rev([(0,.95),(.56,.95),(.66,1.05),(.66,1.75),(.56,1.95),(.3,2.05),(0,2.05)],p,(0,0,1),24),'zinc')]),'zinc')
# ================================================================ companion flange, seals
fy=lambda *pr:c.rev([(r,FY+h) for r,h in pr],(PX,0,PZ),(0,1,0),48)
hb=YB-FY
F=W(fy((0,0),(PR['flange_r']-.1,0),(PR['flange_r'],.1),(PR['flange_r'],.8),(PR['flange_r']-.1,.9),(2.95,.9),(2.75,1.15),(2.6,2.4),(2.6,2.75),(2.3,2.8),(2.3,hb),(0,hb)),'diff_flange')
F=c.union([F,W(fy((2.4,2.72),(3.75,2.72),(3.95,2.9),(3.95,3.1),(3.8,3.1),(3.65,2.9),(2.4,2.9)),'diff_flange')])     # dust deflector ahead of the nose
F=c.cut(F,[W(fy((0,-1),(2.15,-1),(2.15,1.7),(0,1.7)),'diff_ironmach')]+[W(c.Y(FY-1,FY+2,PX+PR['pcd']/2*math.cos(a),PZ+PR['pcd']/2*math.sin(a),PR['bolt']/2+.02,16),'bore') for a in np.radians([45,135,225,315])])
R=2.7/math.sqrt(3)
F=c.union([F,W(fy((0,1.4),(1.75,1.4),(1.75,1.75),(0,1.75)),'zinc'),W(c.Y(FY+1.45,FY+.35,PX,PZ,R,6)-c.Y(FY-1,FY+.5,PX,PZ,1.0,20),'zinc'),c.thread((PX,FY+1.4,PZ),(PX,FY+.2,PZ),.9,.2,'steel',18),W(c.Y(YB-.1,YB+1.6,PX,PZ,1.54,24),'steel')])
OUT['differential_flange']=(F,'diff_flange')
def seal(p,d,ro,ri,t):return c.union([W(c.rev([(ro-.32,-t),(ro,-t),(ro,-.08),(ro-.08,0),(ro-.32,0)],p,d,36),'steel'),W(c.rev([(ro-.36,-t*.8),(ro-.3,-t*.8),(ro-.3,-.06),(ro-.36,-.06),(ri+.08,-.3),(ri,-.4),(ri,-.55),(ri+.12,-t*.8)],p,d,36),'rubber')])
OUT['differential_seals']=(c.union([seal((s*(SX-.03),RY,ZA),(s,0,0),3.6,D['seal_r'],1.1) for s in(1,-1)]+[seal((PX,YN+.05,PZ),(0,-1,0),3.4,2.3,1.1)]),'steel')
# ================================================================ mounts, stoppers, nuts
def tri(r,rr,z0,z1,s):
    pts=[(x-s*MX,y-MY) for t,x,y in STUDS if t==s];k=[(x,y,r) for x,y in pts];C=c.m.CrossSection
    g=C.batch_boolean([C.circle(rr,32)]+[C.batch_hull([C.circle(r,16).translate(p),C.circle(r*.9,16)]) for p in pts],c.m.OpType.Add);return g.extrude(z1-z0).translate((s*MX,MY,z0))
mo=[];st=[];nu=[]
for s in(1,-1):
    z=lambda pr,n=36:c.rev(pr,(s*MX,MY,0),(0,0,1),n);S=[(x,y) for t,x,y in STUDS if t==s];ang=[math.radians(a if s>0 else 180-a) for a in(-45,75,195)];gap=[a+math.pi/3 for a in ang]
    can=W(z([(3.3,EZ0+.15),(3.5,EZ0+.25),(3.5,EZ1),(4.05,EZ1),(4.05,EZ1+.12),(3.3,EZ1+.12)]),'zinc')
    rub=W(z([(0,EZ0+.3),(3.32,EZ0+.3),(3.32,EZ1+.1),(3.95,EZ1+.1),(4.0,EZ1+.2),(3.9,EZ1+.5),(3.6,EZ1+.62),(0,EZ1+.62)]),'bushrub')
    voids=[]
    for a in gap:                                                   # three slots the stopper's posts stand in
        vc=[(s*MX+2.55*math.cos(a+k),MY+2.55*math.sin(a+k)) for k in(-.34,0,.34)];voids+=[c.hull(c.Z(EZ0-1,EZ1+2,*vc[i],.5,12),c.Z(EZ0-1,EZ1+2,*vc[i+1],.5,12)) for i in(0,1)]
    lobes=[c.Z(EZ1+.3,EZ1+2,s*MX+4.02*math.cos(a),MY+4.02*math.sin(a),.42,12) for a in np.arange(9)*math.tau/9+ang[0]]
    core=W(tri(.98,1.3,M0,M1,s) if THREE else z([(0,M0),(1.12,M0),(1.2,M0+.08),(1.2,EZ1+.5),(1.95,EZ1+.6),(2.0,EZ1+.68),(2.0,M1-.05),(1.95,M1),(0,M1)]),'steel')
    g=c.union([can,c.cut(rub,[W(c.union(voids+lobes),'bushrub')]),core]);mo.append(c.cut(g,[W(c.Z(M0-1,M1+1,x,y,D['stud']/2+.03,18),'steel') for x,y in S]))
    b=M0;disc=z([(0,b-.32),(3.2,b-.32),(3.5,b-.2),(3.5,b),(3.38,b),(3.15,b-.0),(0,b)])
    posts=[c.hull(*[c.Z(b-.1,b+2.6,s*MX+2.55*math.cos(a+k),MY+2.55*math.sin(a+k),.3,12,.26) for k in(-.3,.3)]) for a in gap]
    st.append(W(c.cut(c.union([disc]+posts),[c.Z(b-1,b+1,x,y,D['stud']/2+.03,18) for x,y in S]),'zinc'))
    for x,y in S:
        R=(1.7 if THREE else 1.9)/math.sqrt(3);k=1 if THREE else 1.2;b2=b-.32
        nu.append(W(c.union([c.Z(b2,b2-.18,x,y,1.28*k,28),c.Z(b2-.16,b2-.4,x,y,1.22*k,28,1.0*k),c.Z(b2-.2,b2-1.15*k,x,y,R,6),c.Z(b2-1.15*k,b2-1.27*k,x,y,R,6,R*.88)])-c.Z(b2+1,b2-3,x,y,D['stud']/2,18),'zinc'))
OUT['differential_mounts']=(c.union(mo),'steel');OUT['differential_mount_stoppers']=(c.union(st),'zinc');OUT['differential_mount_nuts']=(c.union(nu),'zinc')
if __name__=='__main__':
    for n,(g,m_) in OUT.items():c.make(n,g.simplify(.006) if n in('differential_mounts','differential_cover_bolts','differential_seals','differential_flange','differential_breather') else g,m_,bpy.context.scene.collection,MATS)
    N=list(OUT)
    for i,a in enumerate(N):
        for b in N[i+1:]:
            w=OUT[a][0]^OUT[b][0];v=w.volume()
            if v>.02:print('overlap',a,b,round(v,3),[round(q,2) for q in w.bounding_box()])
    save('diff')
    J={};r=lambda p:[round(float(v),2) for v in p]
    def j(b,k,a,t,at,d,size,src,by):J[f'{b}.{k}']=dict(a=a,b=b,type=t,at=r(at),dir=list(d),size=size,src=src,by=by)
    for s,n in((1,'driver'),(-1,'passenger')):
        j('differential_cover','mount_'+n,'differential_mounts','bore',(s*MX,MY,(EZ0+EZ1)/2),(0,0,-1),7.0,'manual 528646620','itself')
        j('differential_mounts','rear_subframe_'+n,'rear_subframe','face',(s*MX,MY,M1),(0,0,-1),2.6,'manual 528587353',['differential_mount_nuts'])
        j('differential_mount_stoppers','mounts_'+n,'differential_mounts','face',(s*MX,MY,M0),(0,0,-1),2.6,'manual 528587353',['differential_mount_nuts'])
        j('differential_seals','cover_'+n,'differential_cover','bore',(s*SX,RY,ZA),(s,0,0),7.2,'manual 528646620','itself')
    j('differential','differential_cover','differential_cover','face',(0,YF,ZA+BC),(0,-1,0),2*FR,'manual 528646620',['differential_cover_bolts'])
    x,z=bp(BA[0]);j('differential_cover_bolts','differential_cover','differential_cover','thread',(x,YF,z),(0,-1,0),.8,'manual 528646620','itself')
    j('differential_flange','differential','differential','bore',(PX,YB,PZ),(0,-1,0),3.1,'manual 528646620','itself')
    j('differential_seals','differential','differential','bore',(PX,YN,PZ),(0,-1,0),6.8,'manual 528646620','itself')
    j('differential_fill_plug','differential_cover','differential_cover','plug',FILL[0],FILL[1],1.8,'estimate','itself')
    j('differential_drain_plug','differential_cover','differential_cover','plug',DRAIN[0],DRAIN[1],1.8,'estimate','itself')
    j('differential_breather','differential_cover','differential_cover','thread',BR[0],BR[1],.9,'manual 528646620','itself')
    s,x,y=STUDS[0];j('differential_mount_nuts','rear_subframe','rear_subframe','thread',(x,y,M0-.32),(0,0,-1),D['stud'],'manual 528587353','itself')
    json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../joints2/diff.json'),'w'),indent=1)
