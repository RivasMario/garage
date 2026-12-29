"""Checks of the second version on the joined file: joints (both surfaces present), overlaps at rest and in motion, neighbours, gaps to the carpet.
sh b.sh model/pd_floor_check.py [--sweep] [--wire] [--dash]        neighbours: steering column, crossbar, lock module, throwaway sheet (sheet2.py) or body/second/*.blend, rear floor draft"""
import bpy,sys,json,os,glob,itertools,math,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import manifold3d as m,pd_pose as PP
from mathutils import Vector as V;from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));I='/mnt/project-files/garage-app/incoming/';PL=json.load(open(R+'/model/place_pedals.json'))
bpy.ops.wm.read_factory_settings(use_empty=True);S={};T={};BB={};GRP={};PT={}
def bring(f,g,want=None,move=(0,0,0),pre=''):
    if not os.path.exists(f):print('missing',f);return
    with bpy.data.libraries.load(f) as(a,b):b.objects=[n for n in a.objects if want is None or n.startswith(want)]
    for o in b.objects:
        if o.type!='MESH' or not len(o.data.polygons):continue
        bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=o.data;me.calc_loop_triangles()
        v=np.array([o.matrix_world@q.co for q in me.vertices])+move;t=np.array([q.vertices for q in me.loop_triangles]);n=o.name
        n=pre+n;T[n]=BVHTree.FromPolygons([V(x) for x in v],t.tolist());q=m.Mesh64(v,t.astype('uint64'));q.merge();s=None
        try:s=m.Manifold(q)
        except Exception:pass
        S[n]=s if s is not None and s.status()==m.Error.NoError and not s.is_empty() else None;BB[n]=(v.min(0),v.max(0));GRP[n]=g;PT[n]=v
bring(R+'/work/x_pedals.blend','pedals');MY=list(S);print('objects',len(MY),'not closed:',[n for n in S if S[n] is None])
bring(I+'gauge-cluster/x_cluster.blend','column',('cluster_column',))
dash=[I+'center-trim/final-place/x_dash.blend'];bring(dash[0],'bar',('dash_crossbar','dash_lower'))
bring(I+'clutch-pedal/second/lock_module_moved.blend','lock',('lock_module',))
real=[I+'body/second/body.blend'];bring(real[0],'sheet',('body','cowl','front_pillar_left'))
print('sheet from',real or 'throwaway sheet2.py')
bring(R+'/work/baynuts.blend','bay');bring(I+'rear-body/x_rear_floor.blend','rear',('rear_floor','sill_left'))
PLUGS={'pwr_interlock_plug':('pwr.interlock_plug','pedal.interlock_plug'),'lamp_brake_switch_plug':('lamp.brake_switch_plug','pedal.brake_switch_plug')}      # plugs of the lights wiring, still at the place of the first version: put on the new seat points
_o=json.load(open(I+'wiring-lights/parts/c/anchors.json'));_n=json.load(open(R+'/out/anchors.json'))
for q,(a_,b_) in PLUGS.items():
    if b_ in _n:bring(I+'wiring-lights/parts/c/x_cabin_rear.blend','plug',(q,),np.array(_n[b_]['at'])-_o[a_]['at'])
def depth(a,b):
    """open sheet: how deep a corner of one mesh lies inside the other (odd number of walls on two of three rays)"""
    r=0;w=(0,0,0)
    for p,q in((a,b),(b,a)):
        lo,hi=BB[q];v=PT[p];v=v[((v>lo-.01)&(v<hi+.01)).all(1)];lo,hi=BB[p]
        for x in v:
            near=T[q].find_nearest(V(x))
            if near[3]<=max(r,.02) or near[3]>3:continue
            odd=0
            for d in((.31,.17,.93),(-.77,.4,-.3),(.2,-.9,.35)):
                o=V(x);d=V(d).normalized();n=0
                while n<60:
                    h=T[q].ray_cast(o,d)
                    if h[0] is None:break
                    n+=1;o=h[0]+d*2e-4
                odd+=n%2
            if odd>=2:r=near[3];w=x
    return round(float(r),3),[round(float(c),2) for c in w]
def pairs(names,say=.002,quiet=False):
    k=0
    for a,b in names:
        if any(BB[a][0][i]>BB[b][1][i]+.01 or BB[b][0][i]>BB[a][1][i]+.01 for i in range(3)):continue
        if S[a] is not None and S[b] is not None:
            x=S[a]^S[b]
            if x.volume()>say:
                k+=1
                if quiet:continue
                p=sorted(x.decompose(),key=lambda q:-q.volume());print('OVERLAP',a,b,round(x.volume(),4),'cm3',[(round(q.volume(),4),[round((q.bounding_box()[i]+q.bounding_box()[i+3])/2,2) for i in range(3)],[round(q.bounding_box()[i+3]-q.bounding_box()[i],2) for i in range(3)]) for q in p[:4] if q.volume()>say/4])
        else:
            x=T[a].overlap(T[b])
            if x:k+=1;dp=depth(a,b);k-=dp[0]<=.02;print('CROSSING (open mesh)',a,b,len(x),'triangle pairs, deepest point',dp,'cm')
    return k
O=sorted(S)
print('OWN PARTS, overlaps over .002 cm3:',pairs(itertools.combinations(sorted(MY),2)))
for g in('column','bar','lock','sheet','bay','rear','plug'):print('AGAINST',g,':',pairs([(a,b) for a in MY for b in O if GRP[b]==g]))
for n in O:
    if GRP[n] in('lock','column') and S[n] is not None:print('closest to',n,sorted((round(S[n].min_gap(S[k],4.),2),k) for k in O if GRP[k] not in(GRP[n],) and S[k] is not None)[:4])
for n in('pedal_harness','pedal_brake_bracket','pedal_bracket','pedal_brake_hardware'):print('closest to the cowl',n,round(min(T['cowl'].find_nearest(V(x))[3] for x in PT[n]),2))
J=json.load(open(R+'/out/anchors.json'));NM={'body':'SHEET','front_pillar_left':'PILLAR'} if not real else {}
ok=bad=skip=0;linked={}
for k,j in J.items():
    a,b=(NM.get(q,q) for q in(j.get('a'),j.get('b')))
    if a not in T or b not in T:skip+=1;print('other file:',k,a,b);continue
    p=V(j['at']);s=j['size'];w=max(s) if isinstance(s,list) else s;best=9;rad=w/2+.45;d=V(j['dir']);u=d.orthogonal().normalized();v=d.cross(u)
    for q in [p+(u*math.cos(t)+v*math.sin(t))*w/2*r+d*h for r in(0,.5,1) for t in np.linspace(0,2*math.pi,16,False) for h in(-.4,-.15,0,.15,.4)]:
        for X,Y in((a,b),(b,a)):
            c=T[X].find_nearest(q,rad)
            if c[0] is None or (c[0]-p).length>rad*1.5:continue
            e=T[Y].find_nearest(c[0],1)
            if e[0] is not None:best=min(best,e[3])
    if best>.05:bad+=1;print('APART',k,a,b,round(best,3))
    else:ok+=1;linked.setdefault(a,set()).add(b);linked.setdefault(b,set()).add(a)
print('JOINTS ok',ok,'apart',bad,'other file',skip)
W=json.load(open(I+'clutch-pedal/second/wall_joints.json'));print('wall joints: missing',[k for k in W if k not in J],'changed',[k for k in W if k in J and J[k]!=W[k]])
seen={'SHEET','PILLAR','body'};q=list(seen)
while q:
    for n in linked.get(q.pop(),()):
        if n not in seen:seen.add(n);q.append(n)
print('NO CHAIN TO THE SHEET:',[n for n in MY if n not in seen])
def turned(n,ax,deg):
    c_,s_=math.cos(math.radians(deg)),math.sin(math.radians(deg));return KEEP[n].transform(np.array([[1,0,0,0],[0,c_,s_,ax[0]-c_*ax[0]-s_*ax[1]],[0,-s_,c_,ax[1]+s_*ax[0]-c_*ax[1]]]))
KEEP=dict(S);KB=dict(BB)
def put(n,g):S[n]=g;b=g.bounding_box();BB[n]=(np.array(b[:3]),np.array(b[3:]))
if '--sweep' in sys.argv:
    Lk=[n for n in O if GRP[n]=='lock' and S[n] is not None];tn=np.array(PL['toe_dir'][1:]);tn/=np.linalg.norm(tn);nn=np.array((0,-tn[1],tn[0]))
    def run(title,mv,place,degs):
        st=[n for n in O if n not in mv and S[n] is not None]
        for d in degs:
            place(d);print(title,d,'overlaps',pairs([(x,y) for x in mv for y in st]),'| lock module',min((round(S[x].min_gap(S[y],5.),2),x[6:]) for x in mv for y in Lk),'| column',min((round(S[x].min_gap(S['cluster_column'],5.),2),x[6:]) for x in mv),'| foot rest',min(round(S[x].min_gap(S['pedal_footrest'],5.),2) for x in mv),'| carpet',min((round(S[x].min_gap(S['pedal_carpet'],8.),2),x[6:]) for x in mv))
        S.update(KEEP);BB.update(KB)
    SW=['pedal_'+n for n in PP.SWING if 'pedal_'+n in S];SL=['pedal_'+n for n in PP.SLIDE]
    def cl(d):
        dy,dz=PP.slide(d)
        for n in SW:put(n,turned(n,PP.PIV,d))
        for n in SL:put(n,KEEP[n].translate((0,dy,dz)))
        put('pedal_master_piston',KEEP['pedal_master_piston'].translate((0,dy,0)))
    run('CLUTCH',SW+SL+['pedal_master_piston'],cl,(0,6,12,18,23.5))
    # brake: the small parts of pedal_brake_hardware one by one. Rod, clevis, pin and clip go with the pin, stopper and pad nuts turn with the pedal, pivot parts stay, the return spring stretches (left out while it moves)
    bv=PL['brake']['pivot'];HW=KEEP['pedal_brake_hardware'].decompose();pin=PL['brake']['pin'];kind={}
    for i,q in enumerate(HW):
        a=q.bounding_box();c_=[(a[k]+a[k+3])/2 for k in range(3)];n=f'pedal_brake_hardware/{i}';KEEP[n]=q;kind[n]='turn' if c_[2]<-28 or (a[1]>66 and c_[2]<-11) else 'spring' if a[4]>72 else 'push' if c_[2]<-10 else 'still'
        S[n]=q;KB[n]=BB[n]=(np.array(a[:3]),np.array(a[3:]));GRP[n]='pedals'
    # rod with clevis and pin: cut from the nose behind the rubber boot, or the boot would move too
    print('brake hardware pieces',kind);full=S.pop('pedal_brake_hardware');fb=BB.pop('pedal_brake_hardware');Gf=GRP.pop('pedal_brake_hardware');O=sorted(S)
    print('BRAKE hardware pieces against arm and each other at rest:',pairs(list(itertools.combinations(list(kind)+['pedal_brake','pedal_brake_pad'],2))))
    y0=60.95
    for n in [n for n in kind if kind[n]=='push' and BB[n][0][1]<58]:
        a,b=KEEP[n].split_by_plane((0,1,0),y0);KEEP[n]=S[n]=a;KB[n]=BB[n]=(np.array(a.bounding_box()[:3]),np.array(a.bounding_box()[3:]))
        n2=n+'nose';KEEP[n2]=S[n2]=b;kind[n2]='nose';KB[n2]=BB[n2]=(np.array(b.bounding_box()[:3]),np.array(b.bounding_box()[3:]));GRP[n2]='pedals'
    def bk(d):
        t=math.radians(d);a,b=pin[0]-bv[0],pin[1]-bv[1];dy,dz=a*math.cos(t)+b*math.sin(t)-a,-a*math.sin(t)+b*math.cos(t)-b
        for n in ['pedal_brake','pedal_brake_pad']+[n for n in kind if kind[n]=='turn']:put(n,turned(n,bv,d))
        for n in kind:
            if kind[n]=='push':put(n,KEEP[n].translate((0,dy,dz)))
            if d and kind[n] in('spring','nose'):put(n,KEEP[n].translate((0,0,500)))                      # spring stretches, rubber boot folds
    O=sorted(S);run('BRAKE',['pedal_brake','pedal_brake_pad']+[n for n in kind if kind[n] in('turn','push')],bk,(0,5,10,15,17.25))
    for n in kind:
        for D_ in(S,KEEP,BB,KB,GRP):D_.pop(n,None)
    S['pedal_brake_hardware']=full;BB['pedal_brake_hardware']=fb;GRP['pedal_brake_hardware']=Gf;O=sorted(S)
    def tree(n,ax,d):
        g=turned(n,ax,d).to_mesh64();return BVHTree.FromPolygons([V(x) for x in np.array(g.vert_properties)[:,:3]],np.array(g.tri_verts).tolist())
    SH=[n for n in T if GRP[n]=='sheet']                                        # open meshes: surface against surface
    def shell(title,names,ax,degs):
        for d in degs:print(title,d,'against the sheet:',[(n[6:],q,len(x)) for n in names for q in SH for x in[tree(n,ax,d).overlap(T[q])] if x] or 'free')
    shell('CLUTCH',SW,PP.PIV,(0,6,12,18,23.5));shell('ACCELERATOR',['pedal_accelerator'],PL['accelerator']['spindle'],(0,5,10,15));shell('BRAKE',['pedal_brake','pedal_brake_pad'],bv,(0,5,10,15,20))
    for d in np.arange(10,20.1,.25):
        if any(tree('pedal_brake',bv,d).overlap(T[q]) for q in SH) or (turned('pedal_brake',bv,d)^KEEP['pedal_brake_bracket']).volume()>1e-4:print('brake arm free of field and plate up to',d-.25);break
    av=PL['accelerator']['spindle'];run('ACCELERATOR',['pedal_accelerator'],lambda d:put('pedal_accelerator',turned('pedal_accelerator',av,d)),(0,5,10,15))
    # pad middle to the carpet: straight forward at rest, square to the slope when pressed
    C=T['pedal_carpet']
    for n,x,mid,piv,dg in(('clutch',PL['clutch']['pad_x'],PL['clutch']['pad_mid_rest'],PP.PIV,23.5),('brake',PL['brake']['pad_x'],PL['brake']['pad_mid_rest'],bv,20)):
        h=C.ray_cast(V((x,mid[0]-1.5,mid[1])),V((0,-1,0)));print(n,'pad middle',(x,*mid),'forward to the carpet',[round(v,3) for v in h[0]],'distance',round(mid[0]-h[0].y,2))
        t=math.radians(dg);a,b=mid[0]-piv[0],mid[1]-piv[1];p=(piv[0]+a*math.cos(t)+b*math.sin(t),piv[1]-a*math.sin(t)+b*math.cos(t))
        h=C.ray_cast(V((x,*(np.array(p)-nn[1:]*1.0))),V(tuple(-nn)));print(n,'pressed',dg,'pad middle',[round(v,3) for v in p],'square to the carpet',[round(v,3) for v in h[0]],'distance',round((V((x,*p))-h[0]).length,2))
if '--wire' in sys.argv:
    bring(I+'wiring/x_wiring.blend','wire');O=sorted(S);print('AGAINST WIRING (their job):',[(a[6:],b,len(T[a].overlap(T[b]))) for a in MY for b in O if GRP[b]=='wire' and T[a].overlap(T[b])])
if '--dash' in sys.argv:
    bring(dash[0],'dash',('dash_lower','dash_upper'));bring(I+'gauge-cluster/x_cluster.blend','cl',('cluster_hood','cluster_harness','cluster_plug','cluster_cover'));print('AGAINST DASH AND CLUSTER:',[(a[6:],b,len(T[a].overlap(T[b]))) for a in MY for b in T if GRP[b] in('dash','cl') and T[a].overlap(T[b])])
