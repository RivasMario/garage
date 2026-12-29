# part of x_rollbar.py: the way of the belt from the reel over the moved guide, round the front of the bar and down to its bolt on the sill
from scipy.interpolate import CubicSpline,PchipInterpolator
BW,TH=4.8,.12
gt=GUIDE_BOLT[0],GUIDE_BOLT[1]-5.485,gz+2.22          # top of the bar of the guide, where the belt lies on it
LOOP=ar(gt[0],gt[1],gt[2]-.42)                       # its middle line
def sweep(ctl,step=.5):
    """ctl: (point, direction across the belt). -> middle line, across, normal"""
    P_=np.array([c[0] for c in ctl],float);W_=np.array([c[1] for c in ctl],float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1)**.5)]
    t=np.linspace(0,k[-1],1200);p=PchipInterpolator(k,P_)(t)*.35+CubicSpline(k,P_)(t)*.65;L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s=np.linspace(0,L[-1],int(L[-1]/step)+1);g=np.interp(s,L,t)
    p=np.stack([np.interp(s,L,p[:,i]) for i in range(3)],1);w=PchipInterpolator(k,W_)(g);T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];w-=T*(w*T).sum(1)[:,None];w/=np.linalg.norm(w,axis=1)[:,None];return p,w,np.cross(T,w)
PR=[(-1,-.25),(-1,.25),(-.965,.5),(-.34,.5),(.34,.5),(.965,.5),(1,.25),(1,-.25),(.965,-.5),(.34,-.5),(-.34,-.5),(-.965,-.5)]
def ribbon(n,p,w,nn,k=(BW,TH)):
    N=len(p);K=len(PR);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];U=np.r_[0,np.cumsum([math.hypot((a[0]-b[0])*BW/2,(a[1]-b[1])*TH) for a,b in zip(PR,PR[1:]+PR[:1])])];U=U/U[-1]*2
    vs=[p[i]+w[i]*a*k[0]/2+nn[i]*b*k[1] for i in range(N) for a,b in PR];fs=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(N-1) for j in range(K)]
    uv=[(U[j+f],L[i+g]/2.4) for i in range(N-1) for j in range(K) for f,g in((0,0),(1,0),(1,1),(0,1))]
    for i in(0,N-1):
        e=list(range(K))[::-1] if i==0 else list(range(K));fs.append(tuple(i*K+j for j in e));uv+=[((PR[j][0]+1)/2,L[i]/2.4) for j in e]
    o=obj(n,vs,fs,None,uv=uv);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.data.set_sharp_from_angle(angle=1.0);return o
X_=ar(1,0,0);Y_=ar(0,1,0);R_=.42+TH/2+.05
up=[((60.5,204.9,-8.0),X_),((60.5,204.8,-5.6),X_),((59.6,203.2,-2.4),ar(1,-.1,.15)),((55.5,201.6,1.0),ar(.5,0,.85)),((50.4,200.7,4.6),ar(.65,0,.75)),((47.4,LOOP[1]+R_,7.4),ar(.93,0,.3)),((46.85,LOOP[1]+R_,8.9),X_)]
arc=[(LOOP+R_*(Y_*math.cos(a)+UP*math.sin(a)),X_) for a in np.radians(np.linspace(15,165,9))]
TNG=ar(57.4,192.4,-9.0)
down=[((47.3,198.0,8.0),ar(1,.15,.05)),((49.6,195.2,3.0),ar(.75,.65,.1)),((53.5,192.9,-2.6),ar(.12,1,.02)),(TNG,Y_),((60.5,193.2,-13.6),Y_),((62.55,195.4,-17.4),ar(0,1,.06)),((63.35,197.15,-20.2),Y_),((63.6,197.2,-20.9),Y_)]
TT_=np.zeros(3);NT_=np.zeros(3)
def belt():
    p,w,n=sweep(up+arc+down,.24);it=int(np.argmin(np.linalg.norm(p-TNG,axis=1)));q=(np.arange(len(p))-it)*np.linalg.norm(p[it+1]-p[it])/.62
    TT_[:]=p[it+9]-p[it-9];NT_[:]=n[it]                  # the belt runs aslant through the slot of the tongue
    p=p+n*(.19*q*np.exp(.5*(1-q*q)))[:,None]*(np.arange(len(p))>len(up))[:,None];bmat=wb.data.materials[0]
    o=ribbon('way',p,w,n);o.data.materials.append(bmat)
    st=int(np.argmin(np.abs(np.where(np.arange(len(p))>it,np.linalg.norm(p-p[it],axis=1),99)-5.4)));b=union([rev([(0,0),(.57,0),(.6,.05),(.55,.13),(.35,.2),(.2,.21),(0,.16)],p[st]+n[st]*s*(TH/2-.012),n[st]*s,28) for s in(1,-1)])
    b=csg.make('stop',b,'capblk',col,MATS)
    j=csg.make('seam',csg.M.cube((.5,BW,.3),True).translate((63.6,197.2,-20.4)),'capblk',col,MATS)      # joins the hanging belt and the sewn loop
    # the ends of the finished belt: wound on the reel up to its mouth, and the sewn loop with its plate below
    bm=bmesh.new();bm.from_mesh(wb.data);z=lambda f:f.calc_center_median()
    for co,no,keep in(((0,0,-20.15),(0,0,1),lambda c:c.y<202),((0,0,-8.05),(0,0,1),lambda c:c.y>=202)):
        g=[f for f in bm.faces if keep(z(f))];e={x for f in g for x in f.edges};v={x for f in g for x in f.verts}
        r=bmesh.ops.bisect_plane(bm,geom=list(g)+list(e)+list(v),plane_co=co,plane_no=no,clear_outer=True)
        ed=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge) and x.is_boundary]
        if ed:bmesh.ops.holes_fill(bm,edges=ed,sides=0)
    bm.to_mesh(wb.data);bm.free()
    bpy.ops.object.select_all(action='DESELECT')
    for x in(wb,o,b,j):x.select_set(True)
    bpy.context.view_layer.objects.active=wb;bpy.ops.object.join();return p,w,n,it
BP,BWD,BN,IT=belt()
done('rollbar_belt_webbing',wb,(66.05,197.4,-28.1))
# tongue: the stock one, turned to the belt where it hangs now. Its stock place: on the belt at `belt.tongue` of the interior
def turn(o,p0,t0,n0,p1,t1,n1):
    def fr(t,n):t=ar(*t)/np.linalg.norm(t);n=ar(*n)-t*(ar(*n)@t);n/=np.linalg.norm(n);return np.c_[t,n,np.cross(t,n)]
    R=fr(t1,n1)@fr(t0,n0).T;m=np.eye(4);m[:3,:3]=R;m[:3,3]=ar(*p1)-R@ar(*p0);o.data.transform(Matrix(m.tolist()));return R
TT=TT_/np.linalg.norm(TT_);NT=NT_ if NT_[0]>0 else -NT_
turn(tg,(59.3,196.9,-8),(.33,0,-.944),(.944,0,.33),BP[IT],TT,NT)
from mathutils.bvhtree import BVHTree
def tree(o,d=(0,0,0)):return BVHTree.FromPolygons([tuple(v.co+o.location+V(d)) for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
wt=tree(wb)                                              # the belt lies against one edge of the slot
def apart(d):
    t=tree(tg,d);return 9 if t.overlap(wt) else min(wt.find_nearest(v.co+V(d))[3] for v in tg.data.vertices if abs(v.co.z-BP[IT][2])<2.5)
k=min(np.arange(-.5,.51,.04),key=lambda k:apart(NT*k));tg.data.transform(Matrix.Translation(V(NT*k)));print('tongue: gap to the belt',round(apart((0,0,0)),3));C=[]
for d,p in sorted(((wt.find_nearest(v.co)[3],v.co.copy()) for v in tg.data.vertices if abs(v.co.z-BP[IT][2])<2.5),key=lambda c:c[0]):
    if all(abs(p.y-c.y)>1 for c in C):C.append(p)
C=C[:3]
done('rollbar_belt_tongue',tg,BP[IT]);
import json
rd=lambda v:[round(float(q),3) for q in v]
json.dump(dict(at=rd(sum(C,V((0,0,0)))/3),dir=rd(-TT),pads=[rd(c) for c in C]),open(HERE+'/tongue.json','w'))
# the slot it needs through the side trim: the belt with room round it, from under the stock slot to the inner edge
def slot():
    i=[k for k in range(len(BP)) if BP[k][1]>201.2 and k<IT and BP[k][0]>50];r=[]
    box8=lambda k:M.hull_points([tuple(BP[k]+BWD[k]*a*(BW/2+.5)+BN[k]*b*.55) for a in(-1,1) for b in(-1,1)]+[tuple(BP[k]+BWD[k]*a*(BW/2+.5)+BN[k]*b*.55+(BP[k+1]-BP[k])*1.05) for a in(-1,1) for b in(-1,1)])
    return union([box8(k) for k in i]+[M.cube((8.0,4.6,8)).translate((56.5,200.0,0))])
SLOT=slot()
