"""Brake bleeding kit: clear hose, catch bottle and box-end wrench for the front and rear caliper.
  python3 kit.py [--anchors ANCHORS.json] [--src FOLDER] [--out FOLDER] [--front dx,dy,dz] [--rear dx,dy,dz] [--no-check]
Every place comes from the joints FRONT/REAR _bleeder.caliper and the caliper joint in ANCHORS.json; the bleeder's hexagon and
nipple are measured in x_front_corner.blend / x_rear_corner.blend in FOLDER. --front / --rear move that corner's kit
(and the surroundings it is checked against). cm, x = driver's side, y = rearward, z = up."""
import bpy,bmesh,sys,os,json,math,argparse
import numpy as np, manifold3d as m3
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));M=m3.Manifold;rad=math.radians
vec=lambda s:V([float(q) for q in s.split(',')])
ap=argparse.ArgumentParser()
ap.add_argument('--anchors',default='/root/w/ch/anchors.json');ap.add_argument('--src',default='/root/w/src');ap.add_argument('--out',default=HERE)
ap.add_argument('--front',type=vec,default=V((0,0,0)));ap.add_argument('--rear',type=vec,default=V((0,0,0)));ap.add_argument('--no-check',action='store_true')
_argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else (sys.argv[1:] if os.path.basename(sys.argv[0])=='kit.py' else [])
for _k in('--front','--rear'):                                                                     # lets a value start with a minus
    if _k in _argv[:-1]:_i=_argv.index(_k);_argv[_i:_i+2]=[_k+'='+_argv[_i+1]]
OPT=ap.parse_args(_argv)

# ------------------------------------------------------------------ what differs between front and rear
# route: way of the hose between nipple and bottle, from the caliper joint. bottle: middle of its bottom, from the caliper joint.
SPEC={
 'front':dict(caliper='front_brake_caliper.pin',rest=120,tilt=6,L=12.,push=.74,bottle=(-13.,10.5,-34.64),route=[(-6.5,1.5,3.5),(-9.,6.,4.),(-12.,10.,0.),(-13.,10.5,-12.)]),
 'rear': dict(caliper='rear_brake_caliper.support',rest=120,tilt=12,L=11.,push=.8,bottle=(-12.5,-5.5,-34.38),route=[(-5.,.5,5.),(-9.,-2.5,5.),(-11.5,-4.8,-2.),(-12.5,-5.5,-12.)]),
}
SWING=60                         # degrees the wrench must be free to turn, from its rest angle the way that opens the bleeder
OD,ID=.8,.5                      # hose
FLOOR_H=13.2                     # bottle with cap

# ------------------------------------------------------------------ materials (same recipe as model-src/model/base.py)
MATS={}
def mat(n,c,rough,metal=0,alpha=1,uvs=1):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];f=lambda x:(x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4)
    b.inputs['Base Color'].default_value=(*[f(x) for x in c],1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if alpha<1:b.inputs['Alpha'].default_value=alpha;m.surface_render_method='BLENDED'
    m.use_backface_culling=n=='bleed_clear';m['uvs']=uvs;MATS[n]=m          # glass: only the faces turned to the eye
def materials():
    mat('bleed_clear',(168,182,184),.12,0,.35);mat('bleed_fluid',(178,138,58),.25)
    mat('bleed_cap',(34,35,38),.5);mat('bleed_mark',(240,242,240),.6);mat('bleed_wrench',(196,198,200),.24,.95)

# ------------------------------------------------------------------ mesh helpers
class Geo:
    """faces of one object, collected from closed shells"""
    def __init__(s):s.v=[];s.f=[];s.m=[]
    def add(s,vs,fs,m):
        b=len(s.v);s.v+=[V(v) for v in vs];s.f+=[tuple(b+i for i in f) for f in fs];s.m+=[m]*len(fs)
    def man(s,g,m):
        q=g.to_mesh();s.add(np.asarray(q.vert_properties)[:,:3].tolist(),np.asarray(q.tri_verts).tolist(),m)
    def obj(s,n,origin,ang=35):
        me=bpy.data.meshes.new(n);me.from_pydata([v-origin for v in s.v],[],s.f);names=list(dict.fromkeys(s.m))
        for k in names:me.materials.append(MATS[k])
        me.polygons.foreach_set('material_index',[names.index(k) for k in s.m]);me.update()
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=rad(ang))
        l=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            ax=max(range(3),key=lambda i:abs(p.normal[i]));u,v=((1,2),(0,2),(0,1))[ax]
            for i in p.loop_indices:q=me.vertices[me.loops[i].vertex_index].co;l.data[i].uv=(q[u]*.2,q[v]*.2)
        o=bpy.data.objects.new(n,me);o.location=origin;bpy.context.scene.collection.objects.link(o)
        t=bpy.data.objects.new(n+'_r',me);t.location=(-origin.x,origin.y,origin.z);t.scale=(-1,1,1);bpy.context.scene.collection.objects.link(t);return o
def revolve(prof,o,seg):
    """closed shell around the vertical through o. prof runs up the outside; it starts and ends on the axis, or closes on itself (ring)"""
    if prof[0]!=prof[-1] and (prof[0][0]>0 or prof[-1][0]>0):prof=prof+[prof[0]]
    ring=prof[0]==prof[-1];pr=prof[:-1] if ring else prof;vs=[];ix=[];fs=[]
    for r,h in pr:
        if r<1e-6:ix.append([len(vs)]*seg);vs.append(V((o[0],o[1],o[2]+h)));continue
        ix.append(list(range(len(vs),len(vs)+seg)));vs+=[V((o[0]+r*math.cos(2*math.pi*j/seg),o[1]+r*math.sin(2*math.pi*j/seg),o[2]+h)) for j in range(seg)]
    n=len(ix)
    for i in range(n if ring else n-1):
        a,b=ix[i],ix[(i+1)%n]
        for j in range(seg):
            k=(j+1)%seg;f=list(dict.fromkeys((a[j],a[k],b[k],b[j])))
            if len(f)>2:fs.append(tuple(f))
    return vs,fs
def sweep(P,T,rads,seg,closed_ring):
    """tube shells along P with tangents T; rads(i) = radii of the ring at i: one (solid column) or outer and inner (hose wall)"""
    x=T[0].orthogonal().normalized();F=[]
    for t in T:x=(x-t*x.dot(t)).normalized();F.append((x.copy(),t.cross(x)))
    n=len(P);R=[(i,rads[i][0]) for i in range(n)]+([(i,rads[i][1]) for i in reversed(range(n))] if closed_ring else [])
    vs=[P[i]+(F[i][0]*math.cos(2*math.pi*j/seg)+F[i][1]*math.sin(2*math.pi*j/seg))*r for i,r in R for j in range(seg)];k=len(R);fs=[]
    for i in range(k if closed_ring else k-1):
        a=i*seg;b=(i+1)%k*seg;fs+=[(a+j,a+(j+1)%seg,b+(j+1)%seg,b+j) for j in range(seg)]
    if not closed_ring:fs+=[tuple(range(seg))[::-1],tuple(range((k-1)*seg,k*seg))]
    return vs,fs

# ------------------------------------------------------------------ surroundings and the bleeder as modeled
def tree(o,off=V((0,0,0))):
    me=o.data;w=o.matrix_world;return BVHTree.FromPolygons([w@v.co+off for v in me.vertices],[p.vertices for p in me.polygons])
def corner(f):
    with bpy.data.libraries.load(f'{OPT.src}/x_{f}_corner.blend') as (a,b):b.objects=[n for n in a.objects]
    g=[o for o in b.objects if o and o.type=='MESH']
    for o in g:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();return {o.name:o for o in g}
def bleeder(f,A,obs):
    """joint of the bleeder and its measured hexagon and nipple (heights s along the axis from the joint)"""
    j=A[f+'_bleeder.caliper'];p=V(j['at']);d=V(j['dir']).normalized();o=obs[f+'_bleeder'];C=[o.matrix_world@v.co for v in o.data.vertices]
    x=d.orthogonal().normalized();y=d.cross(x)
    cen=sum(C,V())/len(C);off=(cen-p);off-=d*off.dot(d)
    s=[(c-p).dot(d) for c in C];top=max(s)
    want=(V(A[f+'_bleeder_cap.bleeder']['at'])-p).dot(d);want+=dict(front=.29,rear=.4)[f]          # the cap joint sits this far under the tip
    fix=off+d*(top-want)
    if fix.length>.05:print(f'NOTE {f}: corner file and joints are {fix.length:.2f} cm apart; the file is taken as moved to the joints')
    else:fix=V((0,0,0))
    q=[(round((c-p-fix).dot(d),2),(c-p-fix).dot(x),(c-p-fix).dot(y)) for c in C];lv={}
    for h,a,b in q:lv.setdefault(h,[]).append((math.hypot(a,b),math.atan2(b,a)))
    hexes=[h for h,g in lv.items() if len(g)==6 and h>.1];top6=max(lv[h][0][0] for h in hexes);hexes=[h for h in hexes if lv[h][0][0]>top6-.004];lo,hi=min(hexes),max(hexes);R=np.mean([r for r,_ in lv[hi]]);ph=min(a%(math.pi/3) for _,a in lv[hi])
    prof=[(h,max(r for r,_ in g)) for h,g in sorted(lv.items()) if h>hi+.02];return dict(p=p,d=d,x=x,y=y,hex=(lo,hi),af=R*math.sqrt(3),phase=ph,prof=prof,tip=top-fix.dot(d),fix=fix)

# ------------------------------------------------------------------ wrench: combination wrench, box end around z, handle along +x
def wrench(af,L,tilt,h):
    """box-end ring from z -h/2 to h/2; the handle leaves it at `tilt` and ends in an open jaw"""
    k=af/.8;ro=.735*k;a2=af+.014;out=[]
    ring=M.revolve(m3.CrossSection([[(0,-h/2),(ro-.07,-h/2),(ro,-h/2+.07),(ro+.02,0),(ro,h/2-.07),(ro-.07,h/2),(0,h/2)]]),44)
    t,w=.36*k,.7*k                                                                                 # handle
    st=[(.35*ro,1.12*k,h*.62),(ro*.95,1.0*k,h*.62),(ro*1.35,.84*k,t*1.12),(ro*2.1,.72*k,t),(L*.5,w,t),(L-2.6*k,.74*k,t),(L-1.5*k,.92*k,t*1.04),(L-.95*k,1.25*k,t*1.1),(L-.3*k,1.5*k,t*1.12)]
    xs=[];Z=np.array(st)
    for i in range(len(st)-1):xs+=[Z[i]+(Z[i+1]-Z[i])*q for q in ((0,.5) if i not in(3,4) else (0,.33,.66))]
    xs.append(Z[-1])
    def smooth(c):                                                                                 # monotone smoothstep between stations
        x=c[0];i=max(0,min(len(st)-2,int(np.searchsorted(Z[:,0],x,'right')-1)));u=(x-Z[i,0])/(Z[i+1,0]-Z[i,0]);u=u*u*(3-2*u) if i not in(3,4) else u;return Z[i]+(Z[i+1]-Z[i])*u
    n=20;vs=[];fs=[]
    for c in xs:
        _,W,H=smooth(c);r=min(H*.42,.16*k)
        for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
            for q in range(5):a=rad(a0+22.5*q);vs.append((c[0],sx*(W/2-r)+r*math.cos(a),sy*(H/2-r)+r*math.sin(a)))
    K=len(xs)
    for i in range(K-1):
        for j in range(n):
            a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j;fs+=[(a,b,c),(a,c,d)]
    fs+=[(0,j+1,j) for j in range(1,n-1)]+[((K-1)*n,(K-1)*n+j,(K-1)*n+j+1) for j in range(1,n-1)]
    shaft=M(m3.Mesh(np.array(vs,np.float32),np.array(fs,np.uint32)))
    if shaft.volume()<0:shaft=M(m3.Mesh(np.array(vs,np.float32),np.array(fs,np.uint32)[:,::-1]))
    # recessed panel on both faces, as forged
    x0,x1=ro*2.6,L-3.1*k
    pan=M.batch_hull([M.cylinder(.2,.15*k,.19*k,16).translate((x,0,0)) for x in(x0,x1)]).translate((0,0,t/2-.035*k));shaft-=pan;shaft-=pan.mirror((0,0,1))
    # open end: rounded head, jaw turned 15 degrees
    T=t*1.16;R=1.12*af
    head=M.revolve(m3.CrossSection([[(0,-T/2),(R-.06,-T/2),(R,-T/2+.06),(R,T/2-.06),(R-.06,T/2),(0,T/2)]]),40).scale((.98,1,1)).translate((L-.25*k,0,0))
    slot=M.batch_hull([M.cylinder(2,af*.30,-1,20,True).translate((.0,s*af*.206,0)) for s in(-1,1)]+[M.cube((.02,af*1.012,2),True).translate((af*.28,0,0)),M.cube((.02,af*1.012,2),True).translate((af*3,0,0))])
    slot+=M.cube((4,af*1.2,2),True).translate((2+R*1.02,0,0)).rotate((0,0,0))
    slot=slot.rotate((0,0,15)).translate((L-.25*k,0,0))
    arm=(shaft+head)-slot
    lift=max(0,ro*.35*math.tan(rad(tilt)))
    arm=arm.rotate((0,-tilt,0)).translate((0,0,h*.03-lift*.2))
    arm-=M.cylinder(4,ro*.9,-1,40,True)                                                            # nothing of the handle inside the ring
    under=M.cube((ro*2.6,4,2),True).translate((0,0,-h/2-1));arm-=under                             # nor below its face
    hx=lambda a:M.cylinder(4,a/math.sqrt(3),-1,6,True)
    bore=hx(a2)+hx(a2).rotate((0,0,30));lead=a2/math.sqrt(3)
    cone=M.cylinder(.09,lead-.04,lead+.05,36).translate((0,0,h/2-.085));bore+=cone;bore+=cone.mirror((0,0,1))
    # the bore only passes the ring; above it the handle keeps clear of the hose by itself
    return (ring+arm)-bore
def place_wrench(B,ang,W):
    """matrix of the wrench at angle ang (degrees around the bleeder, 0 = outboard)"""
    ex=V((1,0,0));u=(ex-B['d']*ex.dot(B['d'])).normalized();v=B['d'].cross(u);a=rad(ang);X=u*math.cos(a)+v*math.sin(a);Y=B['d'].cross(X)
    m=Matrix((X,Y,B['d'])).transposed().to_4x4();m.translation=W;return m
def snap(B,ang):
    """nearest angle where the 12-point box fits the hexagon"""
    ex=V((1,0,0));d=B['d'];u=(ex-d*ex.dot(d)).normalized();v=d.cross(u);c=B['x']*math.cos(B['phase'])+B['y']*math.sin(B['phase']);p=math.degrees(math.atan2(c.dot(v),c.dot(u)))%30
    return p+30*round((ang-p)/30)

# ------------------------------------------------------------------ way of the hose: a soft beam that is pushed off everything near it
def way(a,da,b,db,mid,tr,need,step=.4,it=700):
    """middle line from a (leaving along da) to b (arriving along db), first guess through mid; tr = trees to stay `need` away from"""
    q=[a]+[V(m) for m in mid]+[b];S=[]
    for i in range(len(q)-1):n=max(2,int((q[i+1]-q[i]).length/.2));S+=[q[i].lerp(q[i+1],k/n) for k in range(n)]
    P=np.array([*S,b],float)
    def even(P,n=None):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=n or max(20,int(l[-1]/step));t=np.linspace(0,l[-1],n+1);return np.c_[[np.interp(t,l,P[:,k]) for k in range(3)]].T
    P=even(P);da=np.array(da);db=np.array(db)
    for r in range(it):
        if r%10==9:P=even(P)
        n=len(P);h=np.linalg.norm(np.diff(P,axis=0),axis=1).mean();Q=np.r_[[P[0]-da*h],P,[P[-1]+db*h]];N=len(Q)      # ghost points hold the direction of both ends
        D=np.zeros((N-2,N));i=np.arange(N-2);D[i,i]=1;D[i,i+1]=-2;D[i,i+2]=1;G=np.zeros((N-1,N));i=np.arange(N-1);G[i,i]=-1;G[i,i+1]=1
        K=6*(D.T@D)*(.4/h)**4+.002*(G.T@G)*(.4/h)**2;push=np.zeros_like(Q)
        for k in range(3,N-3):
            c=V(Q[k])
            for t in tr:
                g=t.find_nearest(c,need)
                if g[0] and g[3]<need:e=c-g[0];push[k]+=np.array(e.normalized())*(need-g[3])
        F=np.array([0,1,N-2,N-1]);U=np.setdiff1d(np.arange(N),F);A=np.eye(N)*.5+K;R=.5*(Q+push*1.0);X=Q.copy()
        X[U]=np.linalg.solve(A[np.ix_(U,U)],R[U]-A[np.ix_(U,F)]@Q[F]);P=X[1:-1]
    return [V(p) for p in even(P)]
def bend_radius(P):
    r=9e9
    for a,b,c in zip(P,P[1:],P[2:]):
        k=(b-a).angle(c-b);r=min(r,(c-a).length/2/max(k,1e-6))
    return r

# ------------------------------------------------------------------ bottle
HOSE_END,LEVEL=1.3,4.35                                                                            # above the bottom of the bottle
def bottle(g,o):
    w=.16
    arc=lambda cx,cy,r,a0,a1,n:[(cx+r*math.cos(rad(a0+(a1-a0)*i/n)),cy+r*math.sin(rad(a0+(a1-a0)*i/n))) for i in range(n+1)]
    out=[(0,.12),(1.9,.12),(2.35,0),(2.7,0)]+arc(2.75,.45,.45,-60,0,4)+arc(2.0,8.75,1.2,0,58,6)+arc(2.05,11.2,.5,238,180,4)+[(1.55,11.3),(1.78,11.32),(1.78,11.46),(1.55,11.5),(1.55,12.63)]
    inn=[(1.4,12.63),(1.39,11.3)]+arc(2.05,11.2,.66,180,238,4)+arc(2.0,8.75,1.04,58,0,6)+arc(2.7,.62,.34,0,-90,4)+[(1.9,.29),(0,.29)]
    g.add(*revolve(out+inn,o,44),'bleed_clear')
    e=.012                                                                                         # the fluid stops just short of the glass, so the two faces never flicker
    fl=[(0,.29+e),(1.9,.29+e),(2.7,.28+e)]+arc(2.7,.62,.34-e,-90,0,4)[1:]+[(3.04-e,LEVEL+.07),(2.96,LEVEL+.02),(2.8,LEVEL),(OD/2+.13,LEVEL),(OD/2+.04,LEVEL+.02),(OD/2+e,LEVEL+.07),(OD/2+e,HOSE_END-.02),(0,HOSE_END-.02)]
    g.add(*revolve(fl,o,44),'bleed_fluid')
    # cap: ribbed skirt, collar around the hose, vent hole
    n=30;star=[((2.03 if i%4<2 else 1.95)*math.cos(2*math.pi*(i+.5*(i%2))/(4*n)*1),(2.03 if i%4<2 else 1.95)*math.sin(2*math.pi*(i+.5*(i%2))/(4*n))) for i in range(4*n) if True]
    star=[p for i,p in enumerate(star)];sk=M.extrude(m3.CrossSection([star]),1.3).translate((0,0,11.62))
    top=M.revolve(m3.CrossSection([[(0,12.9),(1.95,12.9),(1.95,12.94),(1.86,13.04),(1.76,13.07),(.78,13.07),(.70,13.2),(0,13.2)]]),44)
    c=sk+top;c-=M.cylinder(2.63,1.66,-1,44).translate((0,0,10.0));c-=M.cylinder(3,OD/2+.006,-1,24).translate((0,0,11));c-=M.cylinder(3,.11,-1,12).translate((1.25,0,11))
    g.man(c.translate(tuple(o)),'bleed_cap')
    # level marks at 50 ml steps, printed on the wall
    ar=math.pi*3.04**2
    for i in range(1,6):
        h=.31+50*i/ar;half=.34 if i%2==0 else .2;k=5;R0,R1=3.196,3.212;vs=[];mid=rad(OPT_MARK)
        for z in(h-.035,h+.035):
            for r in(R0,R1):vs+=[V(o)+V((r*math.cos(mid+half*(2*q/k-1)),r*math.sin(mid+half*(2*q/k-1)),z)) for q in range(k+1)]
        q=k+1;fs=[]
        for j in range(k):fs+=[(j,j+1,q+j+1,q+j)[::-1],(2*q+j,2*q+j+1,3*q+j+1,3*q+j),(j,j+1,2*q+j+1,2*q+j),(q+j,q+j+1,3*q+j+1,3*q+j)[::-1]]
        fs+=[(0,q,3*q,2*q)[::-1],(k,q+k,3*q+k,2*q+k)];g.add(vs,fs,'bleed_mark')
OPT_MARK=20                                                                                        # the marks look outboard, to the person at the wheel

# ------------------------------------------------------------------ hose
def hose(g,B,push,P0,line,end):
    """line = free middle line, P0 = where the hose starts on the nipple"""
    d=B['d'];pr=B['prof'];tip=B['tip'];s0=tip-push
    def nip(s):
        r=0
        for (a,ra),(b,rb) in zip(pr,pr[1:]):
            if a<=s<=b and ra>.12 and rb>.12:r=max(r,ra+(rb-ra)*(s-a)/max(b-a,1e-6))
        return r if s<=tip else 0
    ss=sorted({round(s,3) for s in [s0,s0+.05]+[h for h,r in pr if s0<h<tip+.01 and r>.12]+[tip-.12,tip+.02,tip+.1,tip+.22]});P=[P0+d*(s-s0) for s in ss];T=[d]*len(ss);ri=[]
    for s in ss:ri.append(max(ID/2,max(nip(s-.015),nip(s),nip(s+.015))/math.cos(math.pi/18)+.006))
    ro=[OD/2 if r<=ID/2+1e-6 else math.sqrt(r*r+(OD/2)**2-(ID/2)**2) for r in ri]                  # stretched wall keeps its section
    pts=[P[-1]];ln=line[1:];n=len(ln)
    a=0;keep=[]                                                                                    # rings closer together where it bends
    prev=line[0];turn=0;dist=0
    for i in range(1,len(line)):
        dist+=(line[i]-line[i-1]).length
        if i<len(line)-1:turn+=(line[i]-line[i-1]).angle(line[i+1]-line[i])
        if turn>rad(6.5) or dist>1.6 or i==len(line)-1:keep.append(i);turn=dist=0
    for i in keep:
        P.append(line[i]);T.append(((line[min(i+1,len(line)-1)]-line[i-1])).normalized() if i<len(line)-1 else V((0,0,-1)));ri.append(ID/2);ro.append(OD/2)
    P.append(end);T.append(V((0,0,-1)));ri.append(ID/2);ro.append(OD/2)
    g.add(*sweep(P,T,list(zip(ro,ri)),18,True),'bleed_clear')
    k=next(i for i,s in enumerate(ss) if s>tip)                                                    # fluid column, from the tip of the nipple down
    g.add(*sweep(P[k:],T[k:],[(ID/2-.012,)]*len(P[k:]),12,False),'bleed_fluid')
    return P

# ------------------------------------------------------------------ build and check
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def closed(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces)
    n=sum(1 for e in bm.edges if len(e.link_faces)!=2);vol=bm.calc_volume(signed=True);bm.free();return n,vol
def fixn(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
def dist(o,t,cap=9):
    """smallest distance between the vertices of a kit object and a tree"""
    w=o.matrix_world;return min((t.find_nearest(w@v.co,cap)[3] or cap) if t.find_nearest(w@v.co,cap)[0] else cap for v in o.data.vertices)
def turned(o,B,deg):
    w=Matrix.Translation(o.location)@Matrix.Rotation(rad(deg),4,B['d'])@Matrix.Translation(-o.location)@o.matrix_world
    return BVHTree.FromPolygons([w@v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
def build(f,A):
    s=SPEC[f];obs=corner(f);B=bleeder(f,A,obs);mv=getattr(OPT,f);B['p']=B['p']+mv;d=B['d'];cal=V(A[s['caliper']]['at'])+mv;sh=B['fix']*-1+mv
    T={n:tree(o,sh) for n,o in obs.items() if not n.endswith('_r') and not n.endswith('_bleeder_cap')};TB=T.pop(f+'_bleeder')
    lo,hi=B['hex'];k=B['af']/.8;h=(hi-lo)+.08;W=B['p']+d*(lo-.025+h/2);ang=snap(B,s['rest'])
    # wrench
    m=place_wrench(B,ang,W);g=Geo();q=wrench(float(B['af']),s['L'],s['tilt'],h).to_mesh();vs=[m@V(v) for v in np.asarray(q.vert_properties)[:,:3].tolist()];g.add(vs,np.asarray(q.tri_verts).tolist(),'bleed_wrench')
    wr=g.obj('bleed_wrench_'+f,W,30);bpy.context.view_layer.update();sweepT=[turned(wr,B,a) for a in range(0,SWING+1,6)]
    # bottle, hose
    o=cal+V(s['bottle']);end=o+V((0,0,HOSE_END));g=Geo();bottle(g,o);bo=g.obj('bleed_bottle_'+f,o,40)
    P0=B['p']+d*(B['tip']-s['push']);a=B['p']+d*(B['tip']+.35);b=o+V((0,0,FLOOR_H+.5))
    ln=way(a,d,b,V((0,0,-1)),[cal+V(q) for q in s['route']],list(T.values())+sweepT,OD/2+.55)
    g=Geo();hose(g,B,s['push'],P0,ln,end);ho=g.obj('bleed_hose_'+f,P0,50);bpy.context.view_layer.update()
    for q in(wr,bo,ho):fixn(q)
    print(f'== {f}: axis at {[round(c,3) for c in B["p"]]} dir {[round(c,4) for c in d]}; hexagon {B["af"]*10:.2f} mm across flats at {lo:.2f}..{hi:.2f}; wrench rest {ang:.1f} deg, opens by +{SWING} about dir; hose bend radius {bend_radius(ln):.2f}')
    J={f'bleed_hose_{f}.bleeder':dict(a=f+'_bleeder',b='bleed_hose_'+f,type='nipple',at=P0+d*s['push']/2,dir=d,size=.5,src='manual 5293',by='itself'),
       f'bleed_wrench_{f}.bleeder':dict(a=f+'_bleeder',b='bleed_wrench_'+f,type='bore',at=W,dir=d,size=round(float(B['af']),3),src='estimate',by='itself'),
       f'bleed_bottle_{f}.hose':dict(a='bleed_hose_'+f,b='bleed_bottle_'+f,type='plug',at=o+V((0,0,FLOOR_H-.3)),dir=V((0,0,1)),size=OD,src='manual 5293',by='itself')}
    ok=True
    if not OPT.no_check:
        tt=dict(T)
        for q in(ho,bo,wr):
            n,vol=closed(q);hit=[x for x,t in tt.items() if tree(q).overlap(t)];near=sorted((round(dist(q,t),2),x) for x,t in tt.items())[:3]
            bb=[q.matrix_world@v.co for v in q.data.vertices];print(' ',q.name,tris(q),'tris, open edges',n,'volume',round(vol,1),'box',[round(min(c[i] for c in bb),1) for i in range(3)],[round(max(c[i] for c in bb),1) for i in range(3)],'| hits',hit,'| nearest',near);ok&=not n and not hit
        for a_ in range(0,SWING+1,5):
            t=turned(wr,B,a_);hit=[x for x,t2 in tt.items() if t.overlap(t2)]+[q.name for q in(ho,bo) if t.overlap(tree(q))]
            if hit:print('  WRENCH at +',a_,'hits',hit);ok=False
        sw=[]
        for x,t2 in list(tt.items())+[(ho.name,tree(ho))]:sw.append((round(min(min((t2.find_nearest(w@v.co,5)[3] if t2.find_nearest(w@v.co,5)[0] else 5) for v in wr.data.vertices) for a_ in range(0,SWING+1,15) for w in[Matrix.Translation(wr.location)@Matrix.Rotation(rad(a_),4,d)@Matrix.Translation(-wr.location)@wr.matrix_world]),2),x))
        print('  wrench swing nearest',sorted(sw)[:4],'free beyond rest:',[a_ for a_ in range(-60,121,5) if not any(turned(wr,B,a_).overlap(t2) for t2 in tt.values()) and not turned(wr,B,a_).overlap(tree(ho))])
        print('  on the bleeder: hose cuts',len(tree(ho).overlap(TB)),'wrench cuts',len(tree(wr).overlap(TB)),'| hose/bottle cuts',len(tree(ho).overlap(tree(bo))))
        ty=cal*0+V(A['wheel_'+f+'.hub']['at'])+mv;x0=ty.x-14.6;print('  bottle to the inner side of the tire (x %.1f): %.1f'%(x0,x0-max((bo.matrix_world@v.co).x for v in bo.data.vertices)))
    for q in obs.values():bpy.data.objects.remove(q)
    return [wr,bo,ho],J,ok
def main():
    A=json.load(open(OPT.anchors));bpy.ops.wm.read_factory_settings(use_empty=True);materials();J={};ok=True;mine=[]
    for f in('front','rear'):g,j,k=build(f,A);mine+=g;J.update(j);ok&=k
    objs=set(mine)|{bpy.data.objects[o.name+'_r'] for o in mine};print('triangles, unique meshes:',sum(tris(o) for o in mine))
    bpy.data.libraries.write(OPT.out+'/kit.blend',objs,fake_user=True)
    r=lambda v:[round(c,4) for c in v] if isinstance(v,V) else v
    open(OPT.out+'/anchors.json','w').write('{\n'+',\n'.join(f' "{k}": '+json.dumps({a:r(b) for a,b in v.items()}) for k,v in J.items())+'\n}\n')
    print('CHECK','ok' if ok else 'FAILED')
    if not ok:sys.exit(1)
if __name__=='__main__':main()
