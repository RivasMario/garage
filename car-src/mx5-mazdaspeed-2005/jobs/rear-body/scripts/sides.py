"""Sills under the doors and the inner quarters behind them (door jamb, side wall, ledge for the cover, belt pocket and tower). Built for the driver's side, the other one is x mirrored; only the harness hole and the hollow round the filler pipe are left out there."""
from start import *
import ast
# pressing tools of the front rails (F: a spot on a face, tidy: even triangles, tapped: threaded hole), taken from their source so that they exist once
_s=open(ROOT+'/body/frame_rails.py').read()
for _n in ast.parse(_s).body:
    if getattr(_n,'name','') in('rr','F','tidy','tapped'):exec(ast.get_source_segment(_s,_n).replace('for k in r[2]]','for k in r[2] if len(k)==3]'))
C=m3.CrossSection;R_=ARCH_R+T;LAP=.02
def box(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl(r,x0,x1,n=140):return rod((x0,RY,RZ),(x1,RY,RZ),r,n)
def alongx(c,x0,x1):return c.extrude(x1-x0).transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))       # outline (y,z)
def alongy(c,y0,y1):return c.extrude(y1-y0).transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))      # outline (x,z)
def soft(c,r,k=20):return c.offset(-r,m3.JoinType.Round,2,k).offset(r,m3.JoinType.Round,2,k)                  # outer corners rounded
def ay(z,r=R_):return RY-math.sqrt(max(0,r*r-(z-RZ)**2))                                                       # front of the arch at height z
class Part:
    def __init__(s,g):s.g=g;s.add=[];s.cut=[];s.late=[];s.post=[]
    def bend(s,a,b,e1,e2,r=.55):
        """rounds the bend between two sheets: a-b the outer edge, e1, e2 directions of the sheets away from it"""
        a,b,e1,e2=[np.array(v,float) for v in(a,b,e1,e2)];d=b-a;l=np.linalg.norm(d);d/=l
        def q(o,k,ex):                                    # square between corner and circle centre, less the circle
            c=a+(e1+e2)*r;pts=np.array([p+x*(e1*i+e2*j)*(r-o)+p0 for p0 in(a+(e1+e2)*o,) for p in(-d*ex,d*(l+ex)) for x in(1,) for i in(-k,1) for j in(-k,1)]);return M.hull_points(pts)-rod(c-d*(ex+.1),c+d*(l+ex+.1),r-o,16)
        s.cut.append(q(0,.03,0));s.add.append(q(T,.05,0))
    def press(s,p,n,u,w,l,r,h,e=None,k=4,fine=True):
        """bead w x l pressed h deep away from n; h<0: raised towards n"""
        f=F(p,n,u);e=min(e or 9,max(.3,abs(h)*1.1));H=abs(h)
        A=[(e,.06),(e,0),(e*.64,-H*.38),(e*.24,-H*.86),(0,-H)] if fine else [(e,.06),(e,0),(0,-H)];B=[(e+.05,-T+.06),(e+.05,-T),(.07,-T-H)];k=min(k,3)
        if h<0:f=f.at(0,0,-T);f=F(f.p,-f.n,f.u)
        s.cut.append(f.solid(w,l,r,A,k));s.add.append(f.solid(w,l,r,B,k))
    def hole(s,p,n,u,w,l,r=9,lip=.45,k=6,dep=0):
        k=min(k,4 if w>3 else 3)
        f=F(p,n,u).at(0,0,-dep)
        if lip:s.add.append(f.solid(w,l,r,[(.2,-T+.08),(.2,-T-lip)],k))
        s.late.append(f.solid(w,l,r,[(.2,.3),(.2,0),(0,-.2),(0,-T-lip-.5)] if lip else [(0,.3),(0,-T-.3)],k))
    def pit(s,p,n,u,w,l,r=9,k=5):
        """hole into the closed box: edge of the sheet, dark behind it"""
        f=F(p,n,u);s.late+=[paint(f.solid(w,l,r,[(0,.2),(0,-1.2)],k),'bore'),f.solid(w,l,r,[(.11,.2),(.11,0),(.03,-.08),(.03,-T)],k)]
    def plug(s,p,n,r):
        """rubber plug in a round hole"""
        f=F(p,n,(0,1,0) if abs(n[1])<.5 else (0,0,1));q=lambda h:f.p+f.n*h;N=12;s.late_add=getattr(s,'late_add',[])+[paint(union([rod(q(-.05),q(.1),r+.3,N),rod(q(.09),q(.17),r+.3,N,r+.12)])-rod(q(.08),q(.3),r-.1,N,r-.02),'rubber')]
    def spot(s,p,n):f=F(p,n,(0,0,1) if abs(n[1])>.5 else (0,1,0));s.add.append(rod(f.p-f.n*.06,f.p+f.n*.05,.32,5,.22))
    def done(s,tol=.02):
        g=union([s.g]+s.add);g=cut(g,s.cut);g=cut(union([g]+s.post),s.late);g=union([g]+getattr(s,'late_add',[]));return g.simplify(tol)
# measured on the inside of rear_fender and side_step_molding (exterior.blend) with rays, y: value
P_=P
def tab(d):k=sorted(d);return lambda y:float(np.interp(y,k,[d[i] for i in k]))
RX=tab({80:75.9,84.6:74.28,88:74.31,90:74.42,93:74.6,96:74.82,100:75.12,107:75.55,115:75.82,124:75.9})            # upper corner: inside of the fender's upright return
ZS=tab({80:-55.3,84.6:-55.93,90:-55.89,100:-55.81,107:-55.76,115:-55.7,124:-55.61,132:-55.5,140:-55.33,156:-54.83,165:-54.54,171:-54.36,183:-53.98,192:-53.66,196:-53.51,200:-53.34,203:-53.2,205.5:-53.09})   # step: on the fender's lower flange
XW=tab({80:71.0,84.6:70.6,88:70.85,90:71.05,93:71.4,96:71.76,100:72.2,107:72.88,115:73.3,175:73.1,183:72.87,196:72.87,200:72.65,203:72.25,205.5:71.65})     # wall under the step: inboard of that flange's edge
SX=tab({80:74.3,84.6:73.7,88:73.75,90:73.98,93:74.4,96:74.75,100:74.95,107:75.5,196:75.5,200:75.3,203:74.95,205.5:74.4})                             # outer end of the step: inside the fender
EX=tab({80:72.6,84:72.85,88:73.2,90:73.5,93:73.68,96:74.05,100:74.52,107:75.25,110:75.5,192:75.25,200:75.0,203:74.55,205.5:74.1})   # lip: inside the side step
# ------------------------------------------------------------------ sill
XP,ZP=PINCH;YE_=SILL_END;YS_=SILL_START                                # in front of YS_ the front pillar's foot goes on with the same section
def corners(y):
    b=SZ(y);r=RX(y);return [(62.6,b+.6),(62.6,SILL_TOP),(r,SILL_TOP),(r,-48.7),(min(SX(y),r+.6),-52.5),(SX(y),ZS(y)),(XW(y),ZS(y)),(XW(y),b),(63.6,b)]
RAD=(.35,.5,.5,.6,2.5,.4,.32,.4,.35)
def outline(y,o=0,n=2):
    """corners rounded; o: inset, same number of points at every y"""
    P=np.array(corners(y),float);k=len(P);d=np.roll(P,-1,0)-P;d/=np.linalg.norm(d,axis=1)[:,None];nn=np.c_[d[:,1],-d[:,0]];out=[]      # clockwise: inside to the right
    for i in range(k):
        a,b=d[i-1],d[i];na,nb=nn[i-1],nn[i];m=(na+nb)/(1+na@nb);t=a[0]*b[1]-a[1]*b[0];r=RAD[i];r=r-o if t<0 else r+o;r=max(r,.05);p=P[i]+m*o
        if o:out.append(p);continue                       # plain corners in the closed room
        c=p+m*r*(1 if t<0 else -1);s=1 if t<0 else -1
        A,B=-na*s,-nb*s;w=math.acos(max(-1,min(1,A@B)))
        m=1 if i in(0,6,7,8) else n                       # hidden corners at the bottom: plain
        for j in range(m+1):q=j/m;v=(math.sin((1-q)*w)*A+math.sin(q*w)*B)/max(math.sin(w),1e-9) if w>1e-6 else A;out.append(c+v*r)
    return out
def sill():
    # hollow at the open front end only (to y 90.5, where a diaphragm closes it); behind that nobody can look in and every hole is a dark pit
    ys=sorted({YS_,85.2,88,90,93,96,100,103.5,107,111,115,120,124,132,140,148,156,165,171,177,183,192,196,200,203,YE_});R=lambda o,ya,yb:[[(x,y,z) for x,z in outline(min(max(y,YS_),YE_),o)] for y in [ya]+[q for q in ys if ya+.4<q<yb-.4]+[yb]]
    o=R(0,YS_,YE_);o=[[(x,YS_-.5,z) for x,_,z in o[0]]]+o+[[(x,YE_+.5,z) for x,_,z in o[-1]]];g=(loft(o)^box(55,80,YS_,YE_,-70,-40))-loft(R(T,YS_-1,90.5))
    lip=[[(XW(y)-.6,y,SZ(y)),(EX(y)-.1,y,SZ(y)),(EX(y),y,SZ(y)+.1),(EX(y)-.1,y,SZ(y)+T),(XW(y)-.6,y,SZ(y)+T)] for y in ys];g=union([g,loft(lip)])
    zb=lambda y,o=0:SZ(y)+o
    pr=[[(XP-T,y,SZ(y)+.1),(XP-T,y,ZP),(XP+T,y,ZP),(XP+T,y,SZ(y)+.1)] for y in [YS_]+[q for q in ys if YS_+.4<q<203]+[204]]
    P=Part(union([g,loft(pr)]));up=(0,0,1);yy=(0,1,0)
    for a,b in JACK_Y:                                    # jacking points: doubled flange with foot, two notches
        m=(a+b)/2;l=b-a+4;s=(SZ(b)-SZ(a))/(b-a);f=F((XP,m,SZ(m)),(0,s,-1),yy);P.add.append(f.solid(2.7,l,.9,[(0,-.1),(0,.12),(-.08,.2)],5))
        P.add.append(M.hull_points(np.array([(XP+q*(T+.2),m+w,z) for q in(-1,1) for w,z in((-l/2+.4,SZ(m)),(l/2-.4,SZ(m)),(l/2-1.1,ZP+.5),(-l/2+1.1,ZP+.5))])))
        for y in(a,b):P.late.append(rod((XP-2,y,ZP),(XP+2,y,ZP),.55,20));P.late.append(rod((XP-2,y,ZP-.3),(XP+2,y,ZP-.3),.8,20))
    for y,d in((204.,-1),):P.late.append(alongx(csg.cs([(y-d,ZP-1),(y+1.6*d,ZP-1),(y-d,ZP+1.6)][::d]),XP-1,XP+1))
    # bottom: drain slots, plugs
    def slot(p,n,w,l,r):P.pit(p,n,yy,w,l,r,2)
    for y in(86,120,154,200.5):slot((66.8,y,SZ(y)),(0,0,-1),.8,1.8,.4)
    for y in(168,):P.plug((66.8,y,SZ(y)),(0,0,-1),.8)
    # clips of the side step: holes through the lip, and through the step where the upper row reaches in
    for i in(2,3,4,5):x,y,z=P_('exterior',f'side_step_clips.low{i}');P.late.append(rod((x,y,z-.8),(x,y,z+.7),.38,14))
    for i in range(2,11):x,y,z=P_('exterior',f'side_step_clips.top{i}');P.late.append(paint(rod((x,y,ZS(y)-.3),(x,y,ZS(y)+2.9),.5,10),'bore'))
    x,y,z=P_('exterior','side_step_fasteners.rear')       # tab for the rear fastener, faces rearward
    c=soft(csg.cs([(XW(y)-.2,SZ(y)+.1),(74.3,SZ(y)+.1),(74.3,z+1.05),(XW(y)-.2,z+1.05)]),.4)
    P.add.append(alongy(c,y-T,y));P.late.append(rod((x,y-.8,z),(x,y+.4,z),.38,14))
    # top: three beads under the scuff plate, clip holes, plug
    for a,b in((93,115),(121,143),(149,166)):P.press((70.0,(a+b)/2,SILL_TOP),up,yy,2.4,b-a,1.2,.28,.45,4)
    for y in(90,118,146,169):slot((70.0,y,SILL_TOP),up,.8,.8,.12)
    for y in(181,187):P.plug((70.5,y,SILL_TOP),up,.8)
    # inner side below the floor flange
    for y in(178,):P.plug((62.6,y,-56.0 if y<170 else -54.9),(-1,0,0),.65)
    # closed end
    P.press((67.4,YE_,-51.6),(0,1,0),(1,0,0),2.6,5.4,1.1,.25,.45,5)
    for y in np.arange(86,204,12):
        if not any(a-2.6<y<b+2.6 for a,b in JACK_Y):P.spot((XP+T,y,ZP+.75),(1,0,0))
    return P.done(.012)
# ------------------------------------------------------------------ inner quarter
QX=66.05;JY=JAMB_Y;XI=BULK_X;(TY0,TY1),TZ,TF=TOWER_BOX['y'],TOWER_BOX['top'],TOWER_BOX['floor'];LT=COVER_PAD[2];CX0,CX1,CY0=57.0,63.9,186.8;HY=193.7
_f=FLANGE(300);_f=_f[_f[:,1]<TY1+3]
_f[:,0]+=.04*np.cos(np.clip((_f[:,1]-209.2)/3.2,-1,1)*math.pi/2)**2                       # soft_top has a facet corner here, .06 outside of FLANGE; nothing left of it at TY1
_yy=np.r_[JY,_f[:,1]];_g=(_f[8,2]-_f[0,2])/(_f[8,1]-_f[0,1])*.62
FX=lambda y:float(np.interp(y,_yy,np.r_[_f[0,0]+.02,_f[:,0]]));FZ=lambda y:float(np.interp(y,_yy,np.r_[_f[0,2]-_g*(_f[0,1]-JY),_f[:,2]]));low=lambda y:FZ(y)-LEDGE_DROP
# inboard edge of the fender's return round the door opening: x at height z; (y,z) of its foot
LX=tab({-47.5:75.89,-46.7:75.89,-46.3:75.92,-45.4:76.0,-44.35:76.12,-42.9:76.33,-40.9:76.65,-39.7:76.9,-36.9:77.5,-34.5:77.95,-32:78.54,-28:79.38,-24:80.09,-20:80.58,-16:80.81,-12:80.68,-8:80.1,-4:78.96,0:77.03,2:75.68,3:74.91})
_c=np.array([(166,-46.15),(170.5,-45.4),(174,-44.35),(177.5,-42.9),(180.7,-40.9),(182.3,-39.7),(185,-36.9),(188.3,-32),(190.1,-28),(191.0,-24),(191.5,-20),(191.85,-16),(191.85,-12),(191.6,-8),(191.3,-4),(190.3,0),(189.4,2),(188.8,3)])
_d=np.gradient(_c,axis=0);_d/=np.linalg.norm(_d,axis=1)[:,None];_o=_c+np.c_[-_d[:,1],_d[:,0]]*1.15
front=lambda z:float(np.interp(z,_o[:,1],_o[:,0])) if z>_o[0,1] else float(_o[0,0])
back=lambda z:float(np.interp(z,_c[:,1],_c[:,0]))-.12                                                              # rear end of the flange on that return
def jambend(zs):
    """outer end of the jamb, three lofts over z: ribbon along the fender's return, face angled back to it where the return stands behind the face, small fillet where the ribbon runs forward"""
    A,B,D=[],[],[]
    for z in zs:
        x=LX(z)-.03;o=front(z);yb=max(back(z),JY+T);yt=max(JY,min(o+.02,yb-.3));k=(x-T-.85,JY);ya=min(o,yb-.3)
        A.append([(x-T,ya),(x,ya),(x,yb),(x-T,yb)])
        c=np.array(k);d=np.array((x-.02,yt))-c;e=c+d;l=np.linalg.norm(d);d/=l;n=np.array((-d[1],d[0]));w=math.atan2(d[1],d[0]);t=max(.02,1.1*math.tan(w/2));h=T*math.tan(w/2)
        B.append([(x-3.2,JY),tuple(c-(t,0)),tuple(c-(t*.3,0)+d*t*.3),tuple(c+d*t),tuple(e),tuple(e+n*T),(c[0]-h,JY+T),(x-3.2,JY+T)])
        r=max(.03,min(.35,(JY-o-.3)*.6));y0=max(JY,min(o+.1,yb-.2))+.045*(.35-r)/.32;q=(x-T-r,y0-r)
        D.append([(q[0],y0+.05),*[(q[0]+r*math.sin(v),q[1]+r*math.cos(v)) for v in np.radians(np.linspace(0,90,4))],(x-T+.05,q[1]),(x-T+.05,y0+.05)])
    g=[]
    for L in(A,B,D):
        P=[[(x,y,z) for x,y in l] for l,z in zip(L,zs)];g.append(loft([[(x,y,z-.4) for x,y,z in P[0]]]+P+[[(x,y,z+.4) for x,y,z in P[-1]]]))
    return union(g)
def belt_slot(P):
    """slot for the belt in the tower's top, open through the front: the sheet folds down round it. Swept along the edge: u away from the slot, n out of the tower"""
    (x0,x1),(ya,yb)=BELT_SLOT['x'],BELT_SLOT['y'];r=1.0;R=.7;E=.35;q=np.radians(np.linspace(0,90,5));H=[]
    H+=[((x1,TY0,z),(1,0,0),(0,-1,0)) for z in(-1.,.6,2.2,3.8,TZ-R)]+[((x1,TY0+R-R*math.cos(a),TZ-R+R*math.sin(a)),(1,0,0),(0,-math.cos(a),math.sin(a))) for a in q[1:]]
    H+=[((x1-r+r*math.cos(a),yb-r+r*math.sin(a),TZ),(math.cos(a),math.sin(a),0),(0,0,1)) for a in q]
    H+=[(((x0+x1)/2+k,yb,TZ),(0,1,0),(0,0,1)) for k in(1.,-1.)]
    H+=[((2*(x0+x1)/2-p[0],p[1],p[2]),(-u[0],u[1],u[2]),m) for p,u,m in H[:-2][::-1]]
    a=np.radians(np.linspace(0,90,5));prof=[(E+.05,0)]+[(E-E*math.sin(t),-E+E*math.cos(t)) for t in a]+[(0,-.8),(.05,-.85),(T-.05,-.85),(T,-.8)]+[(E-(E-T)*math.cos(t),-E+(E-T)*math.sin(t)) for t in np.radians((0,45,90))]+[(E+.05,-T)]
    sw=lambda pr:loft([[tuple(np.array(p,float)+np.array(u,float)*i+np.array(m,float)*j) for i,j in pr] for p,u,m in H])
    P.late.insert(0,box(x0,x1,ya-.02,yb-r,-1.5,TZ+1));c=C.square((x1-x0,yb-ya+3)).translate((x0,ya-3))
    pl=(c.offset(-r,m3.JoinType.Round,2,16).offset(r+E,m3.JoinType.Round,2,16)^C.square((20,20)).translate((50,ya)))
    P.cut.append(pl.extrude(TZ+2.1).translate((0,0,-1.1))-box(50,70,ya+T+1.2,yb+1,-2,TZ-1.));P.post.append(sw(prof))
def quarter(s):
    A=lambda *p:np.array(p,float);arch=cyl(R_,X0_-30,95,200);xx,yy,zz,n=(1,0,0),(0,1,0),(0,0,1),(-1,0,0)
    prof=[(y,low(y)) for y in np.linspace(JY,TY1,12)];slab=lambda x0,x1,o0,o1:alongx(csg.cs([(y,z+o0) for y,z in prof]+[(y,z+o1) for y,z in prof[::-1]]),x0,x1)        # sheet that follows the low ledge
    zs=[-47.5,-46.1,-45.4,-44.35,-42.9,-41.2,-39.4,-37,-34.6,-32,-29.6,-27,-24.4,-21.8,-19.2,-16.6,-14,-11.6,-9,-6.4,-4,-2,0,1.4,2.6]
    corner=(jambend(zs)^box(60,90,150,200,-47.5,zs[-1]))-box(60,FX(JY)+.08,180,JY+1,low(JY)-.01,9)
    jam=alongy(csg.cs([(QX,-47.5)]+[(LX(z)-2.9,z) for z in zs]+[(FX(JY)+.1,2.6),(FX(JY)+.1,low(JY)),(QX,low(JY))]),JY,JY+T)
    fp=[(172.4,-47.5),(182.5,-34.1),(188.2,-30.95),(JY+.2,-30.95),(JY+.2,low(JY)),(HY+.1,low(HY)),(HY+.1,LT-.1),(TY0,LT-.1),(TY0,TZ),(TY1,TZ),(TY1,-47.5)]
    wall=alongx(soft(csg.cs(fp),.0001),QX,QX+T)-arch
    wall=wall-alongx(csg.cs([(SILL_END+.6,-48),(TY1+1,-48),(TY1+1,-46.4),(SILL_END+1.6,-46.4)]),QX-1,QX+3)
    P=Part(union([jam,corner,wall]));ad=P.add.append
    # foot on the sill
    ad(box(QX,QX+1.45,172.4,SILL_END-.2,-47.5,-47.5+T));ad(box(QX,75.0,JY,JY+1.5,-47.5,-47.5+T))
    ad(box(LX(-47.5)-1.4,LX(-47.5)-.1,167,JY+T,-47.5,-47.5+T)-box(60,90,160,170,-50,-40)*1 if 0 else box(LX(-47.5)-1.4,LX(-47.5)-.1,166.2,JY+T,-47.5,-47.5+T))
    P.bend((QX,JY,-30.6),(QX,JY,low(JY)-.4),xx,yy,.6)
    # flange on the wheelhouse
    ring=(cyl(R_+T,QX,QX+1.6)-arch)^box(QX,90,200,TY1,-46.4,0);ad(ring)
    r=.45;t=np.radians(np.linspace(0,90,6));rg=lambda o:rev([(R_+o-.03*(o==0),QX+o-.03*(o==0))]+[(R_+r-(r-o)*math.cos(v),QX+r-(r-o)*math.sin(v)) for v in t],(0,RY,RZ),(1,0,0),200)^box(60,80,200,TY1,-46.4,0)
    P.cut.append(rg(0));ad(rg(T))
    # ---- low ledge under the rain rail with the upright flange
    pl=csg.cs([(CX1-T,JY),(FX(JY)-1,JY)]+[(FX(y)-1,y) for y in np.linspace(TY0,TY1,13)]+[(QX,TY1),(QX,TY0),(LEDGE_X-T,TY0),(LEDGE_X-T,HY+T),(CX1-T,HY+T)]).extrude(20).translate((0,0,-6))
    ad(slab(60,76,-T,0)^pl)
    ps=[(FX(y),y) for y in [JY,190.8,192.6,194.6,196.7]+list(np.linspace(198.81,TY1,13))];d=np.gradient(np.array(ps),axis=0);d/=np.linalg.norm(d,axis=1)[:,None];R=[]
    for (x,y),(a,b) in zip(ps,d):
        if y in(JY,TY1):a,b=0,1                           # square cut at the ends
        nx,ny=(b,-a);rr=.5;z0=low(y);z1=FZ(y)+FLANGE_UP;q=np.radians(np.linspace(0,90,4));zz_=lambda o:low(min(max(y+ny*o,JY),TY1))-z0;L=[(-1.6,z0-T+.02+zz_(-1.6)),(-rr,z0-T+zz_(-rr))]+[(T-(rr+T)+(rr+T)*math.sin(v),z0+rr-(rr+T)*math.cos(v)) for v in q[1:]]+[(T,z1-.08),(T-.08,z1),(.08,z1),(0,z1-.08)]+[(-rr+rr*math.sin(v),z0+rr-rr*math.cos(v)) for v in q[::-1]]+[(-1.6,z0-.02+zz_(-1.6))]
        if y==TY1:y=TY1
        R.append([(x+nx*o,(y+ny*o),z) for o,z in L])
    R=[[(x,y-3,z) for x,y,z in R[0]]]+R+[[(x,y+3,z) for x,y,z in R[-1]]];ad(loft(R)^box(60,80,JY,TY1,-10,20))
    P.bend((QX+.3,JY,low(JY)),(FX(JY)-.2,JY,low(JY)),yy,(0,0,-1),.45)
    ad(box(CX1-T,QX+.1,JY,JY+T,low(JY)-1.4,low(JY)))      # edge towards the belt pocket
    ad(slab(CX1-T,CX1,-1.4,0)^box(60,70,JY,HY+T,-9,9))
    # ---- top ledge for the cover, notch for the cover's hood at its outer front corner
    e=1.4;ad(csg.cs([(CX0,CY0),(CX1,CY0),(CX1,HY),(LEDGE_X,HY),(LEDGE_X,TY0+T),(CX0,TY0+T)]).extrude(T).translate((0,0,LT-T)))
    ad(box(CX0,CX0+T,CY0,TY0+T,LT-e,LT));ad(box(CX0,CX1,CY0,CY0+T,LT-e,LT));ad(box(CX1-T,CX1,CY0,HY+T,LT-e,LT));ad(box(CX1-T,CX1,JY,HY+T,low(JY)-.1,LT))
    ad(box(CX1-T,LEDGE_X,HY,HY+T,low(HY)-T,LT));ad(slab(LEDGE_X-T,LEDGE_X,-T,12)^box(60,75,HY,TY0+T,-9,LT));ad(slab(QX,LEDGE_X,-T,12)^box(60,75,TY0,TY0+T,-9,LT))
    dn=(0,0,-1);rb=.5
    P.bend((CX0,CY0,LT),(CX0,TY0-.02,LT),xx,dn,rb);P.bend((CX0,CY0,LT),(CX1,CY0,LT),yy,dn,rb);P.bend((CX1,CY0,LT),(CX1,HY,LT),n,dn,rb);P.bend((CX1,HY,LT),(LEDGE_X,HY,LT),yy,dn,rb);P.bend((LEDGE_X,HY,LT),(LEDGE_X,TY0+T,LT),n,dn,rb)
    ad(box(CX1-rb,CX1,HY,HY+rb,LT-.8,LT));q=[];[(P.bend(a,b,c,dn,rb),q.append(P.cut.pop()),P.add.pop()) for a,b,c in(((CX1,HY-1,LT),(CX1,HY+rb,LT),n),((CX1-rb,HY,LT),(CX1+1,HY,LT),yy))];P.cut.append(q[0]^q[1]^box(CX1-rb,CX1,HY,HY+rb,0,9))      # inner corner
    P.bend((LEDGE_X,HY,low(HY)),(LEDGE_X,HY,LT),n,yy,rb);P.bend((CX0,CY0,LT-e),(CX0,CY0,LT),xx,yy,rb);P.bend((CX1,CY0,LT-e),(CX1,CY0,LT),n,yy,rb)
    # ---- belt pocket and tower
    ad(box(XI,QX+T,TY0,TY1,TZ-T,TZ))                                                                    # top
    ad(box(XI,QX+T,TY1-T,TY1,TF-T,TZ))                                                                  # back
    ad(box(XI,QX+.1,TY0,TY0+T,-1,TZ));ad(box(XI,QX+.1,TY0,TY0+1.2,-1,-1+T))                              # front above the opening, edge turned in
    ad(box(XI,QX+.1,RISER_Y,TY1,TF-T,TF));ad(box(XI,QX-T-.05,RISER_Y,RISER_Y+T,-34.1,TF))                # floor, drop panel down to the turned edge of the floor shelf
    yo=203.0;zo=SHELF
    side=csg.cs([(TY0,TZ),(TY1,TZ),(TY1,TF-T),(RISER_Y,TF-T),(RISER_Y,zo),(yo,zo),(yo,-1),(TY0,-1)]).offset(-.8,m3.JoinType.Miter,4).offset(.8,m3.JoinType.Miter,4)
    ro=soft(csg.cs([(TY0-3,-1),(yo,-1),(yo,zo),(TY0-3,zo)]),1.2,28)                                      # the opening, corners rounded
    side=csg.cs([(TY0,TZ),(TY1,TZ),(TY1,TF-T),(RISER_Y,TF-T),(RISER_Y,zo),(TY0-.2,zo),(TY0-.2,-1),(TY0,-1)])-ro
    ad(alongx(side,XI,XI+T));rim=(ro.offset(T,m3.JoinType.Round,2,28)-ro)^m3.CrossSection([[(TY0,zo-T),(yo+T,zo-T),(yo+T,-1),(TY0,-1)]]);ad(alongx(rim,XI,XI+1.3))
    P.bend((XI,yo,zo+1.1),(XI,yo,-2.1),xx,yy,.45)
    P.bend((XI,TY0,TZ),(QX+T,TY0,TZ),yy,dn,.7);P.bend((XI,TY1,TZ),(QX+T,TY1,TZ),(0,-1,0),dn,.7);P.bend((XI,TY0,TZ),(XI,TY1,TZ),xx,dn,.7);P.bend((QX+T,TY0,TZ),(QX+T,TY1,TZ),n,dn,.7)
    P.bend((XI,TY0,-1),(XI,TY0,TZ),xx,yy,.7);P.bend((XI,TY1,TF-T),(XI,TY1,TZ),xx,(0,-1,0),.7);P.bend((QX+T,TY0,LT),(QX+T,TY0,TZ),n,yy,.7);P.bend((QX+T,TY1,low(TY1)),(QX+T,TY1,TZ),n,(0,-1,0),.7)
    P.bend((XI,RISER_Y,TF),(QX-T-.05,RISER_Y,TF),yy,dn,.6)
    # the bulkhead's riser and shelf have their own flanges, they lie on the inner wall at x 55.45..55.7
    if s>0:                                               # hollow round the filler pipe, which passes the lower rear corner
        c=[(51.4,208.2,-21.6,4.25),(54.0,213.4,-20.9,4.25),(53.4,219.5,-19.0,4.25),(54.9,211.0,-22.0,3.3),(55.2,214.5,-21.6,3.6)];hw=lambda o:csg.hull(*[ball(q[:3],q[3]+o,20) for q in c])
        P.cut.append(hw(0));P.shell=(hw(T)-hw(0))^box(XI,QX,RISER_Y,TY1,TF,-5)
    # ---- threads: plates and weld nuts on the hidden side
    dn_=(0,0,-1)
    def nut_(p,nn,r,plate=None,h=1.0,af=None):
        p=A(*p);nn=A(*nn);b=p-nn*T;af=af or r*1.72+.12
        if plate:f=F(b,-nn,(0,1,0));P.post.append(f.solid(plate[0],plate[1],.7,[(0,-.05),(0,.2),(-.07,.25)],4));b=b-nn*.25
        P.post.append(paint(rod(b+nn*.05,b-nn*h,af,6),'steel'));P.late.append(tapped(p,nn,r,T+.25*bool(plate)+h+.3,1))
    nut_(BELT['top'],zz,.55,(5.2,7.0),1.1);nut_((BELT['retractor']),n,.55,(4.4,3.2),1.0);nut_(BELT['retractor_screw'],n,.3,(2.4,2.4),.6);nut_(BELT['lower'],n,.55,(4.8,4.8),1.0)
    if s<0:P.late.append(rod((60.0,212.5,-18.0),(60.0,215.5,-18.0),1.6))                    # the wiring harness goes from the belt pocket into the trunk here
    if s<0:P.late.append(box(XI-.1,60.1,208.8,211.9,TF-T-.2,TF+.01))                    # room for trunk_floor's lug with the fuel filter's thread, at the same height
    nut_(COVER_PAD,zz,.25,None,.5)
    for q in TRIM_HOLES['wall']:nut_(q,n,.3,None,.6)
    nut_(TRIM_HOLES['top'],zz,.3,None,.6)
    if s>0:q=HARNESS_SIDE;P.late.append(rod((q[0]-.6,*q[1:]),(q[0]+1.4,*q[1:]),1.2,28));x,y,z=HARNESS_BACK;P.late.append(rod((x-.8,y,z),(x+.9,y,z),1.35,28));x,y,z=HARNESS_PILLAR;P.late.append(rod((x,y-.8,z),(x,y+.8,z),1.3,28))
    if s>0:
        for a_,b_,d_ in((HARNESS_BACK,LIGHT_BACK,(.85,0,0)),(HARNESS_PILLAR,LIGHT_PILLAR,(0,.8,0))):P.late.append(csg.hull(*[rod(np.array(q)-d_,np.array(q)+d_,.65,24) for q in(a_,b_)]))
    if s>0:P.hole(HARNESS_HOLE,n,yy,.8,.8,.4,0,6)
    belt_slot(P)
    for q in SPEAKER_BOLTS:nut_((XI,q[1],q[2]),n,.3,None,.6)
    for x,_,z in STRIKER:nut_((x,JY,z),(0,-1,0),.4,None,.7)
    f=F((73.0,JY+T,sum(q[2] for q in STRIKER)/2),yy,zz);P.post.append(f.solid(5.4,9.0,1.0,[(0,-.05),(0,.2),(-.07,.25)],5))      # striker plate, welded behind the jamb
    x,y,z=TOP_STUDS[0];v=A(-1,-.018,0);v/=np.linalg.norm(v);p=A(x,y,z);P.post+=[paint(rod(p+v*-(T+.12),p+v*-(T-.05),.62,12),'zinc'),csg.thread(p-v*(T),p+v*1.5,.29,.25,'zinc',8)]
    # ---- side wall: beads away from the cabin, access holes, harness hole
    for z,a,b in((-44.2,177.6,187.8),):P.press((QX,(a+b)/2,z),n,yy,1.1,b-a,.55,.4)
    for z,a,b in((-44.4,195.4,204.4),(-28.4,199.6,207.8)):P.press((QX,(a+b)/2,z),n,yy,1.0,b-a,.5,.38) if z<-40 else None
    P.press((QX,196.0,-20.5),n,zz,1.1,7.4,.55,.4);P.press((QX,195.6,-6.4),n,zz,1.0,8.0,.5,.4)
    P.hole((QX,199.8,-38.4),n,yy,6.6,8.6,3.2,.45,7)                                                      # access into the quarter
    P.hole((QX,210.4,-9.0),n,zz,3.2,6.4,1.6,.4,7);P.hole((QX,210.8,-20.4),n,zz,2.6,2.6,1.3,.4,7);P.hole((QX,199.6,-1.8),n,yy,1.6,1.6,.8,0,6)
    if s>0:
        (y0,z_0),(y1,z_1),wd=(198.3,-11.4),(202.6,-13.7),2.2;P.hole((QX,(y0+y1)/2,(z_0+z_1)/2),n,(0,y1-y0,z_1-z_0),wd,math.hypot(y1-y0,z_1-z_0)+wd,1.1,.4,7);P.hole((QX,206.75,-16.0),n,yy,3.0,3.0,1.5,.4,7)
    # inner wall and back of the tower, floor, top
    P.press((XI,207.2,-19.4) if s<0 else (XI,204.4,-19.4),n,yy,1.1,9.4 if s<0 else 7.0,.55,.35)
    P.press((XI,207.4,3.4),n,yy,1.2,9.0,.6,.35);P.press((61.0,TY1,-4.6),yy,xx,1.2,7.2,.6,.35);P.press((61.0,TY1,1.6),yy,xx,1.2,7.2,.6,.35);P.press((61.0,TY1,-10.8),yy,xx,1.2,7.2,.6,.35)
    P.press((60.9,206.4,TF),zz,xx,4.6,6.8,1.2,.3,.5,5) if 0 else P.plug((61.6,206.0,TF),zz,.9)
    P.press((60.8,RISER_Y,-29.4),(0,-1,0),xx,1.4,7.6,.7,.35)
    P.press((60.4,197.4,LT),zz,yy,1.6,4.6,.8,.3);P.late.append(rod((66.7,197.6,LT-1),(66.7,197.6,LT+1),.45,14))
    # jamb
    f=(0,-1,0)
    P.press((71.6,JY,-37.8),f,zz,1.3,12.0,.65,.42);P.press((74.4,JY,-36.6),f,zz,1.0,9.0,.5,.35)
    if s<0:P.plug((69.2,JY,-26.6),f,.8)                                                   # driver's side: the harness passes here
    P.press((73.4,JY,-6.7),f,zz,3.8,5.6,1.5,.35,.45,5);P.hole((73.4,JY,-6.7),f,zz,1.9,2.8,.95,.3,6,.35);P.plug((68.5,JY,-11.6),f,.6);P.hole((71.6,JY,-46.0),f,xx,.8,1.8,.4,0,4)
    # drain at the low point of the ledge, welds
    P.late.append(rod((72.4,192.9,low(192.9)-1),(72.4,192.9,low(192.9)+1),.4,12))
    for y in(176,184,195,201):P.spot((QX+.95,y,-47.5+T),zz)
    for x in(68.6,74.0):P.spot((x,JY+1,-47.5+T),zz)
    P.spot((LX(-33.4)-T-.03,JY-.9,-33.4),n)
    for y,z in((183.2,-41.6),(179.6,-44.2),(174.4,-46.3)):P.spot((LX(z)-T-.03,y,z),n)
    for y,z in((180.4,-37.9),(186.0,-33.2)):P.spot((QX,y,z),n)
    for y in(194.6,203.5,208.5):q=F((FX(y)+.015,y,FZ(y)+1.3),(-1,0,0),zz);P.spot(q.p,(-1,0,0))
    base=P.done
    P.cut.append(arch)
    if s>0:P.post.append(P.shell)
    return P.done()
X0_=66.0
def thin(bm,L=2.97,tol=.004):
    """takes out points that only divide a flat face or a straight bend: the shape stays, no edge over L, no worse slivers"""
    import bmesh
    for _ in range(6):
        big=[e for e in bm.edges if e.calc_length()>3]
        if not big:break
        bmesh.ops.subdivide_edges(bm,edges=big,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    seen={}
    for f in bm.faces:seen.setdefault(frozenset(f.verts),[]).append(f)
    for q in seen.values():                               # loose double triangles without thickness
        if len(q)>1:[bm.faces.remove(f) for f in q]
    bm.verts.index_update();X=[tuple(v.co) for v in bm.verts];F_={i:(tuple(v.index for v in f.verts),f.material_index) for i,f in enumerate(bm.faces)};at_=[set() for _ in X]
    for i,(t,_) in F_.items():
        for v in t:at_[v].add(i)
    def info(t):
        a,b,c=(X[k] for k in t);u=[b[i]-a[i] for i in(0,1,2)];w=[c[i]-a[i] for i in(0,1,2)];n=(u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]);l=math.sqrt(n[0]**2+n[1]**2+n[2]**2)
        m=max(math.dist(a,b),math.dist(b,c),math.dist(c,a));return (n[0]/l,n[1]/l,n[2]/l) if l>1e-9 else None,l/m/m,m
    I={i:info(t) for i,(t,_) in F_.items()};todo=list(range(len(X)));n0=len(F_)
    for turn in range(4):
        k0=len(F_)
        for v in todo:
            fs=at_[v]
            if not fs or len({F_[i][1] for i in fs})>1 or any(I[i][0] is None for i in fs):continue
            nb={k for i in fs for k in F_[i][0]}-{v};best=None;p=X[v];worst=min(I[i][1] for i in fs)
            for u in nb:
                q=X[u];d=(q[0]-p[0],q[1]-p[1],q[2]-p[2])
                if any(abs(I[i][0][0]*d[0]+I[i][0][1]*d[1]+I[i][0][2]*d[2])>tol for i in fs):continue
                sh={i for i in fs if u in F_[i][0]}
                if len(sh)!=2 or len(nb&({k for i in at_[u] for k in F_[i][0]}-{u}))!=2:continue
                new={};ok=True;w=1
                for i in fs-sh:
                    t=tuple(u if k==v else k for k in F_[i][0]);j=info(t);o=I[i]
                    if j[0] is None or j[2]>L or j[1]<min(.35,worst*.9) or sum(a*b for a,b in zip(j[0],o[0]))<(.9995 if tol<.01 else .9975):ok=False;break
                    new[i]=(t,j);w=min(w,j[1])
                if ok and new and len({frozenset(t) for t,_ in new.values()}|{frozenset(F_[i][0]) for i in at_[u]-sh})==len(new)+len(at_[u]-sh) and(best is None or w>best[0]):best=(w,u,sh,new)
            if best:
                _,u,sh,new=best
                for i in sh:
                    for k in F_[i][0]:at_[k].discard(i)
                    del F_[i],I[i]
                for i,(t,j) in new.items():F_[i]=(t,F_[i][1]);I[i]=j;at_[u].add(i)
                at_[v]=set()
        if k0-len(F_)<20:break
    keep=[v for v in range(len(X)) if at_[v]];ix={v:i for i,v in enumerate(keep)};b=bmesh.new();vs=[b.verts.new(X[v]) for v in keep]
    for t,m in F_.values():b.faces.new([vs[ix[k]] for k in t]).material_index=m
    b.normal_update();print('  points taken out: triangles',n0,'->',len(F_));bm.free();return b
def even(o,L=2.7,eps=.0002,tol=.004):
    """flat fields joined, cut at even distances, then triangles: no edge over 3 cm and few slivers"""
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.6),use_dissolve_boundaries=False,verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'})
    for ax in(1,2,0):
        n=V([float(i==ax) for i in range(3)]);a=min(v.co[ax] for v in bm.verts);b=max(v.co[ax] for v in bm.verts)
        for c in np.linspace(a,b,int((b-a)/L)+2)[1:-1]:
            G=set()
            for f in bm.faces:
                q=[v.co[ax] for v in f.verts]
                if min(q)<c-.3 and max(q)>c+.3 and max(q)-min(q)>L+.05:G.add(f);G.update(f.edges);G.update(f.verts)
            if G:bmesh.ops.bisect_plane(bm,geom=list(G),dist=.002,plane_co=n*float(c),plane_no=n)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='SHORT_EDGE',ngon_method='BEAUTY')
    bmesh.ops.dissolve_degenerate(bm,dist=eps,edges=bm.edges[:]);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    flat=[e for e in bm.edges if len(e.link_faces)==2 and e.link_faces[0].material_index==e.link_faces[1].material_index and e.link_faces[0].normal.dot(e.link_faces[1].normal)>1-1e-6]
    bmesh.ops.beautify_fill(bm,faces=bm.faces[:],edges=flat,method='ANGLE')
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    open_=[e for e in bm.edges if len(e.link_faces)!=2]
    if open_:
        print('closing',[(len(e.link_faces),round(e.calc_length(),4),[round(c,2) for c in e.verts[0].co]) for e in open_][:6])
        for f in [f for e in open_ if len(e.link_faces)>2 for f in e.link_faces if f.calc_area()<1e-5]:
            if f.is_valid:bm.faces.remove(f)
        bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=6);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bad=sum(len(e.link_faces)!=2 for e in bm.edges);me=o.data
    if bad and eps:bm.free();return even(o,L,eps*.1 if eps>1e-6 else 0,tol)
    if not bad:bm=thin(bm,2.97,tol)
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free();me.update();me.set_sharp_from_angle(angle=math.radians(32));print(o.name,'open edges',bad,'triangles',len(me.polygons),'over 3 cm',sum((me.vertices[e.vertices[0]].co-me.vertices[e.vertices[1]].co).length>3 for e in me.edges));uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
    return o
if __name__=='__main__':
    O=[]
    for nm,b in(('sill',lambda s:sill()),('rear_quarter_inner',quarter)):
        for s,sd in((1,'left'),(-1,'right')):
            g=b(s);d=g.decompose();print(nm,sd,'pieces',len(d),[(round(c.volume(),3),np.round(c.bounding_box(),1).tolist()) for c in d[1:4]],'tris',g.num_tri(),'box',np.round(g.bounding_box(),2))
            o=even(make(f'{nm}_{sd}',g,'body',32),4.6 if nm=='sill' else 3.6,.0002,.012 if nm=='sill' else .005)
            if s<0:
                import bmesh
                bm=bmesh.new();bm.from_mesh(o.data)
                for v in bm.verts:v.co.x*=-1
                bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free();o.data.update()
            if nm=='sill':
                o.data.materials.append(MATS['bodydk']);k=len(o.data.materials)-1
                for f in o.data.polygons:
                    if o.data.materials[f.material_index].name.startswith('body') and f.center.z<SZ(f.center.y)-.01 and f.center.y>78:f.material_index=k
            O.append(o)
    save('sides',O)
