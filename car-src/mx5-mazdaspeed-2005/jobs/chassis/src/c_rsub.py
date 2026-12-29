"""Rear crossmember with nuts, rear crossbar (16/17 inch version), crossmember bracket, rear brake pipe with its joint (manual 581394947, 581561704). Built whole, both sides."""
from ch import *
import json,numpy as np,manifold3d as m
c=csg;mat('rsub_blk',(24,25,27),.36,.3,'cast',.14,uvs=.12,coat=.35);mat('rsub_pipe',(92,98,90),.42,.65);mat('rsub_bar',(52,53,55),.44,.5,'cast',.2,uvs=.2)
CS,RD=m.CrossSection,m.JoinType.Round;U_,C_=c.union,c.cut
RY=hp.RY;L,U,SB,DF,CB=hp.R_LOW,hp.R_UP,hp.SUB,hp.DIFF,hp.CROSSBAR;T=SB['top_z'];E_=SB['ear'];col=bpy.context.scene.collection;MT=bpy.data.materials
A=lambda *q:np.array(q,float)
def sst(t):t=np.clip(t,0,1);return t*t*(3-2*t)
# ------------------------------------------------ tools
def poly(pts,rv=.6,rc=.6):
    """outline with rounded corners: rv outward corners, rc inward corners"""
    g=c.cs(pts) if not isinstance(pts,CS) else pts
    if rc:g=g.offset(rc,m.JoinType.Miter,4,0).offset(-rc,RD,2,24)
    if rv:g=g.offset(-rv,m.JoinType.Miter,4,0).offset(rv,RD,2,24)
    return max(g.simplify(.015).decompose(),key=lambda q:q.area())
AX={'y':lambda v:v[:,[0,2,1]],'z':lambda v:v,'x':lambda v:v[:,[2,0,1]]}
def flat(g,a,b,ax):
    """plate: outline g (y: x,z / z: x,y / x: y,z) from a to b along the axis"""
    q=(g if isinstance(g,CS) else c.cs(g)).extrude(b-a).translate((0,0,a));return q if ax=='z' else warp(q,AX[ax],ax=='y')
def warp(q,f,flip):
    r=q.to_mesh64();v=f(np.array(r.vert_properties)[:,:3]);t=np.array(r.tri_verts).astype('uint64');g=c.M(m.Mesh64(v,t[:,::-1].copy() if flip else t));assert not g.is_empty(),g.status();return g
def press(g,a,b,ax,ra=0,rb=0,n=3):
    """pressed box: outline g from a to b, edges rounded with ra at a and rb at b"""
    P=np.array(max(g.to_polygons(),key=len));e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];nn=np.c_[e[:,1],-e[:,0]];q=nn+np.roll(nn,1,0);N=q/(1+(nn*np.roll(nn,1,0)).sum(1))[:,None];K=len(P)
    h=np.linspace(0,math.pi/2,n+1);pr=([(-ra*(1-math.sin(t)),a+ra*(1-math.cos(t))) for t in h] if ra else [(0,a)])+([(-rb*(1-math.cos(t)),b-rb*(1-math.sin(t))) for t in h] if rb else [(0,b)])
    v=np.vstack([np.c_[P+N*o,np.full(K,z)] for o,z in pr]);f=[]
    for i in range(len(pr)-1):
        for j in range(K):p,s=i*K+j,i*K+(j+1)%K;f+=[(p,s,s+K),(p,s+K,p+K)]
    tr=lambda k:np.array(m.triangulate([v[k*K:(k+1)*K,:2]])).astype(int)
    f=np.vstack([np.array(f),tr(0)[:,::-1],tr(len(pr)-1)+(len(pr)-1)*K]);v=AX[ax](v)
    if ax=='y':f=f[:,::-1]
    s=c.M(m.Mesh64(v,f.astype('uint64').copy()));assert not s.is_empty(),(s.status(),ax,a);return s
def strip(ps,t,a,b,ax,side=1):
    """sheet t thick standing on the open line ps, to one side of it, from a to b"""
    P=np.array(ps,float);d=np.diff(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.c_[-d[:,1],d[:,0]];q=np.vstack([n[:1],n[:-1]+n[1:],n[-1:]]);k=np.r_[1,1+(n[:-1]*n[1:]).sum(1),1]
    return flat(np.vstack([P,(P+q/k[:,None]*t*side)[::-1]]).tolist(),a,b,ax)
def bead(ps,r=.19,n=3,step=1.5,sp=3):
    p=c.spline(ps,sp) if len(ps)>2 else np.array(ps,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];k=max(4,int(s[-1]/step*2));q=np.linspace(0,s[-1],k+1);p=np.c_[[np.interp(q,s,p[:,i]) for i in range(3)]].T
    return c.pipe(p,lambda t:r*(.5 if t in(0,1) else 1.12 if round(t*k)%2 else .9),n,raw=True)
FLOOR=[]
def hole(p,d,rx,ry=None,up=None,lip=1,deep=2.0,n=0):
    """(cutter, rolled lip) of a round or oval hole in the sheet face at p, d outwards"""
    n=n or(12 if rx<.62 else 14 if rx<1 else 18);ry=ry or rx;p=A(*p);up=up or ((0,0,1) if abs(d[2])<.5 else (0,1,0))
    FLOOR.append((p,A(*d)/np.linalg.norm(d),rx,ry,up,deep))
    cu=c.place(CS.circle(1,n).scale((rx,ry)).extrude(deep+1).translate((0,0,-deep)),p,d,up)
    pr=c.cs([(1,-.3),(1.3,-.3),(1.3,.0),(1.22,.1),(1.08,.13),(1,.06)]);w=.24;pr=c.cs([(1,-.3),(1+.7*w,-.3),(1+1.7*w,-.06),(1+.5*w,.11),(1,.07)])
    li=c.place(pr.revolve(n).scale((rx,ry,1)),p,d,up);return cu,li if lip else None
def rrect(w,h,r,k=2):
    o=[]
    for (sx,sy),a0 in zip(((1,1),(-1,1),(-1,-1),(1,-1)),(0,90,180,270)):
        for t in np.radians(np.linspace(a0,a0+90,k+1)):o.append((sx*(w/2-r)+r*math.cos(t),sy*(h/2-r)+r*math.sin(t)))
    return np.array(o)
def tubeloft(sec,dr,k=2):
    """sec: (middle of the top, side width, height, corner radius); dr: 'x' runs across the car, 'y' along it"""
    R=[]
    for p,w,h,r in sec:
        q=rrect(w,h,min(r,h*.48,w*.48),k);p=A(*p);s=A(0,1,0) if dr=='x' else A(1,0,0);R.append(p+q[:,:1]*s+(q[:,1:]-h/2)*A(0,0,1))
    return c.loft(R)
mir=lambda g:g.mirror((1,0,0))
both=lambda gs:[q for g in gs for q in(g,mir(g))]
P=lambda g,n:c.paint(g,n)
# ------------------------------------------------ the crossmember, driver's side; mirrored below
OUT,INN,PL,CUT,ADD=[],[],[],[],[];t=.32
fx,fy,fz=L['front'];rx_,ry_,rz=L['rear'];S=L['sleeve']/2;ux,u1,uz=U['front'];_,u2,_=U['rear'];US=U['sleeve']/2
XF=fx-5.7                                       # crossbar bolts: the feet stand inboard of the ears, as drawn
ZF=CB['z'];XI,XO=34.8,45.6                      # foot underside; side member from inner to outer edge
def tower(y,mids=()):
    a,b=y-S-E_,y+S+E_
    o=[(fx-8.3,ZF),(fx-1.6,ZF),(fx+.6,fz-3.25),(fx+2.4,fz-2.4),(fx+3.3,fz-.6),(fx+3.5,fz+1.4),(fx+5.2,fz+6.5),(fx+7.0,-44.6),(XI+.9,-42.2),(XI+.9,T-2.3),(24.0,T-2.3),(20.6,-37.0),(19.5,-42.3),(22.6,-45.6),(23.9,-50),(23.6,-53.8),(fx-8.3,-55.6)]
    g=poly(o,.8,1.2).simplify(.02);g=max((g+CS.circle(3.25,40).translate((fx,fz))).decompose(),key=lambda q:q.area());OUT.append(press(g,a,b,'y',.35,.35));INN.append(flat(g.offset(-E_,RD,2,20)^c.cs([(0,fz+3.4),(0,-70),(60,-70),(60,fz+3.4)]),a+E_,b-E_,'y'))   # hollow where one can look in: foot and ear
    CUT.append(c.M.cube((14,2*S,9)).translate((fx-2.95,y-S,fz-5.9)))                                  # room for the arm's bushing
    ADD.append(flat([(fx-3.3,ZF+.2),(fx-2.95,ZF+.2),(fx-2.95,fz+3.1),(fx+4.2,fz+3.1),(fx+4.4,fz+3.45),(fx-3.3,fz+3.45)],a+.2,b-.2,'y'))
    q=poly([(ZF+.55,y-S+.25),(-56.6,y-S+.25),(-56.6,y+S-.25),(ZF+.55,y+S-.25)],.5,0);CUT.append(c.place(q.extrude(3),(fx-9.5,0,0),(1,0,0),(0,0,1)) if 0 else flat(CS([np.array([(b_,a_) for a_,b_ in q.to_polygons()[0]])[::-1].tolist()]),fx-9.5,fx-7.4,'x'))   # open end of the foot
    HL=c.hull(*[c.Y(a-1,b+1,fx+s*.3,fz,.62,14) for s in(-1,1)]);CUT.append(HL)
    CUT.append(c.Z(ZF-1,ZF+1,XF,y,.65,22));wn=c.Z(ZF+.3,ZF+1.45,XF,y,1.15,6)+c.Z(ZF+.3,ZF+.55,XF,y,1.4,22);ADD.append(wn-c.Z(ZF-1,ZF+3,XF,y,.6,22))
    for s,yo in((-1,a),(1,b)):
        ADD.append(c.Y(*sorted((yo-s*.1,yo+s*.13)),fx,fz,2.86,22)-c.Y(yo-1,yo+1,fx,fz,2.45,22))
        #                                                                      # guides of the cam plates, on both outer faces
        for k in(-1,1):
            x0=fx+k*1.94;gd=poly([(x0,fz-1.75),(x0+k*.34,fz-1.75),(x0+k*.34,fz+.95),(x0,fz+.95)],.1,0);ADD.append(flat(gd,*sorted((yo-s*.1,yo+s*.42)),'y'))
        cu,li=hole((XF-.2,yo,ZF+2.9),(0,s,0),.75,1.05);CUT.append(cu);ADD.append(li)
        cu,li=hole((fx-1.4,yo,-49.6),(0,s,0),.7);CUT.append(cu);ADD.append(li)
        # pressed ribs running down the leg
        for x0,x1 in((26.4,26.0),(fx+2.6,fx+1.7)):ADD.append(c.hull(c.ball((x0+1.0,yo-s*.14,-45.8),.32,6),c.ball((x1,yo-s*.14,-53.0),.32,6)))
    CUT.append(c.Z(-58,-52,fx-.5,y,.6,18))
tower(fy);tower(ry_)
y0,y1=fy-S-E_,ry_+S+E_;YB=hp.R_BAR['bush'][1]-1.4;zb=hp.R_BAR['bush'][2];xb=hp.R_BAR['bush'][0]
# front web, flaring out to the end of the side member; nut of the upper arm's bolt is reached through its hole
fw=[(XI,T-.3),(XO-.4,T-.3),(XO-.4,-34.2),(43.5,-39),(41.0,-43.0),(37.6,-47),(35.2,-52),(32,-52),(32,-40)];PL.append(flat(poly(fw,0,.8),y0,y0+E_,'y'))
PL.append(strip([(XO-.4,T-.5),(XO-.4,-34.2),(43.5,-39),(41.0,-43.0),(37.6,-47),(36.6,-49.2)],.34,y0,y0+1.7,'y',-1))
for p,a_,b_ in((( ux,y0,uz),1.35,1.35),((42.4,y0,-35.4),.75,1.0),((41.4,y0,-40.4),.45,.45)):
    cu,li=hole(p,(0,-1,0),a_,b_);CUT.append(cu);ADD.append(li)
# rear end: flared plate with the stabilizer's flat pad, its box runs forward to the rear tower
ep=[(xb-2.1,zb-4.2),(xb+2.1,zb-4.2),(xb+3.0,zb-.5),(38.6,-44),(43.4,-36.8),(XO-.4,-33.4),(XO-.4,T-.3),(XI,T-.3),(XI,-36),(33,-42),(xb-2.1,-45)];PL.append(flat(poly(ep,.25,.8),YB-E_,YB,'y'))
PL.append(strip([(XO-.4,T-.5),(XO-.4,-33.4),(43.4,-36.8),(38.6,-44),(xb+3.0,zb-.5)],.34,YB-1.7,YB,'y',-1))
bx=poly([(xb-2.1,zb-4.2),(xb+2.1,zb-4.2),(XI+.9,zb),(XI+.9,T-2.2),(30.9,T-2.2),(xb-2.1,-46)],.4,.8);OUT.append(press(bx,y1-.2,YB-.05,'y'));
for s in(-1,1):
    CUT.append(c.Y(YB-2.15,YB+1,xb,zb+s*2.75,.4,18))
for p,a_,b_ in(((41.0,YB,-35.2),1.0,1.3),((36.7,YB,-41.6),.8,.8)):
    cu,li=hole(p,(0,1,0),a_,b_);CUT.append(cu);ADD.append(li)
PL.append(flat(poly([(XI,T-.3),(41.4,T-.3),(40.6,-36),(37.8,-44),(35.2,-50),(33,-50),(33,-40)],0,.8),ry_-S-E_,ry_-S,'y'))
# side member: tray against the body rail
tr=poly([(XI,222.3),(XI+1.2,221.3),(XO-1.2,221.3),(XO,222.5),(XO,YB-1.2),(XO-1.1,YB+.15),(XI,YB+.15)],.9,0);OUT.append(press(tr,T-2.6,T,'z',0,.6));INN.append(press(tr.offset(-t,RD,2,24),T-5,T-t-.06,'z',0,.3,3))
cx=(XI+XO)/2+.3;ya,yb=fy+3.4,ry_-3.6                                                                    # long pressed groove, open slots at its ends
gr=lambda w,z0,z1:c.hull(*[c.Z(z0,z1,cx,y,w,20) for y in(ya,yb)])
PL.append(gr(1.1,T-.75,T-.2));CUT.append(c.hull(*[c.Z(T-.36,T+.01,cx,y,.7,20,.95) for y in(ya,yb)])+gr(.95,T,T+1))
for y in(ya+3.5,(ya+yb)/2,yb-3.5):CUT.append(c.Z(T-2,T+1,cx,y,.45,12))
for x,y in((38.0,230.4),(43.4,231.2),(37.4,258.2),(43.2,259.6)):CUT.append(c.Z(T-1.2,T+1,x,y,.55,12))
SBO=[A(*q) for q in SB['bolts']]
for x,y,_ in SBO:CUT.append(c.Z(T-2,T+1,x,y,.72,18));PL.append(c.Z(T-t-.42,T-.2,x,y,1.95,28))            # doubled sheet under the nut
ZN=T-t-.42
# inner wall of the side member, cut out over the drive shaft
SA=hp.R_SHAFT_R;iw=[(y0+2,T-.3),(ry_-S,T-.3),(ry_-S,-42.6),(RY+10.5,-41.6),(RY+6.5,-39.4),(RY+3,-38.2),(RY-3,-38.2),(RY-6.5,-39.4),(RY-10,-41.6),(y0+2,-42.6)];PL.append(flat(poly(iw,0,1.5),XI,XI+.36,'x'))
PL.append(strip([(RY+10.5,-41.6),(RY+6.5,-39.4),(RY+3,-38.2),(RY-3,-38.2),(RY-6.5,-39.4),(RY-10,-41.6)],.3,XI-.7,XI+.3,'x',-1))
for y,z,a_,b_ in((RY,-34.6,1.7,1.0),(RY-7.2,-36.2,.85,.85),(RY+11,-37.0,1.0,1.4)):
    cu,li=hole((XI,y,z),(-1,0,0),b_,a_);CUT.append(cu);ADD.append(li)
# ears of the upper arm
for u,s in((u1,-1),(u1,1),(u2,-1),(u2,1)):
    a,b=sorted((u+s*US,u+s*(US+E_)));g=CS.batch_hull([CS.circle(2.25,40).translate((ux,uz)),c.cs([(XI+.1,T-.3),(XO-1.1,T-.3),(XO-1.1,T-2),(XI+.1,uz-1.2)])]);PL.append(flat(g,a,b,'y'));CUT.append(c.Y(a-.3,b+.3,ux,uz,.62,14))
    o=[(XO-1.1,T-1.0),(XO-1.1,T-2.0),(ux+2.02,uz-1.0)];d=1.0;PL.append(strip(o,.3,*sorted((a if s>0 else b,(a if s>0 else b)+s*d)),'y',-1)) if 1 else 0
    ADD.append(c.Y(*sorted((u+s*(US+.1),u+s*(US+E_))),ux,uz,1.75,16)-c.Y(u-9,u+9,ux,uz,.62,14))
    yo=u+s*(US+E_);ADD.append(bead([(XI+.42,yo,T-.8),(XI+.42,yo,uz-1.0)],.15))
# hanging pads for the differential mounts, each with an arm to the front beam
mx,my=DF['mount'];mz=DF['mount_z'][1];H0,H1=mz+.3,mz+2.4
pad=CS.batch_boolean([CS.circle(4.6,32).translate((mx,my))]+[c.cs(q) for q in([(mx-2.9,fy+S-.6),(mx+2.9,fy+S-.6),(mx+3.5,my-4),(mx-3.1,my-4)],[(mx-2.6,my),(mx+4,my),(mx+5.8,ry_-S-.1),(mx-4.2,ry_-S-.1)],[(mx,my-3.4),(XI+.2,my-5.2),(XI+.2,my+5.8),(mx,my+4)])],m.OpType.Add)
pad=poly(pad,.5,1.6).simplify(.03);sl=lambda v:np.c_[v[:,:2],v[:,2]-3.0*sst((my-4.6-v[:,1])/12)]
pg=press(pad,H0,H1,'z',0,.7).refine_to_length(3).warp_batch(sl).simplify(.025);pi_=press(pad.offset(-t,RD,2,24),H0-1,H1-t,'z',0,.35,3).refine_to_length(3).warp_batch(sl).simplify(.03)
pg=C_(pg,[pi_]);bs=c.rev([(0,mz),(2.5,mz),(2.9,mz+.35),(3.5,H1-.35),(3.6,H1-.1),(0,H1-.1)],(mx,my,0),(0,0,1),24)
dome=c.rev([(0,H1-.2),(4.0,H1-.2),(3.7,H1+.12),(3.35,H1+.24),(2.6,H1+.24),(2.3,H1+.1),(0,H1+.1)],(mx,my,0),(0,0,1),30)
z_=lambda y:H1+float(sl(A(mx,y,0)[None])[0,2]);cu1=c.hull(*[c.Z(-40,-28,mx+.1,y,.8,18) for y in(my-14.5,my-12.2)]);cu2=c.Z(-40,-28,mx+.1,my-7.6,.7,18)
pg=C_(U_([pg,bs,dome]),[cu1,cu2])
rib=[c.hull(c.ball((mx+k*2.1,my-6,z_(my-6)-.12),.3,8),c.ball((mx+k*2.0,my-10.5,z_(my-10.5)-.12),.3,8),c.ball((mx+k*1.9,my-16,z_(my-16)-.12),.3,8)) for k in(-1,1)] if 0 else []
STUD=[]                       # three studs at each mount (manual 528587353); same pattern as PAT in c_diff.py
for a_ in(-45,75,195):
    sx,sy=mx+1.9*math.cos(math.radians(a_)),my+1.9*math.sin(math.radians(a_));r_=DF['stud']/2
    STUD+=[P(U_([c.Z(H1,H1+.6,sx,sy,.82,6),c.Z(mz-3.5,mz+.2,sx,sy,r_*.98,18),c.Z(mz-8.05,mz-7.7,sx,sy,.42,14,.56)]),'zinc'),c.thread((sx,sy,mz-3.4),(sx,sy,mz-7.75),r_,.45,'zinc',7)]
PADS=[pg]+rib
ADD+=[bead([(mx-2.8,fy+S+E_+.05,z_(fy+S)-.5),(mx,fy+S+E_+.02,z_(fy+S)+.02),(mx+2.8,fy+S+E_+.05,z_(fy+S)-.5)],.16),bead([(XI-.03,my-5.4,H1-.1),(XI-.03,my,H1+.02),(XI-.03,my+5.6,H1-.1)],.16),bead([(mx-4.2,ry_-S-E_-.02,H1-.1),(mx,ry_-S-E_-.02,H1+.05),(mx+5.6,ry_-S-E_-.02,H1-.1)],.16)]
# tab for the brake hose
hx,hy,hz=hp.R_HOSE_BODY;tb=CS.batch_hull([CS.circle(1.2,30).translate((hx,hy)),c.cs([(40.4,226.2),(42,226.2),(42,y0+.2),(40.4,y0+.2)])]);PL.append(flat(tb,hz,hz+.225,'z'));CUT.append(c.Z(hz-1,hz+1,hx,hy,.62,24))
PL.append(c.hull(*[c.M.cube((.1,.24,h)).translate((x,y,hz+.225-h)) for x,y,h in((40.5,226.2,2.1),(46.6,226.42,.7))]));ADD.append(bead([(40.5,y0,hz+.24),(41.6,y0,hz+.24)],.13))
# beams, one piece across the car
def yend(s,k):return k*sst((abs(s)-29.8)/5.6)                          # front beam: its face runs back to the leg at the ends
def beam(ya,yb,zc,ze,bow,inn,end=0):
    """front and rear face, bottom in the middle and at the ends, bow of the rear face"""
    R=[]
    for x in np.r_[-35.2:-20:9j,np.linspace(-18,18,13),20:35.2:9j] if 1 else 0:
        s=abs(x);zz=zc+(ze-zc)*sst((s-9)/17);d=t if inn else 0;f=ya+d+yend(x,end);b=yb+bow*(1-(s/36)**2)-d;top=T-1.55-d;bt=zz+d;r=.95-d*.8
        q=rrect(b-f,top-bt,r,3);R.append(np.c_[np.full(len(q),x*(.988 if inn else 1)),q[:,0]+(f+b)/2,q[:,1]+(top+bt)/2])
    return c.loft(R)
FY=221.85;EN=4.6;RYB=(SB['rear_beam_y'][0]+.05,YB-.12)
FB=(FY,SB['front_beam_y'][1],-40.3,-45.6);RB=(*RYB,-39.8,-45.4)
zbot=lambda B,s:B[2]+(B[3]-B[2])*sst((s-9)/17)
OUTB=[beam(*FB,0,0,EN),beam(*RB,.7,0)];INNB=[]
xs=np.linspace(-34.6,34.6,41)
def flange(B,y0_,end=0):                                       # pinched flange with the spot welds along the lower edge
    return c.loft([[(x,y,zbot(B,abs(x))+.5),(x,y+.42,zbot(B,abs(x))+.5),(x,y+.42,zbot(B,abs(x))-.62),(x,y+.32,zbot(B,abs(x))-.72),(x,y+.1,zbot(B,abs(x))-.72),(x,y,zbot(B,abs(x))-.62)] for x in xs for y in[y0_+yend(x,end)]])
FL=[flange(FB,FY-.1,EN),flange(RB,RYB[0]-.1)]
SP=[c.rod((x,y,zbot(B,abs(x))-.2),(x,y-.05,zbot(B,abs(x))-.2),.3,6,.2) for B,y in((FB,FY-.1),(RB,RYB[0]-.1)) for x in np.linspace(-28,28,13)]
SEAM=[c.pipe([(x,FY+.12+yend(x,EN),T-2.15) for x in[-34.8,-33.8,-32.6,-31.4,-29.8,0,29.8,31.4,32.6,33.8,34.8]],.16,6,raw=True),c.pipe([(x,RYB[0]+.12,T-2.15) for x in(-34.5,0,34.5)],.16,6,1)]
CB_,AB=[],[]
for y,d,B in((FY,-1,FB),(RYB[0],-1,RB),(RYB[1],1,RB)):
    yy=lambda x:y+(.7*(1-(x/36)**2) if d>0 else 0)
    for x,z,a_,b_ in((28.0,-38.6,1.1,1.6),(23.0,-36.7,.6,.6)):CB_.append(hole((x,yy(x),z),(0,d,0),b_,a_,None))
    AB.append(c.hull(*[c.ball((k*13,yy(13)-d*.17,-36.4),.4,10) for k in(-1,1)])) if d<0 else 0
for B in(FB,RB):
    y=(B[0]+B[1])/2
    CB_.append(hole((16,y+1,T-1.55),(0,0,1),.6));CB_.append(hole((8,y,zbot(B,8)),(0,0,-1),.55,None,None,0));CB_.append(hole((28.8,y-2.2 if B is FB else y,T-1.55),(0,0,1),.75,1.1))
CUT+=[q[0] for q in CB_];ADD+=[q[1] for q in CB_ if q[1]]
# welds between beams, legs and side members
for y,s in((fy-S-E_,1),):ADD.append(bead([(35.22,FY+EN+.6,-33.6),(35.22,FY+EN+.3,-38),(35.22,FY+EN+.7,-44.6)],.17));ADD.append(bead([(34.9,y0-.05,-45.7),(30,y0-.05,-45.68),(24,y0-.05,-44.95)],.17))
ADD.append(bead([(34.78,226.9,T-1.5),(34.78,228.5,T-1.5),(34.78,SB['front_beam_y'][1]-.4,T-1.5)],.17));ADD.append(bead([(34.78,RYB[0]+.8,T-1.5),(34.78,RYB[1]-.8,T-1.5)],.17))
ADD.append(bead([(xb-1.9,y1+.05,zb-4.1),(xb-2.1,y1+.05,-48),(xb-2.1,y1+.05,-46.2)],.15));ADD.append(bead([(fx-2.6,ry_-S-E_-.03,-45.6),(24,ry_-S-E_-.03,-45.0)],.15))
hook=c.pipe([(9.0,RYB[1]-1.2,T-1.7),(9.0,RYB[1]-1.2,T-.75),(9.3,RYB[1]-1.2,T-.45),(12.2,RYB[1]-1.2,T-.45),(12.5,RYB[1]-1.2,T-.75),(12.5,RYB[1]-1.2,T-1.7)],.24,8,4)
g=C_(U_(OUTB+both(OUT)),INNB+both(INN));g=U_([g]+both(PL)+FL+SP+SEAM+AB+both(PADS));g=C_(g,both(CUT));g=U_([g,hook]+both([q for q in ADD if q is not None]))
# whatever the added pieces closed again
g=C_(g,both([c.hull(*[c.Y(y-S-E_-1,y+S+E_+1,fx+s*.3,fz,.62,14) for s in(-1,1)]) for y in(fy,ry_)]+[c.Z(T-2,T+1,x,y,.72,18) for x,y,_ in SBO]))
print('loose',[(round(q.volume(),3),[round(float(w),1) for w in q.bounding_box()]) for q in g.decompose()][1:8]);g=max(g.decompose(),key=lambda q:q.volume()).simplify(.042);fl=[]
for p,d,rx,ry,up,dp in FLOOR:
    for q in((p,d),) if abs(p[0])<1 else ((p,d),(p*A(-1,1,1),d*A(-1,1,1))):
        w=c.place(CS.circle(1,14).scale((rx*1.04,ry*1.04)).extrude(.12),q[0]-q[1]*(dp+.05),q[1],up)
        if (w^g).volume()>.3*w.volume():fl.append(P(w,'bore'))
print('floors',len(fl),'tris',g.num_tri());g=U_([P(g,'rsub_blk')]+both(STUD)+fl)
def grid(bm,L=2.95):
    """cut the long faces on a grid: even triangles instead of slivers, so that finalize() has little left to split"""
    for a in range(3):
        for i in range(-28 if a==0 else (60 if a==1 else -26),29 if a==0 else (100 if a==1 else -8)):
            n=[0,0,0];n[a]=1;p=[0,0,0];p[a]=(i+.37)*L;fs=[]
            for f_ in bm.faces:
                q=[v.co[a] for v in f_.verts]
                if min(q)<p[a]-.02 and max(q)>p[a]+.02 and max(e.calc_length() for e in f_.edges)>L:fs.append(f_)
            if fs:bmesh.ops.bisect_plane(bm,geom=list({x for f_ in fs for x in [f_,*f_.edges,*f_.verts]}),dist=.2,plane_co=p,plane_no=n)
def tidy(ob,ang=34,big=0):
    if big and big<1:                                 # small steps first: they cost the least shape
        md=ob.modifiers.new('d','DECIMATE');md.ratio=big;md.use_collapse_triangulate=True
        if KEEPR and ob.name=='rear_subframe':                   # holes and ears keep their round edges
            co=np.array([v.co for v in ob.data.vertices]);co[:,0]=abs(co[:,0]);w=np.zeros(len(co),bool)
            for p,rr in KEEPR:w|=np.linalg.norm(co-A(abs(p[0]),p[1],p[2]),axis=1)<rr
            vg=ob.vertex_groups.new(name='d');vg.add(np.flatnonzero(~w).tolist(),1,'REPLACE');md.vertex_group='d';md.vertex_group_factor=1
        bpy.context.view_layer.update();q=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));ob.modifiers.clear();ob.data=q
    ob.vertex_groups.clear();me=ob.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=4e-4)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.6),verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'})
    a=len(bm.faces)
    if big:grid(bm);print('grid',a,len(bm.faces))
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY');bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=4e-4);bmesh.ops.triangulate(bm,faces=bm.faces[:])
    seen=set()                             # left over double faces
    for v0 in list(bm.verts):
        if v0 in seen:continue
        st,k=[v0],{v0}
        while st:
            for e in st.pop().link_edges:
                for u in e.verts:
                    if u not in k:k.add(u);st.append(u)
        seen|=k
        if len(k)<6:bmesh.ops.delete(bm,geom=list(k),context='VERTS')
    for _ in range(3):
        bm.normal_update();Q=bmesh.ops.find_doubles(bm,verts=bm.verts[:],dist=4e-4)['targetmap'];near=set(Q)|set(Q.values())
        for v in near:v.co-=v.normal*.0012
    print(ob.name,len(bm.faces));bm.to_mesh(me);bm.free();me.set_sharp_from_angle(angle=math.radians(ang));return ob
DONE={};DEC=.76;KEEPR=[(p,max(rx,ry)*1.25+.12) for p,d,rx,ry,up,dp in FLOOR]+[((fx,y+s*(S+q),fz),1.2) for y in(fy,ry_) for s in(-1,1) for q in(0,E_)]
def put(n,g,mt):DONE[n]=g;tidy(c.make(n,g,mt,col,MT,34),34,{'rear_subframe':DEC,'rear_crossbar':1,'rear_crossmember_bracket':1}.get(n,0))
put('rear_subframe',g,'rsub_blk')
# ------------------------------------------------ nuts and washers on the body's four studs
def washer(p,d,ro,ri,h,mt='zinc'):d=A(*d);p=A(*p);return P(c.rod(p,p+d*h,ro,28)-c.rod(p-d,p+d*2,ri,22),mt)
def nutz(p,r,af,h,fl):
    q=lambda k:A(*p)-A(0,0,k);n=U_([c.rod(q(0),q(.18),fl,28),c.rod(q(.17),q(.34),fl*.96,28,af*1.02),c.rod(q(.2),q(h),af,6)^c.rod(q(0),q(h+.14),af*1.25,28,af*.86)]);return P(C_(n,[c.rod(q(-1),q(h+1),r,20),c.rod(q(h-.12),q(h+.02),r,20,r+.12)]),'zinc')
N=[]
for x,y,_ in SBO:
    for s in(1,-1):N+=[washer((s*x,y,ZN),(0,0,-1),1.55,.66,.25),nutz((s*x,y,ZN-.25),.6,1.1,1.3,1.45)]
put('rear_subframe_nuts',U_(N).simplify(.03),'zinc')
# ------------------------------------------------ rear crossbar
XE,YE,ZE=CB['front'];XE+=2.0;XL=XE-3.7;YA=ry_                           # front bolt, lap of the rail on the front beam
R_=lambda p,w,h,r=.45:(p,w,h,r)
rl=[R_((XL,YE-2.5,ZE),1.6,.32,.1),R_((XL,YE-2.25,ZE),2.9,.32,.1),R_((XL,YE-1.5,ZE),3.7,.32,.1),R_((XL,YE+1.6,ZE),3.8,.32,.1),R_((XL,YE+3.4,ZE-.35),3.8,.9,.4),R_((XL-.05,YE+5.2,ZE-1.7),3.8,1.7),R_((XL-.1,YE+7.4,ZE-2.9),3.8,1.9),R_((XL-.15,YE+9.4,ZE-3.4),3.8,1.9),
    R_((XF+.1,fy-9,ZF-1.4),3.8,1.9),R_((XF,fy-7,ZF-1.3),3.8,1.9),R_((XF,fy-5,ZF-.75),4.0,1.5),R_((XF,fy-3.6,ZF-.15),4.3,.9,.3),R_((XF,fy-2.8,ZF),4.6,.52,.12),R_((XF,fy+2.6,ZF),4.6,.52,.12),R_((XF,fy+3.6,ZF),4.2,1.1,.4),R_((XF,fy+4.8,ZF),3.8,1.9),R_((XF,fy+7,ZF),3.8,1.9),
    R_((XF,YA-7,ZF),3.8,1.9),R_((XF,YA-4.8,ZF),3.8,1.9),R_((XF,YA-3.6,ZF),4.2,1.1,.4),R_((XF,YA-2.6,ZF),4.6,.52,.12),R_((XF,YA+1.7,ZF),4.6,.52,.12),R_((XF,YA+2.6,ZF),3.7,.52,.12),R_((XF,YA+3.0,ZF),2.2,.52,.12)]
hol_=lambda sec:[(A(*p)-A(0,0,.26),w-.52,h-.52,.3) for p,w,h,r in sec if h>1.4]
rail=tubeloft(rl,'y');k1=[q for q in rl if q[2]>1.4];fr=[q for q in k1 if q[0][1]<fy];bk=[q for q in k1 if q[0][1]>fy]
RI=[tubeloft(hol_(fr),'y'),tubeloft(hol_(bk),'y')]
def dip(xe,ytop,z0,dz,w,h,x1,x2,lug=0):
    """cross beam from end to end, its middle pressed down by dz between x1 and x2"""
    s=[(xe,.0,w*.45,.5),(xe-.35,.0,w*.72,.5),(xe-1.2,.0,w*.96,.5)] if lug else [(xe,.0,w,.5)]
    s+=[(x2+.6,0,w,.5),(x2-.6,-.1,w,.8)]+[(x2-.6-(x2-x1-.6)*k,-.1-(dz-.1)*sst(k),w*(1-.1*k),.8+(h-.8)*sst(k*1.4)) for k in(.25,.5,.75,1)];s=s+[(x1-2,-dz,w*.9,h)]
    f=[((x,ytop,z0+q),ww,hh,.45 if hh>.6 else .12) for x,q,ww,hh in s];f=f+[((-p[0],p[1],p[2]),ww,hh,r) for p,ww,hh,r in f[::-1]];mid=[q for q in f if q[2]>1.4];return tubeloft(f,'x'),tubeloft(hol_(mid),'x')
f1,f1i=dip(XE+2.0,YE,ZE,2.6,5.4,2.1,15.5,21.6,1);f1=C_(f1,both([c.M.cube((XL-19+2.0,9,2)).translate((19,YE-4.5,ZE-.32))]))
f2,f2i=dip(XF+2.2,fy,ZF-.52,2.0,4.6,2.0,15.0,21.2)
r3=[((s*x,YA+.4,ZF-.12),3.7,1.7,.5) for s,x in((-1,XF-1.6),(-1,12),(1,12),(1,XF-1.6))];f3=tubeloft(r3,'x');f3i=tubeloft(hol_(r3),'x')
cuts=both([c.Z(ZE-4,ZE+2,XE,YE,.68,22),c.Z(ZE-1.5,ZE+2,XL,YE-.1,.5,18),c.Z(ZF-4,ZF+2,XF,fy,.68,22),c.Z(ZF-4,ZF+2,XF,YA,.68,22)]+[c.Z(ZE-3.4,ZE+1,9.5,YE,.5,18),c.Z(ZF-3.4,ZF+1,9.5,fy,.5,18)]+[c.Z(ZF-4,ZF-1.2,XF,y,.42,14) for y in(fy-12,YA-8.5,fy+9)]+[c.Z(ZE-6,ZE-4,9.5,YE,.35,14)])
wl=both([bead([(XL-1.9,YE-1.6,ZE-.3),(XL-1.95,YE,ZE-.3),(XL-1.95,YE+1.7,ZE-.3)],.13),bead([(XL-1.8,YE+2.72,ZE-.6),(XL+1.8,YE+2.72,ZE-.6)],.15),bead([(XF-2.32,fy-2.2,ZF-.52),(XF-2.32,fy+2.2,ZF-.52)],.14),bead([(XF-1.9,fy+2.35,ZF-.62),(XF+1.9,fy+2.35,ZF-.62)],.14),bead([(XF-1.95,YA-1.2,ZF-.6),(XF-2.32,YA+.4,ZF-.2),(XF-1.95,YA+2.1,ZF-.6)],.14),bead([(XF-1.8,fy-2.32,ZF-.6),(XF+1.8,fy-2.32,ZF-.6)],.14)])
bar=U_([rail,mir(rail),f1,f2,f3]+wl);bar=max(C_(bar,cuts).decompose(),key=lambda q:q.volume()).simplify(.03)
put('rear_crossbar',P(bar,'rsub_bar'),'rsub_bar')
def screw(p,L_,r,hr,w=1.34,ws=0):
    """bolt from below, head under p, L_ up"""
    p=A(*p);z=A(0,0,1);o=[c.bolt(p-z*ws,-z,hr,washer=w,mat='zinc'),P(c.rod(p-z*(ws+.1),p+z*.45,r,18),'zinc'),c.thread(p+z*.4,p+z*(L_-.22),r,.45,'zinc',7),P(c.rod(p+z*(L_-.25),p+z*L_,r*.84,14,r*.62),'zinc')]
    if ws:o.append(P(c.rod(p-z*ws,p,1.25,28),'zinc'))
    return o
BO=[];ZB=(ZE-.5,ZF-1.02,ZF-.52);PT=[((XE,YE),ZB[0],2.7),((XF,fy),ZB[1],2.75),((XF,YA),ZB[2],2.25)]
for (x,y),z,L_ in PT:
    for s in(1,-1):BO+=screw((s*x,y,z),L_,.6,1.0)
put('rear_crossbar_bolts',U_(BO).simplify(.03),'zinc')
# ------------------------------------------------ crossmember bracket under the propeller shaft
BX,BY,BZ=21.3,200.0,-58.0;s=[(BX+1.5,0,1.3,.4),(BX+1.15,0,2.2,.4),(BX+.4,0,2.8,.4),(BX-1.3,0,2.8,.4),(BX-1.8,-.2,2.8,.6)]+[(BX-1.8-3.6*k,-.25-2.05*sst(k),2.8,.6+.75*sst(k*1.5)) for k in(.25,.5,.75,1)]+[(9,-2.5,2.8,1.35),(4,-2.2,2.8,1.35)]
f=[((x,BY,BZ+q),w,h,.35 if h>.6 else .1) for x,q,w,h in s];f=f+[((-p[0],p[1],p[2]),w,h,r) for p,w,h,r in f[::-1]];br=tubeloft(f,'x')
inn=[(A(*p)-A(0,0,.34),w-.64,h,.15) for p,w,h,r in f if h>.7];br=C_(br,[tubeloft(inn,'x')]+[c.Z(BZ-2,BZ+1,s_*BX,BY,.56,22) for s_ in(1,-1)]+[c.Z(BZ-5,BZ+1,s_*8,BY,.45,16) for s_ in(1,-1)])
put('rear_crossmember_bracket',P(br.simplify(.003),'rsub_blk'),'rsub_blk')
put('rear_crossmember_bracket_bolts',U_(screw((BX,BY,BZ-.4),2.3,.5,.84,1.0,.2)+screw((-BX,BY,BZ-.4),2.3,.5,.84,1.0,.2)).simplify(.03),'zinc')
# ------------------------------------------------ brake pipe on the front beam
def fillet(P_,R,step=22):
    P_=[A(*p) for p in P_];o=[P_[0]];un=lambda v:v/np.linalg.norm(v)
    for i in range(1,len(P_)-1):
        a,b=un(P_[i-1]-P_[i]),un(P_[i+1]-P_[i]);th=math.acos(np.clip(a@b,-1,1));w=math.pi-th
        if w<.02:o.append(P_[i]);continue
        r=min(R,.48*min(np.linalg.norm(P_[i-1]-P_[i]),np.linalg.norm(P_[i+1]-P_[i]))*math.tan(th/2));l=r/math.tan(th/2);h=un(a+b);q=P_[i]+h*r/math.sin(th/2);s=P_[i]+a*l-q;e=P_[i]+b*l-q;n=max(2,math.ceil(math.degrees(w)/step))
        o+=[q+(s*math.sin((1-k/n)*w)+e*math.sin(k/n*w))/math.sin(w) for k in range(n+1)]
    return np.array(o+[P_[-1]])
PR=.24
def flare(p,d,tip=.48):
    """flare nut: seat face at p, d away from the seat; thread goes tip deep into it"""
    p=A(*p);d=A(*d);q=lambda h:p+d*h;return [c.thread(q(-tip),q(.12),.29,.16,'zinc',8),P(U_([c.rod(q(.08),q(.9),.58,6)^c.rod(q(.08),q(1.0),.62,20,.5),c.rod(q(.85),q(1.2),.42,16,.34)]),'zinc')]
HT=hz+.87                                                                # upper end of the hose fitting
yw=y0-PR-.1;yf=FY-PR-.05
ZP=-38.75;BK=A(-37.0,y0-1.05,-42.0)                                       # pipe height on the beam; middle of the joint block
EY=lambda x:yf+yend(x,EN)-.12*(abs(x)>30.5)
pth=fillet([(hx,hy,HT+.3),(hx,hy,-39.0),(46.2,yw,-37.6),(42.0,yw,-36.2),(37.0,yw,-36.6),(35.6,EY(35.6)-.2,-37.6),(34.0,EY(34),-38.2),(32.4,EY(32.4),ZP),(30.2,EY(30.2)-.15,ZP),(22,yf,ZP),(17,yf,-38.0),(-17,yf,-38.0),(-22,yf,ZP),(-30.2,EY(30.2)-.15,ZP),(-32.4,EY(32.4),ZP),(-34.2,EY(34.2)-.1,-38.6),(BK[0]+.9,BK[1],-38.6),(BK[0]+.9,BK[1],BK[2]+.9)],1.5)
pp=[P(c.pipe(pth,PR,8,raw=True),'rsub_pipe')]+flare((hx,hy,HT),(0,0,1))+flare((BK[0]+.9,BK[1],BK[2]+.9),(0,0,1))
def clip(x,yb_,z,d=A(1,0,0)):
    """P clip round the pipe, its foot screwed to the sheet face at y = yb_"""
    y=yb_-PR-.1;w=.35;o=c.X(x-w,x+w,y,z,PR+.1,18)-c.X(x-1,x+1,y,z,PR-.02,14);f=c.M.cube((2*w,.1,1.25)).translate((x-w,yb_-.1,z-.05));return [P(U_([o,f]),'zinc')]+[c.bolt((x,yb_-.09,z+.8),(0,-1,0),.33,washer=1.25,mat='zinc')]
def zat(x):k=np.argmin(np.abs(pth[:-6,0]-x));o=np.argsort(pth[:,0]);return float(np.interp(x,pth[o,0],pth[o,2]))
for x in(24.5,8.0,-8.0,-24.5):pp+=clip(x,FY,zat(x))
put('rear_brake_pipe',U_(pp).simplify(.02),'rsub_pipe')
b0=BK;blk=c.hull(*[c.ball(b0+A(sx*1.45,sy*.55,sz*.78),.12,8) for sx in(1,-1) for sy in(1,-1) for sz in(1,-1)])
plate=flat(poly([(b0[0]-1.4,b0[2]-2.9),(b0[0]+1.4,b0[2]-2.9),(b0[0]+1.4,b0[2]+.7),(b0[0]-1.4,b0[2]+.7)],.5,0),y0-.22,y0-.01,'y')+c.M.cube((2.2,.5,1.2)).translate((b0[0]-1.1,y0-.55,b0[2]-.6))
ip=(b0[0],b0[2]-.15)
bk=C_(blk,[c.rod(b0+A(k*.9,0,.4),b0+A(k*.9,0,2),.29,18) for k in(1,-1)]+[c.Y(b0[1]-2,b0[1]-.1,*ip,.5,18)])
bossf=c.Y(b0[1]-1.15,b0[1]-.5,*ip,.75,20)-c.Y(b0[1]-2,b0[1]-.1,*ip,.5,18)
sp_=fillet([b0+A(-.9,0,1.2),b0+A(-.9,0,1.75),(-41.5,BK[1],-40.6),(-46.0,hy,-39.6),(-47.6,hy,-38.6),(-hx,hy,-38.8),(-hx,hy,HT+.3)],1.1)
NB=A(b0[0],y0-.22,b0[2]-1.95);d=A(0,-1,0)
jo=[P(U_([bk,bossf]),'brass'),P(plate,'zinc'),P(c.pipe(sp_,PR,8,raw=True),'rsub_pipe')]+flare(b0+A(-.9,0,.9),(0,0,1))+flare((-hx,hy,HT),(0,0,1))
jo+=[P(U_([c.rod(NB,NB+d*.16,.78,24),c.rod(NB+d*.1,NB+d*.6,.62,6)]),'zinc'),P(c.rod(NB,NB+d*.85,.3,14),'zinc')]
put('rear_brake_pipe_joint',U_(jo).simplify(.015),'rsub_pipe')
# ------------------------------------------------ joints, from the hardpoints
J={}
def j(k,a,b,ty,at,d,sz,src,by):J[k]=dict(a=a,b=b,type=ty,at=[round(float(v),3) for v in at],dir=[float(v) for v in d],size=sz,src=src,by=by)
M1,M2='manual 581394947','manual 581561704'
for n,(x,y,_) in zip(('front','rear'),SBO):
    for s,q in((1,''),(-1,'_r')):j(f'rear_subframe.body_{n}{q}','rear_body','rear_subframe','face',(s*x,y,T),(0,0,-1),4,M1,['rear_subframe_nuts'])
j('rear_subframe_nuts.studs','rear_body','rear_subframe_nuts','thread',(SBO[0][0],SBO[0][1],ZN),(0,0,-1),1.2,M1,'itself')
for s,q in((1,''),(-1,'_r')):
    j('rear_crossbar.floor'+q,'rear_body','rear_crossbar','face',(s*XE,YE,ZE),(0,0,-1),2.6,M1,['rear_crossbar_bolts'])
    j('rear_crossbar.foot_front'+q,'rear_subframe','rear_crossbar','face',(s*XF,fy,ZF),(0,0,-1),2.6,M1,['rear_crossbar_bolts']);j('rear_crossbar.foot_rear'+q,'rear_subframe','rear_crossbar','face',(s*XF,YA,ZF),(0,0,-1),2.6,M1,['rear_crossbar_bolts'])
    j('rear_crossmember_bracket.floor'+q,'rear_body','rear_crossmember_bracket','face',(s*BX,BY,BZ),(0,0,-1),2.0,M2,['rear_crossmember_bracket_bolts'])
j('rear_crossbar_bolts.subframe','rear_subframe','rear_crossbar_bolts','thread',(XF,fy,ZF),(0,0,-1),1.2,M1,'itself');j('rear_crossbar_bolts.body','rear_body','rear_crossbar_bolts','thread',(XE,YE,ZE),(0,0,-1),1.2,M1,'itself')
j('rear_crossmember_bracket_bolts.body','rear_body','rear_crossmember_bracket_bolts','thread',(BX,BY,BZ),(0,0,-1),1.0,M2,'itself')
j('rear_brake_pipe.subframe','rear_subframe','rear_brake_pipe','clamp',(9,FY,ZP),(0,-1,0),.7,'estimate','itself');j('rear_brake_pipe.hose','rear_brake_hose','rear_brake_pipe','thread',(hx,hy,HT),(0,0,1),.6,M1,'itself')
j('rear_brake_pipe.joint','rear_brake_pipe_joint','rear_brake_pipe','thread',(BK[0]+.9,BK[1],BK[2]+.9),(0,0,1),.6,M1,'itself');j('rear_brake_pipe_joint.subframe','rear_subframe','rear_brake_pipe_joint','face',(BK[0],y0,BK[2]),(0,-1,0),2.0,M1,'itself')
j('rear_brake_pipe_joint.hose','rear_brake_hose_r','rear_brake_pipe_joint','thread',(-hx,hy,HT),(0,0,1),.6,M1,'itself');j('rear_brake_hose.subframe','rear_subframe','rear_brake_hose','clamp',(hx,hy,hz),(0,0,-1),1.2,M1,'itself')
json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../joints2/rsub.json'),'w'),indent=1)
save('rsub')
# ------------------------------------------------ overlaps with the free spaces, the neighbours and each other (cm3; empty = none)
EX=hp.EXH;ep_=[A(*q) for q in EX['after']]+[A(*EX['flange2'])]
KEEP={'shaft':c.X(-66,66,RY,hp.AZ,hp.R_SHAFT_R,40),'exhaust 3.4':c.pipe([A(*EX['pre'][1])]+ep_,3.4,24),'spring':c.rod(hp.R_SHOCK['eye'],hp.R_SHOCK['top'],5.8,30),'spring_r':mir(c.rod(hp.R_SHOCK['eye'],hp.R_SHOCK['top'],5.8,30)),
 'prop':c.rod(hp.PROP['front'],hp.PROP['rear'],hp.PROP['flange_r'],24)+c.Y(hp.PROP['rear'][1],hp.PROP['flange_y']+1,0,hp.PROP['rear'][2],hp.PROP['flange_r'],24),'nose':c.Y(hp.PROP['flange_y'],RY,0,DF['pinion'][1],5.6,30),
 'mounts':U_(both([c.Z(*DF['mount_z'],mx,my,4.4,30)-c.Z(-45,-30,mx,my,.62,20)])),'diff':c.hull(c.X(-9,9,RY,DF['axis'][2],9.5,30),c.X(-9,9,RY+8,DF['axis'][2],7.8,30)),'diff arms':U_(both([c.hull(c.Z(-40,-35,mx,my,3,20),c.Z(-42,-36,8,RY+9,5,20))]))-U_(both([c.Z(-45,-30,mx,my,.62,20)])),'ppf':c.M.cube((6.4,46,9.8)).translate((-11.2,RY-60,-52.9)),'tank':c.M.cube((84,28.5,30)).translate((-42,RY-25-28.5,-38))}
for n,g in DONE.items():
    r={k:round((g^v).volume(),2) for k,v in KEEP.items()};r={k:v for k,v in r.items() if v>.001};print('KEEP',n,r)
with bpy.data.libraries.load(WORK+'/c_RC.blend') as(x,y):y.objects=list(x.objects)
for o in y.objects:
    try:q=c.solid(o)
    except AssertionError:print('open mesh',o.name);continue
    for n,g in DONE.items():
        v=(g^q)
        if v.volume()>.002:b=v.bounding_box();print('RC',n,o.name,round(v.volume(),3),[round(float(w),1) for w in b])
K=list(DONE)
for i,a in enumerate(K):
    for b in K[i+1:]:
        v=DONE[a]^DONE[b]
        if v.volume()>.002:print('OWN',a,b,round(v.volume(),3),[round(float(w),1) for w in v.bounding_box()])
