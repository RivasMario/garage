"""Weatherstrip on the rear edge of the windshield post (driver's side, twin mirrored) -> seal.blend, seal.json
Sections lie in parallel planes square to the post; (u,v) in a section = (outboard, rearward/down), station k = nominal height."""
import sys;sys.path[:0]=['/tmp/w/s2','/tmp/w/ms_seal/model']
import json,bpy,numpy as np
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d as gf
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon
from seal_sec import load,cut
R=load();FR=R['windshield_frame']
P0,P1=np.array([71,89,1.5]),np.array([55.5,135,36.5]);n=(P1-P0)/np.linalg.norm(P1-P0)
U=np.array([1,0,0.])-n*n[0];U/=np.linalg.norm(U);W=np.cross(n,U);W*=np.sign(W[1])
pc=lambda k:P0+(P1-P0)*(k-1.5)/35
def post(k):                       # outer side of the post's section: u of the post at height v
    S=(cut(*FR,pc(k),n)-pc(k));S=np.stack([S@U,S@W],-1);S=S[(S[:,:,0]>-6).all(1)]
    def f(v):
        a,b=S[:,0],S[:,1];m=(a[:,1]-v)*(b[:,1]-v)<=0;a,b=a[m],b[m];return float(np.max(a[:,0]+(b[:,0]-a[:,0])*(v-a[:,1])/np.where(abs(b[:,1]-a[:,1])<1e-9,1e-9,b[:,1]-a[:,1]))) if len(a) else np.nan
    return f
#   k     vA    vE    top(du,dv from E)  back(u,v)     lip(u,v face it touches)
T=np.array([
 (2.6 ,-2.72,-2.58, .30,.02,   .02,-2.56,  .03,-2.74),
 (3.0 ,-2.60,-2.46, .30,.02,   .10,-2.42,  .15,-2.64),
 (3.3 ,-2.44,-2.28, .35,.02,   .19,-2.22,  .25,-2.48),
 (3.7 ,-2.15,-1.82, .35,.04,   .35,-1.76,  .43,-2.10),
 (4.0 ,-1.90,-1.42, .35,.06,   .48,-1.36,  .55,-1.80),
 (4.5 ,-1.45, -.78, .35,.08,   .70, -.75,  .80,-1.36),
 (5.0 ,-1.12, -.18, .40,.10,   .84, -.15, 1.25,-1.07),
 (5.5 , -.82,  .50, .45,.15,   .98,  .45, 2.15, -.60),
 (6.0 , -.58,  .72, .50,.25,  1.12,  .75, 2.95, -.08),
 (6.4 , -.48,  .80, .50,.30,  1.24,  .90, 3.20,  .12),
 (7.0 , -.42,  .85, .55,.36,  1.39, 1.05, 3.35,  .15),
 (9.0 , -.42,  .85, .60,.42,  1.83,  .85, 3.52,  .00),
 (12  , -.45,  .85, .60,.42,  1.98,  .75, 3.68, -.10),
 (16  , -.50,  .85, .60,.42,  2.15,  .70, 3.76, -.19),
 (20  , -.50,  .88, .60,.42,  2.09,  .70, 3.70, -.25),
 (24  , -.45,  .95, .60,.42,  2.02,  .75, 3.56, -.15),
 (28  , -.35, 1.10, .60,.42,  1.91, 1.25, 3.38,  .30),
 (30  , -.28, 1.18, .60,.40,  1.80, 1.50, 3.32,  .66),
 (32  , -.12, 1.32, .42,.30,  1.36, 1.84, 3.36, 1.28),
 (33  ,  .02, 1.45, .50,.45,  1.58, 2.20, 3.42, 1.75),
 (34  ,  .15, 1.60, .50,.60,  2.02, 2.72, 3.52, 2.33),
 (35  ,  .30, 1.80, .60,.80,  2.75, 3.20, 3.95, 3.04),
 (35.6,  .42, 1.90, .50,.80,  2.75, 3.30, 4.15, 3.42),
 (36  ,  .47, 1.95, .50,.75,  2.45, 3.12, 3.75, 3.20),
 (36.5,  .52, 1.90, .45,.40,  1.75, 2.28, 2.68, 1.83),
 (37  ,  .47, 1.75, .30,.15,   .95, 1.58, 1.88, 1.06),
 (37.5,  .25, 1.30, .25,.08,   .02,  .92,  .62,  .55)])
F=PC(T[:,0],T[:,1:]);K=np.unique(np.r_[np.linspace(2.6,7,18),np.linspace(7,31,20),np.linspace(31,37.2,22)])
w=np.interp(K,[2.6,3.7,4.5,5.2,7.5,33.5,35.5,37.5],[.05,.07,.14,.19,.22,.22,.22,.12])   # wall
hol=np.interp(K,[2.6,4.8,5.8,7.2,34,35.5,37.5],[.02,.05,.12,1,1,.5,.08])          # cavity runs out in the molded ends
def unit(a):return a/np.linalg.norm(a)
def fillet(Q,rad,cnt):
    out=[];N=len(Q)
    for i,q in enumerate(Q):
        r,c=rad[i],cnt[i]
        if c==1:out.append(q);continue
        a,b=Q[i-1]-q,Q[(i+1)%N]-q;t=min(r,.42*np.linalg.norm(a),.42*np.linalg.norm(b));a=q+unit(a)*t;b=q+unit(b)*t
        for s in np.linspace(0,1,c):out.append(a*(1-s)**2+2*q*s*(1-s)+b*s*s)
    return out
def inset(Q,d):                    # move every edge of an open chain inward (chain runs counterclockwise)
    L=[]
    for a,b in zip(Q[:-1],Q[1:]):t=unit(b-a);m=np.array([-t[1],t[0]]);L.append((a+m*d,t))
    out=[]
    for (p,t),(q,s) in zip(L[:-1],L[1:]):out.append(p+t*np.linalg.solve(np.c_[t,-s],q-p)[0])
    return out
SE=[]
for i,k in enumerate(K):
    vA,vE,du,dv,bu,bv,tu,tv=F(k);g=post(k);d=w[i];SE.append([g(v) for v in np.linspace(vA,vE,6)]+[vA,vE])
SE=np.array(SE);SE[:,:6]=np.fmax(SE[:,:6],np.interp(K,[2.6,3.3,4.2],[-1.1,-1.3,-6])[:,None]);e=np.clip((36.3-K)/1,0,1)[:,None];SE=gf(SE,.8,axis=0,mode='nearest')*e+SE*(1-e)
secs=[]
for i,k in enumerate(K):
    vA,vE,du,dv,bu,bv,tu,tv=F(k);d=w[i];vs=np.linspace(vA,vE,6);seat=[np.array([a,b]) for a,b in zip(SE[i],vs)]
    A,E=seat[0],seat[-1];tip=np.array([tu,tv]);back=np.array([bu,bv]);top=E+[du,dv]
    m=unit(E-A);m=np.array([m[1],-m[0]])                       # away from the post
    lt=.16;ld=unit(tip-A);lm=np.array([ld[1],-ld[0]])         # lip direction, front side
    tf=tip+lm*lt-ld*.02;fr=A+lm*.03+m*.02;L=np.linalg.norm(tf-fr)
    mid=fr+(tf-fr)*.45+lm*.10*min(1,L/2)
    s=np.clip((back-A)@ld,.3*L,.93*L);root=A+ld*s;root=root+(tip-A)*0+(np.array([0,1.])*0);root=root+ -lm*0
    f0=(tip-A)@-lm;root=A+ld*min(s,L-.12)+(-lm)*f0
    c0=E+m*d*1.7;ch=np.array([fr,mid,root+lm*lt,back,top,c0])       # hull for the cavity
    # chain runs front skin -> back -> top -> down to the base: inner side is on its left
    ins=inset([fr,root+lm*lt,back,top,E],d)
    slit=E+m*d*1.35
    inn=[slit+(np.array(q)-slit)*hol[i] for q in ins[::-1]]
    b1=A+m*d+(E-A)*.22;b1=slit+(b1-slit)*max(hol[i],.05)
    Q=[fr,mid,tf,tip,root,back,top,c0]+inn+[b1,E+m*d]
    rad=[.05,1,.07,.07,.2,.45,.35,.05]+[.1,.2,.2,.1][:len(inn)]+[.1,.04]
    cnt=[1,4,2,2,3,5,4,1]+[2,3,2,1][:len(inn)]+[2,1]
    P=fillet(Q,rad,cnt);h=np.clip((k-4.9)/1.0,0,1);q=len(P)-22          # the molded foot is solid
    for j in range(q):P[22+j]=P[22+j]*h+(P[21]+(E-P[21])*(j+1)/(q+1))*(1-h)
    P=P+seat[::-1];secs.append(np.array(P))
S=np.array(secs);M=S.shape[1]
def cross(P):
    c=0;N=len(P);o=lambda a,b,q:(b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0])
    for i in range(N):
        for j in range(i+2,N-(i==0)):
            a,b,q,r=P[i],P[(i+1)%N],P[j],P[(j+1)%N];h=o(a,b,q)*o(a,b,r)<-1e-14 and o(q,r,a)*o(q,r,b)<-1e-14;c+=h;h and print('  cross',i,j,P[i].round(2),P[j].round(2))
    return c
# sew along the length: the same point of the section runs smoothly
S=np.concatenate([gf(S[:,:M-6],.7,axis=0,mode='nearest')*e[:,:,None]+S[:,:M-6]*(1-e[:,:,None]),S[:,M-6:]],1)
print('sections crossing themselves',{round(float(k),2):cross(s) for k,s in zip(K,S) if cross(s)})
if cross(S[0]) or cross(S[-1]):sys.exit('bad end section')
X=np.array([pc(k)+np.outer(s[:,0],U)+np.outer(s[:,1],W) for k,s in zip(K,S)])
nk=len(K);vs=X.reshape(-1,3);fc=[]
for i in range(nk-1):
    for j in range(M):
        a,b,c,e=i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j;
        d1=np.linalg.norm(X[i][j]-X[i+1][(j+1)%M]);d2=np.linalg.norm(X[i][(j+1)%M]-X[i+1][j]);fc.extend([(a,b,c),(a,c,e)] if d1<=d2 else [(a,b,e),(b,c,e)])
for i in(0,nk-1):
    t=tessellate_polygon([[V((x,y,0)) for x,y in S[i]]])
    for q in t:
        a,b_,c=[S[i][j] for j in q];ar=(b_[0]-a[0])*(c[1]-a[1])-(b_[1]-a[1])*(c[0]-a[0]);x,y=S[i].T;pa=(x*np.roll(y,-1)-y*np.roll(x,-1)).sum()
        fc.append(tuple(i*M+j for j in (q if (ar*pa>0)==(i>0) else q[::-1])))
from base import mat,materials
materials()
me=bpy.data.meshes.new('windshield_side_seal');me.from_pydata(vs.tolist(),[],fc);import bmesh
b=bmesh.new();b.from_mesh(me);
if b.calc_volume()<0:bmesh.ops.reverse_faces(b,faces=b.faces)
print('smallest triangle',min(f.calc_area() for f in b.faces));print('open edges',sum(not e.is_manifold for e in b.edges),'volume',round(b.calc_volume(),1),'tris',len(b.faces));b.to_mesh(me);b.free()
me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=np.radians(42))
mm=mat('rubber') if not isinstance(bpy.data.materials.get('rubber'),bpy.types.Material) else bpy.data.materials['rubber'];me.materials.append(mm);uv=me.uv_layers.new(name='UVMap')
for q in me.polygons:
    ax=max(range(3),key=lambda i:abs(q.normal[i]))
    for l in q.loop_indices:c=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(c[(ax+1)%3]*.2,c[(ax+2)%3]*.2)
# the foot: a solid block on the post's outer side, from the strip's lower end down behind the fender's rear corner
Z=np.linspace(2.5,6.2,16);ya=np.interp(Z,[2.5,3,3.5,4,4.5,5,5.5,6.2],[91.2,91.4,91.3,90.7,90.6,91.4,92.5,93.7]);yb=np.interp(Z,[2.5,3.5,4,4.5,5,5.5,6.2],[92.3,92.8,93.6,94.2,94.8,95.3,95.8]);th=np.interp(Z,[2.5,3,3.5,4,4.5,5.5,6.2],[.28,.45,.62,.85,.95,.95,.85])
pr=np.array([.12,.55,.85,1,1,1,.9,.65,.2]);ny=len(pr);rows=[]
for z,a_,b_,t_ in zip(Z,ya,yb,th):
    C=cut(*FR,np.array([0,0,z]),np.array([0,0,1.]));C=C[(C[:,:,0]>66).all(1)&(C[:,:,1]<98).all(1)];Y=np.linspace(a_,b_,ny);xs=[]
    for y in Y:
        p_,q_=C[:,0],C[:,1];m=(p_[:,1]-y)*(q_[:,1]-y)<=0;p_,q_=p_[m],q_[m];xs.append(np.max(p_[:,0]+(q_[:,0]-p_[:,0])*(y-p_[:,1])/np.where(abs(q_[:,1]-p_[:,1])<1e-9,1e-9,q_[:,1]-p_[:,1])))
    xs=np.array(xs);g=np.gradient(xs,Y);nn=np.stack([np.ones(ny),-g],1);nn/=np.linalg.norm(nn,axis=1)[:,None];i_=np.stack([xs,Y],1)+nn*.01;o_=np.stack([xs,Y],1)+nn*(.01+t_*pr)[:,None]
    rows.append(np.c_[np.vstack([i_,o_[::-1]]),np.full(2*ny,z)])
G=np.array(rows);nz,m_=len(Z),2*ny;gf_=[(i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j) for i in range(nz-1) for j in range(m_)]
for r_ in(0,nz-1):gf_+=[tuple(r_*m_+q for q in (j,j+1,m_-2-j,m_-1-j)) for j in range(ny-1)]
b=bmesh.new();b.from_mesh(me);bv_=[b.verts.new(p) for p in G.reshape(-1,3)];nf=[b.faces.new([bv_[i] for i in f]) for f in gf_];bmesh.ops.recalc_face_normals(b,faces=nf)
uvl=b.loops.layers.uv.active
for f in nf:
    f.smooth=True
    for l in f.loops:l[uvl].uv=(l.vert.co.y*.2,l.vert.co.z*.2)
print('foot open edges',sum(not e.is_manifold for e in b.edges));b.to_mesh(me);b.free();me.set_sharp_from_angle(angle=np.radians(42))
o=bpy.data.objects.new('windshield_side_seal',me);r=bpy.data.objects.new('windshield_side_seal_r',me);r.scale=(-1,1,1)
bpy.data.libraries.write('/tmp/w/s2/seal.blend',{o,r},fake_user=True)
v=np.array([q.co for q in me.vertices]);print('box',v.min(0).round(1),v.max(0).round(1))
J={}
for nm,k in(('low',9),('mid',20),('top',32)):
    i=abs(K-k).argmin();q=(X[i][M-3]+X[i][M-4])/2;t=X[i][M-1]-X[i][M-6];d=np.cross(t,n);d/=np.linalg.norm(d);d*=np.sign(d@U)
    J[f'windshield_side_seal.{nm}']=dict(a='windshield_frame',b='windshield_side_seal',type='face',at=[round(float(c),2) for c in q],dir=[round(float(c),3) for c in d],size=1.4,src='estimate',by='itself')
json.dump(J,open('/tmp/w/s2/seal.json','w'),indent=1)
if len(sys.argv)>1:
    from seal_sec import draw,COL
    import cv2
    me.calc_loop_triangles();R['windshield_side_seal']=(v,np.array([t.vertices for t in me.loop_triangles]));ims=[]
    for k in [2.7,3.3,4,5,5.5,6,6.3,7,9,16,24,30,32,34,35,35.5,36,36.5,36.8,37.1]:
        ims.append(draw(R,pc(k)+U*1.2+W*(0 if k<31 else 1.3),n,U,W,3.4,480,'%s '%k))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+5]) for i in range(0,20,5)]))
