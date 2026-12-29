"""Power plant frame between gearbox and differential, its bolts, spacer and MT bracket. The gearbox itself is built by c_gbx.py.
Shapes: manual 535976730, 528587353, 528836443, 528614270..528624310; photo ref/ppf.jpg. Positions: hardpoints.py."""
from ch import *
import json
from csg import *
from scipy.interpolate import PchipInterpolator as PC
mats=MATS;P=hp.PPF;D=hp.DIFF;col=bpy.context.scene.collection;C=m.CrossSection
GY,GX,(GL,GH)=P['gb_y'],P['gb_x'],P['gb_z'];DY_,(DL,DH)=D['ppf_y'],D['ppf_z'];RB=P['bolt']/2
WI,DWI=P['web_x'][1],D['ppf_x']                                   # inner face of the web: along the beam, at the differential
TW=.8;TF=.9                                                       # web and flange thickness
DX=P['gb_x']                                                           # x of the two bolts at the differential, same as at the gearbox
Y0,Y1=GY[0]-2.2,DY_[1]+1.85                                        # ends of the beam
A=(-7.6,GY[1]+6.4);B=[(-2.6,GY[1]+8.4),(1.3,GY[1]+8.4)];ZB=-51.6  # MT bracket: bolt A in the beam, bolts B in the gearbox's tail, height of the contact face
# ================================================================ beam
yk=[Y0-1,GY[1]+2.6,GY[1]+14,GY[1]+28,164,184,200,DY_[0]-6.5,Y1+1]
zlo=PC(yk,[GL,GL,-51.0,-52.4,-53.1,-53.2,-52.6,DL,DL]);zhi=PC(yk,[GH,GH,-43.5,-43.2,-43.7,-44.0,-43.45,DH,DH])
wx=PC([Y0-1,150,172,190,205,DY_[0]-6.5,Y1+1],[WI,WI,WI+.15,WI+.8,WI+1.75,DWI,DWI])                          # the long S in plan: the web comes in towards the nose
tip=PC([Y0-1,GY[1]+3,GY[1]+9,GY[1]+23,195,DY_[0]-6.5,Y1+1],[-5.3,-5.3,-5.0,-4.7,-4.7,-4.97,-4.97])
fr=PC([Y0-1,GY[1]+3,GY[1]+11,205,DY_[0]-5,Y1+1],[.5,.5,.6,.6,.12,.12])                                               # fillet between web and flange
def section(y):
    b=float(wx(y));a=b-TW;t=float(tip(y));l,h=float(zlo(y)),float(zhi(y));f=float(fr(y));o=[]
    for x,z,r,n,dx,dz in[(a,l-TF,1.05,5,1,1),(t,l-TF,.32,3,-1,1),(t,l,.3,3,-1,-1),(b,l,f,3,1,1),(b,h,f,3,1,-1),(t,h,.3,3,-1,1),(t,h+TF,.32,3,-1,-1),(a,h+TF,1.05,5,1,-1)]:
        c=np.array((x+dx*r,z+dz*r));cv=(x,z) not in((b,l),(b,h))                                           # arc round each corner, the inner two run the other way
        p,q={(1,1):((0,-1),(-1,0)),(-1,1):((1,0),(0,-1)),(-1,-1):((0,1),(1,0)),(1,-1):((-1,0),(0,1))}[(dx,dz)]
        if cv:p,q=(q,p) if (dx,dz) in((1,1),(-1,1),(-1,-1),(1,-1)) else (p,q)
        A0=math.atan2(p[1],p[0]);A1=math.atan2(q[1],q[0]);d=(A1-A0+math.pi)%(2*math.pi)-math.pi
        o+=[(c[0]+r*math.cos(A0+d*k/n),c[1]+r*math.sin(A0+d*k/n)) for k in range(n+1)]
    return o
def sweep(ys,sec):
    R=[sec(y) for y in ys];K=len(R[0]);v=np.array([(x,y,z) for y,r in zip(ys,R) for x,z in r]);f=[]
    for i in range(len(ys)-1):
        for j in range(K):a,b=i*K+j,i*K+(j+1)%K;f+=[(a,b,b+K),(a,b+K,a+K)]
    for i,s in((0,-1),(len(ys)-1,1)):
        t=np.array(m.triangulate([np.array(R[i])]))+i*K;f+=(t if s>0 else t[:,::-1]).tolist()
    f=np.array(f);w=v-v.mean(0)
    if (np.cross(w[f[:,1]],w[f[:,2]])*w[f[:,0]]).sum()<0:f=f[:,::-1]
    g=M(m.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
ys=np.unique(np.r_[Y0-.5,np.arange(GY[1]+2.6,DY_[0]-6.4,2.85),DY_[0]-6.5,Y1+.5])
beam=sweep(ys,section)
def lipsec(s):
    def f(y):
        u=min(1,max(0,(y-ys0)/7),max(0,(ys1-y)/7));h=-.12+.42*u*u*(3-2*u);t=float(tip(y));z=float(zlo(y)) if s>0 else float(zhi(y))
        p=[(t-.02,-.4),(t-.02,h-.22),(t-.1,h-.06),(t-.26,h),(t-.62,h),(t-.86,h-.08),(t-1.35,-.13),(t-1.35,-.4)];return [(x,z+s*q) for x,q in p]
    return f
ys0,ys1=GY[1]+10.5,DY_[0]-8;yl=np.linspace(ys0,ys1,31);beam=union([beam,sweep(yl,lipsec(1)),sweep(yl,lipsec(-1))])                     # thicker lip along both flange edges (section in manual 528836443)
# ---- the web's holes. Outline (y, z) in absolute numbers, convex
def rnd(pts,r,n=16):return cs(pts).offset(-r,m.JoinType.Miter,4,0).offset(r,m.JoinType.Round,2,n).simplify(.012)
def circ(y,z,r,n=30):return C.circle(r,min(n,28)).translate((y,z))
def oval(y,z,a,b,deg=0,n=26):c=C.circle(1,n).scale((a,b)).rotate(deg);return c.translate((y,z))
def onweb(c,h0,h1,off=0,off2=None,yc=None):
    """outline c grown by off (at depth h0) to off2 (at h1), depth measured from the web's inner face along x, sheared along the bend of the web"""
    k=float(wx.derivative()(yc));p=c.offset(off,m.JoinType.Round,2,16).simplify(.03) if off else c;q=c.offset(off2,m.JoinType.Round,2,16).simplify(.03) if off2 else (c if off2==0 else p)
    d=h1-h0;g=M.batch_hull([p.extrude(1e-3),q.extrude(1e-3).translate((0,0,d-1e-3))]) if off2 is not None else c.extrude(d) if not off else p.extrude(d)
    T=np.array([[k,0,1,float(wx(yc))-k*yc+h0],[1,0,0,0],[0,1,0,0]],float)                                  # local (y, z, depth) -> car
    return g.transform(T)
cz=lambda y:(float(zlo(y))+float(zhi(y)))/2
def lim(y,mg):return float(zlo(y))+mg,float(zhi(y))-mg
def tri_(y,w0,w1,up):
    """rounded triangle, base below (up) or above"""
    l,h=lim(y,1.65);s=1 if up else -1;base,top=(l,h) if up else (h,l)
    zb=lambda q:(float(zlo(q))+1.65) if up else (float(zhi(q))-1.65)
    return rnd([(y-w0,zb(y-w0)),(y+w0,zb(y+w0)),(y+w1,top),(y-w1,top)],.75)
H=[]
y=GY[1]+7.6;H+=[(oval(y+.3,cz(y)-.95,2.0,1.15),y,.38)]
H+=[(circ(GY[1]+7.6,cz(GY[1]+7.6)+2.0,.42,18),GY[1]+7.6,.22)]
# from here on the order of the manual's drawings: D, seven triangles (point down first and last), D, circle, small hole, slanted oval (535976730, front end 528836443, photo)
y=124.0;l,h=lim(y,1.6);q=(h-l)/2;H+=[(C.batch_hull([circ(y+.45,(h+l)/2,q,40)^C.square((q+.3,9)).translate((y-q,(h+l)/2-4.5)),circ(y+1.35,h-.75,.75,20),circ(y+1.35,l+.75,.75,20)]).simplify(.004),y,.45)]
TY=np.linspace(131.6,182.2,7)
for i,y in enumerate(TY):
    c=tri_(y,4.65,1.15,i%2==1)
    if i==0:                                                                                             # the first one has an upright front edge beside the D
        l,h=lim(y,1.65);c=rnd([(y-2.7,h),(y+4.65,h),(y+1.15,l),(y-2.7,l)],.75)
    H+=[(c,y,.45)]
y=191.6;l,h=lim(y,1.6);q=(h-l)/2;H+=[(C.batch_hull([circ(y-.2,(h+l)/2,q,40),circ(y-2.2,h-.8,.8,20),circ(y-3.4,l+.8,.8,20)]).simplify(.004),y,.45)]
y=199.6;H+=[(circ(y,cz(y),3.05,40),y,.45)]
H+=[(circ(204.5,cz(204.5)-2.5,.42,18),204.5,.22)]
y=207.9;H+=[(oval(y,cz(y)+.1,1.5,3.05,-14),y,.4)]
rims,cuts=[],[]
for c,y,w in H:
    rims+=[onweb(c,-.3,.12,w+.1,w+.1,y),onweb(c,.119,.34,w+.1,w-.12,y),onweb(c,-TW-.14,-TW+.3,w-.1,w+.06,y)]
    cuts+=[onweb(c,-TW-1,1,yc=y),onweb(c,.24,.36,0,.12,y)]
beam=union([beam]+rims)
# ---- forks at both ends: round-bottomed mouths in the web between the flanges
def mouth(y_in,y_out,l,h,r):
    s=1 if y_out>y_in else -1;n=14;a=[(y_in+s*r-s*r*math.cos(t),l+r-r*math.sin(t)) for t in np.linspace(0,math.pi/2,n)];b=[(y_in+s*r-s*r*math.cos(t),h-r+r*math.sin(t)) for t in np.linspace(math.pi/2,0,n)]
    return cs(a+[(y_out,l),(y_out,h)]+b)
mg=mouth(GY[1]+2.4,Y0-3,GL+.85,GH-.85,2.05);md=mouth(DY_[0]-10.2,Y1+3,DL+.02,DH-.02,4.4)
for c,y,s in((mg,GY[1],1),(md,DY_[0]-4,1)):
    cuts+=[M.batch_hull([c.extrude(6)]).transform(np.array([[0,0,1,-13],[1,0,0,0],[0,1,0,0]],float))]
    a=float(wx(y));cuts+=[onweb(c,-.13,.02,0,.15,y),onweb(c,-TW-.02,-TW+.13,.15,0,y)] if y==GY[1] else []
rimd=onweb(md,-.3,.3,.45,.33,DY_[0]-8.5)^M.cube((9,6.3,8.2)).translate((-12,DY_[0]-10.9,DL+.4))
beam=union([beam,rimd])
# ---- pads, holes, rounded flange ends
pad=lambda x,y,z0,z1,r:union([Z(z0,z1,x,y,r,32)]+[Z(z0-.12*np.sign(z1-z0),z0,x,y,r-.12,32,r)])
beam=union([beam,Z(ZB,GL-.55,A[0],A[1],1.5,32),Z(ZB,-49.6,A[0],A[1],1.15,32)]+[Z(DL-TF-.18,DL-.3,DX,y,1.62,32) for y in DY_])
cuts+=[Z(-60,GL+1,GX,y,RB+.05,24) for y in GY]+[Z(GH-.5,GH+3,GX,y,.9,28) for y in GY]+[Z(ZB-1,-45,A[0],A[1],RB,20),Z(-60,DL+.5,DX,DY_[0],.95,28),Z(-60,DL+.5,DX,DY_[1],RB+.05,24)]+[Z(DH-.5,DH+3,DX,y,.9,28) for y in DY_]
cuts+=[Z(ZB-.01,ZB+.15,A[0],A[1],RB+.16,20,RB)]
def endcut(y,s,l,h,z0,z1,r):
    """round the corners of a flange end: y = end of the flange, s = -1 at the front, 1 behind"""
    a,b=float(wx(y))-TW,float(tip(y));L=5;x0,x1=a-.0,b+.0;y0,y1=sorted((y,y-s*L));k=C.square((x1-x0,y1-y0+6)).translate((x0,y0-(6 if s>0 else 0)))
    k=k.offset(-r,m.JoinType.Miter,4,0).offset(r,m.JoinType.Round,2,40);big=C.square((9,L+3)).translate((x0-1.5,min(y-s*2.2,y+s*(L+.8))))
    return (big-k).extrude(z1-z0).translate((0,0,z0))
mz=(GL+GH)/2
cuts+=[endcut(Y0,-1,0,0,-60,mz,1.7),endcut(Y0+.35,-1,0,0,mz,-38,1.4),endcut(Y1,1,0,0,-60,-48,1.5),endcut(Y1,1,0,0,-48,-38,1.5)]
beam=cut(beam,cuts);beam=max(beam.decompose(),key=lambda s:s.volume()).simplify(.01)
beam=paint(beam,'castdk')
# ---- threaded steel inserts pressed into the upper flange (manual 528643936: never take them out)
for x,y,z in[(GX,q,GH) for q in GY]+[(DX,q,DH) for q in DY_]:
    f=z+TF;beam=union([beam,paint(rev([(RB,z+.02),(.9,z+.02),(.9,f-.02),(1.32,f-.02),(1.32,f+.2),(1.2,f+.32),(1.06,f+.34),(1.06,f+.72),(.96,f+.82),(RB+.1,f+.82),(RB,f+.72)],(x,y,0),(0,0,1),28),'steel')])
make('ppf',beam,'castdk',col,mats,38)
# ================================================================ bolts of the frame, all from below
def scr(x,y,z,top,r=RB,waist=None,af=1.7,washer=1.36):
    """flange bolt: head under z, shank and thread up to top"""
    q=[bolt((x,y,z),(0,0,-1),af/math.sqrt(3),washer=washer),];s=waist or z+(top-z)*.55
    q+=[paint(rev([(0,z-.05),(r-.01,z-.05),(r-.01,s-.12),(r*.9,s),(0,s)],(x,y,0),(0,0,1),14),'zinc'),thread((x,y,s-.02),(x,y,top),r-.005,.55,'zinc',9)];return union(q)
PT=.4;bl=[]
plate=prism(disc_outline([(GY[0],0,1.4),(GY[1],0,1.4)],20),PT,(GX,0,GL-TF),(0,0,-1),(0,1,0),.08);zp=GL-TF-PT
tab=M.cube((1.9,.36,1.1)).translate((GX-.95,GY[1]+1.02,zp-.62))
plate=paint(cut(plate,[Z(-60,-40,GX,y,RB-.005,18) for y in GY]),'zinc')
bl+=[scr(GX,GY[0],zp,GH+TF+.95),scr(GX,GY[1],zp,GH+TF+.95),plate]
zf=DL-TF-.18
slv=paint(rev([(RB-.005,DL),(.95,DL),(.95,zf),(1.5,zf),(1.5,zf-.34),(1.38,zf-.45),(RB-.005,zf-.45)],(DX,DY_[0],0),(0,0,1),32),'steel')
wsh=paint(rev([(RB-.005,zf),(1.45,zf),(1.45,zf-.25),(RB-.005,zf-.25)],(DX,DY_[1],0),(0,0,1),28),'zinc')
bl+=[slv,scr(DX,DY_[0],zf-.45,DH+TF+.95,waist=DL+3.0),wsh,scr(DX,DY_[1],zf-.25,DH+TF+.95)]
make('ppf_bolts',union(bl),'zinc',col,mats)
# ================================================================ spacer under the nose of the differential, with its own bolt
ST=DH-4.0;ym=sum(DY_)/2;ya,yb=DY_[0]-1.6,DY_[1]+1.6;xa,xb=DWI+.04,-4.97                                    # ST: lower face of the differential's lug
c0=(xa+xb)/2;hx=(xb-xa)/2
it=[(f_prism([(xa,ya),(xa,yb),(xb,yb),(xb,ya)],7,(0,0,DL-1),(0,0,1),(1,0,0),.95),0)]
pk=lambda y0,y1,x0,x1,z0,z1:(f_prism([(x0,y0),(x0,y1),(x1,y1),(x1,y0)],z1-z0,(0,0,z0),(0,0,1),(1,0,0),.22),-.3)
yi0,yi1=DY_[0]+1.15,DY_[1]-1.15;mid=(yi0+yi1)/2
it+=[pk(yi0,yi1,xa-2,-6.95,DL+.75,ST-.9),pk(yi0,yi1,-6.25,xb+2,DL+.75,ST-.9)]                                # pockets from both sides leave a web between the two columns
sp=field(it,(xa-.4,ya-.4,DL-.4),(xb+.4,yb+.4,ST+.4),.15,.03)
sp=union([sp,Z(DL+.3,ST-.3,GX,ym,1.4,28)]+[M.cube((hx*2-.12,.4,ST-DL-.6)).translate((xa+.06,q-.2,DL+.3)) for q in(ym-1.32,ym+1.32)])
sp=sp^M.cube((xb-xa,yb-ya+1,ST-DL)).translate((xa,ya-.5,DL))
zs=ST-1.35
sp=paint(cut(sp,[Z(DL-1,ST+1,DX,y,RB+.02,22) for y in DY_]+[Z(DL-1,zs,GX,ym,1.12,28),Z(DL-.01,DL+.12,GX,ym,1.24,28,1.12)]+[Z(z-s*.03,z+s*.12,DX,y,RB+.17,22,RB+.02) for y in DY_ for z,s in((DL,1),(ST,-1))]),'cast')
h=1.4/math.sqrt(3)
sp=union([sp,bolt((GX,ym,zs),(0,0,-1),h,washer=1.22),thread((GX,ym,zs-.05),(GX,ym,ST+1.8),.5,.36,'zinc',10)])
make('ppf_spacer',sp,'cast',col,mats)
# ================================================================ bracket between frame and gearbox tail, manual gearbox only
bt=.55;out=disc_outline([(A[0],A[1],1.6),(B[0][0],B[0][1],1.45),(B[1][0],B[1][1],1.45)],28)
br=prism(out,bt,(0,0,ZB-bt),(0,0,1),(1,0,0),.07)
def lip(p,q,rp,rq,s,h=.75,t=.42):
    """stiffening edge, bent down along the tangent beside two holes"""
    p,q=np.array(p[:2],float),np.array(q[:2],float);d=(q-p)/np.linalg.norm(q-p);n=np.array((-d[1],d[0]))*s;a,b=p+n*(rp+.05)+d*.3,q+n*(rq+.05)-d*.3
    return hull(*[Z(ZB-.08,ZB-bt-h*k+.12,e[0]+d[0]*o*w,e[1]+d[1]*o*w,t/2,14) for e,w in((a,1),(b,-1)) for k,o in((0,0),(1,.55))],*[Z(ZB-bt-h+.13,ZB-bt-h,e[0]+d[0]*.55*w,e[1]+d[1]*.55*w,t/2,14,t/2-.1) for e,w in((a,1),(b,-1))])
br=union([br,lip(A,B[0],1.6,1.45,1),lip(A,B[1],1.6,1.45,-1)])
br=cut(br,[Z(ZB-3,ZB+1,A[0],A[1],RB-.005,20)]+[Z(ZB-3,ZB+1,x,y,.5-.005,18) for x,y in B])
make('ppf_bracket',paint(br,'zinc'),'zinc',col,mats)
bl=[scr(A[0],A[1],ZB-bt,-47.6)]+[scr(x,y,ZB-bt,ZB+d,r=.5,af=1.4,washer=1.4) for (x,y),d in zip(B,(2.0,1.35))]
make('ppf_bracket_bolts',union(bl),'zinc',col,mats)
# ================================================================ joints
J={}
def j(b,short,a,t,at,d,size,src,by):J[f'{b}.{short}']=dict(a=a,b=b,type=t,at=[round(float(q),3) for q in at],dir=list(d),size=size,src=src,by=by)
j('ppf','gearbox','gearbox','face',(GX,GY[0],GL),(0,0,-1),2.6,'manual 535976730',['ppf_bolts'])
j('ppf','gearbox_top','gearbox','face',(GX,GY[1],GH),(0,0,1),2.6,'manual 535976730',['ppf_bolts'])
j('ppf','differential','differential','face',(DX,DY_[1],DH),(0,0,1),2.6,'manual 528587353',['ppf_bolts'])
j('ppf','spacer','ppf_spacer','face',(DX,DY_[1],DL),(0,0,-1),2.6,'manual 528618346',['ppf_bolts'])
j('ppf_bolts','gearbox','gearbox','clamp',(GX,GY[0],(GL+GH)/2),(0,0,-1),2*RB,'manual 535976730','itself')
j('ppf_bolts','differential','differential','clamp',(DX,DY_[1],DH-2),(0,0,-1),2*RB,'manual 528587353','itself')
j('ppf_bolts','ppf','ppf','thread',(GX,GY[0],GH+TF/2),(0,0,-1),2*RB,'manual 528643936','itself')
j('ppf_spacer','differential','differential','face',(GX,ym,ST),(0,0,-1),2.8,'manual 528618346','itself')
j('ppf_bracket','ppf','ppf','face',(A[0],A[1],ZB),(0,0,-1),2.8,'manual 528624310',['ppf_bracket_bolts'])
j('ppf_bracket','gearbox','gearbox','face',(*B[0],ZB),(0,0,-1),2.0,'manual 528624310',['ppf_bracket_bolts'])
j('ppf_bracket_bolts','gearbox','gearbox','thread',(*B[0],ZB+1),(0,0,-1),1.0,'manual 528624310','itself')
j('ppf_bracket_bolts','ppf','ppf','thread',(*A,ZB+1),(0,0,-1),2*RB,'manual 528624310','itself')
json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../joints2/ppf.json'),'w'),indent=1)
save('ppf')
