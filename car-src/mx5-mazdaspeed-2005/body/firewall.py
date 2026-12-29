"""Firewall with toe board, front floor and front of the gearbox tunnel: pressed sheet metal, one connected solid named body.
Wall, toe board and floor follow one line (body_if TOE); everything that mounts on them is read from the joints: pads, holes, dish of the brake booster"""
from start import *
from mathutils.geometry import delaunay_2d_cdt
from anchors import JOINTS
CS=m3.CrossSection;JR=m3.JoinType.Round
F,B=FIRE_F,FIRE_R;T=.25;FU=FLOOR-T                             # FU: underside of the floor
TX,TZ,TR,TN=TUN
# ---------------- flat shapes
def rect(x0,x1,z0,z1,r=0):
    c=CS.square((x1-x0-2*r,z1-z0-2*r)).translate((x0+r,z0+r));return c.offset(r,JR,2,20) if r else c
def disc(x,z,r,n=32):return CS.circle(r,n).translate((x,z))
def slot(a,b,r,n=16):return CS.batch_hull([disc(*a,r,n),disc(*b,r,n)])
def soft(c,r):return c.offset(-r,JR,2,24).offset(2*r,JR,2,24).offset(-r,JR,2,24)
def add(*c):return CS.batch_boolean(list(c),m3.OpType.Add)
# ---------------- pressed panel: outline with beads and embossed pads, each a shape with its height and the width of its shoulder
FR=np.array([0,.15,.36,.64,.85,1.]);HT=np.array([0,.012,.22,.78,.988,1.]);LM=4.7      # LM: longest edge of the mesh
def inside(c,p):
    """distance inside shape c (0 outside)"""
    k=np.zeros(len(p),bool);d=np.full(len(p),1e9)
    for q in c.to_polygons():
        a=np.array(q);b=np.roll(a,-1,0)
        for u,w in zip(a,b):
            e=w-u;L=e@e
            if L<1e-14:continue
            g=p-u;t=np.clip(g@e/L,0,1);d=np.minimum(d,np.hypot(*(g-t[:,None]*e).T))
            s=(u[1]>p[:,1])!=(w[1]>p[:,1])
            if s.any():k[s]^=p[s,0]<u[0]+(p[s,1]-u[1])*e[0]/e[1]
    return np.where(k,d,0)
def split(q,close=True):
    q=[np.array(a,float) for a in q];o=[]
    for a,b in zip(q,q[1:]+q[:1]):
        k=int(np.hypot(*(b-a))//LM)+1;o+=[a+(b-a)*i/k for i in range(k)]
    if not close:return o[:len(o)-(int(np.hypot(*(q[0]-q[-1]))//LM)+1)]+[q[-1]]
    return o
def mesh2(P,E,o):
    """even triangles inside outline o through the given points and edges"""
    p=np.array([tuple(v) for v in P]);x0,y0,x1,y1=o.bounds();g=4.3;G=np.array([(x0+(i+.5*(j%2))*g,y0+j*g*.87) for i in range(int((x1-x0)/g)+2) for j in range(int((y1-y0)/g/.87)+2)])
    e=np.array(E);a=p[e[:,0]];d=p[e[:,1]]-a;L=np.maximum((d*d).sum(1),1e-12);k=inside(o,G)>.8
    for i in np.nonzero(k)[0]:
        t=np.clip(((G[i]-a)*d).sum(1)/L,0,1);k[i]=np.hypot(*(G[i]-a-t[:,None]*d).T).min()>1.3
    P=list(P)+[V((float(x),float(y))) for x,y in G[k]]
    r=delaunay_2d_cdt(P,E,[],0,1e-5);p=np.array([tuple(v) for v in r[0]]);t=np.array(r[2]);return p,t[inside(o,p[t].mean(1))>1e-6]
class Panel:
    def __init__(s,outline,lv=FR):s.lv=lv;s.o=outline;s.f=[];s.br=[]
    def press(s,c,h,w=.9):
        if not c.is_empty():s.f.append((c,h,w))
        return s
    def height(s,p):
        z=np.zeros(len(p))
        for c,h,w in s.f:z+=h*np.interp(inside(c,p)/w,FR,HT)
        return z
    def tin(s):
        P=[];E=[]
        def ring(q,close=True):
            q=split(q,close);n=len(P);P.extend(V((float(x),float(y))) for x,y in q);k=len(q);E.extend((n+i,n+(i+1)%k) for i in range(k if close else k-1))
        for q in s.o.to_polygons():ring(q)
        for c,h,w in s.f:
            for f in s.lv:
                for q in c.offset(-w*float(f),JR,2,24).simplify(.012).to_polygons():
                    if len(q)>2:ring(q)
        x0,y0,x1,y1=s.o.bounds()
        for v in s.br:
            if y0+1e-3<v<y1-1e-3:ring([(x0-1,v),(x1+1,v)],False)
        return mesh2(P,E,s.o)
    def solid(s,m,back,flat=False):
        """m(u,v,h) -> points; back: function height -> height of the other face; flat: the other face gets a plain mesh"""
        p,t=s.tin();h=s.height(p);a=m(p[:,0],p[:,1],h);E={(x[i],x[(i+1)%3]) for x in t for i in range(3)};rim=[(i,j) for i,j in E if (j,i) not in E];n=len(p)
        if flat:
            u=sorted({i for e in rim for i in e});nr={i:k for k,i in enumerate(u)};P=[V(p[i].tolist()) for i in u];R=[(nr[i],nr[j]) for i,j in rim]
            x0,_,x1,_=s.o.bounds()
            pb=p[u]
            for v in s.br:
                q=sorted([k for k in range(len(u)) if abs(p[u[k]][1]-v)<1e-6],key=lambda k:p[u[k]][0])
                if len(q)>1:
                    l=split([p[u[q[0]]],p[u[q[-1]]]],False)[1:-1];k=len(P);P+=[V(z.tolist()) for z in l];c=[q[0]]+list(range(k,k+len(l)))+[q[-1]];R+=list(zip(c,c[1:]))
            pb,tb=mesh2(P,R,s.o);mp=[int(np.hypot(*(pb-p[i]).T).argmin()) for i in u];nb={i:n+mp[k] for k,i in enumerate(u)}
        else:pb,tb,nb=p,t,{i:i+n for i in range(n)}
        hb=back(s.height(pb));f=[tuple(x) for x in t]+[(x[0]+n,x[2]+n,x[1]+n) for x in tb]
        for i,j in rim:f+=[(j,i,nb[i]),(j,nb[i],nb[j])]
        v=np.vstack([a,m(pb[:,0],pb[:,1],hb)]);f=np.array(f);u=np.unique(f);k=np.zeros(len(v),int);k[u]=np.arange(len(u));v=v[u];f=k[f]
        if (np.cross(v[f[:,1]],v[f[:,2]])*v[f[:,0]]).sum()<0:f=f[:,::-1]
        g=M(m3.Mesh64(v,f.astype('uint64')));assert not g.is_empty(),g.status();return g
def along(pts):
    """map for a panel bent along a line in the y,z plane: v = way along the line, h = height off it to its left"""
    q=np.array(pts,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];d=np.diff(q,axis=0);d/=np.hypot(*d.T)[:,None];n=np.c_[-d[:,1],d[:,0]]
    N=np.vstack([n[:1],n[:-1]+n[1:],n[-1:]]);N/=np.hypot(*N.T)[:,None];N/=np.r_[1,(N[1:-1]*n[1:]).sum(1),1][:,None]
    def m(u,v,h):
        u=np.asarray(u,float);y,z,ny,nz=[np.interp(v,s,c) for c in(q[:,0],q[:,1],N[:,0],N[:,1])];return np.stack([u,y+ny*h,z+nz*h],-1)
    return m,s
def bend(pts,k=5):
    """corners (y,z,radius) -> line with round bends"""
    o=[]
    for i,p in enumerate(pts):
        c=np.array(p[:2],float);r=p[2] if len(p)>2 else 0
        if not r:o.append(c);continue
        a=np.array(pts[i-1][:2])-c;b=np.array(pts[i+1][:2])-c;a/=np.linalg.norm(a);b/=np.linalg.norm(b)
        w=math.acos(np.clip(a@b,-1,1));L=r/math.tan(w/2);m=(a+b)/np.linalg.norm(a+b);C=c+m*r/math.sin(w/2);A=c+a*L-C;D=c+b*L-C;W=math.acos(np.clip(A@D/r/r,-1,1))
        for t in np.linspace(0,1,k):o.append(C+(A*math.sin((1-t)*W)+D*math.sin(t*W))/math.sin(W))
    return o
# ---------------- one line for wall, toe board and floor: front face (E) and cabin side (C)
RB,RL_=2.5,2.4                                                 # bend under the wall, bend in front of the floor
SL=np.array([TOE[1][0]-F,TOE[1][1]-WALL_LOW]);SL/=np.hypot(*SL)   # SL: down the slope
NT=np.array([-SL[1],SL[0]])                                    # square to the slope, into the cabin (y,z)
yf=F+(WALL_LOW-FU)*SL[0]/-SL[1]                                # slope meets the underside of the floor
CUT=math.tan(math.acos(-SL[1])/2)*RB;ZB=round(WALL_LOW-0+CUT+.25,2)       # panel of the wall ends here, just above the bend
END=Y_END+.6                                                   # everything is made longer and cut square at Y_END
EP=np.array(bend([(F,ZB),(F,WALL_LOW,RB),(yf,FU,RL_),(END,FU)],6))
TT=(B-F)*NT[0]                                                 # the toe board is as thick as the wall along y; TT: square to it
yc=lambda z:B+(WALL_LOW-z)*SL[0]/-SL[1]                        # y of the slope's cabin side at z
zc_=WALL_LOW                                                   # wall's rear face meets it here
CP=np.array(bend([(B,COWL_SEAM),(B,zc_,3.0),(yc(FLOOR),FLOOR,1.2),(END,FLOOR)],6))
FM,FS=along(EP);VB=float(FS[7]);VE=float(FS[-1])               # VB: the bend in front of the floor starts
def line_y(P,z):return float(np.interp(-z,-P[:,1],P[:,0]+1e-9*np.arange(len(P))))
def line_z(P,y):return float(np.interp(y,P[:,0]+1e-9*np.arange(len(P)),P[:,1]))
def line_n(P,p):
    """normal of the line at the nearest place, into the cabin"""
    a=P[:-1];d=P[1:]-a;t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1);i=int(np.hypot(*(p-a-t[:,None]*d).T).argmin());d=d/np.hypot(*d.T)[:,None]
    N=np.c_[-d[:,1],d[:,0]];j=i+(1 if t[i]>.5 else -1);k=abs(t[i]-.5);n=N[i]*(1-k)+N[j]*k if 0<=j<len(N) else N[i];return n/np.hypot(*n)
def way(y,z):"way along the front line at a point on it";a=EP[:-1];d=EP[1:]-a;p=np.array([y,z]);t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1);i=int(np.hypot(*(p-a-t[:,None]*d).T).argmin());return float(FS[i]+t[i]*np.hypot(*d[i]))
def cab(x,v,h=0.):"point on the cabin side of the floor";return FM(np.array([x]),np.array([v]),np.array([T+h]))[0]
# ---------------- joints of this part: front of the wall, slope, underside of the floor, cabin side
def mine():
    o=dict(front=[],slope=[],floor=[],cabin=[],toe=[],tunnel=[])
    for i,j in JOINTS.items():
        if j['a']!='body' or j['type']=='weld' or (j['type']=='rest' and 'hole' not in j):continue      # carpet and the like only lie on the sheet
        d=axis(i);k='front' if d.y<-.98 else 'cabin' if d.y>.98 else 'floor' if d.z<-.98 else 'slope' if abs(d.y+NT[0])<.03 and d.z<0 else 'toe' if abs(d.y-NT[0])<.03 and d.z>0 else 'tunnel' if abs(d.y)<.02 and d.z>.2 else None
        assert k,('joint faces no sheet of this part',i,tuple(d))
        if k=='slope':q=(V((0,at(i).y-F,at(i).z-WALL_LOW))).dot(V((0,*NT)));assert abs(q)<1.0,(i,'is off the slope by',q)
        if k=='toe':q=V((0,at(i).y-B,at(i).z-WALL_LOW)).dot(V((0,*NT)));assert abs(q)<.02,(i,'is off the cabin side of the slope by',q)
        if k=='floor':assert abs(at(i).z-FU)<.05,(i,'is off the underside of the floor')
        o[k].append(i)
    return o
JO=mine();GONE=('body.brake_booster','body.brake_booster_studs','body.pedal_bracket_studs','body.clutch_master_cylinder.spigot')
BO=at('body.brake_booster')
def wh(i):z=JOINTS[i].get('hole') or size(i);return z if isinstance(z,(list,tuple)) else (z,z)
STUD=[i for i in JO['cabin'] if 'stud M' in JOINTS[i].get('note','')]                          # welded studs, no hole
def through(i):"front joint whose fastener comes from a hole of the cabin side";return any('hole' in JOINTS[k] and math.hypot(at(k).x-at(i).x,at(k).z-at(i).z)<.05 for k in JO['cabin'])
def passes(i):"front opening that goes on into a hole of the cabin side";return any(JOINTS[k]['type']=='bore' and math.hypot(at(k).x-at(i).x,at(k).z-at(i).z)<.6 for k in JO['cabin'])
FW=(0,-1,0);SF=(0,-NT[0],-NT[1]);UP=(0,0,1)
def around(i,x0,x1,z0,z1):p=at('body.'+i);return(p.x+x0,p.x+x1,p.z+z0,p.z+z1)
# plates larger than their joint: x0,x1,z0,z1. No bead, weld or plug inside
PADS=dict(abs=around('abs_unit_body_bracket',-5.7,8.7,-4.9,8.4),fuse=around('fuse_box_bracket',-5.2,5.1,-1.6,2.6),washer=around('washer_tank',-2.1,2.1,-7.6,2.8),clutch=around('clutch_master_cylinder',-4.1,4.1,-3.7,4.0))
BUSY=list(PADS.values())+[(at(i).x-wh(i)[0]/2,at(i).x+wh(i)[0]/2,at(i).z-wh(i)[1]/2,at(i).z+wh(i)[1]/2) for i in JO['front'] if not i.startswith(GONE)]
SH=at('footwell.steering_shaft_boot');SHR=size('footwell.steering_shaft_boot')/2;RIM=1.0       # steering shaft's opening, flat rim round it on the cabin side
BUSY.append((SH.x-SHR-RIM,SH.x+SHR+RIM,SH.z-SHR-RIM,SH.z+SHR+RIM))
GUTTER=-1.5                                                    # underside of the cowl's gutter behind the wall: the dish is flat below it
RM=BOOSTER['half'][0];LIP=.5                                                 # booster's dish: radius at its mouth, roll of its edge
def clear(x,z,r):return all(not(a-r<x<b+r and c-r<z<d+r) for a,b,c,d in BUSY) and math.hypot(x-BO.x,z-BO.z)>RM+LIP+r
def clear_s(x,v,r):return all(abs(x-at(i).x)>wh(i)[0]/2+r or abs(v-way(at(i).y,at(i).z))>max(wh(i)[1]/2,.9)+r for i in JO['slope'])
def spot(p,d,m='body'):
    p=np.array(p,float);d=np.array(d,float)/np.linalg.norm(d);return paint(rod(p-d*.08,p+d*.04,.3,8,.22),m)
def plug(p,d,r):
    return paint(rev([(0,-.15),(r*.86,-.15),(r*.86,0),(r*1.14,0),(r*1.14,.06),(r*1.02,.15),(r*.62,.17),(r*.52,.09),(0,.09)],p,d,20),'rubber')
def grommet(p,d,r,i0,deep):
    """rubber ring in its hole, i0 = radius of the line through it"""
    return paint(rev([(r*.86,-deep),(r*.86,-.1),(r,-.06),(r+.06,.1),(r,.33),(r*.9,.44),(r*.8,.58),(max(r*.62,i0+.16),.62),(i0+.12,.68),(i0,.66),(i0,-deep)],p,d,24),'rubber')
# ================ wall
RING={'engine_harness':(4.4,3.5),'accelerator_cable':(2.0,1.1),'heater_hose_supply':(3.1,2.2),'heater_hose_return':(3.1,2.2),'ac_cooler_pipe_1':(2.4,1.6),'ac_cooler_pipe_2':(2.7,1.9)}    # flat round, rubber ring
OPEN={'washer_hose_fittings':(.86,.1),'canister_vapor_pipe_fittings':(.86,.85),'fuel_feed_hose_rear_fittings':(.72,1.25)}      # hole that a neighbour's own fitting covers: radius, room behind it
def booster():
    """dish that takes the rear of the booster: (shell behind the wall, cutter)"""
    fx,fz=BOOSTER['flat'];yb=BO.y;yr=yb+(B-F);n=72;th=np.arange(n)*2*math.pi/n;c,s_=np.cos(th),np.sin(th)
    ring=lambda y,r:[(BO.x+a*q,y,BO.z+b*q) for a,b,q in zip(c,s_,np.broadcast_to(r,n))]
    def rays(q):
        """radius of an outline round the middle in every direction"""
        q=np.array(q.to_polygons()[0]);e=np.roll(q,-1,0)-q;R=[]
        for a,b in zip(c,s_):
            D=a*e[:,1]-b*e[:,0];D=np.where(abs(D)<1e-12,1e-12,D);k=(q[:,0]*e[:,1]-q[:,1]*e[:,0])/D;u=(q[:,0]*b-q[:,1]*a)/D;R.append(k[(u>=-1e-9)&(u<=1+1e-9)&(k>0)].max())
        return np.array(R)
    # beside the steering shaft's opening the round outline is cut straight, off: how far the straight stays from the edge of the opening
    sx,sz=SH.x-BO.x,SH.z-BO.z;ds=math.hypot(sx,sz);aa=math.degrees(math.atan2(sz,sx))
    def out(r,off):return rays((CS.circle(r,144)^rect(-40,ds-SHR-off,-40,40).rotate(aa)).offset(-3.2,JR,2,96).offset(3.2,JR,2,96))
    R=rays((rect(-fx,fx,-fz,fz)^rect(-40,ds-SHR-4.8,-40,40).rotate(aa)).offset(-2.6,JR,2,96).offset(2.6,JR,2,96));t=np.linspace(0,math.pi/2,6)      # R: flat field
    r1,yk=RM-1.15,yb-1.25;l_=.35;k=[ring(F-.4,out(RM+LIP,.65)),ring(F,out(RM+LIP,.65))]+[ring(F+LIP*(1-math.cos(a)),out(RM+LIP*(1-math.sin(a)),.65+l_*math.sin(a))) for a in t[1:]]
    k+=[ring(yk+1.25*math.sin(a),out(r1+.35-1.25*(1-math.cos(a)),2.7+1.25*(1-math.cos(a)))) for a in t]+[ring(yb,3.0)]
    # cabin side: wide roll out of the wall, steep side, dome up to the flat field
    ro=out(RM+1.7,RIM+.02);f=1.3;g=[ring(B-.8,ro)]+[ring(B+f*(1-math.cos(a)),ro-f*math.sin(a)) for a in t*.86]
    o=np.ones(n);y0=g[-1][0][1];r0=ro-f*math.sin(t[-1]*.86)
    for a in np.linspace(0,1,8)[1:]:                           # soft curve: side -> dome -> flat
        q=lambda P1,P2,P3:(1-a)**3*np.array((o*y0,r0))+3*a*(1-a)**2*np.array(P1)+3*a*a*(1-a)*np.array(P2)+a**3*np.array(P3)
        y,r=q((o*(yr-1.0),r0-1.0),(o*(yr-.02),r0-1.9),(o*yr,R));g.append([(BO.x+a_*w,h,BO.z+b_*w) for a_,b_,w,h in zip(c,s_,r,y)])
    return loft(g),loft(k)
def wall():
    P=[disc(BO.x,BO.z,RM+LIP+1.5,60)]                          # what stays on the plane: the places where parts sit
    for q in PADS.values():P.append(rect(*q))
    for i in JO['front']:
        if i.startswith(GONE):continue
        p=at(i);n=i[5:];w,h=wh(i)
        if n in RING:P.append(disc(p.x,p.z,RING[n][0]))
        elif JOINTS[i]['type']=='face':P.append(rect(p.x-w/2-.9,p.x+w/2+.9,p.z-h/2-.9,p.z+h/2+.9))
        else:P.append(disc(p.x,p.z,max(w,h)/2+.8))
    f_=lambda *n:[at('body.'+i) for i in n]                    # plain fields round groups of small fittings
    for q,m in((f_('brake_vacuum_pipe_fittings.1','brake_vacuum_pipe_fittings.3','brake_pipe_primary_fittings.1'),2.2),(f_('heater_hose_return','washer_hose_fittings','brake_pipe_joint','accelerator_cable'),3.2),(f_('brake_booster','washer_hose_fittings'),0),(f_('clutch_master_cylinder','clutch_pipe_fittings'),4.3)):P.append(rect(min(v.x for v in q)-m,max(v.x for v in q)+m,min(v.z for v in q)-m,9))
    for i in JO['cabin']:
        if not i.startswith(GONE):P.append(disc(at(i).x,at(i).z,wh(i)[0]/2+1.3))
    side=[ledge(s,F)[0] for s in(1,-1)];x1,x0=side[0]-1.5,1.5-side[1];XR=46.4   # inner fenders end on the wall: flat round their seam
    P+=[rect(-80,80,COWL_SEAM-1.6,9),rect(-80,80,-60,ZB+1.6),rect(x1,80,-60,9),rect(-80,x0,-60,9),rect(XR-1,80,-60,SHELF+1.3),rect(-80,1-XR,-60,SHELF+1.3)]
    out=rect(-KICK_X,KICK_X,ZB,COWL_SEAM);keep=soft(add(*P),.9);low=soft(rect(-80,80,-60,9)-keep,.8);low=add(*[q for q in low.decompose() if q.area()>30])
    w=Panel(out);w.press(low,-.55,1.0)
    hx=(at('body.ac_cooler_pipe_2').x,at('body.heater_hose_return').x-3.2+.6);hz=at('body.engine_harness').z-RING['engine_harness'][0]
    mid=soft(rect(hx[0]+4.6,hx[1]-2.4,ZB+2.7,hz-.4)-keep.offset(1.3,JR,2,24),1.2);w.press(mid,-.8,.95)
    bead=lambda a,b,r=1.0,h=-.5,wd=.75:w.press(slot(a,b,r)^low.offset(-1.15,JR,2,24),h,wd)
    for a_,b_ in BEADS:bead(a_,b_)
    for s in(1,-1):w.press(rect(*sorted((s*(XR+3.2),s*(min(side)-1.6))),ZB+2.0,SHELF-1.6,1.6),-.45,.9)          # below the shelf of the bay
    g=w.solid(lambda u,v,h:np.stack([u,F-h,v],-1),lambda h:0*h-(B-F),True)
    c=[];a=[]
    dish,k=booster();g=union([g,cut(dish,[M.cube((60,20,20)).translate((BO.x-30,B+.001,GUTTER))])]);c.append(k)
    thru=lambda p,r,n,y1=B:c.append(rod((p.x,F-.5,p.z),(p.x,y1+.5,p.z),r,n));yr=BO.y+B-F
    thru(BO,size('footwell.booster_nose')/2+.02,40,yr)                                         # push rod, four studs; the nuts sit on the cabin side
    for i in(1,2,3,4):thru(at(f'body.brake_booster_studs.{i}'),JOINTS[f'footwell.brake_bracket.{i}']['hole']/2,24,yr)
    q=at('body.clutch_master_cylinder.spigot');thru(q,size('body.clutch_master_cylinder.spigot')/2+.05,48)
    for i in JO['front']:
        if i.startswith(GONE):continue
        n=i[5:];t=JOINTS[i]['type'];p=at(i);r=max(wh(i))/2+.02
        if t=='thread' and through(i):continue
        if t=='thread':                                        # threaded hole, its nut is welded behind the face
            q=(p.x,F,p.z);c.append(rod((p.x,F+1.7,p.z),(p.x,F-.5,p.z),r,24));a.append(paint(rod((p.x,F+1.72,p.z),(p.x,F+1.64,p.z),r+.03,24),'bore'))
            if 'washer' in i:c.append(rod((p.x,F+1.7,p.z),(p.x,F+.9,p.z),r+.08,24))
        elif n in RING:
            r=RING[n][1];q=(p.x,F,p.z);o=REG[n]['od']/2+.02;hp=t=='nipple';b,l=csg.bore(q,FW,r*.8,1.75);c.append(b);a+=([] if passes(i) else [l])+[grommet(q,FW,r,.7 if hp else o,1.72)]
            if hp:
                dd=axis(i);s=V(p);a.append(paint(rev([(.5,-1.2),(.74,-1.2),(.74,2.1),(.8,2.25),(.7,2.5),(.56,2.5),(.5,2.4)],s,dd,20),'steel'));a.append(paint(rod(s-dd*.9,s+dd*1.5,.6,14),'bore'))
        elif n.endswith('.wall'):thru(p,r,24)                 # plain hole through both faces
        elif n in OPEN:b,l=csg.bore((p.x,F,p.z),FW,OPEN[n][0],OPEN[n][1]);c.append(b);a.append(l)
    for i in JO['cabin']:                                      # holes seen from the cabin
        if i.startswith(GONE):continue
        p=at(i);t=JOINTS[i]['type'];r=max(wh(i))/2+(0 if 'hole' in JOINTS[i] else .02)
        if i in STUD:a.append(csg.thread((p.x,B-.1,p.z),(p.x,B+1.45,p.z),size(i)/2,mat='zinc'));continue
        if p.y>B+.1 and t=='thread':                           # weld nut on the dish, its face on the joint
            c.append(rod((p.x,p.y-1.5,p.z),(p.x,p.y+.5,p.z),r,24));a+=[paint(rod((p.x,p.y-1.2,p.z),(p.x,p.y,p.z),.62,6)-rod((p.x,p.y-1.5,p.z),(p.x,p.y+.5,p.z),r,24),'zinc'),paint(rod((p.x,p.y-1.52,p.z),(p.x,p.y-1.44,p.z),r+.03,24),'bore')];continue
        if p.y>B+.1:continue                                   # on the dish: cut above
        if t=='rest':c.append(rod((p.x,B-1.5,p.z),(p.x,B+.5,p.z),r,20));a.append(paint(rod((p.x,B-1.52,p.z),(p.x,B-1.44,p.z),r+.03,20),'bore'))      # push clip
        elif t=='thread':c.append(rod((p.x,B-1.7,p.z),(p.x,p.y+.5,p.z),r,24));a.append(paint(rod((p.x,B-1.72,p.z),(p.x,B-1.64,p.z),r+.03,24),'bore'))
        elif t in('bore','plug','nipple') or 'hole' in JOINTS[i]:thru(p,r,48 if r>1.3 else 24)
    for x,z,r in PLUGS:                                        # tooling holes with rubber plugs
        if clear(x,z,r+.3):a.append(plug((x,F-float(w.height(np.array([(x,z)]))[0]),z),FW,r))
        else:print('no room for plug',x,z)
    X=np.arange(-66,67,4.4)
    for x in X:
        for z in(COWL_SEAM-.65,ZB+.75):
            if clear(x,z,.45):a.append(spot((x,F,z),FW))
    for s,x in((1,side[0]+3.4),(-1,-side[1]-2.4)):             # seam of the inner fender
        for z in np.arange(ZB+4,0,4.6):
            if clear(x,z,.4) and all(math.hypot(x-at(i).x,z-at(i).z)>max(wh(i))/2+.5 for i in JO['cabin']):a.append(spot((x,F,z),FW))
    for t in np.arange(0,2*math.pi,2*math.pi/16):              # round the dish
        x,z=BO.x+(RM+LIP+.9)*math.cos(t),BO.z+(RM+LIP+.9)*math.sin(t)
        if clear(x,z,.3):a.append(spot((x,F,z),FW))
    return g,c,a,w,mid
BEADS=[((x,-20.2),(x,-2.6)) for x in(-35.4,-32.1,-28.8,-25.5)]+[((x,-31),(x,-18.4)) for x in(-43.6,-40.2,-36.8)]+[((-56.4,z),(-47,z)) for z in(-18.7,-21.6)]+[((x,-14.6),(x,-8.3)) for x in(-58.6,-55.4)]
BEADS+=[((-13.6,-1.2),(4.4,-1.2)),((-7.4,-4.4),(11.8,-4.4)),((-7.4,-7.6),(11.8,-7.6)),((10.4,-1.2),(15.6,-1.2))]+[((x,-31),(x,-22.3)) for x in(22.2,25.4,28.6,31.9)]+[((x,-31),(x,-22)) for x in(35.2,38.5,41.8)]+[((54.5,z),(59.4,z)) for z in(-19,-21.8)]
BEADS=[b for b in BEADS if not(b[0][0]==b[1][0] and abs(b[0][0]-SH.x)<SHR+RIM+1.5 and b[1][1]>SH.z-SHR-3)]      # none cut short below the steering shaft's opening
PLUGS=[(-33.3,-29.6,.8),(57.0,-4.9,.7)]
def insulation(mid):
    """felt pad in the recessed middle, held by push clips"""
    o=mid.offset(-1.15,JR,2,24);p=Panel(o,(0,.36,.64,1));x0,z0,x1,z1=o.bounds();zm=(z0+z1)/2;f=lambda k:x0+(x1-x0)*k
    p.press(rect(-90,90,-90,90)^o,.28,.55);inn=o.offset(-1.3,JR,2,24)
    for k in np.arange(1,7)/7:p.press(slot((f(k),-60),(f(k),0),.42)^inn,-.3,.4)
    g=paint(p.solid(lambda u,v,h:np.stack([u,F+.62-h,v],-1),lambda h:0*h-.85,True),'dark');a=[g]
    for k,z in[(k,z) for k in(1/14,.5,13/14) for z in(z0+2.2,z1-2.2)]+[(4/14,zm),(10/14,zm)]:
        if inside(o,np.array([(f(k),z)]))[0]>.9:a.append(paint(rev([(0,-.6),(.3,-.6),(.3,0),(1.0,0),(1.02,.07),(.8,.16),(.42,.2),(.36,.12),(0,.12)],(f(k),F+.34,z),FW,18),'plastic'))
    return a
# ================ tunnel: section in x,z, drawn along y
LX,LL=TX-TR,25.1;ZS=-43.3;RV,RC=2.1,1.3                        # inner faces of its side walls, height of the shoulder, bends at the shoulder's two ends
LEG=-50.2                                                      # side walls are straight below this
def rib(y):return max([.42*(.5+.5*math.cos(math.pi*min(1,abs(y-c)/1.05))) for c in(62.2,66.4,70.6,74.8)])
def section(y,o=0.):
    """tunnel at y from left foot to right foot, o cm outside of its inner face"""
    u=max(0,(y-60)/20);R=TR-.9*u;arc=lambda c,z,r,a,b,n:[(c+r*math.cos(t),z+r*math.sin(t)) for t in np.linspace(a,b,n)]
    zv=ZS+RV;xv=TX+math.sqrt((R+RV)**2-(zv-TZ)**2);a1=math.atan2(zv-TZ,xv-TX)
    p=[(LX,-60),(LX,-57.5),(LX,-54.5),(LX,-52.3),(LX,LEG),(LX+(TX-R-LX)*.5,(LEG+TZ)/2)]+arc(TX,TZ,R,math.pi,a1,26)
    p+=arc(xv,zv,RV,math.pi+a1,1.5*math.pi,6)[1:]+[(xv+(LL-RC-xv)*t,ZS) for t in(.25,.5,.75)]+arc(LL-RC,ZS-RC,RC,math.pi/2,0,7)+[(LL,-47),(LL,LEG),(LL,-52.3),(LL,-54.5),(LL,-57.5),(LL,-60)]
    p=np.array(p);d=np.zeros_like(p);w=np.diff(p,axis=0);w/=np.hypot(*w.T)[:,None];d[1:-1]=w[1:]+w[:-1];d[0]=w[0];d[-1]=w[-1];d/=np.hypot(*d.T)[:,None];n=np.c_[-d[:,1],d[:,0]]
    h=np.clip((p[:,1]-line_z(CP,min(y,END)) -1.4)/1.6,0,1) if y>B else 0*p[:,1];h=h*h*(3-2*h);return p+n*(o+rib(y)*h)[:,None],n
def tunnel():
    Y=sorted(set([51.0,54.5,57.0,59.4,64.3,68.5,72.7,77.0,END]+[round(c+d,3) for c in(62.2,66.4,70.6,74.8) for d in(-1.05,-.6,-.25,.25,.6,1.05)]))
    f=lambda o:loft([[(x,y,z) for x,z in section(y,o)[0]] for y in Y]);return f(T),f(0)
def seam(P,o):
    """where the tunnel's face (o outside of the inner one) meets the line P: points, base normal, tunnel's normal"""
    q=[]
    def leg(x0,ys):
        for y in ys:
            z=line_z(P,y);s,n=section(y,o);k=len(s)//2;s=s[:k] if x0<0 else s[k:][::-1];x=float(np.interp(z,s[:,1],s[:,0])) if (np.diff(s[:,1])>=0).all() else x0;q.append(((x,y,z),line_n(P,(y,z)),(-1 if x0<0 else 1,0)))
    yl=line_y(P,LEG);ys=[y for y in np.r_[np.arange(END,67.4,-2.2),np.arange(66.6,yl+.4,-.55)]]
    leg(LX-o,ys);m=len(section(60)[0])
    for j in range(4,m-4):
        y=55.
        for _ in range(12):s,n=section(y,o);y=line_y(P,s[j][1])
        q.append(((s[j][0],y,s[j][1]),line_n(P,(y,s[j][1])),tuple(n[j])))
    leg(LL+o,ys[::-1]);p=np.array([a for a,_,_ in q]);n1=np.array([(0,*b) for _,b,_ in q]);n2=np.array([(c[0],0,c[1]) for _,_,c in q])
    k=np.r_[True,np.hypot(*(np.diff(p,axis=0)).T[:2])+abs(np.diff(p[:,2]))>.05];return p[k],n1[k],n2[k]
def frames(p,n1,n2):
    t=np.cross(n1,n2);t/=np.linalg.norm(t,axis=1)[:,None];a=np.cross(t,n1);b=np.cross(t,n2);a*=np.sign((a*n2).sum(1))[:,None];b*=np.sign((b*n1).sum(1))[:,None];return a,b
def roll(p,n1,n2,r,lap=0,h=0,out=1,n=6):
    """rounding along an edge: fills the inside corner (out 1; with a flange of width lap and height h) or cuts the outside corner (out -1)"""
    a,b=frames(p,n1,n2);R=[]
    for i in range(len(p)):
        A,Bv=a[i],b[i];ph=math.acos(np.clip(A@Bv,-1,1));m=(A+Bv)/np.linalg.norm(A+Bv);hi=h[i] if np.ndim(h) else h;q=p[i]+Bv*hi/math.sin(ph);ri=r[i];L=ri/math.tan(ph/2);C=q+m*ri/math.sin(ph/2)
        u=(q+A*L-C)/ri;v=(q+Bv*L-C)/ri;w=math.acos(np.clip(u@v,-1,1));arc=[C+ri*(u*math.sin((1-t)*w)+v*math.sin(t*w))/math.sin(w) for t in np.linspace(0,1,n)]
        g=[p[i]-m*.08]
        if lap:                                                # the flange follows the bends of the sheet it lies on
            def on(w,k):e=p[i]+A*w;y,z,a_,b_=foot(e);return np.array((e[0],y+a_*k,z+b_*k))
            g+=[on(lap*.5,-.05),on(lap,-.05),on(lap,hi*.55),on(lap-.14,hi),on(lap*.5+L*.5,hi)]
        else:g+=[arc[0]-n1[i]*.05]
        R.append(g+arc+[arc[-1]-n2[i]*.05])
    return loft(R)
def foot(e):
    a=CP[:-1];d=CP[1:]-a;q=e[1:];t=np.clip(((q-a)*d).sum(1)/(d*d).sum(1),0,1);b=a+t[:,None]*d;i=int(np.hypot(*(q-b).T).argmin());n=line_n(CP,b[i]);return b[i][0],b[i][1],n[0],n[1]
smooth=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def radius(p):return .85-.4*smooth((p[:,0]-21)/4)*smooth((-46-p[:,2])/4)     # smaller beside the frame rail
LAP=1.75
# ================ toe board, floor
def base():
    g=[];a=[];c=[];V47=way(line_y(EP,-47.5),-47.5);SILLT=-47.5;fx=FLOOR_X
    toe_=Panel(add(rect(-KICK_X,KICK_X,0,V47),rect(-fx,fx,0,VB)));toe_.br=[float(v) for v in FS[1:7]]
    fl=Panel(rect(-fx,fx,VB,VE));fl.br=[float(v) for v in FS[8:-1]];v=lambda y:VE-(END-y)
    ok=lambda x,vv,r:clear_s(x,vv,r)
    # three pipes run below the passenger's side at |x| 18..25: nothing stands down there
    # stiffening beads on the engine side of the slope, its cabin side stays smooth
    v0,v1=way(line_y(EP,-38.0),-38.0),way(line_y(EP,-46.0),-46.0)
    ft=sorted({round(at(i).x,2) for i in JO['toe']});xb=(ft[0]+ft[-1])/2 if ft else 58.4      # driver's side: outer bead between the weld nuts of the foot rest
    for x in(-58.4,-54.6,-50.8,50.8,54.6,xb):toe_.press(slot((x,v0),(x,v1),.95),-.45,.75)
    for x in(-16.9,-14.5):toe_.press(slot((x,way(line_y(EP,-45.2),-45.2)),(x,way(line_y(EP,-49.6),-49.6)),.8),-.35,.65)
    for x in(31.4,35.9,40.4):toe_.press(slot((x,v0),(x,way(line_y(EP,-44.6),-44.6)),.95),-.45,.75)
    H=FLOOR_BEAD-FLOOR-.15;w=1.0;r=1.45
    for s in(1,-1):
        for y in(68.0,72.4,76.8):
            for xa,xb in((50.6,58.8),(30.6,42.2)):
                if y==72.4 and xa>50:fl.press(slot((s*xa,v(y)),(s*(xa+1.2),v(y)),r),H,w)
                else:fl.press(slot((s*xa,v(y)),(s*xb,v(y)),r),H,w)
            if s<0:
                near=[at(i).x+max(wh(i))/2+1.0+r for i in JO['floor'] if abs(at(i).y-y)<r+1.3 and at(i).x<-16];fl.press(slot((max([-21.6]+near),v(y)),(-16.0,v(y)),r),H,w)      # the bead stops short of a thread
        for x in(50.6,54.7,58.8)+((21.6,16.0) if s<0 else ()):fl.press(slot((s*x,VB+.62),(s*x,VB+1.9),.6),.4,.5)       # short ribs across the bend
    g+=[paint(toe_.solid(FM,lambda h:0*h+T),'body'),paint(fl.solid(FM,lambda h:h+T),'bodydk')]
    # the toe board is as thick as the wall: body between its pressed front sheet and the plain cabin side; ends beside the sill above SILLT, below that at the floor's edge
    e_=[(float(y+n[0]*.12),float(z+n[1]*.12)) for y,z in EP[1:] if y<yc(FLOOR)+1.2 for n in[line_n(EP,(y,z))]];yq=yc(FLOOR)+1.0
    core=[(F+.13,ZB+.12)]+[q for q in e_ if q[1]<ZB]+[(yq,FU+.12)]+[(yq,line_z(CP,yq))]+[tuple(q) for q in CP[::-1] if q[0]<yq and q[1]<ZB+.1]+[(B,ZB+.12)]
    bx=lambda x,z0,z1:M.cube((2*x,60,z1-z0)).translate((-x,40,z0));k_=prism(core,2*KICK_X,(-KICK_X,0,0),(1,0,0),(0,1,0))-fl.solid(FM,lambda h:0*h-.5).translate((0,.06,.1))      # the ribs across the lower bend stay open from below
    g.append(paint((k_^bx(KICK_X,SILLT,0))+(k_^bx(fx,-70,SILLT+.05)),'body'))
    # upturned flanges at the outer edges: on the pillar above the sill, on the sill's top, on its inner wall
    pr=lambda pts,x0,x1:prism(pts,x1-x0,(x0,0,0),(1,0,0),(0,1,0))
    ys=line_y(CP,SILLT);yt=np.r_[np.arange(ys-.25,END,.7),END];top=lambda y:max(FLOOR_FLANGE,min(SILLT,line_z(CP,y)+1.9))
    lo=[(float(y),line_z(CP,y)-.12) for y in yt];hi=[(float(y),top(y)) for y in yt]
    yp=np.r_[np.arange(B-.3,ys+.05,.6),ys+.02];zk=lambda y:line_z(CP,y) if y>B+.3 else line_z(CP,B+.3);lp=[(float(y),max(SILLT,zk(y)-.12)) for y in yp];hp=[(float(y),zk(y)+2.4) for y in yp]
    for s in(1,-1):
        X=lambda a_,b_:sorted((s*a_,s*b_))
        g.append(paint(pr(lo+hi[::-1],*X(fx-T,fx)),'bodydk'));g.append(paint(pr(lp+hp[::-1],*X(KICK_X-T,KICK_X)),'body'))
        g.append(paint(pr([(line_y(EP,SILLT)+.02,SILLT),(ys+1.9,SILLT),(ys+2.0,SILLT+.12),(ys+1.86,SILLT+T),(line_y(CP,SILLT+T)-.1,SILLT+T)],*X(fx-T,KICK_X)),'body'))
        def edge(P,x,y0,y1,n):
            pp=[q for q in P if y0<q[0]<y1];ye=sorted(set([y0,y1]+[float(q[0]) for q in pp]+list(np.arange(y0,y1,2.5))));m=[(x,y,line_z(P,y)) for y in ye]
            return np.array(m),np.array([(0,*line_n(P,(y,z))) for _,y,z in m]),np.array([n]*len(m),float)
        p,n1,n2=edge(CP,s*(fx-T),ys+.25,END,(-s,0,0));g.append(paint(roll(p,n1,n2,[.6]*len(p)),'bodydk'))
        p,n1,n2=edge(CP,s*(KICK_X-T),B+.1,ys-.05,(-s,0,0));g.append(paint(roll(p,n1,n2,[.6]*len(p)),'body'))
        p,n1,n2=edge(EP,s*fx,line_y(EP,SILLT)+.3,END,(-s,0,0));c.append(roll(p,n1,-n2*-1,[.6]*len(p)))
        for y in np.arange(66,79,4.2):a.append(spot((s*(fx-T),y,FLOOR_FLANGE-1.2),(-s,0,0),'bodydk'))
        for y in(56.0,58.2):a.append(spot((s*(KICK_X-T),y,line_z(CP,y)+1.5),(-s,0,0)))
        for x in(64.6,67.4):a.append(spot((s*x,ys+1.25,SILLT+T),UP))
        # drain plug, welds to the frame rail
        q=cab(s*56.6,v(72.4));a+=[plug(q,UP,1.5),paint(rev([(0,0),(1.2,0),(1.35,.1),(1.2,.3),(0,.3)],q-np.array([0,0,T+.22]),UP,20),'rubber')]
        for x in(25.4,46.95)[(s>0):]:
            for y in np.arange(67.4,79.6,4.0):a.append(spot(cab(s*x,v(y)),UP,'bodydk'))
    return g,c,a,toe_
def slope_joints():
    """places on the slope and under the floor: flat there, real holes; behind them a low rubber cap keeps the cabin closed"""
    c=[];a=[];ad=[]
    for i in JO['slope']+JO['floor']:
        sl=i in JO['slope'];d=np.array(SF if sl else(0,0,-1),float);n=i[5:];t=JOINTS[i]['type'];p=np.array(at(i));q=p-d*((p-np.array((0,F,WALL_LOW) if sl else(0,0,FU)))@d)
        if sl and (t=='thread' or n in OPEN):                  # blind in the thick toe board
            r,dp=OPEN.get(n,(max(wh(i))/2+.02,1.4));b,l=csg.bore(q,d,r,dp);c.append(b);a.append(l)
        elif t=='thread':r=max(wh(i))/2+.02;c.append(rod(q+d*.5,q-d*1.2,r,24));ad.append(paint(rod(q-d*(T-.05),q-d*(T+.65),r+.32,6)-rod(q+d,q-d*3,r,24),'zinc'))
        elif n in OPEN:
            r,dp=OPEN[n];c.append(rod(q+d*.5,q-d*(T+.3),r,24))
            a.append(paint(rev([(r+.5,T-.04),(r+.5,T+.12),(r+.3,T+.16),(r+.2,T+.3),(r+.16,dp+.05),(r-.05,dp+.22),(0,dp+.22),(0,dp),(r-.04,dp),(r-.04,T-.1),(r+.02,T-.1),(r+.02,T-.04)],q,-d,24),'rubber'))
    for i in JO['toe']:                                        # foot rest: hole through the toe board, nut welded to its engine side
        d=np.array((0,*NT));q=np.array(at(i))-d*TT;r=max(wh(i))/2+.02;h=rod(q-d*2,q+d*4,r,24);c.append(h)
        a.append(paint(cut(union([rod(q+d*.05,q-d*.12,.62,24),rod(q+d*.05,q-d*.6,.58,6)]),[h]),'zinc'))
    return c,ad+a
def ground():
    """flat pads with a weld nut on the tunnel: (pads, cutters, nuts). The pad's face goes through the joint"""
    pd=[];c=[];nt=[]
    for i in JO['tunnel']:
        p=np.array(at(i));d=np.array(axis(i));s=section(p[1],T)[0]-p[[0,2]];t=s[:,0]*d[2]-s[:,1]*d[0];h=s@d[[0,2]];k=(abs(t)<4)&(abs(h)<4);o=np.argsort(t[k]);R=-float(np.interp(0,t[k][o],h[k][o]))      # R: joint above the plain sheet
        print('TUNNEL',i,'is',round(R,3),'above the sheet');assert .05<R<.4,(i,'move it onto the tunnel')
        q=lambda h:p+d*h;pd.append(paint(rev([(0,-.45),(1.75,-.45),(1.62,-.17),(1.42,-.04),(1.25,0),(0,0)],p,d,36),'bodydk'))
        r=max(wh(i))/2+.02;h=rod(q(1),q(-2),r,24);c.append(h);k=-R-T;nt.append(paint(cut(rod(q(k+.05),q(k-.5),.58,6),[h]),'zinc'))
    return pd,c,nt
# ================ all in one
W,wc,wa,wp,mid=wall();pg,pc,pa,tp=base();sc,sa=slope_joints();TO,TI=tunnel()
P0,N1,N2=seam(EP,0.);P1,M1,M2=seam(CP,T)
low=M.batch_boolean([prism([(20,60)]+[(F,60)]+[(float(y),float(z)) for y,z in EP]+[(END+2,FU),(END+2,-80),(20,-80)],100,(-50,0,0),(1,0,0),(0,1,0))],m3.OpType.Add)     # everything in front of and below the sheets
tun=cut(TO,[TI,low,M.cube((100,B-.3-30,100)).translate((-50,30,-90))])
fade=.02+.18*(1-smooth((P1[:,1]-76.6)/2.4));lap=roll(P1,M1,M2,radius(P1),LAP,fade)
g=union([paint(cut(W,wc),'body')]+pg)
gp,gc,gn=ground()
g=cut(g,[TI]+sc);g=union([g,paint(cut(union([tun]+gp),[TI]+gc),'bodydk'),paint(lap,'bodydk')])
g=cut(g,[roll(P0,N1,N2,radius(P0)+T,out=-1)]+pc+[M.cube((200,20,100)).translate((-100,Y_END,-90))])
A,_=frames(P1,M1,M2);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P1,axis=0),axis=1))]
for w in np.arange(1.5,s_[-1]-1,3.6):                          # welds along the tunnel's flange
    f=lambda q:np.array([np.interp(w,s_,q[:,k]) for k in range(3)]);p=f(P1+A*(LAP-.45)+M1*fade[:,None])
    if p[1]<79.3:pa.append(spot(p,f(M1),'bodydk'))
g=union([g]+wa+pa+sa+gn+insulation(mid))
print('TRIS',g.num_tri(),'solids',[round(q.volume(),2) for q in g.decompose()][:9])

def even(o,ang=36):
    """flat areas meshed anew with even triangles, no edge over LM: the baked shading needs that and slivers cost triangles"""
    me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=.002,edges=bm.edges[:])
    bmesh.ops.dissolve_limit(bm,angle_limit=.004,use_dissolve_boundaries=False,verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL'})
    for e in[e for e in bm.edges if e.calc_length()>LM]:
        a,b=e.verts;k=int(e.calc_length()//LM)+1;x=a;n_=e
        for j in range(k-1):n_,x2=bmesh.utils.edge_split(n_,x,1/(k-j));n_=next(q for q in x2.link_edges if q.other_vert(x2) is not x);x=x2
    V_=[v.co.copy() for v in bm.verts];bm.verts.index_update();F_=[];Mt=[]
    for f in bm.faces:
        ix=[v.index for v in f.verts];mt=f.material_index
        if len(ix)==3:F_.append(ix);Mt.append(mt);continue
        n=f.normal;ax=max(range(3),key=lambda i:abs(n[i]));R=csg.basis(n);p=np.array([V_[i] for i in ix]);c0=p.mean(0);q=(p-c0)@R
        ok=False
        if f.calc_area()>12 and len(set(ix))==len(ix):
            k=len(ix);c=CS([[(float(a),float(b)) for a,b in q[:,:2]]]);G=[]
            if not c.is_empty():
                pt,t=mesh2([V((float(a),float(b))) for a,b in q[:,:2]],[(i,(i+1)%k) for i in range(k)],c)
                d=np.hypot(*(pt[:,None]-q[None,:,:2]).transpose(2,0,1));near=d.argmin(1);mp=[]
                used=np.unique(t);cr=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0];ar=.5*abs(cr(pt[t[:,1]]-pt[t[:,0]],pt[t[:,2]]-pt[t[:,0]])).sum();h={}
                for x in t:
                    for i in range(3):h[(x[i],x[(i+1)%3])]=1
                rim=[e_ for e_ in h if (e_[1],e_[0]) not in h]
                if abs(ar-f.calc_area())<.01*ar and len(rim)==k and len(set(near[[e_[0] for e_ in rim]]))==k:
                    ok=True;m_={}
                    for i in used:
                        if d[i,near[i]]<1e-4:m_[i]=ix[near[i]]
                        else:m_[i]=len(V_);V_.append(V(c0+R@np.array([pt[i][0],pt[i][1],0.])))
                    s_=cr(pt[t[0][1]]-pt[t[0][0]],pt[t[0][2]]-pt[t[0][0]])
                    for x in t:F_.append([m_[i] for i in(x if s_>0 else x[::-1])]);Mt.append(mt)
        if not ok:
            for x in f_tris(f):F_.append(x);Mt.append(mt)
    bm.free();ms=list(me.materials);nw=bpy.data.meshes.new(me.name);nw.from_pydata(V_,[],F_);nw.update()
    for m_ in ms:nw.materials.append(m_)
    nw.polygons.foreach_set('material_index',Mt);nw.polygons.foreach_set('use_smooth',[True]*len(F_));nw.set_sharp_from_angle(angle=math.radians(ang));o.data=nw;print('EVEN',len(F_));return o
def f_tris(f):
    from mathutils.geometry import tessellate_polygon
    vs=[v.index for v in f.verts];n=len(vs)
    if n==4:
        a,b,c,d=[v.co for v in f.verts];k=(a-c).length<(b-d).length;x=((0,1,2),(0,2,3)) if k else((0,1,3),(1,2,3))
        if all((f.verts[j].co-f.verts[i].co).cross(f.verts[l].co-f.verts[i].co).dot(f.normal)>0 for i,j,l in x):return[[vs[i] for i in q] for q in x]
    t=bmesh.new();w=[t.verts.new(v.co) for v in f.verts];t.verts.index_update();t.faces.new(w).normal_update();bmesh.ops.triangulate(t,faces=t.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY');o=[[vs[v.index] for v in q.verts] for q in t.faces];t.free();return o
def true(o):
    """faces of the wall exactly on their planes after the simplifying"""
    me=o.data;n=len(me.vertices);v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    for y in(F,B):v[abs(v[:,1]-y)<.0015,1]=y
    me.vertices.foreach_set('co',v.ravel());me.update();return o
g=g.simplify(.003);save('firewall',[true(even(make('body',g,'body')))])
