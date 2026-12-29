"""Moving tests of the door lock parts: glass, rear guide, claw, and taking the latch out through the rear upper hole of the inner panel.
python3 model/test_locks_door.py [seconds for the search]"""
import sys,time,json,math;SEC=float(sys.argv[1]) if len(sys.argv)>1 else 60
sys.argv=['x']
import check_locks as C,numpy as np
from csg import poly2
sys.path.insert(0,'/mnt/project-files/garage-app/incoming/power-windows');import door_shape as D
I=json.load(open(D.__file__.replace('door_shape.py','interface.json')));O=C.O
gx=lambda z:D.G_X-D.G_R+np.sqrt(D.G_R**2-(z-D.G_Z)**2)
def glass(q,down):
    """distance of points to the glass, lowered by `down` cm"""
    P=np.array(D.GLASS,float)-np.array((D.SLOPE*down,down));u=poly2(q[:,1:],P);w=np.abs(q[:,0]-gx(q[:,2]))-D.G_T/2;return np.where(u<=0,np.maximum(w,0),np.hypot(u,np.maximum(w,0)))
inside=[n for n in O if n not in('lock_switch','lock_pillar','lock_striker','lock_striker_screws')]
def thin(q,s):return q[np.unique(np.round(q/s).astype(int),axis=0,return_index=True)[1]]
def pts(n):return thin(O[n].s,.12)
r={}
for n in inside:
    for d in np.linspace(0,D.TRAVEL,71):
        v=glass(pts(n),d);i=v.argmin()
        if v[i]<r.get(n,(9e9,))[0]:r[n]=(v[i],d,pts(n)[i].round(1).tolist())
print('GLASS, whole travel: smallest gaps cm');[print(f'  {n:22s}{v[0]:6.2f}  glass lowered {v[1]:.1f}, at {v[2]}') for n,v in sorted(r.items(),key=lambda k:k[1][0])[:8]]
a,b=np.array(I['rear_glass_guide']['line']);w=I['rear_glass_guide']['width'];r={}
for n in inside:
    q=pts(n);t=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1)[:,None];k=q-a-t*(b-a);v=np.hypot(np.maximum(np.abs(k[:,1])-w/2,0),np.maximum(np.abs(k[:,0])-.7,0));r[n]=v.min()   # channel w wide, 1.4 deep (depth estimate)
print('REAR GUIDE (width from the interface, 1.4 deep): smallest gaps',{n:round(float(v),2) for n,v in sorted(r.items(),key=lambda k:k[1])[:5]})
# claw and pawl turning
import manifold3d as m
S=lambda p:m.Manifold(m.Mesh64(p.v.astype('d'),p.t.astype('uint64')));turn=lambda g,p,a:g.translate(tuple(-p)).rotate((0,a,0)).translate(tuple(p))
cl,pw,la=S(O['lock_latch_claw']),S(O['lock_latch_pawl']),S(O['lock_latch']);cp,pp=np.array(C.at('latch.claw')),np.array(C.at('latch.pawl'));base=(cl^la).volume(),(pw^la).volume()
w=[]
for a_ in range(0,46,3):w.append((round((turn(cl,cp,a_)^la).volume(),4),round((turn(cl,cp,a_)^turn(pw,pp,28)).volume(),4)))
print('CLAW 0..45 deg about +y: shared volume with latch, most',max(x[0] for x in w),'; with the pawl turned +28 deg, most',max(x[1] for x in w),'; pawl turned, with latch',round(max((turn(pw,pp,q)^la).volume() for q in range(0,29,4)),4))
x_=turn(pw,pp,28)^la;print('   pawl/latch',[round(v,2) for v in x_.bounding_box()] if x_.volume()>1e-3 else 'free')
# taking the latch out
def rx(p,c,deg):a=math.radians(deg);R=np.array(((1,0,0),(0,math.cos(a),-math.sin(a)),(0,math.sin(a),math.cos(a))));return (p-c)@R.T+c
from scipy.spatial import cKDTree
H=I['access_holes_inner_panel_yz']['rear_upper'];(hy,hz),(hw,hh)=H['middle'],H['size'];CR=1.5
def hole(u):q=np.abs(u-np.array((hy,hz)))-np.array((hw/2-CR,hh/2-CR));return np.minimum(q.max(1),0)+np.linalg.norm(np.maximum(q,0),axis=1)-CR
zs=np.linspace(-52,1,400);sk=np.array([[D.skin_x(y,z) for z in zs] for y in np.linspace(140,192,105)])
KEY=cKDTree(thin(np.vstack([O['lock_key_cylinder'].s,O['lock_key_switch'].s[(O['lock_key_switch'].s[:,1]<182.4)]]),.1))   # without the pigtail, which is unplugged and laid aside
LEV=np.array(I['outer_handle']['release_lever_end'])
def clear(q):
    d2=hole(q[:,1:]);dx=np.maximum(np.maximum(69-q[:,0],q[:,0]-69.1),0);pan=np.where(d2<0,np.hypot(d2,dx),dx)
    i=np.clip(((q[:,1]-140)*2).astype(int),0,104);k=np.clip(((q[:,2]+52)/53*399).astype(int),0,399);s=np.where(q[:,0]>69,sk[i,k]-.2-q[:,0],99)
    g=glass(q,0);r={'inner panel':pan.min(),'skin':s.min(),'closed glass':g.min(),'shut face':np.where(q[:,0]>69,190.3-q[:,1],99).min(),'handle lever end':(np.linalg.norm(q-LEV,axis=1)-.4).min(),'room kept free for the window rail (y<153)':np.where(q[:,0]>69.1,q[:,1]-153,99).min()}
    r['key cylinder and switch']=KEY.query(q)[0].min();return r
rods={'lock_rod_handle':('handle_rod.latch',+1),'lock_rod_key':('key_rod.latch',+1),'lock_rod_bellcrank':('bellcrank_rod.latch',+1)}
def assembly(ang,s):
    o=[thin(O[n].s,s) for n in('lock_latch','lock_latch_claw','lock_latch_pawl','lock_actuator')]
    for (n,(j,_)),a in zip(rods.items(),ang):o.append(rx(thin(O[n].s,min(s,.35)),np.array(C.at(j)),a))
    return np.vstack(o)
def pose(q,c):
    from mathutils import Euler;R=np.array(Euler(c[3:]).to_matrix());return (q-CEN)@R.T+CEN+c[:3]
CEN=np.array((74,186.5,-20.))
def search(ang,need,sec,seed=1):
    q=assembly(ang,.55);rng=np.random.default_rng(seed);W=np.array((1,1,1,6,6,6.));ok=lambda c:min(clear(pose(q,c)).values())>=need
    s=np.array((0,-need-.05,0,0,0,0.));t0=time.time()
    if not ok(s):
        s=np.array((0,-1.,-.2,0,0,0.))
        if not ok(s):return None,clear(pose(q,s))
    N=[s];PA=[-1];lo=np.array((-26,-27,-8,-1.6,-1.6,-1.6));hi=np.array((3,0,8,1.6,1.6,1.6));NP=np.array([s*W])
    while time.time()-t0<sec:
        g=rng.uniform(lo,hi) if rng.random()>.2 else np.r_[rng.uniform((-26,-26,-3),(-20,-20,3)),rng.uniform(-.8,.8,3)]
        i=int(((NP-g*W)**2).sum(1).argmin());c=N[i]
        for _ in range(60):
            d=(g-c)*W;L=np.linalg.norm(d)
            if L<.05:break
            n=c+(g-c)*min(1,.5/L)
            if not ok(n):break
            N.append(n);PA.append(i);i=len(N)-1;c=n;NP=np.vstack([NP,n*W])
            if pose(q,c)[:,0].max()<68.6:
                p=[];
                while i>=0:p.append(N[i]);i=PA[i]
                return p[::-1],len(N)
    return None,len(N)
def shorten(p,q,need,n=400,seed=2):
    rng=np.random.default_rng(seed);W=np.array((1,1,1,6,6,6.));ok=lambda c:min(clear(pose(q,c)).values())>=need
    for _ in range(n):
        if len(p)<3:break
        i,j=sorted(rng.integers(0,len(p),2))
        if j-i<2:continue
        k=int(np.linalg.norm((p[j]-p[i])*W)/.4)+1;s=[p[i]+(p[j]-p[i])*t/k for t in range(1,k)]
        if len(s)<j-i-1+1 and all(ok(c) for c in s):p=p[:i+1]+s+p[j:]
    return p
if __name__=='__main__':
    import functools;print=functools.partial(print,flush=True)
    for name,ang in(('rods left standing, only unhooked (turned 12 deg down)',(12,12,0)),('rods folded forward against the actuator',(60,55,75))):
        for need in(.42,.3,.2):
            p,i=search(ang,need,SEC/3)
            if p is None:print(f'OUT, {name}, {need} cm asked: no way found',{k:round(float(v),2) for k,v in i.items()} if isinstance(i,dict) else f'{i} places tried');continue
            p=shorten(p,assembly(ang,.55),need);Q=assembly(ang,.12);fine=[p[0]]
            for x,y in zip(p,p[1:]):fine+=[x+(y-x)*t/3 for t in(1,2,3)]
            r={}
            for c in fine:
                for k,v in clear(pose(Q,c)).items():r[k]=min(r.get(k,9e9),float(v))
            print(f'OUT, {name}: way found, {len(fine)} places tested, smallest gaps cm',{k:round(v,2) for k,v in r.items()})
            K=[p[k] for k in np.linspace(0,len(p)-1,7).astype(int)];print('   moves (x,y,z cm; turns deg about x,y,z at',CEN.tolist(),'):',[[*np.round(c[:3],1).tolist(),*np.round(np.degrees(c[3:])).astype(int).tolist()] for c in K]);break
