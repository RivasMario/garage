"""Brake pipe under the car, engine bay to rear brakes, with its flare nuts, the connector block at the bay's pipe and one clip of its own. Route: BRIEF3 (final car coordinates).
Sources: manual 557280584 / 189709805 (flare nuts), 581394947 (rear end screwed into the joint block from the front); connector block, sleeves and own clip are estimates."""
from ch import *
import json,numpy as np,manifold3d as m
c=csg;A=lambda *q:np.array(q,float);un=lambda v:v/np.linalg.norm(v);P=c.paint;U_,C_=c.union,c.cut;CS=m.CrossSection
mat('ubrake_coat',(40,46,40),.46,.12,'cast',.05,uvs=.3,coat=.25);mat('ubrake_guard',(20,21,22),.55,0,'rubber',.15,uvs=.3);mat('ubrake_clip',(168,160,136),.4,.8,'cast',.08,uvs=.4)
col=bpy.context.scene.collection;MT=bpy.data.materials
def put(n,g,mt):return c.make(n,g,mt,col,MT)
PR=.24;R_=1.0/2                                                           # tube od 0.48, thread M10
# ------------------------------------------------ places
BAY=A(-37.5,54.3,-44.65)                                                 # closed lower end of the bay's brake_pipe_rear_fittings: collar r .6 from z -43.95 down, hexagon above it
IN=A(-34.9,54.3,-45.5);DIN=A(1,0,0)                                      # port of the connector block, facing inboard (the frame rail's top is at z -46.8: no room to go down)
OUT=A(-37.0,224.1,-41.45);DOUT=A(0,-1,0)                                 # open port of rear_brake_pipe_joint, facing forward; hole 1.05 deep
DEEP=1.03                                                                # flared end sits this deep in both ports
TS=A(0,.5165,-.8563);TN=A(0,-.8563,-.5165)                               # toe board: down its slope, out of its front face
yT=59.5;TOE=A(-25.0,yT,-34.7-(yT-52)*18.9/11.4)+TN*1.0
CLIPS=[('toe',TOE,TS,TN),('floor',A(-23.6,72,-56.1),A(0,1,0),A(0,0,-1))]+[(f'tunnel{i+1}',A(-23.7,y,-48.0),A(0,1,0),A(1,0,0)) for i,y in enumerate((100,128,156))]
WALL=-24.5;OWN=A(-23.5,188.0,-44.7)                                       # own clip on the inner wall of the floor rail
zf=-56.1;tf=(TOE[2]-zf)/.8563
WAY=[(IN-DIN*DEEP,0),((-31.0,54.3,-45.5),2.2),(TOE-TS*3.0,1.4),(TOE+TS*tf,2.5),((-23.6,69.0,zf),4),((-23.6,87.4,zf),2.4),((-23.7,95.2,-48.0),2.4),((-23.7,160.0,-48.0),20),((-23.77,166.0,-48.0),20),((-23.77,179.0,-48.0),4),((OWN[0],185.0,OWN[2]),2.4),((OWN[0],197.7,OWN[2]),2.4),((-37.0,204.5,-44.5),2.4),((-37.0,209.5,-44.2),4),((OUT[0],217.0,OUT[2]),4),(OUT-DOUT*DEEP,0)]
def fillet(W,step=10):
    p=[A(*q) for q,_ in W];o=[p[0]]
    for i in range(1,len(p)-1):
        a,b=un(p[i-1]-p[i]),un(p[i+1]-p[i]);th=math.acos(np.clip(a@b,-1,1));w=math.pi-th;l=W[i][1]/math.tan(th/2);q=p[i]+un(a+b)*W[i][1]/math.sin(th/2);s=p[i]+a*l-q;e=p[i]+b*l-q;n=max(2,math.ceil(math.degrees(w)/step))
        o+=[q+(s*math.sin((1-k/n)*w)+e*math.sin(k/n*w))/math.sin(w) for k in range(n+1)]
    return np.array(o+[p[-1]])
LINE=fillet(WAY);SL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(LINE,axis=0),axis=1))]
at=lambda s:np.array([np.interp(s,SL,LINE[:,i]) for i in range(3)]).T
def near(p):
    f=np.linspace(0,SL[-1],40000);return f[np.argmin(np.linalg.norm(at(f)-A(*p),axis=1))]
def cutline(s0,s1,step=0):
    s=np.unique(np.r_[s0,SL[(SL>s0+.02)&(SL<s1-.02)],s1]);
    if step:s=np.unique(np.r_[s,np.arange(s0,s1,step)])
    return at(s)
def even(a,b,mx=2.9):
    """the line with a ring at least every mx: finalize() then finds nothing to split"""
    s=np.r_[a,SL[(SL>a+.05)&(SL<b-.05)],b];return at(np.concatenate([np.linspace(u,v,math.ceil((v-u)/mx)+1)[:-1] for u,v in zip(s,s[1:])]+[[b]]))
# ------------------------------------------------ the pipe
def end(p,d):
    """double-flared end: p = its face, d along the pipe away from it; bare steel, dark bore"""
    g=c.rev([(.29,0),(.345,.07),(.355,.16),(.24,.34),(.24,1.0),(.0,1.0),(.0,.55),(.16,.55),(.16,.15)],p,d,18)
    return [P(g,'steel'),P(c.rod(p+d*.5,p+d*.6,.18,12),'bore')]
def wrap(s0,s1,pitch=1.0,w=.76,r=.225,h=.33,n=10):
    """spiral guard: a flat plastic band wound round the pipe"""
    N=int(round((s1-s0-w)/pitch*n));T=[];x=None;R=[]
    for i in range(N+1):
        s=s0+w/2+i*(s1-s0-w)/N;t=un(at(s+.02)-at(s-.02));x=c.basis(t)[:,0] if x is None else un(x-t*(x@t));y=np.cross(t,x);a=2*math.pi*i/n;u=x*math.cos(a)+y*math.sin(a);p=at(s)
        R.append([p+u*r-t*w/2,p+u*(h-.03)-t*w/2,p+u*h-t*(w/2-.05),p+u*h+t*(w/2-.05),p+u*(h-.03)+t*w/2,p+u*r+t*w/2])
    return P(c.loft(R),'ubrake_guard')
def sleeve(s0,s1,r=.33):
    q=cutline(s0,s1);d0,d1=un(q[1]-q[0]),un(q[-1]-q[-2]);q=np.vstack([q[0],q[0]+d0*.06,q[1:-1],q[-1]-d1*.06,q[-1]]);k=len(q)-1
    return P(c.pipe(q,lambda t:r-.05*(round(t*k) in(0,k)),12,raw=True),'ubrake_guard')
L=SL[-1];rings=even(.9,L-.9);pp=[P(c.pipe(rings,lambda t:PR+.0012*(round(t*(len(rings)-1))%2),12,raw=True),'ubrake_coat')]+end(LINE[0],DIN)+end(LINE[-1],DOUT)
GUARDS=[(near((-23.6,75.0,zf)),near((-23.6,80.6,zf)),1),(near((-25.6,199.0,-44.6)),near((-31.6,201.8,-44.5)),1),(near((-32.4,54.3,-45.5)),near((-27.2,56.0,-45.3)),0),(near((-25,61.2,-52)),near((-24.4,66.6,zf)),0)]
for a,b,k in GUARDS:pp.append(wrap(a,b) if k else sleeve(a,b))
put('underbody_brake_pipe',U_(pp),'ubrake_coat')
# ------------------------------------------------ flare nuts: hexagon 1.0 across, thread M10; origin on the port's face
def fnut(p,d):
    q=lambda h:p+d*h;hx=1.0/math.sqrt(3)
    b=U_([P(c.rod(q(.1),q(1.15),hx,6)^c.rev([(0,.1),(.5,.1),(.6,.17),(.6,1.05),(.5,1.15),(0,1.15)],p,d,18),'zinc'),P(c.rod(q(-.66),q(.12),.41,18),'zinc'),c.thread(q(-.55),q(.03),R_,.16,'zinc',14)])
    return C_(b,[P(c.rod(q(-2),q(2),PR+.008,14),'zinc'),P(c.rod(q(-.8),q(-.5),.38,14,.2),'zinc')])
put('underbody_brake_pipe_nuts',U_([fnut(IN,DIN),fnut(OUT,DOUT)]),'zinc')
# ------------------------------------------------ connector block under the bay's pipe end
bx,by,bz=BAY;zb=-46.25;z0=-43.95
blk=c.hull(*[c.ball((x,y,z),.12,8) for x in(bx-.82,-35.75) for y in(by-.8,by+.8) for z in(zb+.12,-44.72)])
neck=c.rev([(0,-1.2),(1.0,-1.2),(1.0,-.86),(.88,-.6),(.84,-.45),(.84,-.07),(.77,0),(0,0)],(bx,by,z0),(0,0,1),28)
boss=c.rev([(0,-1.2),(.82,-1.2),(.82,-.8),(.76,-.55),(.74,-.4),(.74,-.07),(.67,0),(0,0)],IN,DIN,26)^c.M.cube((9,9,9)).translate((-40,50,zb+.01))
panel=[c.hull(*[c.ball((x,by+k*.86,z),.13,6) for x in(bx-.42,-36.15) for z in(zb+.42,-45.05)]) for k in(-1,1)]              # shallow pressed fields of the forging
u=C_(U_([C_(blk,panel),neck,boss]),[c.Z(bz,z0+1,bx,by,.602,28),c.Z(-45.5,bz+.1,bx,by,.15,10),c.X(bx-.1,-35.8,by,IN[2],.15,10),c.rev([(0,-DEEP-.02),(.36,-DEEP-.02),(.36,-.86),(R_,-.8),(R_,-.1),(.58,0),(.58,.5),(0,.5)],IN,DIN,24)])
fl=[P(c.Z(-45.55,-45.44,bx,by,.2,10),'bore')]
put('brake_pipe_union',U_([P(u,'brass')]+fl).simplify(.004),'brass')
# ------------------------------------------------ own clip: spring steel strap round a rubber lining, both leaves under one M6 bolt
off=OWN[0]-WALL;t=.12;ra=.36;w=.7
def leaf(ps):
    g=CS.batch_boolean([CS.batch_hull([CS.circle(t/2,8).translate(tuple(a)),CS.circle(t/2,8).translate(tuple(b))]) for a,b in zip(ps,ps[1:])],m.OpType.Add);return g
xa=-off+t/2;xb_=xa+t;rm=ra+t/2
ring=CS.circle(ra+t,24)-CS.circle(ra,24);TOP=2.75;zbolt=2.0
arc=lambda a0,a1,n:[(rm*math.cos(math.radians(a)),rm*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
outer=arc(180,176,2)[:1]+[(-rm,.55),(-rm-.03,.7),(xa+.04,1.05),(xa,1.2),(xa,TOP)];inner=arc(90,120,3)+[(-.3,.62),(-.33,.78),(xb_+.05,1.10),(xb_,1.24),(xb_,TOP-.12)]
prof=(ring-c.cs([(-.33,.2),(-.18,.2),(-.18,.9),(-.33,.9)]))+leaf(outer)+leaf(inner)
prof=prof^c.cs([(-off,-3),(3,-3),(3,4),(-off,4)])                          # flat on the rail
def yplace(g,a,b):return g.extrude(b-a).transform(np.array([[1,0,0,OWN[0]],[0,0,-1,OWN[1]+b],[0,1,0,OWN[2]]],float)) # x, z outline, a..b along y
strap=yplace(prof,-w,w)
sil=c.hull(*[c.X(WALL-1,OWN[0]+1,OWN[1]+y,OWN[2]+z,r,20) for y,z,r in((-w+.3,TOP-.24,.3),(w-.3,TOP-.24,.3))],*[c.X(WALL-1,OWN[0]+1,OWN[1]+y,OWN[2]-1.2,.02,8) for y in(-w+.02,w-.02)]);strap=strap^sil
zB=OWN[2]+zbolt;xh=WALL+2*t
strap=C_(strap,[c.X(WALL-1,OWN[0],OWN[1],zB,.31,18)])
lin=c.Y(OWN[1]-w-.12,OWN[1]+w+.12,OWN[0],OWN[2],ra+.01,18)-c.Y(OWN[1]-2,OWN[1]+2,OWN[0],OWN[2],PR,14)
lip=[c.rev([(PR,0),(ra+.1,0),(ra+.13,.05),(ra+.1,.12),(PR,.12)],(OWN[0],OWN[1]+s*w,OWN[2]),(0,s,0),18) for s in(-1,1)]
hd=c.bolt((xh,OWN[1],zB),(1,0,0),.55,washer=1.24,mat='zinc');th=c.thread((xh+.05,OWN[1],zB),(WALL-1.1,OWN[1],zB),.3,.16,'zinc',10)
put('underbody_brake_pipe_clip',U_([P(strap,'ubrake_clip'),P(U_([lin]+lip),'ubrake_guard'),hd,th]),'ubrake_clip')
# ------------------------------------------------ joints
J={}
def j(k,a,b,ty,p,d,size,src,by):J[k]={'a':a,'b':b,'type':ty,'at':[round(float(q),3) for q in p],'dir':[round(float(q),4) for q in d],'size':size,'src':src,'by':by}
E_='estimate';M1='manual drawing 581394947'
UN='brake_pipe_union';PI='underbody_brake_pipe';NU='underbody_brake_pipe_nuts'
j(UN+'.bay','brake_pipe_rear_fittings',UN,'thread',(bx,by,z0),(0,0,-1),1.2,E_,'itself');j(UN+'.brake_pipe_rear','brake_pipe_rear',UN,'thread',BAY,(0,0,-1),1.2,E_,['brake_pipe_rear_fittings'])
j(NU+'.union',UN,NU,'thread',IN,DIN,1.0,E_,'itself');j(NU+'.rear_joint','rear_brake_pipe_joint',NU,'thread',OUT,DOUT,1.0,M1,'itself')
j(PI+'.union',UN,PI,'plug',LINE[0],DIN,.7,E_,[NU]);j(PI+'.rear_joint','rear_brake_pipe_joint',PI,'plug',LINE[-1],DOUT,.7,M1,[NU])
j(PI+'.nut_front',NU,PI,'bore',IN+DIN*1.15,DIN,.48,E_,'itself');j(PI+'.nut_rear',NU,PI,'bore',OUT+DOUT*1.15,DOUT,.48,M1,'itself')
for n,p,d,o in CLIPS:j(f'{PI}.clip_{n}','underbody_pipe_clips',PI,'clamp',p,o,.48,E_,'itself')
j(PI+'.own_clip','underbody_brake_pipe_clip',PI,'clamp',OWN,(1,0,0),.48,E_,'itself')
j('underbody_brake_pipe_clip.rail','rear_body','underbody_brake_pipe_clip','thread',(WALL,OWN[1],zB),(1,0,0),.6,E_,'itself')
json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../joints3/ubrake.json'),'w'),indent=1)
# ------------------------------------------------ self test: the line runs through every clip middle, straight for 1.5 to both sides
f=np.linspace(0,L,200001);q=at(f)
for n,p,d,_ in CLIPS+[('own',OWN,A(0,1,0),0)]:print('clip',n,p.round(3),'off by',[round(float(np.linalg.norm(q-(p+d*k),axis=1).min()),4) for k in(-1.5,0,1.5)])
print('length',round(L,1),'corners (point, bend radius):');print([([round(float(v),3) for v in a],r) for a,r in WAY]);np.save('/tmp/ubrake_line.npy',LINE)
save('ubrake')
