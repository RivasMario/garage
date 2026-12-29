"""Parking brake: lever assembly, 2 bolts, leather boot. Released position. Everything hangs on the joints in anchors.json and out/parking_brake.r2.json.
Round 2: bolted to the flat tunnel shoulder beside the lever, pressed bracket climbs from there to the lever plane; the boot spreads into a skirt inside the carpet opening"""
from cab import *
A.update(json.load(open(C+'/out/parking_brake.r2.json')))
# turning axis of the lever (from the scan, 1.5 further inboard than in round 2: the console wall is at x 7.2..8.9)
REL=math.radians(12);O=V((11.8-1.5,161,-29.5));Xs=V((.99863,.05234,0)).normalized();Up=V((0,0,1));Fh=Xs.cross(Up)*1;Fh=Fh if Fh.y<0 else -Fh
F=Fh*math.cos(REL)+Up*math.sin(REL);U_=Up*math.cos(REL)-Fh*math.sin(REL)
def L(s,h,x=0):return O+F*s+U_*h+Xs*x          # moves with the lever
def S(d,z,x=0):return O+Fh*d+Up*z+Xs*x         # stands still
ZM=at('trim.hbrake').z;FL=-5.55;FB=-3.5             # foot of the ratchet plate; level where the boot turns from tube to skirt (both from the axis)
xc=lambda y:O.x+(O.y-y)*Xs.y/Xs.x                 # lever plane at y
S0=(at('trim.hbrake_boot')-O).dot(F)           # rear face of the grip ring
mat('gripleather',(19,19,20),.31,0,'rubber',.22,uvs=1.0);mat('lace',(132,66,52),.62);mat('thread',(17,17,18),.7);mat('gloss',(14,14,15),.2);mat('btn',(196,197,200),.2,1);mat('cuff',(30,30,31),.36);mat('bootleather',(31,31,32),.47,0,'rubber',.4,uvs=1.0)
def rn(o,bevel=None):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def grid(n,R,m,uv,flip=False,close=False):
    a=len(R);b=len(R[0]);vs=[v for r in R for v in r];fs=[(i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j) for i in range(a-1) for j in range(b-1)]
    if flip:fs=[f[::-1] for f in fs]
    return obj(n,vs,fs,m,uv=[q for r in uv for q in r])
def plate(n,pts,x0,x1,fn,m,bev=.04):
    """flat plate: outline in (a,b) of frame fn, thickness from x0 to x1"""
    k=len(pts);vs=[fn(p[0],p[1],x) for x in(x0,x1) for p in pts];fs=[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    o=rn(obj(n,vs,fs,m));return fin(o,bev,1,ang=50) if bev else (sm(o),o)[1]
def weld(o):
    """close the seam of a rolled-up grid; texture places stay per corner"""
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-3);bm.to_mesh(o.data);bm.free()
def boolcut(o,cs):
    for c in cs:
        rn(c);q=o.modifiers.new('b','BOOLEAN');q.operation='DIFFERENCE';q.object=c;q.solver='EXACT'
    app(o);[bpy.data.objects.remove(c) for c in cs];sm(o,35);return o
def cyl(p,d,r,a,b,seg=20):return rn(lathe('c',[(0,a),(r,a),(r,b),(0,b)],p,d,'zinc',seg))
def pill(n,ps,r,m,seg=6,flat=1):
    """thread stitch: round, both ends diving into the leather; ps dense"""
    N=len(ps)-1;return tube(n,ps,lambda s,Ln:r*max(.3,min(1,.35+s/r*.65,.35+(Ln-s)/r*.65)),m,seg,raw=True,cap=False)

# ---------- grip: leather sleeve round the lever, seam on top
G0,G1=S0+.42,23.75
def Rg(s):
    t=(s-G0)/(G1-G0);r=1.60+.10*math.sin(math.pi*min(1,t*.95+.03))**1.2+.03*t
    e=min(s-G0,G1-s);return r-(.1*(1-max(0,e)/.22)**2 if e<.22 else 0)
def gp(s,a,dr=0):return L(s,math.cos(a)*(Rg(s)+dr),math.sin(a)*(Rg(s)+dr)*.97)
aa=[];n=22
for i in range(n+1):
    u=i/n;aa.append(math.pi*(.22*u+.78*u*u))
ang=[-a for a in aa[:0:-1]]+aa
ss=[G0,G0+.05,G0+.11,G0+.22]+[G0+.22+(G1-G0-.44)*i/22 for i in range(1,23)]+[G1-.11,G1-.05,G1]
def groove(a,s):
    e=abs(a)*1.68;f=min(1,(s-G0)/.3,(G1-s)/.3);return f*(-.075*math.exp(-(e/.055)**2)+.03*math.exp(-((e-.16)/.09)**2)-.02*math.exp(-((e-.52)/.08)**2))
k=MATS['gripleather']['uvs'];grip=grid('grip',[[gp(s,a,groove(a,s)) for a in ang] for s in ss],'gripleather',[[(a*1.68*k,s*k) for a in ang] for s in ss],True)
weld(grip);parts=[grip]
nl=27;a0=G0+.42;pitch=(G1-.55-a0)/(nl-1)
for i in range(nl):
    for sg in(-1,1):
        ps=[]
        for j in range(6):
            u=j/5;e=.56*u;lift=.035*math.sin(math.pi*min(1,u*1.0+.12))**.6 if u<.88 else .0
            ps.append(gp(a0+i*pitch-.15+.2*u,sg*e/1.68,lift-(.09*max(0,u-.82)/.18)-(.045 if j==0 else 0)))
        parts.append(pill('lace',ps,.1,'lace',5))
for s,q in((G1-.3,1),(G0+.17,-1)):   # end knots
    parts.append(pill('lace',[gp(s,x/1.68,.03*(1-(abs(x)/.34)**2)-.03) for x in np.linspace(-.34,.34,7)],.1,'lace',7))
# end cap with lip, button
c0=L(0,0)
parts.append(lathe('cap',[(1.2,G1-.25),(1.56,G1-.05),(1.6,G1+.0),(1.75,G1+.03),(1.81,G1+.08),(1.83,G1+.15),(1.81,G1+.22),(1.74,G1+.28),(1.5,G1+.32),(1.32,G1+.42),(1.2,G1+.46),(1.09,G1+.44),(1.05,G1+.38),(1.05,G1-.1),(.9,G1-.1)],c0,F,'gloss',44))
b1=G1+1.95
parts.append(lathe('btn',[(1.0,G1-.12),(1.0,b1-.62),(.985,b1-.36),(.97,b1-.3),(.9,b1-.12),(.82,b1-.045),(.72,b1-.01),(.4,b1+.012),(0,b1+.02)],c0,F,'btn',40))
# ring at the rear end of the grip
parts.append(lathe('ring',[(.9,S0),(1.62,S0),(1.7,S0+.04),(1.735,S0+.12),(1.74,S0+.22),(1.70,S0+.32),(1.60,S0+.38),(1.48,G0+.06),(1.2,G0+.1)],c0,F,'gloss',44))

# ---------- lever arm: pressed channel open below, half round tube further on
def chan(w,ht,hb,r,t):
    """closed outline of an upside-down U: half width w, top ht, bottom hb"""
    def side(w,ht,r):return [(-w,hb)]+[(-w+r-r*math.cos(q),ht-r+r*math.sin(q)) for q in np.linspace(0,math.pi/2,6)]+[(w-r+r*math.sin(q),ht-r+r*math.cos(q)) for q in np.linspace(0,math.pi/2,6)]+[(w,hb)]
    a=side(w,ht,r);b=side(w-t,ht-t,max(.05,r-t));return a+b[::-1]
st=[(-1.42,.78,.45,-.3),(-1.36,.78,.66,-.52),(-1.2,.78,.87,-.78),(-.95,.78,1.02,-.96),(-.5,.78,1.14,-1.1),(.5,.78,1.18,-1.15),(1.5,.78,1.15,-1.05),(3,.8,1.1,-.9),(5,.84,1.06,-.8),(7,.9,1.02,-.78),(8.6,.98,1.0,-.8),(10,1.02,1.0,-.85),(12.6,1.02,1.0,-.85)]
vs=[];fs=[]
for s,w,ht,hb in st:
    q=chan(w,ht,hb,.45,.16);N=len(q);vs+=[L(s,h,x) for x,h in q]
for i in range(len(st)-1):fs+=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for j in range(N)]
h=N//2
for b in(0,(len(st)-1)*N):fs+=[(b+j,b+j+1,b+N-2-j,b+N-1-j) for j in range(h-1)]
arm=rn(obj('arm',vs,fs,'metalblk'));arm=fin(arm,.03,1,ang=60);parts.append(arm)
parts.append(lathe('core',[(0,9.2),(.8,9.2),(.86,9.3),(.86,S0+.3)],c0,F,'metalblk',20))      # tube the grip is pressed on, welded into the channel
# crank ear below the axis: carries the yoke
EA=(-.35,-2.05);ex=S(*EA)
def tan_ear(c0_,r0,c1,r1,n=9):
    d=V((c1[0]-c0_[0],c1[1]-c0_[1]));a=math.atan2(d.y,d.x);b=math.acos((r0-r1)/d.length)
    return [(c0_[0]+r0*math.cos(q),c0_[1]+r0*math.sin(q)) for q in np.linspace(a+b,a+2*math.pi-b,n)]+[(c1[0]+r1*math.cos(q),c1[1]+r1*math.sin(q)) for q in np.linspace(a-b,a+b,n)]
for sg in(-1,1):parts.append(plate('ear',tan_ear((0,-.1),.78,EA,.55),sg*.76,sg*.6,S,'metalblk',.03))
# ---------- axis pin
parts.append(lathe('pin',[(0,-1.12),(.3,-1.12),(.38,-1.06),(.42,-1.0),(.42,-.8),(.62,-.8),(.62,-.74),(.4,-.72),(.4,.72),(.62,.74),(.62,.8),(.42,.8),(.42,1.0),(.36,1.08),(.24,1.1),(.2,1.05),(0,1.05)],O,Xs,'steel',28))
# ---------- ratchet plate, welded upright on the base
RT=4.25;pts=[];A0,A1=math.radians(-27),math.radians(14);nt=13
for i in range(nt):
    a=A0+(A1-A0)*i/nt;b=A0+(A1-A0)*(i+1)/nt
    pts+=[(RT*math.cos(a),RT*math.sin(a)),((RT-.2)*math.cos(a+(b-a)*.12),(RT-.2)*math.sin(a+(b-a)*.12))]
pts.append((RT*math.cos(A1),RT*math.sin(A1)))
arc=lambda cx,cz,r,a,b,n:[(cx+r*math.cos(math.radians(q)),cz+r*math.sin(math.radians(q))) for q in np.linspace(a,b,n)]
top=[(3.3,1.0),(2.2,.95)]+arc(0,0,.95,60,180,9)+[(-1.05,-1.2),(-1.1,-2.6),(-1.15,-3.6),(-1.2,FL+.25),(-.95,FL)]
low=[(4.65,FL),(4.9,FL+.25),(4.95,-4.4),(4.85,-3.5),(4.3,-2.2)]
sec=plate('sector',pts+top+low,-.17,.17,S,'zinc',.0)
sec=boolcut(sec,[cyl(S(1.9,-1.55),Xs,.55,-1,1,20),cyl(S(3.6,-2.9),Xs,.3,-1,1,16)]);sec=fin(sec,.03,1,ang=50);parts.append(sec)
# ---------- pressed bracket: base on the shoulder, bend over the carpet edge, cheek, joggle to the lever plane where the ratchet plate is welded on
th=.24;j=at('trim.hbrake');W_,Ln=A['trim.hbrake']['size'];bj=[at('trim.hbrake_bolts.'+q) for q in 'fr'];XO=j.x+W_/2;YF,YR=j.y-Ln/2,j.y+Ln/2
def fillet(P,R,n=5):
    """polyline with round corners; returns points"""
    o=[V(P[0])]
    for i in range(1,len(P)-1):
        a,b,c=V(P[i-1]),V(P[i]),V(P[i+1]);u=(a-b).normalized();w=(c-b).normalized();an=u.angle(w);t=R[i-1]/math.tan(an/2);t=min(t,(a-b).length*.49,(c-b).length*.49);r=t*math.tan(an/2);m=b+(u+w).normalized()*(r/math.sin(an/2))
        p,q=b+u*t-m,b+w*t-m
        p_=p.normalized();q_=q.normalized();rr_=p.length
        for k_ in range(n+1):o.append(m+p_.slerp(q_,k_/n)*rr_)
    o.append(V(P[-1]));return o
def prof(y,k_=3):
    zc=ZM+th/2;x1=xc(y)+.17+th/2
    return fillet([(XO-th/2,0,zc+.5),(XO-th/2,0,zc),(14.72,0,zc),(13.3,0,-40.45),(13.15,0,-39.5),(11.5,0,-37.85),(11.47,0,-36.3),(x1,0,-35.2),(x1,0,-33.0)],[.35,.55,.5,.4,.4,.6,.6],k_)
def fill(P0,mx):
    """share of extra points per piece, the same for every y"""
    return [max(1,math.ceil((b-a).length/mx)) for a,b in zip(P0,P0[1:])]
cnt=fill(prof(j.y),.5)
def dense(P0):
    o=[]
    for (a,b),k_ in zip(zip(P0,P0[1:]),cnt):o+=[a.lerp(b,i/k_) for i in range(k_)]
    return o+[P0[-1]]
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def yr(q):
    """front and rear end of the sheet at a place of the profile"""
    if q.x>13.9:
        e=max(0,1.3-(XO-q.x));c_=1.3-math.sqrt(max(0,1.3**2-e*e));return YF+c_,YR-c_
    t=sst(-41.2,-36.0,q.z);return YF+t*1.75,YR-sst(-41.9,-39.2,q.z)*2.6      # rear edge cut back: the cable passes there, in front of the seat's hinge cover
N1=20;mid_=dense(prof(j.y));Rws=[]
fl_=[(-.20,.62),(-.19,.36),(-.15,.13),(-.07,.02)]
for si in range(len(mid_)):
    a_,b_=yr(mid_[si]);ys=[(a_-d,n_) for d,n_ in((-q[0]-.2,q[1]) for q in fl_)]+[(a_+.2+(b_-a_-.4)*i/N1,0) for i in range(N1+1)]+[(b_+d,n_) for d,n_ in((-q[0]-.2,q[1]) for q in fl_[::-1])]
    row=[]
    for y,nn in ys:
        P1=dense(prof(y));p=P1[si];t=P1[min(si+1,len(P1)-1)]-P1[max(0,si-1)];n_=V((-t.z,0,t.x)).normalized()      # down under the base, inboard on the cheek
        w=sst(-38.0,-37.3,p.z)*(1-.45*sst(-37.2,-36.4,p.z))*(1-sst(-36.6,-35.3,p.z));bead=0
        for yb_ in(157.55,161.15):bead+=.26*math.exp(-((y-yb_)/.36)**4)*sst(-38.1,-37.4,p.z)*(1-sst(-36.0,-35.5,p.z))
        bead-=.13*math.exp(-((y-j.y)/1.15)**6)*sst(15.6,16.2,p.x)*(1-sst(18.6,19.1,p.x))                             # raised field between the bolts
        q=p+n_*(nn*w+bead) if p.x<13.9 else p+n_*bead;row.append((V((q.x,y,q.z)),n_))
    Rws.append(row)
a_=np.array([[tuple(p) for p,_ in r] for r in Rws]);nr_=np.cross(np.gradient(a_,axis=0),np.gradient(a_,axis=1));nr_/=np.linalg.norm(nr_,axis=2,keepdims=True)
na,nb=a_.shape[:2];vs=[V(q) for sg in(1,-1) for q in (a_+nr_*sg*th/2).reshape(-1,3)];ix=lambda s_,i,k_:s_*na*nb+i*nb+k_
fs=[(ix(s_,i,k_),ix(s_,i,k_+1),ix(s_,i+1,k_+1),ix(s_,i+1,k_)) for s_ in(0,1) for i in range(na-1) for k_ in range(nb-1)]
bd=[(0,k_) for k_ in range(nb)]+[(i,nb-1) for i in range(1,na)]+[(na-1,k_) for k_ in range(nb-2,-1,-1)]+[(i,0) for i in range(na-2,0,-1)]
fs+=[(ix(0,*p),ix(0,*q),ix(1,*q),ix(1,*p)) for p,q in zip(bd,bd[1:]+bd[:1])]
brk=rn(obj('bracket',vs,fs,'zinc'))
brk=boolcut(brk,[cyl(b,Up,.45,-.5,1,20) for b in bj]+[cyl(V((11.47,159.35,-36.95)),V((1,0,0)),.6,-.8,.8,28)]);brk=fin(brk,.035,1,ang=55);parts.append(brk)
# weld seams along the upper edge of the bracket on the ratchet plate, and at both ends of the lap
def onp(y,z,off):return V((xc(y),y,z))+Xs*off
for y0,y1 in((156.6,158.2),(160.0,161.6)):
    parts.append(tube('weld',[onp(y0+(y1-y0)*i/9,-32.99,.24) for i in range(10)],lambda s,l:.13+.018*math.sin(s*14),'zinc',8,step=.12))
# ---------- grommet in the hole of the shoulder, nozzle set forward so that it stays inside the carpet opening
HB=at('trim.hbrake_cable');rh=A['trim.hbrake_cable']['size']/2
parts.append(lathe('grom',[(0,-.34),(rh+.12,-.34),(rh+.2,-.26),(rh+.12,-.16),(rh-.03,-.13),(rh-.03,-.0),(rh+.34,.0),(rh+.36,.04),(rh+.3,.1),(rh-.1,.13),(0,.14)],HB,Up,'rubber',28))
NZ=V((HB.x,HB.y-.86,HB.z));nd=V((-.35,-.05,1)).normalized()
parts.append(lathe('noz',[(.5,.0),(.44,.16),(.36,.26),(.36,.34),(.40,.37),(.40,.45),(.34,.5),(.34,.62),(.27,.68),(.15,.68)],NZ,nd,'rubber',22))
# ---------- pawl with its pin, rod to the button, return spring
tip=((RT-.1)*math.cos(math.radians(-25.5)),(RT-.1)*math.sin(math.radians(-25.5)))
PV=L(5.6,-.15)-O;pv=(PV.dot(Fh),PV.z)
pw=[(tip[0]-.02,tip[1]+.02),(tip[0]+.35,tip[1]-.24),(tip[0]+.8,tip[1]-.1),(pv[0]+.42,pv[1]-.5)]+arc(pv[0],pv[1],.5,-40,150,8)+[(pv[0]-.42,pv[1]-.5),(tip[0]+.42,tip[1]+.5)]
parts.append(plate('pawl',pw,-.2,.2,S,'steel',.04))
parts.append(lathe('ppin',[(0,-1.0),(.2,-1.0),(.24,-.95),(.24,.95),(.2,1.0),(0,1.0)],L(5.6,-.15),Xs,'steel',16))
parts.append(tube('rod',[L(5.75,.22),L(6.6,.3),L(8,.1),L(9.4,0)],.13,'steel',10,step=.6))
# ---------- equalizer yoke, adjuster and start of the cable
yk=EA;q0=S(*yk)
parts.append(lathe('ypin',[(0,-1.12),(.36,-1.12),(.4,-1.08),(.4,-.99),(.26,-.97),(.26,1.05),(.2,1.12),(0,1.12)],q0,Xs,'steel',18))
yo=[(yk[0]+.5*math.cos(q),yk[1]+.5*math.sin(q)) for q in np.linspace(-math.pi/2,math.pi/2,9)]+[(yk[0]-1.7,yk[1]+.5),(yk[0]-1.7,yk[1]-.5)]
for sg in(-1,1):parts.append(plate('yoke',yo,sg*.91,sg*.79,S,'zinc',.03))
yb=box('yoke',S(yk[0]-1.68,yk[1]),(1.82,.22,1.0),'zinc',.05,Matrix((Xs,-Fh,Up)).transposed(),1);parts.append(yb)
rr=S(yk[0]-1.6,yk[1]);bk=-Fh
parts.append(nut('nut',rr+bk*.05,bk,.85,.42,'zinc'));parts.append(lathe('stud',[(0,0),(.26,0),(.26,.95),(.2,1.0),(0,1.0)],rr,bk,'steel',14))
parts.append(nut('nut',rr+bk*.47,bk,.8,.25,'steel'))
ce=rr+bk*.95
cw=[ce-bk*.2,ce+bk*.35+Up*-.05,V((10.25,165.35,-33.0)),V((10.5,165.6,-35.1)),V((11.15,165.0,-37.0)),V((12.05,164.05,-38.38)),V((12.95,164.5,-39.72)),V((13.55,165.2,-40.6)),V((14.1,165.8,-41.2)),V((15.2,166.7,-41.38)),V((16.7,167.55,-41.42)),NZ+nd*.75+V((-.12,0,-.03)),NZ+nd*.2]
cp_=spline(cw,.18);parts.append(tube('cable',cp_[:9],.12,'steel',8,raw=True));parts.append(tube('casing',cp_[8::2]+[cp_[-1]],.17,'loom',8,raw=True))
d_=(cp_[10]-cp_[7]).normalized();parts.append(lathe('ferr',[(.13,-.1),(.27,-.1),(.29,-.06),(.29,.3),(.24,.34),(.24,.8),(.17,.86)],cp_[8],d_,'zinc',16))
import collections;tc=collections.Counter()
for q in parts:q.data.calc_loop_triangles();tc[q.name.split('.')[0]]+=len(q.data.loop_triangles)
print(tc)
lever=join('trim_hbrake',parts)
# ---------- bolts
bs=[]
for b in bj:
    z=b+Up*th;assert abs(b.z-ZM)<1e-3;bs.append(bolt(z,Up,1.0,'zinc',.62,1.3));bs.append(lathe('sh',[(.4,.05),(.4,-th-1.0),(.33,-th-1.1),(0,-th-1.1)],z,Up,'zinc',18))
bolts=join('trim_hbrake_bolts',bs)

# ---------- boot: crown line and throat line in the plane of the lever, rings between them
def ls(s,h):p=L(s,h)-O;return (p.dot(Fh),p.z)
rc=1.63
CY=[126,132,138,150,153,156,159,162,165,168,171];CW=([9.43,8.08,7.72,7.69,7.71,7.88,8.25,8.86,9.57,10.07,10.41],[8.43,7.22,7.04,7.06,7.07,7.23,7.62,8.30,8.98,9.19,9.26])      # console wall (x) at z -37 and -27, measured on dash_console
def cwall(y,z):
    t=np.clip((np.asarray(z)+37)/10,0,1);return np.interp(y,CY,CW[0])*(1-t)+np.interp(y,CY,CW[1])*t
def offwall(a,gap=.36,r=.2):
    """the leather stays clear of the console"""
    d=cwall(a[...,1],a[...,2])+gap-a[...,0];a[...,0]=a[...,0]+(np.sqrt(d*d+r*r)+d)/2*(d>-1.5);return a
Tp=spline([V((*q,0)) for q in[ls(S0,rc),ls(S0-.9,rc+.02),ls(8.2,1.82),ls(4.4,2.02),(.7,2.12),(-2.2,1.45),(-4.5,.0),(-5.65,-1.7),(-5.95,-2.7),(-6.0,FB+.03)]],.05)
Bp=spline([V((*q,0)) for q in[ls(S0,-rc),ls(S0-.9,-rc-.02),(9.75,.1),(8.75,-.85),(8.3,-1.9),(8.16,-2.8),(8.15,FB+.03)]],.05)
def par(P,ts):
    l=[0]
    for a,b in zip(P,P[1:]):l.append(l[-1]+(b-a).length)
    o=[]
    for t in ts:
        q=t*l[-1];i=min(len(P)-2,max(0,int(np.searchsorted(l,q))-1));o.append(P[i].lerp(P[i+1],(q-l[i])/max(1e-9,l[i+1]-l[i])))
    return o
def ring(T,B,w,e,frac,n0=160):
    """half ring from crown to throat, points at given shares of its length: (side offset, place along T-B)"""
    c=[];mid=(T+B)/2;hv=(T-B)/2
    for i in range(n0+1):
        a=math.pi*i/n0;ca,sa=math.cos(a),math.sin(a);c.append((w*sa**(2/e) if sa>0 else 0,math.copysign(abs(ca)**(2/e),ca)))
    H_=hv.length;l=[0]
    for a,b in zip(c,c[1:]):l.append(l[-1]+math.hypot(a[0]-b[0],(a[1]-b[1])*H_))
    X=np.interp([f*l[-1] for f in frac],l,[q[0] for q in c]);Yy=np.interp([f*l[-1] for f in frac],l,[q[1] for q in c]);return X,Yy,mid,hv,l[-1]
def boot(nr,nh,off,detail):
    ts=[0]+[ (i/nr)**1.0 for i in range(1,nr+1)];T=par(Tp,ts);B=par(Bp,ts);R=[];UV=[];EE=[];k=MATS['bootleather']['uvs'];Lr=0
    for i,t in enumerate(ts):
        w=rc+(.1*min(1,t/.35)+.1*max(0,(t-.4)/.6)) ;e=2+.8*min(1,max(0,(t-.12)/.6))+1.2*max(0,(t-.7)/.3)
        fr=[u-.72*math.sin(2*math.pi*u)/(2*math.pi) for u in np.linspace(0,1,nh+1)];X,Yy,mid,hv,hl=ring(T[i],B[i],w-off,e,fr)
        hu=hv.normalized()*(hv.length-off);row=[];uv=[];ee=[]
        if i:Lr+=(T[i]-T[i-1]).length
        full=[(-X[j],Yy[j],-fr[j]*hl) for j in range(nh,0,-1)]+[(X[j],Yy[j],fr[j]*hl) for j in range(nh+1)]
        for x,y,ar in full:
            q=mid+hu*y;row.append(S(q.x,q.y,x));uv.append((ar*k,Lr*k));ee.append((ar,(1-y)/2))
        R.append(row);UV.append(uv);EE.append(ee)
    a=np.array([[tuple(p) for p in r] for r in R]);nrm=np.cross(np.gradient(a,axis=0),np.gradient(a,axis=1));nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)+1e-9
    ctr=a.mean(1,keepdims=True)
    if (nrm*(a-ctr)).sum()<0:nrm=-nrm
    if detail:
        for i,t in enumerate(ts):
            sf=min(1,t/.03);bf=min(1,(1-t)/.12)
            for jn in range(a.shape[1]):
                ar,dn=EE[i][jn];e=abs(ar);d=sf*(-.07*math.exp(-(e/.06)**2)+.045*math.exp(-((e-.24)/.17)**4))
                p=V(a[i][jn]);side=(1 if ar>0 else -1)*(1-min(1,max(0,(dn-.55)/.45))**2*(3-2*min(1,max(0,(dn-.55)/.45))))
                # leather bunches where the throat turns down, and hangs in soft folds along the sides
                fold=dn**1.6*math.sin(t*math.pi)**.8
                ph=27*t+4.5*dn+1.3*side+2.2*noise.noise(V((t*5,dn*2,side*4)));d+=.075*fold*(math.sin(ph)+.35*math.sin(1.9*ph+1))*min(1,max(0,(dn-.18)/.3))*(1-t)**.6*(1-.45*max(0,dn-.8)/.2);d=max(d,-.05) if dn>.3 else d
                d+=.05*bf*sf*min(1,e/1.2)*noise.noise(p*.42+V((3*side,1,2)))*1.6
                d+=-.05*bf*math.exp(-((t-.62-.18*dn)/.05)**2)*min(1,max(0,(e-1.2)/1.5))
                a[i][jn]+=nrm[i][jn]*d
            if t>.965:
                pass
        hem=[(0,.0),(.35,.055)]
    return a,UV,EE,ts,nrm
a,UV,EE,ts,nrm=boot(36,26,0,True);NH=26;kb=MATS['bootleather']['uvs']
def squeeze(a):
    """the seat stands close on the outboard side: the leather is flattened there"""
    x,y=a[...,0],a[...,1];SX=12.45-.5*np.exp(-((y-160)/2.6)**4);w=np.clip((y-149.9)/2.6,0,1);w=w*w*(3-2*w);r=.28;c=(np.sqrt((x-SX)**2+r*r)+(x-SX))/2;a[...,0]=x-w*c;return a
a=offwall(squeeze(a))
TP=[(0,-38.1),(7.5,-38.2),(9.6,-38.5),(11.6,-39.3),(13,-41.2),(14.2,-42.6)]      # tunnel section, ROUND2.md
def ctop(x,t=.95):
    """top of the carpet on the tunnel"""
    q=[];P_=[V((*p,0)) for p in TP]
    for i in range(len(P_)-1):
        d=(P_[i+1]-P_[i]).normalized();n_=V((-d.y,d.x,0));q+=[P_[i]+n_*t,P_[i+1]+n_*t]
    q.sort(key=lambda p:p.x);return float(np.interp(x,[p.x for p in q],[p.y for p in q]))
CTX,CTZ=[8,8.5,9.5,10.5,11,11.5,12,12.5,13,13.5,14],[-37.4,-37.49,-37.69,-37.92,-38.08,-38.33,-38.65,-39.12,-39.68,-40.2,-40.7]      # carpet top as measured outside the opening
zrest=lambda x:(1-sst(13.2,14.0,x))*(np.interp(x,CTX,CTZ)-.02+.07*sst(10.8,11.6,x))+sst(13.2,14.0,x)*(ZM+.0)
def zsk(x):                                                                         # height of the skirt over bracket, bolts and carpet
    if x<13.6:return max(ctop(x)+.3,np.interp(x,[11.0,11.62,13.15,13.5],[-37.75,-37.6,-39.2,-40.55]),-40.66)       # over the climbing step of the bracket
    return -40.66-.54*sst(13.3,14.9,x)
def loop(P,rad):return fillet(P,rad,6)
def samp(P,u):
    l=np.r_[0,np.cumsum([(b-c).length for b,c in zip(P,P[1:])])];return np.stack([np.interp(np.asarray(u)*l[-1],l,[p[c] for p in P]) for c in range(2)],1)
last=a[-1].copy();o_=at('trim.hbrake_opening');OW,OL=A['trim.hbrake_opening']['size'];mg=.16
X1,Y0_,Y1_=o_.x+OW/2-mg,o_.y-OL/2+mg,o_.y+OL/2-mg
crw,thr=last[NH],last[0]                                                            # rear and front end of the tube
rE,fE=(crw[0],crw[1]+.75,0),(thr[0],thr[1]-.95,0)
hout=loop([rE,(13.3,Y1_-.1,0),(14.2,Y1_,0),(X1,Y1_,0),(X1,Y0_,0),(14.2,Y0_,0),(13.3,Y0_+.35,0),fE],[1,1,1.35,1.35,1,1])
qa=lambda E,y1:[V((8.3+(E[0]-8.3)*(1-math.sin(q)),y1+(E[1]-y1)*math.cos(q),0)) for q in np.linspace(0,math.pi/2,16)]      # quarter ellipses beside the console wall
hin=qa(rE,164.6)+qa(fE,154.9)[::-1]
uu=np.linspace(0,1,NH+1);
def dens(P,cs):
    """places along P, closer together at the points cs"""
    n_=600;q=samp(P,np.linspace(0,1,n_));w=1+sum(2.6*np.exp(-((np.hypot(q[:,0]-c[0],q[:,1]-c[1]))/1.1)**2) for c in cs);c=np.r_[0,np.cumsum((w[1:]+w[:-1])/2)];return np.interp(uu*c[-1],c,np.linspace(0,1,n_))
for p in hin:p.x=max(p.x,float(cwall(p.y,-37.5))+.4)
ho=samp(hout,dens(hout,[(X1-.3,Y1_-.3),(X1-.3,Y0_+.3),(12.0,Y1_-.2),(12.3,Y0_+.7)]));hi=samp(hin,uu)
s0=1 if last[NH+NH//2][0]>last[NH//2][0] else -1                                    # which half of the row is outboard
col=lambda jn:(abs(jn-NH),(jn-NH)*s0>0)
hem=np.array([(ho if col(jn)[1] else hi)[col(jn)[0]] for jn in range(2*NH+1)])
wall=last[:,:2].copy();ext=[];NA,NB=11,13;prev=a[-2]
for i in range(1,NA+1):
    u=i/NA;r=[]
    for jn in range(2*NH+1):
        zk=zsk(wall[jn,0])+.2*(1-sst(13.0,13.5,wall[jn,0]));z=last[jn,2]+(zk-last[jn,2])*u;w=wall[jn]+(hem[jn]-wall[jn])*.10*u**3;r.append((w[0],w[1],z))
    ext.append(r)
for i in range(1,NB+1):
    u=(i/NB)**.9;r=[]
    for jn in range(2*NH+1):
        w=wall[jn]+(hem[jn]-wall[jn])*(.10+.90*u);x=w[0];r.append((w[0],w[1],zsk(x)+.2*(1-u)**6*(1-sst(13.0,13.5,x))))
    ext.append(r)
for q in(.3,.65,1.0):
    ext.append([(hem[jn,0],hem[jn,1],zsk(hem[jn,0])*(1-q)+zrest(hem[jn,0])*q) for jn in range(2*NH+1)])
ext=np.array(ext);wk=np.array([sst(8.6,9.6,x)*(1-sst(13.4,14.2,x)) for x in hem[:,0]])[None,:,None]      # where the hem climbs from the opening onto the tunnel: long soft line
def soft(k_,ax):
    for it in range(k_):
        q=np.concatenate([ext[-3:,-2:-1],ext[-3:],ext[-3:,1:2]],1);ext[-3:,:,ax]+=(wk*.5*((q[:,:-2]+q[:,2:])/2-ext[-3:]))[:,:,ax]
soft(8,slice(0,2))
for q_,i in((.3,-3),(.65,-2),(1.0,-1)):ext[i,:,2]=[zsk(x)*(1-q_)+zrest(x)*q_ for x in ext[i,:,0]]
g=np.concatenate([a[-3:],ext]);n0=3
for it in range(14):                                                               # cloth: even out, ends held
    h_=g.copy();h_[1:-1]=.5*g[1:-1]+.25*(g[:-2]+g[2:]);lr=np.concatenate([h_[:,-2:-1],h_,h_[:,1:2]],1);h_=.6*h_+.2*(lr[:,:-2]+lr[:,2:]);g[n0:-3]=h_[n0:-3]
def norms(g):
    e_=np.concatenate([g[:,-2:-1],g,g[:,1:2]],1);n_=np.cross(np.gradient(g,axis=0),(e_[:,2:]-e_[:,:-2])/2);return n_/(np.linalg.norm(n_,axis=2,keepdims=True)+1e-9)
gn=norms(g)
if (gn[n0]*(g[n0]-g[n0].mean(0))).sum()<0:gn=-gn
g0=g.copy()
for i in range(n0,len(g)-1):
    v=(i-n0+1)/(len(g)-n0-1)
    for jn in range(2*NH+1):
        k_,out=col(jn);e=k_/NH;p=V(g0[i,jn]);nz=noise.noise(V((p.x*.55,p.y*.33,p.z*.4+7)));sk=sst(13.7,15,p.x)
        env=math.sin(math.pi*min(1,v*1.02))**.8;fr=math.exp(-((e-.93)/.13)**2)+.8*math.exp(-((e-.08)/.07)**2)
        d=env*(.07*nz+.03*fr*math.sin(p.z*3.1+9*e+2*nz))
        if sk>0:                                                                    # skirt: shallow folds, always below the seat
            d=d*(1-sk)+sk*env*(-.10+.13*math.sin(p.y*1.15+.55*p.x+2.5*nz)*min(1,(20.6-p.x)/2)+.06*nz)
        g[i,jn]+=gn[i,jn]*d
def clear(g):
    """nothing above the skirt line outside x 13.6: there stands the seat"""
    i_=np.arange(len(g))[:,None]>=n0;bad=i_&(g[...,0]>13.58)&(g[...,2]>-40.63);g=offwall(g,.33,.1)
    y_=np.maximum(0,np.abs(g[...,1]-160)-1.7);xm=11.82+.45*y_;zm=-38.17+.4*y_;b2=i_&(g[...,0]>xm)&(g[...,0]<13.6)&(g[...,2]>zm)      # bolt and strap of the buckle
    s2=b2&(g[...,0]-xm<g[...,2]-zm);g[...,0][s2]=xm[s2];g[...,2][b2&~s2]=zm[b2&~s2]
    lo_=np.interp(g[...,0],CTX,CTZ)+.13;b3=i_&(np.arange(len(g))[:,None]<len(g)-3)&(g[...,0]<13.55)&(g[...,2]<lo_);g[...,2][b3]=lo_[b3]*.7+.3*g[...,2][b3]      # never under the carpet
    ce_=np.interp(g[...,0],[12.0,12.3,12.6,12.8,13,13.6],[-37.9,-38.7,-39.09,-39.24,-39.31,-39.39])+np.interp(g[...,1],[163.2,163.9,164.5,165,166.6,167.2,168,169.5],[2.2,.7,.2,0,0,.3,1.4,3.3])-.2      # hinge cover of the seat
    b4=i_&(g[...,0]>11.98)&(g[...,0]<14.2)&(g[...,2]>ce_)&(g[...,1]>163.2);s4=b4&(g[...,0]-11.98<g[...,2]-ce_);g[...,0][s4]=11.98;g[...,2][b4&~s4]=ce_[b4&~s4]
    side_=bad&((g[...,0]-13.58)<(g[...,2]+40.63));g[...,0][side_]=13.58;g[...,2][bad&~side_]=-40.63;return g
g=clear(g)
for it in range(7):
    h_=g.copy();h_[1:-1]=.5*g[1:-1]+.25*(g[:-2]+g[2:]);lr=np.concatenate([h_[:,-2:-1],h_,h_[:,1:2]],1);h_=.6*h_+.2*(lr[:,:-2]+lr[:,2:]);g[n0+4:-3]=g[n0+4:-3]*.4+.6*h_[n0+4:-3];g=clear(g)
g[:,-1]=g[:,0];g[n0:]=offwall(g[n0:],.33,.1)
Lr=UV[-1][0][1]
for i in range(n0,len(g)):
    r=g[i];dl=np.linalg.norm(np.diff(r,axis=0),axis=1);ar=np.r_[0,np.cumsum(dl)];ar=ar-ar[NH];Lr+=np.linalg.norm(g[i]-g[i-1],axis=1).mean()*kb;UV.append([(q*kb,Lr) for q in ar]);EE.append([(q,EE[-1][jn][1]) for jn,q in enumerate(ar)])
NT_=len(a);a=np.concatenate([a,g[n0:]]);nrm=norms(a)
if (nrm[20]*(a[20]-a[20].mean(0))).sum()<0:nrm=-nrm
# the seam groove along the crown runs on down the back
for i in range(NT_,NT_+NA+2):
    f_=1-sst(NT_+NA-2,NT_+NA+2,i)
    for jn in range(2*NH+1):e=abs(EE[i][jn][0]);a[i][jn]+=nrm[i][jn]*f_*(-.07*math.exp(-(e/.06)**2)+.045*math.exp(-((e-.24)/.17)**4))
ts=list(range(len(a)))
def orient(o,g,sg):
    m_=o.data.polygons[(len(g[0])-1)*(len(g)//4)+(len(g[0])-1)//2];
    if (m_.normal.dot(m_.center-V(g[len(g)//4].mean(0))))*sg<0:o.data.flip_normals()
o1=grid('boot',[[V(p) for p in r] for r in a],'bootleather',UV);orient(o1,a,1)
KE=NT_+NA-3;ri=sorted({*range(0,KE,4),KE})     # the lining ends above the knee, below it nobody can look
ci=list(range(0,2*NH+1,2))
th_=.16-.08*(a[ri][:,ci][...,:1]<9.9);b=a[ri][:,ci]-nrm[ri][:,ci]*th_;
b[:,-1]=b[:,0];o2=grid('bootin',[[V(p) for p in r] for r in b],'bootleather',[[UV[i][c] for c in ci] for i in ri]);orient(o2,b,-1)
weld(o1);weld(o2)
bp=[o1,o2]
# rolled edges: cuff at the ring, hem on the tunnel
def edge(row,off,r,seg,step):
    P=[V(p) for p in row[::step]];n=len(P)-1 if (P[0]-P[-1]).length<1e-4 else len(P);P=P[:n];c=sum(P,V())/n;vs=[];fs=[]
    for i in range(n):
        t=(P[(i+1)%n]-P[i-1]).normalized();o_=(P[i]-c);o_=(o_-t*o_.dot(t)).normalized();up=t.cross(o_)
        for q in range(seg):
            g=2*math.pi*q/seg;vs.append(P[i]+off+(o_*(math.cos(g)-.75)+up*math.sin(g))*r)
    for i in range(n):
        for q in range(seg):fs.append((i*seg+q,i*seg+(q+1)%seg,((i+1)%n)*seg+(q+1)%seg,((i+1)%n)*seg+q))
    return rn(obj('edge',vs,fs,'bootleather'))
bp.append(edge(a[0],-F*.11,.11,6,1));bp.append(edge(a[-1],Up*.07,.09,5,1))
# stitches: two rows along the crown seam, one round the cuff
from mathutils.bvhtree import BVHTree
def surf(i,ar):
    """point and normal at ring place i (float) and signed distance ar from the crown"""
    i=max(0,min(len(ts)-1.001,i));k_=int(i);u=i-k_;o=[]
    for g in(k_,k_+1):
        x=[e[0] for e in EE[g]];o.append((np.array([np.interp(ar,x,a[g][:,c]) for c in range(3)]),np.array([np.interp(ar,x,nrm[g][:,c]) for c in range(3)])))
    return V(o[0][0]*(1-u)+o[1][0]*u),V(o[0][1]*(1-u)+o[1][1]*u).normalized()
def row(ar,i0,i1,pit,ln,r,fn=None):
    pts=[surf(i0+(i1-i0)*q/400,ar) for q in range(401)];l=[0]
    for p,q in zip(pts,pts[1:]):l.append(l[-1]+(p[0]-q[0]).length)
    n=int(l[-1]/pit);out=[]
    for s in range(n):
        ps=[]
        for u in np.linspace(0,1,3):
            d=s*pit+u*ln+.05;q=min(400,int(np.searchsorted(l,d)));p,nn=pts[q];ps.append(p+nn*(.014*math.sin(math.pi*u)-.008))
        out.append(pill('st',ps,r,'thread',4))
    return out
for sg in(-1,1):bp+=row(sg*.33,1.0,NT_+NA-3,.42,.30,.034)
for sg in(-1,1):
    P_=[surf(1.15,sg*x) for x in np.linspace(.5,4.3,200)]
    for s in range(9):
        ps=[P_[min(199,int((s*.42+u*.3)/3.8*199))] for u in np.linspace(0,1,3)];bp.append(pill('st',[p+n_*(.014*math.sin(math.pi*u)-.008) for (p,n_),u in zip(ps,np.linspace(0,1,3))],.034,'thread',4))
bt=join('trim_hbrake_boot',bp)
for o,p in((lever,O),(bolts,bj[0]),(bt,at('trim.hbrake_boot'))):
    o.data.transform(Matrix.Translation(-p));o.location=p
save([lever,bolts,bt],'parking_brake')
