"""The four round dash vents: housing, ring, ball, felt, clips, duct, and the two felt pads for the center driver's side vent.
Everything is in its level position. The app tilts the ball and the pads together round the middle of the sphere.
Run:  ./b.sh model/x_vents.py      writes work/x_vents.blend and work/anchors.json
Local frame of a vent: origin = middle of the dash opening on the front face of the dash, x = to the right for the driver, y = up, z = out of the dash. cm."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json
from base import *
# ---- PLACEMENT: every position of a vent comes from here. Read from the dashboard's interface.json, these numbers only if it is missing
PLACE={'cl':('center_driver',(6.5,73.22,.48),(0,.927,.375)),'cr':('center_passenger',(-6.5,73.22,.48),(0,.927,.375)),
       'l':('end_driver',(55.5,75,-1),(-.17,.93,.32)),'r':('end_passenger',(-55.5,75,-1),(.17,.93,.32))}
FACE=ROOT+'/spec/interface.json'
if os.path.exists(FACE):
    I=json.load(open(FACE))['vents'];PLACE={k:(n,tuple(I[n]['center']),tuple(I[n]['dir'])) for k,(n,_,_) in PLACE.items()}
    for k,(n,_,_) in PLACE.items():
        if (I[n]['ring_outer_d'],I[n]['opening_d'],I[n]['panel_thickness'])!=(7.8,7.2,.3):print('SIZE CHANGED IN INTERFACE',n,I[n])
else:print('NO INTERFACE FILE, own placement')
# ---- SIZES
RO=3.9;DASH=.3                    # ring outside radius; thickness of the dash panel
ZC=-.70                           # middle of the sphere, behind the dash face
RB=2.86;RL=2.785;RI=2.62          # sphere of the ball; its front lip; inside of the shell
RP=2.90;RS=2.96                   # pocket in the ring; seat in the housing. Between seat and ball: the felt
A0,A1,A2=57.5,73.2,119            # front edge, step of the lip, rear edge of the ball, degrees from its axis
TILT=40.0                         # farthest tilt: the rear edge of the shell stays 2-3 degrees behind the edge of the ring
RM=1.58;TB=.165;HB=1.09            # vane ring radius, vane thickness, rear plane of the vanes from the middle of the sphere
cs=lambda r,a:(r*math.sin(math.radians(a)),r*math.cos(math.radians(a)))
mat('vent_gloss',(13,13,14),.17);mat('vent_silver',(172,173,175),.36,.85,'cast',.10,uvs=1.3);mat('vent_black',(26,27,28),.62);mat('vent_felt',(36,36,40),1,0,'cast',1,uvs=.9)
def arc(r,a,b,n,zc=0):return [(q[0],q[1]+zc) for q in (cs(r,a+(b-a)*i/n) for i in range(n+1))]
def rnd(p,r,n=3):
    """round the corners of a closed profile; r = radius or one radius per corner"""
    o=[];k=len(p)
    for i in range(k):
        a,b,c=V(p[i-1]),V(p[i]),V(p[(i+1)%k]);R=r[i] if isinstance(r,(list,tuple)) else r
        u,w=(a-b),(c-b);t=min(R,u.length*.45,w.length*.45)
        if t<1e-4 or u.angle(w)>math.radians(168):o.append(tuple(b));continue
        q0,q1=b+u.normalized()*t,b+w.normalized()*t;o+=[tuple((q0*(1-s)**2+b*2*s*(1-s)+q1*s*s)) for s in(i_/n for i_ in range(n+1))]
    return o
def tidy(o,ang=32):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bmesh.ops.dissolve_degenerate(bm,dist=2e-4,edges=bm.edges);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();sm(o,ang);return o
def rev(n,prof,m,seg,m2=None,which=None):
    """closed ring turned round z from a closed profile [(r,z)]; which(r,z) picks faces for the second material"""
    k=len(prof);vs=[V((r*math.cos(2*math.pi*j/seg),r*math.sin(2*math.pi*j/seg),z)) for r,z in prof for j in range(seg)]
    fs=[(i*seg+j,i*seg+(j+1)%seg,((i+1)%k)*seg+(j+1)%seg,((i+1)%k)*seg+j) for i in range(k) for j in range(seg)];o=obj(n,vs,fs,m)
    if m2:
        o.data.materials.append(MATS[m2]);o.data.polygons.foreach_set('material_index',[int(which(*[(a+b)/2 for a,b in zip(prof[i],prof[(i+1)%k])])) for i in range(k) for j in range(seg)])
    return tidy(o)
def solid(n,prof,m,seg):
    """solid turned round z: open profile that starts and ends on the axis"""
    p=prof[1:-1];vs=[V((0,0,prof[0][1]))]+[V((r*math.cos(2*math.pi*j/seg),r*math.sin(2*math.pi*j/seg),z)) for r,z in p for j in range(seg)]+[V((0,0,prof[-1][1]))];L=len(vs)-1
    fs=[(0,1+j,1+(j+1)%seg) for j in range(seg)]+[(1+i*seg+j,1+i*seg+(j+1)%seg,1+(i+1)*seg+(j+1)%seg,1+(i+1)*seg+j) for i in range(len(p)-1) for j in range(seg)]+[(L,1+(len(p)-1)*seg+(j+1)%seg,1+(len(p)-1)*seg+j) for j in range(seg)]
    return tidy(obj(n,vs,fs,m))
def bend(n,path,w,t,m,bev=.012):
    """strip of sheet metal: bent along path [(r,z)], w wide, t thick"""
    p=[V(q) for q in path];N=len(p);nr=[]
    for i in range(N):
        d=(p[min(i+1,N-1)]-p[max(i-1,0)]).normalized();nr.append(V((-d.y,d.x)))
    P=[p[i]+nr[i]*t/2 for i in range(N)]+[p[i]-nr[i]*t/2 for i in reversed(range(N))]
    vs=[V((q[0],s*w/2,q[1])) for s in(-1,1) for q in P];k=len(P)
    fs=[(i,i+1,2*N-2-i,2*N-1-i) for i in range(N-1)];fs=fs+[tuple(k+q for q in f) for f in fs]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    return fin(tidy(obj(n,vs,fs,m)),bev,1,ang=60)
def cut(a,b,op='DIFFERENCE'):
    for q in(b if isinstance(b,list) else [b]):
        d=a.modifiers.new('b','BOOLEAN');d.operation=op;d.solver='EXACT';d.object=q;d.material_mode='TRANSFER';app(a);bpy.data.objects.remove(q)
    return tidy(a)
def wedge(n,r0,r1,z0,z1,a,w,m='vent_black',top=None,bev=0):
    """block between two radii, centred on angle a (degrees) round z, w wide. top: (r,z) profile instead of the rectangle"""
    pr=top or [(r0,z0),(r1,z0),(r1,z1),(r0,z1)];k=len(pr);A=math.radians(a);x=V((math.cos(A),math.sin(A),0));y=V((-math.sin(A),math.cos(A),0))
    vs=[x*r+y*(s*w/2)+V((0,0,z)) for s in(-1,1) for r,z in pr];fs=[tuple(range(k)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    o=tidy(obj(n,vs,fs,m));return fin(o,bev,2) if bev else o
# ---- PARTS in the local frame
LATCH=(45,135,225,315);SIDE=(0,180)
def ring_(seg):
    op=math.sqrt(RP**2-ZC**2)
    front=[(3.90,.015),(3.90,.085),(3.888,.135),(3.85,.18),(3.78,.225),(3.66,.28),(3.53,.332),(3.43,.366),(3.375,.379),(3.335,.381),(3.30,.370),(3.268,.348),(3.235,.32),(3.15,.254),(3.02,.155),(2.90,.068),(2.862,.046)]   # painted
    lip=[(2.838,.036),(op+.004,.022)]
    a0=math.degrees(math.acos((0-ZC)/RP));a1=math.degrees(math.acos((-.46-ZC)/RP));pocket=arc(RP,a0,a1,6,ZC)
    back=[(2.92,-.48),(3.05,-.48),(3.07,-.46),(3.07,.09),(3.36,.09),(3.42,.22),(3.62,.22),(3.70,.16),(3.72,.015),(3.735,0),(3.885,0)]
    paint={(round((a[0]+b[0])/2,4),round((a[1]+b[1])/2,4)) for a,b in zip(front,front[1:])}
    o=rev('ring',(front+lip+pocket+back)[::-1],'vent_black',seg,'vent_silver',lambda r,z:(round(r,4),round(z,4)) in paint)
    # four tongues between two slots each, with a hook that snaps into the hole of the housing
    for a in LATCH:
        t=[(2.935,-.40),(3.04,-.40),(3.04,-.475),(3.27,-.49),(3.285,-.52),(3.07,-.73),(3.04,-.765),(2.99,-.765),(2.965,-.74)]
        cut(o,[wedge('n',2.8,3.2,-.6,-.12,a+s*9.7,.09) for s in(-1,1)]);cut(o,wedge('n',0,0,0,0,a,.84,top=t),'UNION')
    return o
def housing_(seg):
    ro=RS+.20;ang=lambda r,z:math.degrees(math.acos((z-ZC)/r))
    nk=2.20;zn=ZC-math.sqrt(RS**2-nk**2);seat=arc(RS,ang(RS,-.86),ang(RS,zn),9,ZC)
    zo=ZC-math.sqrt(ro**2-2.40**2);skin=arc(ro,ang(ro,zo),ang(ro,-1.62),6,ZC)
    p=[(3.10,.03),(3.10,-.80),(3.075,-.845)]+seat+[(nk,-3.55),(nk+.03,-3.60),(2.37,-3.60),(2.40,-3.57)]+skin+[(3.10,-1.58),(3.52,-1.58),(3.54,-1.56),(3.54,-.89),(3.52,-.87),(3.33,-.87),(3.30,-.84),(3.30,.03),(3.28,.05),(3.12,.05)]
    o=rev('housing',p,'vent_black',seg)
    cut(o,[wedge('n',3.0,3.42,-.80,-.455,a,.92) for a in LATCH])
    cut(o,[wedge('n',3.375,3.8,-1.445,-1.005,a,1.10) for a in SIDE]);return o
def felt_(n):
    o=[]
    for a in LATCH:
        vs=[];fs=[];M,N=n,3;aa,ab=95,111;W=25
        for r in(RB+.012,RS-.008):
            for i in range(M+1):
                f=math.radians(a-W+2*W*i/M)
                for j in range(N+1):q=cs(r,aa+(ab-aa)*j/N);vs.append(V((q[0]*math.cos(f),q[0]*math.sin(f),q[1]+ZC)))
        S=(M+1)*(N+1);g=lambda i,j,s=0:s*S+i*(N+1)+j
        for i in range(M):
            for j in range(N):fs+=[(g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1)),(g(i,j,1),g(i+1,j,1),g(i+1,j+1,1),g(i,j+1,1))]
        for i in range(M):fs+=[(g(i,j),g(i+1,j),g(i+1,j,1),g(i,j,1)) for j in(0,N)]
        for j in range(N):fs+=[(g(i,j),g(i,j+1),g(i,j+1,1),g(i,j,1)) for i in(0,M)]
        o.append(fin(tidy(obj('felt',vs,fs,'vent_felt')),.015,1,ang=60))
    return join('felt',o)
def clips_():
    o=[]
    for a in SIDE:
        p=rnd([(4.42,-.327),(3.70,-.327),(3.585,-.46),(3.60,-.98),(3.425,-1.225),(3.60,-1.47),(3.60,-1.66),(3.74,-1.80)],[0,.10,.10,.10,.09,.10,.08,0],4)
        c=bend('clip',p,.86,.05,'steel');cut(c,_pin(4.12));c.data.transform(Matrix.Rotation(math.radians(a),4,'Z'));o.append(c)
    return join('clips',o)
def _pin(x):
    q=solid('n',[(0,-.2),(.14,-.2),(.14,-.45),(0,-.45)],'steel',20);q.data.transform(Matrix.Translation((x,0,0)));return q
def duct_(seg):
    """stub of the air duct, pushed over the neck of the housing. A dark wall deep inside stands for the bend of the duct"""
    p=[(0,-6.0),(2.425,-6.0),(2.425,-3.05),(2.44,-3.02),(2.66,-3.02),(2.68,-3.04),(2.68,-3.21),(2.66,-3.24),(2.60,-3.26),(2.585,-3.30),(2.585,-6.27),(2.64,-6.34),(2.95,-6.34),(2.97,-6.36),(2.97,-6.48),(2.95,-6.5),(2.425,-6.5),(2.425,-6.08),(0,-6.08)]
    o=solid('duct',p,'vent_black',seg);o.data.materials.append(MATS['bore'])
    for f in o.data.polygons:
        if -6.1<f.center.z<-5.9:f.material_index=1
    return o
def ball_(seg,fine=True):
    """middle of the sphere at 0,0,0, pointing along z"""
    n=1 if not fine else 1.6
    out=arc(RL,A0+1.0,A1,int(4*n))+[cs(RL+.01,A1+.25),cs(RB-.012,A1+.95)]+arc(RB,A1+1.4,A2-.6,int(8*n))+[cs(RB-.03,A2)]
    inn=[cs(RI+.03,A2),*arc(RI,A2-.6,A0+1.5,int(6*n)),cs(RI+.02,A0+.7),cs(RI+.06,A0+.1),cs(RL-.055,A0),cs(RL-.018,A0+.3)]
    o=rev('ball',out+inn,'vent_gloss',seg)
    rv=RL-.02;e=math.degrees(math.acos(HB/rv));blades=[]
    for k in(0,1):     # the two boards and the vane ring end .004 apart: no faces in one plane for the boolean
        front=[cs(rv-.004*k,a) for a in np.linspace(-e+.13*k,e-.13*k,(20 if fine else 12)+1)]
        b=poly('n',front,TB,'vent_gloss',.042 if fine else .03,c=(0,0,-TB/2),seg=3 if fine else 1);b.data.transform((Matrix.Rotation(math.pi/2*k,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')));blades.append(tidy(b,40))
    h=math.sqrt(rv**2-RM**2);t=TB/2;f=.05
    vr=rev('n',[(RM-t,HB+.026),(RM-t+.02,HB+.006),(RM+t-.02,HB+.006),(RM+t,HB+.026),(RM+t,h-.075),(RM+t-.012,h-.045),(RM+t-.045,h-.012),(RM,h),(RM-t+.045,h-.012),(RM-t+.012,h-.045),(RM-t,h-.075)],'vent_gloss',max(40,int(seg*.75)))
    hub=solid('n',[(0,2.848),(.17,2.847),(.335,2.840),(.352,2.838),(.383,2.824),(.408,2.795),(.418,2.76),(.418,2.60),(.405,2.575),(.37,2.56),(.36,.62),(.34,.58),(0,.58)],'vent_gloss',40 if fine else 24)
    return cut(o,blades+[vr,hub],'UNION')
def pad_(up):
    """felt pad on the shell, 15 x 8 x 0.9 mm (sold as 1 mm, squeezed a little), on the side that the tilt exposes. Rear edge just in front of the edge of the ring"""
    ed=math.degrees(math.acos((0-ZC)/RP))-1.6;a1=ed+TILT;da=math.degrees(.8/RB);s=1 if up else -1;W=.75/RB;vs=[];fs=[];M,N=12,6
    # outline with round corners, on both faces
    pts=rrect(1.5,.8,.12,5);am=math.radians(a1-da/2)
    vs=[]
    def on(r,u,v):
        th=am+v/RB;d=V((math.sin(u/RB),0,math.cos(u/RB)));  # u across, v towards the rear of the ball
        ax=V((0,s*math.sin(th),math.cos(th)));sd=V((1,0,0));return (ax*math.cos(u/RB)+sd*math.sin(u/RB))*r
    g=[(1.5*(i/M-.5),.8*(j/N-.5)) for i in range(M+1) for j in range(N+1)]
    def sq(u,v):   # pull the corners in to a radius
        c=.12;du,dv=abs(u)-(.75-c),abs(v)-(.4-c)
        if du>0 and dv>0:
            l=math.hypot(du,dv);k=max(du,dv)/l;return math.copysign(.75-c+du*k,u),math.copysign(.4-c+dv*k,v)
        return u,v
    S=len(g)
    for r in(RB+.004,RB+.094):vs+=[on(r,*sq(u,v)) for u,v in g]
    q=lambda i,j,k:k*S+i*(N+1)+j
    for i in range(M):
        for j in range(N):fs+=[(q(i,j,k),q(i+1,j,k),q(i+1,j+1,k),q(i,j+1,k)) for k in(0,1)]
    for i in range(M):fs+=[(q(i,j,0),q(i+1,j,0),q(i+1,j,1),q(i,j,1)) for j in(0,N)]
    for j in range(N):fs+=[(q(i,j,0),q(i,j+1,0),q(i,j+1,1),q(i,j,1)) for i in(0,M)]
    return fin(tidy(obj('pad',vs,fs,'vent_felt')),.018,2,ang=60)
# ---- PLACE
def axes_(d):
    z=V(d).normalized();x=V((0,0,1)).cross(z).normalized();return Matrix((x,z.cross(x),z)).transposed()
def put(o,name,k,org=(0,0,0),pre=None):
    """local mesh to car axes; the object's origin at local point org (the mesh is given relative to org)"""
    _,c,d=PLACE[k];R=axes_(d);M=R.to_4x4()@(pre or Matrix.Identity(4));o.data.transform(M);o.data.update();o.location=V(c)+R@V(org);o.name=name;o.data.name=name;o['sys']='vents';return o
def tiltm(a):return Matrix.Rotation(math.radians(a),4,'X')      # + = down
def build():
    P={}
    for k in PLACE:
        fine=k in('cl','cr');s=104 if fine else 56
        def add(part,o,org=(0,0,0),pre=None):n=f'vent_{k}_{part}';P[n]=put(o,n,k,org,pre)
        add('housing',housing_(80 if fine else 48));add('ring',ring_(120 if fine else 60));add('felt',felt_(10 if fine else 6));add('clips',clips_());add('duct',duct_(48 if fine else 28))
        c=(0,0,ZC);add('ball',ball_(s,fine),c)
        if k=='cl':
            add('pad_top',pad_(True),c);add('pad_bottom',pad_(False),c)
    return P
def anchors_():
    J={};r3=lambda v:[round(float(q),4) for q in v]
    for k,(n,c,d) in PLACE.items():
        R=axes_(d);c=V(c);g=lambda *p:R@V(p);v=f'vent_{k}';D=r3(R@V((0,0,1)));pol=lambda r,z:[r3(g(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z)) for a in LATCH]
        J[f'{v}.dash']=dict(a='dash_shell',b=v+'_ring',type='face',on='',at=r3(c),dir=D,size=7.6,open=False,src='interface.json '+n)
        def j(i,a,b,t,at,size,**x):
            if 'pads' in x:x['pads']=[r3(V(q)-V(at)) for q in x['pads']]      # from the joint
            J[f'{v}.{i}']=dict(a=a,b=b,type=t,on=f'{v}.dash',at=r3(at),dir=x.pop('dir',D),size=size,**x,src=x.pop('src','estimate'))
        for q,a in enumerate(SIDE,1):
            s=1 if a==0 else -1;j(f'dash_clip.{q}','dash_shell',v+'_clips','rest',g(s*4.05,0,-DASH),.7,dir=r3(g(0,0,-1)));j(f'notch.{q}',v+'_housing',v+'_clips','rest',g(s*3.41,0,-1.225),.6,dir=r3(g(s,0,0)))
        j('ring',v+'_housing',v+'_ring','rest',(0,0,0),.8,pads=pol(3.2,-.55))
        j('felt',v+'_housing',v+'_felt','face',g(0,0,ZC),.7,open=False,pads=[r3(V(q)) for q in pol(cs(RS,103)[0],ZC+cs(RS,103)[1])])
        z=ZC+cs(RB,103)[1]
        pd=pol(cs(RB,103)[0],z);b='ball'
        j(b,v+'_housing',f'{v}_{b}','rest',g(0,0,ZC),.7,pads=pd,note='turns in any direction round this point; rubs on the felt')
        j(b+'.felt',v+'_felt',f'{v}_{b}','rest',g(0,0,ZC),.7,pads=pd);j(b+'.ring',v+'_ring',f'{v}_{b}','rest',g(0,0,ZC),.3,pads=pol(cs(RB,83)[0],ZC+cs(RB,83)[1]))
        j('duct',v+'_housing',v+'_duct','bore',g(0,0,-3.3),4.8,dir=r3(g(0,0,-1)))
        if k=='cl':
            am=math.degrees(math.acos((0-ZC)/RP))-1.6-math.degrees(.4/RB)+TILT
            for b,p,s in(('ball','pad_top',1),('ball','pad_bottom',-1)):
                q=cs(RB,am);j(p,f'{v}_{b}',f'{v}_{p}','face',g(0,s*q[0],ZC+q[1]),[1.5,.8],open=False,dir=r3(g(0,s*math.sin(math.radians(am)),math.cos(math.radians(am)))))
    return J
if __name__=='__main__':
    P=build()
    for o in P.values():
        finalize(o)
        if not {m.name for m in o.data.materials}&{'vent_silver','vent_felt'}:   # no texture on these: one uv point, so that no vertex is split
            u=o.data.uv_layers[0].data;u.foreach_set('uv',[0]*2*len(u))
    f=WORK+'/x_vents.blend';bpy.data.libraries.write(f,set(P.values()),fake_user=True);json.dump(anchors_(),open(WORK+'/anchors.json','w'),indent=1)
    T=0
    for n,o in P.items():
        t=sum(len(p.vertices)-2 for p in o.data.polygons);T+=t;bm=bmesh.new();bm.from_mesh(o.data);b=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume();bm.free();print(f'{n:22}{t:7} tris  open edges {b}  volume {vol:.2f}')
    print('SAVED',f,len(P),'objects',T,'triangles')
