"""Mazdaspeed exhaust from the catalytic converter back (manual 395605569): presilencer with its pipes, main silencer with tail pipe, gaskets, studs and nuts, rubber hangers and their body brackets."""
from ch import *
from csg import union,cut,rod,X,Y as Yr,Z as Zr,hull,ball,rev,prism,basis,loft,pipe,nut,bolt,thread,paint,make,disc_outline
import numpy as np,json,manifold3d as m
mat('exh_steel',(168,164,155),.36,.92,'cast',.05,uvs=.2);mat('exh_can',(180,179,175),.33,.9,'cast',.06,uvs=.12);mat('exh_pale',(170,161,143),.36,.92,'cast',.05,uvs=.2);mat('exh_straw',(166,148,120),.36,.9,'cast',.05,uvs=.2);mat('exh_bronze',(142,120,102),.4,.88,'cast',.05,uvs=.2)
mat('exh_weld',(150,140,126),.46,.85,'cast',.5,uvs=.8);mat('exh_flange',(138,134,126),.5,.75,'cast',.4,uvs=.35);mat('exh_in',(58,54,50),.7,.5);mat('exh_gasket',(122,120,116),.5,.7,'cast',.4,uvs=.6);mat('exh_bracket',(44,45,47),.45,.3,'cast',.15,uvs=.3)
C=bpy.context.scene.collection;MT=bpy.data.materials;A=lambda *q:np.array(q,float);E=hp.EXH;RY=hp.RY;PR=E['pipe_r']
STEP=9.
def unit(v):v=A(*v);return v/np.linalg.norm(v)
# ---- the converter's rear flange as built (model/exhaust_side.py, converter(): axis, end, holes)
CD=unit((-.1,1,0));CF=A(19.45,60.6,-54.3)+CD*22.4;CS=basis(CD,(1,0,0))[:,0];CP=3.7;CT=.9
# ---- flange towards the main silencer
ZU=getattr(hp,'RZ_UP',0);F2=A(15.0,RY+29.0,-55.0+ZU);C1=A(30.6,RY+45.6,-55.2+ZU);D2=unit(C1-F2);S2=unit(np.cross(D2,(0,0,1)));S2=S2-D2*(S2@D2);P2=4.45;T2=.9
def way(P,R,step=9,near=()):
    """pipe middle line: straight legs and round mandrel bends of radius R[i] at corner i; extra rings beside the welds"""
    P=[A(*p) for p in P];o=[P[0]]
    for i in range(1,len(P)-1):
        a,b=unit(P[i-1]-P[i]),unit(P[i+1]-P[i]);th=math.acos(np.clip(a@b,-1,1));la,lb=np.linalg.norm(P[i-1]-P[i])*(.96 if i==1 else .49),np.linalg.norm(P[i+1]-P[i])*(.96 if i==len(P)-2 else .49);L=min(R[i-1]/math.tan(th/2),la,lb);Rr=L*math.tan(th/2);h=unit(a+b);c=P[i]+h*Rr/math.sin(th/2)
        if Rr<R[i-1]*.95:print('bend',i,'radius',R[i-1],'->',round(Rr,2))
        s=P[i]+a*L-c;e=P[i]+b*L-c;w=math.pi-th
        n=max(3,math.ceil(math.degrees(w)/step))
        for k in range(n+1):t=k/n;o.append(c+(s*math.sin((1-t)*w)+e*math.sin(t*w))/math.sin(w))
    o=np.array(o+[P[-1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];x=list(s)
    for n in near:
        for d in(-2.6,-1.2,1.2,2.6):
            q=(n%s[-1] if n>=0 else s[-1]+n)+d
            if .1<q<s[-1]-.1 and min(abs(q-z) for z in x)>.3:x.append(q)
    x=np.sort(x);x=np.r_[x[0],np.concatenate([np.linspace(u,v,max(1,math.ceil((v-u)/STEP))+1)[1:] for u,v in zip(x[:-1],x[1:])])];return np.c_[tuple(np.interp(x,s,o[:,k]) for k in range(3))]
def arc(p):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def run(p,r,n=30):
    """pipe through raw points; r is a number or a list (one per point)"""
    r=np.broadcast_to(r,len(p));return pipe(p,lambda t:r[int(round(t*(len(p)-1)))],n,raw=True)
def bead(c,d,R,h=.22,N=30,K=6,heat=1,lobes=10):
    """weld seam round a pipe, with its ripples"""
    B=basis(d);c=A(*c);v=[];f=[]
    for i in range(N):
        a=2*math.pi*i/N;k=h*(1+.05*math.cos(a*lobes)+.05*math.sin(a*5));u=B@A(math.cos(a),math.sin(a),0)
        for j in range(K):b=2*math.pi*j/K;v.append(c+u*(R+k*.9*math.cos(b))+B[:,2]*k*1.35*math.sin(b))
    for i in range(N):
        for j in range(K):a,b,e,g=i*K+j,((i+1)%N)*K+j,((i+1)%N)*K+(j+1)%K,i*K+(j+1)%K;f+=[(a,b,e),(a,e,g)]
    v=np.array(v);f=np.array(f)
    if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
    g=m.Manifold(m.Mesh64(v,f.astype('uint64')));assert not g.is_empty()
    if heat:pass
    return paint(g,'exh_weld')
def wire(P,R,r=.5,n=11):return pipe(way(P,R,18),r,n,raw=True)
def dab(a,b,r=.24):
    a,b=A(*a),A(*b);k=max(2,int(np.linalg.norm(b-a)/.36));return paint(union([ball(a+(b-a)*i/k,r*(1+.12*(i%2)),6) for i in range(k+1)]),'exh_weld')
def tinted(p,r,near=(),n=20):
    """pipe with the heat colours of the steel beside the welds; near: arc places of the welds (negative: from the end)"""
    S=arc(p);r=np.broadcast_to(r,len(p));Z=[]
    for q in near:
        q=q if q>=0 else S[-1]+q
        for w,k in((.95,3),(1.7,2),(2.6,1)):Z.append((q-w,q+w,k))
    cuts=sorted({round(float(x),4) for a,b,_ in Z for x in(a,b) if .12<x<S[-1]-.12});cuts=[c for i,c in enumerate(cuts) if i==0 or c-cuts[i-1]>.05]
    keep=[i for i in range(len(S)) if i in(0,len(S)-1) or all(abs(S[i]-c)>.12 for c in cuts)];x=np.sort(np.r_[S[keep],cuts]);P=np.c_[tuple(np.interp(x,S,p[:,k]) for k in range(3))];rr=np.interp(x,S,r)
    # rings of the whole pipe, so that neighbouring pieces share theirs exactly
    T=np.zeros_like(P);T[1:-1]=P[2:]-P[:-2];T[0]=P[1]-P[0];T[-1]=P[-1]-P[-2];T/=np.linalg.norm(T,axis=1)[:,None];e=basis(T[0])[:,0];a=np.arange(n)*2*math.pi/n;G=[]
    for i in range(len(P)):e=unit(e-T[i]*(e@T[i]));G.append(P[i]+rr[i]*(np.cos(a)[:,None]*e+np.sin(a)[:,None]*np.cross(T[i],e)))
    ix=[0]+[int(np.argmin(abs(x-c))) for c in cuts]+[len(P)-1];o=[]
    for u,v in zip(ix[:-1],ix[1:]):
        mid=(x[u]+x[v])/2;k=max([k for a_,b_,k in Z if a_<=mid<=b_] or [0]);o.append(paint(loft(G[u:v+1]),('exh_steel','exh_pale','exh_straw','exh_bronze')[k]))
    return union(o)
def flange(hb,t,p,d,s,holes,hr=.53,bev=.08):
    p=A(*p);return paint(cut(prism(disc_outline(hb,24),t,p,d,s,bev),[rod(p+s*h-d,p+s*h+d*(t+1),hr,18) for h in holes]),'exh_flange')
def dense(P,dmin=0):
    """profile points no further apart than STEP: long thin faces shade badly after baking"""
    o=[P[0]]
    for a,b in zip(P[:-1],P[1:]):
        k=max(1,math.ceil(math.hypot(b[0]-a[0],b[1]-a[1])/STEP));o+=[tuple(a[i]+(b[i]-a[i])*j/k for i in(0,1)) for j in range(1,k+1)]
    return o
def slice_long(o,axes,step=2.6):
    """even rings across long faces, before finalize() would split them at random"""
    bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.faces);bmesh.ops.join_triangles(bm,faces=bm.faces[:],angle_face_threshold=math.radians(4),angle_shape_threshold=math.radians(50),cmp_materials=True)
    for k in axes:
        n=V([float(i==k) for i in range(3)]);w=[v.co[k] for v in bm.verts];q=min(w)+step
        while q<max(w):
            fs=[f for f in bm.faces if (lambda c:max(c)-min(c)>step*1.12 and min(c)<q-1e-3 and max(c)>q+1e-3)([v.co[k] for v in f.verts])]
            if fs:bmesh.ops.bisect_plane(bm,geom=list({*fs,*(e for f in fs for e in f.edges),*(v for f in fs for v in f.verts)}),dist=1e-3,plane_co=n*q,plane_no=n)
            q+=step
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);print(o.name,n0,'->',len(bm.faces),'long edges left',sum(e.calc_length()>3 for e in bm.edges));bm.to_mesh(o.data);bm.free();o.data.set_sharp_from_angle(angle=math.radians(36));return o
JO={}
def joint(k,a,b,ty,at,d,size,src,by):JO[k]=dict(a=a,b=b,type=ty,at=[round(float(q),3) for q in at],dir=[round(float(q),4) for q in unit(d)],size=size,src=src,by=by)
# ================================================================ hangers: x of the rubber's middle, y, z of the rod hole, body face z, direction from the exhaust towards the bracket
BODY_F,BODY_R=-44.0,-34.0+ZU;HL=4.5;HT=1.9;ROD=.5
HANG=dict(pre=(21.0,166.7,-53.4,BODY_F,1),inlet=(26.3,RY+32.4,-42.3+ZU,BODY_R,1),tail_front=(-41.4,RY+32.2,-42.3+ZU,BODY_R,-1),tail_rear=(-41.4,RY+44.6,-42.3+ZU,BODY_R,-1))
def rod_end(k):
    """stop collar and knob on the exhaust's own rod"""
    x,y,z,_,s=HANG[k];f=x-s*HT/2;b=x+s*HT/2
    return [rev([(0,0),(.78,0),(.78,.18),(.6,.32),(0,.32)],(f,y,z),(-s,0,0),12),rev([(0,0),(ROD,0),(.74,.12),(.74,.38),(.4,.85),(0,.85)],(b,y,z),(s,0,0),12)]
def rod_tip(k):x,y,z,_,s=HANG[k];return A(x+s*(HT/2+.2),y,z)
def hanger(k):
    x,y,z,_,s=HANG[k];o=A(x-HT/2,y,z)
    P=lambda pts,h,x0,b=0:prism(pts,h,A(x0,y,z),(1,0,0),(0,0,1),b)
    g=P(disc_outline([(0,0,1.6),(HL,0,1.6)],16),HT,o[0],.14)
    waist=[P(disc_outline([(HL/2-.75,q*2.15,.85),(HL/2+.75,q*2.15,.85)],12),HT+1,o[0]-.5) for q in(-1,1)]
    win=[P(disc_outline([(HL/2-.62,q*.52,.24),(HL/2+.62,q*.52,.24)],10),HT+1,o[0]-.5) for q in(-1,1)]
    g=cut(g,waist+win+[X(x-2,x+2,y,z+h,ROD,14) for h in(0,HL)]+[rev([(0,-.01),(ROD+.16,-.01),(ROD-.01,.16),(0,.16)],(x+q*HT/2,y,z+h),(-q,0,0),14) for q in(-1,1) for h in(0,HL)])
    return paint(g,'bushrub')
def bracket(k):
    """pressed angle: foot flat on the body with one bolt, leg down, pin welded in the leg and pointing back through the rubber"""
    x,y,z,b,s=HANG[k];zp=z+HL;t=.28;f=x+s*(HT/2+.22);L=lambda pts,h,p,d,u:prism(pts,h,p,d,u)
    leg=L(disc_outline([(0,0,1.0),(b-zp-.6,-.9,.5),(b-zp-.6,.9,.5)],14),t,A(f,y,zp),(s,0,0),(0,0,1))
    bx=f+s*2.1;foot=L(disc_outline([(.25,-1.15,.25),(.25,1.15,.25),(2.1,0,1.25)],14),t,A(f,y,b),(0,0,-1),(s,0,0))
    w=[hull(ball((f+s*.14,y+q*.8,b-1.5),.13,6),ball((f+s*1.0,y+q*.8,b-.16),.13,6),ball((f+s*.14,y+q*.8,b-.16),.13,6)) for q in(-1,1)]
    e=x-s*HT/2;pin=[X(f+s*.25,e-s*.1,y,zp,ROD,16),rev([(0,0),(ROD,0),(.72,.12),(.72,.34),(.4,.75),(0,.75)],(e,y,zp),(-s,0,0),12),rev([(0,0),(.74,0),(.74,.16),(0,.16)],(x+s*(HT/2),y,zp),(s,0,0),12)]
    fr=[r for r in[X(f+s*t-s*.1,f+s*t+s*.12,y,zp,.62,16)]]
    g=[paint(union([leg,foot,*w,*pin]),'exh_bracket'),paint(union(fr),'exh_weld'),bolt((bx,y,b-t),(0,0,-1),.62),paint(Zr(b-t-.05,b+1.0,bx,y,.4,14),'zinc')]
    u=('exhaust_hangers','exhaust_hanger_brackets');joint(f'{u[1]}.{k}_body','rear_body',u[1],'face',(bx,y,b),(0,0,-1),2.5,'estimate','itself')
    joint(f'{u[0]}.{k}_bracket',u[1],u[0],'plug',(x,y,zp),(-s,0,0),1.0,'estimate','itself')
    joint(f'{u[0]}.{k}_rod','presilencer' if k=='pre' else 'muffler',u[0],'plug',(x,y,z),(s,0,0),1.0,'manual 535976730' if k=='pre' else 'manual 395605569','itself');return union(g)
make('exhaust_hangers',union([hanger(k) for k in HANG]).simplify(.02),'bushrub',C,MT);make('exhaust_hanger_brackets',union([bracket(k) for k in HANG]).simplify(.025),'exh_bracket',C,MT)
# ================================================================ presilencer
a,b,BR=E['pre'];a,b=A(*a),A(*b);BR=BR-.02;ax=unit(b-a);bL=np.linalg.norm(b-a)
q0=CF+CD*.3;p1=way([q0,CF+CD*10.5,a-ax*17.5,a+ax*1],[13,17],7,(0,2.8,-1))
s=arc(p1);r1=2.35+(PR-2.35)*np.clip((s-3.4)/2.6,0,1)
i=np.searchsorted(s,[3.4,6.0]);p1=np.insert(p1,i,[[np.interp(x,s,p1[:,k]) for k in range(3)] for x in(3.4,6.0)],axis=0);s=arc(p1);r1=2.35+(PR-2.35)*np.clip((s-3.4)/2.6,0,1)
aft=E['after'];p2=way([b-ax*1,A(aft[0][0]-.9,aft[0][1]-4,aft[0][2]),A(*aft[1]),A(aft[2][0]-.4,RY+3.5,aft[2][2]),F2-D2*7.0-A(0,0,.5),F2-D2*.3],[40,60,30,10.5],7,(1,-.4))
prof=[(PR+.02,0),(PR+.14,.05),(PR+.14,1.5),(3.5,2.2),(5.0,4.3),(5.6,5.1),(5.84,5.75),(BR,5.8),(BR,6.35),(5.82,6.5),(5.82,20.7),(BR,20.85),(BR,21.4),(5.84,21.45),(5.6,21.9),(4.7,23.4),(4.42,24.0),(4.36,24.3),(4.36,27.0),(4.52,27.15),(4.52,27.6),(3.4,29.9),(PR+.14,30.6),(PR+.14,bL-.05),(PR+.02,bL)]
can=rev([(0,0)]+dense(prof)+[(0,bL)],a,ax,44)
long=hull(*[rod(a+ax*h+A(0,0,1)*5.78+A(q,0,0),a+ax*h+A(0,0,1)*5.92+A(q,0,0),.12,8) for h in(6.7,20.5) for q in(-.45,.45)])        # lock seam of the shell, on top
g=[tinted(p1,r1,(.9,-.9)),tinted(p2,PR,(1.0,-.8)),can,long,bead(a-ax*.04,ax,PR+.09,.24),bead(b+ax*.04,ax,PR+.09,.24)]
g.append(flange([(0,0,2.95),(CP,0,1.12),(-CP,0,1.12)],CT,CF,CD,CS,(-CP,CP)));g.append(bead(CF+CD*(CT+.08),CD,2.4,.22))
g.append(flange([(0,0,3.7),(P2,0,1.25),(-P2,0,1.25)],T2,F2,-D2,S2,(-P2,P2)));g.append(bead(F2-D2*(T2+.08),D2,PR+.05,.23))
# hanger rod: laid over the pipe behind the body, out to the driver's side; a short stay from below carries its end
hx,hy,hz,_,_=HANG['pre'];c=A(*[np.interp(hy,p2[:4,1],p2[:4,k]) for k in range(3)]);K=PR+ROD-.12;tip=rod_tip('pre')
g+=[wire([c+A(-K,0,-.4),c+A(-K*.98,0,K*.98),c+A(K*.75,0,K*.98),A(c[0]+6.6,hy,hz),tip],[2.2,1.6,3.0,2.5]),wire([c+A(PR+.34,-3.6,-.3),c+A(PR+.36,-1.2,-.3),A(hx-3.4,hy-.72,hz-.7),A(hx-1.3,hy-.3,hz-.3)],[2.0,3.0],.42),dab(c+A(PR+.12,-3.5,.12),c+A(PR+.12,-1.3,.12),.2),dab(c+A(PR+.05,-3.5,-.72),c+A(PR+.05,-1.3,-.72),.2)]
g+=rod_end('pre')
g+=[dab(c+A(math.cos(t)*(PR+.05),q*.5,math.sin(t)*(PR+.05)),c+A(math.cos(t2)*(PR+.05),q*.5,math.sin(t2)*(PR+.05)),.2) for q in(-1,1) for t,t2 in((1.35,1.7),(1.7,2.05))]
# small folded hook on the front pipe, as drawn
j=int(np.argmin(abs(p1[:,1]-(a[1]-11))));o=A(*[np.interp(a[1]-11,p1[:,1],p1[:,k]) for k in range(3)]);u=unit((.5,0,.87));w=unit(np.cross(u,ax));st=lambda pts:union([hull(*[rod(o+u*h+w*x-ax*.75,o+u*h+w*x+ax*.75,.13,6) for h,x in(p,q)]) for p,q in zip(pts[:-1],pts[1:])])
g.append(st([(PR+.02,1.0),(PR+.1,0),(PR+1.7,-.2),(PR+1.95,-.6),(PR+1.9,-1.5),(PR+1.4,-1.75)]));g.append(dab(o+u*(PR+.05)+w*.25-ax*.7,o+u*(PR+.05)+w*.25+ax*.7,.16))
cu=[paint(rod(CF-CD,CF+CD*7,2.15,22),'exh_in'),paint(rod(CF-CD,CF+CD*.3,2.62,40),'exh_flange'),paint(run(np.r_[p2[arc(p2)>arc(p2)[-1]-7.5],[F2+D2]],PR-.17,22),'exh_in')]      # the bore follows the bend
pre=make('presilencer',cut(union(g),cu).simplify(.012),'exh_steel',C,MT);slice_long(pre,(1,),2.8)
# ================================================================ main silencer: oval drum across the car
ca,cb,(hy_,hz_)=E['can'];CY,CZ=ca[1],ca[2];X0,X1=ca[0],cb[0];NN=48;th=np.arange(NN)*2*math.pi/NN;ee=2/2.35
def oval(x,o,sh=0):
    c,s_=np.cos(th),np.sin(th);return np.c_[np.full(NN,x),CY+(hy_+o)*np.sign(c)*abs(c)**ee,CZ+(hz_+o)*np.sign(s_)*abs(s_)**ee]
SK=-.38                                                                   # skin lies .38 inside the rolled edges
half=lambda x,s:[(x-s*.62,-5.2),(x-s*.70,-3.2),(x-s*.96,-1.4),(x-s*.80,-.72),(x-s*.10,-.55),(x,-.28),(x-s*.16,0),(x-s*.88,0),(x-s*1.02,SK)]
rib=lambda x:[(x+.7,SK),(x+.25,SK+.17),(x-.25,SK+.17),(x-.7,SK)]
seq=half(X0,1)+rib(X0-5.5)+rib(X0-8.0)+rib(X1+8.0)+rib(X1+5.5)+half(X1,-1)[::-1]
drum=paint(loft([oval(x,o) for x,o in dense(seq)]),'exh_can')
yz=lambda t,o:oval(0,o)[int(round(t/360*NN))%NN][1:]
sy,sz=yz(70,SK);n_=unit((0,sy-CY,(sz-CZ)*1.7));tt=A(0,n_[2],-n_[1])
seam=paint(hull(*[rod(A(x,sy,sz)+tt*q-n_*.1,A(x,sy,sz)+tt*q+n_*.12,.12,8) for x in(X0-1.2,X1+1.2) for q in(-.5,.5)]),'exh_can')
IN=A(X0-1,CY+4.0,-43.2+ZU);OUT=A(X1+1,CY+3.4,-47.0+ZU)
fx=lambda x,s:x-s*.72                                                      # flat of the end caps
def capribs(x,s,L):return paint(union([hull(*[ball((fx(x,s)-s*.12,y,z),.42,10) for y,z in q]) for q in L]),'exh_can')
g=[drum,seam,capribs(X0,1,[((CY-5.4,-47.2+ZU),(CY+5.6,-47.2+ZU)),((CY-.9,-39.2+ZU),(CY-.9,-44.6+ZU))]),capribs(X1,-1,[((CY-5.8,-49.0+ZU),(CY-.6,-49.0+ZU)),((CY-1.6,-40.2+ZU),(CY-1.6,-46.6+ZU))])]
# inlet: flange, outboard and up in one double bend, back into the driver's end
c1=C1;pi_=way([F2+D2*.4,c1,A(X0+9.4,IN[1],IN[2]),IN],[5.6,5.6],9,(.5,-1.6))
g+=[tinted(pi_,PR,(.8,-1.7)),flange([(0,0,3.65),(P2,0,1.2),(-P2,0,1.2)],T2,F2,D2,S2,(-P2,P2)),bead(F2+D2*(T2+.08),D2,PR+.05,.23),bead((fx(X0,1)+.05,*IN[1:]),(1,0,0),PR+.05,.2),rev([(PR-.3,0),(PR+.42,0),(PR+.42,.25),(PR-.3,.3)],(fx(X0,1)-.1,*IN[1:]),(1,0,0),28)]
# tail pipe and polished tip
TR=2.6;tp=A(*E['tip']);pt=way([OUT,A(tp[0],OUT[1],OUT[2]),tp-unit(tp-A(tp[0],OUT[1],OUT[2]))*9.0],[8.8],8,(1.6,-5))
td=unit(tp-A(tp[0],OUT[1],OUT[2]));TL=15.0;t0=tp-td*TL
g+=[tinted(pt,TR,(1.7,-6.0)),bead((fx(X1,-1)-.05,*OUT[1:]),(1,0,0),TR+.05,.2),rev([(TR-.3,0),(TR+.42,0),(TR+.42,.25),(TR-.3,.3)],(fx(X1,-1)+.1,*OUT[1:]),(-1,0,0),28)]
tube_=rev(dense([(TR-.05,0),(TR+.12,0),(TR+.12,1.0),(TR+.2,1.3),(3.45,2.5),(3.68,2.95),(3.72,3.3),(3.72,TL-.5),(3.75,TL-.35),(3.75,TL-.12),(3.66,TL),(3.52,TL),(3.44,TL-.12),(3.44,3.4),(3.2,2.8),(TR-.05,2.2)]),t0,td,40)
g+=[paint(tube_,'chrome'),bead(t0-td*.03,td,TR+.06,.22)]
# hanger rods with their weld runs
xi,yi,zi,_,_=HANG['inlet'];f=fx(X0,1)
strip=hull(*[rod((f-.4,yi,z),(f+.32,yi,z),.7,16) for z in(zi+.1,zi-6.0)])
g+=[strip,X(f-.3,rod_tip('inlet')[0],yi,zi,ROD,14),*rod_end('inlet'),bead((f+.36,yi,zi),(1,0,0),ROD+.02,.13,18,5,0,6)]+[dab((f+.05,yi+q*.72,zi-5.6),(f+.05,yi+q*.72,zi-.6),.17) for q in(-1,1)]
fp=fx(X1,-1)
for k,(y,z) in dict(tail_front=(CY-5.0,-47.6+ZU),tail_rear=(CY+.1,-39.9+ZU)).items():
    x,yy,zz,_,_=HANG[k];v=unit((0,yy-y,zz-z));e=A(fp-.35,y,z);q=e+v*3.0;w_=A(fp-2.0,yy,zz)
    if k=='tail_rear':q=e+v*1.6
    g+=[wire([e,q,w_+A(-.9,0,0),rod_tip(k)],[.9,1.3])]+rod_end(k)
    g+=[dab(A(fp-.02,*(e+np.cross((1,0,0),v)*o_*.46)[1:]),A(fp-.02,*(e+v*1.5+np.cross((1,0,0),v)*o_*.46)[1:]),.19) for o_ in(-1,1)]
L=arc(pt);keep=L>L[-1]-14;cu=[paint(rod(F2-D2,F2+D2*5.5,PR-.17,22),'exh_in'),paint(rod(F2-D2,F2+D2*.35,3.2,44),'exh_flange'),paint(run(np.r_[pt[keep],[tp+td]],TR-.16,24),'exh_in')]
body=cut(union(g),cu).simplify(.01);mu=make('muffler',body,'exh_steel',C,MT);slice_long(mu,(0,1,2));slice_long(pre,(1,),2.8)
# ================================================================ gaskets, studs, nuts
def ring(p,d,ri,ro,t):
    k=(ro-ri)/6;return rev([(ri,0),(ro,0),(ro,t-.03),(ro-.03,t),(ro-2*k,t),(ro-2.4*k,t-.05),(ri+2.4*k,t-.05),(ri+2*k,t),(ri,t)],p,d,32)
make('exhaust_gaskets',paint(union([ring(CF,CD,2.15,2.62,.3),ring(F2,D2,PR-.15,3.2,.35)]),'exh_gasket'),'exh_gasket',C,MT)
st=[]
for p,d,s,h,t0_,t1_ in((CF,CD,CS,CP,CT,CT),(F2,D2,S2,P2,T2,T2)):
    for q in(-1,1):
        w=p+s*q*h;st+=[paint(union([rod(w-d*(t0_+.28),w-d*t0_,.72,20,.72),rod(w-d*(t0_+.02),w+d*(t1_+.3),.5,18)]),'steel'),paint(union([rod(w+d*(t1_-.02),w+d*(t1_+.14),1.1,22),rod(w+d*(t1_+.13),w+d*(t1_+.27),1.08,22,.86),rod(w+d*(t1_+.12),w+d*(t1_+.98),.81,6),rod(w+d*(t1_+.98),w+d*(t1_+1.09),.81,6,.66)]),'zinc'),thread(w+d*(t1_+.98),w+d*(t1_+1.95),.5,.19,'steel',12)]
make('exhaust_nuts',union(st).simplify(.02),'zinc',C,MT)
joint('presilencer.catalytic_converter','catalytic_converter','presilencer','face',CF,CD,5.8,'manual 395605569',['exhaust_nuts']);joint('muffler.presilencer','presilencer','muffler','face',F2,D2,7.3,'manual 395605569',['exhaust_nuts'])
joint('exhaust_gaskets.front','presilencer','exhaust_gaskets','plug',CF+CD*.3,-CD,5.2,'manual 395605569','itself');joint('exhaust_gaskets.rear','muffler','exhaust_gaskets','plug',F2+D2*.35,-D2,6.4,'manual 395605569','itself')
joint('exhaust_nuts.front','catalytic_converter','exhaust_nuts','thread',CF+CS*CP,CD,1.0,'manual 395605569','itself');joint('exhaust_nuts.rear','presilencer','exhaust_nuts','thread',F2+S2*P2,D2,1.0,'manual 395605569','itself')
json.dump(JO,open(ROOT+'/../joints2/exh.json','w'),indent=1);save('exh')
