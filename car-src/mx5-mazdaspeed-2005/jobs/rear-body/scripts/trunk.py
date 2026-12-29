"""The two rear frame rails and the sheet over them: deck round the fuel tank, wall behind the tank, trunk floor with well and side pockets.
The floor is a height field of its UNDERSIDE (that is what the shared numbers give), thickened upwards by a ball of the sheet's thickness, so no bend can fold.
Rails: driver's side in |x|, the other one mirrored; what differs hangs on s (+1 left, -1 right)."""
from start import *
from scipy.ndimage import gaussian_filter,distance_transform_edt
from skimage.measure import find_contours
CH=os.path.expanduser('~/rb/w/');K='bodydk';CS=m3.CrossSection
def neighbour(name,f=CH+'under.blend'):
    with bpy.data.libraries.load(f) as(a,b):b.objects=[name]
    o=b.objects[0];m=np.array(o.matrix_basis);v=np.array([q.co for q in o.data.vertices])@m[:3,:3].T+m[:3,3]
    o.data.calc_loop_triangles();return v,np.array([t.vertices[:] for t in o.data.loop_triangles])
def dots(name,step=.2):
    """points all over the surface of a neighbour"""
    v,t=neighbour(name);o=[]
    for q in v[t]:
        k=max(1,int(max(np.linalg.norm(q[i]-q[i-1]) for i in range(3))/step));b=np.array([(i/k,j/k) for i in range(k+1) for j in range(k+1-i)]);o.append(q[0]+b[:,:1]*(q[1]-q[0])+b[:,1:]*(q[2]-q[0]))
    return np.vstack(o)
def curve(P):
    """corners (y, value, half length of the bend there) -> smooth function of y"""
    Y,Z,D_=[np.array(c,float) for c in zip(*P)]
    def f(y):
        v=np.interp(y,Y,Z)
        for i in range(1,len(Y)-1):
            d=D_[i]
            if d and abs(y-Y[i])<d:v+=((Z[i+1]-Z[i])/(Y[i+1]-Y[i])-(Z[i]-Z[i-1])/(Y[i]-Y[i-1]))*(d-abs(y-Y[i]))**2/(4*d)
        return float(v)
    return f
def rr(w,l,r,k=4):
    """rounded rectangle, l along the first axis"""
    r=min(r,w/2-1e-3,l/2-1e-3);return [(sx*(l/2-r)+r*math.cos(math.radians(a+90*i/k)),sy*(w/2-r)+r*math.sin(math.radians(a+90*i/k))) for sx,sy,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for i in range(k+1)]
def block(p,n,up,w,l,r,prof,k=3):
    k=min(k,3)
    """pressed shape on a face: prof = (outline grows by, height over the face)"""
    n=np.array(n,float);n/=np.linalg.norm(n);u=np.array(up,float);u-=n*(u@n);u/=np.linalg.norm(u);v=np.cross(n,u);p=np.array(p,float)
    return loft([[p+u*a+v*b+n*h for a,b in rr(w+2*o,l+2*o,r+o,k)] for o,h in prof])
def spot(p,n,r=.32,h=.05,mat=K):p=np.array(p,float);n=np.array(n,float);return paint(rod(p-n*.12,p+n*h,r,5,r*.7),mat)
def weldnut(p,n,r,h=.62,flange=1.45):
    """nut on the far side of a sheet: p on the sheet, n away from it. Returns (nut, hole through nut and sheet)"""
    p=np.array(p,float);n=np.array(n,float);n/=np.linalg.norm(n);a=max(r*1.75,r+.27)
    return paint(union([rod(p-n*.06,p+n*.14,a*1.2,10),rod(p+n*.1,p+n*h,a,6)]),'zinc'),paint(rod(p-n*(T+.3),p+n*(h+.4),r+.02,8),'steel')
def plug(p,n,r=1.0):
    """rubber plug pressed into a drain hole"""
    p=np.array(p,float);n=np.array(n,float);return paint(rev([(0,-T-.12),(r*.78,-T-.12),(r*.8,-.05),(r*1.18,-.03),(r*1.14,.09),(r*.74,.12),(r*.62,.02),(0,.02)],p,n,10),'rubber')
# ================================================================= rails
END=RAIL_PLATE_Y-T                                              # front face of the rear end panel
Y1=END;SZ=SUB_STUDS[0][2];PLATE=.3                             # reinforcement plate under the crossmember
TOPZ=TANK_Z                                                    # the rail lies on the deck (rear_if has -25.95 there, that would leave .25 of air)
FRONT=RRAIL[0][0];BOT,TOP_=RRAIL[-1][3],RRAIL[-1][4];TOPM=RRAIL[6][4]
_i=lambda k,d,front:[(front,RRAIL[0][k],0)]+[(q[0] if q is not RRAIL[-1] else Y1,q[k],e) for q,e in zip(RRAIL[1:],d)]
def _corner(o,n=30):
    """outline of the lower corner (x,y), o inside its outer face: from the middle of the car outwards"""
    from scipy.interpolate import PchipInterpolator
    p=np.array([(38,RAIL_PLATE_Y),(40,RAIL_PLATE_Y)]+CORNER+[(72.9,273.0),(72.95,262.0)],float)          # the same outline as in endpanel.py
    k=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];f=PchipInterpolator(k,p);u=np.linspace(0,k[-1],n);q=f(u);d=f(u+.4)-f(u-.4);d/=np.linalg.norm(d,axis=1)[:,None]
    q=q+np.c_[d[:,1],-d[:,0]]*o;return q
def plan(o):
    """the room in front of end panel and corner, o inside their outer face, as an upright prism; flat END where the panel is flat"""
    q=_corner(o);q[:,1]=np.minimum(q[:,1],RAIL_PLATE_Y-o+.05 if o<.31 else RAIL_PLATE_Y-o+.05);h=[(float(a),float(b)) for a,b in q]
    y=RAIL_PLATE_Y-o+.05;L=[(0,180)]+[(h[-1][0],180)]+h[::-1]+[(0,y)];R=[(-a,b) for a,b in L[::-1]][1:-1];c=CS([L+R]);c=c if not c.is_empty() else CS([(L+R)[::-1]])
    return c.extrude(60).translate((0,0,-60))
IN=.3                                                          # corner: .25 sheet + .05
def rail_curves(s):
    y0=FRONT;e=(1.5,2,2,1.4,1.2,2,2,0)                         # passenger's side: the fuel hoses cross under the floor at y 195.8..202, the rail dives under them
    zb=[(y0,RRAIL[0][3],0),(199.7,-44.7,2),(206.2,-39.7,1.5),(213.2,-33.7,1.),(216.6,SZ+PLATE,.9)] if s>0 else [(y0,RRAIL[0][3],0),(199.7,-44.7,2),(206.2,-42.2,1.5),(210.2,-38.2,1.2),(213.2,-33.7,1.),(216.6,SZ+PLATE,.9)]
    zb+=[(269.7,SZ+PLATE,.6),(272.4,BOT,.6),(Y1,BOT,0)]
    zt=[(y0,-33.2,0),(197.7,-33.2,0),(197.8,-34.6,0),(199.13,-34.6,0),(199.15,TOPZ,0)] if s>0 else [(y0,-33.2,0),(195.2,-33.2,0),(195.3,-36.4,0),(201.2,-36.4,.6),(203.2,-34.9,.6),(208.2,-34.9,.6),(210.6,-29.1,.5),(211.8,-27.,.4),(212.8,TOPZ,.4)]
    zt+=[(219.5,TOPZ,.4),(220.9,TOPM,.4),(267.2,TOPM,1.5),(273.2,TOP_,1.5),(Y1,TOP_,0)]
    c=[_i(1,e,y0),[(y0,62.4,0),(197.9,62.4,1.0),(201.2,60.3,1.2)]+_i(2,e,y0)[2:],zb,zt];Y=set()          # full width as far as it lies on the sill
    for P in c:
        for y,_,d in P:Y|={y} if not d else set(np.round(y+d*np.linspace(-1,1,3),3))
    Y=sorted(y for y in Y if y0<=y<=Y1);o=[Y[0]]
    for y in Y[1:]:
        if y-o[-1]>.5 or any(abs(y-q[0])<1e-6 and not q[2] for P in c for q in P):o.append(y)
    return [curve(P) for P in c],o
def rail_loft(F,Y,inset=0.,y0=None,y1=None,r=(.55,.8),k=2):
    """rounded box; inset>0: the room inside a sheet this thick (steps are kept clear in y too)"""
    R=[];W=np.linspace(-abs(inset),abs(inset),5) if inset>0 else [0]
    y0=Y[0] if y0 is None else y0;y1=Y1 if y1 is None else y1;S=sorted({y0,y1}|{y for y in Y if y0<y<y1}|({y+q for y in Y for q in(-inset,inset) if y0<y+q<y1} if inset>0 else set()))
    S=[S[0]]+[y for a,y in zip(S,S[1:]) if y-a>.012]
    for y in S:
        a,b,u,t=[g([f(min(max(y+w,Y[0]),Y1)) for w in W]) for f,g in zip(F,(max,min,max,min))];a+=inset;b-=inset;u+=inset;t-=inset;o=[]
        for cx,cz,q,w in((a,u,r[1],180),(b,u,r[1],270),(b,t,r[0],0),(a,t,r[0],90)):
            q=max(min(q-inset,(t-u)/2.2),.1);sx=1 if cx==a else -1;sz=1 if cz==u else -1
            o+=[(cx+sx*q+q*math.cos(math.radians(w+90/k*i)),y,cz+sz*q+q*math.sin(math.radians(w+90/k*i))) for i in range(k+1)]
        R.append(o)
    return loft(R)
def box(x0,x1,y0,y1,z0,z1):return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def strip(path,w,o,ax,up,t=T):
    """bent strap: path (a, b, bend radius) in the plane (up, ax x up), w wide along ax"""
    P=[np.array(q[:2],float) for q in path];o_=[P[0]]
    for i in range(1,len(P)-1):
        R=path[i][2] if len(path[i])>2 else .4;a=P[i-1]-P[i];b=P[i+1]-P[i];a/=np.linalg.norm(a);b/=np.linalg.norm(b);h=math.acos(np.clip(a@b,-1,1))/2;l=R/math.tan(h)
        for k in range(5):q=k/4;o_.append((1-q)**2*(P[i]+a*l)+2*q*(1-q)*P[i]+q*q*(P[i]+b*l))
    o_.append(P[-1]);dot=lambda q:CS.circle(t/2,8).translate((float(q[0]),float(q[1])))
    return csg.place(CS.batch_boolean([CS.batch_hull([dot(a),dot(b)]) for a,b in zip(o_,o_[1:])],m3.OpType.Add).extrude(w),o,ax,up)
def rail(s):
    F,Y=rail_curves(s);XI,XO,ZB,ZT=F;dn=np.array((0,0,-1.));add=[];cutters=[];keep=[];late=[];nuts=[]
    out=paint(rail_loft(F,Y)^plan(IN),K)
    def recess(p,n,up,w,l,r,h=.3):
        cutters.append(paint(block(p,n,up,w,l,r,[(.2,.25),(0,0),(-.4,-h)]),K));keep.append(block(p,n,up,w+2*T,l+2*T,r+T,[(0,.1),(0,-h-T)]))
    def hole(p,n,up,w,l,r=9,deep=2.2):                          # the box behind is as deep as one can look; its unseen rest costs no triangles
        late.append(paint(block(p,n,up,w,l,r,[(.1,.12),(.1,0),(0,-.1),(0,-T-.3)],3),K));late.append(paint(block(np.array(p)-np.array(n,float)/np.linalg.norm(n)*(T+.3),n,up,w+.9,l+.9,r,[(0,0),(0,-deep)],3),'bore'))
    # front end: flange on the underside of the floor, and one that laps the inner wall of the sill
    fz=FLOOR_PROFILE[-1][1]-T;ya,yb=FRONT+.1,198.0;x0,x1=47.7,62.3
    add.append(paint(block(((x0+x1)/2,(ya+yb)/2,fz),dn,(0,1,0),x1-x0,yb-ya,1.1,[(0,0),(0,T-.05),(-.05,T)],5),K))
    for x,L in((48.7,(192.6,194.8,197.0)),(50.4,(191.9,))):
        for y in L:add.append(spot((x,y,fz-T),dn))
    sx=62.6;add.append(paint(block((sx-T,194.5,-46.7),(-1,0,0),(0,1,0),5.4,6.8,.8,[(0,-T),(0,-.04),(-.04,0)],4),K))
    for y in(192.2,194.5,196.8):add.append(spot((sx-T,y,-48.5),(-1,0,0)))
    # seats of the crossmember
    for x,y,z in SUB_STUDS:
        add.append(paint(block((x,y,z),dn,(0,1,0),5.4,6.4,.9,[(.0,-PLATE-.12),(0,-.06),(-.06,0)],5),K));nuts.append(csg.thread((x,y,z+.45),(x,y,z-3.1),.6,.5,'zinc',8))
    # inner face: pressed panels with holes
    for y,l in((237.4,8.4),(248.8,10.4)):
        z=-25.1;recess((XI(y),y,z),(-1,0,0),(0,1,0),4.6,l,1.5);hole((XI(y)+.3,y-l*.18,z),(-1,0,0),(0,1,0),2.4,3.4);hole((XI(y)+.3,y+l*.27,z),(-1,0,0),(0,1,0),1.1,1.1)
    # underside of the rear end
    zu=BOT;xm=(RRAIL[-1][1]+RRAIL[-1][2])/2
    recess((xm,281.4 if s<0 else 284.7,zu),dn,(0,1,0),6.4,7.0 if s<0 else 14,1.6);hole((xm,281.4,zu+.3),dn,(0,1,0),2.6,3.8)
    recess((xm,307.6,zu),dn,(0,1,0),6.4,11,1.6);hole((xm,306.2,zu+.3),dn,(0,1,0),3.0,5.0);nuts.append(plug((xm,311.2,zu+.3),dn,.8))
    if s>0:nuts.append(plug((xm,288.8,zu+.3),dn,.8))
    y=203.8;b=(ZB(y+.5)-ZB(y-.5));hole((53.6,y,ZB(y)),(0,b,-1),(0,1,b),2.0,3.0)
    hole((XO(228),234.2,-25.1),(1,0,0),(0,1,0),1.8,1.8)
    # exhaust hangers, passenger's side
    if s<0:
        for x,y,z in HANGERS['passenger']:
            late.append(weldnut((abs(x),y,z+T),(0,0,1),.4)[1]);add.append(paint(block((abs(x),y,z),dn,(0,1,0),2.7,3.0,.3,[(0,-T),(0,0)],3),K))      # a flat pad past the round edge of the rail
    # tie-down hook under the end of the rail: a plate that reaches inboard under the floor, the wire loop welded to it
    hx,hy=HOOK_X,316.4;zl=-39.5+.5;add.append(paint(block((36.0,hy,zu-.2),dn,(1,0,0),3.7,9.6,.8,[(0,-.2-(.1 if 0 else 0)),(0,-.06),(-.06,0)]),K))
    nuts.append(paint(pipe([(hx-1.75,hy,zu-.1),(hx-1.75,hy,zu-2.2),(hx-1.7,hy,zl+2.1),(hx-1.25,hy,zl+.55),(hx,hy,zl),(hx+1.25,hy,zl+.55),(hx+1.7,hy,zl+2.1),(hx+1.75,hy,zu-2.2),(hx+1.75,hy,zu-.1)],.5,8,2),K))
    for q in(-1.75,1.75):add.append(paint(rod((hx+q,hy,zu-.15),(hx+q,hy,zu-.6),.82,12,.5),K))
    for x,y in((38.3,315.2),(39.6,317.4)):add.append(spot((x,y,zu-.2),dn))
    # plate for the ABS cable
    x,by,bz=ABS['bolts'];y0,y1=224.85,229.5;xr=XO(227.2)+T/2
    g=strip([(-25.0,xr),(-27.05,xr,.35),(-28.45,x-T/2,.35),(-43.0,x-T/2)],y1-y0,(0,y1,0),(0,-1,0),(0,0,1))
    if g.bounding_box()[0]<0:g=strip([(q[0],-q[1],*q[2:]) for q in[(-25.0,xr),(-27.05,xr,.35),(-28.45,x-T/2,.35),(-43.0,x-T/2)]],y1-y0,(0,y1,0),(0,-1,0),(0,0,1))
    add.append(paint(g^block((44,(y0+y1)/2,-34.0),(1,0,0),(0,0,1),y1-y0,18.2,.9,[(0,0),(0,5)]),K))
    for q in(225.8,228.5):add.append(spot((xr+T/2,q,-25.9),(1,0,0)))
    for q in(-.95,.95):n,h=weldnut((x-T,by,bz+q),(-1,0,0),.39,.42);nuts.append(n);late.append(h)
    q=ABS['plug'];late.append(paint(rod((x-1,q[1],q[2]),(x+.3,q[1],q[2]),.7,20),K))
    # tab for the clip of the parking brake cable
    p=np.array((38.603,211.393,-37.518));d=np.array((-.978,.185,-.094));d/=np.linalg.norm(d);side=np.cross(d,(0,0,1));side/=np.linalg.norm(side);up=np.cross(side,d);b=-d
    A3=np.c_[b,up,np.cross(b,up)];w=2.2                       # strap in the plane (b, up)
    g=strip([(T/2,-1.15),(T/2,1.6,.45),(8.9,1.6)],w,(0,0,0),(0,0,1),(1,0,0));g=g.translate((0,0,-w/2)).transform(np.c_[A3,p]);add.append(paint(g,K));late.append(paint(rod(p-d*.5,p+d*.5,.4,16),K))
    add.append(paint(rod(p+b*(T-.05),p+b*(T+.12),.75,16)-rod(p,p+b,.4,16),K))
    # the flange of the fuel tank lies between deck and rail
    pk=lambda e:box(30,45.1+e,213.1-e,218.95+e,-26.42-e,-18.7)
    cutters.append(paint(pk(0),K));keep.append(pk(T))
    room=(rail_loft(F,Y,T,Y[0]+T+.02,Y1-T,k=1)^plan(IN+T)).simplify(.03);room=cut(room,keep)^union([box(25,70,a,b,-60,-10) for a,b in((316.0,320),)])     # open rear end
    g=paint(cut(union([out]+add),cutters),K).simplify(.015);g=g-paint(room,'bore')
    holes=[h for h in late];g=cut(union([g]+nuts),holes)
    # rear end: flange round it on the end panel, clear of the beam's studs
    ring_=(plan(IN)-plan(IN+T))^union([prism(rr(12.9,3.2,1.0,4),3,(40.75,END+.6,zu-1.55),(0,-1,0),(0,0,1)),prism(rr(1.9,8.6,.6,4),3,(46.3,END+.6,(zu+TOP_)/2-.3),(0,-1,0),(0,0,1))])
    ring_=paint(ring_-rod((38.5,300,-33.151),(38.5,330,-33.151),.95,24),K)
    g=union([g,ring_]+[spot((x,END-T,zu-2.6),(0,-1,0)) for x in(36.0,41.2)])
    g=cut(g,[paint(rod((38.5,END-.7,-33.151),(38.5,END+1,-33.151),.95,24),K),paint(rod((38.5,END-2,-25.951),(38.5,END+1,-25.951),1.1,24),K),paint(block((42.6,END,-28.6),(0,1,0),(0,0,1),2.6,4.6,1.1,[(0,.2),(0,-.9)]),K)]).simplify(.02)
    c=sorted(g.decompose(),key=lambda q:-q.volume());print('rail',s,'pieces',[(round(q.volume(),3),[round(v,1) for v in q.bounding_box()]) for q in c][:5],'tris',g.num_tri())
    return g if s>0 else g.mirror((1,0,0))
# ================================================================= floor
ST=.25;GX=np.arange(-75,75.01,ST);GY=np.arange(198,321.01,ST);FX=BULK_X-T-.02;FX2=BULK_X-.05;YJ=205.1            # flange on the belt pocket's inner wall; in front of YJ a flange of the bulkhead lies between
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def pill(u,v,a,b,w,h,e=.7):
    d=np.array(b,float)-a;t=np.clip(((u-a[0])*d[0]+(v-a[1])*d[1])/max(d@d,1e-9),0,1);return h*sm((w+e/2-np.hypot(u-a[0]-t*d[0],v-a[1]-t*d[1]))/e)
def pad(u,v,u0,u1,v0,v1,r,h,e=.7):
    qx=np.abs(u-(u0+u1)/2)-(u1-u0)/2+r;qy=np.abs(v-(v0+v1)/2)-(v1-v0)/2+r;return h*sm((e/2-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r))/e)
def ring_(u,v,c,r,w,h,e=.8):return h*sm((w+e/2-np.abs(np.hypot(u-c[0],v-c[1])-r))/e)
NB=np.array((-.116,-.239,.964));NB/=np.linalg.norm(NB)         # the filler pipe's bracket lies at this slant,
PIPE=.28                                                       # and its underside this much below FILLER_PAD (measured)
SPARE=(0,294.7);LAPY=272.7                                      # front edge of the side pocket under the wheelhouse's rear foot, |x| 47.5..66.1
_c0=_corner(IN+T);cx_=lambda y:float(np.interp(y,_c0[::-1,1],_c0[::-1,0]))      # room of the side pocket at y
STEP_Y=TANK_WALL_Y+T+.02                                       # the wall between tank and trunk (rear_bulkhead) laps the front of the step
def under():
    """height of the underside on the grid of half the step"""
    x=np.arange(GX[0],GX[-1]+.01,ST/2);y=np.arange(GY[0],GY[-1]+.01,ST/2);Y,X=np.meshgrid(y,x,indexing='ij');A_=np.abs(X)
    h=np.interp(Y,*zip(*[(a,b-T) for a,b in TRUNK]))
    zt=rail_curves(1)[0][3];hat=np.interp(y,[218.8,220.1],[TANK_Z,TOPM]);hat=np.where(y>221.0,[zt(min(q,Y1)) for q in y],hat)[:,None]
    m=(A_>34.7)&(A_<np.where(Y<271.5,49,46.7))&(Y>218.8);pocket=(A_>=46)&~m&(Y>TANK_WALL_Y)
    h=np.where(m,np.maximum(hat,-99),np.where(pocket,SIDE_POCKET['z']-T,h))
    h=gaussian_filter(h,.3/(ST/2),mode='nearest');hat_=gaussian_filter(np.where(m,1.,0.),.3/(ST/2));w=np.maximum(sm((Y-(STEP_Y+.3))/.45),np.clip(hat_*1.0,0,1)*(Y>215));h=np.where(Y<222,np.where(A_>34,h,TANK_Z),h)
    h=np.where(Y<STEP_Y+3,TANK_Z+(h-TANK_Z)*w,h)
    # raised pad for the filler pipe
    a,b=[np.array(q)-NB*PIPE for q in FILLER_PAD];L=np.array((b[0]-a[0],b[1]-a[1]));t=np.clip(((X-a[0])*L[0]+(Y-a[1])*L[1])/(L@L),0,1);d=np.hypot(X-a[0]-t*L[0],Y-a[1]-t*L[1])
    top=a[2]-(NB[0]*(X-a[0])+NB[1]*(Y-a[1]))/NB[2]-T/NB[2];h=h+(top-h)*sm((2.6-d)/1.15)*(X>0)*(Y<222.2)
    # beads: all raised, the hangers, the rails and the bolts keep flat ground
    f=np.zeros(h.shape)
    for yy in(235.2,244.2,253.2,262.2):f+=pill(X,Y,(-29,yy),(-3.4,yy),.75,.5)+pill(X,Y,(3.4,yy),(29,yy),.75,.5)
    f+=pill(X,Y,(0,234.7),(0,262.2),.8,.5)
    f+=ring_(X,Y,SPARE,13.5,1.1,.55,1.0)+sm((4.4-np.hypot(X-SPARE[0],Y-SPARE[1]))/1.0)*1.1                               # spare wheel: ring and boss of its bolt
    for sx in(-1,1):
        f+=0
        f+=pill(X,Y,(sx*4,277.),(sx*17,277.),.6,.4)
    # passenger's side: flat for the battery tray (own part), its strap, vent and ground
    for yy in(308.6,):f+=pill(X,Y,(-(cx_(yy)-2.6),yy),(-49.6,yy),.6,.45)
    for yy in(280.5,289,297.5,305.5):f+=pill(X,Y,(50.4,yy),(cx_(yy)-3,yy),.8,.5)
    return X[0],Y[:,0],h+f
HX,HY,HU=under()
def hu(x,y):
    i=(np.asarray(y,float)-HY[0])/(ST/2);j=(np.asarray(x,float)-HX[0])/(ST/2);a=np.clip(i.astype(int),0,len(HY)-2);b=np.clip(j.astype(int),0,len(HX)-2);i=i-a;j=j-b
    return (HU[a,b]*(1-j)+HU[a,b+1]*j)*(1-i)+(HU[a+1,b]*(1-j)+HU[a+1,b+1]*j)*i
def thin(g,n):
    """the fewest triangles that still follow the sheet (within .04 or so)"""
    o=csg.make('thin',g,'body',lib.col,MATS,32);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(o.data.polygons);m.use_collapse_triangulate=True
    r=bpy.data.objects.new('thin2',bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())));
    z=np.empty(len(r.data.vertices)*3);r.data.vertices.foreach_get('co',z)
    for u in(TANK_Z,TRUNK[0][1]-T,TRUNK[-1][1]-T,TOP_,TRUNK[-1][1]-T+.15):                    # what is flat is exactly flat
        for q in(u,u+T):i=np.nonzero(np.abs(z[2::3]-q)<.07)[0];z[2::3][i]=q
    r.data.vertices.foreach_set('co',z);k=csg.solid(r).simplify(.004)
    for q in(o,r):bpy.data.objects.remove(q)
    return k
def field_solid():
    k=2;t=np.full(HU.shape,-1e9);P=np.pad(HU,k,mode='edge')
    for i in range(-k,k+1):
        for j in range(-k,k+1):
            q=T*T-(i*i+j*j)*(ST/2)**2
            if q>-1e-9:t=np.maximum(t,P[k+i:P.shape[0]-k+i,k+j:P.shape[1]-k+j]+math.sqrt(max(q,0)))
    x=HX[::2];y=HY[::2];a=HU[::2,::2];b=t[::2,::2];n,m=a.shape;Y_,X_=np.meshgrid(y,x,indexing='ij');v=np.vstack([np.c_[X_.ravel(),Y_.ravel(),b.ravel()],np.c_[X_.ravel(),Y_.ravel(),a.ravel()]]);o=n*m
    I=np.arange((n-1)*m).reshape(n-1,m)[:,:-1].ravel();p,q,r,s=I,I+1,I+m+1,I+m;z=b.ravel()
    flip=(np.abs(z[p]-z[r])>np.abs(z[q]-z[s]))[:,None]                                                # the diagonal that runs along the bend
    top=np.vstack([np.where(flip,np.c_[p,q,s],np.c_[p,q,r]),np.where(flip,np.c_[q,r,s],np.c_[p,r,s])]);f=[top,top[:,::-1]+o]
    R=np.r_[np.arange(m),np.arange(1,n)*m+m-1,(n-1)*m+np.arange(m-2,-1,-1),np.arange(n-2,0,-1)*m];S=np.roll(R,-1);f+=[np.c_[R,R+o,S+o],np.c_[R,S+o,S]]
    g=M(m3.Mesh64(v,np.vstack(f).astype('uint64')));assert not g.is_empty() and g.volume()>0,g.status();return thin(g.simplify(.004),KEEP)
KEEP=int(os.environ.get('KEEP','2750'))
def opening():
    """round the tank .8 wider than all that rises through the deck; on the passenger's side the three fuel lines come down through it"""
    e=.1;x=np.arange(-52,52,e);y=np.arange(196.2,230.2,e);m=np.zeros((len(y),len(x)),bool);p=dots('fuel_tank',.1);p=p[p[:,2]>TANK_Z+.06];q=dots('fuel_tank_hoses',.1);q=q[(q[:,2]>-26.7)&(q[:,1]>201.8)&(q[:,1]<209.2)&(q[:,0]<-38)]
    for a in(p,q):m[np.clip(((a[:,1]-y[0])/e).round().astype(int),0,len(y)-1),np.clip(((a[:,0]-x[0])/e).round().astype(int),0,len(x)-1)]=True
    from scipy.ndimage import binary_fill_holes,binary_closing
    m=binary_fill_holes(binary_closing(m,iterations=4));Y,X=np.meshgrid(y,x,indexing='ij')
    r=1.6;d=distance_transform_edt(~m)*e;big=d<.8+r;sd=distance_transform_edt(big)*e-r;sd=np.where(big,sd,-r-distance_transform_edt(~big)*e)      # rounded inner corners
    for bx,by,_ in RAIL_THREADS:
        for s in(-1,1):sd=np.minimum(sd,np.hypot(X-s*bx,Y-by)-1.25)
    sd=gaussian_filter(sd,3);c=max(find_contours(sd,0),key=len);return CS([[(float(np.interp(b,range(len(x)),x)),float(np.interp(a,range(len(y)),y))) for a,b in c[:-1]]]).simplify(.03)
def poly(c):
    g=c.extrude(60)
    return (g if g.volume()>0 else CS([p[::-1] for p in c.to_polygons()]).extrude(60)).translate((0,0,-60))
def upright(along,at_,s0,s1,t,H=1.4):
    """flange standing on the edge: along 'x' or 'y', at_ = the other coordinate of its outer face, t = towards the sheet"""
    q=np.arange(s0-2,s1+2.01,.125);z=hu(q,np.full(len(q),at_+t*.5)) if along=='x' else hu(np.full(len(q),at_+t*.5),q)
    A_=CS([[(q[0],-50.)]+[(q[-1],-50.)]+[(float(a),float(b)) for a,b in zip(q[::-1],z[::-1])]]);A_=A_ if not A_.is_empty() else None
    B=A_.offset(H,m3.JoinType.Round,2,24);D=(B-A_.offset(.03,m3.JoinType.Round,2,12))^CS([[(s0,-49.),(s1,-49.),(s1,0.),(s0,0.)]])
    D=CS([p for p in D.to_polygons()]) ;g=D.simplify(.02).extrude(T);lo=min(at_,at_+t*T)
    R=np.array([[1,0,0,0],[0,0,1,lo],[0,1,0,0]],float) if along=='x' else np.array([[0,0,1,lo],[1,0,0,0],[0,1,0,0]],float)
    g=g.transform(R);return g
def upright_path(P,H=1.4):
    """flange standing on the floor's edge along the plan curve P (corner outline, driver's side), mitred at its joints"""
    ps=[np.array(p,float) for p in P];L=[0]
    for a,b in zip(ps,ps[1:]):L.append(L[-1]+np.linalg.norm(b-a))
    q=np.arange(0,L[-1]+.01,.125);xy=np.stack([np.interp(q,L,[p[k] for p in ps]) for k in(0,1)],1);d=np.gradient(xy,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];w=xy+np.c_[d[:,1],-d[:,0]]*.13;z=gaussian_filter(hu(w[:,0],w[:,1]),1)
    c=CS([[(float(q[0]),-50.),(float(q[-1]),-50.)]+[(float(a),float(b)) for a,b in zip(q[::-1],z[::-1])]]);D=(c.offset(H,m3.JoinType.Round,2,24)-c.offset(.03,m3.JoinType.Round,2,12)).simplify(.02);o=[]
    for a,b,u,v in zip(ps,ps[1:],L,L[1:]):
        t=(b-a)/(v-u);e=D^CS([[(u-.35,-49),(v+.35,-49),(v+.35,0),(u-.35,0)]])
        if e.is_empty():continue
        o.append(e.extrude(2).transform(np.array([[t[0],0,t[1],a[0]-u*t[0]-t[1]*1.0],[t[1],0,-t[0],a[1]-u*t[1]+t[0]*1.0],[0,1,0,0]],float)))
    return union(o)^(plan(IN)-plan(IN+T))
def floor_():
    B='body';g=paint(field_solid(),B);x0=45.8;y0=RISER_Y+T;yp=SIDE_POCKET['y'][0];YB=214.05;YA=273.36     # slit for the step in the wheelhouse's foot; outboard of it the pocket runs up to the arch
    half=[(0,y0),(FX,y0),(FX,YJ),(FX2,YJ),(FX2,218.5),(x0-.5,218.5),(x0-.5,220.5),(x0,220.5),(x0,yp),(47.5,yp),(47.5,LAPY),(66.1,LAPY),(66.1,yp),(67.7,yp),(67.7,275.62),(68.45,275.62),(68.45,YA),(80,YA),(80,330),(0,330)];o=CS([half+[(-a,b) for a,b in half[::-1][1:-1]]]);o=o if not o.is_empty() else CS([(half+[(-a,b) for a,b in half[::-1][1:-1]])[::-1]])
    o=o+CS.square((8,4.2)).translate((-60,YB))                      # behind the belt pocket; on the driver's side the filler pipe's pad takes that room
    for (x,y,_),e in((FILLER_PAD[1],1.0),):     # the pad's outer end stands in the hollow of the belt pocket
        o=o+CS.batch_hull([CS.circle(e,32).translate((x,y)),CS.circle(e,32).translate((x-3*(5.96/6.6),y+3*(2.84/6.6)))])
    g=g^poly(o)^plan(IN);g=cut(g,[box(min(a,b),max(a,b),311.5,314.3,-60,0)-plan(IN+T+.03) for a,b in((55.1,57.6),(-57.6,-55.1))]);hole=opening();g=g-paint(poly(hole),B)      # notch: end panel and corner lap there
    arch_=[rod((s*x0,RY,RZ),(s*75,RY,RZ),ARCH_R+.3,160)-box(*sorted((s*40,s*66.1)),RY+20,RY+40,-60,0) for s in(-1,1)]      # its rear end inboard: LAPY;g=cut(g,[paint(a,B) for a in arch_]+[paint(rod((47,RY,RZ),(58.5,RY,RZ),ARCH_R+1.2,160)^box(40,62,196,220,TANK_Z+T+.1,1.3),B)])      # the pad stops before the wheelhouse
    add=[];late=[];put=[]
    pc=_corner(IN);pc[:,1]=np.minimum(pc[:,1],END);pc=[(-2.,END)]+[tuple(p) for p in pc if p[1]>yp-6];k=upright_path(pc)^box(-.05,80,YA,330,-60,0)-box(55.1,57.6,311.5,314.3,-60,0)-box(32.8,34.9,318,320,-31.35,-27.7)
    F=[upright('x',y0,-FX,FX,1),k,k.mirror((1,0,0)),upright('x',YB,-60,-FX-.4,1)]+[f for s,e in((1,208.8),(-1,207.4)) for f in(upright('y',s*FX,y0,YJ+T,-s),upright('y',s*FX2,YJ,e,-s))]
    for s in(-1,1):F+=[upright('y',s*x0,220.8,yp,-s)-box(s*x0-1,s*x0+1,229.1,229.55,-20.94,0)]              # the flange of the wheelhouse lies flat on the front edge of the pocket
    F.append(box(-34.0,34.0,STEP_Y,STEP_Y+T,TANK_Z+.1,TRUNK[0][1]-.12))      # flat face for the bulkhead's wall
    add+=[paint(f,B) for f in F]
    lift=lambda x,y,d=0:float(hu(x,y))+T+d
    # spot welds: flanges, and where the sheet lies on the rails
    for s in(-1,1):
        for y in np.arange(225.2,272,8.):add.append(spot((s*(x0-T),y,lift(s*(x0-.5),y,.75)),(-s,0,0),.3,.04,B))
        for a,b in zip(pc,pc[1:]):                                  # corner flange: one weld on every second face
            m=(np.array(a)+b)/2;d=np.array(b)-a;l=np.linalg.norm(d);d/=l;n=np.array((d[1],-d[0]))
            if m[0]>47 and not 54.7<m[0]<58 and pc.index(b)%3==0 and m[1]>yp+2:p=m+n*T;add.append(spot((s*p[0],p[1],lift(s*(p[0]+n[0]*.6),p[1]+n[1]*.6,.75)),(s*n[0],n[1],0),.3,.04,B))
        for x in(8,17,26,34,50,54):add.append(spot((s*x,y0+T,lift(s*x,y0+.5,.75)),(0,1,0),.3,.04,B))
        for x in(5,11,17,23,32.6,37.2,43.4):add.append(spot((s*x,END-T,lift(s*x,END-1,.75)),(0,-1,0),.3,.04,B))
        for y in list(np.arange(226.2,266,7.))+list(np.arange(276.2,315.2,7.)):
            for x in(37.2,43.4):
                if s<0 and x>39 and 281.5<y<287.5:continue                 # flat for the stand of the battery strap
                add.append(spot((s*x,y,lift(s*x,y)),(0,0,1),.36,.04,B))
    # threads
    up=np.array((0,0,1.))
    def thread(x,y,r,h=.62,n=up):
        a,b=weldnut((x,y,lift(x,y)),n,r,h);put.append(a);late.append(b)
    for x,y,z in RAIL_THREADS:
        for s in(-1,1):thread(s*x,y,.42)
    x,y,z=FILTER_PAD[1];thread(x,y,.3,.5);x,y,z=FILTER_PAD[0]     # the outer one stands under the floor of the belt pocket (same height): a thin lug welded under that floor, the nut goes through it
    add.append(paint((CS.batch_hull([CS.circle(1.5,24).translate((x,y)),CS.square((1,3)).translate((-56.2,y-1.5))])).extrude(.13).translate((0,0,z)),B))
    put.append(paint(union([rod((x,y,z+.08),(x,y,z+.75),.57,6),rod((x,y,z+.02),(x,y,z+.39),.69,16)]),'zinc'));late.append(paint(rod((x,y,z-.3),(x,y,z+1),.32,14),'steel'))
    for p in FILLER_PAD:a,b=weldnut(np.array(p)-NB*(T+PIPE),-NB,.3,.5);put.append(a);late.append(b)
    x,y,z=HANGERS['driver'][0];thread(x,y,.4);add.append(paint(rod((x,y,z+.05),(x,y,z+T+.14),1.9,28,1.7),B))
    # spare wheel bolt, battery ground and vent, plugs
    c=SPARE;zc=lift(*c);put+=[paint(rod((c[0],c[1],zc-.1),(c[0],c[1],zc+.2),1.5,24,1.35),B),csg.thread((c[0],c[1],zc),(c[0],c[1],zc+3.2),.4,.32,'zinc',8)]
    x,y=BATTERY['ground'];n_,h_=weldnut((x,y,lift(x,y)-T),-up,.4);put.append(n_);late.append(h_)      # battery ground: bolt from above, nut below
    x,y,r=BATTERY['vent'];late.append(paint(rod((x,y,lift(x,y)-1),(x,y,lift(x,y)+1),r,28),B))
    for x,y,r in((-22.5,275.8,1.1),(17.5,299.8,1.25),(66.0,277.6,1.1),(-50.6,304.2,1.0),(52.4,312.0,1.1),(-31.5,231.6,.9),(31.5,231.6,.9)):
        if r:put.append(plug((x,y,lift(x,y)),up,r))
    late+=[paint(rod((s*29.0,END-.65,z),(s*29.0,330,z),.8,20),B) for s in(-1,1) for z in(-33.151,)]                 # room for the feet of the beam's studs
    g=paint(union([g]+add),B).simplify(.02);g=cut(union([g]+put),late).simplify(.012)
    c=sorted(g.decompose(),key=lambda q:-q.volume());g=c[0] if sum(q.volume() for q in c[1:])<.02 else g;print('floor pieces',[(round(q.volume(),3),[round(v,1) for v in q.bounding_box()]) for q in c][:6],'tris',g.num_tri());return g
def dark_below(o):
    """underside in the darker paint"""
    N=[m.name for m in o.data.materials]
    if K not in N:o.data.materials.append(MATS[K]);N.append(K)
    b=N.index('body')
    for f in o.data.polygons:
        if f.material_index==b and f.normal.z<-.12:f.material_index=N.index(K)
    return o
def even(o,L=2.99,flat=.003):
    """regular triangles on the flat fields instead of slivers: turn edges there until every field is a Delaunay net, halve what is too long, turn again"""
    import bmesh
    from bmesh.utils import edge_split,face_split,edge_rotate
    bm=bmesh.new();bm.from_mesh(o.data);n0=len(bm.faces)
    def bad(e):
        if len(e.link_faces)!=2:return False
        f,g=e.link_faces
        if f.material_index!=g.material_index:return False
        a,b=e.verts;c=next(v for v in f.verts if v not in e.verts);d=next(v for v in g.verts if v not in e.verts);A_,B,C,D=a.co,b.co,c.co,d.co
        n1=(B-A_).cross(C-A_);n2=(D-A_).cross(B-A_);n=n1 if n1.length>n2.length else n2;q=n.length
        if q<1e-9:return False
        n=n/q
        if abs((C-A_).dot(n))>flat or abs((D-A_).dot(n))>flat or n1.dot(n2)<-1e-12 and min(n1.length,n2.length)>1e-3:return False
        if (A_-C).angle(B-C,3.1415)+(A_-D).angle(B-D,3.1415)<math.pi+2e-3:return False
        s=1 if n1.dot(n)>0 or n2.dot(n)>0 else -1
        u=(D-C).cross(A_-C).dot(n);w=(D-C).cross(B-C).dot(n)
        return u*w<0 and min(abs(u),abs(w))>1e-5 and not any(d in x.verts for x in c.link_edges)          # the four points stand convex
    def turn(E):
        E=list(E);k=0;inq=set(E)
        while E and k<400000:
            e=E.pop();inq.discard(e);k+=1
            if e.is_valid and bad(e):
                e2=edge_rotate(e,True)
                if e2 is None:continue
                for f in e2.link_faces:
                    for x in f.edges:
                        if x is not e2 and x not in inq:inq.add(x);E.append(x)
    turn(bm.edges)
    # points of an even net inside the flat fields, L*.46 from their rims
    from mathutils.kdtree import KDTree
    def halve(e,q=.5):
        Q=[(f,next(v for v in f.verts if v not in e.verts)) for f in e.link_faces];e1,v=edge_split(e,e.verts[0],q)
        for f,w in Q:face_split(f,v,w)
        return v
    # the rims of the fields first, in equal steps
    new=[];isrim=lambda e:len(e.link_faces)!=2 or e.link_faces[0].material_index!=e.link_faces[1].material_index or e.link_faces[0].normal.dot(e.link_faces[1].normal)<1-1e-4
    bm.normal_update()
    for e in [e for e in bm.edges if e.calc_length()>L and isrim(e)]:
        a,b=e.verts;k=math.ceil(e.calc_length()/(L-.02));B0=b.co.copy();A0=a.co.copy()
        for i in range(1,k):
            e=next(x for x in a.link_edges if x.other_vert(a) is b);v=halve(e);v.co=A0.lerp(B0,i/k);new+=[x for f in v.link_faces for x in f.edges];a=v
    turn(dict.fromkeys(e for e in new if e.is_valid))
    bm.normal_update();rim=[]
    for e in bm.edges:
        if isrim(e):
            a,b=e.verts[0].co,e.verts[1].co;k=int((a-b).length/.5)+1;rim+=[a.lerp(b,i/k) for i in range(k+1)]
    kd=KDTree(len(rim))
    for i,p in enumerate(rim):kd.insert(p,i)
    kd.balance();H=L*.96;W=H*math.sqrt(.75);todo=[]
    for f in bm.faces:
        if f.calc_area()<.3:continue
        n=f.normal;i=max(range(3),key=lambda i:abs(n[i]));u,v=(i+1)%3,(i+2)%3;P=[w.co for w in f.verts];c=P[0];lo=[min(p[q] for p in P) for q in(u,v)];hi=[max(p[q] for p in P) for q in(u,v)];L_=[]
        for j in range(math.floor(lo[1]/W),math.ceil(hi[1]/W)+1):
            for h in range(math.floor(lo[0]/H)-1,math.ceil(hi[0]/H)+1):
                x=H*(h+.5*(j%2));y=W*j;q=V((0,0,0));q[u]=x;q[v]=y;q[i]=c[i]-((x-c[u])*n[u]+(y-c[v])*n[v])/n[i]
                if all((b-a).cross(q-a).dot(n)>1e-3 for a,b in zip(P,P[1:]+P[:1])) and kd.find(q)[2]>L*.46:L_.append(q)
        if L_:todo.append((f,L_))
    new=[]
    while todo:
        f,L_=todo.pop();n=f.normal.copy();q=L_.pop();r=bmesh.ops.poke(bm,faces=[f]);r['verts'][0].co=q
        for g in r['faces']:
            g.normal_update();new+=g.edges[:];P=[w.co for w in g.verts];m=[p for p in L_ if all((b-a).cross(p-a).dot(n)>=0 for a,b in zip(P,P[1:]+P[:1]))]
            if m:L_=[p for p in L_ if not any(p is k for k in m)];todo.append((g,m))
    turn(dict.fromkeys(e for e in new if e.is_valid))
    for _ in range(40):
        big={e for f in bm.faces for e in [max(f.edges,key=lambda e:e.calc_length())] if e.calc_length()>L};new=[]
        if not big:break
        for e in sorted(big,key=lambda e:-e.calc_length()):
            v=halve(e)
            new+=[x for f in v.link_faces for x in f.edges]
        turn(dict.fromkeys(new))
    bm.normal_update();print(o.name,'triangles',n0,'->',len(bm.faces),'open edges',sum(len(e.link_faces)!=2 for e in bm.edges),'still long',len(big))
    me=o.data;bm.to_mesh(me);bm.free();me.update();me.set_sharp_from_angle(angle=math.radians(32));uv=me.uv_layers[0]
    for f in me.polygons:
        k=me.materials[f.material_index].get('uvs',.18);i=max(range(3),key=lambda i:abs(f.normal[i]))
        for j in f.loop_indices:p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]*k,p[(i+2)%3]*k)
    # shading: the big flat faces lead, so a bead does not smear into the flat ground beside it
    m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=50;m.mode='FACE_AREA';w=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=w;w.name=o.name
    return o
if __name__=='__main__':
    O=[even(make('rear_frame_rail_'+n,rail(s),K,32)) for s,n in((1,'left'),(-1,'right'))]
    O.append(even(dark_below(make('trunk_floor',floor_(),'body',32))));save('trunk',O)
