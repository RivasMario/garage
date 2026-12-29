"""Floor jack (front and rear), jack stands and wheel chocks for the job "raise the car on stands".
Run: python3 model/x_jacking.py    opens work/solids.blend (materials only), writes work/x_jacking.blend and out/poses.json
Export: python3 model/export_area.py -- jacking - 48 0      Test: python3 model/test_jacking.py
World cm, x driver's side, y rearward, z up. The car stays, the ground goes down by LIFT."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json
# ================================================================== PLACES: change them here, everything follows
GROUND=-74.5                              # car on its wheels
LIFT=25.5                                 # so much lower is the ground when the car is up
FRONT_LIFT=(0,6.2,-60.4)                 # flat underside of the front crossmember
REAR_LIFT=(0,238.3,-57.05)                 # underside of the differential
STAND_X=70.3;STAND_Y=(95.0,193.9)         # seam under the sill: middle, and where the stands go (front, rear)
SEAM_Z=-61.0;SHOULDER_Z=-60.3;SEAM_T=.4   # lower edge of the seam; top of the rubber's shoulders (.3 under the sill); sheet thickness of the seam
WHEELS=dict(front=(70.75,17.7),rear=(72.0,244.2))    # middle of the tire: x, y
TIRE_R=29.8;AXLE_Z=-45.3
# ------------------------------------------------------------------ sizes of the jack
ARM=57.5                                  # arm: pivot to saddle pin
HP=7.5                                    # pivot above the ground
SAD=6.0                                   # saddle pin to the top of the pad
# trial places without touching this file: JACK_PLACES=file.json (same names) JACK_OUT=folder; the test obeys them too
if os.environ.get('JACK_PLACES'):globals().update(json.load(open(os.environ['JACK_PLACES'])))
OUTB=os.environ.get('JACK_OUT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work'
OUTP=os.environ.get('JACK_OUT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/out'
YK=(24.5,9.5);HANG=33                     # handle yoke: behind the pivot, above the ground; handle angle
# ==================================================================
def solve(p,sg):
    """sg = direction of the handle along y (+1 rear jack, -1 front jack). -> pivots and arm angles in both poses"""
    from math import asin,cos,degrees
    r={}
    for k,g in(('home',GROUND),('up',GROUND-LIFT)):
        a=asin((p[2]-SAD-g-HP)/ARM);r[k]=dict(pivot=(p[0],p[1]+sg*ARM*cos(a),g+HP),angle=degrees(a))
    return r
if __name__=='__main__':                  # the test only wants the numbers above
    from base import *
    import csg,manifold3d as m3
    from csg import M,rod,union,paint,rev,hull,ball,pipe,bolt as hbolt,cut as ccut
    from scipy.interpolate import PchipInterpolator as PC
B,K,R_,Z_,S_,Y_,W_='jk_blue','jk_black','jk_rubber','jk_zinc','jk_steel','jk_amber','jk_poly'
def mats():
    mat(B,(24,70,142),.36,.15,'cast',.10,uvs=.3,coat=.35);mat(Y_,(226,150,18),.40,.10,'cast',.12,uvs=.3,coat=.25)
    mat(K,(27,27,29),.48,.1,'cast',.15,uvs=.4);mat(R_,(30,30,31),.78,0,'rubber',.5,uvs=.25);mat(Z_,(190,186,170),.36,.85,'cast',.12,uvs=.6)
    mat(S_,(178,180,182),.26,.95);mat(W_,(58,58,60),.6,0,'cast',.15,uvs=.4)
# ---------------------------------------------------------------- solids with rounded edges
def fil(pts,n=5):
    """closed outline from (a, b, corner radius)"""
    o=[];N=len(pts)
    for i in range(N):
        p,q,s=(np.array(pts[(i+k)%N][:2],float) for k in(-1,0,1));r=pts[i][2] if len(pts[i])>2 else 0
        u=p-q;w=s-q;lu,lw=np.linalg.norm(u),np.linalg.norm(w);u/=lu;w/=lw;c=np.clip(u@w,-1,1);h=math.acos(c)/2
        if r<=0 or h>1.55:o.append(q);continue
        t=min(r/math.tan(h),.49*lu,.49*lw);r=t*math.tan(h);bi=(u+w)/np.linalg.norm(u+w);ce=q+bi*r/math.sin(h);a,b=q+u*t-ce,q+w*t-ce
        A=math.atan2(a[1],a[0]);D=(math.atan2(b[1],b[0])-A+math.pi)%(2*math.pi)-math.pi;k=max(1,int(round(n*abs(D)/1.57)))
        o+=[ce+r*np.array((math.cos(A+D*j/k),math.sin(A+D*j/k))) for j in range(k+1)]
    return ccw(np.array(o))
def ccw(p):
    p=np.array(p,float);p=p[np.linalg.norm(p-np.roll(p,1,0),axis=1)>1e-4];x,y=p.T;return p if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else p[::-1]
def circ(c,r,n=20,r2=None,rot=0):a=np.arange(n)*2*math.pi/n+rot;return np.c_[c[0]+r*np.cos(a),c[1]+(r2 or r)*np.sin(a)]
def oval(a,b,r,n=8):
    """stadium from a to b"""
    a,b=np.array(a,float),np.array(b,float);w=math.atan2(*(b-a)[::-1]);t=np.linspace(-math.pi/2,math.pi/2,n+1)
    return np.r_[b+r*np.c_[np.cos(t+w),np.sin(t+w)],a+r*np.c_[np.cos(t+w+math.pi),np.sin(t+w+math.pi)]]
def off(p,e):
    a=p-np.roll(p,1,0);b=np.roll(p,-1,0)-p;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
    na=np.c_[-a[:,1],a[:,0]];nb=np.c_[-b[:,1],b[:,0]];n=na+nb;n/=np.maximum(.3,np.linalg.norm(n,axis=1))[:,None];return p+n*e/np.maximum(.6,(n*na).sum(1))[:,None]
def mesh(v,f):
    g=M(m3.Mesh64(np.array(v,float),np.array(f).astype('uint64')));assert not g.is_empty(),g.status();return g if g.volume()>0 else M(m3.Mesh64(np.array(v,float),np.array(f)[:,::-1].astype('uint64')))
def tri(ls):return np.array(m3.triangulate([np.array(l) for l in ls]))
def plate(out,t,bev=.08,holes=(),seg=1,both=True):
    """flat outline (closed, may be hollow curved) t thick from z 0, edges rounded by bev; holes = outlines"""
    L=[ccw(out)]+[ccw(h)[::-1] for h in holes];q=[(bev*(1-math.sin(a)),bev*(1-math.cos(a))) for a in np.linspace(0,math.pi/2,seg+1)]
    lev=(q if both else [(0,0)])+[(i,t-z) for i,z in q[::-1]]
    v=[];f=[];idx=[]
    for i,z in lev:
        row=[]
        for l in L:o=off(l,i) if i else l;row.append(len(v));v+=[(*p,z) for p in o]
        idx.append(row)
    for a,b in zip(idx,idx[1:]):
        for l,s,e in zip(L,a,b):
            n=len(l)
            for j in range(n):k=(j+1)%n;f+=[(s+j,s+k,e+k),(s+j,e+k,e+j)]
    c=tri([off(l,lev[0][0]) if lev[0][0] else l for l in L]);f+=[tuple(x[::-1]) for x in c];c=tri([off(l,lev[-1][0]) if lev[-1][0] else l for l in L]);f+=[tuple(x+idx[-1][0]) for x in c]
    return mesh(v,f)
def fr(g,o,a,b):
    """put drawing plane (first, second axis, normal) at o with axes a, b"""
    a=np.array(a,float);b=np.array(b,float);a/=np.linalg.norm(a);b=b-a*(a@b);b/=np.linalg.norm(b);return g.transform(np.c_[a,b,np.cross(a,b),np.array(o,float)])
def side(g,x):
    """drawing plane (y, z), thickness towards +x, starting at x"""
    return fr(g,(x,0,0),(0,1,0),(0,0,1))
def both(g):return union([g,g.mirror((1,0,0))])
def rbox(lo,hi,r=.15,n=2):
    """box with rounded edges"""
    w=np.array(hi,float)-np.array(lo,float);p=lib.rrect(w[0],w[1],max(r*1.2,.05),max(1,n))
    return plate(p,w[2],r,seg=n).translate(tuple((np.array(lo,float)+np.array(hi,float))/2*(1,1,0)+np.array((0,0,lo[2]))))
def sweep(sec,path,up=(0,0,1),scale=None):
    """closed section (across, up) along a path; caps closed"""
    p=np.array(path,float);T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];s=ccw(sec);R=[]
    for i,(q,t) in enumerate(zip(p,T)):
        u=np.array(up,float);u-=t*(u@t);u/=np.linalg.norm(u);x=np.cross(t,u);R.append(q+s[:,:1]*x+s[:,1:]*u)
    return tube_rings(R,s)
def tube_rings(R,s):
    N,k=len(R),len(s);v=np.concatenate(R);f=[]
    for i in range(N-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k)]
    c=tri([s]);f+=[tuple(x[::-1]) for x in c]+[tuple(x+(N-1)*k) for x in c];return mesh(v,f)
def cyl(a,b,r,c=.08,n=24):
    """rod with chamfered ends"""
    L=float(np.linalg.norm(np.array(b,float)-np.array(a,float)));return rev([(0,0),(r-c,0),(r,c),(r,L-c),(r-c,L),(0,L)],a,np.array(b,float)-np.array(a,float),n)
def weld(ps,r=.24,step=.5,n=6,closed=False):
    """bead with ripples along points"""
    p=np.array(ps,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=max(4,int(d[-1]/step)*2);t=np.linspace(0,d[-1],k+1);q=np.c_[[np.interp(t,d,p[:,i]) for i in range(3)]].T
    return pipe(q,lambda u:r*(.86+.2*(int(round(u*k))%2))*(.55 if u in(0,1) and not closed else 1),n,raw=True)
def ringp(c,r,ax,a0=0,a1=360,n=28):
    """points on a circle round axis x, y or z"""
    a=np.radians(np.linspace(a0,a1,n));o=np.zeros((n,3));i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[ax];o[:,i]=r*np.cos(a);o[:,j]=r*np.sin(a);return o+np.array(c,float)
def coil(a,b,r,w,turns,n=6,per=12):
    a,b=np.array(a,float),np.array(b,float);F=csg.basis(b-a);k=int(turns*per);t=np.arange(k+1)/k;ph=t*turns*2*math.pi
    return pipe(a+t[:,None]*(b-a)+r*(np.cos(ph)[:,None]*F[:,0]+np.sin(ph)[:,None]*F[:,1]),w,n,raw=True)
def nutx(x,y,z,s,r=1.0,c=Z_):
    """hexagon nut with washer and shaft end on a side face"""
    d=(s,0,0);q=lambda h:(x+s*h,y,z);return union([paint(cyl(q(-.1),q(.22),r*1.35,.06,22),c),paint(union([rod(q(.1),q(r*.95),r,6),rod(q(r*.95),q(r*1.05),r,6,r*.85)]),c),paint(cyl(q(.1),q(r*1.35),r*.52,.1,14),S_)])
# ================================================================== floor jack. Drawn with y = distance behind the arm's pivot (saddle at -ARM), z above the ground; moved to the pivot at the end
U0=-ARM
AX=(U0-3.0,3.3)                           # front axle
def frame_():
    G=[];y,z=AX
    top=[(U0-5.6,4.0,2.4),(U0-3.6,5.75,2.2),(U0+3,6.0,5),(U0+9,7.1,6),(-12.6,7.1,6),(1.5,13.4,5),(19.5,13.4,5),(28.0,11.9,2.6)]
    bot=[(28.0,7.3,2.4),(22.5,5.6,4),(12,3.6,6),(3,1.5,6),(U0-3.2,1.3,2.4),(U0-5.6,2.4,1.6)]
    o=fil(top+bot,7)
    holes=[oval((-33.5,4.2),(-29.5,4.2),1.05),oval((-23.5,4.2),(-19.5,4.2),1.05),circ((-9.2,5.2),1.25,18),circ((8.0,8.6),.0001+1.3,18)]
    sp=[paint(side(plate(o,.55,.09,holes),7.0),B)]
    for h in holes[:3]:                                                                  # rolled rim of the pressed holes
        r=np.r_[h,h[:1]];sp.append(paint(pipe(np.c_[np.full(len(r),7.6),off(ccw(h),-.22)[list(range(len(h)))+[0]]],.2,6,raw=True),B))
    # pressed bead between the holes and along the middle
    for a,b in((-48.0,-40.0),):sp.append(paint(side(plate(oval((a,4.4),(b,4.4),.75),.28,.2,both=False),7.5),B))
    # folded upper edge
    i=[k for k in range(len(o)) if o[k][1]>5.9 and o[k][0]>U0+1.3 and not(o[k][0]>26 and o[k][1]<11.2)];P=o[i];P=P[np.argsort(P[:,0])];P=np.vstack([[U0+1.4,np.interp(U0+1.4,P[:,0],P[:,1])],P])
    L=fil([(0,-1.2,0),(.5,-1.2,0),(.5,-.5,.12),(1.55,-.5,.2),(1.55,0,.2),(0,0,.42)],4)
    fl=sweep(L,np.c_[np.full(len(P),7.03),P]);sp.append(paint(ccut(fl,[fr(plate([(7.56,U0),(9.5,U0),(9.5,U0+5.5),(8.2,U0+3.4),(7.56,U0+2.2)],4,.001),(0,0,4),(1,0,0),(0,1,0))]),B))
    # doubler round the pivot, welded on
    d=ccw(csg.disc_outline([(0,HP,3.3),(-5.6,5.6,1.3),(5.0,8.4,2.0)],36));sp+=[paint(side(plate(d,.5,.12),7.45),B)]
    w=off(d,-.05);sp.append(paint(weld(np.c_[np.full(len(w)+1,7.6),np.r_[w,w[:1]]],.2,.55,closed=True),B))
    sp+=[nutx(7.95,0,HP,1,1.55)]
    # wheels
    wh=rev([(0,-.2),(1.15,-.2),(1.15,.0),(2.25,.12),(2.45,-.05),(3.0,-.05),(3.3,.25),(3.3,3.35),(3.0,3.65),(2.5,3.65),(2.3,3.45),(2.2,2.7),(1.35,2.6),(1.25,3.75),(0,3.75)],(8.15,y,z),(1,0,0),32)
    sp+=[paint(wh,W_),paint(rev([(0,0),(1.0,0),(1.0,.35),(.8,.55),(0,.6)],(11.85,y,z),(1,0,0),20),Z_)]
    sp+=[paint(cyl((7.4,y,z),(8.05,y,z),1.7,.1,22),B)]
    # caster: bracket with two ribs, swivel, fork, wheel
    cx,cy=10.35,17.0;br=plate(fil([(7.3,13.4,.2),(7.3,20.6,.2),(11.2,20.0,1.6),(12.7,18.4,1.6),(12.7,15.6,1.6),(11.2,14.0,1.6)]),.45,.08).translate((0,0,6.35));sp.append(paint(br,B))
    for yy in(13.9,19.8):sp.append(paint(fr(plate(fil([(7.4,6.6,0),(11.2,6.6,.3),(11.0,7.0,.4),(8.0,9.4,.4),(7.4,9.4,0)],3),.4,.07),(0,yy+.2,0),(1,0,0),(0,0,1)),B))
    sp.append(paint(weld([(7.62,13.5,6.88),(7.62,20.5,6.88)],.2),B))
    sp.append(paint(rev([(0,5.2),(1.55,5.2),(1.9,5.45),(1.95,5.75),(1.8,5.95),(1.95,6.1),(1.95,6.4),(0,6.4)],(cx,cy,0),(0,0,1),26),Z_));sp.append(hbolt((cx,cy,6.8),(0,0,1),.75,mat=Z_))
    fk=fil([(-1.5,5.35,.3),(1.6,5.35,.6),(2.0,3.2,.8),(1.9,1.9,.75),(.6,1.7,.75),(-1.5,4.6,.5)],4)
    for xx in(-1.55,1.25):sp.append(paint(side(plate(fk,.3,.06),0).translate((cx+xx,cy,0)),Z_))
    sp.append(paint(rbox((cx-1.55,cy-1.4,5.05),(cx+1.55,cy+1.5,5.4),.08,1),Z_))
    wy=cy+1.2;sp.append(paint(rev([(0,-1.12),(.8,-1.12),(.85,-.9),(1.9,-.8),(2.05,-1.0),(2.3,-1.0),(2.5,-.8),(2.5,.8),(2.3,1.0),(2.05,1.0),(1.9,.8),(.85,.9),(.8,1.12),(0,1.12)],(cx,wy,2.5),(1,0,0),28),W_))
    sp+=[hbolt((cx+1.5,wy,2.5),(1,0,0),.55,mat=Z_),hbolt((cx-1.5,wy,2.5),(-1,0,0),.55,mat=Z_),paint(rod((cx-1.5,wy,2.5),(cx+1.5,wy,2.5),.4,12),Z_)]
    # carrying handle
    sp.append(paint(pipe([(7.3,2.6,10.2),(9.3,2.75,10.2),(10.35,3.9,10.2),(10.5,6,10.2),(10.5,9,10.2),(10.35,11.1,10.2),(9.3,12.25,10.2),(7.3,12.4,10.2)],.5,12,4),K))
    for yy in(2.6,12.4):sp.append(paint(weld(ringp((7.62,yy,10.2),.55,'x',n=14),.16,.4,closed=True),B))
    # bolts of the hydraulic unit and of the cross rods, yoke pin
    sp+=[hbolt((7.52,a,b),(1,0,0),.72,mat=Z_) for a,b in((15.6,7.7),(15.6,11.2),(21.0,8.2))]+[hbolt((7.52,a,2.7),(1,0,0),.6,mat=Z_) for a in(-36.4,-14.5)]
    sp.append(nutx(7.5,YK[0],YK[1],1,1.0))
    s=union(sp);G+=[s,s.mirror((1,0,0))]
    # cross parts
    G+=[paint(cyl((-7.2,y,z),(7.2,y,z),1.3,.05,22),B),paint(rod((-7.6,0,HP),(7.6,0,HP),1.5,28),S_)]
    G+=[paint(both(weld(ringp((6.95,y,z),1.36,'x',n=18),.17,.5,closed=True)),B)]
    G+=[paint(cyl((-7.1,a,2.7),(7.1,a,2.7),.75,.05,16),Z_) for a in(-36.4,-14.5)]
    # cover over the ram, screwed to the folded edges
    cv=fil([(-8.35,3.4,.7),(8.35,3.4,.7),(8.35,13.6,.7),(-8.35,13.6,.7)],3);G+=[paint(plate(cv,.3,.08,[oval((-3.8,5.6),(3.8,5.6),.55,6),oval((-3.8,7.6),(3.8,7.6),.55,6)]).translate((0,0,13.32)),B)]
    G+=[paint(plate(fil([(-5.4,9.4,.9),(5.4,9.4,.9),(5.4,12.6,.9),(-5.4,12.6,.9)],4),.25,.2,both=False).translate((0,0,13.58)),B)]
    G+=[hbolt((s*7.75,a,13.58),(0,0,1),.42,mat=Z_) for s in(1,-1) for a in(4.5,12.5)]
    G+=[paint(plate(fil([(-4.1,10.0,.25),(4.1,10.0,.25),(4.1,12.0,.25),(-4.1,12.0,.25)],3),.06,.02,both=False).translate((0,0,13.81)),Y_)]     # warning label without words
    tr=lambda e,z:plate(fil([(-3.6+e*1.7,10.22+e,.12),(-1.7-e*1.7,10.22+e,.12),(-2.65,11.82-e*1.9,.12)],2),.03,.005,both=False).translate((0,0,z))
    G+=[paint(tr(0,13.85),K),paint(tr(.17,13.87),Y_)]+[paint(M.cube((.14,.5,.03)).translate((-2.72,10.75,13.885)),K),paint(M.cube((.14,.13,.03)).translate((-2.72,10.52,13.885)),K)]
    G+=[paint(M.cube((w,.17,.03)).translate((-1.1,yy,13.85)),K) for w,yy in((4.6,11.4),(4.2,11.0),(4.7,10.6),(2.6,10.2))]
    # hydraulic unit: cast block, reservoir, ram, pump
    G+=[paint(rbox((-5.4,14.2,4.7),(5.4,20.6,11.3),.45,2),K),paint(both(rbox((5.0,14.4,6.6),(7.1,17,12.1),.25,1)),K),paint(both(rbox((5.0,19.8,7.2),(7.1,22.2,9.2),.25,1)),K)]
    res=[(0,0),(2.7,0),(3.15,.25),(3.35,.7),(3.35,1.0),(3.2,1.15),(3.2,8.2),(3.35,8.35),(3.35,9.9),(0,9.9)];G+=[paint(rev(res,(0,4.6,8.4),(0,1,0),36),K)]
    G+=[paint(rev([(0,0),(1.5,0),(1.85,.3),(1.85,10.5),(0,10.5)],(0,4.4,4.3),(0,1,0),26),K),paint(cyl((0,.75,4.15),(0,5,4.3),1.0,.12,20),S_)]
    G+=[paint(cyl((0,7.4,11.4),(0,7.4,12.0),.75,.12,16),R_)]
    G+=[hbolt((a,20.5,b),(0,1,0),.62,mat=Z_) for a in(-4.2,4.2) for b in(5.9,10.0)]
    G+=[paint(cyl((0,19.0,10.6),(0,19.0,12.0),1.35,.12,20),K),paint(cyl((0,19.0,11.5),(0,19.0,14.0),.6,.08,16),S_),paint(cyl((0,19.0,13.6),(0,19.0,14.0),1.15,.08,18),Z_),paint(coil((0,19,12.05),(0,19,13.65),.95,.14,3.5),S_)]
    G+=[paint(cyl((-2.6,20.4,6.6),(-2.6,21.4,6.6),.8,.1,6),Z_),paint(cyl((-2.6,21.2,6.6),(-2.6,22.6,6.6),.42,.08,12),Z_),paint(cyl((2.4,20.4,6.3),(2.4,21.1,6.3),.6,.08,6),Z_)]      # release valve, overload plug
    # handle yoke: hub, cheeks, socket with clamping screw, cam on the pump piston
    c,s=math.cos(math.radians(HANG)),math.sin(math.radians(HANG));D=np.array((0,c,s));O=np.array((0,YK[0],YK[1]));at=lambda t,x=0,n=0:tuple(O+D*t+np.array((x,-s*n,c*n)))
    G+=[paint(cyl((-6.95,YK[0],YK[1]),(6.95,YK[0],YK[1]),1.75,.15,26),K),paint(rod((-7.6,YK[0],YK[1]),(7.6,YK[0],YK[1]),.8,16),S_)]
    G+=[paint(hull(cyl((a,YK[0],YK[1]),(b,YK[0],YK[1]),1.7,.2,22),cyl(at(5.6,a*.62),at(5.6,b*.62),1.5,.2,18)),K) for a,b in((2.6,3.9),(-3.9,-2.6))]
    G+=[ccut(paint(rev([(0,1.2),(2.2,1.2),(2.4,1.5),(2.4,10.9),(2.65,11.1),(2.75,11.4),(2.75,12.8),(2.6,13.0),(0,13.0)],O,D,30),K),[rod(at(2.8),at(14),1.76,30),rod(at(12.85),at(13.1),1.76,30,1.95)])]
    G+=[paint(hull(cyl((-1.0,YK[0],YK[1]),(1.0,YK[0],YK[1]),1.6,.1,18),cyl((-1.0,19.9,14.6),(1.0,19.9,14.6),.75,.1,14)),K)]
    G+=[paint(cyl(at(9.3,2.0),at(9.3,3.3),.85,.1,6),K),paint(rod(at(9.3,2.2),at(9.3,4.9),.42,14),Z_),paint(cyl(at(9.3,4.7),at(9.3,5.5),1.05,.15,20),K)]
    G+=[paint(cyl(at(9.3,5.1)-0*D+np.array((0,-s*-1.0,c*-1.0))*1.6,at(9.3,5.1)+np.array((0,-s*1.0,c*1.0))*1.6,.35,.08,10),Z_)]
    return union(G)
TOPV=((-1,1.6),(1,1.75),(5,1.5),(8,.75),(11,-.12),(16,-.35),(40,-.45),(44,-.2),(48,.5),(52.5,1.05));BOTV=((-1,-1.8),(1,-2.0),(5,-2.9),(8,-3.6),(11,-3.95),(16,-4.1),(40,-3.75),(44,-3.35),(48,-2.55),(52.5,-1.3));WID=((-1,5.6),(5,5.6),(11,5.35),(46,3.5),(52.5,3.4))
def arm_():
    """drawn lying flat: pivot at 0, pin at y -ARM, z along it"""
    f=[PC(*zip(*q)) for q in(TOPV,BOTV,WID)];T=np.r_[.2,1.5,3,4.5,6,7.3,8.6,9.8,11,12.5,14.5,18,24,30,36,40,42,43.8,45.4,47,48.6,50.2,51.6,52.6];R=[];th=.5
    for t in T:
        a,b,w=(float(g(t)) for g in f);r=.75
        s=fil([(w,b,.12),(w,a,r),(-w,a,r),(-w,b,.12),(-w+th,b,.12),(-w+th,a-th,.35),(w-th,a-th,.35),(w-th,b,.12)],4);R.append(np.c_[s[:,0],np.full(len(s),-t),s[:,1]])
    G=[paint(tube_rings(R,np.c_[R[0][:,0],R[0][:,2]]),B)]
    # pressed bead in the upper face
    q=plate(oval((0,14.5),(0,38.5),1.7,8),.6,.14,both=False);sl=(-.45+.35)/24
    G[0]=ccut(G[0],[fr(plate(oval((-26.6+12,0),(-26.6-12,0),1.5,8),1,.001),(0,0,-.41-.16+.0),(0,1,.0042),(-1,0,0))])
    G+=[paint(fr(plate(oval((-26.6+11.2,0),(-26.6-11.2,0),.75,8),.42,.16,both=False),(0,0,-.41-.42),(0,1,.0042),(-1,0,0)),B)]
    # pivot tube, welded into the cheeks
    G+=[paint(cyl((-6.75,0,0),(6.75,0,0),2.2,.15,34),B)]
    for s_ in(1,-1):G.append(paint(weld(ringp((s_*5.62,0,0),2.25,'x',95,268,22),.2,.5),B))
    # gusset plates inside the channel
    for t in(9.5,41.5):
        a,b,w=(float(g(t)) for g in f);G.append(paint(rbox((-w+.2,-t-.2,b+.7),(w-.2,-t+.2,a-.2),.08,1),B))
    # fork at the tip
    e=ccw(csg.disc_outline([(-ARM,0,1.4),(-51,.05,1.0),(-46.5,-.9,1.0)],28));ea=union([paint(side(plate(e,1.0,.14),2.35),B),paint(cyl((3.2,-ARM,0),(3.65,-ARM,0),1.15,.1,20),B)])
    G+=[ea,ea.mirror((1,0,0)),paint(rod((-3.95,-ARM,0),(3.95,-ARM,0),.7,18),S_)]
    G+=[paint(cyl((s_*3.85,-ARM,0),(s_*4.2,-ARM,0),.98,.1,18),Z_) for s_ in(1,-1)]
    G+=[paint(rbox((-2.6,-52.4,-1.2),(2.6,-51.9,1.0),.08,1),B)]
    # lever under the pivot, pushed by the ram
    l=ccw(csg.disc_outline([(0,-.6,1.7),(-.35,-3.6,.95)],24))
    G+=[paint(both(side(plate(l,.7,.1),1.15)),B),paint(rod((-2.1,-.35,-3.6),(2.1,-.35,-3.6),.5,14),Z_)]+[paint(cyl((s_*1.8,-.35,-3.6),(s_*2.1,-.35,-3.6),.75,.07,14),Z_) for s_ in(1,-1)]
    # link rod that keeps the saddle level
    G+=[paint(rod((0,-1.7,-1.95),(0,-55.2,-1.95),.42,12),Z_),paint(cyl((-.9,-54.9,-1.95),(.9,-54.9,-1.95),.62,.06,12),Z_)]
    G+=[paint(both(side(plate(ccw(csg.disc_outline([(-ARM,-1.95,.85),(-54.9,-1.95,.6)],16)),.3,.05),.52)),Z_),paint(rod((-1.0,-ARM,-1.95),(1.0,-ARM,-1.95),.36,12),S_)]
    # grease nipple on the pivot tube
    G+=[paint(cyl((0,-1.0,1.8),(0,-1.55,2.65),.28,.05,8),Z_)]
    return union(G)
def saddle_():
    """origin on the pin, pad's top at SAD"""
    st=ccut(paint(union([fr(plate(fil([(-1.45,-1.35,1.3),(1.45,-1.35,1.3),(1.75,.6,1),(2.0,2.6,.1),(-2.0,2.6,.1),(-1.75,.6,1)],5),4.2,.15),(-2.1,0,0),(0,1,0),(0,0,1)),side(plate(ccw(csg.disc_outline([(0,-1.95,1.0),(0,-.6,1.2)],20)),.84,.08),-.42)]),Z_),[rod((-4,0,0),(4,0,0),.72,20)])
    cup=paint(rev([(0,1.9),(2.2,1.9),(2.45,2.15),(2.45,2.5),(2.75,2.8),(3.45,3.05),(3.68,3.35),(3.72,4.3),(3.6,4.42),(3.42,4.42),(3.36,4.3),(3.36,3.7),(0,3.7)],(0,0,0),(0,0,1),40),Z_)
    n=[rod((0,0,4.42),(4*math.cos(a),4*math.sin(a),4.42),.38,10) for a in np.radians([45,135,225,315])]
    cup=ccut(cup,n)
    pad=paint(rev([(0,3.6),(3.35,3.6),(3.35,4.5),(3.27,5.6),(3.12,5.9),(2.9,SAD),(0,SAD)],(0,0,0),(0,0,1),36),R_)
    bar=lambda c,ax:(lambda g:g if ax else g.rotate((0,0,90)))(M.cube((8,.34,.5)).translate((-4,c-.17,SAD-.28)))
    pad=ccut(pad,[paint(bar(c,a),R_) for a in(0,1) for c in(-2.0,-1.0,0,1.0,2.0)])
    return union([st,cup,pad])
def handle_():
    """along +y from the yoke's pin, turned to its angle at the end"""
    D=(0,1,0);G=[paint(rev([(0,3.4),(1.45,3.4),(1.65,3.6),(1.65,54),(1.5,54.2),(0,54.2)],(0,0,0),D,24),K)]
    G+=[paint(rev([(0,53),(1.35,53),(1.35,54.6),(1.62,55.4),(1.62,79),(0,79)],(0,0,0),D,24),K)]
    G+=[paint(rev([(1.5,49.2),(1.95,49.3),(2.05,49.5),(2.05,53.9),(1.95,54.1),(1.5,54.2)][:1]+[(1.95,49.3),(2.05,49.5),(2.05,53.9),(1.95,54.1),(1.5,54.2)],(0,0,0),D,26),K)]
    G+=[hbolt((0,51.6,2.0),(0,0,1),.55,mat=Z_),paint(cyl((0,51.6,-2.0),(0,51.6,-2.45),.6,.08,6),Z_),paint(cyl((1.55,57.2,0),(1.95,57.2,0),.42,.12,12),S_)]
    foam=[(0,20)]+[(2.0,20),(2.35,20.25)]+[(2.35,41.75),(2.0,42),(0,42)];G+=[paint(rev(foam,(0,0,0),D,24),R_)]
    g=[(0,78),(1.8,78),(2.15,78.3),(2.15,79.4)];y=79.6
    while y<98.4:g+=[(1.9,y),(1.9,y+.35),(2.12,y+.55),(2.12,y+1.05)];y+=1.25
    g+=[(2.15,y+.1),(2.3,y+.5),(2.3,y+1.3),(2.0,y+1.75),(1.2,y+1.95),(0,y+2.0)];G+=[paint(rev(g,(0,0,0),D,20),R_)]
    return union(G).rotate((HANG,0,0))
# ================================================================== jack stand: ground z 0, column on the z axis, lever to +x
SH=SEAM_Z-(GROUND-LIFT);SS=SHOULDER_Z-(GROUND-LIFT)
def stand_():
    G=[];w0=2.35                                                                        # housing half width
    hx=lib.rrect(2*w0,2*w0,.7,3);bore_=lib.rrect(3.5,3.1,.3,2)
    G+=[paint(plate(hx,14.2,.12,[bore_]).translate((0,0,11.6)),Y_),paint(plate(lib.rrect(2*w0+.9,2*w0+.9,.9,3),1.3,.15,[bore_]).translate((0,0,24.7)),Y_)]
    # legs of angle iron: corner outside
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        o=np.array((sx,sy,0))/2**.5;q=np.array((-sy*1.,sx,0))/2**.5;P=[(2.9,23.8),(3.15,22.2),(3.9,19.6),(6.0,14.8),(10.2,7.2),(13.6,1.1),(14.15,.1)];P=np.array(csg.spline([(a,b,0) for a,b in P],3))[:,:2]
        w=2.35;t=.38;L=fil([(0,0,.45),(w,-w,.12),(w-t*1.414,-w,.1),(0,-t*1.7,.2),(-w+t*1.414,-w,.1),(-w,-w,.12)],3)                             # corner out, section (across, out)
        path=[o*a+np.array((0,0,b)) for a,b in P];G.append(paint(ccut(sweep(L,path,up=o+np.array((0,0,.45))),[M.cube((60,60,5)).translate((-30,-30,-4.75))]),Y_));LEG=P
        G.append(paint(weld([o*(3.0-abs(k)*1.7)+q*k*1.7+np.array((0,0,23.75)) for k in(1,.5,0,-.5,-1)],.22,.45),Y_))
        c=o*13.0;fo=plate(fil([(-2.4,-2.1,.7),(2.4,-2.1,.7),(2.6,2.3,1.6),(-2.6,2.3,1.6)],4),.55,.14,seg=2);G.append(paint(fr(fo,c,q,o*-1*-1) if False else fr(fo,c,-q if np.cross(-q,o)[2]>0 else q,o),Y_))
        for k in(1,-1):G.append(paint(weld([o*(12.1)+q*k*.35+np.array((0,0,.62)),o*(10.7)+q*k*1.75+np.array((0,0,.62))],.24,.45),Y_))
    # brace frame: four flat bars on edge between the legs, and four pressed webs under the housing
    zz=6.2;LEG=np.array(LEG)
    for a in range(4):
        la=lambda q:float(np.interp(-q,-LEG[:,1],LEG[:,0]))/2**.5                            # face of the legs at height q
        t0,t1=la(zz-1.1),la(zz+1.1);up_=np.array((0,t1-t0,2.2));ln=np.linalg.norm(up_)
        g=[fr(plate(ccw([(-t0+.35,-ln/2),(t0-.35,-ln/2),(t1-.35,ln/2),(-t1+.35,ln/2)]),.4,.08),(0,(t0+t1)/2-.12,zz),(-1,0,0),up_).translate((0,0,0))]
        for k in(1,-1):g.append(weld([np.array((k*((t0+t1)/2-3.35),(t0+t1)/2-.14,zz))+up_/ln*e for e in(-1.15,0,1.15)],.2,.45))
        w=fil([(-1.95,12.1,0),(1.95,12.1,0),(2.2,15.6,.5),(4.9,11.0,.6),(4.4,10.1,.5),(1.7,11.3,1.2),(-1.7,11.3,1.2),(-4.4,10.1,.5),(-4.9,11.0,.6),(-2.2,15.6,.5)],3)
        g.append(fr(plate(w,.4,.07),(0,2.3,0),(-1,0,0),(0,0,1)));G.append(paint(union(g).rotate((0,0,90*a)),Y_))
    # column with teeth on the outboard side
    p=[(-1.55,8.6)];z=9.4
    p+=[(.95,8.6)]
    while z<33.2:p+=[(.95,z),(1.6,z+.12),(1.6,z+.42),(1.0,z+1.18)];z+=1.25
    p+=[(1.6,33.9),(1.6,36.1),(-1.55,36.1)]
    G.append(paint(fr(plate(ccw(p),2.7,.09),(0,1.35,0),(1,0,0),(0,0,1)),Z_));G.append(paint(rbox((-2.2,-1.7,8.2),(1.3,1.7,8.8),.12,1),Z_))
    # saddle: welded tray with turned-up sides, rubber block with the slot
    G.append(paint(fr(plate(fil([(-3.35,36.0,.5),(3.35,36.0,.5),(3.45,38.2,.12),(3.0,38.2,.12),(2.9,36.5,.3),(-2.9,36.5,.3),(-3.0,38.2,.12),(-3.45,38.2,.12)],4),9.4,.1),(0,4.7,0),(1,0,0),(0,0,1)),Y_))
    for s_ in(1,-1):G.append(paint(fr(plate(fil([(-2.4,36.15,.3),(2.4,36.15,.3),(1.5,33.2,.3),(-1.5,33.2,.3)],3),.4,.07),(0,s_*1.55+.2,0),(1,0,0),(0,0,1)),Y_));G.append(paint(weld([(-2.3,s_*1.85,35.95),(2.3,s_*1.85,35.95)],.22),Y_))
    h=.5;bl=fil([(-2.93,36.4,.1),(2.93,36.4,.1),(2.93,SS,.3),(h+.12,SS,0),(h,SS-.15,0),(h,SH,0),(-h,SH,0),(-h,SS-.15,0),(-h-.12,SS,0),(-2.93,SS,.3)],3)   # slot 1 cm wide: the seam is .5 at the edge and .9 above it
    bk=fr(plate(bl,9.0,.12),(0,4.5,0),(1,0,0),(0,0,1));gv=[paint(M.cube((2.0,.4,.3)).translate((s_*1.85-1.0,y-.2,SS-.16)),R_) for s_ in(1,-1) for y in(-3.2,-1.6,0,1.6,3.2)];G.append(paint(ccut(bk,gv),R_))
    # pawl with lever: two ears on the housing, the pawl reaches through a window to the teeth
    zp=21.4;win=M.cube((2.5,1.8,3.0)).translate((1.4,-.9,zp-2.1))
    G[0]=ccut(G[0],[win])
    for s_ in(1,-1):G.append(paint(fr(plate(ccw(csg.disc_outline([(4.1,zp,1.15),(2.3,zp+1.4,.5),(2.3,zp-1.9,.5)],20)),.45,.08),(0,s_*1.25+.225,0),(1,0,0),(0,0,1)),Y_))
    G+=[paint(rod((4.1,-1.9,zp),(4.1,1.9,zp),.5,14),Z_)]+[paint(cyl((4.1,s_*1.45,zp),(4.1,s_*1.95,zp),.8,.08,16),Z_) for s_ in(1,-1)]
    pw=fil([(4.6,zp+1.1,.6),(3.4,zp+1.0,.7),(1.75,zp-.55,.1),(1.35,zp-1.0,.05),(1.35,zp-1.3,.05),(2.4,zp-1.1,.3),(3.7,zp-1.0,.5),(5.0,zp-.6,.6)],3)
    G.append(paint(fr(plate(pw,1.6,.1),(0,.8,0),(1,0,0),(0,0,1)),K))
    lv=[(4.2,0,zp+.1),(6.0,0,zp+.1),(8.0,0,zp-.5),(11.0,0,zp-2.2),(14.0,0,zp-4.0)];G+=[paint(pipe(lv,.52,12,5),K),paint(rev([(0,0),(.7,0),(.95,.3),(1.0,2.2),(1.1,4.6),(.95,5.2),(0,5.4)],(11.6,0,zp-2.55),(3,0,-1.8),18),R_)]
    # locking pin with ring through the housing
    zl=17.0;G+=[paint(rod((-.3,-3.0,zl),(-.3,3.4,zl),.38,12),Z_),paint(cyl((-.3,-3.4,zl),(-.3,-2.4,zl),.7,.1,14),Z_),paint(pipe(ringp((-.3,-3.55,zl-1.15),1.15,'x',n=17),.12,6,raw=True),S_)]
    return union(G)
# ================================================================== wheel chocks: origin under the axle on the ground, the pair along y
def chock_():
    ha=AXLE_Z-GROUND;ph=math.radians(41);tr_=TIRE_R+.018;cy,cz=tr_*math.sin(ph),ha-tr_*math.cos(ph);RC=36.0;oy,oz=cy-RC*math.sin(ph),cz+RC*math.cos(ph)                # face: arc of radius RC that touches the tire at ph
    a0=math.acos((oz-1.1)/RC);a1=math.acos((oz-13.6)/RC);arc=[(oy+RC*math.sin(a),oz-RC*math.cos(a)) for a in np.linspace(a0,a1,16)]
    x0,xe=arc[0][0],arc[-1][0];back=xe+8.6
    prof_=[(x0+.5,0),(x0-.15,.45)]+arc+[(xe+.7,13.95),(xe+1.6,13.9),(xe+2.4,13.3),(back-.6,1.5),(back,.9),(back-.1,.25),(back-.5,0)]
    W=12.0;G=side(plate(prof_,W,.35,seg=2),-W/2)
    # recessed side pockets, leaving a border and slanting webs
    ins=shp(prof_).buffer(-1.35);webs=[]
    from shapely.geometry import LineString,Point
    from shapely.ops import unary_union
    hc=(xe-.1,8.3)
    webs=unary_union([LineString([hc,(x0+4,0)]).buffer(.42),LineString([hc,(xe-5.2,0)]).buffer(.42),LineString([hc,(xe+3,0)]).buffer(.42),Point(*hc).buffer(2.6)])
    pk=ins.difference(webs).buffer(-.35).buffer(.35);pk=[g for g in getattr(pk,'geoms',[pk]) if g.area>.8]
    cu=[]
    for g in pk:
        c=ccw(np.array(g.simplify(.02).exterior.coords)[:-1])
        cu+=[side(plate(c,3,.001),W/2-1.0),side(plate(c,3,.001),-W/2+1.0-3)]
    cu.append(rod((-9,*hc),(9,*hc),1.55,22))                                              # carrying hole, for a hand hook or a rope
    cu.append(M.cube((20,back,.4)).translate((-10,x0+2.0,-.001)) if False else union([rod((-9,y,-.18),(9,y,-.18),.42,8) for y in np.arange(x0+2.2,back-1,1.5)]))     # grooves in the sole
    G=paint(ccut(G,cu),R_)
    rim=both(paint(pipe(np.c_[np.full(25,W/2-.02),circ(hc,1.95,24)[list(range(24))+[0]]],.28,6,raw=True),R_))
    # ribs across the face, just under the surface that touches the tire
    rb=[]
    for a in np.linspace(a0+.03,a1-.02,12):
        if abs(a-ph)<.012:continue
        d=(math.sin(a),-math.cos(a));p=(oy+(RC+.06)*d[0],oz+(RC+.06)*d[1]);rb.append(rod((-W/2-1,*p),(W/2+1,*p),.34,8))
    G=ccut(G,rb);G=union([G,rim]);return union([G,G.mirror((0,1,0))])
def shp(p):
    from shapely.geometry import Polygon
    return Polygon([tuple(q) for q in p]).buffer(0)
# ================================================================== build
def split_(o,L):
    """no edge longer than L: the baked shading sits on the corners, long slivers would streak it"""
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    for _ in range(6):
        e=[x for x in bm.edges if x.calc_length()>L]
        if not e:break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=False);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        flat=[x for x in bm.edges if len(x.link_faces)==2 and x.smooth and x.link_faces[0].normal.dot(x.link_faces[1].normal)>.99999 and x.link_faces[0].material_index==x.link_faces[1].material_index]
        bmesh.ops.beautify_fill(bm,faces=list({f for x in flat for f in x.link_faces}),edges=flat)
    bm.to_mesh(me);bm.free()
def done(n,g,o0,mt):
    """origin at o0; one connected piece"""
    k=g.decompose();print(f'{n:14s} {g.num_tri():6d} tri, {len(k)} piece(s)',[round(x.volume(),2) for x in k][:6] if len(k)>1 else '')
    o=csg.make(n,g.translate(tuple(-float(c) for c in o0)).simplify(1e-3),mt,lib.col,MATS,38);split_(o,4.0 if n.startswith('stand') else 7.0);w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=80;app(o);o.data.name=n;return o
def twin(o,n):
    q=bpy.data.objects.new(n,o.data);lib.col.objects.link(q);return q
def poses():
    r={}
    for k,p,sg in(('jack_front',FRONT_LIFT,-1),('jack_rear',REAR_LIFT,1)):
        s=solve(p,sg);h,u=s['home'],s['up'];mv=[round(b-a,4) for a,b in zip(h['pivot'],u['pivot'])];y=[p[0],h['pivot'][1]+sg*YK[0],GROUND+YK[1]];da=u['angle']-h['angle']
        c=lambda pv,a:dict(pivot=[round(float(q),4) for q in pv],axis=[1,0,0],angle=round(a,4),move=mv)
        r[k]=dict(frame=c(h['pivot'],0),arm=c(h['pivot'],-sg*da),handle=c(y,0),saddle=dict(pivot=[*p],axis=[1,0,0],angle=0,move=[0,0,0]),arm_angle_home=round(h['angle'],3),arm_angle_raised=round(u['angle'],3))
    return dict(_note='cm, world axes of the car. From the home pose: rotate about pivot by angle (degrees, right hand about axis), then add move.',lift=LIFT,**r)
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK+'/solids.blend');lib.col=bpy.context.scene.collection;had=set(bpy.data.objects)
    MATS.clear();MATS.update({m.name:m for m in bpy.data.materials});mats()
    for im in bpy.data.images:
        q=H+'/tex/'+os.path.basename(im.filepath)
        if im.users and os.path.exists(q) and im.name.split('.')[0] in('cast','rubber'):im.filepath=q;im.reload();im.packed_file or im.pack()
    fr_=done('jack_rear_frame',frame_(),(0,0,HP),B);ar=done('jack_rear_arm',arm_(),(0,0,0),B);sa=done('jack_rear_saddle',saddle_(),(0,0,0),Z_);ha_=done('jack_rear_handle',handle_(),(0,0,0),K)
    for k,p,sg in(('rear',REAR_LIFT,1),('front',FRONT_LIFT,-1)):
        s=solve(p,sg)['home'];rz=0 if sg>0 else math.pi
        for part,o,at,rx in(('frame',fr_,s['pivot'],0),('arm',ar,s['pivot'],-math.radians(s['angle'])),('saddle',sa,(p[0],p[1],p[2]-SAD),0),('handle',ha_,(p[0],s['pivot'][1]+sg*YK[0],GROUND+YK[1]),0)):
            q=o if k=='rear' else twin(o,f'jack_front_{part}');q.rotation_mode='XYZ';q.rotation_euler=(rx,0,rz);q.location=at
    st=done('stand_front',stand_(),(0,0,0),Y_);ch=done('chocks_rear',chock_(),(0,0,0),R_)
    for k,y in zip(('front','rear'),STAND_Y):
        for sx in(1,-1):
            n=f'stand_{k}'+('' if sx>0 else '_r');q=st if n=='stand_front' else twin(st,n);q.location=(sx*STAND_X,y,GROUND-LIFT);q.scale=(sx,1,1)
    for k,(x,y) in WHEELS.items():
        for sx in(1,-1):
            n=f'chocks_{k}'+('' if sx>0 else '_r');q=ch if n=='chocks_rear' else twin(ch,n);q.location=(sx*x,y,GROUND);q.scale=(sx,1,1)
    mine=[o for o in bpy.data.objects if o not in had]
    for o in mine:o['sys']='jacking';o['alone']=o.data.name
    bpy.context.view_layer.update();bpy.data.libraries.write(OUTB+'/x_jacking.blend',set(mine),fake_user=True,compress=True);os.makedirs(OUTP,exist_ok=True);json.dump(poses(),open(OUTP+'/poses.json','w'),indent=1)
    d={o.data.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in mine};print('unique triangles',sum(d.values()),'| shown',sum(d[o.data.name] for o in mine),d);print(json.dumps(poses()))
