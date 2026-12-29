"""Shared shapes of the wiring parts, taken over unchanged from ref/wiring/model/x_wiring_parts.py (materials, bevels, seals, clip, bolts, ground ring), so both sets look like one."""
import os,sys,json,math
OUT=os.path.dirname(os.path.abspath(__file__))
# ================================================================ helpers
sys.path.insert(0,'/root/g/model')
from base import *
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
mat('w_white',(206,203,190),.42);mat('w_black',(27,28,30),.45);mat('w_relay',(20,21,22),.32);mat('w_seal',(118,134,146),.6);mat('w_sealb',(150,84,52),.6);mat('w_tin',(196,194,186),.3,.95);mat('w_brass',(196,160,96),.35,.9)
mat('w_hole',(16,16,17),.85);mat('w_block',(38,39,42),.5);mat('w_panel',(62,64,68),.55);mat('w_mark',(232,232,226),.6);mat('w_sheet',(168,170,172),.38,.85);mat('w_lid',(150,152,154),.42,.8);mat('w_zinc',(178,166,126),.4,.85);mat('w_rub',(34,34,36),.7);mat('w_clip',(50,52,56),.5);mat('w_ink',(24,24,26),.6)
for a,c in((7.5,(126,72,36)),(10,(206,28,30)),(15,(36,112,206)),(20,(240,196,24)),(30,(40,160,74)),('c20',(110,176,226)),('c30',(226,132,160))):mat(f'w_f{a}',c,.25,coat=.4)
def rp(pts,n=3):
    o=[];k=len(pts)
    for i in range(k):
        p=np.array(pts[i][:2],float);r=pts[i][2] if len(pts[i])>2 else 0
        if not r:o.append(tuple(p));continue
        a=np.array(pts[i-1][:2],float)-p;b=np.array(pts[(i+1)%k][:2],float)-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
        t=math.acos(max(-1,min(1,a@b)));s=min(r/math.tan(t/2),la*.49,lb*.49);q=s*math.tan(t/2);c=p+(a+b)/np.linalg.norm(a+b)*(q/math.sin(t/2));A=p+a*s-c;B=p+b*s-c;w=math.pi-t
        for j in range(n+1):f=j/n;o.append(tuple(c+(A*math.sin((1-f)*w)+B*math.sin(f*w))/math.sin(w)))
    return o
def area(p):return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def off(p,e):
    if area(p)<0:p=p[::-1]
    if abs(e)<1e-9:return [tuple(q) for q in p]
    P=np.array(p,float);a=P-np.roll(P,1,0);b=np.roll(P,-1,0)-P;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
    na=np.c_[a[:,1],-a[:,0]];nb=np.c_[b[:,1],-b[:,0]];n=na+nb;n/=np.maximum((n*na).sum(1),.35)[:,None];return [tuple(q) for q in P+n*e]
def rr(w,h,r=.1,n=3,c=(0,0)):x,y=c;return rp([(x-w/2,y-h/2,r),(x+w/2,y-h/2,r),(x+w/2,y+h/2,r),(x-w/2,y+h/2,r)],n)
def loft(p,prof,m):
    """closed solid along local z: outline p, [(offset, z)]"""
    if area(p)<0:p=p[::-1]
    k=len(p);vs=[];fs=[]
    for e,z in prof:vs+=[V((a,b,z)) for a,b in off(p,e)]
    for i in range(len(prof)-1):fs+=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for j in range(k)]
    fs+=[tuple(range(k))[::-1],tuple(range((len(prof)-1)*k,len(prof)*k))];return norm(obj('s',vs,fs,m))
def norm(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
    return o
def sl(p,z0,z1,m,b=.04,b0=None):
    """slab z0..z1 with softened edges"""
    z0,z1=sorted((z0,z1));b0=b if b0 is None else b0;q=[]
    q+=[(-b0,z0),(-b0*.3,z0+b0*.3),(0,z0+b0)] if b0 else [(0,z0)]
    q+=[(0,z1-b),(-b*.3,z1-b*.3),(-b,z1)] if b else [(0,z1)];return loft(p,q,m)
def bx(x0,x1,y0,y1,z0,z1,m,b=.03):return sl([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,m,b)
def side(p,x0,x1,m,b=.02):
    """outline in (z,y), extruded along x"""
    o=sl(p,x0,x1,m,b);o.data.transform(Matrix(((0,0,1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1))));return norm(o)
def turn(prof,o,d,m,seg=16):
    """closed lathe; prof starts and ends on the axis"""
    x,y,z=frame(d);o=V(o);vs=[];fs=[];rows=[]
    for r,h in prof:
        if r<1e-6:rows.append([len(vs)]);vs.append(o+z*h)
        else:rows.append(list(range(len(vs),len(vs)+seg)));vs+=[o+(x*math.cos(2*math.pi*j/seg)+y*math.sin(2*math.pi*j/seg))*r+z*h for j in range(seg)]
    for a,b in zip(rows,rows[1:]):
        for j in range(seg):
            k=(j+1)%seg
            if len(a)==1:fs.append((a[0],b[k],b[j]))
            elif len(b)==1:fs.append((a[j],a[k],b[0]))
            else:fs.append((a[j],a[k],b[k],b[j]))
    return norm(obj('t',vs,fs,m))
def grp(os):
    os=[o for o in os if o];return join('g',os) if os else None
def boo(o,c,op='DIFFERENCE'):
    if isinstance(c,(list,tuple)):c=grp(c)
    if not c:return o
    n0=len(o.data.polygons);b=o.modifiers.new('b','BOOLEAN');b.operation=op;b.solver='MANIFOLD';b.object=c;b.material_mode='TRANSFER';app(o)
    if not len(o.data.polygons) or n0==len(o.data.polygons):print('BOOLEAN DID NOTHING',op,n0,'after',PARTS[-1].name if PARTS else '')
    bpy.data.objects.remove(c);return o
def add(o,c):return boo(o,c,'UNION')
def txt(s,p,h,R,m,dep=.04,font=None,sx=1):
    c=bpy.data.curves.new('x','FONT');c.body=s;c.font=bpy.data.fonts.load(font or FA,check_existing=True);c.size=h;c.extrude=dep/2;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=1
    o=bpy.data.objects.new('x',c);lib.col.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    xs=[v.co.x for v in me.vertices];ys=[v.co.y for v in me.vertices];cx,cy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
    me.transform(Matrix.Translation(V(p))@R.to_4x4()@Matrix.Diagonal((sx,1,1,1))@Matrix.Translation((-cx,-cy,0)));me.materials.clear();me.materials.append(MATS[m]);q=bpy.data.objects.new('x',me);lib.col.objects.link(q);closed(q);return norm(q)
I3=Matrix.Identity(3)
PARTS=[]
def done(n,o,M=None,ang=32):
    """to car axes, drop slivers, sharp edges, flat faces shaded flat"""
    if M:o.data.transform(M)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=8e-4);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=8e-4)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.3),verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'});bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bm.to_mesh(o.data);bm.free();sm(o,ang);w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;app(o);o.name=n;o.data.name=n;PARTS.append(o);return o
def FR(o,r,u,d):return Matrix.Translation(V(o))@Matrix((V(r),V(u),V(d))).transposed().to_4x4()
def seals(cs,R=.2,m='w_seal',seg=12):
    """rubber plugs and the holes for the wires at the wire face. cs: [(key, u, v, hole diameter; 0 = closed)]"""
    return ([turn([(0,-.5),(R,-.5),(R,.02),(R-.025,.05),(R-.07,.05),(R-.09,.02),(0,.02)] if w else [(0,-.45),(R,-.45),(R,.02),(R-.03,.05),(0,.05)],(u,v,0),(0,0,1),m,seg if w else 10) for k,u,v,w in cs],
            [turn([(0,-.42),(w/2+.008 if w else .065,-.42),(w/2+.008 if w else .065,.2),(0,.2)],(u,v,0),(0,0,1),'w_hole',12 if w else 6) for k,u,v,w in cs])
def tree(p,d,m='w_clip'):
    """moulded push-in clip: seat plate at p, barbed stud along d"""
    pr=[(0,-.3),(.24,-.3),(.24,-.1),(.5,-.1),(.52,0),(.2,.02)]
    for i in range(3):h=.18+.27*i;pr+=[(.2,h),(.37-.03*i,h+.03),(.22,h+.22)]
    return turn(pr+[(.12,1.1),(0,1.1)],p,d,m,16)
def circle(x,y,r,n):return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def screw(p,d,af=1.0,shank=1.2,r=.29,m='w_zinc',cross=False):
    """flange bolt seated at p, head along d, thread the other way"""
    x,y,z=frame(d);h=turn([(0,-shank),(r*.7,-shank),(r,-shank+.12),(r,-.05),(r,0),(af*.72,0),(af*.74,.07),(af*.55,.16),(0,.16)],p,d,m,18)
    R=af/2/math.cos(math.pi/6);q=sl([(R*math.cos(i*math.pi/3),R*math.sin(i*math.pi/3)) for i in range(6)],.1,.62,m,.06,0);q.data.transform(FR(p,x,y,z));h=add(h,[norm(q)])
    return boo(h,[turn([(0,.5),(R*.45,.5),(R*.62,.8),(0,.8)],p,d,m,14)])
def fnut(p,d,af=1.0,h=.72,m='w_zinc'):
    x,y,z=frame(d);R=af/2/math.cos(math.pi/6);b=turn([(0,0),(af*.78,0),(af*.8,.07),(af*.56,.2),(0,.2)],p,d,m,20)
    q=sl([(R*math.cos(i*math.pi/3),R*math.sin(i*math.pi/3)) for i in range(6)],.12,h,m,.06,0);q.data.transform(FR(p,x,y,z));b=add(b,[norm(q)]);return boo(b,[turn([(0,-1),(.31,-1),(.31,2),(0,2)],p,d,m,14)])
def ground(two):
    m='w_tin';t=.1;w=.3 if two else .2;b=sl(circle(0,0,.66,28),0,t,m,.02)
    b=add(b,[sl(rp([(-.42,-.3),(.42,-.3),(.42,.62,.2),(w,.95),(-w,.95),(-.42,.62,.2)],2),0,t,m,.02,0)])
    L=[(0,.8),(t,.8),(t+.02,.92),(.2,1.12),(.2,1.3),(.06,1.3),(.02,1.1),(0,.98)];b=add(b,[side(L,-w,w,m,.0)])
    zc=.27;yb=1.05;sg=16;ry=.135 if two else 0
    p=[(-(w+.02),0,.1)]
    c=[(math.cos(a)*.215+(ry if math.cos(a)>1e-6 else -ry if math.cos(a)<-1e-6 else 0),math.sin(a)*.215) for a in[2*math.pi*(i+.5)/20 for i in range(20)]]
    o=sl(c,-yb-.9,-yb,m,.02);T=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,zc),(0,0,0,1)));o.data.transform(T);b=add(b,[norm(o)])
    b=boo(b,[turn([(0,1.15),(.137,1.15),(.137,2.5),(0,2.5)],(x,0,zc),(0,1,0),'w_hole',14) for x in((-.135,.135) if two else (0,))])
    # crimp: two pressed grooves
    return boo(b,[bx(-.6,.6,q,q+.09,zc+.185,zc+.5,m,0) for q in(1.3,1.55)])
def tube(p,rad,m,seg=10):
    vs=[];fs=[];n=len(p);x=None
    for i in range(n):
        t=U(V(p[min(i+1,n-1)])-V(p[max(i-1,0)]));x=V((1,0,0)) if x is None else x;x=U(x-t*x.dot(t));y=t.cross(x);vs+=[V(p[i])+(x*math.cos(a)+y*math.sin(a))*rad for a in[2*math.pi*j/seg for j in range(seg)]]
    for i in range(n-1):
        for j in range(seg):fs.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    return norm(obj('t',vs,fs+[tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))],m))
