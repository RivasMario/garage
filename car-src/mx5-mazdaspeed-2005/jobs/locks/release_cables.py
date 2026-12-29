"""Release cables from the levers in the console: trunk lever cable, fuel door cable, fuel door opener with its nut. Run on finished files:
  python3 jobs/locks/release_cables.py          (in model-src; needs jobs/dash, jobs/rear-body, jobs/exterior and jobs/locks)
Writes the parts into jobs/locks/x_locks.blend and their joints into jobs/locks/anchors.json. The first run also makes the openings around them:
two holes in top_well_side_left (rear body), a hole in the fuel pocket of rear_fender and the catch on fuel_lid (exterior).
From manual 4553 and 4560: the way over the floor behind the console, the driver's side of the trunk and the rear end, the shape of the ends and the number of clips. Estimated: every place."""
import os,sys,json,math;JOBS=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.dirname(JOBS)+'/model')
import bpy,numpy as np,csg
from csg import M,union,cut,rod,hull,ball,paint,rev
from tex_here import tex_here
LOCKS,WELL,OUTER=JOBS+'/locks/x_locks.blend',JOBS+'/rear-body/x_rear_floor.blend',JOBS+'/exterior/x_exterior.blend'
A=lambda *q:np.array(q,float)
def unit(v):v=A(*v);return v/np.linalg.norm(v)
# ---------------- places: ends of the levers come from the dash's joints, the lock from the trunk's
DJ=json.load(open(JOBS+'/dash/anchors.json'));LJ=json.load(open(JOBS+'/locks/anchors.json'))
q0,on=A(*DJ['opener.floor']['at']),unit(DJ['opener.floor']['dir']);ou=A(0,on[2],-on[1]);O3=lambda x,u,n:q0+A(x,0,0)+ou*u+on*n        # ramp of the floor: u up the ramp, n away from it
LX=dict(fuel=.7,trunk=-.7);TAIL=lambda k:O3(LX[k],1.28,1.2);SEAT=lambda k:O3(LX[k],1.74,1.12)                  # hole in the lever's short arm, slot in the bracket
CX,CY,CZ=-5.67,314.1,-5.9                                               # fork of the trunk lock
WELL_AT=dict(trunk=A(54.21,219.0,-10.75),fuel=A(54.21,219.0,-12.85));WN=unit((.888,.46,0));WR=.8                  # side wall of the soft top well
OP=A(61.2,274.03,7.8);OA=unit((0,.993,-.12))                             # hole in the rear wall of the fuel pocket, direction into the trunk
CR=.25                                                                  # radius of both cables
FE=lambda s:OP+OA*s
def fresh(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    return {o.name:o for o in b.objects}
def save(f,S):tex_here();bpy.data.libraries.write(f,set(S),compress=True,fake_user=True)
# ---------------- parts of a cable
def clip(p,ax,to,h,r=CR):
    """strap round the cable at p (cable along ax), foot and push-in stud on the sheet that lies h away in the direction to"""
    p=A(*p);u=unit(ax);d=unit(to);d=unit(d-u*(d@u));k=lambda s:p+u*s
    g=union([rod(k(-.35),k(.35),r+.1,16),rod(p+d*(r-.05),p+d*(h-.02),.26,10),rod(p+d*(h-.16),p+d*(h-.01),.55,16),rod(p+d*(h-.03),p+d*(h+.45),.17,10,.12)]);return paint(cut(g,[rod(k(-.6),k(.6),r-.02,14)]),'relayblk')
def grommet(p):
    q=lambda s:p+WN*s
    return paint(rev([(CR-.02,-.55),(.5,-.55),(1.0,-.28),(1.0,-.15),(WR-.02,-.14),(WR-.02,.14),(.98,.15),(.85,.4),(.45,.9),(CR-.02,.9)],p,WN,22),'rubbersh')
def leverend(k):
    """barrel in the lever, inner wire, ferrule with a groove for the slot of the bracket"""
    a,b=TAIL(k),SEAT(k);z=lambda s:b+ou*s;x=A(1,0,0)
    return [paint(rod(a-x*.3,a+x*.3,.095,10),'steel'),paint(rod(a,z(.2),.07,8),'steel'),
        paint(rev([(0,-.19),(.33,-.19),(.33,-.1),(.2,-.09),(.2,.09),(.36,.1),(.36,.3),(.31,.34),(.31,.42),(.36,.46),(.36,.62),(.31,.66),(.31,.8),(0,.8)],b,ou,18),'relayblk')],z(.7),z(1.05)
def run(ps,k=7):return paint(csg.pipe(ps,CR,10,k),'rubbersh')
def at(ps,i,to,h):
    a,b,c=A(*ps[i-1]),A(*ps[i]),A(*ps[i+1]);return clip(b,c-a,to,h)
FL,SH=-33.3,-14.35                                                      # floor behind the console, shelf behind the seats
DN=(0,0,-1)
def trunk():
    o,a,b=leverend('trunk');W=WELL_AT['trunk']
    ps=[a,b,(-.55,186.6,-31.45),(-.2,189.2,-32.4),(.8,192,-32.95),(3.2,196.6,-33.0),(8,199.0,-32.78),(12,199.35,-32.78),(28,199.35,-32.78),(44,199.35,-32.78),(50.2,199.5,-32.6),(52.7,200.1,-31.3),(53.15,200.32,-28.5),(53.2,200.32,-17.5),(53.2,200.42,-15.1),(53.2,201.4,-14.1),(53.2,206,-14.05),(53.1,210.5,-14.0),(52.75,214.5,-13.1),
        (52.75,217.4,-11.3),W-WN*.55,W+WN*.9,(57.6,221.0,-11.0),(61.4,224.6,-11.6),(63.9,230.5,-11.9),(64.4,238,-11.75),(64.4,244,-11.4),(64.3,252,-12.0),(63.9,262,-15.6),(62.3,272,-17.3),(58.2,285,-17.0),(51.0,298,-16.6),(41.5,307.6,-15.9),(31,313.2,-14.6),(24.5,314.9,-13.3),(18,315.0,-13.0),(11,315.0,-13.3),(4,315,-13.4),(-5,315,-13.4),(-8.9,314.85,-12.1),(-10.4,314.35,-9.1),(-9.1,CY,-6.5),(-7.6,CY,CZ)]
    g=o+[run(ps),grommet(W)]+[at(ps,i,DN,h) for i,h in((7,.27),(8,.27),(9,.27))]+[at(ps,16,DN,.3),at(ps,25,DN,.89),at(ps,28,DN,1.62),at(ps,35,(0,1,0),1.1)]
    g+=[paint(ball((-1.34,CY,CZ),.27,14),'steel'),paint(csg.pipe([(-7,CY,CZ),(-4,CY,CZ),(-1.4,CY,CZ)],.075,8,3),'steel')]
    fe=[(0,-7.7),(.36,-7.7),(.42,-7.6),(.42,-7.3),(.36,-7.22),(.42,-7.14),(.42,-6.9),(.36,-6.82),(.42,-6.74),(.42,-6.3),(.5,-6.2),(.5,-5.8),(.3,-5.79),(.3,-5.55),(.5,-5.54),(.5,-5.3),(.36,-5.15),(.2,-5.1),(.2,-4.9),(0,-4.9)]
    return union(g+[paint(rev(fe,(0,CY,CZ),(1,0,0),20),'relayblk')]),ps
def fuel():
    o,a,b=leverend('fuel');W=WELL_AT['fuel']
    ps=[a,b,(.8,186.6,-31.45),(1.2,189.2,-32.45),(2.6,192.3,-33.0),(6,196.6,-33.02),(10.5,198.25,-33.02),(18,198.4,-33.02),(36,198.4,-33.02),(49.5,198.5,-33.0),(53.3,199.3,-32.5),(54.0,200.1,-31.2),(54.1,200.32,-28.5),(54.1,200.32,-17.5),(54.1,200.42,-15.1),(54.1,201.4,-14.1),(54.1,207,-14.05),(53.85,211,-14.05),(53.35,214.4,-13.8),
        (53.0,217.4,-13.2),W-WN*.55,W+WN*.9,(57.6,221.0,-12.7),(61.8,223.8,-12.7),(65.0,229.6,-12.5),(65.9,238,-11.75),(65.9,244,-11.4),(65.8,252,-11.9),(65.6,260,-14.0),(65.2,267.5,-14.0),(64.6,275,-9.5),(63.8,281.2,-2.5),(62.9,284.4,3.0),(62.0,283.6,6.0),(61.4,281.2,6.95),FE(5.4),FE(4.6)]
    z=lambda s:FE(4.0+s)
    g=o+[run(ps),grommet(W)]+[at(ps,7,DN,.28),at(ps,8,DN,.28),at(ps,16,DN,.3),at(ps,25,DN,.89),at(ps,28,DN,2.05)]
    g+=[paint(ball(FE(2.5),.24,12),'steel'),paint(rod(FE(2.5),FE(4.1),.07,8),'steel'),paint(rev([(0,-.35),(.42,-.35),(.42,-.15),(.24,-.14),(.24,.14),(.42,.15),(.42,.35),(.36,.4),(.36,.8),(0,.8)],FE(4.0),OA,18),'relayblk')]
    return union(g),ps
def opener():
    """barrel behind the wall with a threaded neck through it, spring-loaded pin in front, cradle for the cable"""
    up=unit(np.cross((1,0,0),OA));P=lambda x,s,h:FE(s)+A(x,0,0)+up*h
    def box(x0,x1,s0,s1,h0,h1):return hull(*[M.sphere(.03,6).translate(tuple(P(x,s,h))) for x in(x0,x1) for s in(s0,s1) for h in(h0,h1)])
    t=paint(cut(union([rev([(0,-.62),(.5,-.62),(.56,-.56),(.56,.16),(.92,.17),(.92,.42),(.78,.5),(.78,2.0),(0,2.0)],FE(0),OA,28),box(-.75,-.6,1.7,4.25,-.75,.35),box(.6,.75,1.7,4.25,-.75,.35),box(-.75,.75,1.7,4.25,-.78,-.62),
        box(-.72,.72,3.9,4.1,-.75,.45)]),[rod(FE(-1),FE(2.2),.33,16),rod(FE(3.7),FE(4.3),.27,16),box(-.27,.27,3.7,4.3,0,.9)]),'relayblk')
    pin=paint(cut(union([rev([(0,-1.95),(.14,-1.93),(.25,-1.78),(.29,-1.6),(.29,1.98),(.4,1.985),(.4,2.75),(0,2.75)],FE(0),OA,18)]),[ball(FE(2.5),.245,12),rod(FE(2.5),FE(3),.1,8)]),'natural');return union([t,pin])
def nut():return paint(cut(rev([(0,-.55),(.8,-.55),(.9,-.47),(.9,-.17),(1.0,-.14),(1.0,-.135),(0,-.135)],FE(0),OA,6),[rod(FE(-1),FE(0),.56,20)]),'relayblk')
# ---------------- openings in the sheets around them, once
def boolean(o,g,op,keep=False):
    mats=[m for m in o.data.materials];t=csg.make('tool',g,'x',bpy.context.scene.collection,{'x':mats[0]});src=o.copy();src.data=o.data.copy();bpy.context.scene.collection.objects.link(src)
    m=o.modifiers.new('b','BOOLEAN');m.operation=op;m.solver='EXACT';m.object=t
    if keep:                                                             # keeps the shading of the paint
        d=o.modifiers.new('n','DATA_TRANSFER');d.object=src;d.use_loop_data=True;d.data_types_loops={'CUSTOM_NORMAL'};d.loop_mapping='POLYINTERP_NEAREST'
    dep=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep);n=o.data.name;o.modifiers.clear();o.data=me;me.name=n
    for x in(t,src):bpy.data.objects.remove(x)
S=fresh(WELL);w=S['top_well_side_left']
if not w.get('cable_holes'):
    boolean(w,union([rod(p-WN,p+WN,WR,24) for p in WELL_AT.values()]),'DIFFERENCE');w['cable_holes']=1;save(WELL,S.values());print('two holes in',w.name)
S=fresh(OUTER);f,l=S['rear_fender'],S['fuel_lid']
if not l.get('catch'):
    boolean(f,rod(FE(-.8),FE(.8),.62,24),'DIFFERENCE',True);y=FE(-1.35)
    tab=paint(cut(union([hull(csg.X(OP[0]-.55,OP[0]+.55,y[1]-.0,10.9,.09,8),csg.X(OP[0]-.55,OP[0]+.55,y[1],y[2]-.55,.09,8))]),[hull(rod(FE(-2),FE(-.9),.36,16),rod(FE(-2)+A(0,0,.35),FE(-.9)+A(0,0,.35),.36,16))]),'zinc')
    Z={m.name.split('.')[0]:m for m in l.data.materials};t=csg.make('catch',tab,'zinc',bpy.context.scene.collection,Z);bpy.ops.object.select_all(action='DESELECT');t.select_set(True);l.select_set(True);bpy.context.view_layer.objects.active=l;bpy.ops.object.join()
    l['catch']=1;save(OUTER,[o for o in S.values()]);print('hole in',f.name,', catch on',l.name)
# ---------------- into the file of the locks
S=fresh(LOCKS);old=S['lock_trunk_cable'];MATS={m.name.split('.')[0]:m for m in bpy.data.materials};late=dict(old.items());keep={}
for n,(g,m,o) in dict(lock_trunk_cable=(*trunk(),None),lock_fuel_cable=(*fuel(),None),lock_fuel_opener=(opener(),None,None),lock_fuel_opener_nut=(nut(),None,None)).items():
    if n in S:bpy.data.objects.remove(S.pop(n))
    c=(CX,CY,CZ) if n=='lock_trunk_cable' else FE(4) if n=='lock_fuel_cable' else FE(0)
    b=csg.make(n,g.simplify(.002),'relayblk',bpy.context.scene.collection,MATS,40);b.data.transform(__import__('mathutils').Matrix.Translation([-float(q) for q in c]));b.location=[float(q) for q in c];b['sys']='x_locks';S[n]=b;b['late']=late.get('late',2)
    b.data.name=n;b.data.calc_loop_triangles();print(n,len(b.data.loop_triangles),'triangles',len(g.decompose()),'pieces')
save(LOCKS,S.values())
# ---------------- joints
T,Fu=trunk()[1],fuel()[1];M1,M2='manual 4553, place estimate','manual 4560, place estimate';R=lambda v:[round(float(q),3) for q in v]
def j(i,a,b,t,p,d,s,src,by='itself'):LJ[i]=dict(a=a,b=b,type=t,on='',at=R(p),dir=R(d),size=s,src=src,by=by)
for i in[i for i in LJ if i.startswith(('trunk.cable.','fuel.'))]:del LJ[i]
for k,ps,src,cl in(('trunk',T,M1,[(7,'rear_floor',(0,0,1),.27),(8,'rear_floor',(0,0,1),.27),(9,'rear_floor',(0,0,1),.27),(16,'rear_bulkhead',(0,0,1),.3),(25,'rear_wheelhouse_left',(0,0,1),.89),(28,'rear_wheelhouse_left',(0,0,1),1.62),(35,'rear_end_panel',(0,-1,0),1.1)]),
                   ('fuel',Fu,M2,[(7,'rear_floor',(0,0,1),.28),(8,'rear_floor',(0,0,1),.28),(16,'rear_bulkhead',(0,0,1),.3),(25,'rear_wheelhouse_left',(0,0,1),.89),(28,'rear_wheelhouse_left',(0,0,1),2.05)])):
    c,pre=f'lock_{k}_cable',f'{k}.cable'
    j(pre+'.lever',f'dash_{k}_lever',c,'bore',TAIL(k),(1,0,0),.2,src);j(pre+'.bracket','dash_opener_bracket',c,'bore',SEAT(k),ou,.44,src);j(pre+'.well','top_well_side_left',c,'bore',WELL_AT[k],WN,1.6,'estimate')
    for n,(i,s,d,h) in enumerate(cl,1):j(f'{pre}.clip_{n}',s,c,'clamp',A(*ps[i])-A(*d)*h,d,.5,'estimate')
j('fuel.opener','rear_fender','lock_fuel_opener','bore',FE(0),-OA,1.2,M2,['lock_fuel_opener_nut']);j('fuel.opener.nut','lock_fuel_opener','lock_fuel_opener_nut','thread',FE(-.35),-OA,1.1,M2);j('fuel.opener.nut_seat','rear_fender','lock_fuel_opener_nut','rest',FE(-.13),-OA,1.8,M2,'rests')
j('fuel.opener.cable','lock_fuel_opener','lock_fuel_cable','bore',FE(4),OA,.5,M2);j('fuel.opener.cable_end','lock_fuel_opener','lock_fuel_cable','bore',FE(2.5),OA,.4,M2);j('fuel.opener.catch','lock_fuel_opener','fuel_lid','rest',FE(-1.35),-OA,.6,M2,'rests')
open(JOBS+'/locks/anchors.json','w').write(json.dumps(LJ,indent=1,ensure_ascii=False)+'\n')
