"""Front door pillars with the front end of the sills: closed pressed boxes between front fender, footwell and door.
Built for each side in |x|, the passenger's side is mirrored at the end; the two differ in the holes of the footwell's side wall, which come from the joints. Inside of fender and side step comes from the panels themselves, everything else from body_if.py and the joints"""
from start import *
from anchors import JOINTS
from mathutils.bvhtree import BVHTree
T=.25;WALL=.62;GAP=.5;XMAX=79.7                      # sheet; room for the pressed fields; air to the fender's skin; furthest |x| of the outer wall
A='front_pillar_left'
ZS=SILL()[1][1];ZT=PILLAR_TOP;YS=PILLAR_Y+1.5;SX=(72.35,71.95)  # top of the sill, top of the pillar, face for the door's weatherstrip: y, |x| of its step at the hinge face and at the edge
FY=at('side_step_fasteners.front').y     # front of the sill
FLOOR_END=Y_END-.62                                    # the floor's edge lies against the sill up to here
# ---------------- the panels in front of it
def mesh(name):
    with bpy.data.libraries.load(ROOT+'/work/extra.blend') as(a,b):b.objects=[name]
    me=b.objects[0].data;M_=b.objects[0].matrix_basis;me.calc_loop_triangles();return [M_@v.co for v in me.vertices],[t.vertices[:] for t in me.loop_triangles]
def panel(name):return BVHTree.FromPolygons(*mesh(name))
FEN,STEP_M=panel('front_fender'),panel('side_step_molding')
def ray(t,y,z,x=65.):h=t.ray_cast(V((x,y,z)),V((1,0,0)))[0];return h.x if h else 1e3
_Z=[ZT-.02,ZT-.5,ZT-1,ZT-2,ZT-3,ZT-4,ZT-5,ZT-7,ZT-10,-18,-25,-32,-36,-39,-41.5,-44,-46,ZS]
def _edge(y0,y1):
    o=[min(XMAX,min(ray(FEN,y,z) for y in np.linspace(y0,y1,4))-GAP) for z in _Z];o[-1]=SILL()[2][0]
    for i in range(len(_Z)):                              # drawn in towards the sill in one sweep
        t=np.clip((-38-_Z[i])/(-38-ZS),0,1);o[i]=min(o[i],XMAX-(XMAX-o[-1])*t*t*(3-2*t))
    return np.array(o)
_F,_R=_edge(PILLAR_FRONT+.1,57),_edge(70,PILLAR_Y)
def xo(y,z):
    a,b=[float(np.interp(-z,[-q for q in _Z],k)) for k in(_F,_R)];return a+(b-a)*float(np.clip((y-PILLAR_FRONT)/(PILLAR_Y-PILLAR_FRONT),0,1))
CLIP=np.array([v for v in mesh('side_step_clips')[0] if v.y<65]);CLIP=(CLIP.min(0)+CLIP.max(0))/2       # middle of the first clip of the side step, it points up into the shelf
def web(y):return ray(STEP_M,y,-58.3)
_Y=np.linspace(FY,SILL_Y,11);_W=[web(y) for y in _Y]
def pocket(y):
    """inner wall of the pocket and edge of the flange that reaches into the side step"""
    w=float(np.interp(y,_Y,_W));return w-2.52,w-.35
# ---------------- sections
def bends(P,n=3):
    """corners (x,y,r) -> closed line with round bends"""
    o=[]
    for i,p in enumerate(P):
        c=np.array(p[:2],float);a=np.array(P[i-1][:2],float)-c;b=np.array(P[(i+1)%len(P)][:2],float)-c;la,lb=np.hypot(*a),np.hypot(*b);a/=la;b/=lb;h=math.acos(np.clip(a@b,-1,1))/2;l=min(p[2]/max(math.tan(h),1e-3),.45*la,.45*lb)
        k=p[3] if len(p)>3 else n
        for j in range(k+1):t=j/k;q=c+a*l*(1-t)**2+b*l*t*t;o.append(q)                 # soft corner
    return np.array(o)
def rise(z,r):
    """fillet that runs out on the sill"""
    t=max(0,ZS+r-z);return r-math.sqrt(max(r*r-min(t,r)**2,0))
def pillar(z,i=0):
    f=PILLAR_FRONT+i;h=PILLAR_Y+rise(z,3.0)-i;s=min(YS+rise(z,Y_END-YS),Y_END)-i
    if i:P=[(KICK_X+i,f,.4,1),(xo(f,z)-i,f,.4,1),(xo(h,z)-i,h,.4,1),(KICK_X+i,h,.4,1)]
    else:P=[(KICK_X,f,.55,2),(xo(f,z),f,.6,2),(xo(h,z),h,.5,3),(SX[0],h,.55,3),(SX[1],s,.45,3),(KICK_X,s,.35,2)]
    return [(x,y,z) for x,y in bends(P)]
def low(y,i=0):
    """corners of the sill's section with the pocket for the side step"""
    s=[list(p) for p in SILL()]
    xp,xe=pocket(y);b=at('side_step_clips.low1').z;d=.35*float(np.clip((y-Y_END+1)/(SILL_Y-Y_END),0,1))       # d: air to the fender's rear flange, which comes down to the sill's top edge at the seam
    s[2][0]-=d;s[3][0]-=d;s[5][0]=74.0-.1*(y<60);s[6][0]=s[7][0]=xp;s[8][0]=s[9][0]=xe;s[7][1]=s[8][1]=b+T;s[9][1]=s[10][1]=b;s[0][1]=b+.75
    if i:
        s=[(s[0][0]+i,s[0][1]+i*.5),(s[1][0]+i,s[1][1]-i),(s[2][0]-i,s[2][1]-i),(s[3][0]-i,s[3][1]),(s[4][0]-i,s[4][1]),(s[5][0]-i,s[5][1]+i),(s[6][0]-i,s[6][1]+i),(s[7][0]-i,s[10][1]+i),(s[10][0]+i*.5,s[10][1]+i)]
        return [(x,y,z) for x,z in bends([(*p,.2,1) for p in s])]
    return s
def tube(R,ext=1.):
    """solid through rings that lie square to y; both ends cut flat, so that hollow outlines close properly"""
    a,b=R[0][0][1],R[-1][0][1];mv=lambda q,d:[(x,y+d,z) for x,y,z in q]
    return loft([mv(R[0],-ext)]+R+[mv(R[-1],ext)]).trim_by_plane((0,1,0),a).trim_by_plane((0,-1,0),-b)
R_=[.45,.5,.55,.4,1.2,.35,.35,.35,.08,.08,.45];N_=[1,2,2,1,1,2,1,1,1,1,1]
def yfront(z):t=float(np.clip((ZS-z)/3.4,0,1));return PILLAR_FRONT+(FY-PILLAR_FRONT)*t*t*(3-2*t)
def sill():
    W=[(1,.2),(1,-1),(-1,-1),(-1,0),(-1,0),(-1,1),(-1,1),(-1,0),(0,0),(0,0),(1,0)]
    def ring(y,d=0,c=None):return [(x,y,z) for x,z in bends([(x+a*d,z+b*d,r,n) for (x,z),(a,b),r,n in zip(c or low(y),W,R_,N_)])]
    y0=PILLAR_FRONT;yb=57.6;c=low(FY+.1);front=tube([ring(y0,.4,c),ring(y0+.12,.12,c),ring(y0+.4,0,c),ring(yb,0,c)])
    def push(v):v=np.array(v);v[:,1]+=np.array([yfront(z)-y0 for z in v[:,2]])*np.clip((yb-v[:,1])/(yb-y0-.4),0,1);return v      # the end wall steps back below the pillar
    cuts=[-30,ZS-.7,ZS-1.4,ZS-2.1,ZS-2.8,ZS-3.4,-70]
    front=union([front.trim_by_plane((0,0,-1),-a).trim_by_plane((0,0,1),b).warp_batch(push) for a,b in zip(cuts,cuts[1:])])
    return union([front]+[tube([ring(yb,0,c)]+[ring(y) for y in(yb+.02,61,65,69,73,77,Y_END-1,81.5,SILL_Y)])])
def rr(w,l,r,off,k=5):
    w=w/2+off;l=l/2+off;r=min(max(r+off,.02),w,l);o=[]
    for sx,sy,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        o+=[(sx*(l-r)+r*math.cos(math.radians(a+90*i/k)),sy*(w-r)+r*math.sin(math.radians(a+90*i/k))) for i in range(k+1)]
    return o
class F:
    """a spot on a face: point, outward normal, direction of the length"""
    def __init__(s,p,n,up):
        s.p=np.array(p,float);s.n=np.array(n,float);s.n/=np.linalg.norm(s.n);u=np.array(up,float);u-=s.n*(u@s.n);s.u=u/np.linalg.norm(u);s.v=np.cross(s.n,s.u)
    def solid(s,w,l,r,prof,k=5):
        """prof: (outline offset, height over the face)"""
        return loft([[s.p+s.u*a+s.v*b+s.n*h for a,b in rr(w,l,r,o+1e-4*i,k)] for i,(o,h) in enumerate(prof)])
    def at(s,a,b=0,h=0):return F(s.p+s.u*a+s.v*b+s.n*h,s.n,s.u)
class Press:
    def __init__(s):s.hollow=[];s.cut=[];s.add=[];s.late=[]
    def panel(s,f,w,l,r,h,mat,soft=.42,k=3):
        """a panel pressed h deep into the face (h>0: raised instead when mat starts with +)"""
        up=mat[0]=='+';mat=mat.strip('+');c=soft
        if up:s.add.append(paint(f.solid(w,l,r,[(0,-.12),(0,0),(-.6*c,h*.75),(-1.05*c,h)],k),mat))
        else:
            s.cut.append(paint(f.solid(w,l,r,[(.25,.3),(.0,0)]+([(-.2*c,-h*.12),(-.8*c,-h*.86),(-1.05*c,-h)] if w>9 and mat=='body' else [(-.6*c,-h*.75),(-1.05*c,-h)]),k),mat))
    def hole(s,f,w,l,mat,depth=0,lip=.55,k=None,r=9):
        if k is None:k=2 if l<.6 else 3 if l<2 or mat=='bodydk' else 4
        """drawn hole: rolled edge, collar to the inside. depth = the face lies this deep in a pressed panel"""
        g=f.at(0,0,-depth)
        if not lip and l<1.3:s.late.append(paint(g.solid(w,l,r,[(.03,.35),(0,-.8)],k),'bore'));return        # small ones: a dark hole is all one sees
        if lip:
            s.late.append(paint(g.solid(w,l,r,[(.27,.35),(.27,.0)]+[(.09,-.06)]*(mat=='body')+[(0,-T-.1)],k),mat))
            e=.1
        else:s.late.append(paint(g.solid(w,l,r,([(.07,.35),(.07,0),(0,-.07),(0,-T-.1)] if mat=='body' else [(0,.35),(0,-T-.1)]),k),mat));e=.25
        q=lambda a,b:csg.place(M.cube((l+2*e,w+2*e,b-a)).translate((-l/2-e,-w/2-e,0)),f.p-f.n*a,-f.n,f.u)
        s.hollow.append((q(T+depth,(1.7 if lip else 1.05)+depth),None))
    def spot(s,f,mat,r=.3):i=len(s.add);f=f.at(.05*math.sin(i*2.4),.05*math.cos(i*3.7));s.add.append(paint(rod(f.p-f.n*.05,f.p+f.n*.05,r*1.12,6,r*1.12-.115),mat))
def tapped(p,n,r,h=1.5,turns=2,cone=.09):
    """threaded hole: a cutter with a few turns of thread behind a small chamfer"""
    p=np.array(p,float);n=np.array(n,float);q=.17;c=[(0,-.3),(r+cone,-.3),(r+cone,0),(r,cone)]
    for i in range(turns):c+=[(r+.055,cone+q*(i+.45)),(r,cone+q*(i+.95))]
    w=p@(1.3,.7,2.1);return paint(csg.place(csg.cs(c+[(r,h),(0,h)]).revolve(14),p,-n,(math.cos(w)+n[0]*9,math.sin(w)*(n[1]==0),math.sin(w)*(n[2]==0)+.1)),'steel')
def tidy(o,L=4.985):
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
        if f0.calc_area()<.004 or f0.index in seen:continue
        n=f0.normal.copy();c0=f0.verts[0].co.copy();R=[f0];seen.add(f0.index);i=0
        while i<len(R):
            for e in R[i].edges:
                if len(e.link_faces)!=2:continue
                for q in e.link_faces:
                    if q.index not in seen and q.material_index==f0.material_index and (q.normal.dot(n)>1-4e-6 or q.calc_area()<2e-4) and all(abs((v.co-c0).dot(n))<.004 for v in q.verts):seen.add(q.index);R.append(q)
            i+=1
        if len(R)<4:continue
        S={q.index for q in R};B=[e for q in R for e in q.edges if any(k.index not in S for k in e.link_faces)];u=n.orthogonal().normalized();w=n.cross(u)
        vs=list({v for e in B for v in e.verts});ix={v:i for i,v in enumerate(vs)};P=[V(((v.co-c0).dot(u),(v.co-c0).dot(w))) for v in vs];area=sum(q.calc_area() for q in R)
        sg=np.array([(*P[ix[e.verts[0]]],*P[ix[e.verts[1]]]) for e in B],float)
        rim={(min(a,b),max(a,b)) for a,b in((ix[e.verts[0]],ix[e.verts[1]]) for e in B)}
        def odd(m):                                                                    # inside the field, not in one of its holes
            ya,yb,my=sg[:,1]+.01371*sg[:,0],sg[:,3]+.01371*sg[:,2],m.y+.01371*m.x;a=(ya>my)!=(yb>my);q=sg[a];return int((q[:,0]+(my-ya[a])*(q[:,2]-q[:,0])/(yb[a]-ya[a])>m.x).sum())%2
        def fill(X):
            r=delaunay_2d_cdt(P+X,[(ix[e.verts[0]],ix[e.verts[1]]) for e in B],[],1,1e-6);co=r[0];T_=[tuple(k) for k in r[2]];ar=[abs((co[b]-co[a]).cross(co[c]-co[a]))/2 for a,b,c in T_]
            nb={}
            for i,k in enumerate(T_):
                for a,b in zip(k,k[1:]+k[:1]):nb.setdefault((min(a,b),max(a,b)),[]).append(i)
            done=set();t=[];A=0;tiny=[];cov={}
            def take(Q):
                for j in Q:
                    k=T_[j];t.append(k)
                    for a,b in zip(k,k[1:]+k[:1]):e=(min(a,b),max(a,b));cov[e]=cov.get(e,0)+1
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
                if sum(ar[j] for j in Q)<.002:tiny.append(Q);continue                      # hairline patches: only where the edge needs them
                k=T_[max(Q,key=lambda j:ar[j])]
                if odd((co[k[0]]+co[k[1]]+co[k[2]])/3):take(Q);A+=sum(ar[j] for j in Q)
            for Q in tiny:
                E=[(min(a,b),max(a,b)) for j in Q for a,b in zip(T_[j],T_[j][1:]+T_[j][:1])];E=[e for e in E if e in rim]
                if sum(cov.get(e,0)==0 for e in E)*2>len(E):take(Q)
            return r[0],t,r[3],abs(A-area)<2e-3*area+1e-4
        X=[];lo=[min(p[i] for p in P) for i in(0,1)];hi=[max(p[i] for p in P) for i in(0,1)];h=L*.95
        a_,b_=sg[:,:2],sg[:,2:]
        for j in range(1,int((hi[1]-lo[1])/h/.866)+1):
            for i in range(int((hi[0]-lo[0])/h)+2):
                m=V((lo[0]+h*(i+.5*(j%2)),lo[1]+h*.866*j));q=np.array(m);d=b_-a_;t=np.clip(((q-a_)*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1)
                if np.hypot(*(a_+d*t[:,None]-q).T).min()>1.5 and odd(m):X.append(m)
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
        if ok:use_=set(sum(t,()));ok=all(sum(i<len(P) for i in og[j])==1 or og[j] and min(og[j])>=len(P) for j in use_) and len(rim)<=len(P)+99
        if not ok:
            kept+=1
            if '-v' in sys.argv:print('kept',ok,len(co)-len(P)-len(X),sum(len(k)!=1 for k in og),len(P),len(X),len(R),[round(v,2) for v in c0],[round(v,2) for v in n],round(area,1),o.data.materials[f0.material_index].name)
            continue
        nv=[None]*len(co)
        for i,k in enumerate(og):nv[i]=vs[min(k)] if min(k)<len(P) else bm.verts.new(c0+u*co[i].x+w*co[i].y)
        kill+=R;new+=[([nv[a] for a in q],n,f0.material_index) for q in t]
    bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY')
    for v,n,m in new:
        f=bm.faces.new(v);f.normal_update()
        if f.normal.dot(n)<0:f.normal_flip()
        f.material_index=m;f.smooth=True
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    print('fields left as they were',kept,'open edges',sum(len(e.link_faces)!=2 for e in bm.edges))
    me=o.data;bm.to_mesh(me);bm.free();me.update();me.set_sharp_from_angle(angle=math.radians(32));uv=me.uv_layers[0]
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
    return o
def flat(P,h,ax,at_):
    """outline P in the plane across axis ax, drawn h along it from at_"""
    d=np.eye(3)[ax];u=np.eye(3)[(ax+1)%3];return prism(P,h,d*at_,d,u)
def rounded(a0,a1,b0,b1,r,k=4):return [(a+(a0+a1)/2,b+(b0+b1)/2) for a,b in rr(b1-b0,a1-a0,r,0,k)]
def bead(ps,r,m):return paint(pipe(ps,lambda t:r*.55 if t in(0,1) else r,6,1,True),m)
def seat(P,p,n,up,w,l,base,m,r=.4):
    """pressed pad: flat face on the joint, walls that sweep out into the sheet at the foot"""
    f=F(p,n,up);n_=f.n;top=[f.p+f.u*a+f.v*b for a,b in rr(w,l,r,0,3)]
    P.add.append(paint(loft([[q+(np.array(base(q))-q)*t for q in top] for t in(0,)]+[[q-n_*.09+(q-f.p)*.05 for q in top]]+[[np.array(base(q+(q-f.p)*(.32))) for q in top]]),m))
def fender_pads(P):
    # rear bolt: box on the hinge face near the top
    i='front_fender_bolts.5';p=np.array(at(i));n=np.array(axis(i));f=F(p,n,(0,0,1))
    q=[f.p+f.u*a+f.v*b for a,b in rr(1.8,1.6,.35,0,3)];rim=[k-n*.1+(k-p)*.09 for k in q]
    foot=[np.array((74.95+(k[0]-p[0]+1.0)*1.42,PILLAR_Y-.02,p[2]-1.02+(k[2]-p[2])*1.75)) for k in q]
    for k in rim+foot:k[2]=min(k[2],ZT-.02)
    mid=[a*.93+b*.07+np.array((0,.0,0)) for a,b in zip(foot,rim)];foot=[k+np.array(((k[0]-p[0])*.16,0,min(0,k[2]-p[2]+.6)*.16)) for k in foot]
    mid=[k+np.array((0,.16,0)) for k in mid];P.add.append(paint(loft([q,rim,mid,foot,[k-np.array((0,.2,0)) for k in foot]]),'body'));P.late.append(tapped(p,n,size(i)/2+.02,1.7,0))
    # low bolts: pads pressed down out of the shelf
    zs=SILL()[5][1]
    for i in('front_fender_bolts.8','front_fender_bolts.9'):
        p=np.array(at(i));n=np.array(axis(i));f=F(p,n,(0,1,0));o=lambda r,h:[f.p+f.u*r*math.cos(a)+f.v*r*math.sin(a)-n*h for a in np.radians(np.arange(0,360,20))]
        lim=lambda Q,x:[np.array((min(k[0],x),k[1],k[2])) for k in Q]                        # the foot stays inside the shelf's outer corner
        g=loft([o(.86,0),o(.95,.05),lim(o(1.12,.6),73.78),lim([np.array((k[0],k[1],zs+.0)) for k in o(1.32,0)],73.76),lim([np.array((k[0],k[1],zs+.2)) for k in o(1.4,0)],73.75)])
        P.add.append(paint(g,'bodydk'));P.late.append(tapped(p,n,size(i)/2+.02,2.3,0))
    # plate with the stud for the fender's nut: strap from the outer wall, over the fender's tab
    i='front_fender_nut.1';n=np.array(axis(i));p=np.array(at(i))-n*.06;xw=xo(74,-18);t=.24;K='body'
    f=F(p,n,(0,0,1));f.u*=1
    out=lambda x,z:p+np.array((x-p[0],0,z-p[2]))-n*((np.array((x-p[0],0,z-p[2]))@n)/(n@n))+np.array((0,0,0))
    def on(x,z):q=np.array((x,p[1],z));q[1]-=((q-p)@n)/n[1];return q
    C=m3.CrossSection;R=m3.JoinType.Round
    c=C([[(xw,-19.55),(xw+.62,-19.55),(80.0,-20.6),(80.0,-22.1),(81.6,-22.1),(81.6,-19.3),(80.6,-17.0),(xw,-17.0)]]) if 0 else C.batch_boolean([C.batch_hull([C.circle(.45,12).translate(q) for q in((80.22,-22.05),(81.3,-22.05),(81.3,-19.6),(80.5,-17.45),(80.22,-17.45))]),C.batch_hull([C.circle(.3,8).translate(q) for q in((xw+.3,-19.45),(81.0,-19.45),(80.5,-17.3),(xw+.3,-17.3))])],m3.OpType.Add)
    v=c.simplify(.01).to_polygons()[0];P.add.append(paint(loft([[on(*q) for q in v],[on(*q)-n*t for q in v]]),K))
    y1=p[1]+t;s=[(-19.75,y1-.02),(-19.75,74.6),(-20.1,73.7),(-20.1,70.6),(-19.7,70.2),(-17.2,70.2),(-16.8,70.6),(-16.8,73.7),(-17.0,74.6),(-17.0,y1-.02)]
    P.add.append(paint(flat([(b,a) for a,b in s],t+.02,0,xw-.02),K))
    for z in(-19.3,-17.6):P.spot(F((xw+t,71.3,z),(1,0,0),(0,0,1)),K,.26)
    P.spot(F((xw+t,72.9,-18.45),(1,0,0),(0,0,1)),K,.26)
    P.late_add+=[paint(rod(p-n*(t+.12),p-n*.1,.52,14),K),stud(p-n*.1,p+n*1.16,size(i)/2-.02,.21)]
def stud(a,b,r=.3,pitch=.2):
    L=float(np.linalg.norm(b-a));k=int(round(L/pitch));c=L/k;pr=[(0,0)]
    for i in range(k-1):pr+=[(r*.88,c*(i+.05)),(r,c*(i+.55))]
    return paint(rev(pr+[(r*.82,L-c),(r*.7,L),(0,L)],a,b-a,9),'zinc')
def kick_holes(P,s):
    """holes for grommets and clips in the wall towards the footwell: every bore, plug and clip joint on it"""
    for i,j in JOINTS.items():
        q=at(i);d=j.get('hole') or j['size']
        if j['a']!='front_pillar_'+SIDE[s] or abs(abs(q.x)-KICK_X)>.01 or abs(j['dir'][0])<.99 or not(j['type'] in('bore','plug') or j.get('hole')):continue
        f=F((KICK_X,q.y,q.z),(-1,0,0),(0,0,1));e=q.y+d/2+.62
        if e>YS-.05:                                       # the hole lies in the rear edge of the box: the inner sheet runs on behind it as a small tongue
            o=csg.disc_outline([(YS-1.2,q.z,1.25),(e-1.02,q.z,1.02)],24);P.add.append(paint(flat(o,T,0,KICK_X),'body'))
            P.add.append(bead([(KICK_X+T-.02,YS-.02,q.z-.85),(KICK_X+T-.02,YS-.02,q.z+.85)],.13,'body'))
        if d>1.2:P.hole(f,d,d,'body',0,.55,6 if d>2 else 4)
        else:P.late.append(paint(rev([(0,.3),(d/2+.06,.3),(d/2+.06,0),(d/2,-.06),(d/2,-1.6),(0,-1.6)],f.p,f.n,18),'bore'))
        print('hole',i,round(q.y,2),round(q.z,2),'d',d)
def solid_(s):
    P=Press();P.late_add=[];B,K='body','bodydk';up=(0,0,1)
    zz=[ZT,-4,-5,-6,-7,-8.6,-10.5,-14,-20,-30,-36,-37.5,-39.5,-41,-42.3,-43.5,-44.5,-45.2,-45.9,-46.6,-47.1,ZS,ZS-.18]
    g=paint(union([loft([pillar(z) for z in zz]),sill()]),B)
    # ---- reinforcement plate for the hinges, laid round the outer wall
    def over(z,o):
        q=np.array(pillar(z));c=np.array((75.,64.));d=q[:,:2]-c;k=(q[:,1]<PILLAR_Y-.01)&(q[:,0]>76);q[k,0]+=o*np.clip((PILLAR_Y-.35-q[k,1])/.4,0,1);return [tuple(a) for a in q]
    zr=(-39.2,-6.6);r1=loft([over(z,.13) for z in(zr[0]-1,-39.5,-37.5,-36,-30,-20,-14,-10.5,-8.6,-7,zr[1]+1)])^flat(rounded(63.4,75.4,*zr,1.4,5),8,0,75.)
    P.add.append(paint(r1,B));xw=lambda y,z:F((xo(y,z)+.11,y,z),(1,0,0),up)
    for z in np.arange(-35.8,-8,8.4):P.spot(xw(64.3,z),B)
    for y in(67.6,71.):
        for z in(zr[0]+.8,zr[1]-.9):P.spot(F((xo(y,z)+(.1 if z>-20 else .02),y,z),(1,0,(xo(y,z-.2)-xo(y,z+.2))/.4),up),B)
    P.panel(F((xo(58.6,-22),58.6,-22),(1,-(xo(60,-22)-xo(57,-22))/3,0),up),4.2,22,1.6,.3,B,.5,4)
    # ---- hinge face: joints, hollow between them
    y=PILLAR_Y;rear=lambda x,z:F((x,y,z),(0,1,0),up)
    j=np.array(at('shell_grommet_pillar'));w,l=size('shell_grommet_pillar');P.late.append(paint(rear(j[0],j[2]).solid(w,l,w/2,[(.1,.3),(.1,0),(.03,-.08),(.03,-WALL-.3)],5),B))
    for k in('upper','lower'):
        for b in screws(k):P.late.append(tapped(b,(0,1,0),size('shell_pillar_bolts_'+k)/2+.02,1.7,0))
    for b in checks():P.late.append(tapped(b,(0,1,0),size('shell_pillar_check_bolts')/2+.02,1.7,0))
    hu,hl=at('shell_pillar_hinge_upper'),at('shell_pillar_hinge_lower');h2=size('shell_pillar_hinge_upper')[1]/2
    za,zb=hu.z-h2-.9,hl.z+h2+.9;xm=74.45
    P.panel(rear(xm,(za+zb)/2),2.9,za-zb,1.1,.34,B,.5,4)
    P.hole(rear(xm,za-4.0),1.7,1.7,B,.34,.4,3);P.hole(rear(xm,zb+4.2),1.5,3.0,B,.34,.5,3);P.hole(rear(xm,za-7.6),.7,.7,B,.34,0,2)
    P.panel(rear(75.0,-40.2),3.6,4.2,1.1,.34,B,.5,4);P.hole(rear(75.0,-40.2),1.9,1.9,B,.34,.4,3)
    for z in(-14.6,-26.6,-29.0):P.spot(rear(77.6,z),B)
    for z in(-38.8,-41.4):P.spot(rear(78.0,z),B)
    # ---- face for the weatherstrip: joint of the two sheets, spot welds on the footwell side
    zz_=[ZT+.5,-10,-20,-30,-40,-43,-44.5,-45.7,-46.4];P.cut.append(paint(loft([[(70.45+a,min(YS+rise(z,Y_END-YS),Y_END)+b,z) for a,b in((-.1,.05),(.1,.05),(0,-.13))] for z in zz_]),B))
    inn=lambda y,z:F((KICK_X,y,z),(-1,0,0),up)
    for z in np.arange(-43.4,-14,5.2):P.spot(inn(76.7,z),B)      # none at the foot of the dashboard's crossbar
    for q in'12':j='dash.crossbar_thread_'+SIDE[s][0]+'.'+q;P.late.append(tapped(np.array((KICK_X,at(j).y,at(j).z)),(-1,0,0),size(j)/2+.02,1.7,0))
    # ---- footwell side
    zd=at('wire.door_plug_hole.'+SIDE[s]).z+2.35;zu=-7.3;h=zu-zd;P.panel(inn(64.3,(zu+zd)/2),12.6,h,2.0,.36,B,.5,4);P.hole(F((KICK_X,63.9,(zu+zd)/2),(-1,0,0),(0,1,0)),3.8,6.6,B,.36,.6,5)     # the field ends above the hole for the door's plug
    P.hole(inn(68.8,(zu+zd)/2),.8,.8,B,.36,0,3);kick_holes(P,s)
    P.panel(inn(65.0,-33.2),14.0,15.4,2.2,.36,B,.5,4);P.hole(inn(61.6,-30.6),3.6,3.6,B,.36,.6,4);P.hole(inn(68.4,-34.8),3.4,5.6,B,.36,.6,4);P.hole(inn(61.6,-37.6),1.2,1.2,B,.36,0,3)
    P.panel(inn(65.,-23.65),9.5,1.3,.6,.3,B,.4,2)
    for z in np.arange(-44.0,-5,5.6):P.spot(inn(55.2,z),B)
    # ---- wheel side: field with access holes, welded flange along the outer edge
    fr=lambda x,z:F((x,PILLAR_FRONT,z),(0,-1,0),up)
    P.panel(fr(74.4,-17.0),6.6,17.5,1.8,.36,K,.5,4);P.hole(fr(74.4,-14.6),4.0,6.6,K,.36,.6,4);P.hole(fr(74.4,-22.6),1.6,1.6,K,.36,0,3)
    P.panel(fr(74.4,-35.4),6.6,14.4,1.8,.36,K,.5,4);P.hole(fr(74.4,-33.4),3.4,3.4,K,.36,.6,4);P.hole(fr(74.4,-39.4),1.4,2.8,K,.36,0,3)
    H=[(-5.6,.7),(-6.2,1.05),(-8.6,1.2),(-20,1.2),(-30,1.2),(-38,1.2),(-41,1.2),(-43.6,1.2),(-45.2,1.0),(-45.7,.6)]
    P.add.append(paint(loft([[(xo(PILLAR_FRONT,z)-a,PILLAR_FRONT-b*h+.1*(b==0),z) for a,b in((.5,0),(.5,.93),(.43,1),(.12,1),(.05,.93),(.05,0))] for z,h in H]),K))
    for z in np.arange(-43.4,-7,5.2):P.spot(F((xo(PILLAR_FRONT,z)-.5,PILLAR_FRONT-.68,z),(-1,0,0),up),K,.27)
    for x in(70.9,73.2):P.spot(F((x,FY,-53.6),(0,-1,0),up),K)
    # ---- sill: top in the footwell, land for the floor's edge, front end, underside
    top=lambda x,y:F((x,y,ZS),(0,0,1),(0,1,0));xs=SILL()[0][0]
    P.panel(top(66.0,67.0),3.0,11.6,1.3,.32,B,.5,4);P.hole(top(66.0,64.4),1.5,3.2,B,.32,0,4);P.hole(top(66.0,70.0),1.5,1.5,B,.32,.4,3)
    ln=F((xs,(FY+FLOOR_END)/2+.4,-52.35),(-1,0,0),(0,1,0));P.add.append(paint(ln.solid(3.9,FLOOR_END-FY-2.6,.7,[(.25,-.05),(.18,.07),(0,xs-FLOOR_X)],3),B))
    for yy in np.arange(58.4,78,5.2):P.spot(F((xs,yy,-49.0),(-1,0,0),(0,1,0)),B)
    P.panel(F((66.2,FY,-53.2),(0,-1,0),(1,0,0)),5.2,5.6,1.3,.34,K,.5,4);P.hole(F((66.2,FY,-53.2),(0,-1,0),(1,0,0)),2.6,2.6,K,.34,.5,4)
    b=at('side_step_clips.low1');bz=b.z;bot=lambda x,y:F((x,y,bz),(0,0,-1),(0,1,0))
    P.panel(bot(66.4,64.8),3.2,15.6,1.4,.36,K,.5,4)
    for yy in(59.8,64.8,69.8):P.hole(bot(66.4,yy),1.0 if yy!=64.8 else 2.2,2.4 if yy!=64.8 else 2.2,K,.36,0 if yy!=64.8 else .4,3)
    P.late.append(paint(rod(b+V((0,0,-.3)),b+V((0,0,.6)),size('side_step_clips.low1')/2+.02,16),K))
    c=(CLIP[0],CLIP[1],SILL()[5][1]);P.late.append(paint(M.cylinder(1.6,.4,-1,14).translate((c[0],c[1],c[2]-.4)),K))      # the next clip points up into the shelf
    # tab at the front end for the first fastener of the side step
    q=at('side_step_fasteners.front');x0,x1=pocket(FY);P.add.append(paint(flat([(b_,a_) for a_,b_ in rounded(x0-.3,x1,q.z-.72,q.z+.8,.4,3)][::1],T,1,FY),K))
    P.late.append(paint(rod(q+V((0,-.3,0)),q+V((0,1.6,0)),size('side_step_fasteners.front')/2+.02,16),K))
    # pinch flange of two sheets
    xp=lambda y:PINCH[0]-(web(SILL_Y)-web(y));zf=PINCH[1];e=lambda y:zf+.95*max(0,(59.2-y)/1.2)**2
    ring=lambda y,d=0:[(xp(y)-a,y,z) for a,z in((.04,bz+.3),(0,bz+.2),(0,e(y)+.1+d),(.08,e(y)+d),(.17,e(y)+d),(.2,e(y)+.07+d),(.23,e(y)+d),(.32,e(y)+d),(.4,e(y)+.1+d),(.4,bz+.2),(.36,bz+.3))]
    P.add.append(paint(loft([ring(y) for y in(58,58.25,58.6,59.2,62,65,68,71,74,77,Y_END,82,SILL_Y)]),K))
    for yy in np.arange(60.2,83.5,3.9):P.spot(F((xp(yy)-.38,yy,zf+1.0),(-1,0,0),(0,1,0)),K,.28)
    for yy in(64.9,74.2):P.late.append(paint(flat([(zf-.3,yy-1.0),(zf-.3,yy+1.0),(zf+.32,yy+.5),(zf+.32,yy-.5)],1.4,0,69.2) if 0 else M.hull_points(np.array([(x,yy+a,z) for x in(69.0,71.2) for a,z in((-.9,zf-.3),(.9,zf-.3),(.5,zf+.3),(-.5,zf+.3))])),K))
    fender_pads(P)
    # ---- sealer along the seams with the sill
    Y=np.arange(FY-.6,77.2,2.9);P.add.append(bead([(KICK_X-.03,yy,ZS+.03) for yy in Y],.17,B))
    x0,x1=KICK_X+WALL,xo(PILLAR_FRONT,-10)-WALL-.1;room=[M.cube((x1-x0,PILLAR_Y-PILLAR_FRONT-2*WALL,20)).translate((x0,PILLAR_FRONT+WALL,-28.5))]
    P.hollow+=[(M.cube((2.6,5,4)).translate((64.7,61.9,ZS-WALL-4)),None)]
    room.append(tube([low(y,T) for y in(74.,77,Y_END-1,81.5,SILL_Y+.5)]))
    H=union(room+[a for a,_ in P.hollow])
    if '-v' in sys.argv:print([(n,len(l),sum(q.num_tri() for q in l)) for n,l in(('add',P.add),('cut',P.cut),('late',P.late),('late_add',P.late_add))],'box',g.num_tri(),'rooms',H.num_tri())
    g=union([g]+P.add);g=cut(g,[paint(H,K)]+P.cut);g=cut(g,P.late);g=union([g]+P.late_add);return g
def screws(k):
    """both bolts of a hinge: the joint names the upper one, the hinge's middle gives the other"""
    b=np.array(at('shell_pillar_bolts_'+k));c=np.array(at('shell_pillar_hinge_'+k));return [b,np.array((b[0],b[1],2*c[2]-b[2]))]
def checks():
    b=np.array(at('shell_pillar_check_bolts'));c=np.array(at('shell_pillar_check'));return [b,np.array((b[0],b[1],2*c[2]-b[2]))]
def colours(o):
    """dark where wheel and road are"""
    N=[m.name for m in o.data.materials];k=N.index('bodydk')
    for f in o.data.polygons:
        c=f.center;n=f.normal
        if N[f.material_index]=='body' and (n.y<-.5 and c.y<FY+.5 or c.z<-55.2 and n.z<.3 or c.z<-55.4) and not (c.x<62.9 and n.x<-.9):f.material_index=k
    return o
if __name__=='__main__':
    print('SEAM y',SILL_Y,[(round(x,2),round(z,2)) for x,z in low(SILL_Y)],'pinch',round(PINCH[0]-.4,2),PINCH)
    O=[]
    for s in(1,-1):
        g=solid_(s);print(SIDE[s],'pieces',sorted((round(c.volume(),3) for c in g.decompose()),reverse=True)[:6],'tris',g.num_tri());T_=[]
        for c in g.decompose():
            if c.volume()<1:print('loose',[round(v,1) for v in c.bounding_box()])
        for t in(.0015,.002,.0025,.003,.0035,.004,.0045,.006,.007,.008,.0095,.011):                # the leanest of a few meshes
            a=tidy(colours(make('front_pillar_left',g.simplify(t),'body',32)));c=a.copy();c.data=a.data.copy();finalize(c);c.data.calc_loop_triangles();T_.append((len(c.data.loop_triangles),t,a))
        T_.sort(key=lambda q:q[0]);print([q[:2] for q in T_]);a=T_[0][2]
        for q in T_[1:]:q[2].name='x';q[2].data.name='x'
        a.name=a.data.name='front_pillar_'+SIDE[s];O.append(a)
        if s<0:a.data.transform(Matrix.Diagonal((-1,1,1,1)));a.data.flip_normals()
    for o in O:
        bpy.context.view_layer.objects.active=o;m=o.modifiers.new('n','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=60;bpy.ops.object.modifier_apply(modifier='n')
    save('front_pillars',O)
