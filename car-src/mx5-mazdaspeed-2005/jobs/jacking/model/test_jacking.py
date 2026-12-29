"""Proof of work/x_jacking.blend against the brief and against the real parts.   python3 model/test_jacking.py"""
import manifold3d as m3,bpy,json,math,os,sys,time,numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import x_jacking as X
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));I='/mnt/project-files/garage-app/incoming/';t0=time.time();bad=[];C=bpy.context.scene.collection
def ck(n,ok,txt):print('ok  ' if ok else 'FAIL',n,'|',txt);ok or bad.append(n)
def bring(f):
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    r=[o for o in b.objects if o and o.type=='MESH' and len(o.data.polygons)];[C.objects.link(o) for o in r];return r
mine={o.name:o for o in bring(X.OUTB+'/x_jacking.blend')}
car=[o for f in('chassis/x_rear_underside.blend','body/model-src/parts/body.blend',os.environ.get('TRAY','undertray/x_undertray.blend'),'exterior/x_exterior.blend','chassis/x_rear_corner.blend','chassis/x_front_corner.blend','chassis/x_wheels.blend') for o in bring(f if f[0]=='/' else I+f)]
for o in car:
    if o.name=='subframe':o.location.y+=float(os.environ.get('TRAY_DY','0'))
bpy.context.view_layer.update()
bpy.context.view_layer.update();J=json.load(open(X.OUTP+'/poses.json'))
def arr(o,M=None):
    v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);M=np.array(M if M is not None else o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def faces(o):return [tuple(p.vertices) for p in o.data.polygons]
def dense(o,v,h=.6):
    """points on every edge"""
    e=np.empty(len(o.data.edges)*2,int);o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2);a,b=v[e[:,0]],v[e[:,1]];n=np.maximum(1,np.ceil(np.linalg.norm(b-a,axis=1)/h).astype(int));i=np.repeat(np.arange(len(e)),n);k=np.concatenate([np.arange(q)/q for q in n]);return np.r_[v,a[i]+(b[i]-a[i])*k[:,None]]
def solid(v,f):
    m=m3.Mesh64(v.astype(float),np.array([(q[0],q[i],q[i+1]) for q in f for i in range(1,len(q)-1)]).astype('uint64'));m.merge();return m3.Manifold(m)
def pose(n,up):
    o=mine[n]
    if not up:return o.matrix_world.copy()
    k,p=n.rsplit('_',1);q=J[k][p];pv=V(q['pivot']);return Matrix.Translation(pv+V(q['move']))@Matrix.Rotation(math.radians(q['angle']),4,V(q['axis']))@Matrix.Translation(-pv)@o.matrix_world
CT=[]
for o in car:v=arr(o);CT.append((o.name,v.min(0),v.max(0),BVHTree.FromPolygons(v.tolist(),faces(o))))
def against(v,f,pts,far=2.0):
    """(parts it cuts, nearest part within far)"""
    lo,hi=v.min(0)-far,v.max(0)+far;T=BVHTree.FromPolygons(v.tolist(),f);cutp=[];near=(9,'-',None)
    for n,a,b,t in CT:
        if (a>hi).any() or (b<lo).any():continue
        c=len(T.overlap(t));c and cutp.append((n,c))
        q=pts[((pts>a-far)&(pts<b+far)).all(1)]
        for p in q[::3]:
            h=t.find_nearest(V(p),near[0])
            if h[0] is not None and h[3]<near[0]:near=(h[3],n,[round(float(x),1) for x in p])
    return cutp,near
names=[f'{k}{p}' for k in('jack_front_','jack_rear_') for p in('frame','arm','saddle','handle')]+[f'{k}{s}' for k in('stand_front','stand_rear','chocks_front','chocks_rear') for s in('','_r')]
ck('object names',set(names)==set(mine),f'{len(mine)} objects')
TD=float(os.environ.get('TRAY_DY','0'))   # how far crossmember and undertray have moved from the first version of the body
FL=[(-62,-56.5),(-52,-57.4),(-48,-59.5),(-44,-61.6),(-40,-63.5),(-36,-66.4),(-4,-66.4),(0,-64.5),(4,-62.6),(5.7,-62.6),(6.2,-60.4),(14,-60.4)];FL=FL[:1]+[(y+TD,z) for y,z in FL[1:]]      # between the brief's y 4 and y 8: the tray's rear edge, measured on tray_cover (a step at y 5.7..6.2, not a slope)
def rear_lim(x,y):
    l=np.full(len(x),99.);m=(np.abs(x)>=7)&(np.abs(x)<=23)&(y>=224)&(y<=275);l[m]=-59
    for a,b,z in((230,234,-66),(262,267,-63.3),(275,283,-57.9),(284,292,-51),(300,336,-50)):m=(y>=a)&(y<=b);l[m]=np.minimum(l[m],z)
    return l
for k,lift,sg in(('jack_front',X.FRONT_LIFT,-1),('jack_rear',X.REAR_LIFT,1)):
    for up in(0,1):
        g=X.GROUND-(X.LIFT if up else 0);P={p:arr(mine[f'{k}_{p}'],pose(f'{k}_{p}',up)) for p in('frame','arm','saddle','handle')};w=f'{k} '+('raised' if up else 'home')
        s=P['saddle'];top=s[s[:,2]>s[:,2].max()-.01];ck(w+': pad on its point',abs(s[:,2].max()-lift[2])<.05 and np.hypot(*(top[:,:2].mean(0)-lift[:2]))<.05 and len(top)>50,f'pad top z {s[:,2].max():.3f} (point {lift[2]}), flat land {np.ptp(top[:,0]):.1f} x {np.ptp(top[:,1]):.1f}, y {s[:,1].min():.2f}..{s[:,1].max():.2f}')
        # bore in the saddle, ends of the arm's pin: found in the meshes, not from the matrices
        r0=np.hypot(s[:,1]-lift[1],s[:,2]-(lift[2]-X.SAD));m=s[r0<.74];c1=(m.min(0)+m.max(0))/2;a=P['arm'];sh=np.array(J[k]['frame']['pivot'])+(np.array(J[k]['frame']['move']) if up else 0);m=a[(np.abs(a[:,0])>4.1)&(np.hypot(a[:,1]-sh[1],a[:,2]-sh[2])>54)];c2=(m.min(0)+m.max(0))/2;d=np.hypot(*(c1-c2)[1:]);ck(w+': arm tip at the saddle pin',d<.1,f'{d:.4f} cm apart')
        f=P['frame'];u=(f[:,1]-f[:,1].mean());lowp=f[f[:,2]<g+.02];ys=lowp[:,1]*sg
        pv=a[(np.abs(np.abs(a[:,0])-6.75)<.01)];pvc=(pv.min(0)+pv.max(0))/2;sh=np.array(J[k]['frame']['pivot'])+(np.array(J[k]['frame']['move']) if up else 0)
        ck(w+': frame on the ground',abs(f[:,2].min()-g)<.02 and np.ptp(ys)>60 and np.ptp(lowp[:,0])>20,f'lowest {f[:,2].min():.3f} (ground {g}), wheels touch {np.ptp(ys):.1f} apart along the jack, {np.ptp(lowp[:,0]):.1f} across')
        ck(w+': arm on its shaft',np.hypot(*(pvc-sh)[1:])<.05,f'{np.hypot(*(pvc-sh)[1:]):.4f} cm')
        mn=(99,);cu=[];ne=(9,)
        for p,v in P.items():
            o=mine[f'{k}_{p}'];q=dense(o,v)
            if sg<0:m=(np.abs(q[:,0])<=20)&(q[:,1]>=-62)&(q[:,1]<=14);z=np.interp(q[m,1],*zip(*FL))
            else:m=np.ones(len(q),bool);z=rear_lim(q[:,0],q[:,1])
            if m.any():
                e=z-q[m,2]
                if p=='saddle' and sg<0:e=np.where(q[m,2]>lift[2]-.02,99,e)
                i=e.argmin();mn=min(mn,(round(float(e[i]),2),p,[round(float(x),1) for x in q[m][i]]))
            c,n=against(v,faces(o),q if p!='saddle' else q[q[:,2]<lift[2]-.6]);ne=min(ne,(round(n[0],2),p,*n[1:]),key=lambda t:t[0]);cu+=[(p,*x) for x in c if not(p=='saddle' and x[0] in('subframe','differential','differential_cover'))]
        ck(w+': under the listed undersides',mn[0]>0,f'least gap {mn}');ck(w+': no real part cut',not cu,f'{cu or "none"}; nearest {ne}')
        F=mine[f'{k}_frame'];A=mine[f'{k}_arm']
        if sg>0:                                                                            # arm swings free in the frame: only its shaft may touch
            S=solid(a,faces(A))^solid(P['frame'],faces(F));S=S-m3.Manifold.cylinder(40,1.52,1.52,48,True).rotate((0,90,0)).translate(tuple(float(x) for x in sh));q=dense(A,a,.8);q=q[np.hypot(q[:,1]-sh[1],q[:,2]-sh[2])>2.6];t=BVHTree.FromPolygons(P['frame'].tolist(),faces(F));h=[x for p_ in q for x in[t.find_nearest(V(p_),1.5)[3]] if x is not None]
            ck(w+': arm free in the frame',S.volume()<1e-3,f'shared volume outside the shaft {max(0,S.volume()):.4f} cm3, least gap away from the shaft {min(h) if h else 1.5:.2f}')
# real underside at the lift points
for k,l,ns in(('front',X.FRONT_LIFT,('subframe',)),('rear',X.REAR_LIFT,('differential','differential_cover','differential_cover_bolts','differential_drain_plug'))):
    t=[c for c in CT if c[0] in ns];z=[];lo=min(c[1][2] for c in t if c[0] in('subframe','differential','differential_cover'))
    for a in np.linspace(-3,3,25):
        for b in np.linspace(-3,3,25):
            if math.hypot(a,b)<=2.9:h=[c[3].ray_cast(V((l[0]+a,l[1]+b,-90)),V((0,0,1)))[0] for c in t];h=[q.z for q in h if q];z.append(min(h) if h else 99)
    z=np.array(z)-l[2];ck(f'{k}: pad meets the real part',abs(z.min())<=.06,f'lowest metal over the pad {z.min():+.3f} from the lift point, {100*(z<.1).mean():.0f}% of the pad within .1; lowest point of the casting z {lo:.2f}')
v=arr(mine['stand_front']);sx=v[:,0]-X.STAND_X;g=X.GROUND-X.LIFT;h=.5;fl=v[(np.abs(np.abs(sx)-h)<.01)&(np.abs(v[:,1]-X.STAND_Y[0])<4.6)&(v[:,2]>g+37)]
ck('stand: slot floor',abs(fl[:,2].min()-X.SEAM_Z)<.01,f'z {fl[:,2].min():.3f}, {fl[:,2].min()-g:.2f} above the raised ground; slot {2*h:.2f} wide for the {X.SEAM_T} seam')
ck('stand: shoulders',abs(v[:,2].max()-X.SHOULDER_Z)<.01,f'z {v[:,2].max():.3f}');ck('stand: on the ground',abs(v[:,2].min()-g)<.01,f'z {v[:,2].min():.3f}; footprint {np.ptp(v[v[:,2]<g+.6][:,0]):.1f} x {np.ptp(v[v[:,2]<g+.6][:,1]):.1f}')
for n in names[8:]:
    o=mine[n];v=arr(o);w=X.WHEELS['front' if 'front' in n else 'rear'];c,ne=against(v,faces(o),v)
    if 'stand' in n:
        sx=1 if n[-2:]!='_r' else -1;ck(n+': place',abs(v[:,1].min()+v[:,1].max()-2*X.STAND_Y['rear' in n])<1.5 and (v[:,0].max() if sx>0 else -v[:,0].min())>X.STAND_X+16,f'lever ends at x {v[:,0].max() if sx>0 else v[:,0].min():.1f} (outboard)');ck(n+': no real part cut',not c,f'{c or "none"}; nearest {ne[0]:.2f} {ne[1]}')
    else:
        q=dense(o,v,.3);r=np.hypot(q[:,1]-w[1],q[:,2]-X.AXLE_Z);a,b=(r[q[:,1]<w[1]].min(),r[q[:,1]>w[1]].min());ck(n+': touches the tire, not in it',all(-.005<x-X.TIRE_R<.05 for x in(a,b)),f'gap to radius {X.TIRE_R}: {a-X.TIRE_R:.3f} / {b-X.TIRE_R:.3f}');ck(n+': flat on the ground',abs(v[:,2].min()-X.GROUND)<.01,f'z {v[:,2].min():.3f}');ck(n+': no real part cut',not c,f'{c or "none"}; nearest {ne[0]:.3f} {ne[1]}')
sh={o.data.name:0 for o in mine.values()};ck('shared meshes',len(sh)==6,f'{len(sh)} meshes for {len(mine)} objects')
print(f'{time.time()-t0:.0f} s','ALL PASSED' if not bad else f'{len(bad)} FAILED: {bad}');sys.exit(bool(bad))
