"""Brake fluid reservoir opened up: master cylinder with an open hollow tank, screw cap with diaphragm, three fluid levels, 60 ml syringe.
The outside of the cylinder is taken over vertex by vertex from parts/remodel.blend; only the cap comes off and the inside is cut out."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'/root/w/model-src/model')
import base,lib,bpy,numpy as np,math,json
from base import MATS,mat
from csg import *
import csg
OUT='/root/w/res/';rad=math.radians;Zv=np.array((0,0,1.))
CX,CZ=41.9,-12.4;x,y=RC=(41.6,39.4)                       # neck axis
YF,YR,XR=36.6,40.2,CX-.3                                       # inlets to the cylinder, as in build.py
SKIRT,SEAT,FLOOR=0.0,1.25,-6.5                               # lower edge of the cap, rim of the neck, floor of the tank
MAX,MIN=-1.75,-4.7;LOW,OLD,NEW=FLOOR+1.0,MIN+.25*(MAX-MIN),MAX
LEAD=.42;N=48;GAP=.03
mat('fluid_old',(86,52,16),.07);mat('fluid_new',(232,208,122),.07);mat('syringe',(214,222,226),.16,alpha=.34);mat('clearhose',(222,228,228),.2,alpha=.5);mat('plunger',(226,228,226),.42)
W=lambda pts,n=N:rev(pts,(x,y,0),Zv,n)
q=lambda a,r,z:np.array((x+r*math.cos(a),y+r*math.sin(a),z))
box=lambda x0,x1,y0,y1,z0,z1:M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))

# ---------------------------------------------------------------- the finished part, split into cap and body
with bpy.data.libraries.load('/root/w/model-src/parts/remodel.blend') as(s,d):d.objects=['brake_master_cylinder']
src=d.objects[0];me=src.data;me.calc_loop_triangles();lib.col=bpy.context.scene.collection
names=[m_.name.split('.')[0] for m_ in me.materials]
P=np.array([v.co[:] for v in me.vertices],float);T=np.array([t.vertices[:] for t in me.loop_triangles]);MI=np.array([t.material_index for t in me.loop_triangles])
def closed_solid(t,mi,lid):
    """triangles t with their materials, open only along one flat loop, which gets a lid -> exact solid that remembers the materials"""
    E={}
    for a,b in np.r_[t[:,:2],t[:,1:],t[:,[2,0]]].tolist():E[a]=E.get(a,[])+[b]
    S={(a,b) for a in E for b in E[a]};op=dict((b,a) for a,b in S if (b,a) not in S);st=next(iter(op));L=[st]
    while op[L[-1]]!=st:L.append(op[L[-1]])
    assert len(L)==len(op) and np.ptp(P[L,2])<1e-4,(len(L),len(op),np.ptp(P[L,2]))
    c=len(P);v=np.vstack([P,P[L].mean(0)]);t=np.vstack([t,[(L[i],L[(i+1)%len(L)],c) for i in range(len(L))]]);mi=np.r_[mi,[lid]*len(L)]
    o=np.argsort(mi,kind='stable');t,mi=t[o],mi[o];u,first=np.unique(mi,return_index=True);first=np.sort(first);k=mi[first];i0=M.reserve_ids(len(k))
    for j,a in enumerate(k):COL[i0+j]=names[a]
    use=np.unique(t);new=np.zeros(len(v),int);new[use]=np.arange(len(use))
    g=M(csg.m.Mesh64(v[use],new[t].astype('uint64'),run_index=np.r_[first*3,len(t)*3].astype('uint64'),run_original_id=np.arange(i0,i0+len(k)).astype('uint32')))
    assert not g.is_empty(),g.status();print('taken over:',len(L),'edge loop at z',P[L[0],2],'radius',np.hypot(P[L,0]-x,P[L,1]-y).min());return g
dk=MI==names.index('dark');body=closed_solid(T[~dk],MI[~dk],names.index('cloud'));cap0=closed_solid(T[dk],MI[dk],names.index('dark'))

def helix(root,crest,z0,turns,w0,w1,a0=0,n=36):
    """one thread ridge, right-handed, running out softly at both ends"""
    k=int(n*turns);R=[]
    for i in range(k+1):
        t=i/n;a=a0+2*math.pi*t;f=min(1,min(i,k-i)/5+.04);h=root+(crest-root)*f;z=z0+LEAD*t;b=w0/2;c=w0/2+(w1-w0)/2*f
        R.append([q(a,root,z-b),q(a,h,z-c),q(a,h,z+c),q(a,root,z+b)])
    return loft(R)

# ---------------------------------------------------------------- master cylinder: open neck, hollow tank
IN=[(2.3,FLOOR),(2.59,-6.445),(2.79,-6.31),(2.87,-6.16),(3.21,-.5),(3.08,-.1),(3.06,.1)]      # inside of the tank, .25 from the outside
wa=rad(12);wd=np.array((math.cos(wa),math.sin(wa),0));WR=.72                                         # pocket of the level sensor on the floor
well=lambda e:union([rod(q(wa,1.5,-5.95),q(wa,3.6,-5.95),WR+e,24),place(M.sphere(WR+e,24),q(wa,1.5,-5.95),wd)])
def cylinder():
    neck=[(0,-.1),(3.31,-.1),(3.31,SEAT-.06),(3.26,SEAT),(3.11,SEAT),(0,SEAT)]
    g=union([body,paint(W(neck),'cloud'),paint(helix(3.27,3.47,.28,1.6,.2,.09),'cloud')])
    room=W([(0,FLOOR)]+IN+[(3.06,SEAT-.05),(3.11,SEAT),(3.11,SEAT+1),(0,SEAT+1)])-well(0)
    holes=[]
    for px,py,r in((CX,YF,.62),(XR,YR,.45)):holes.append(rev([(0,-8.1),(r,-8.1),(r,FLOOR-.1),(r+.1,FLOOR),(r+.1,FLOOR+.05),(0,FLOOR+.05)],(px,py,0),Zv,24))
    g=g-paint(union([room]+holes),'cloud')
    return union([g]+[paint(Z(-8.2,-8.06,px,py,r+.04,20),'bore') for px,py,r in((CX,YF,.62),(XR,YR,.45))])

# ---------------------------------------------------------------- cap with its diaphragm
CE=1.43
def cap():
    g=cap0-paint(W([(0,-1.6),(3.59,-1.6),(3.59,SKIRT),(3.51,SKIRT+.08),(3.51,CE-.05),(3.46,CE),(0,CE)],60),'dark')
    dia=W([(0,CE+.03),(3.414,CE+.03),(3.45,CE-.02),(3.45,SEAT),(3.019,SEAT),(2.947,SEAT-.06),(2.875,0.72),(2.812,0.62),(2.695,0.58),(2.578,0.62),(2.516,0.72),(2.444,0.98),(2.354,1.06),(2.066,1.06),(1.976,0.98),(1.905,0.64),(1.824,0.54),(1.707,0.5),(1.033,0.5),(0.916,0.54),(0.853,0.64),(0.809,0.8),(0.719,0.85),(0,0.85)],48)
    ribs=[place(M.cube((.55,.14,.3),True),q(rad(a),2.21,.98),Zv,q(rad(a),1,0)-q(0,0,0)) for a in range(0,360,45)]
    knob=W([(0,.9),(.34,.9),(.34,.72),(.26,.66),(0,.66)],20)
    vent=[box(x-.2,x+.2,y-.03,y+.03,.6,.74)]
    return union([g,paint(helix(3.55,3.37,.28+LEAD/2,1.25,.2,.09,rad(30)),'dark'),paint(cut(union([dia,knob]+ribs),vent),'rubber')])

# ---------------------------------------------------------------- fluid: a closed body GAP inside the walls, flat on top
def fluid(level,m_):
    c=cs([(-3,FLOOR)]+IN+[(-3,.1)]).offset(-GAP-.004,csg.m.JoinType.Miter,4,0)^csg.m.CrossSection.square((9,level+20)).translate((0,-20))
    return paint(place(c.revolve(N),(x,y,0),Zv)-well(GAP+.004),m_)

# ---------------------------------------------------------------- syringe, built standing on z with the hose tip at 0, then leaned on the rim
TILT=rad(12);TIPZ=FLOOR+.25;BR,BI=1.47,1.32
RIM=np.array((x-3.06,y,SEAT-.05));tx=RIM[0]+(BR+(RIM[2]-TIPZ)*math.sin(TILT))/math.cos(TILT);TIP=np.array((tx,y,TIPZ));SA=np.array((-math.sin(TILT),0,math.cos(TILT)))
def text(s_,p,n,up,h,m_,depth=.05,font='/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'):
    c=bpy.data.curves.new('t','FONT');c.body=s_;c.size=1;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.5;c.resolution_u=1
    import os
    if os.path.exists(font):c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    e.calc_loop_triangles();v=np.array([k.co[:] for k in e.vertices]);t=np.array([k.vertices[:] for k in e.loop_triangles]);bpy.data.objects.remove(o)
    v,iv=np.unique(np.round(v,5),axis=0,return_inverse=True);t=iv.reshape(-1)[t];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];v[:,:2]*=h/.7;v[:,2]*=depth*2;g=M(csg.m.Mesh64(v.astype('d'),t.astype('uint64')));assert not g.is_empty()
    return paint(place(g,p,n,None).simplify(.02) if up is None else g.transform(np.c_[np.c_[np.cross(up,n),up,n],np.array(p,float)]).simplify(.02),m_)
def syringe():
    Lz=lambda pts,n=32:rev(pts,(0,0,0),Zv,n);B0,B1=7.75,20.2;ml=lambda v:B0+v/(math.pi*BI**2)
    hose=paint(Lz([(.19,0),(.3,0),(.3,6.95),(.27,7.0),(.19,7.0)],20),'clearhose')
    barrel=Lz([(.12,6.1),(.2,6.1),(.25,7.0),(.36,7.05),(.36,7.3),(.62,7.38),(1.32,7.55),(1.43,7.62),(BR,7.72),(BR,B1),(BI,B1),(BI,B0),(1.2,7.7),(.12,7.5)],40)
    fl=prism([(a,b) for a,b in disc_outline([(-1.95,0,.75),(1.95,0,.75),(0,0,1.78)],36)],.26,(0,0,B1-.26),Zv,(1,0,0),.05)-Lz([(0,B1-1),(BI,B1-1),(BI,B1+1),(0,B1+1)],40)
    barrel=paint(union([barrel,fl]),'syringe')
    S=ml(5);seal=paint(Lz([(0,S-.18),(.5,S-.13),(1.24,S),(1.335,S+.06),(1.335,S+.2),(1.27,S+.26),(1.27,S+.6),(1.335,S+.66),(1.335,S+.82),(1.2,S+.88),(0,S+.88)],40),'rubber')
    E=S+13.4;rib=union([box(-1.15,1.15,-.09,.09,S+.8,E),box(-.09,.09,-1.15,1.15,S+.8,E),Lz([(0,S+.86),(1.2,S+.86),(1.2,S+1.02),(0,S+1.02)],28),Lz([(0,S+3.2),(1.24,S+3.2),(1.24,S+3.34),(0,S+3.34)],28),
        Lz([(0,E-.05),(1.5,E-.05),(1.62,E+.02),(1.62,E+.18),(1.52,E+.26),(0,E+.2)],36)]+[Lz([(0,E+.1),(r+.06,E+.1),(r+.06,E+.27),(r-.06,E+.27),(r-.06,E+.1)][1:],28) for r in(.5,.95)])
    o=[hose,barrel,seal,paint(rib,'plunger')]
    f=np.array((0,-1.,0))
    for v in range(0,61,5):                                         # scale: short and long strokes round the wall, figures at the tens
        z=ml(v);big=v%10==0;w=.95 if big else .55
        ring=Lz([(BR-.04,z-.03),(BR+.012,z-.03),(BR+.012,z+.03),(BR-.04,z+.03)],40);o.append(paint(ring^box(-.1,w,-2,-.3,z-1,z+1),'dark'))
        if big and v:o.append(text(str(v),(-.52,-math.sqrt(BR*BR-.52**2),z),np.array((-.52,-math.sqrt(BR*BR-.52**2),0))/BR,Zv,.42,'dark',.03))
    o.append(text('ml',(-.52,-math.sqrt(BR*BR-.52**2),ml(60)+.62),np.array((-.52,-math.sqrt(BR*BR-.52**2),0))/BR,Zv,.36,'dark',.03))
    return union(o).transform(np.c_[np.array([[math.cos(TILT),0,-math.sin(TILT)],[0,1,0],[math.sin(TILT),0,math.cos(TILT)]]),TIP])

for o in list(bpy.data.objects):bpy.data.objects.remove(o)
def add(n,g,m_,ang=36,org=None,simp=0):
    if simp:g=g.simplify(simp)
    o=csg.make(n,g,m_,lib.col,MATS,ang)
    if org is not None:o.data.transform(base.Matrix.Translation(-V(org)));o.location=V(org)
    return o
add('brake_master_cylinder',cylinder(),'cloud',34)
add('brake_reservoir_cap',cap(),'dark',34,(x,y,SEAT))
for n,l in(('old',OLD),('new',NEW),('low',LOW)):add('bleed_fluid_'+n,fluid(l,'fluid_old' if n!='new' else 'fluid_new'),'fluid_new' if n=='new' else 'fluid_old',36,(x,y,FLOOR+GAP+.004))
add('bleed_syringe',syringe(),'syringe',36,TIP,.01)
u={m_ for o in bpy.data.objects for m_ in o.data.materials}
bpy.context.view_layer.update()
bpy.data.libraries.write(OUT+'res.blend',set(bpy.data.objects),fake_user=True,compress=True)
r3=lambda v:[round(float(c),3) for c in v]
J={'brake_master_cylinder.brake_reservoir_cap':dict(a='brake_master_cylinder',b='brake_reservoir_cap',type='thread',on='',at=r3((x,y,SEAT)),dir=[0,0,1],size=6.6,by='itself',src='manual 5281')}
for n in('old','new','low'):J['brake_master_cylinder.bleed_fluid_'+n]=dict(a='brake_master_cylinder',b='bleed_fluid_'+n,type='rest',on='',at=r3((x,y,FLOOR)),dir=[0,0,1],size=4.6,by='itself',src='estimate')
J['brake_master_cylinder.bleed_syringe']=dict(a='brake_master_cylinder',b='bleed_syringe',type='rest',on='',at=r3(RIM),dir=r3((math.cos(TILT),0,math.sin(TILT))),size=.5,by='itself',src='estimate')
json.dump(J,open(OUT+'anchors.json','w'),indent=1)
print('levels',LOW,OLD,NEW,'tip',r3(TIP),'syringe axis',r3(SA))
