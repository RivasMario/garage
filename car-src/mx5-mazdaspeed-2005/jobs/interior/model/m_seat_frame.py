"""Driver's seat ironwork: slide adjusters, pan, recliner, hinge, covers. Everything is placed from anchors.json ."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cab import *
import csg as G, manifold3d as m, json, math, numpy as np
np.random.seed(1)
NAME='seat_frame';M=m.Manifold;CS=m.CrossSection;RJ=m.JoinType.Round
# ---- the seat is drawn over a base height of -50 and set on place.json seat_z at the very end (done()); at() below gives joints in that drawing frame
Z0=-50.;DZ=P['seat_z']-Z0;_at=at
def at(j,along=0):return _at(j,along)-V((0,0,DZ))
LOW=-40.4-DZ;LOWX=25.4      # over the shoulder of the tunnel (|x| < 25.4) nothing may hang lower than this
# ---- materials
mat('railzinc',(150,150,146),.38,.9,'cast',.12,uvs=.5);mat('yzinc',(168,146,92),.4,.85,'cast',.12,uvs=.6);mat('springst',(120,120,118),.35,.9);mat('hingeplas',(44,44,46),.6);mat('nylon',(196,192,180),.55)
MM={**MATS}
P_=G.paint;U_=G.union
# ---- small solid helpers in car axes
def cx(pts):return G.cs(pts)
def ex(c,x0,x1):  # outline (y,z)
    c=c if isinstance(c,CS) else cx(c);return c.extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
def ey(c,y0,y1):  # outline (x,z)
    c=c if isinstance(c,CS) else cx(c);return c.extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
def ez(c,z0,z1):
    c=c if isinstance(c,CS) else cx(c);return c.extrude(z1-z0).translate((0,0,z0))
def ci(a,b,r,n=32):return CS.circle(r,n).translate((a,b))
def hu(*c,n=48):return CS.batch_hull([ci(*q,n) for q in c])
def un(*c):
    o=c[0]
    for q in c[1:]:o=o+q
    return o
def soft(c,r):return c.offset(r,RJ,2,64).offset(-2*r,RJ,2,64).offset(r,RJ,2,64)
def fil(ps,r,n=4):
    """polyline with rounded corners"""
    ps=[np.array(p,float) for p in ps];o=[ps[0]]
    for a,b,c,i in zip(ps,ps[1:],ps[2:],range(1,99)):
        q=r[i-1] if isinstance(r,(list,tuple)) else r;u=(a-b);v=(c-b);lu,lv=np.linalg.norm(u),np.linalg.norm(v);u/=lu;v/=lv
        an=math.acos(np.clip(u@v,-1,1));t=min(q/math.tan(an/2),lu*.49,lv*.49);q=t*math.tan(an/2);A_=b+u*t;B_=b+v*t;ce=b+(u+v)/np.linalg.norm(u+v)*q/math.sin(an/2)
        for k in range(n+1):
            w=A_*(1-k/n)+B_*(k/n)-ce;o.append(ce+w/np.linalg.norm(w)*q)
    return o+[ps[-1]]
def ribbon(ps,t,r=.2,n=4):
    """bent sheet seen from its edge"""
    p=np.array(fil(ps,r,n));d=np.gradient(p,axis=0)
    N=len(p);seg=np.diff(p,axis=0);seg/=np.linalg.norm(seg,axis=1)[:,None];no=np.c_[-seg[:,1],seg[:,0]];v=np.zeros_like(p);v[0]=no[0];v[-1]=no[-1]
    for i in range(1,N-1):b=no[i-1]+no[i];b/=np.linalg.norm(b);v[i]=b/max(.3,b@no[i])
    return np.vstack([p+v*t/2,(p-v*t/2)[::-1]]).tolist()
def outline(c,step=None,gap=.03):
    """loop of a CrossSection (counterclockwise) and the inward miter at every point"""
    c=c if isinstance(c,CS) else cx(c)
    if gap>.05:return even(c,18 if gap<.2 else 13)
    c=c.simplify(.01);p=np.array(max(c.to_polygons(),key=len))
    keep=[0]
    for i in range(1,len(p)):
        if np.linalg.norm(p[i]-p[keep[-1]])>gap:keep.append(i)
    if len(keep)>3 and np.linalg.norm(p[keep[-1]]-p[0])<gap:keep.pop()
    p=p[keep];a=p-np.roll(p,1,0);b=np.roll(p,-1,0)-p;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
    na,nb=np.c_[-a[:,1],a[:,0]],np.c_[-b[:,1],b[:,0]];n=na+nb;n/=np.linalg.norm(n,axis=1)[:,None];n/=np.maximum(.4,(n*na).sum(1))[:,None]
    q=np.roll(p,-1,0);return (p,n) if (p[:,0]*q[:,1]-q[:,0]*p[:,1]).sum()>0 else (_ for _ in ()).throw(Exception('clockwise'))
def dome(c,st,step=.5,gap=.03):
    """solid from an outline (y,z): st = [(inset,x)...]; flat cap at both ends"""
    o,n=outline(c,gap=gap);K=len(o);vs=[];f=[]
    for i,x in st:p=o+n*i;vs+=[(x,a,b) for a,b in p]
    for s in range(len(st)-1):
        for j in range(K):a,b=s*K+j,s*K+(j+1)%K;f+=[(a,b,b+K),(a,b+K,a+K)]
    for s,fl in((0,1),(len(st)-1,0)):
        t=m.triangulate([(o+n*st[s][0]).tolist()])
        f+=[(q[2]+s*K,q[1]+s*K,q[0]+s*K) if fl else tuple(int(z)+s*K for z in q) for q in np.array(t)]
    g=M(m.Mesh64(np.array(vs,float),np.array(f,'uint64')));assert not g.is_empty(),g.status()
    if g.volume()<0:raise Exception('inside out')
    return g
def edge(r,x,h,k=5,i0=0):return [(i0+r*(1-math.cos(a)),x-h+h*math.sin(a)) for a in np.linspace(0,math.pi/2,k)]
def even(c,da=13):
    """loop with straight runs kept long and every bend divided evenly (steps of about da degrees); exact tangents, so the light runs smoothly"""
    p=np.array(max(c.simplify(.0004).to_polygons(),key=len));e=np.roll(p,-1,0)-p;l=np.linalg.norm(e,axis=1);k=l>.004;p=p[k];e=np.roll(p,-1,0)-p;l=np.linalg.norm(e,axis=1);n=len(p)
    st=l>.75;s0=int(np.argmax(st)) if st.any() else 0;th=np.arctan2(e[:,1],e[:,0]);P=[];T=[]
    idx=[(s0+i)%n for i in range(n)];runs=[];cur=[]
    for i in idx:
        if st[i]:
            if cur:runs.append(cur);cur=[]
            runs.append(None)
        else:cur.append(i)
    if cur:runs.append(cur)
    for q in runs:
        if q is None:continue
        pts=[p[q[0]]]+[p[(i+1)%n] for i in q];pts=np.array(pts);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        d=np.diff(np.r_[[th[(q[0]-1)%n]],th[q],[th[(q[-1]+1)%n]]]);d=(d+np.pi)%(2*np.pi)-np.pi;turn=abs(np.degrees(d)).sum();closed_=not st.any()
        m_=max(2,math.ceil(turn/da));
        if closed_:m_=max(12,math.ceil(360/da)) 
        # parameter: turning angle, evenly shared (plus a little length so flat stretches are kept)
        a=np.r_[0,np.cumsum(abs(d[1:]))][:len(L)];a=np.minimum.accumulate(a[::-1])[::-1] if 0 else a;w=a/max(a[-1],1e-9)*.7+L/L[-1]*.3
        u=np.linspace(0,1,m_+1)
        if closed_:u=u[:-1]
        x=np.interp(u,w,pts[:,0]);y=np.interp(u,w,pts[:,1])
        # tangent angle along the run
        mid=(L[1:]+L[:-1])/2;ang=np.unwrap(th[q]);A0=ang[0]-d[0]*(1 if not closed_ else .5);A1=ang[-1]+d[-1]*(1 if not closed_ else .5);LL=np.interp(u,w,L)
        t=np.interp(LL,np.r_[0,mid,L[-1]],np.r_[A0,ang,A1]);P+=list(zip(x,y));T+=list(t)
    P=np.array(P);T=np.array(T);return P,np.c_[-np.sin(T),np.cos(T)]
def scurve(w,h,k=4,a0=0,d0=0):return [(a0+w*q,d0+h*q*q*(3-2*q)) for q in np.linspace(0,1,k+1)]
class Sheet:
    """pressed sheet: flat fields joined by drawn walls. Top and underside have the same net, the underside sits a true thickness t below."""
    def __init__(s,t):s.t=t;s.v=[];s.b=[];s.f=[];s.side=[]
    def loop(s,o,n,prof,i):
        a=np.array(prof,float);N=np.zeros(2);
        for k in(i-1,i):
            if 0<=k<len(a)-1:
                d=a[k+1]-a[k];l=np.hypot(*d)
                if l>1e-9:N+=np.array([-d[1],d[0]])/l*(1 if 1 else 0)
        N/=np.hypot(*N);return N
    def rings(s,c,prof,flat0=True,flat1=True,sg=1,da=None):
        """prof [(inset, depth below the top)]; returns first and last loop of vertex numbers"""
        o,n=even(c,da) if da else outline(c,gap=.16);K=len(o);u=n/np.linalg.norm(n,axis=1)[:,None];L=[]
        for i,(e,d) in enumerate(prof):
            # normal in the plane (inset, up): flat ends stay vertical
            if (i==0 and flat0) or (i==len(prof)-1 and flat1):N=np.array([0,1.])
            else:N=s.loop(o,n,[(a,-b) for a,b in prof],i)*sg
            p=o+n*e;b=len(s.v);s.v+=[(x,y,-d) for x,y in p];q=p-u*N[0]*s.t;z=-d-N[1]*s.t
            if i==0 and flat0 or i==len(prof)-1 and flat1:q=p
            s.b+=[(x,y,z) for x,y in q];L.append(list(range(b,b+K)))
        for A_,B_ in zip(L,L[1:]):
            for j in range(K):k=(j+1)%K;s.f+=[(A_[j],A_[k],B_[k]),(A_[j],B_[k],B_[j])]
        return L[0],L[-1]
    def field(s,outer,holes):
        ps=[[s.v[i][:2] for i in outer]]+[[s.v[i][:2] for i in h[::-1]] for h in holes];ix=outer+[i for h in holes for i in h[::-1]]
        s.f+=[tuple(ix[int(k)] for k in t) for t in np.array(m.triangulate(ps))]
    def rimside(s,l,rev):
        for j in range(len(l)):k=(j+1)%len(l);s.side+=[(l[j],l[k])[::-1] if rev else (l[j],l[k])]
    def solid(s,z0):
        n=len(s.v);v=np.array(s.v+s.b,float);v[:,2]+=z0;f=[*s.f]+[(c+n,b+n,a+n) for a,b,c in s.f]
        for a,b in s.side:f+=[(a,a+n,b+n),(a,b+n,b)]
        me=m.Mesh64(v,np.array(f,'uint64'));g=M(me);assert not g.is_empty(),g.status();assert g.volume()>0,'inside out';return g
def press(sh,c,prof,kids=(),hole=False):
    """one pressed feature with others inside; returns its outer loop"""
    d=prof[-1][1];a,b=sh.rings(c,prof,True,not hole)
    if hole:sh.rimside(b,True)
    else:sh.field(b,[press(sh,k[0],[(e,d+q) for e,q in k[1]],*k[2:]) for k in kids])
    return a
def bev(c,h0,h1,b,ax='x'):
    """plate from outline with small bevels on both faces"""
    f={'x':ex,'z':ez,'y':ey}[ax];i=c.offset(-b,RJ,2,24);return U_([f(c,h0+b,h1-b),f(i,h0,h1)]) if False else U_([f(c,h0+b,h1-b),*[f(c.offset(-b*(1-q),RJ,2,24),h0+b*(1-q) if 0 else h0+b*(1-q)-0,h1-b*(1-q)) for q in(0,.5)]])
def zig(a,b,r,pitch,mt,n):
    """light thread: one ridge per turn"""
    a=np.array(a,float);b=np.array(b,float);L=float(np.linalg.norm(b-a));k=max(1,round(L/pitch));pr=[(0,0)]
    for i in range(k):pr+=[(r*.84,L*i/k),(r,L*(i+.5)/k)]
    return P_(G.rev(pr+[(r*.84,L),(0,L)],a,b-a,n),mt)
def hexbolt(p,d,shank,L,af,mt,flr=1.5,under=0,tip=.12,hh=.62):
    """flange bolt: head seated on p looking along d, threaded shank L the other way"""
    p=np.array(p,float);d=np.array(d,float);r=af/2/math.cos(math.pi/6);q=lambda h:p+d*h;h=af*hh
    pr=[(0,0),(af*flr/2-.05,0),(af*flr/2,.04),(af*flr/2,.1),(r*1.04,.24),(0,.24)]
    hd=U_([G.rev(pr,p,d,20),G.rod(q(.1),q(h),r,6)]);hd=hd^G.rev([(0,-.1),(af*flr/2+.1,-.1),(af*flr/2+.1,.3),(r+.02,h-.16),(af/2*.97,h),(0,h)],p,d,20)
    hd=hd-G.rev([(0,h-.12),(af*.24,h-.12),(af*.33,h+.01),(0,h+.01)],p,d,12)
    return P_(U_([hd,zig(q(.05),q(-.3),shank*.97,.4,mt,8),zig(q(-.3),q(-L+tip),shank,.3,mt,8),G.rod(q(-L+tip+.02),q(-L),shank*.86,8,shank*.6)]),mt)
def screw(p,d,shank,L,rh,mt):
    """washer head tapping screw, cross recess"""
    p=np.array(p,float);d=np.array(d,float);q=lambda h:p+d*h
    hd=G.rev([(0,0),(rh*1.35,0),(rh*1.35,.06),(rh*1.02,.1),(rh*.98,.18),(rh*.8,.29),(rh*.45,.35),(0,.36)],p,d,20)
    w=rh*.17;hd=hd-U_([G.place(M.cube((rh*1.15,w,.5),True),q(.36),d,(0,1,1)),G.place(M.cube((w,rh*1.15,.5),True),q(.36),d,(0,1,1)),G.rod(q(.1),q(.4),w*.7,12,w*1.5)])
    return P_(U_([hd,zig(q(.02),q(-L+.25),shank,.2,mt,8),G.rod(q(-L+.27),q(-L),shank*.8,8,.03)]),mt)
def flood(T,wall,pp,inside):
    """keep the triangles inside the border: groups that no border edge divides stand or fall with their largest triangle"""
    ed={}
    for i,t in enumerate(T):
        for a,b in((0,1),(1,2),(2,0)):
            q=tuple(sorted((t[a],t[b])))
            if q not in wall:ed.setdefault(q,[]).append(i)
    nb={}
    for l in ed.values():
        if len(l)==2:nb.setdefault(l[0],[]).append(l[1]);nb.setdefault(l[1],[]).append(l[0])
    ar=[abs(np.linalg.det(np.array([pp[t[1]]-pp[t[0]],pp[t[2]]-pp[t[0]]]))) for t in T];seen=set();o=[]
    for i in range(len(T)):
        if i in seen:continue
        st=[i];seen.add(i);g=[]
        while st:
            q=st.pop();g.append(q)
            for w in nb.get(q,()):
                if w not in seen:seen.add(w);st.append(w)
        k=max(g,key=lambda k:ar[k])
        if ar[k]>1e-6 and inside(pp[list(T[k])].mean(0)):o+=[T[k] for k in g]
    return o
def fields(me,L=2.97):
    """new net for every flat field: borders in steps under 3 cm, evenly spread points inside, no splinters"""
    from mathutils.geometry import delaunay_2d_cdt as cdt
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();v=[x.co.copy() for x in bm.verts];nv=len(v)
    reg=[-1]*len(bm.faces);R=[]
    for f in sorted(bm.faces,key=lambda f:-f.calc_area()):
        if reg[f.index]>=0:continue
        n=f.normal.copy();c=f.verts[0].co;st=[f];reg[f.index]=len(R);g=[]
        while st:
            q=st.pop();g.append(q)
            for e in q.edges:
                for w in e.link_faces:
                    if reg[w.index]<0 and w.material_index==f.material_index and (w.calc_area()<1e-5 or w.normal.dot(n)>.99995) and all(abs((x.co-c).dot(n))<.0015 for x in w.verts):reg[w.index]=len(R);st.append(w)
        R.append((n,g))
    ch={}
    for e in bm.edges:
        a,b=sorted(x.index for x in e.verts)
        if len(e.link_faces)==2 and reg[e.link_faces[0].index]==reg[e.link_faces[1].index]:continue
        k=max(1,math.ceil(e.calc_length()/L));l=[a]
        for i in range(1,k):v.append(v[a].lerp(v[b],i/k));l.append(len(v)-1)
        ch[a,b]=l+[b]
    F=[];Mi=[];bad=0
    for n,g in R:
        ed=[]
        for f in g:
            for e in f.edges:
                q=tuple(sorted(x.index for x in e.verts))
                if q in ch:l=ch[q];ed+=list(zip(l,l[1:]))
        ix=sorted({i for e in ed for i in e});mp={a:k for k,a in enumerate(ix)};x,y,_=frame(n);o=v[ix[0]]
        p=[V(((v[i]-o).dot(x),(v[i]-o).dot(y))) for i in ix];P2=np.array(p);E2=np.array([(mp[a],mp[b]) for a,b in ed]);A_,B_=P2[E2[:,0]],P2[E2[:,1]];ar=sum(f.calc_area() for f in g);add=[]
        def inside(q):
            c=(A_[:,1]>q[1])!=(B_[:,1]>q[1]);a,b=A_[c],B_[c];return (q[0]<(b[:,0]-a[:,0])*(q[1]-a[:,1])/(b[:,1]-a[:,1])+a[:,0]).sum()%2==1
        lo,hi=P2.min(0),P2.max(0)
        if ar>5:
            h=2.9
            for r in range(int((hi[1]-lo[1])/(h*.866))+1):
                for c in range(int((hi[0]-lo[0])/h)+2):
                    q=np.array([lo[0]+(c+.5*(r%2)-.2)*h,lo[1]+(r+.6)*h*.866]);d=B_-A_;t=np.clip(((q-A_)*d).sum(1)/(d*d).sum(1),0,1)
                    if inside(q) and np.linalg.norm(A_+d*t[:,None]-q,axis=1).min()>1.0:add.append(q)
        nb=len(v);ok=False
        if len(ix)==3 and not add:
            T=[tuple(range(3))];ok=True;pp=P2
        else:
            r=cdt(p+[V(q) for q in add],[tuple(int(k) for k in e) for e in E2],[],0,1e-7)
            if len(r[0])==len(p)+len(add) and all(len(k)==1 for k in r[3]):
                om=[k[0] for k in r[3]];pp=np.array(p+[V(q) for q in add]);T=[tuple(om[k] for k in t) for t in r[2]];T=flood(T,{tuple(sorted(int(k) for k in e)) for e in E2},pp,inside)
                ok=abs(sum(abs(np.linalg.det(np.array([pp[t[1]]-pp[t[0]],pp[t[2]]-pp[t[0]]]))) for t in T)/2-ar)<.002+ar*2e-3
        if ok:
            v+=[o+x*float(q[0])+y*float(q[1]) for q in add];idx=ix+list(range(nb,nb+len(add)))
            for t in T:
                a,b,c=[pp[k] for k in t];F.append(tuple(idx[k] for k in (t if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0 else t[::-1])));Mi.append(g[0].material_index)
        else:
            bad+=1
            for f in g:
                lp=[x.index for x in f.verts];pl=[]
                for a,b in zip(lp,lp[1:]+lp[:1]):l=ch.get((min(a,b),max(a,b)),[min(a,b),max(a,b)]);pl+=(l if l[0]==a else l[::-1])[:-1]
                F.append(tuple(pl));Mi.append(f.material_index)
    bm.free();me.clear_geometry();me.from_pydata([tuple(q) for q in v],[],F);me.polygons.foreach_set('material_index',Mi);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS')
    op=sum(len(e.link_faces)!=2 for e in bm.edges);bm.to_mesh(me);print('  fields',len(R),'kept as they were',bad,'open edges',op,'faces',len(bm.faces));bm.free()
def done(name,g,mt,joint,ang=40,simp=.011):
    """mesh, split, even normals, origin on the joint"""
    parts=g.decompose();print(name,'pieces',len(parts))
    print(name,'solid',g.num_tri(),'simplified',g.simplify(simp).num_tri(),g.simplify(.004).num_tri(),g.simplify(.01).num_tri())
    o=G.make(name,g.simplify(simp),mt,col,MATS,ang);me=o.data;fields(me)
    while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(ang));finalize(o)
    bpy.context.view_layer.objects.active=o;w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=60;app(o)
    p=V(joint) if not isinstance(joint,str) else at(joint);o.data.transform(Matrix.Translation(-p));o.location=p+V((0,0,DZ));return o
# =====================================================================================================  slide adjusters
def rail(jf,jr,ff,fr,s):
    """one adjuster. s = +1: the middle of the seat is toward +x. jf,jr floor joints; ff,fr pan joints"""
    X=at(jf).x;zf=at(jf).z;zt=at(ff).z;y0,y1=at(jf).y,at(jr).y;a,b=at(ff).y,at(fr).y;T=.2;g=[]
    zb=zf+1.3                                                        # middle of the lower rail's web
    up=[(1.72,zt-2.05),(1.72,zt-2.82),(1.12,zt-2.82),(1.12,zt-.1)];up=[(X+x,z) for x,z in up]+[(X-x,z) for x,z in up[::-1]]
    lo=[(1.42,zt-2.45),(1.42,zt-1.62),(2.12,zt-1.62),(2.12,zb)];lo=[(X+x,z) for x,z in lo]+[(X-x,z) for x,z in lo[::-1]]
    ya,yb=a-2.4,b+2.6
    U=ey(ribbon(up,T,.22,2),ya,yb);L=ey(ribbon(lo,T,.24,2),y0+2.2,y1-2.2)
    # the ends of the lower rail are cut back at a slope, walls of the upper rail rounded off
    for y,d in((y0+2.2,1),(y1-2.2,-1)):
        L-=ex([(y-d,zb+.25),(y+.15*d,zb+.25),(y+2.0*d,zt-1.2),(y-d,zt-1.2)],X-3,X+3)
    for y,d in((ya,1),(yb,-1)):
        U-=ex([(y-d,zt-1.2),(y,zt-1.2),(y+1.3*d,zt-2.0),(y+1.3*d,zt-3.2),(y-d,zt-3.2)],X-3,X+3)
        U-=U_([ez(CS.square((1,1)).translate((-.5,-.5)).rotate(45).translate((X+q*1.35,y)),zt-1,zt+1) for q in(1,-1)])
    # raised seats and holes for the pan bolts, oval stiffening beads, small tooling holes
    cu=[];ad=[]
    for y in(a,b):cu.append(G.Z(zt-1,zt+1,X,y,.45,16));ad.append(G.rev([(.4,-.3),(.86,-.3),(.86,0),(.4,0)],(X,y,zt),(0,0,1),16))
    for y in(a+5.5,b-5.5):cu.append(ez(hu((X,y-.8,.33),(X,y+.8,.33),n=16),zt-1,zt+1))
    for y in(a+3,(a+b)/2-3.5,b-3):cu.append(G.Z(zt-1,zt+1,X+.5,y,.17,8))
    U=G.cut(U_([U,*ad]),cu)
    bd=[G.rev([(0,-.02),(.52,-.02),(.42,.07),(0,.09)],(X,y,zt-.02),(0,0,1),20) for y in()]
    # row of locking slots in the wall that faces the middle, a few round holes in the other wall and in the web
    sl=[ex([(y-.36,zt-2.75),(y+.36,zt-2.75),(y+.36,zt-2.2),(y-.36,zt-2.2)],X+s*2.12-.4,X+s*2.12+.4) for y in np.arange(y0+6.5,y1-5.5,1.35)]
    sl+=[G.X(X-s*2.12-.4,X-s*2.12+.4,y,zt-2.6,.22,10) for y in np.arange(y0+7,y1-5,6.2)]+[ez(hu((X,y-.9,.42),(X,y+.9,.42),n=16),zb-1,zb+.4) for y in np.arange(y0+10,y1-7,11.0)]
    L=G.cut(L,sl)
    # feet: tongues bent down from the web to the raised pads of the floor
    ft=[]
    for y,d in((y0,1),(y1,-1)):
        pr=ribbon([(y-1.75*d,zf+.15),(y+1.55*d,zf+.15),(y+2.45*d,zb-.02),(y+6.2*d,zb-.02)],.3,.5,5)
        o=un(hu((X,y-.05*d,1.72)),CS.square((3.44,6.4)).translate((X-1.72,y if d>0 else y-6.4)))
        t=ex(pr,X-2,X+2)^ez(o,zf-1,zf+3)
        ga=[ex([(y+.9*d,zf+.02),(y+3.0*d,zf+1.2),(y+3.0*d,zb+.1),(y+2.2*d,zb+.55),(y+.6*d,zf+.55)],X+q*1.62-.1,X+q*1.62+.1) for q in(1,-1)]
        ft.append(G.cut(U_([t,*ga]),[G.Z(zf-1,zf+1,X,y,.6,18)]))
        ft+=[G.rev([(0,-.05),(.3,-.05),(.3,.06),(.18,.12),(0,.13)],(X+q*.95,y+k*d,zb+.12),(0,0,1),8) for q,k in((-1,3.6),(1,3.6),(0,5.2))]   # rivets / weld spots
    # rollers with a cage strip: they carry the upper rail
    zr=(zb+T/2+zt-2.82-T/2)/2;rr=(zt-2.82-T/2-zb-T/2)/2+.02;ro=[]
    for y in(a+9.6,b-9.6):
        ro+=[G.X(X-1.85,X+1.85,y+q,zr,rr,8) for q in(-.62,.62)]
    ca=[ey(CS.square((3.3,.1)).translate((X-1.65,zr-.05)),y-1.3,y+1.3) for y in(a+9.6,b-9.6)]
    # rail stops: small tabs pressed out of the web
    return P_(U_([L,*ft]),'railzinc'),P_(U,'railzinc'),P_(U_(ro),'steel'),X,ya,yb,zt,zb
def slide():
    g=[];ri=rail('seat.slide.floor.fi','seat.slide.floor.ri','seat.frame.slide.fi','seat.frame.slide.ri',1);ro=rail('seat.slide.floor.fo','seat.slide.floor.ro','seat.frame.slide.fo','seat.frame.slide.ro',-1)
    g+=ri[:3]+ro[:3];zt=ri[6];ym=(ri[4]+ri[5])/2-1.5;W=[]
    piv=[];YS=at('seat.slide.floor.fi').y
    for q,s in((ri,1),(ro,-1)):
        X=q[3];x=X+s*2.98
        # lock: bracket riveted to the top of the upper rail, folded down beside the lower rail, claws through the slots
        br=ey(ribbon([(X+s*.2,zt-.3+.0),(X+s*1.0,zt-.3)],.2,.1),ym-3,ym+3) if 0 else None
        pl=ey(ribbon([(X+s*1.0,zt-.4),(X+s*2.55,zt-.4),(X+s*2.55,zt-2.0)],.2,.25),ym-2.6,ym+4.4)
        pl-=U_([ex([(ym-3,zt-1.35),(ym-1.6,zt-2.3),(ym-3,zt-2.3)],X+s*2.55-1,X+s*2.55+1),ex([(ym+4.5,zt-1.35),(ym+3.2,zt-2.3),(ym+4.5,zt-2.3)],X+s*2.55-1,X+s*2.55+1),ez(hu((X+s*1.85,ym+2.3,.25),(X+s*1.85,ym+3.3,.25),n=16),zt-1,zt)])
        g.append(P_(pl,'yzinc'))
        # claw plate turning on a pin
        cl=ey(ribbon([(X+s*1.9,zt-2.47),(X+s*2.8,zt-2.47),(X+s*2.8,zt-.95),(X+s*3.35,zt-.75)],.2,.22),ym-1.5,ym+2.5)
        cl-=U_([ex([(y+.89,zt-2.9),(y+1.46,zt-2.9),(y+1.46,zt-2.2),(y+.89,zt-2.2)],X+s*2.12-.45,X+s*2.12+.42) for y in np.arange(YS+6.5,YS+40,1.35)-.5 if ym-2<y<ym+3])
        g.append(P_(cl,'yzinc'));g.append(P_(G.rod((X+s*2.4,ym-1.0,zt-1.3),(X+s*3.15,ym-1.0,zt-1.3),.24,18),'steel'));g.append(P_(G.rod((X+s*2.4,ym+2.0,zt-1.3),(X+s*3.15,ym+2.0,zt-1.3),.24,18),'steel'))
        piv.append((X+s*3.1,ym,zt-1.75))
        # pivot of the release bar: ear bent down from the upper rail
        ye=ri[4]+3.2
        ear=ey(ribbon([(X+s*1.0,zt-.4),(X+s*2.55,zt-.4),(X+s*2.55,zt-2.7)],.2,.25),ye-1,ye+1)^U_([ez(CS.square((9,9)).translate((X-4.5,ye-4.5)),zt-1.9,zt),ex(hu((ye,zt-1.9,.8)),X-4,X+4)])
        g.append(P_(ear,'yzinc'));g.append(P_(G.rev([(0,-.35),(.3,-.35),(.3,.38),(.42,.4),(.42,.52),(.3,.6),(0,.6)],(X+s*2.7,ye,zt-1.9),(s,0,0),20),'steel'))
        # flattened end of the bar on that pivot
    zb=zt-1.9;xl,xr=ri[3]+3.12,ro[3]-3.12;ye=ri[4]+3.2;xm=(xl+xr)/2;yf=at('seat.slide.floor.fi').y-3.6
    half=[(xl,ym+1.6,zt-1.75),(xl,ym-3,zt-1.8),(xl,ye,zb),(xl+.05,ye-3.5,zb-.35),(xl+.7,ye-5.9,zb-.7),(xl+1.9,ye-7.0,zb-.95),(xl+3.2,ye-7.5,zb-1.05),(xl+4.2,ye-8.5,zb-1.2),(xl+5.3,yf-.2,zb-1.3),(xm-3,yf-.5,zb-1.3)]
    bar=half+[(2*xm-x,y,z) for x,y,z in half[::-1]]
    g.append(P_(G.pipe(bar,.36,10,3),'seatsteel'))
    # ribbed plastic sleeve on the bent handle
    x0,x1=xl+6.0,2*xm-xl-6.0;pr=[(0,0),(.5,0),(.6,.1)]
    n=9
    for i in range(n):
        c=.5+(x1-x0-1)*(i+.5)/n;w=(x1-x0-1)/n;pr+=[(.62,c-w*.4),(.62,c+w*.25),(.54,c+w*.42)]
    pr+=[(.6,x1-x0-.1),(.5,x1-x0),(0,x1-x0)]
    g.append(P_(G.rev(pr,(x0,yf-.5,zb-1.3),(1,0,0),10),'trimblk'))
    # connecting rod between the two locks, hooked ends
    p,q=piv;yr=ym+3.3
    rod=[(p[0]-.55,yr,zt-1.75),(p[0]+.4,yr,zt-1.75),(p[0]+2.4,yr,zt-2.05),(xm-6,yr-.5,zt-2.25),(xm+6,yr-.5,zt-2.25),(q[0]-2.4,yr,zt-2.05),(q[0]-.4,yr,zt-1.75),(q[0]+.55,yr,zt-1.75)]
    g.append(P_(G.pipe(rod,.2,8,2),'yzinc'))
    for x,s in((p[0]+.35,1),(q[0]-.35,-1)):g.append(P_(G.rev([(0,-.25),(.36,-.25),(.4,-.15),(.4,.3),(.28,.42),(0,.42)],(x,yr,zt-1.75),(s,0,0),18),'nylon'))
    # outer rail: return spring beside the rail; inner rail: box with the counter spring (as drawn)
    def coil(a,b,r,w,turns):
        a=np.array(a);b=np.array(b);L=np.linalg.norm(b-a);d=(b-a)/L;R=G.basis(d);k=int(turns*8);ps=[]
        for i in range(k+1):t=i/k;an=2*math.pi*turns*t;ps.append(a+d*L*t+(R[:,0]*math.cos(an)+R[:,1]*math.sin(an))*r)
        e0=[a-d*.75,a-d*.35];e1=[b+d*.35,b+d*.75];return G.pipe(e0+ps+e1,w,4,raw=True)
    X=ro[3];xs=X-3.12;y2=ym+4.0;zs=zt-1.05
    g.append(P_(coil((xs,y2+.6,zs),(xs,y2+7.2,zs),.34,.1,13),'springst'))
    g.append(P_(G.rod((X-2.4,y2+.0,zs),(xs-.25,y2+.0,zs),.17,14),'steel'))
    hk=ey(ribbon([(X-1.0,zt-.4),(xs-.2,zt-.4),(xs-.2,zt-1.45)],.18,.25),y2+7.6,y2+8.5)-G.X(xs-1,xs+1,y2+8.05,zs,.13,12);g.append(P_(hk,'yzinc'));g.append(P_(G.X(xs-.4,xs+.08,y2+7.95,zs,.12,12),'springst'))
    X=ri[3];xs=X+3.25;yb=ym+4.6
    hx=ey(ribbon([(X+1.0,zt-.4),(X+2.55,zt-.4),(X+2.55,zt-1.9)],.2,.25),yb+1.2,yb+4.8);g.append(P_(hx,'yzinc'))
    bx=CS.square((.9,1.3)).translate((xs-.32,zt-1.9)).offset(.3,RJ,2,12);hb=U_([ey(bx,yb+.9,yb+5),ey(bx.offset(-.12,RJ,2,12),yb+.78,yb+5.12),ey(bx.offset(.07,RJ,2,12),yb+4.3,yb+4.65)])
    g.append(P_(hb,'trimblk'));g.append(P_(G.rev([(0,0),(.5,0),(.5,.5),(.4,.55),(.4,.75),(.5,.8),(.5,1.2),(.3,1.3),(0,1.3)],(xs+.1,yb-.4,zt-1.25),(0,1,0),14),'nylon'));g.append(P_(G.rod((xs+.1,ym+1.2,zt-1.25),(xs+.1,yb,zt-1.25),.16,12),'steel'))
    g.append(P_(G.X(xs-.75,xs+.2,ym+1.35,zt-1.25,.25,14),'steel'))
    return done('seat_slide',U_(g),'railzinc','seat.slide.floor.fi')
# =====================================================================================================  pan
EARX=(at('seat.hinge.inner').x-.25,at('seat.hinge.inner').x)      # the ear's face lies on the joint plane, the back's pad against it
def earline():
    h=at('seat.hinge.inner');b=at('belt.buckle')
    return soft(CS.batch_hull([ci(156.7,-40.2,1.3,48),ci(b.y,b.z,1.95,40),ci(h.y,h.z,2.35,40),ci(163.2,-40.2,1.3,48),CS.square((9.4,1)).translate((155.2,-41.2))]),.3)
DA=8      # degrees per step round the corners of the rim
def pan():
    TOP=at('seat.cushion.frame').z;t=.15;x0,x1,y0,y1=15.9,59.9,117.3,165.0
    o=CS.square((x1-x0-7,y1-y0-7)).translate((x0+3.5,y0+3.5)).offset(3.5,RJ,2,32)
    pj=[at('seat.frame.slide.'+k) for k in('fi','fo','ri','ro')];sh=Sheet(t);cap=lambda ps,r:soft(un(*[hu((*a,r),(*b,r),n=20) for a,b in ps]),.3)
    rect=lambda x,y,X_,Y_,r:CS.square((X_-x-2*r,Y_-y-2*r)).translate((x+r,y+r)).offset(r,RJ,2,16)
    def lipped(c):return (c.offset(.5,RJ,2,20),[(0,0),(.27,.07),(.5,.33)],(),True)
    plain=lambda x,y,r:(ci(x,y,r,10),[(0,0),(.001,.0)],(),True)
    H4=[(x,y) for x in(41.1,45.3) for y in(125.9,130.1)];H6=[(x,y) for x in(42.0,47.1) for y in(140.2,145.5,150.8)];SL=[(33.0,124.8,130.6),(53.55,124.8,130.6)]
    F=[]
    dish=soft(cx([(33.2,135.6),(53.8,135.6),(53.8,149.6),(50.2,153.2),(50.2,159.3),(33.2,159.3)]),2.2)
    F.append((dish,scurve(1.2,.95,3),[lipped(ci(*h,1.8,22)) for h in H6]+[(hu((36.9,139.6,.8),(36.9,152.0,1.35),n=40),scurve(.7,-.55,3)),plain(37,156.0,.45)]))
    F.append((rect(37.2,122.6,49.2,133.4,1.5),scurve(1.0,.55,3),[lipped(ci(*h,1.4,20)) for h in H4]))
    # inboard of x 25.4 the pan hangs over the shoulder of the tunnel: every pressing there stays shallow
    F.append((cap([((21.4,120.7),(55.0,120.7)),((35.2,120.7),(35.2,131.8)),((51.2,120.7),(51.2,131.8))],.95),scurve(.72,.4,3)))
    F.append((cap([((25.6,162),(54.2,162))],.85),scurve(.66,.4,3)))
    F.append((rect(18.6,136.6,31.4,151.4,1.5),scurve(.8,.2,3),[(rect(20.0,138,30,142.6,1.1),scurve(.7,.22,3),[plain(25,140.3,.4)]),(rect(20.0,145.4,30,150,1.1),scurve(.7,.22,3),[plain(25,147.7,.4)])]))
    for x in(19.3,22.6):F.append((hu((x,124.6,.72),(x,132.6,.72),n=20),scurve(.55,.36,3)))
    F.append((hu((56.7,133.2,.85),(56.7,149.2,.85),n=20),scurve(.62,.42,3),[plain(56.7,141,.25)]))
    # drawn seats for the rails: round over the inner rail; the outer rail runs close to the rim, there they are narrow and long
    SEAT={}
    for p in pj:
        c=ci(p.x,p.y,2.55,24) if p.x<40 else hu((p.x,p.y-1.1,1.98),(p.x,p.y+1.1,1.98),n=28);SEAT[p.x,p.y]=c
        F.append((c,scurve(1.15 if p.x<40 else .92,TOP-t-p.z,4),[plain(p.x,p.y,.42)]))
    for x,a,b in SL:F.append(lipped(hu((x,a,.55),(x,b,.55),n=20)))
    F+=[plain(*q) for q in((17.6,134.6,.3),(17.4,143,.3),(49.6,134.5,.22),(24.2,134.8,.25),(57.3,131.2,.2),(33,119.0,.2),(45.8,119,.2),(18.2,152.6,.22))]
    # rolled rim: flat border, bend, wall, rolled lower edge
    prof=[(a,TOP-b) for a,b in fil([(.75,TOP),(0,TOP),(0,TOP-.9)],.5,3)[:-1]+fil([(0,TOP-.9),(0,TOP-1.8),(.42,TOP-1.8),(.42,TOP-1.45)],.2,2)[1:]]
    ou,_l=sh.rings(o,prof,True,False,-1,DA);sh.f=[(a,c,b) for a,b,c in sh.f];sh.rimside(_l,False)
    sh.field(ou,[press(sh,*f) for f in F]);rim=sh.solid(TOP)
    # the rim is low over the tunnel and runs down to its full height beside the inner rail; a rolled hem follows the edge
    HM=.105;hz=lambda x:(TOP-1.765)+(LOW+HM+.02-(TOP-1.765))*(lambda q:1-q*q*(3-2*q))(min(1,max(0,(x-LOWX-.35)/3.0)))
    X_=np.linspace(LOWX+.35,LOWX+3.35,14);rim-=ey([(10,-48),(LOWX+3.36,-48),*[(x,hz(x)) for x in X_[::-1]],(10,hz(0))],y0-2,y1+2)-ez(o.offset(-.8,RJ,2,32),-49,-30)
    lo_=np.array(max(o.offset(-t/2,RJ,2,48).simplify(.004).to_polygons(),key=len));lo_=np.vstack([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/.45)+1))[:-1] for a,b in zip(lo_,np.roll(lo_,-1,0))])
    ok=(lo_[:,0]<LOWX+4.0)&~((lo_[:,0]<16.65)&(lo_[:,1]>154.9)&(lo_[:,1]<164.7));k0=[i for i in range(len(ok)) if ok[i] and not ok[i-1]];hem=[]
    for i in k0:
        q=[]
        while ok[i%len(ok)]:q.append(lo_[i%len(ok)]);i+=1
        keep_=[q[0]]
        for p in q[1:]:
            if np.hypot(*(p-keep_[-1]))>.3:keep_.append(p)
        if len(keep_)>2:hem.append(G.pipe([(x,y,hz(x)) for x,y in keep_],HM,8,raw=True))
    # ear and flange zones: the rim is opened there and the sheet runs up instead
    fl=at('seat.recliner.frame');ya,yb=152.6,164.2
    rim-=U_([ex(CS.square((9.9,9)).translate((155.0,TOP-8)),0,16.6),ex(CS.square((yb-ya+.4,9)).translate((ya-.2,TOP-8)),x1-.8,70)])
    e0,e1=EARX;te=e1-e0;El=earline()
    earp=ey(ribbon([(17.2,TOP-te/2-.01),(e0+te/2,TOP-te/2-.01),(e0+te/2,-30)],te,.55,4),154,171)
    keep=U_([ex(El,10,14.6),ez(soft(un(CS.square((3.4,9.4)).translate((13.6,155.2))),.4),TOP-.5,TOP+.01)]);earp=earp^U_([keep,ey([(13.5,TOP-.5),(15.2,TOP-.5),(15.2,TOP+.6),(13.5,TOP+.6)],155.2,164.6)])
    hinge=at('seat.hinge.inner');bk=at('belt.buckle');face=bk.x
    lip=ex(El-El.offset(-.22,RJ,2,48),face,e0+.1)^ex([(140,TOP+.75),(180,TOP+.75),(180,-20),(140,-20)],0,99)
    lip-=ex([(155,-45),(162.4,-45),(162.4,-40.0),(155,-40.0)],0,99)
    boss=G.rev([(0,-.1),(1.75,-.1),(1.58,.22),(1.5,e0-face),(0,e0-face)],(e0,bk.y,bk.z),(-1,0,0),28)
    earp=G.cut(U_([earp,lip,boss]),[G.X(10,20,hinge.y,hinge.z,1.1,28),G.X(10,20,bk.y,bk.z,.5,28)])
    # outboard flange for the recliner: threaded collars behind
    FL=soft(CS.batch_hull([ci(155.3,fl.z,1.65,48),ci(163.3,fl.z,1.65,48),CS.square((yb-ya,1)).translate((ya,TOP-.3))]),.3);tf=.24
    fp=ey(ribbon([(55.4,TOP-tf/2-.01),(fl.x-tf/2,TOP-tf/2-.01),(fl.x-tf/2,-30)],tf,.4,3),150,170)^U_([ex(FL,59.3,61),ez(CS.square((5.4,yb-ya)).translate((55,ya)),TOP-.5,TOP+.01),ey([(59,TOP-.5),(60.5,TOP-.5),(60.5,TOP+.5),(59,TOP+.5)],ya,yb)])
    bl=[at('seat.recliner_bolts.'+k) for k in('l1','l2')]
    fp=G.cut(U_([fp]+[G.rev([(0,-.05),(.72,-.05),(.68,.3),(0,.3)],(fl.x-tf,p.y,p.z),(-1,0,0),18) for p in bl]),[G.X(50,70,p.y,p.z,.46,24) for p in bl]+[G.X(50,70,159.5,fl.z,.6,24)])
    fp-=U_([ez(c.offset(.01,RJ,2,32),TOP-2,TOP+.5) for c in SEAT.values()])
    # doubling plate under the pan: carries the load of ear and belt buckle over to the inner rail
    dc=soft(cx([(14.6,155.6),(19.5,153.6),(25.7,153.2),(25.7,160.3),(20.5,161.6),(14.6,164.2)]),.7)-ci(28.5,156,2.75,48)
    db=U_([ez(dc,TOP-t-.17,TOP-t+.02),*[G.rev([(0,-.03),(.33,-.03),(.27,.04),(.12,.06),(0,.06)],(x,y,TOP-t-.17),(0,0,-1),12) for x,y in((18.6,156),(18.6,160.8),(21.6,154.7),(21.6,160),(24.6,154.2),(24.6,159.4))]])-ex(CS.square((60,9)).translate((140,TOP-8)),0,x0+.35)
    nu=[]
    for p in pj:   # weld nuts in the dimples
        q_=V((p.x,p.y,p.z+t));nu.append(P_(U_([G.rev([(0,-.03),(.95,-.03),(.95,.12),(.8,.2),(0,.2)],q_,(0,0,1),18),G.rod(q_+V((0,0,.1)),q_+V((0,0,.8)),.75,6)]),'zinc'))
    g=U_([db,*hem,G.cut(rim,[G.Z(-50,-35,p.x,p.y,.42,24) for p in pj]),earp,fp]);g=G.cut(U_([g,*nu]),[G.Z(-50,-35,p.x,p.y,.4,24) for p in pj])
    return done('seat_frame',P_(g,'seatsteel') if 0 else g,'seatsteel','seat.frame.slide.fi',50,.004)
# =====================================================================================================  recliner
AX=np.array([0,P['seat']['turn_axis'][0],P['seat']['turn_axis'][1]-DZ],float);RX=at('seat.recliner.frame').x;FX=at('seat.recliner_cover').x
u1,u2=at('seat.recliner_bolts.u1'),at('seat.recliner_bolts.u2');kd=np.array([(u1.y+u2.y)/2-AX[1],(u1.z+u2.z)/2-AX[2]]);kd/=np.linalg.norm(kd);kn=np.array([kd[1],-kd[0]])
def L2(s,t=0):return AX[1]+kd[0]*s+kn[0]*t,AX[2]+kd[1]*s+kn[1]*t     # along the upper arm, across it (+ = rear)
LV=at('seat.recliner_lever');TA=.34
def recliner():
    g=[];lb=[at('seat.recliner_bolts.'+k) for k in('l1','l2')];x0,x1=RX,RX+TA;sc=at('seat.recliner_cover');sk=at('seat.recliner_knuckle')
    lo=soft(un(hu((154.9,-38.25,1.55),(163,-37.9,2.0)),hu((162.5,-37.9,2.05),(AX[1],AX[2],3.1)),ci(AX[1],AX[2],3.2,44),ci(LV.y,LV.z,1.05)),.45)
    pl=bev(lo,x0,x1,.05);lip=ex(lo-lo.offset(-.24,RJ,2,48),x1-.1,x1+.42)-ex(ci(AX[1],AX[2],3.45,48),x1-.2,x1+1)-ex(ci(154,-38.2,1.0)if 0 else ci(LV.y-1.4,LV.z,.9),x1-.2,x1+1)
    lip=lip^ez([(x1-.1,150),(x1+.42,150),(x1+.42,162.3),(x1,164.4),(x1-.1,164.4)],-60,0)
    rb=dome(soft(hu((157.9,-38.1,.75),(161.1,-38.0,.75)),.2),[(-.0,x1-.05),(.0,x1),(.12,x1+.14),(.3,x1+.2)],.25)
    cuts=[G.X(50,70,p.y,p.z,.52,28) for p in lb]
    # gear housing: stepped drum with stakes round its edge
    hs=G.rev([(0,0),(2.98,0),(3.02,.06),(3.0,.3),(2.86,.42),(2.2,.46),(2.1,.56),(1.2,.58),(0,.58)],(x1-.02,AX[1],AX[2]),(1,0,0),44)
    stk=[]
    for i in range(7):
        a=2*math.pi*(i+.35)/7;y,z=AX[1]+2.55*math.cos(a),AX[2]+2.55*math.sin(a)
        if math.hypot(y-LV.y,z-LV.z)>.9:stk.append(G.rev([(0,-.05),(.24,-.05),(.22,.07),(.12,.1),(0,.1)],(x1+.42,y,z),(1,0,0),8))
    LO=P_(G.cut(U_([pl,lip,rb,hs,*stk]),cuts),'seatsteel')
    # upper arm: joggled channel, disc on the hub, two beads
    xa=x1+.68;le=16.4                                    # inner face at the knuckle
    ps=[(-2.4,xa+TA/2),(3.12,xa+TA/2),(3.95,x0+TA/2),(le,x0+TA/2)];rib=ribbon(ps,TA,.35,5)
    F=np.array([[0,1,0],[kd[0],0,kn[0]],[kd[1],0,kn[1]]],float)       # local (s,x,t) -> car
    if np.linalg.det(F)<0:F[:,2]*=-1
    ch=cx(rib).extrude(5.2).transform(np.c_[F,np.array([0,AX[1],AX[2]])-F[:,2]*2.6])
    ho=lambda *c:CS.batch_hull([ci(*L2(s,t),r,48) for s,t,r in c])
    up=soft(un(ci(AX[1],AX[2],2.02,64),ho((0,0,1.75),(5.2,0,1.95)),ho((5,0,1.95),(8.1,0,1.95),(le-1.5,.05,1.4))),.4)
    ar=ch^ex(up,50,70)
    lp=(ex(up-up.offset(-.24,RJ,2,48),x0+.1,x0+.95)^ex(ho((6.2,0,2.4),(le+3,0,2.4))-ho((-1,0,3),(3.2,0,3)),50,70));lp=lp^cx([(5.0,x0+.2),(5.0,x0+.36),(7.2,x0+.95),(le-2.2,x0+.95),(le-.4,x0+.4),(le-.4,x0+.2)]).extrude(8).transform(np.c_[F,np.array([0,AX[1],AX[2]])-F[:,2]*4])
    s1=(u1.y-AX[1])*kd[0]+(u1.z-AX[2])*kd[1];s2=(u2.y-AX[1])*kd[0]+(u2.z-AX[2])*kd[1]
    bd=[dome(ho((s1+1.55,t,.22),(s2-1.55,t,.22)),[(0,x0+TA-.05),(0,x0+TA),(.07,x0+TA+.1),(.13,x0+TA+.12)],.15) for t in(-1.0,1.0)]
    UP=P_(G.cut(U_([ar,lp,*bd]),[G.X(50,70,p.y,p.z,.52,28) for p in(u1,u2)]),'seatsteel');g+=[LO,UP]
    # hub with a mushroom head: the cover's two hooks grip under it
    xh=xa+TA;ho_=G.rev([(0,-.9),(1.0,-.9),(1.0,.05),(.95,.1),(.62,.12),(.62,FX+.16-xh),(.5,FX+.2-xh),(.32,FX+.22-xh),(.32,FX+.46-xh),(.5,FX+.48-xh),(.5,FX+.56-xh),(.36,FX+.66-xh),(0,FX+.66-xh)],(xh,AX[1],AX[2]),(1,0,0),40)
    ho_-=G.place(M.cube((.18,2,.62),True),(FX+.1,AX[1],AX[2]),(1,0,0),(0,1,0)) if 0 else M()
    g.append(P_(ho_,'yzinc'))
    # spiral spring: flat strip, inner end in the hub, outer end on a peg of the lower arm
    n=3.35;k=int(n*24);r0,r1=.6,1.88;cl=[]
    a1=math.atan2(-39.0-AX[2],166.6-AX[1])                          # where the outer end leaves
    for i in range(k+1):
        t=i/k;a=a1-2*math.pi*n*(1-t);r=r0+(r1-r0)*t;cl.append((AX[1]+r*math.cos(a),AX[2]+r*math.sin(a)))
    e=np.array(cl[-1]);d=e-np.array(cl[-2]);d/=np.linalg.norm(d);no=np.array([math.cos(a1),math.sin(a1)]);cl+=[tuple(e+d*.3+no*.06),tuple(e+d*.52+no*.25),tuple(e+d*.55+no*.6)]
    g.append(P_(ex(ribbon(cl,.13,.001,1),xh+.07,xh+.6),'springst'))
    pg=e+d*.78+no*.4;g.append(P_(G.rev([(0,-1.2),(.24,-1.2),(.24,.62),(.17,.7),(0,.7)],(xh,*pg),(1,0,0),20),'yzinc'))
    # shaft for the lever (joint plane FX) with a two-flat end, small return spring peg
    g.append(P_(G.rev([(0,x1-FX),(.62,x1-FX),(.62,xa-FX+.1),(.5,xa-FX+.16),(.5,0),(0,0)],(FX,LV.y,LV.z),(1,0,0),28),'yzinc'))
    g.append(P_(G.X(FX-.05,FX+.42,LV.y,LV.z,.34,20)^M.cube((3,3,.5),True).rotate((25,0,0)).translate((FX,LV.y,LV.z)),'yzinc'))
    # posts for the cover screws
    for p in(sc,sk):g.append(P_(G.rev([(.17,x1-.1-p.x),(.62,x1-.1-p.x),(.6,x1-p.x+.1),(.46,x1-p.x+.25),(.46,-.03),(.43,0),(.17,0)],p,(1,0,0),28),'yzinc'))
    return done('seat_recliner',U_(g),'seatsteel',(RX,AX[1],AX[2]))
def bolts():
    o=[];TF=.3
    f=lambda js,off,sh,L,af,mt:U_([hexbolt(at(j)+axis(j)*off,axis(j),sh,L,af,mt) for j in js])
    o.append(done('seat_bolts',f(['seat.bolts.'+k for k in('fi','fo','ri','ro')],TF,.49,2.2,1.4,'yzinc'),'yzinc','seat.bolts.fi'))
    o.append(done('seat_frame_bolts',f(['seat.frame_bolts.'+k for k in('fi','fo','ri','ro')],.3,.39,1.42,1.2,'yzinc'),'yzinc','seat.frame_bolts.fi'))
    o.append(done('seat_recliner_bolts',f(['seat.recliner_bolts.'+k for k in('l1','l2','u1','u2')],TA,.45,1.15,1.4,'yzinc'),'yzinc','seat.recliner_bolts.l1'))
    return o
GRIP=(151.4,-38.75)
def lever():
    x=FX;c=[(LV.y,LV.z),(162.6,-35.65),(159.6,-36.42),(156.3,-36.85),(154.2,-37.9),(152.7,-38.6)]
    p=G.spline(c,6)[:,:2];d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.c_[-d[:,1],d[:,0]];w=np.linspace(.42,.34,len(p))[:,None]
    ol=soft(un(cx(np.vstack([p+n*w,(p-n*w)[::-1]]).tolist()),ci(LV.y,LV.z,.68,40)),.12)
    a=bev(ol,x,x+.26,.04);q=p;bead=dome(cx(np.vstack([(p+n*.12)[6:-4],(p-n*.12)[6:-4][::-1]]).tolist()).offset(.05,RJ,2,24),[(0,x+.2),(0,x+.26),(.05,x+.33),(.09,x+.34)],.2)
    a=U_([a,bead])-(G.X(x-1,x+2,LV.y,LV.z,.35,24)^M.cube((9,3,.52),True).rotate((25,0,0)).translate((x,LV.y,LV.z)))
    # plastic grip pushed on the end, reaches out through the window
    y,z=GRIP;s=soft(CS.square((3.0,1.3)).translate((-1.5,-.65)),.35).rotate(10).translate((y,z));k=dome(s,[(.1,x-.12),(.0,x-.02),(0,x+1.15)]+edge(.28,x+1.62,.32,5,0),.2)
    ri=[ex(soft(CS.square((.16,.86)).translate((-.08,-.43)),.05).rotate(10).translate((y+o,z+o*.176)),x+1.55,x+1.68) for o in(-.9,-.6,-.3,0,.3,.6,.9)]
    k=U_([k,*ri]);return done('seat_recliner_lever',U_([P_(a,'seatsteel'),P_(k,'trimblk')]),'trimblk','seat.recliner_lever')
def cshell(c,xb,xo,w,er,eh,step=.4):
    """cover shell: wall w, rounded shoulder er wide and eh high"""
    out=dome(c,[(0,xb),(.03,xb+(xo-eh-xb)*.5),*edge(er,xo,eh,5,.07),(er+.5,xo+.035)],step,.22)
    inn=dome(c.offset(-w,RJ,2,64),[(0,xb-.5),(.05,xb+.6),*edge(er*.85,xo-w,eh*.9,3,.07)],step);return out,inn
def well(p,out,xo,HX):
    """screw seat: boss from the joint plane to the head plane, well up to the face"""
    return U_([ex(ci(p.y,p.z,.8,28),p.x,xo-.1),G.rev([(.0,0),(.62,0),(.55,-.0),(0,0)],p,(1,0,0),8) if 0 else M()]),U_([G.X(HX,xo+2,p.y,p.z,.62,28,.72),G.rev([(0,xo-.12-p.x),(.66,xo-.12-p.x),(.86,xo+.06-p.x),(0,xo+.06-p.x)],p,(1,0,0),28),G.X(p.x-1,xo,p.y,p.z,.25,18)])
CB=RX+TA+.16;CO=63.0
def cover():
    c=soft(un(hu((AX[1],AX[2],4.2),(163.2,-37.95,3.15),n=160),hu((163.2,-37.95,3.15),(150.6,-39.05,2.15),n=160)),.9)
    out,inn=cshell(c,CB,CO,.24,.8,1.15);sc=at('seat.recliner_cover')
    # window: finger pocket with a floor at the rear, open at the front where the grip comes through
    W=soft(hu((150.75,-38.98,1.28),(156.5,-38.4,1.28),n=40),.4);fx=FX+.3
    tube_=ex(W.offset(.2,RJ,2,64),fx,CO)^out
    fl_=ex(W.offset(.1,RJ,2,64),fx,fx+.24)^ex([(155.6,-50),(170,-50),(170,-20),(155.6,-20)],0,99)
    pocket=dome(W,[(0,fx+.24-3*0),(0,CO-.22),(-.05,CO-.1),(-.16,CO+.0),(-.34,CO+.12)],.3)
    fr=ex(W,FX-3,fx+.3)-ex([(155.6,-50),(170,-50),(170,-20),(155.6,-20)],0,99)
    b,wc=well(sc,out,CO,at('seat.recliner_cover_screw').x)
    # ribs in the inside and two hooks on the hub head
    ribs=[ex([(y-.07,-45),(y+.07,-45),(y+.07,-30),(y-.07,-30)],FX+.62,CO) for y in(161.6,)]
    hk=[]
    for s in(1,-1):
        hk.append(U_([ex(CS.square((.9,.22)).translate((AX[1]-.45,AX[2]+s*.72-.11)),FX+.22,CO-.1),ex(CS.square((.9,.32)).translate((AX[1]-.45,AX[2]+(s*.57)-.16)),FX+.24,FX+.46)]))
    keepin=out
    g=U_([out-inn,(U_([tube_,b,*hk,*[r-ex(ci(AX[1],AX[2],2.6),0,99) for r in ribs]])^keepin),fl_])
    # the ribs must leave the lever free
    g=G.cut(g,[pocket,fr,wc])
    g=G.cut(g,[ex(ci(LV.y,LV.z,1.0),FX-.2,FX+.6),ex(CS.batch_hull([ci(*L2(q,0),2.08,24) for q in(3.0,6.5)]),50,61.36)])
    return done('seat_recliner_cover',g,'trimblk','seat.recliner_cover',38,.0015)
def cover2():
    q=lambda *c:CS.batch_hull([ci(*L2(s,t),r,160) for s,t,r in c]);sk=at('seat.recliner_knuckle')
    c=soft(q((2.2,0,2.75),(9,0,2.6),(15.1,.05,2.25)),.6);xo=61.95;out,inn=cshell(c,CB,xo,.2,.75,.8)
    R=4.36;cut_=ex(ci(AX[1],AX[2],R,96),50,70);arc=ex(ci(AX[1],AX[2],R+.22,90),CB+.01,70)^inn
    b,wc=well(sk,out,xo,at('seat.recliner_knuckle_screw').x)
    g=G.cut(U_([out-inn,arc,b^out]),[cut_,wc])
    return done('seat_recliner_knuckle',g,'trimblk','seat.recliner_knuckle',38,.0015)
def hinge():
    p=at('seat.hinge_bolt');d=(-1,0,0);o=[];e0=EARX[0];q=lambda x:(x,p.y,p.z)
    bu=P_(G.rev([(.47,e0-p.x-0),(1.09,e0-p.x),(1.09,0),(1.62,0),(1.68,.05),(1.68,.2),(1.6,.26),(1.2,.27),(1.2,.3),(.47,.3)] if 0 else [(.47,e0-p.x+0.0),(1.08,e0-p.x)][:0]+[(.47,-(p.x-e0)),(1.08,-(p.x-e0)),(1.08,0),(1.6,0),(1.66,.05),(1.66,.18),(1.58,.24),(.47,.24)],q(e0),d,48),'nylon')
    si=P_(G.rev([(.47,0),(1.42,0),(1.46,.04),(1.46,.12),(1.42,.16),(.47,.16)],q(e0-.24),d,48),'rubber')
    bo=hexbolt(q(e0-.40),d,.45,2.3,1.4,'yzinc',1.5,hh=.5)
    st=P_(G.rod(q(e0-.35),q(p.x),.5,24),'yzinc')
    o.append(done('seat_hinge_bolt',U_([bu,si,bo,st]),'yzinc','seat.hinge_bolt'))
    # cap: slides down over the ear, stands on the ear's raised edge (joint plane)
    J_=at('seat.hinge_cover');El=earline();c=soft(hu((p.y,p.z,2.75),(165.9,-38.75,1.9),n=160),.3);xo=12.4;xb=14.1
    mir=lambda g:g.mirror((1,0,0))
    ou=mir(dome(c,[(0,-xb),(.03,-xb+.9),*edge(.75,-xo,.75,5,.05),(1.2,-xo+.03)],.35,.22));inn=mir(dome(c.offset(-.2,RJ,2,64),[(0,-xb-.4),(.03,-xb+.9),*edge(.6,-xo-.2,.6,3,.05)],.35))
    led=ex((c.offset(-.15,RJ,2,64)-c.offset(-.68,RJ,2,64)),J_.x-.35,J_.x+.0)^ou
    g=U_([ou-inn,led]);g-=ex([(150,-60),(180,-60),(180,-40.75),(150,-40.75)],0,20)
    g=G.cut(g,[ex(El.offset(.05,RJ,2,48),J_.x,16)])
    g=max(g.decompose(),key=lambda s:s.volume())
    o.append(done('seat_hinge_cover',g,'trimblk','seat.hinge_cover',38,.0015));return o
def screws():
    return [done(n,screw(at(j),(1,0,0),.24,.9 if 'knuckle' in n else 1.5,.42,'metalblk'),'metalblk',j) for n,j in(('seat_recliner_cover_screw','seat.recliner_cover_screw'),('seat_recliner_knuckle_screw','seat.recliner_knuckle_screw'))]
if __name__=='__main__':
    want=sys.argv[1:];O=[]
    for f in(slide,pan,recliner,bolts,lever,cover,cover2,hinge,screws):
        if want and f.__name__ not in want:continue
        r=f();O+=r if isinstance(r,list) else [r]
    save(O,NAME)
