"""Helpers for x_cabin_rear_parts.py (same file as /root/pl/a/h.py): outlines and materials as in ref/wiring/model/x_wiring_parts.py, solids from ref/model/csg.py (manifold3d)."""
import sys,math,json,os,bpy,bmesh,numpy as np
from mathutils import Vector as V,Matrix
sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*5,'model')))          # model-src/model
import manifold3d as m
from csg import M,COL,paint,union,cut,basis,place,rod,hull,ball,rev,disc_outline,pipe,thread,make,spline
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS={}
def mat(n,c,rough=.6,metal=0,coat=0,uvs=1):
    q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];f=lambda x:(x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4)
    b.inputs['Base Color'].default_value=(*[f(x) for x in c],1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.15
    q['uvs']=uvs;MATS[n]=q
# same names and values as the finished wiring
mat('w_white',(206,203,190),.42);mat('w_relay',(20,21,22),.32);mat('w_clip',(50,52,56),.5);mat('w_black',(27,28,30),.45);mat('w_seal',(118,134,146),.6);mat('w_sealb',(150,84,52),.6);mat('w_tin',(196,194,186),.3,.95);mat('w_brass',(196,160,96),.35,.9)
mat('w_hole',(16,16,17),.85);mat('w_block',(38,39,42),.5);mat('w_mark',(232,232,226),.6);mat('w_sheet',(168,170,172),.38,.85);mat('w_zinc',(178,166,126),.4,.85);mat('w_rub',(34,34,36),.7);mat('w_ink',(24,24,26),.6)
# new
mat('lamp_lens',(226,230,232),.12,coat=.5);mat('lamp_socket',(92,94,98),.5);mat('wire_col_B',(26,26,28),.38);mat('wire_col_R',(178,30,32),.38);mat('wire_col_Y',(222,186,40),.38);mat('pwr_alu',(176,178,180),.45,.8)
mat('pwr_cast',(150,147,140),.55,.75);mat('pwr_yoke',(92,94,97),.42,.6);mat('pwr_cap',(30,30,33),.5);mat('pwr_grey',(112,113,115),.5);mat('pwr_case',(33,34,37),.5);mat('pwr_lid',(44,45,49),.48);mat('pwr_lead',(124,125,128),.5,.7);mat('pwr_red',(176,24,28),.45);mat('pwr_hose',(40,41,43),.6);mat('pwr_copper',(176,104,70),.4,.9)
def rp(pts,n=3):
    """outline with rounded corners: (x, y, radius)"""
    o=[];k=len(pts)
    for i in range(k):
        p=np.array(pts[i][:2],float);r=pts[i][2] if len(pts[i])>2 else 0
        if not r:o.append(tuple(p));continue
        a=np.array(pts[i-1][:2],float)-p;b=np.array(pts[(i+1)%k][:2],float)-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
        t=math.acos(max(-1,min(1,a@b)));s=min(r/math.tan(t/2),la*.49,lb*.49);q=s*math.tan(t/2);c=p+(a+b)/np.linalg.norm(a+b)*(q/math.sin(t/2));A=p+a*s-c;B=p+b*s-c;w=math.pi-t
        for j in range(n+1):f=j/n;o.append(tuple(c+(A*math.sin((1-f)*w)+B*math.sin(f*w))/math.sin(w)))
    return o
def rr(w,h,r=.1,n=3,c=(0,0)):x,y=c;return rp([(x-w/2,y-h/2,r),(x+w/2,y-h/2,r),(x+w/2,y+h/2,r),(x-w/2,y+h/2,r)],n)
def area(p):return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def off(p,e):
    if area(p)<0:p=p[::-1]
    P=np.array(p,float)
    if abs(e)<1e-9:return P
    a=P-np.roll(P,1,0);b=np.roll(P,-1,0)-P;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
    na=np.c_[a[:,1],-a[:,0]];nb=np.c_[b[:,1],-b[:,0]];n=na+nb;n/=np.maximum((n*na).sum(1),.35)[:,None];return P+n*e
def FR(o,r,u,d):
    """frame: local x, y, z along r, u, d (r x u = d)"""
    return np.c_[np.array(r,float),np.array(u,float),np.array(d,float),np.array(o,float)]
def loft(p,prof,F=None,mt=None):
    """closed solid along local z: outline p, [(offset, z)]"""
    p=[tuple(q) for q in off(p,0)];k=len(p);v=np.vstack([np.c_[off(p,e),np.full(k,z)] for e,z in prof]);f=[]
    for i in range(len(prof)-1):
        for j in range(k):a,b=i*k+j,i*k+(j+1)%k;f+=[(a,b,b+k),(a,b+k,a+k)]
    t=np.array(m.triangulate([np.array(p)]));f+=[tuple(q[::-1]) for q in t]+[tuple(q+(len(prof)-1)*k) for q in t]
    g=M(m.Mesh64(v,np.array(f).astype('uint64')));assert not g.is_empty(),g.status()
    if F is not None:g=g.transform(F)
    return paint(g,mt) if mt else g
def sl(p,z0,z1,F=None,mt=None,b=.04,b0=None):
    """slab z0..z1 with softened edges"""
    z0,z1=sorted((z0,z1));b0=b if b0 is None else b0;q=[]
    q+=[(-b0,z0),(-b0*.3,z0+b0*.3),(0,z0+b0)] if b0 else [(0,z0)]
    q+=[(0,z1-b),(-b*.3,z1-b*.3),(-b,z1)] if b else [(0,z1)];return loft(p,q,F,mt)
def bx(x0,x1,y0,y1,z0,z1,mt=None,b=.03,F=None):return sl([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,F,mt,b)
def turn(prof,o,d,mt=None,n=24):g=rev(prof,o,d,n);return paint(g,mt) if mt else g
YF=lambda x,y,z:FR((x,y,z),(1,0,0),(0,0,1),(0,-1,0))        # local z forward (-y), local y up: outline (x, z) as seen from the front of the car
YR=lambda x,y,z:FR((x,y,z),(-1,0,0),(0,0,1),(0,1,0))        # local z rearward: outline seen from the rear
Zu=lambda x,y,z:FR((x,y,z),(1,0,0),(0,1,0),(0,0,1))
def hexa(af):R=af/2/math.cos(math.pi/6);return [(R*math.cos(i*math.pi/3),R*math.sin(i*math.pi/3)) for i in range(6)]
def dframe(p,d):R=basis(d);return np.c_[R,np.array(p,float)]
def fbolt(p,d,af,r,L,sh=0,h=None,mt='w_zinc',fl=.76):
    """flange bolt seated at p, head along d, shank r and length L the other way; sh: (radius, length) of a plain shoulder"""
    p=np.array(p,float);d=np.array(d,float);h=h or af*.62;q=[turn([(0,-.05),(af*fl,-.0),(af*fl,.07),(af*.55,.18),(0,.18)],p,d,mt,28),sl(hexa(af),.1,h,dframe(p,d),mt,.06,0)]
    a=sh[1] if sh else .15;q.append(rod(p+d*.05,p-d*a,sh[0] if sh else r*.97,20));q[-1]=paint(q[-1],mt)
    q.append(thread(p-d*(a-.02),p-d*L,r,.24,mt,14));g=union(q);R=af/2/math.cos(math.pi/6)
    return g-turn([(0,h-.14),(R*.45,h-.14),(R*.62,h+.2),(0,h+.2)],p,d,mt,18)
def fnut(p,d,af,r,h,mt='w_zinc',flange=.78):
    q=[sl(hexa(af),0 if not flange else .05,h,dframe(p,d),mt,.06,0 if flange else .06)]
    if flange:q.append(turn([(0,0),(af*flange,0),(af*flange,.07),(af*.56,.2),(0,.2)],p,d,mt,28))
    return union(q)-turn([(0,-1),(r,-1),(r,3),(0,3)],p,d,mt,18)
def text(s,h,dep,F,mt):
    c=bpy.data.curves.new('x','FONT');c.body=s;c.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True);c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=2;c.fill_mode='NONE'
    o=bpy.data.objects.new('x',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    adj={}
    for e in me.edges:a,b=e.vertices;adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
    seen=set();L=[]
    for s0 in adj:
        if s0 in seen:continue
        l=[s0];seen.add(s0)
        while True:
            n=[k for k in adj[l[-1]] if k not in seen]
            if not n:break
            l.append(n[0]);seen.add(n[0])
        L.append([tuple(me.vertices[i].co[:2]) for i in l])
    g=m.CrossSection([l if area(l)>0 else l[::-1] for l in L]).extrude(dep)      # letters without holes only
    bb=g.bounding_box();g=g.translate((-(bb[0]+bb[3])/2,-(bb[1]+bb[4])/2,0));return paint(g.transform(F),mt)
PARTS={};SOL={}
def done(n,g,base,ang=32,pieces=1):
    k=g.decompose();big=[q for q in k if q.volume()>1e-3]
    if len(k)!=pieces:print('  pieces',n,len(k),[round(q.volume(),4) for q in k])
    if pieces==1:g=max(k,key=lambda q:q.volume())
    g=g.simplify(.045 if n.startswith(('lamp_tail_s','pwr_battery_vent','pwr_battery_clamp','pwr_battery_mounts','pwr_battery_minus','pwr_ground_battery_bolt','lamp_ground_rear_bolts')) else .024);o=make(n,g,base,bpy.context.scene.collection,MATS,ang);o.data.name=n;PARTS[n]=o;SOL[n]=g
    w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;me.name=n
    print(f'{n:28s}{g.num_tri():6d} tris',np.round(g.bounding_box(),1).tolist());return o
