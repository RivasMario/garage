"""Radiator support: upper tie bar on the measured profile, two rising side arms with their bosses, corner plates at the inner fenders with the brackets for the front fenders, legs standing on the frame rails, lower bar on two straps welded to the inboard faces of the rails, hood lock.
Every panel is a pressed sheet: outline, pressed features and holes in its own plane, folded edges."""
from start import *
from mathutils.geometry import delaunay_2d_cdt
from csg import cs,spline,poly2,rev
T=.2;SIMP=float(os.environ.get('SIMP','.014'))
# ------------------------------------------------------------- pressing tool
def fillet(P,k=3):
    """corner points (x, y, radius) -> outline with rounded corners"""
    o=[];n=len(P)
    for i in range(n):
        p=np.array(P[i][:2],float);a=np.array(P[i-1][:2],float)-p;b=np.array(P[(i+1)%n][:2],float)-p;r=P[i][2] if len(P[i])>2 else 0
        la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb;c=math.acos(np.clip(a@b,-1,1))
        if r<=0 or c>math.pi-.02:o.append(tuple(p));continue
        t=min(r/math.tan(c/2),.48*la,.48*lb);r=t*math.tan(c/2);m=a+b;m=p+m/np.linalg.norm(m)*r/math.sin(c/2);u=p+a*t-m;w=p+b*t-m
        A=math.atan2(u[1],u[0]);D=(math.atan2(w[1],w[0])-A+math.pi)%(2*math.pi)-math.pi;q=max(2,int(round(k*abs(D)/(math.pi/2))))
        o+=[(m[0]+r*math.cos(A+D*j/q),m[1]+r*math.sin(A+D*j/q)) for j in range(q+1)]
    return ccw(o)
def ccw(p):
    p=np.array(p,float);x,y=p.T;return p if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else p[::-1]
def nrm(p):
    t=np.roll(p,-1,0)-p;t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];n=np.c_[t[:,1],-t[:,0]];m=n+np.roll(n,1,0);m/=np.linalg.norm(m,axis=1)[:,None]
    return m/np.maximum((m*n).sum(1),.6)[:,None]
def grow(p,d):return ccw(p)+nrm(ccw(p))*(d if np.isscalar(d) else np.asarray(d)[:,None])
def dense(p,L):
    o=[]
    for a,b in zip(p,np.roll(p,-1,0)):
        k=max(1,int(np.ceil(np.linalg.norm(b-a)/L)));o+=[a+(b-a)*j/k for j in range(k)]
    return np.array(o)
def circ(x,y,r,n=16):return np.array([(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)])
def slot(x,y,w,l,a=0,n=4):
    """rounded slot l long, w wide, turned by a degrees"""
    c=[(sx*(l-w)/2+w/2*math.cos(math.radians(q+180*i/n)),w/2*math.sin(math.radians(q+180*i/n))) for sx,q in((1,-90),(-1,90)) for i in range(n+1)];a=math.radians(a)
    return ccw([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in c])
def press(outline,base,fold=None,feats=(),holes=(),t=T,lines=(),to=None,L=1.6,hold=1,bend=(38,90)):
    """outline: outer extent of the panel. base: height of the outer face, number or f(x,y).
    fold(x,y)->(bend radius, depth below the face) of the edge, None = raw edge. feats: (outline, height, width of its wall). holes: (outline, lip depth).
    to: maps (u,v,w) to world; default plan view"""
    o=dense(ccw(outline),L);bf=base if callable(base) else (lambda x,y:np.full(len(x),float(base)))
    R=[fold(*p) if fold else (0,0) for p in o];r=np.array([a for a,_ in R]);ring=grow(o,-r)
    feats=[(dense(ccw(f),2.8),h,w) for f,h,w in feats];hs=[]
    for f,d in holes:e=.14 if d else 0;hs.append((grow(f,e),d,e))
    def H(x,y):
        z=np.array(bf(x,y),float);u=np.c_[x,y]
        for f,h,w in feats:
            s=np.clip(-poly2(u,f)/w,0,1);z=z+h*s*s*(3-2*s)
        return z
    V2=[];E=[]
    def add(p,closed=True):
        i=len(V2);V2.extend(V(q) for q in p);n=len(p);E.extend((i+j,i+(j+1)%n) for j in range(n if closed else n-1))
    add(ring);add(grow(ring,-.22))
    for h,_,e in hs:add(h);add(grow(h,.16))
    for f,h,w in feats:
        for s in(-.13/w,0,.45,1):add(grow(f,-s*w))
    for l in lines:add([np.array(a) for a in l],False)
    lo,hi=ring.min(0),ring.max(0);D=2.5;q=np.array([(x+(j%2)*D/2,y) for j,y in enumerate(np.arange(lo[1]+.7,hi[1],D*.8)) for x in np.arange(lo[0]+.7,hi[0],D)])      # evenly spread points on the flats
    k=poly2(q,ring)<-.8
    for h in [a for a,_,_ in hs]+[a for a,_,_ in feats]:k&=abs(poly2(q,h))>.8
    for l in lines:
        for a,b in zip(l[:-1],l[1:]):a,b=np.array(a),np.array(b);u=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1);k&=np.linalg.norm(q-a-u[:,None]*(b-a),axis=1)>.6
    V2.extend(V(p) for p in q[k])
    v,_,f,*_=delaunay_2d_cdt(V2,E,[],0,1e-5);v=np.array([tuple(q) for q in v]);f=np.array([tuple(q) for q in f])
    c=v[f].mean(1);k=poly2(c,ring)<0
    for h,_,_e in hs:k&=poly2(c,h)>0
    f=f[k];a=v[f];ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);f[ar<0]=f[ar<0][:,::-1]
    jit=.0025*np.sin(v[:,0]*17+v[:,1]*31)**2*hold;z=H(v[:,0],v[:,1])-jit;P=[tuple(q) for q in np.c_[v,z]];F=[tuple(q) for q in f] # a hair of unevenness keeps the holding rings beside the folds through the unions
    ed=set();[ed.update(((q[0],q[1]),(q[1],q[2]),(q[2],q[0]))) for q in F];nx={a:b for a,b in ed if (b,a) not in ed}
    free=[]
    while nx:
        s=next(iter(nx));l=[s];n=nx.pop(s)
        while n!=s:l.append(n);n=nx.pop(n)
        p=v[l];n2=nrm(p);outer=abs(poly2(p[:1],ring)[0])<1e-3;prof=[]
        if outer:
            for q in p:
                i=np.argmin(np.linalg.norm(ring-q,axis=1));prof.append(R[i])
            if max(d for _,d in prof)==0:free.append(l);continue
            A=[(math.sin(g),1-math.cos(g)) for g in np.radians(bend)]
            rows=[[(a*rr,b*rr) if d else (a*1e-3,b*1e-3) for rr,d in prof] for a,b in A]+[[(rr,max(d,rr+.01)) if d else (1e-3,2e-3) for rr,d in prof]]
        else:
            h=min(hs,key=lambda h:abs(poly2(p[:1],h[0])[0]));d,e=h[1:]
            if not d:free.append(l);continue
            rows=[[(e*a,e*b)]*len(l) for a,b in((.6,.2),)]+[[(e,e if d>.42 else d)]*len(l)]+([[(e,d)]*len(l)] if d>.42 else [])
        last=l
        for row in rows:
            i=len(P);P+=[(q[0]+m[0]*(a-w),q[1]+m[1]*(a-w),P[j][2]-b-w) for q,m,(a,b),j in zip(p,n2,row,l) for w in(0,)];cur=list(range(i,i+len(l)))
            for j in range(len(l)):
                a,b=last[j],last[(j+1)%len(l)];c_,d_=cur[j],cur[(j+1)%len(l)];F+=[(b,a,c_),(b,c_,d_)]
            last=cur
        free.append(last)
    P=np.array(P);F=np.array(F);n=np.zeros_like(P);g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);g/=np.maximum(np.linalg.norm(g,axis=1),1e-12)[:,None]
    e=P[F]
    for j in range(3):
        a=e[:,(j+1)%3]-e[:,j];b=e[:,(j+2)%3]-e[:,j];w=np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1),1e-12),-1,1));np.add.at(n,F[:,j],g*w[:,None])
    n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];N=len(P);n[n[:,2]>.9985]=(0,0,1);P0=P.copy();P0[:len(jit),2]+=jit;Q=np.vstack([P,P0-n*t]);W=[F,F[:,::-1]+N]   # the back is left plain
    for l in free:
        for a,b in zip(l,l[1:]+l[:1]):W.append(np.array([(b,a,a+N),(b,a+N,b+N)]))
    if to:Q=np.array([to(*q) for q in Q])
    W=np.vstack(W)
    if (np.cross(Q[W[:,1]],Q[W[:,2]])*Q[W[:,0]]).sum()<0:W=W[:,::-1]
    m=m3.Mesh64(Q,W.astype('uint64'));m.merge();s=M(m);assert not s.is_empty(),s.status();return s
def strip(pro,x0,x1,t,axis=0,mat=None):
    """flat bar bent along pro [(a,z)], from x0 to x1 along the other axis. The face is on the left of the way"""
    pro=spline_c(pro);rows=[[((x,a,z) if axis==0 else (a,x,z)) for a,z in pro] for x in(x0,x1)];g=sheet(rows,t);return paint(g,mat) if mat else g
def spline_c(P):return [tuple(p) for p in fillet_open(P)]
def fillet_open(P,k=4):
    o=[np.array(P[0][:2],float)]
    for i in range(1,len(P)-1):
        p=np.array(P[i][:2],float);a=np.array(P[i-1][:2],float)-p;b=np.array(P[i+1][:2],float)-p;r=P[i][2] if len(P[i])>2 else .35;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
        c=math.acos(np.clip(a@b,-1,1));t=min(r/math.tan(c/2),.45*la,.45*lb);o+=[(1-s)**2*(p+a*t)+2*s*(1-s)*p+s*s*(p+b*t) for s in np.linspace(0,1,k+1)]
    return o+[np.array(P[-1][:2],float)]
def weld(p,d=(0,0,1)):
    p=np.array(p,float);d=np.array(d,float);d=d/np.linalg.norm(d);return rod(p-d*.03,p+d*.04,.32,7,.24)
lerp=lambda a,xs,ys:float(np.interp(a,xs,ys))
def smooth(x,a,b):s=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return s*s*(3-2*s)
BOLTAT=[]                                                  # seat and way out of every fastener of this part
seat=lambda p,d:BOLTAT.append(([round(float(x),3) for x in p],[float(x) for x in d]))
def hexnut(p,d,r=.55,h=.33):
    p=np.array(p,float);d=np.array(d,float);q=lambda a:p+d*a
    return paint(union([rod(q(.0),q(.18*r),r*1.36,18),rod(q(.1*r),q(1.2*r),r,6),rod(q(1.2*r),q(1.34*r),r,6,r*.82)])-rod(q(-1),q(2),h,12),'zinc')
def screw(p,d,r,L=0,mat='zinc',sh=.25):
    """flange bolt seated flat on p, shank L long into a real hole"""
    seat(p,d);p=np.array(p,float);d=np.array(d,float);g=csg.bolt(p+d*(.05*r+.012),d,r,mat=mat);return union([g,paint(rod(p-d*L,p+d*.05,sh,12),mat)]) if L else g
def joint(i):
    """seat point, way out of this part, radius of the hole for the neighbour's bolt or stud"""
    return np.array(at(i),float),np.array(axis(i),float),float(np.max(size(i)))/2+.02
def weldnut(p,d,r,t=T,h=.5):
    """nut welded to the back of a sheet t thick whose seat p faces d; r: radius of the bore"""
    q=lambda a:p-d*a
    return paint(union([rod(q(t-.03),q(t+.12),r+.36,18),rod(q(t+.05),q(t+h),r+.24,6),rod(q(t+h),q(t+h+.06),r+.24,6,r+.14)])-rod(q(0),q(t+h+.5),r,14),'zinc')
def stitches(P,d,r=.17):
    """short weld beads: P = [(a, b)], raised r, d = the way out of the seam"""
    d=np.array(d,float);o=[]
    for a,b in P:a,b=np.array(a,float)+d*.04,np.array(b,float)+d*.04;o.append(pipe([a,a+(b-a)*.12,b-(b-a)*.12,b],lambda t:.09 if t in(0,1) else r,7,1,True))
    return o
def tidy(o,L=2.985):
    """even triangles on the flat faces instead of slivers: every flat field is filled again round a few points inside"""
    import bmesh
    from mathutils.geometry import delaunay_2d_cdt
    bm=bmesh.new();bm.from_mesh(o.data)
    flat=lambda e:len(e.link_faces)==2 and e.link_faces[0].material_index==e.link_faces[1].material_index and e.link_faces[0].normal.dot(e.link_faces[1].normal)>1-2e-6
    from bmesh.utils import edge_split,face_split
    todo=[e for e in bm.edges if e.calc_length()>L and not flat(e)]
    while todo:
        e=todo.pop();F_=[(f,next(v for v in f.verts if v not in e.verts)) for f in e.link_faces];ne,v=edge_split(e,e.verts[0],1/math.ceil(e.calc_length()/L))
        for f,q in F_:face_split(f,v,q)
        todo+=[k for k in(e,ne) if k.calc_length()>L]
    bm.faces.index_update();bm.verts.index_update();bm.normal_update();seen=set();kill=[];new=[];kept=0
    for f0 in sorted(bm.faces,key=lambda f:-f.calc_area()):
        if f0.index in seen:continue
        n=f0.normal.copy();c0=f0.verts[0].co.copy();R=[f0];seen.add(f0.index);i=0
        while i<len(R):
            for e in R[i].edges:
                if len(e.link_faces)!=2:continue
                for q in e.link_faces:
                    if q.index not in seen and q.material_index==f0.material_index and q.normal.dot(n)>1-4e-6 and all(abs((v.co-c0).dot(n))<.004 for v in q.verts):seen.add(q.index);R.append(q)
            i+=1
        if len(R)<4:continue
        S={q.index for q in R};B=[e for q in R for e in q.edges if any(k.index not in S for k in e.link_faces)];u=n.orthogonal().normalized();w=n.cross(u)
        vs=list({v for e in B for v in e.verts});ix={v:i for i,v in enumerate(vs)};P=[V(((v.co-c0).dot(u),(v.co-c0).dot(w))) for v in vs];area=sum(q.calc_area() for q in R)
        sg=np.array([(*P[ix[e.verts[0]]],*P[ix[e.verts[1]]]) for e in B],float)
        rim={(min(a,b),max(a,b)) for a,b in((ix[e.verts[0]],ix[e.verts[1]]) for e in B)}
        def odd(m):                                                                    # inside the field, not in one of its holes
            a=(sg[:,1]>m.y)!=(sg[:,3]>m.y);q=sg[a];return int((q[:,0]+(m.y-q[:,1])*(q[:,2]-q[:,0])/(q[:,3]-q[:,1])>m.x).sum())%2
        def fill(X):
            r=delaunay_2d_cdt(P+X,[(ix[e.verts[0]],ix[e.verts[1]]) for e in B],[],1,1e-6);co=r[0];T_=[tuple(k) for k in r[2]];ar=[abs((co[b]-co[a]).cross(co[c]-co[a]))/2 for a,b,c in T_]
            nb={}
            for i,k in enumerate(T_):
                for a,b in zip(k,k[1:]+k[:1]):nb.setdefault((min(a,b),max(a,b)),[]).append(i)
            done=set();t=[];A=0
            for i in range(len(T_)):                                                   # patches between the outlines: the field itself, or one of its holes
                if i in done:continue
                Q=[i];done.add(i)
                for j in Q:
                    k=T_[j]
                    for a,b in zip(k,k[1:]+k[:1]):
                        e=(min(a,b),max(a,b))
                        if e not in rim:
                            for h in nb[e]:
                                if h not in done:done.add(h);Q.append(h)
                k=T_[max(Q,key=lambda j:ar[j])]
                if odd((co[k[0]]+co[k[1]]+co[k[2]])/3):t+=[T_[j] for j in Q];A+=sum(ar[j] for j in Q)
            return r[0],t,r[3],abs(A-area)<2e-3*area+1e-4
        X=[];lo=[min(p[i] for p in P) for i in(0,1)];hi=[max(p[i] for p in P) for i in(0,1)];h=2.6
        a_,b_=sg[:,:2],sg[:,2:]
        for j in range(1,int((hi[1]-lo[1])/h/.866)+1):
            for i in range(int((hi[0]-lo[0])/h)+2):
                m=V((lo[0]+h*(i+.5*(j%2)),lo[1]+h*.866*j));q=np.array(m);d=b_-a_;t=np.clip(((q-a_)*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1)
                if np.hypot(*(a_+d*t[:,None]-q).T).min()>1.3 and odd(m):X.append(m)
        for _ in range(12):
            co,t,og,ok=fill(X)
            if not ok:break
            far=sorted(((co[a]-co[b]).length,(co[a]+co[b])/2) for q in t for a,b in zip(q,q[1:]+q[:1]) if a<b and (co[a]-co[b]).length>L)[::-1];add=[]
            for _,m in far:
                if all((m-q).length>L*.85 for q in add):add.append(m)
            if not add:break
            X+=add
        use={}
        for q in t:
            for a,b in zip(q,q[1:]+q[:1]):k=(min(a,b),max(a,b));use[k]=use.get(k,0)+1
        ok=ok and {k for k,c in use.items() if c==1}==rim
        if not ok or len(co)!=len(P)+len(X) or any(len(k)!=1 for k in og):kept+=1;continue
        nv=[None]*len(co)
        for i,k in enumerate(og):nv[i]=vs[k[0]] if k[0]<len(P) else bm.verts.new(c0+u*co[i].x+w*co[i].y)
        kill+=R;new+=[([nv[a] for a in q],n,f0.material_index) for q in t]
    bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
    for v,n,m in new:
        f=bm.faces.new(v);f.normal_update()
        if f.normal.dot(n)<0:f.normal_flip()
        f.material_index=m;f.smooth=True
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    print('fields left as they were',kept,'open edges',sum(len(e.link_faces)!=2 for e in bm.edges))
    me=o.data;bm.to_mesh(me);bm.free();me.update();me.set_sharp_from_angle(angle=math.radians(36));uv=me.uv_layers[0]
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
    return o
G=[];B=[]                                                  # solids of the support, fasteners
add=lambda *g:G.extend(g)
# ------------------------------------------------------------- upper tie bar
SEAM=RAD_REAR-.4                                           # rear face of the bar: the radiator's top tank begins .15 behind RAD_REAR
REAR=[(-37.6,-33.3),(-35.6,-32.7),(-33.2,SEAM),(29.5,SEAM),(32.5,-32.8),(35.5,-33.7),(37.6,-34.1)]
FRONT=[(37.5,-37.9),(36.4,-39.4),(34.5,-41.2),(33.7,-43.0),(32.3,-44.0),(29.4,-44.0),(27.4,-43.3),(24,-43.2),(22,-42.7),(20,-41.95),(17,-42.0),(13.2,-42.1),(8.2,-41.95),(4.6,-41.55),(.4,-41.5),(-.5,-41.2),(-1.2,-40.88),(-1.9,-40.75),(-3.4,-40.75),(-4.1,-40.9),(-4.9,-41.3),(-5.8,-41.58),(-10.2,-41.7),(-16.8,-41.6),(-19.8,-41.25),(-22.3,-41.35),(-24.6,-42.1),(-27.2,-42.9),(-29.4,-44.0),(-32.3,-44.0),(-33.7,-43.0),(-34.5,-41.4),(-36.4,-39.8),(-37.5,-38.8)]
FRONT=[tuple(q) for q in fillet_open([(x,y,2.0) for x,y in FRONT],4)]
ry=lambda x:np.interp(x,*zip(*REAR))
fy=lambda x:np.interp(x,*zip(*sorted(FRONT)))
PROF=np.array([(-46,-15.75),(-43.1,-15.5)]+RAD_TOP+[(-29,-13.5)],float)
def prof(y):
    """measured top of the bar over y, its creases rounded"""
    y=np.asarray(y,float);return sum(w*np.interp(y+d,PROF[:,0],PROF[:,1]) for d,w in((-.36,.25),(0,.5),(.36,.25)))
def pad(z,x,y,o,h,w):
    """flat seat at the height h inside the outline o, let into the surface z over the width w round it"""
    k=smooth(poly2(np.c_[np.ravel(x),np.ravel(y)],ccw(o))/w,0,1).reshape(np.shape(x));return h+(z-h)*k
rect=lambda x,y,a,b,r=.5:fillet([(x-a,y-b,r),(x+a,y-b,r),(x+a,y+b,r),(x-a,y+b,r)])
SEATS=[]                                                   # flat seats of the bar: outline, height, width of the transition
for i in(1,2):p=joint(f'body.radiator_mounts.{i}')[0];SEATS.append((rect(p[0],p[1],1.55,1.15),p[2],.75))
for i in(3,4):
    p=joint(f'body.headlamps.{i}')[0];e=1 if p[0]>0 else -1
    SEATS+=[(fillet([(e*28.3,-46,0),(e*36.6,-46,0),(e*36.6,p[1]+2.35,.6),(e*28.3,p[1]+2.35,.6)]),p[2]-.07,.8),(rect(p[0],p[1],1.55,1.25,.5),p[2],.25)]      # low corner with the lamp's seat
def bar_z(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));z=prof(y)
    for o,h,w in SEATS:z=pad(z,x,y,o,h,w)
    return z
def bar_fold(x,y):
    if abs(x)>35.7 and y<-35 or abs(x)>37.4:return .0,0
    return (.75,3.2) if y>-37 else (.45,1.9)
xs=np.linspace(-37.4,37.4,13)
lines=[[(x,y) for x in xs] for y in(-41,-40,-39.2,-38.6,-36,-34.6,-34.2,-33.8)]
feats=[(fillet([(12.9,-39.5,.7),(19.3,-39.6,.7),(19.6,-41.0,.6),(18.6,-41.25,.6),(13.3,-41.2,.6)]),.24,.35),
       (fillet([(-23.6,-38.9,.6),(-17.2,-38.8,.6),(-17.4,-40.45,.6),(-23.2,-40.5,.6)]),.24,.35),
       (circ(17.6,-40.4,.62,16),-.1,.16),(circ(-21.6,-39.7,.62,16),-.1,.16)]+[(grow(o,w),0,w) for o,_,w in SEATS if abs(np.mean(np.array(o)[:,1]))<44 and len(o)>8]
holes=[(circ(-26.6,-41.3,.62),.4),(circ(-5.75,-40.28,.5,14),.3),(circ(1.75,-40.28,.45,14),.3),(slot(24,-42.0,.8,1.5,-6),.4),(slot(14.8,-40.35,.5,1.15,90),0),(slot(-19,-39.7,.45,1.2,90),0),(circ(-28.4,-35.3,.2,10),0),(circ(26,-36.5,.2,10),0)]
for i in(1,2):p,_,r_=joint(f'body.radiator_mounts_nuts.{i}');holes.append((circ(p[0],p[1],r_,18),0))         # studs of the radiator brackets
for i in(3,4):p,d,r_=joint(f'headlamps.bolts.{i}');holes.append((circ(p[0],p[1],r_,16),0));add(weldnut(p,d,r_))         # inner bolt of the lamp
add(press(np.array([(x,y) for x,y in REAR]+FRONT),bar_z,bar_fold,feats,holes,T,lines,None,2.6))
# closing channel under the bar, welded to both folded edges
under=lambda x,y:float(bar_z(x,y))-.1                      # middle of the bar's sheet
def hat(x):
    a,b=ry(x)-.78,max(fy(x)+.9,-41.0);return [(a,under(x,a)-2.3),(a-.05,-19.1),(a-.45,-19.5),(b+.45,-19.5),(b+.05,-19.1),(b-.05,under(x,b-.15))]
g=sheet([[(x,)+q for q in hat(x)] for x in np.linspace(-35.6,35.6,40)],-T)
g=cut(g,[rod((x,(ry(x)+fy(x))/2+d,-21),(x,(ry(x)+fy(x))/2+d,-18),r,18) for x,d,r in((-33,0,1.1),(-22,2.4,.5),(-14,0,1.3),(-4,2.4,.5),(3,0,1.1),(12,2.4,.5),(20,0,1.3),(33,0,1.1))]);add(paint(g,'bodydk'))
for s in(1,-1):y0,y1=float(fy(s*35.7))+.5,float(ry(s*35.7))-.65;add(prism([(y,under(s*35.9,y)) for y in np.linspace(y1,y0,9)]+[(y0,-17.6),(max(y0,-41)+.6,-18.8),(y1,-18.8)],.2,(s*35.9-.1,0,0),(1,0,0),(0,1,0)))        # end walls
for x in np.arange(-35,36,7.0):add(paint(weld((x,ry(x)+.02,-14.6),(0,1,0)),'body'))
# ------------------------------------------------------------- side arms: from the bar over the bosses to the inner fenders. All outlines in |x|, y
ARM={1:dict(end=35.2,out=[(35.2,-41.0),(36.0,-39.8),(37.4,-38.0),(39.4,-36.3),(41.6,-35.5),(44.0,-33.9),(45.8,-31.4),(48.5,-27.7),(52.2,-25.0),(53.7,-23.65),(54.95,-22.45),(56.0,-21.45),(56.8,-20.88),(57.7,-20.67),(59,-20.65)],
            inn=[(57.4,-14.2),(56.3,-15.2),(54.6,-16.9),(49.4,-19.8),(45.4,-22.2),(41.2,-25.8),(38.5,-28.9),(36.9,-31.2),(36.0,-32.4),(35.2,-33.2)]),
    -1:dict(end=35.7,out=[(35.7,-41.0),(36.8,-40.4),(38.6,-39.4),(42.2,-37.2),(45.2,-34.4),(47.4,-31.6),(50,-28.4),(52.2,-25.25),(53.7,-23.7),(54.95,-22.45),(56.0,-21.45),(56.8,-20.88),(57.7,-20.67),(59,-20.65)],
            inn=[(57.4,-14.2),(56.4,-15.1),(55,-16.4),(52.4,-18.4),(47.7,-22.5),(42.6,-28.2),(39.6,-31.5),(37.8,-32.8),(36.6,-33.2),(35.7,-33.3)])}
def underside(name,X,Y):
    """height of the underside of an outer panel over the grid X, Y (99 = nothing there)"""
    from mathutils.bvhtree import BVHTree
    with bpy.data.libraries.load(ROOT+'/work/extra.blend') as(a,b):b.objects=[name]
    o=b.objects[0];m=o.matrix_world;t=BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]);Z=np.full((len(Y),len(X)),99.)
    for i,y in enumerate(Y):
        for j,x in enumerate(X):
            q=t.ray_cast(V((x,y,-40)),V((0,0,1)))[0]
            if q:Z[i,j]=q.z
    bpy.data.objects.remove(o);return Z
GX,GY=np.arange(34,64.1,.5),np.arange(-46,-12.9,.5);ROOF=np.minimum(underside('hood',GX,GY),4.)
for _ in(0,):ROOF=np.min([np.roll(ROOF,(i,j),(0,1)) for i in(-1,0,1) for j in(-1,0,1)],axis=0)      # lowest place .5 cm round
for _ in range(10):q=np.pad(ROOF,1,'edge');ROOF=(q[1:-1,1:-1]*4+q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/8
def roof(a,y):
    """highest allowed top of the arms: .3 under the hood's inner frame"""
    u=np.clip((a-GX[0])/.5,0,len(GX)-1.001);v=np.clip((y-GY[0])/.5,0,len(GY)-1.001);i,j=v.astype(int),u.astype(int);u,v=u-j,v-i
    return (ROOF[i,j]*(1-u)+ROOF[i,j+1]*u)*(1-v)+(ROOF[i+1,j]*(1-u)+ROOF[i+1,j+1]*u)*v-.3
PZS={};LAMP=float(at('body.headlamps.6').z)                       # seat of the lamp's outer arm: a flat step beside the arm's upper face
bosses={1:'radiator_support.bolts.1',-1:'radiator_support.bolts.2'};STOP={1:'hood_bumpers.rest.d',-1:'hood_bumpers.rest.p'}      # inner boss with its bolt, outer boss under the hood's rubber stop
for s in(1,-1):
    A=ARM[s];E=A['end'];p1,d1,r1=joint(bosses[s]);p2,_,r2=joint(STOP[s]);lp,ld,lr=joint('headlamps.bolts.%d'%(6 if s>0 else 5));XO=abs(lp[0])+1.7
    o=[(E,-33.5)]+[(E,-37.5)]+[tuple(q) for q in spline(A['out'],2)]+[(XO,-20.65),(XO,-14.2)]+[tuple(q) for q in spline(A['inn'],2)][:-1];o=[(s*x,y) for x,y in o]
    ax=np.array([abs(p2[0])-abs(p1[0]),p2[1]-p1[1]]);ax/=np.linalg.norm(ax);T1,T2=(abs(p1[0])*ax[0]+p1[1]*ax[1],abs(p2[0])*ax[0]+p2[1]*ax[1])
    T0=36.3*ax[0]-34.5*ax[1];Z0=float(prof(-34.5))+T
    hp=np.array([(T0-8,Z0-.5),(T0,Z0),(T0+(T1-T0)*.35,Z0+(p1[2]+.3-Z0)*.28),(T1,p1[2]+.3),(T2-2.2,p2[2]-.3),(T2+14,p2[2]-.3)])
    if s>0:q=joint('body.air_pipe_3.1')[0];tq=q[0]*ax[0]+q[1]*ax[1];hp=np.vstack([hp[:2],[(tq,q[2]+T+.4),(tq+1.5,q[2]+T+.6)],hp[3:]])                 # the arm stays low over the foot of the charge air pipe, then climbs to the boss
    def arm(a,y):
        t=a*ax[0]+y*ax[1];h=sum(w*np.interp(t+d,hp[:,0],hp[:,1]) for d,w in((-1.6,.25),(0,.5),(1.6,.25)))
        k=smooth(a,37.6,42.2);h=(prof(y)+T-.02)*(1-k)+h*k;f=roof(a,y);m=np.minimum(h,f);return m-np.log1p(np.exp(-5*abs(h-f)))/5
    PADS=[(circ(p1[0],p1[1],1.25,20),p1[2],1.15)]+[(circ(p2[0],p2[1],r2+.07,24),p2[2],.45)]
    if s>0:q=joint('body.air_pipe_3.1')[0];z_=q[2]+T;OV=[(q[0]-2.0,q[1]+1.35,1.1),(q[0]+.7,q[1]+1.6,1.1),(q[0]+2.35,q[1]-.4,1.1),(q[0]+2.2,q[1]-1.4,.9),(q[0]-.3,q[1]-1.55,1.1),(q[0]-2.3,q[1]-.2,1.0)];PADS.append((fillet(OV,4),z_,.8))
    def pz(x,y):
        a=np.abs(np.asarray(x,float));y=np.asarray(y,float);z=arm(a,y)
        for k in PADS:z=pad(z,x,y,*k)
        return z+(LAMP-.09*(1-smooth(a,56.8,57.35))-z)*smooth(a,55.4,56.25)     # a hair lower beside the lamp's seat
    def pf(x,y):
        a=abs(x)
        if a<E+.3 or y>-14.4:return 0,0
        if a>XO-.1:return .35,2.3
        if a<38.6:return .38,1.0 if y<-36 else 1.3
        return lerp(a,[50,53],[.5,.36]),1.6
    hl=[(circ(lp[0],lp[1],lr,16),0),(circ(p1[0],p1[1],r1,18),0)]+[(circ(p2[0],p2[1],.32,16),0)]
    ft=[(grow(o_,w),0,w) for o_,_,w in PADS]
    if s>0:
        k=joint('body.air_pipe_3.2')[0];hl+=[(circ(k[0],k[1],float(np.max(size('body.air_pipe_3.2')))/2,16),0),(slot(q[0]-.3,q[1]-.75,.6,1.15,75),0),(circ(51.4,-23.3,.3,12),0),(circ(57.2,-16.3,.45,14),.25)]
        dots=[(43.1,-30.5),(38.7,-32.9),(39.4,-33.6),(46.9,-26.6)]
    else:hl+=[(circ(-50.9,-22.9,.4,14),.25),(circ(-57.2,-16.3,.45,14),.25)];dots=[(-49.6,-24.9),(-41.5,-33.4)]
    ls=[[(s*a,y) for y in ys] for a,ys in((37.6,(-37.4,-35,-32.6)),(39.3,(-36,-35.2,-34.4,-33.6,-32.4,-30.4)),(40.4,(-34.8,-29.6,-27.4)),(42.2,(-34,-29,-26)),(55.4,(-21.1,-20,-18,-17.0)),(55.75,(-20.9,-20,-18,-16.7)),(56.1,(-20.6,-19.6,-18,-16.4)),(56.3,(-20.4,-19.8,-19,-18,-16.1)),(56.8,(-20.2,-19.4,-18,-16.1)))]
    ls+=[[(s*a,y) for a in(E+.5,36.6,37.5)] for y in(-34.4,-34,-33.6)]
    M0=(37.6,-35.2)                                        # stations across the arm: even triangles on the twisted face
    for u,v,n in((M0,(abs(p1[0]),p1[1]),5),((abs(p1[0]),p1[1]),(abs(p2[0]),p2[1]),5)):
        u,v=np.array(u),np.array(v)
        for k in range(1,n):
            c=u+(v-u)*k/n
            if min(np.linalg.norm(c-(abs(q_[0]),q_[1])) for q_ in(p1,p2))>2.6 and (s<0 or np.linalg.norm(c-(40.2,-32.1))>4.2):ls.append([(s*(c[0]-ax[1]*w),c[1]+ax[0]*w) for w in(-2.0,-1,0,1,2.0)])
    PZS[s]=pz;add(press(o,pz,pf,ft,hl,T,ls,None,1.5,1))
    add(weldnut(lp,ld,lr),weldnut(p1,d1,r1));B.append(screw(p1,d1,.62,1.2,'zinc',.32))
    nz=lambda x,y,e=.2:np.array([float(pz(x-e,y)-pz(x+e,y))/2/e,float(pz(x,y-e)-pz(x,y+e))/2/e,1.]);up=lambda x,y,h=0:(x,y,float(pz(x,y))+h)
    for d in dots:add(rev([(0,.09),(.24,.07),(.36,.0),(.36,-.1),(0,-.1)],up(*d),nz(*d),14))
    for y in np.linspace(-38.9,-34.4,4):add(weld(up(s*(E+.75),y,.0),nz(s*(E+.75),y)))                                         # row of welds where the arm laps over the bar
    if s>0:                                                                                                                   # holder of the hood stay: strap with two screws, bow, hook
        a,b=np.array((46.8,-23.6)),np.array((49.7,-23.0));c=(a+b)/2;h=np.linalg.norm(b-a)/2;u=np.array(up(*b))-np.array(up(*a));u/=np.linalg.norm(u);n=nz(*c);n/=np.linalg.norm(n);v=np.cross(n,u)
        g=union([prism(csg.disc_outline([(-h,0,.72),(h,0,.72)],20),.26,(0,0,-.08),(0,0,1),(1,0,0),.04)]+[g_ for e in(-h,h) for g_ in(rod((e,0,.1),(e,0,.28),.6,18),rod((e,0,.2),(e,0,.62),.45,6))]+[pipe([(-.55,-1.0,.1),(-.55,-.9,.75),(-.5,0,1.1),(-.4,.85,.8),(-.38,.95,.05)],.24,8,4),pipe([(h-.1,-.7,.05),(h+.4,-1.1,.35),(h+.9,-.9,.75)],.17,8,3)])
        add(paint(g.transform(np.c_[u,v,n,np.array(up(*c))]),'metalblk'))
# ------------------------------------------------------------- corner plates: upright on the front end of the inner fender, with a forward shelf for the lower fender bolts
FY=float(at('radiator_support.inner_fender_left').y)
for s in(1,-1):
    P2=lambda q:[(s*q_[0],*q_[1:]) for q_ in q]
    ZL=ledge(s,FY)[1];XE=62.2                                  # top edge: rises from the arm to the ledge and ends flush with it, beside the fender's flange
    def cf(x,z):
        if z>-7.95 and abs(x)<XE+.7 or z<-21:return 0,0
        return .35,.75
    o=fillet(P2([(57.2,LAMP+.45,.6),(59.2,LAMP+.95,1.5),(61.0,ZL,1.2),(XE,ZL,.12),(XE,-7.5,.5),(68.2,-7.8,1.2),(70.8,-10.7,2),(72.1,-14.0,2),(72.35,-17.2,.6),(72.3,-21.2,.6),(67.7,-21.2,.8),(66.9,-16.6,1.2),(61.0,-15.4,1.0),(60.0,-12.0,1.0),(57.2,-9.0,.8)]),4)
    ho=[(circ(s*65.7,-11.9,1.7,22),.45),(circ(s*61.7,-10.9,.6,14),.3),*[(circ(s*69.6,at(i).z,size(i)/2+.02,18),0) for i in('front_splash_shield_fasteners.inner.1','front_splash_shield_fasteners.inner.4')],(circ(s*69.7,-14.7,.45,12),0)]
    add(press(o,FY,cf,[(circ(s*65.7,-11.9,2.35,24),.18,.45)],ho,T,[],lambda u,v,w:(u,w,v),1.3,1,(38,90)))
    add(*stitches([((s*x,FY-T,LAMP),(s*(x+.9),FY-T,LAMP)) for x in(57.8,59.3)],(0,-.7,.7),.15))
    add(*stitches([((s*61.4,FY-.09,ZL-.08),(s*(XE-.08),FY-.09,ZL-.08))],(0,0,1),.14),*stitches([((s*XE,FY-.06,ZL-.25),(s*XE,FY-.06,ZL-1.3))],(s*.7,-.7,0),.11))
    for x,z in((60.1,-6.55),(61.2,-5.65),(61.5,-7.9)):add(weld((s*x,FY-T,z),(0,-1,0)))
    # shelf: its outer edge folded down to a flange square to the two lower bolts of the fender
    k='' if s>0 else '.passenger';J=[joint('front_fender.front.%d%s'%(i,k)) for i in(2,1)];N=[j[1][:2]/np.linalg.norm(j[1][:2]) for j in J];TG=[np.array([-s*abs(n[1]),-abs(n[0])]) for n in N];(a,_,_),(b,_,_)=J;zt=(a[2]+b[2])/2+3.0
    e=[a[:2]-TG[0]*1.2,a[:2]-TG[0]*1.0,a[:2],a[:2]+TG[0]*1.0,b[:2]-TG[1]*.8,b[:2],b[:2]+TG[1]*1.0,b[:2]+TG[1]*2.0];e.insert(4,(e[3]+e[4])/2-N[0]*.35)
    o=[tuple(q) for q in e]+[(s*67.3,-24.0),(s*66.6,-22.6),(s*66.4,-18),(s*66.6,FY-.1),(s*71.9,FY-.1),tuple(e[0]-N[0]*1.0)]                         # rear end cut square to the flange
    def sf(x,y,e=np.array(e)):
        if np.hypot(*(np.array((x,y))-e[0]))<.02:return 0,0
        for u,v in zip(e[:-1],e[1:]):
            d=v-u;t=np.clip((np.array((x,y))-u)@d/(d@d),0,1)
            if np.linalg.norm(np.array((x,y))-u-t*d)<.02:return .4,lerp(np.linalg.norm(np.array((x,y))-e[-1]),[0,1.1],[2.4,4.35])
        return (0,0) if y>FY-.3 else (.35,.8)
    g=press(o,zt,sf,[(fillet(P2([(68.0,-16.2,.8),(70.9,-16.2,.8),(69.0,-21.6,.8),(67.9,-21.6,.8)]),4),-.2,.4)],[(circ(s*69.2,-17.7,.6,16),.3)],T,[],None,1.2,1)
    for i,(p,d,_) in zip((7,6),J):r=joint('front_fender_bolts.%d%s'%(i,k))[2];g=union([g-rod(p-d*1,p+d*1,r,16),weldnut(p,d,r)])
    add(g,*stitches([((s*x,FY-T,zt),(s*(x+.9),FY-T,zt)) for x in(67.4,70.2)],(0,-.7,.7),.15))
    # tab under the fender's upper lip, on the outer edge of the lamp step
    p,d,_=joint('front_fender.top.1'+k);r=joint('front_fender_bolts.1'+k)[2];x0=XO-T+.02;zt=float(p[2])
    g=strip([(x0,LAMP-1.4),(x0,zt,.4),(63.05,zt)],p[1]-.5,p[1]+2.6,T,1)
    if s<0:g=g.mirror((1,0,0))
    add(cut(g,[rod(p-d*1,p+d*1,r,16)]),weldnut(p,d,r),*[weld((s*(x0-T),p[1]+q,LAMP-1.9),(-s,0,0)) for q in(1.4,2.2)])
# ------------------------------------------------------------- tape over the bar (two strips), taken up where the loom rests on it
for k,(p,q) in enumerate((((-12.7,-33.6),(-10.0,-39.85)),((10.4,-33.9),(8.35,-41.75)))):
    j=at('body.headlamp_relay_harness_fittings.%d'%(2-k));p,q=np.array(p),np.array(q);m=np.array((j.x,j.y));R=[]
    for y in np.r_[np.linspace(p[1],m[1]+1.9,4),m[1]+np.array((1.4,1.0,.7,.45,0,-.45,-.7,-1.0,-1.3)),np.linspace(m[1]-1.5,q[1],3)[1:]]:
        if y<q[1]:continue
        x=np.interp(y,(q[1],m[1],p[1]),(q[0],m[0],p[0]));R.append([(x+w,y+.12*w,float(bar_z(x,y))+.05+.02*math.sin(5*x+3*y+w)*(abs(y-m[1])>.9)) for w in(-1,-.94,.0,.94,1)])
    R=np.array(R);R[:,0,2]=R[:,1,2];lo=R.copy();lo[:,:,2]=np.minimum(bar_z(R[:,:,0],R[:,:,1])-.05,99);a,b=R.shape[:2];v=np.vstack([R.reshape(-1,3),lo.reshape(-1,3)])
    g=union([M.hull_points(np.vstack([R[i:i+2,c:c+2].reshape(-1,3),lo[i:i+2,c:c+2].reshape(-1,3)])) for i in range(a-1) for c in range(b-1)]);add(paint(g,'tapeblk'))
# ------------------------------------------------------------- upright tabs that take the upper edge of the bumper cover
for x in(-32.12,32.12):
    yb=float(max(fy(x)+.9,-41.0));Y,ZT=-46.58,-17.65-T/2
    t=strip([(yb-.02,under(x,yb-.02)),(yb-.02,ZT-1.0,.4),(-43.6,ZT-1.0,.4),(-43.9,ZT,.3),(Y-1.2,ZT)],x-1.2,x+1.2,T)
    add(t-rod((x,Y,-20),(x,Y,-15),.31,14),paint(rod((x,Y,ZT-T/2-.45),(x,Y,ZT-T/2+.02),.55,6)-rod((x,Y,-20),(x,Y,-15),.31,14),'zinc'))
# ------------------------------------------------------------- tabs hanging from the bar, lapped on the front of its closing channel
front=lambda x:float(max(fy(x)+.9,-41.0))
for i in(1,2):                                               # condenser: flat rear face, edges turned forwards, weld nut in front
    p,d,r=joint(f'ac_condenser.bolts.{i}');ys=float(p[1]);yt=front(p[0])+.09
    o=fillet([(p[0]-1.6,-17.5,.5),(p[0]+1.6,-17.5,.5),(p[0]+1.6,-24.0,.8),(p[0]-1.6,-24.0,.8)],4)
    g=press(o,lambda x,z:ys+(yt-ys)*smooth(z,-20.5,-19.7),lambda x,z:(.32,lerp(z,[-20.6,-19.6],[.75,.45])) if z<-18.0 else (0,0),[],[(circ(p[0],p[2],r,16),0)],T,[[(p[0]+a,z) for a in(-1.2,1.2)] for z in(-20.5,-20.1,-19.7)],lambda u,v,w:(u,w,v),1.1,0)
    add(g,weldnut(p,d,r),*[weld((p[0]+a,yt-T,-18.3),(0,-1,0)) for a in(-.8,.8)])
def foot_tab(p,y1,w=1.3,nut=0):
    """angle: down from the bar, foot forwards to y1 with its flat underside at the height of p, both edges turned up"""
    yt=front(p[0])-.11;z=float(p[2]);x=float(p[0]);g=strip([(yt,-17.5),(yt,z+T,.45),(y1,z+T)],x-w,x+w,T)
    o=fillet([(yt+.1,-19.9,0),(yt-.05,-19.9,0),(yt-.6,-20.7,.5),(yt-.6,z+1.75,.8),(yt-1.35,z+.75,.6),(y1+.3,z+.72,.35),(y1,z+.3,.1),(y1,z+T/2,0),(yt-.35,z+T/2,0),(yt+.1,z+.6,0)],3)
    e=[prism(o,T,(x+q,0,0),(1,0,0),(0,1,0),.04) for q in(-w,w-T)]
    k=[weld((x+a,yt,-18.4),(0,-1,0)) for a in(-.7,.7)]
    if nut:g=g-rod((x,p[1],z-1),(x,p[1],z+1),nut,16);k.append(weldnut(np.array(p,float),np.array((0,0,-1.)),nut))
    add(union([g]+e+k))
for i in(1,2):p,_,r=joint(f'charge_air_cooler.bolts.{i}');foot_tab(p,-43.7,nut=r)
p=np.array(at('body.charge_air_cooler_stay'),float);foot_tab(p,-44.6,1.35)
add(*[q for a in(-1,1) for q in stitches([((p[0]+a*1.08,y,p[2]),(p[0]+a*1.08,y+.7,p[2])) for y in(-43.95,-42.95)],(0,0,-1),.12)])   # weld of the stay
# ------------------------------------------------------------- side brackets: pressed arch from the corner panel down to the rail top, open for the air conditioning pipes
rt,rb=RAIL[0,3:];LT=-61.0                                  # top and underside of the rail; LT: top of the lower bar
plane=lambda u,v,w:(u,w,v)
FT=.2                                                      # sheet of the foot plates
def bracket(s,face,o,inn,front,rear,bead,holes):
    """face: |x| of the smooth side; the edges are folded away from it, over the rail. o, inn: outer line and rim of the opening, y z, from the foot of the front leg to that of the rear leg"""
    way=1 if face<43 else -1                                # +1: smooth side inboard, folds outboard
    zf=rt+.03;outl=fillet([(o[0][0],zf,.5)]+o[1:-1]+[(o[-1][0],zf,.5),(inn[-1][0],zf,.5)]+inn[1:-1][::-1]+[(inn[0][0],zf,.5)],4)
    yb0,yb1=o[0][0],o[-1][0];ip=np.array(fillet([(p[0],p[1],p[2] if len(p)>2 else 0) for p in inn]+[(inn[-1][0],-40),(inn[0][0],-40)],4))
    def pf(y,z):
        if abs(poly2(np.array([(y,z)],float),ip)[0])<.06 and z>zf+.35:return .35,.95       # rim of the opening
        if z>-14.3 and y<-33.4:return 0,0                                                  # stands with its raw edge in the arm
        f=y<-30;return .35,(lerp(z,*front) if f else lerp(z,*rear))
    to=lambda u,v,w:(s*(-w*way),u,v)
    g=press(outl,-way*face,pf,bead,holes,.22,[],to,1.5,0,(38,90))
    y0,y1=yb0-.0,yb1+.0;a,b=sorted((face+.05*way,face+way*6.75))
    a,b=max(a,39.25),min(b,46.05)
    foot=press(fillet([(s*a,y0,.7),(s*b,y0,.7),(s*b,y1,.7),(s*a,y1,.7)]),-rt,lambda u,v:(.2,.42),[],[(circ(s*43.9,y0+3.6,.42,14),0),(circ(s*43.9,y1-1.6,.42,14),0),(slot(s*41.2,y1-3.4,.7,1.5,90),0)],FT,[],lambda u,v,w:(u,v,-w),2.4,0,(38,90))
    x=s*(face+way*1.9);W=[]
    for y in np.arange(yb0+2.6,yb1-1.5,3.0):W.append(((s*b,y,rt+.13),(s*b,y+1.3,rt+.13)))
    for xx in(40.6,43.6):W+=[((s*xx,y0,rt+.13),(s*(xx+1.2),y0,rt+.13)),((s*xx,y1,rt+.13),(s*(xx+1.2),y1,rt+.13))]
    st=stitches(W[:-4],(s*.7,0,.7),.15)+[q for i,e in enumerate(W[-4:]) for q in stitches([e],(0,-.7 if i%2==0 else .7,.7),.15)]
    # spots: through the folds of the legs, and along the arch
    sp=[weld((s*x_,y,rt+FT),(0,0,1)) for x_,y in((42.6,y0+1.0),(40.9,-29.0),(44.6,-29.0),(40.9,-32.6),(44.6,-32.6))]
    return union([g,foot]+st+sp)
def eyelet(g,p,r=.95):
    """hole with a small rolled collar through the front wall"""
    p=np.array(p,float);return union([cut(g,[rod(p-(0,1,0),p+(0,.5,0),r+.08,20)]),rev([(r,.42),(r,.0),(r+.1,-.07),(r+.3,-.04),(r+.36,.03),(r+.2,.1),(r+.16,.42)],p,(0,1,0),20)])
FRONT_L=([rt,rt+2.5,rt+6.5,rt+10],[6.1,4.6,1.9,1.3]);REAR_L=([rt,rt+2.5,rt+6,rt+10],[3.0,2.4,1.3,1.2])
def top(s):
    """the leg's upper edge runs in the middle of the arm's sheet"""
    return [(y,float(PZS[s](s*39.25,y))-.13) for y in(-35.95,-35.2,-34.4,-33.75)]
kb=bracket(1,39.2,[(-36.7,0),(-36.7,-19.2,2.0)]+top(1)+[(-33.3,-14.75,.8),(-27.8,-15.7,2.5),(-22.5,-19.4,2.2),(-22.5,0)],
    [(-34.25,0),(-34.25,-16.9,1.3),(-32.4,-16.5,1.2),(-28.6,-17.6,1.5),(-24.75,-19.9,.9),(-24.75,0)],FRONT_L,REAR_L,
    [(slot(-35.45,-20.4,.8,4.6,90),-.22,.24)],[])
add(eyelet(kb,(42.0,-36.7,rt+2.3)))
# right: the beam ducks under the overflow hose; both air conditioning lines pass through the opening
kb=bracket(-1,39.2,[(-36.7,0),(-36.7,-19.2,2.0)]+top(-1)+[(-33.2,-16.9,1.4),(-29.6,-18.6,2.0),(-22.4,-19.3,1.7),(-22.4,0)],
    [(-34.25,0),(-34.25,-18.7,1.1),(-32.8,-18.4,.9),(-30.6,-20.4,1.6),(-24.75,-20.9,.7),(-24.75,0)],FRONT_L,([rt,rt+2.5,rt+6,rt+10],[2.4,2.0,1.2,1.2]),
    [(slot(-35.45,-20.6,.8,4.6,90),-.22,.24)],[])
add(eyelet(kb,(-42.0,-36.7,rt+2.3)))
for s in(1,-1):add(*stitches([((s*39.18,y,float(PZS[s](s*39.18,y))-T),(s*39.18,y+.8,float(PZS[s](s*39.18,y+.8))-T)) for y in(-35.8,-34.6)],(-s*.7,0,-.7),.14))
# ------------------------------------------------------------- hangers: bent straps from the inboard face of the rails down inside the undertray's walls to the ends of the lower bar
RI=RAIL[0,1];XB=37.0;HB=[(35.6,-27.1),(35.6,-24.1)]                # inboard face of the rail, end of the bar, bolts strap to bar
def tri(a,b,c,cut_,r=.5):return fillet([(*q,r) for q in grow(np.array([a,b,c],float),-cut_)],3)
class way:
    """course of the strap's outer face, |x| and z from the rail down and in along the bar. v runs like z on the upright part and on along the foot"""
    def __init__(s,P):
        q=[np.array(P[0][:2],float)]
        for i in range(1,len(P)-1):                                  # true arcs, a point every 6 degrees
            p,a,b=(np.array(P[k][:2],float) for k in(i,i-1,i+1));a-=p;b-=p;a/=np.linalg.norm(a);b/=np.linalg.norm(b);c=math.acos(np.clip(a@b,-1,1));t=P[i][2]/math.tan(c/2);m=a+b;m=p+m/np.linalg.norm(m)*P[i][2]/math.sin(c/2)
            u,w=p+a*t-m,p+b*t-m;g=math.pi-c;k=max(2,math.ceil(math.degrees(g)/6));q+=[m+(u*math.sin(g*(1-j/k))+w*math.sin(g*j/k))/math.sin(g) for j in range(k+1)]
        q=np.array(q+[np.array(P[-1][:2],float)]);d=np.linalg.norm(np.diff(q,axis=0),axis=1);s.q=q;s.v=q[0,1]-np.r_[0,np.cumsum(d)]
        t=np.gradient(q,s.v,axis=0,edge_order=1);t/=-np.linalg.norm(t,axis=1)[:,None];s.n=np.c_[-t[:,1],t[:,0]]
    def at(s,v):
        f=lambda c:float(np.interp(-v,-s.v,c));return np.array([f(s.q[:,0]),f(s.q[:,1])]),np.array([f(s.n[:,0]),f(s.n[:,1])])
    def foot(s,x):k=s.q[:,1]<s.q[-1,1]+.01;return float(np.interp(-x,-s.q[k,0],s.v[k]))
def hanger(s,P,skew,depth,rows):
    """P: way of the strap. skew: how far it leans outboard per cm rearward, over z. depth: height of the folded edges over v"""
    W=way(P);ve=W.v[-1];bend=[v for v in W.v if v<-37];K=lambda v:lerp(v,*skew)
    yf=lambda v:lerp(v,[ve,-60,-58.5,-42.5,-39,-37],[-28.45,-28.4,-28.3,-28.3,-28.85,-29.25]);yr=lambda v:lerp(v,[ve,-61,-58.5,-42.5,-39,-37],[-22.85,-23.0,-23.4,-23.4,-22.5,-21.8])
    st=sorted({round(v,3) for v in bend if v>ve+.8}|{-37.0,-37.4,-37.8,-38.3,-38.8,-39.4,-40,-42,-45,-48,-51,-54,-57})
    o=[(yf(ve),ve,.8)]+[(yf(v),v,.0) for v in st]+[(-29.3,-36.5,.5),(-29.3,-35.15,.5),(-24.6,-28.95,1.0),(-21.75,-28.95,.7),(-21.75,-36.5,.8)]+[(yr(v),v,0) for v in st[::-1]]+[(yr(ve),ve,.8)]
    def pf(y,v):
        d=min(lerp(v,*depth),.33+.5*(v-ve));return (0,0) if d<.05 else (min(.38,.7*d),d)
    def to(u,v,w):
        q,n=W.at(v);return s*(q[0]+n[0]*w+K(v)*(u+25.5)),u,q[1]+n[1]*w
    fy_=lambda v:yf(v)+.75;ry_=lambda v:yr(v)-.75;hl=[(circ(-23.9,-32.3,.85,18),.3)]
    for i in range(len(rows)-2):                                      # struts run to and fro between the two edges
        a,b,c=rows[i:i+3];f,r=(fy_,ry_) if i%2==0 else (ry_,fy_);hl.append((tri((f(a),a),(r(b),b),(f(c),c),.38),.3))
    ln=[[(y,v) for y in np.linspace(yf(v)+.75,yr(v)-.75,5)] for v in st if v<-58.6]
    g=press(fillet(o,4),0,pf,[(slot(-25.85,-55.7,2.0,4.4,90,6),-.18,.6)],hl,.25,ln,to,1.3,0,(38,90))
    xi=RI-.25;d=(-s*.7,0,0)                                           # welds on the rail: round the plate's edge, two plugs in the rail's lower lip
    w=stitches([((s*(RI-.13),-21.75,z),(s*(RI-.13),-21.75,z-1.6)) for z in(-29.8,-32.2,-34.4)],(-s*.7,.7,0),.16)+stitches([((s*(RI-.13),-24.3,-28.95),(s*(RI-.13),-22.4,-28.95))],(-s*.7,0,.7),.16)+stitches([((s*(RI-.13),-29.3,-35.35),(s*(RI-.13),-29.3,-36.2))],(-s*.7,-.7,0),.16)
    return paint(union([g]+w+[weld((s*xi,y,-35.65),(-s,0,0)) for y in(-28.2,-25.6,-23.0)]),'bodydk')
FT_=LT-.02
add(hanger(1,[(RI,-28.95),(RI,-37.6,4),(39.4,-51.5,6),(39.42,-54.6,6),(38.97,-58.2,6),(38.6,FT_,1.15),(34.2,FT_)],([-62,-57.5,-54,-48,-38],[.13,.13,.08,0,0]),
    ([-61,-59.7,-58.4,-56.5,-55,-53,-49.5,-46,-41.5,-40,-38.6,-37.6,-36.9],[.6,.5,.28,.28,.34,.42,1.4,2.0,2.0,1.75,1.1,.4,.06]),[-38.7,-42.4,-46.1,-49.8,-53.0]))
add(hanger(-1,[(RI,-28.95),(RI,-49,6),(38.75,-54,6),(38.6,-58,6),(38.45,FT_,1.15),(34.2,FT_)],([-62,-38],[0,0]),
    ([-61,-59.5,-56.5,-53.2,-51.0,-47,-41.5,-40,-38.6,-37.6,-36.9],[.6,.6,.9,1.0,1.8,2.0,2.0,1.75,1.1,.4,.06]),[-38.7,-42.4,-46.1,-49.8,-53.0]))
# ------------------------------------------------------------- lower bar
yf=float(at('subframe.ps_cooler_pipe_fittings.1').y+.005);yb=-22.0;ym=(yf+yb)/2
pins=(-30.0,26.0);gy=-27.2
ft=[(slot(x,ym,1.9,l),.28,.45) for x,l in((-20.2,11),(-3.2,15),(14.6,13))]+[(circ(x,gy,1.7,20),-.25,.4) for x in pins]
hl=[(circ(x,gy,.95),0) for x in pins]+[(circ(-11.7,ym,.9),.35),(circ(6.2,ym,.9),.35),(slot(32.4,ym,1.4,3.0,90),.35),(slot(-33.1,-25,1.3,3.0,90),.35),(circ(23.0,-24.6,.5,10),0),(circ(-26.6,-24.6,.5,10),0)]
g=press(fillet([(-XB,yf,1),(XB,yf,1),(XB,yb,1),(-XB,yb,1)]),LT,lambda x,y:(.5,3.3),ft,hl,.25,[],None,2.9,1,(38,90))
g=cut(g,[rod((x,yf-1,-62.75),(x,yf+1,-62.75),.55,16) for x in(-33,-12.5,13.5,33)]);add(paint(g,'metalblk'))
XC=XB-.13                                                    # closing plate with openings for the socket under the four bolts
g=press(fillet([(-XC,yf+.13,.87),(XC,yf+.13,.87),(XC,yb-.13,.87),(-XC,yb-.13,.87)]),-63.35,None,[],[(circ(x,ym,r,n),0) for x,r,n in((-28,1.3,14),(-14,.6,10),(0,1.3,14),(14,.6,10),(28,1.3,14))]+[(circ(s*x,y,1.05,18),0) for s in(1,-1) for x,y in HB],.25,[],None,2.8,1);add(paint(g,'metalblk'))
for x in np.arange(-35,36,14.0):
    if min(abs(x-q) for q in(-26,0,28))>1.6:add(paint(weld((x,yf,-63.47),(0,-1,0)),'metalblk'))
for x in pins:add(paint(rev([(.45,-.5),(1.1,-.5),(1.25,-.35),(.9,-.24),(.9,.02),(1.45,.02),(1.45,.3),(1.2,.62),(.7,.62),(.45,.4)],(x,gy,LT-.25),(0,0,1),16),'rubber'))
for s in(1,-1):                                              # bolts from below into nuts welded on the straps' feet
    for x,y in HB:add(weldnut(np.array((s*x,y,LT-.02)),np.array((0,0,-1.)),.31,.25));B.append(screw((s*x,y,LT-.25),(0,0,-1),.55,1.1,'zinc',.25))
DRILL=[rod((s*x,y,LT-.6),(s*x,y,LT+.4),.31,14) for s in(1,-1) for x,y in HB]
# ------------------------------------------------------------- hood lock
blk=lambda g:paint(g,'metalblk');K=[]
cx=-1.0;yk=-41.75
bp=fillet([(-7.4,-17.1,.5),(-5.6,-16.5,.4),(3.6,-16.5,.4),(5.4,-17.1,.5),(5.4,-19.6,.5),(3.8,-22.9,.8),(-5.8,-22.9,.8),(-7.4,-19.6,.5)])
g=press(bp,yk,lambda u,v:(.3,.7),[],[(slot(cx,-19.3,1.5,3.0,90),0)],.25,[],plane,1.4,1,(38,90));K.append(g)      # back plate, edge folded forwards
for x in(-4.9,3.1):                                                                                              # two cheeks for the pivots
    K.append(prism(fillet([(-42.0,-17.0,.3),(-45.1,-17.6,.7),(-45.6,-19.4,.8),(-44.2,-21.6,.6),(-42.0,-22.0,.3)]),.22,(x-.11,0,0),(1,0,0),(0,1,0)))
K.append(strip([(-42.0,-22.2),(-44.6,-22.2,.4),(-45.2,-21.4)],-5.0,3.2,.22))                                      # floor of the lock, drains
G+=[blk(k) for k in K]
SX=float(at('hood_striker').x) if 'hood_striker' in __import__('anchors').JOINTS else 0.            # the hood's striker loop comes down here, y -46.6 to -42.8, bottom z -20
hx=[(x,-44.2+.5*math.cos(a),-18.3+.5*math.sin(a)) for a in np.linspace(0,2*math.pi*9,9*9+1) for x in(-4.3+3.0*a/(2*math.pi*9),)]
add(paint(csg.pipe(hx,0.105,5,1,raw=True),'steel'),blk(rod((-5.35,-44.2,-18.3),(-.85,-44.2,-18.3),.2,12)),blk(pipe([(-1.3,-43.72,-18.3),(-1.05,-44.0,-18.35),(-.9,-44.2,-18.3)],.105,6,4)),blk(pipe([(-4.25,-43.72,-18.3),(-4.6,-44.0,-18.3),(-4.95,-44.0,-18.6)],.105,6,4)))
add(blk(rod((-5.3,-43.7,-20.75),(3.5,-43.7,-20.75),.33,14)),*[paint(rod((x,-43.7,-20.75),(x+d,-43.7,-20.75),.5,16,.42),'zinc') for x,d in((3.19,.3),(-4.99,-.3))])
claw=fillet([(-43.1,-21.4,.3),(-44.4,-21.4,.4),(-45.2,-19.7,.4),(-45.4,-17.4,.25),(-44.9,-16.9,.2),(-43.6,-17.3,.2),(-43.6,-17.7,.15),(-44.3,-17.9,.25),(-44.1,-19.4,.3),(-43.2,-19.8,.3)])
add(blk(prism(claw,.45,(SX+.72,0,0),(1,0,0),(0,1,0),.06)),blk(rod((SX-.62,-44.75,-18.5),(SX+.9,-44.75,-18.5),.3,14)))                                      # catch with the pin that holds the loop from inside
add(blk(prism(fillet([(-43.1,-21.3,.3),(-44.2,-21.3,.3),(-44.7,-18.3,.4),(-44.2,-17.8,.3),(-43.7,-18.3,.3),(-43.2,-20.2,.3)]),.25,(-1.1,0,0),(1,0,0),(0,1,0),.05)))
add(blk(prism(fillet([(-43.0,-21.2,.3),(-44.3,-21.2,.3),(-45.0,-19.0,.4),(-46.6,-18.4,.35),(-46.9,-17.6,.3),(-44.6,-17.9,.4),(-43.2,-19.6,.3)]),.3,(-3.2,0,0),(1,0,0),(0,1,0),.05)))
add(blk(strip([(-46.0,-18.05),(-47.2,-17.75,.3),(-48.0,-18.2)],-3.6,-1.6,.2)))                                      # finger tab of the safety catch
add(blk(rod((3.0,-43.1,-19.9),(4.9,-43.1,-19.9),.5,16)),
    paint(pipe([(4.8,-43.1,-19.9),(5.8,-43.1,-19.9),(6.15,-43.2,-20.6),(6.1,-43.4,-22.3)],.24,10,5),'rubber'))
for q,w in(((-6.3,-18.4),0),((4.3,-18.4),0),((cx,-20.95),1)):                                                      # hood lock: two bolts and a nut (manual)
    p=(q[0],yk-.25,q[1]);w and seat(p,(0,-1,0));B.append(hexnut((q[0],yk-.265,q[1]),(0,-1,0),.5,.27) if w else screw(p,(0,-1,0),.52))
    if w:add(paint(rod((q[0],yk,q[1]),(q[0],yk-1.15,q[1]),.24,12),'zinc'))
# seat for the two bolts behind the plate, and struts from the bar down to it
add(strip([(yk+.02,-22.6),(yk+.02,-17.4)],-5.4,3.4,T),strip([(yk+.02,-22.8),(yk+.02,-18.3,.4),(-40.7,-17.6,.4),(-40.6,under(0,-40.6))],-6.9,-5.7,T),strip([(yk+.02,-22.8),(yk+.02,-18.3,.4),(-40.7,-17.6,.4),(-40.6,under(0,-40.6))],3.7,4.9,T))
HK=lambda y:float(bar_z(-19,y))
# small hook standing in the keyhole of the left pad
add(paint(strip([(-39.75,HK(-39.75)-.1),(-40.6,HK(-40.6)+.3,.2),(-42.4,HK(-41)+.1,.3),(-42.8,HK(-41)-.7)],-19.3,-18.6,.14),'metalblk'))
if __name__=='__main__':
    half=lambda up:[p for p in G if (p.bounding_box()[2]>rb+.5)==up]                              # the frame rails lie between the upper and the lower half
    whole=lambda g:union([p for p in g.decompose() if p.volume()>.01])
    g=union([whole(union(half(True))).simplify(SIMP),whole(cut(union([p.simplify(.01) for p in half(False)]),DRILL))]);n=g.decompose()
    print('pieces',len(n),[(round(p.volume(),2),[round(v,1) for v in p.bounding_box()]) for p in n],g.num_tri())
    parts=sorted(g.decompose(),key=lambda c:-c.bounding_box()[5]);print('pieces',[(round(c.volume(),2),[round(v,1) for v in c.bounding_box()]) for c in parts])
    up=union([c for c in parts if c.bounding_box()[2]>rb+.5 and c.volume()>.01]);lo=union([c for c in parts if c.bounding_box()[2]<=rb+.5])
    a=tidy(make('radiator_support',up,'body'));l=tidy(make('radiator_lower_support',lo,'metalblk'));b=make('radiator_support_bolts',union(B).simplify(.012),'zinc');save('radiator_support',[a,l,b])
    import json;assert len(BOLTAT)==len(B);json.dump([[p,d] for p,d in BOLTAT],open(ROOT+'/body/out/rs_bolts.json','w'));print('fasteners',len(B))
