"""Bose windbreaker behind the seats, its speakers, amplifier, wiring, brackets and the piece of deck it is bolted to.
Run:  ./b.sh model/x_speakers.py      writes work/x_speakers.blend and spec/anchors.json
Local places are (x, d, v): x to the driver's side, d rearward from the front face of the pods, v up from the lower edge.
Car axes: (x, Y0+d, Z0+v), cm. Builds on the shared materials and helpers of base.py; needs no solids.blend."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from PIL import Image
Y0,Z0=205.0,-13.4                      # place in the car: estimate, see MODEL.md
def L(x,d,v):return V((x,Y0+d,Z0+v))
BACK=V((0,1,0));UP=V((0,0,1));SX=V((1,0,0))
RNG=np.random.default_rng(7)
# ---------------------------------------------------------------- textures of this file
def _nm(h,s,f):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(f)
def _noise(s,n=512):
    f=np.fft.fft2(RNG.normal(size=(n,n)));k=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n)));f*=np.exp(-(k*s)**2*20);a=np.fft.ifft2(f).real;return (a-a.mean())/a.std()
def textures_():
    w=np.minimum(np.abs(_noise(3.2)),.55)*1.5+.35*np.minimum(np.abs(_noise(1.7)),.5);_nm(w,1.25,T+'x_grain.png')     # moulded leather grain: cells with fine creases
    _nm(_noise(1.1,256)+.8*_noise(2.2,256),.75,T+'x_carpet.png')
    for n_,c_ in(('x_leather',(49,49,50)),('x_plastic',(42,42,43))):                                                  # black moulding, faintly mottled
        a=_noise(26)*.5+_noise(8)*.3+_noise(1.2)*1.0;Image.fromarray(np.clip(np.array(c_,float)+a[...,None]*np.array([1,.98,.94]),0,255).astype('uint8')).save(T+n_+'.png')
    # knitted net: 4 x 4 rows of holes a tile, alpha and height
    n=256;yy,xx=np.mgrid[0:n,0:n]/n*4;h=np.full((n,n),9.)
    for r in range(-1,6):
        for c in range(-1,6):
            for q in(0,.5):h=np.minimum(h,np.hypot(xx-(c+.25+q),(yy-(r+.25+q))*1.0))
    a=np.clip((h-.225)*14+.5,0,1);b=np.sin(np.clip((h-.2)/.16,0,1)*np.pi/2)+.12*np.sin(xx*np.pi*8)*np.sin(yy*np.pi*8)
    c=np.stack([30+b*10,30+b*10,32+b*10,a*255],-1);Image.fromarray(np.clip(c,0,255).astype('uint8'),'RGBA').save(T+'x_net.png');_nm(b,3.2,T+'x_net_n.png')
textures_()
mat('leather',(38,39,41),.5,0,'x_grain',.42,tex=T+'x_leather.png',uvs=.3);mat('moulding',(44,45,47),.5,0,'rubber',.25,tex=T+'x_plastic.png',uvs=.2)
mat('carpet',(34,35,38),.95,0,'x_carpet',1.0,uvs=.4)
mat('w_green',(30,92,70),.42);mat('w_purple',(122,92,190),.42);mat('pcb',(24,82,58),.5);mat('gold',(196,160,84),.4,.8)
mat('strapmat',(26,27,28),.5,0,'rubber',.3,uvs=.3)
def _net():
    if 'net' in MATS:return
    m=mat('net',(36,36,38),.8,0,'x_net_n',.8,tex=T+'x_net.png',uvs=1/2.4);nt=m.node_tree;b=nt.nodes['Principled BSDF'];t=next(l.from_node for l in nt.links if l.to_socket==b.inputs['Base Color'])
    r=nt.nodes.new('ShaderNodeMath');r.operation='ROUND';nt.links.new(t.outputs['Alpha'],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Alpha'])
_net()
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
# ---------------------------------------------------------------- outlines and solids
def rp(pts,n=5):
    """polygon with rounded corners: (x, y) sharp or (x, y, r)"""
    o=[];k=len(pts)
    for i in range(k):
        p=np.array(pts[i][:2],float);r=pts[i][2] if len(pts[i])>2 else 0
        if not r:o.append(tuple(p));continue
        a=np.array(pts[i-1][:2],float)-p;b=np.array(pts[(i+1)%k][:2],float)-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
        t=math.acos(max(-1,min(1,a@b)));s=min(r/math.tan(t/2),la*.49,lb*.49);q=s*math.tan(t/2);c=p+(a+b)/np.linalg.norm(a+b)*(q/math.sin(t/2))
        A=p+a*s-c;B=p+b*s-c;w=math.pi-t;m=max(2,round(n*w/(math.pi/2)))
        for j in range(m+1):
            f=j/m;o.append(tuple(c+(A*math.sin((1-f)*w)+B*math.sin(f*w))/math.sin(w)))
    return o
def area(p):return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def dens(p,step):
    """extra points on long sides"""
    o=[]
    for i in range(len(p)):
        a=np.array(p[i],float);b=np.array(p[(i+1)%len(p)],float);k=max(1,int(np.linalg.norm(b-a)/step))
        for j in range(k):o.append(tuple(a+(b-a)*j/k))
    return o
def off(p,e):
    """outline moved outward by e"""
    if abs(e)<1e-9:return [tuple(q) for q in p]
    if area(p)<0:p=p[::-1]
    P=np.array(p,float);a=P-np.roll(P,1,0);b=np.roll(P,-1,0)-P;a/=np.linalg.norm(a,axis=1)[:,None];b/=np.linalg.norm(b,axis=1)[:,None]
    na=np.c_[a[:,1],-a[:,0]];nb=np.c_[b[:,1],-b[:,0]];n=na+nb;n/=np.maximum((n*na).sum(1),.35)[:,None];return [tuple(q) for q in P+n*e]
def inpoly(q,p):
    x,y=q;c=False
    for i in range(len(p)):
        a,b=p[i-1],p[i]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
FR=dict(d=lambda a,b,c:L(a,c,b),x=lambda a,b,c:L(c,a,b),v=lambda a,b,c:L(a,b,c))    # outline planes: d: (x,v) along d   x: (d,v) along x   v: (x,d) along v
def slab(p,prof,m='moulding',ax='d',smooth=30):
    """closed solid: outline p, lofted through [(offset, place along the axis)]"""
    if area(p)<0:p=p[::-1]
    k=len(p);vs=[];fs=[];f=FR[ax]
    for e,c in prof:vs+=[f(a,b,c) for a,b in off(p,e)]
    for i in range(len(prof)-1):fs+=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for j in range(k)]
    fs+=[tuple(range(k))[::-1],tuple(range((len(prof)-1)*k,len(prof)*k))];o=obj('s',vs,fs,m);fixn(o);sm(o,smooth);return o
def fixn(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def rnd(c0,c1,r0=0,r1=0,n=3,sgn=-1):
    """profile from c0 to c1 with rounded ends (r0, r1); sgn=+1 flares outward: for cutters with a soft mouth"""
    o=[];s=1 if c1>c0 else -1
    for j in range(n+1 if r0 else 1):
        a=math.pi/2*j/n if r0 else 0;o.append((sgn*r0*(1-math.sin(a)) if r0 else 0,c0+s*r0*(1-math.cos(a)) if r0 else c0))
    for j in range(n+1 if r1 else 1):
        a=math.pi/2*j/n if r1 else 0;o.append((sgn*r1*(1-math.cos(a)) if r1 else 0,c1-s*r1*(1-math.sin(a)) if r1 else c1))
    return o
def rect(x0,x1,v0,v1,r=0,n=4):
    x0,x1=sorted((x0,x1));v0,v1=sorted((v0,v1));return rp([(x0,v0,r),(x1,v0,r),(x1,v1,r),(x0,v1,r)],n)
def block(x0,x1,d0,d1,v0,v1,m='moulding',r=0,b=.04,b1=None):return slab(rect(x0,x1,v0,v1,r),rnd(min(d0,d1),max(d0,d1),b,b if b1 is None else b1,2),m)
def circ(x,v,r,n=32):return [(x+r*math.cos(2*math.pi*i/n),v+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def nouv(o):
    while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
    return o
def rod(a,b,r,m='moulding',seg=20,bev=0):
    a,b=V(a),V(b);h=(b-a).length;return nouv(closed(lathe('r',[(0,0),(r-bev,0),(r,bev),(r,h-bev),(r-bev,h),(0,h)] if bev else [(0,0),(r,0),(r,h),(0,h)],a,b-a,m,seg)))
def boo(o,cs,op='DIFFERENCE'):
    for c in cs if isinstance(cs,(list,tuple)) else [cs]:
        n0=len(o.data.polygons);b=o.modifiers.new('b','BOOLEAN');b.operation=op;b.solver='MANIFOLD';b.object=c
        if c.data.materials and c.data.materials[0].name in('bore','dark') and op=='DIFFERENCE':b.material_mode='TRANSFER'
        app(o)
        if not len(o.data.polygons) or len(o.data.polygons)==n0 and op=='DIFFERENCE':print('BOOLEAN DID NOTHING',o.name,n0,c.name,[tuple(round(q,1) for q in p) for p in c.bound_box][::6])
        bpy.data.objects.remove(c)
    return o
def add(o,cs):return boo(o,cs,'UNION')
def tidy(o,ang=32,wn=True):
    """drop slivers of the cuts, sharp edges by angle, shading weighted by face size so that flat faces stay flat"""
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();a0=sum(f.calc_area() for f in bm.faces);keep=o.data.copy();bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-3);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=2e-3)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.4),verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'});bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);a1=sum(f.calc_area() for f in bm.faces)
    if abs(a1-a0)>2e-3*a0:print('kept the cut mesh of',o.name,round(a0,2),round(a1,2));o.data=keep          # joining flat faces went wrong somewhere: leave them split
    else:bm.to_mesh(o.data)
    bm.free();sm(o,ang);return o
def path3(ps,step=.4):return spline([V(p) for p in ps],step)
def wire(ps,r,m,seg=7,step=.35,stripe=None,cap=True):
    o=tube('w',[V(p) for p in ps],r,m,seg,step,cap=cap);ENDS.clear()
    if stripe:
        o.data.materials.append(MATS[stripe]);k=len([f for f in o.data.polygons if len(f.vertices)==4])
        for i,f in enumerate(o.data.polygons):
            if len(f.vertices)==4 and i%seg in(1,5):f.material_index=1
    return o
def twist(ps,r,ma,mb,pitch=2.6,seg=6,per=9,lead=.6,ph=0,wob=.0):
    """two wires wound round each other along ps; they start and end side by side"""
    p=path3(ps,.12);S=[0]
    for a,b in zip(p,p[1:]):S.append(S[-1]+(b-a).length)
    N=max(6,int(S[-1]/pitch*per));q=[];j=0
    for i in range(N+1):
        s=S[-1]*i/N
        while j<len(S)-2 and S[j+1]<s:j+=1
        q.append(p[j].lerp(p[j+1],(s-S[j])/max(1e-9,S[j+1]-S[j])))
    x,y,_=frame(q[1]-q[0]);A=[];B=[]
    for i in range(N+1):
        t=(q[min(i+1,N)]-q[max(i-1,0)]).normalized();x=(x-t*x.dot(t)).normalized();y=t.cross(x);a=ph+2*math.pi*i/per;e=(x*math.cos(a)+y*math.sin(a))*r*1.06;A.append(q[i]+e);B.append(q[i]-e)
    o=[tube('w',A,r,ma,seg,raw=True),tube('w',B,r,mb,seg,raw=True)];ENDS.clear();return o,(A[0],B[0],A[-1],B[-1])
def phil(p,d,r,m='zinc',h=None,shank=.8,rs=None):
    """Phillips pan head screw: seated at p, head along d, shank the other way"""
    h=h or r*.7;p=V(p);d=U(d);rs=rs or r*.45
    o=closed(lathe('h',[(0,0),(r,0),(r,h*.35),(r*.9,h*.72),(r*.62,h*.95),(0,h)],p,d,m,22));x,y,z=frame(d);R=Matrix((x,y,z)).transposed()
    for a in((r*1.15,r*.26),(r*.26,r*1.15)):boo(o,closed(box('c',p+d*h*.85,(a[0],a[1],h*1.1),'bore',0,R)))
    sm(o,35);return join('screw',[o,lathe('t',[(rs,0),(rs,-shank),(0,-shank-rs*.8)][::-1],p,d,m,12)])
def hexb(p,d,af,m,shank,rs,washer=0):
    """flange bolt with thread: seated at p"""
    a=[bolt(p,d,af,m,af*.6)];x=V(p);d=U(d);n=max(3,int(shank/.16));pr=[(0,-shank)]
    for i in range(n):pr+=[(rs*.84,-shank+shank*i/n),(rs,-shank+shank*(i+.5)/n)]
    a.append(lathe('t',pr+[(rs*.84,0)],p,d,m,12));return join('b',a)
def refine(o,L_=1.15):
    """finer faces in the open bays, so that the baked shade follows their corners"""
    B=[(L(-10.9,1.3,3.0),L(14.3,4.8,14.5))]+[(L(min(a,b),2.4,2.4),L(max(a,b),4.8,12.8)) for a,b in((46.5,54.1),(-46.5,-54.1))]
    bm=bmesh.new();bm.from_mesh(o.data);hit=lambda p:any(all(a[k]<=p[k]<=b[k] for k in range(3)) for a,b in B)
    for _ in range(4):
        big=[e for e in bm.edges if e.calc_length()>L_ and hit((e.verts[0].co+e.verts[1].co)/2)]
        if not big:break
        bmesh.ops.triangulate(bm,faces=list({f for e in big for f in e.link_faces if len(f.verts)>3}));big=[e for e in bm.edges if e.calc_length()>L_ and hit((e.verts[0].co+e.verts[1].co)/2)]
        bmesh.ops.subdivide_edges(bm,edges=big,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.to_mesh(o.data);bm.free()
def name(n,parts,org,wn=True,ang=32,uv=True):
    """finish: one object, origin at its joint"""
    o=join(n,parts);M=o.matrix_world.copy();o.data.transform(M);o.matrix_world=Matrix.Identity(4)
    if n in('speaker_deck','speaker_lid','speaker_net'):o.name='body'          # finalize splits these wider: large and plain
    finalize(o)
    if n=='speaker_housing':refine(o)
    o.name=n;o.data.name=n
    if wn:
        bpy.context.view_layer.objects.active=o;w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;w.weight=60;app(o)
    c=V(org);o.data.transform(Matrix.Translation(-c));o.location=c;o['x']='speakers';o.data.name=n.replace('_L','');OUT[n]=o;return o
def mirror(n,src):
    """the same mesh on the passenger's side"""
    s=OUT[src];o=bpy.data.objects.new(n,s.data);lib.col.objects.link(o);o.location=(-s.location.x,s.location.y,s.location.z);o.scale=(-1,1,1);o['x']='speakers';OUT[n]=o
    for k in('late',):
        if k in s:o[k]=s[k]
    return o
OUT={}
# ================================================================ sizes
W=54.0;H0=26.0                                   # half width, height in the middle
DR=4.6                                           # rear plate
OX,OV,ODD=0,18.0,2.95                            # lid axis: v, d
SPK=(45.2,19.35)                                 # speaker middle (x, v)
def top_v(x):x=abs(x);return H0-.9*(min(x,36.7)/36.7)**2 if x<=36.7 else 25.1-10*(1-max(0,1-((x-36.7)/17.3)**3.2)**(1/1.9))
def pod_out(inset=0,vb=14.0):
    """right pod, front outline from its lower inner corner round to its lower outer corner"""
    o=[(33.9,vb),(33.9,16.9),(39.0,24.9)]
    return o
_xs=[39.6,41,42.5,44,45.5,47,48.3,49.5,50.6,51.5,52.3,52.9,53.4,53.75,53.95]
ARC=[(x,top_v(x)) for x in _xs]
def frame_outline():
    r=[(W,0,.35),(W,15.2)]+[(x,v) for x,v in ARC[::-1]]+[(38.7,top_v(38.7),.35),(33.0,16.4,1.5)];l=[(-a[0],*a[1:]) for a in r[::-1]];return rp(r+l,6)
def poly_d(q,P):
    """distance of points q to the open line P"""
    q=np.asarray(q,float);b=np.full(len(q),1e9)
    for a,c in zip(P,P[1:]):
        a=np.array(a,float);c=np.array(c,float);e=c-a;t=np.clip((q-a)@e/(e@e),0,1);b=np.minimum(b,np.linalg.norm(q-a-t[:,None]*e,axis=1))
    return b
def smn(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
INNER=[(31.0,12.2),(33.0,15.2),(38.7,25.0)];TOPL=[(37.8,top_v(37.8)),(38.7,top_v(38.7))]+ARC[:8];OUTL=ARC[6:]+[(54,14.0),(54,8)]
def pod_depth(q):
    """rear surface of the pod over (x, v)"""
    q=np.asarray(q,float);rear=4.55+.47*np.maximum(q[:,1]-12.95,-1)
    a=1.15+1.75*poly_d(q,INNER);t=poly_d(q,TOPL);b=1.15+7.6*np.sqrt(np.clip(1-(1-np.clip(t/4.2,0,1))**2,0,1))**1.15;u=poly_d(q,OUTL);c=1.15+7.6*np.sqrt(np.clip(1-(1-np.clip(u/5.5,0,1))**2,0,1))
    return smn(smn(smn(rear,a,1.3),b,1.2),c,1.6)
def pod(inset=0,wall=0,d0=.9,rings_=24,m='leather',vb=12.95):
    """right pod as a closed solid (inset and wall: its hollow)"""
    pt=[(35.2,vb,1.6),(33.0+.9,15.6,.6),(38.75,top_v(38.75),.4)]+ARC+[(54.0,15.0),(54.0,vb,.8)];p=off(dens(rp(pt,5),.7),-.1-inset);c=np.array([45.0,18.6]);k=len(p);P=np.array(p);vs=[];fs=[]
    vs+=[L(x,d0,v) for x,v in P]
    for i in range(rings_):
        t=(i/rings_)**1.15;q=P+(c-P)*t;h=np.maximum(pod_depth(q)-wall,d0+.2)
        if not wall:                                                  # below the top of the rear plate it always stands proud of it
            f=np.clip((17.9-q[:,1])/2.7,0,1);h=-smn(-h,-(1.15+3.5*f*f*(3-2*f)),.9);h=h if i else np.maximum(1.15,1.15+3.5*f*f*(3-2*f))
        vs+=[L(x,h_,v) for (x,v),h_ in zip(q,h)]
    vs.append(L(c[0],pod_depth([c])[0]-wall,c[1]))
    for i in range(rings_):fs+=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for j in range(k)]
    e=len(vs)-1;fs+=[(rings_*k+j,rings_*k+(j+1)%k,e) for j in range(k)]+[tuple(range(k))[::-1]];return sm(fixn(obj('pod',vs,fs,m)),40) or bpy.context.scene.objects[-1]
def flip(o):
    """mirrored copy of a building block"""
    me=o.data.copy();me.transform(Matrix.Diagonal((-1,1,1,1)));q=bpy.data.objects.new(o.name,me);lib.col.objects.link(q);return fixn(q)
def both(f,*a,**k):
    o=f(*a,**k);return [o,flip(o)]
_g=off([(31.3,14.05),(54.0,14.05),(54.0,16.4)]+[(x,v) for x,v in ARC[::-1] if x>41.6 and v>17]+[(38.7,top_v(38.7))],-1.3)
GR=rp([(*_g[0],.7),(*_g[1],.7)]+_g[2:-1]+[(*_g[-1],.7)],5)
NETX=46.9;SLOTS=[(12.95,.95,11.9,1.5),(12.95,1.0,6.6,2.9),(2.9,2.0,13.25,.6),(-9.2,.8,12.0,1.5),(-9.2,1.1,6.7,2.9)]      # x, wide, v, high: 5 slots of the amplifier cover
CLIPS=[-44,-35,-26,-17.5,-9.2,12.6,21,30,39,45.4];CHV=1.85
# ================================================================ housing
def housing():
    F=slab(frame_outline(),rnd(0,1.2,.32,.12,4),'leather')
    B=slab(rect(-W,W,0,14.75,.3),rnd(.9,DR,0,.3,3),'leather')
    o=add(F,[B]+both(pod))
    for q in(0,1):                                               # parting line of the pod's two halves
        g=slab(rect(33,55,15.62,15.71),rnd(1.6,12),'bore');boo(g,pod(.07,.07,.5,12,'bore',13.0));boo(o,flip(g) if q else g)
        if q:bpy.data.objects.remove(g)
    ears=[]
    for s in(1,-1):ears.append(rod(L(s*33.45,ODD,OV),L(s*37.4,ODD,OV),.95,'leather',28,.1))
    add(o,ears)
    # ---- front: seats of the end caps, pocket, grille seats, speaker holes
    C=[]
    for s in(1,-1):
        C+=[slab(rect(s*46.95,s*55,-1,13.85),rnd(-1,.8,0,0)),slab(rect(s*49.2,s*51.6,2.2,2.9,.1),rnd(.7,1.42)),slab(rect(s*49.2,s*51.6,11.0,11.7,.1),rnd(.7,1.42))]
        g=GR if s>0 else [(-a,b) for a,b in GR]
        C+=[slab(off(g,.04),rnd(.5,-.5) and [(0,.5),(0,.1),(.03,.03),(.12,-.03),(.12,-1)]),slab(circ(s*SPK[0],SPK[1],3.75,48),rnd(.4,.82)),slab(circ(s*SPK[0],SPK[1],3.05,40),rnd(.7,2.4))]
        C+=[rod(L(s*(SPK[0]+3.36*math.cos(a)),.5,SPK[1]+3.36*math.sin(a)),L(s*(SPK[0]+3.36*math.cos(a)),1.5,SPK[1]+3.36*math.sin(a)),.1,'bore',10) for a in SCR]
    C+=[slab(rect(-46.4,46.4,4.4,13.1,.8),rnd(2.2,-1) and [(-.25,2.2),(-.07,2.13),(0,1.95),(0,.12),(.12,-.02),(.12,-1)]),slab(rect(-46.4,46.4,.75,8,.5),[(0,1.15),(0,.12),(.1,-.02),(.1,-1)])]
    boo(o,C)
    add(o,slab(rect(-11.6,15.0,1.6,14.6,.9),[(0,2.6),(0,1.32),(-.05,1.2),(-.18,1.14)],'moulding'))                    # back of the amplifier bay stands out into the pocket
    boo(o,[rod(L(s*33,ODD,OV),L(s*34.2,ODD,OV),.33,'bore',16) for s in(1,-1)])
    # ---- hollows of the pods
    boo(o,[pod(.5,.55,1.6,12,'moulding',13.0),flip(pod(.5,.55,1.6,12,'moulding',13.0))])
    # ---- rear: wire channel, ends, amplifier bay
    C=[slab(rect(-52.6,52.6,.6,3.2,.25),[(0,1.5),(0,4.3),(.1,4.55),(.1,6)]),slab(rect(-60,60,-1,1.2),rnd(2.6,6)),slab(rect(-53.2,53.2,-1,.95),rnd(3.1,3.2) and [(0,2.6),(0,2.7)])]
    C=C[:2]
    for s in(1,-1):
        C+=[slab(rect(s*46.7,s*60,2.6,12.6,.3),[(0,2.6),(0,DR-.1),(.12,DR+.02),(.12,6)])]
        C+=[slab(rect(s*52.4,s*60,-1,3.0),rnd(2.6,6))]
        C+=[rod(L(s*48.6,3.55,12.2),L(s*48.6,3.55,14.8),.5,'moulding',18)]
        C+=[slab(rect(s*x,s*(x+a),v,v+b,.08),rnd(1.7,3)) for x,a,v,b in ENDSLOT]
        C+=[rod(L(s*x,1.9,v),L(s*x,3,v),.3,'bore',14) for x,v in BRB]
    C+=[slab(rect(-10.6,14.0,3.45,14.2,.5),[(-.25,4.0),(-.18,4.06),(0,4.4),(.12,DR+.02),(.12,6)])]
    bay=rp([(12.0,3.65,.25),(12.0,13.0,.3),(3.9,13.0,.3),(3.2,12.35,.3),(-8.0,12.35,.4),(-8.0,3.65,.25)],4)
    C+=[slab(bay,[(0,1.5),(0,3.9),(.08,4.05),(.08,5)])]
    C+=[slab(rp([(11.3,2.5),(10.9,4.4,.15),(1.4,4.4,.15),(.9,2.5)],3),rnd(2.75,6)) ,slab(rp([(-3.2,2.5),(-3.6,4.4,.15),(-7.0,4.4,.15),(-7.4,2.5)],3),rnd(2.2,6))]
    C+=[slab(rect(x-a/2,x+a/2,v-b/2,v+b/2,.1),rnd(2.3,5)) for x,a,v,b in SLOTS]
    boo(o,C)
    # ---- inside the bay: pads and screw post of the amplifier, bridge with ribs that carries the 6-way connector
    A=[block(x,x+.9,1.4,1.95,v,v+.9,'moulding',.1,0,.05) for x in(3.0,10.1) for v in(5.9,10.6)]
    A+=[rod(L(*AMPSC[:1],1.4,AMPSC[1]),L(AMPSC[0],2.2,AMPSC[1]),.42,'moulding',20)]
    A+=[slab(rp([(.35,8.3,.12),(-3.3,8.3,.12),(-3.3,12.6),(.35,12.6)],3),rnd(1.4,3.25,0,.15),'moulding')]
    A+=[block(x-.09,x+.09,1.4,3.0,5.55,8.5,'moulding',0,0,.05) for x in(.2,-.95,-2.1,-3.15)]
    A+=[block(-3.24,.29,1.4,2.9,6.5,7.3,'moulding',0,0,.05),block(-1.74,-1.05,2.8,3.05,6.5,7.3,'moulding',0,0,.03)]
    add(o,A)
    boo(o,[rod(L(AMPSC[0],1.6,AMPSC[1]),L(AMPSC[0],3,AMPSC[1]),.13,'bore',12),slab(rect(-1.9,-1.0,6.6,7.2,.05),rnd(2.2,4))])
    tidy(o)
    # ---- small moulded parts, set into the shell
    P=[o]
    for x in CLIPS:
        P+=[block(x-.55,x+.55,1.45,1.80,CHV-.85,CHV+.95,'moulding',.05,.03),block(x-.5,x+.5,1.5,2.36,CHV+.62,CHV+.78,'moulding',0,.03),block(x-.5,x+.5,1.5,2.42,CHV-.72,CHV-.56,'moulding',0,.03),block(x-.5,x+.12,2.25,2.38,CHV-.6,CHV+.42,'moulding',0,.03)]
    for x in(-10.95-.7,14.0+1.0):P+=[closed(lathe('b',[(.42,-.1),(.42,.1),(.34,.18),(0,.2)],L(x,DR,14.1),BACK,'leather',20))]
    for i,(x,v) in enumerate([(-5.6,8.9),(-5.6,7.7),(-5.6,6.5),(-6.9,8.3),(-6.9,7.1)]):                                         # date clocks of the mould
        P+=[lathe('b',[(.42,0),(.42,.03),(.36,.03),(.36,0)],L(x,1.495,v),BACK,'moulding',24),box('b',L(x,1.505,v),(.62,.03,.04),'moulding',0),box('b',L(x,1.505,v),(.04,.03,.62),'moulding',0)]
    for s in(1,-1):
        P+=[block(s*47.35,s*48.95,2.55,2.86,5.75,7.35,'moulding',.08,.03)]                                                       # seat of the speaker plug
        for x,v in BRB:P+=[lathe('b',[(.52,0),(.52,.01),(.3,.01),(.3,-.6)],L(s*x,2.6,v),BACK,'brass',20)]
    n=name('speaker_housing',P,L(0,DR/2,0));n['late']=0;return n
SCR=[math.radians(a) for a in(45,135,225,315)]
BRB=[(50.9,10.0),(50.9,5.0)]                                 # bracket bolts on the housing (x, v)
ENDSLOT=[(47.0,.5,9.9,1.3),(46.85,.45,4.1,1.1),(49.9,1.3,12.05,.45),(52.6,.9,12.05,.45)]
AMPSC=(11.05,4.42)
# ================================================================ parts of the front
def lid():
    p=[(32.84,16.62,1.28)]+[(38.38,top_v(38.38)-.02,.45)]+[(x,top_v(x)-.02) for x in(33,28,22,15,8,0,-8,-15,-22,-28,-33)]+[(-38.38,top_v(38.38)-.02,.45),(-32.84,16.62,1.28)]
    o=slab(rp(p,6),[(-.38,.12),(-.16,.03),(-.02,-.0)][::-1] and [(-.42,0),(-.2,.05),(-.06,.17),(0,.36),(0,.72),(-.1,.92),(-.3,1.0)],'leather')
    q=[];n=40                                                    # hinge bead and the web that ties it to the panel, one section along x
    for i in range(27):a=math.radians(-125+250*i/26);q.append((ODD+math.cos(a)*1.0,OV+math.sin(a)*1.0))
    up=q[-1];dn=q[0];q+=[(1.75,OV+.86),(1.35,OV+1.05),(.95,OV+1.6),(.5,OV+1.6),(.5,OV-1.05),(1.0,OV-1.05),(1.4,OV-.9),(1.8,OV-.84)]
    b=slab(q,rnd(-32.2,32.2,.25,.25,3) and [(-.2,-32.3),(-.06,-32.22),(0,-32.05),(0,32.05),(-.06,32.22),(-.2,32.3)],'leather','x')
    add(o,b);tidy(o)
    inner=slab(rp([(31.4,20.1,.6),(35.6,24.6,.6),(20,25.05),(0,25.2),(-20,25.05),(-35.6,24.6,.6),(-31.4,20.1,.6)],4),[(0,.8),(0,.98),(.06,1.03),(.06,2)],'leather');boo(o,inner)
    P=[o]+[rod(L(s*32.0,ODD,OV),L(s*34.0,ODD,OV),.3,'metalblk',16,.05) for s in(1,-1)]
    n=name('speaker_lid',P,L(0,ODD,OV));n['late']=2;return n
def net():
    P=[]
    for s in(1,-1):
        c=slab(rect(s*46.75,s*53.98,.02,13.78,.4),[(-.02,.78),(0,.7),(0,-.48),(-.04,-.66),(-.13,-.8),(-.24,-.87),(-.38,-.9)],'leather')
        boo(c,slab(rect(s*46,s*47.6,-1,14.5),rnd(-.3,2)));tidy(c);P.append(c)
        for v in(2.55,11.35):P+=[block(s*49.35,s*51.45,.6,1.35,v-.2,v+.2,'moulding',0,.04)]
    # net: over the pocket, round the lower edge and into the channel lip
    prof=[(-.09,13.3)]+[(-.09+.0*k,13.3-13.0*k/22) for k in range(1,22)]+[(-.08,.3),(-.03,.08),(.1,-.06),(.32,-.1),(.9,-.1),(1.6,-.1),(2.35,-.1)];nx=64;vs=[];uv=[];s=0;S=[0]
    for a,b in zip(prof,prof[1:]):S.append(S[-1]+math.dist(a,b))
    for i,(d,v) in enumerate(prof):
        for j in range(nx+1):
            x=-47.3+94.6*j/nx;u=(x/47.3);sag=0
            if .4<v<13.2:sag=(math.sin(math.pi*(v-.3)/13)**.8)*(.34*(1-u**8))*(.75+.25*math.sin(x*.23+v*.12)*math.cos(x*.07))         # it hangs a little into the pocket
            vs.append(L(x,d+sag,v));uv.append((x/2.4,S[i]/2.4))
    k=nx+1;fs=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(prof)-1) for j in range(nx)];sh=obj('net',vs,[f[::-1] for f in fs],'net',uv=uv);P.append(sh)
    P.append(slab(rect(-47.3,47.3,12.35,13.72,.2),[(-.05,-.02),(0,-.06),(0,-.16),(-.05,-.22),(-.14,-.24)],'strapmat'))               # hem with the elastic
    P+=[slab(rect(-47.3,47.3,v,v+.05),rnd(-.262,-.2),'dark') for v in(12.62,13.42)]                                              # its two seams
    P.append(tube('w',[L(-47.2,2.42,-.1),L(47.2,2.42,-.1)],.1,'strapmat',8,3.0));ENDS.clear()                                      # cord in the lower edge
    n=name('speaker_net',P,L(0,0,0),wn=False);n['late']=1;return n
def strap():
    cv=[(14.95,-.13),(14.55,-.15),(14.2,-.2),(13.95,-.33),(13.7,-.42),(13.3,-.44),(12.6,-.44),(11.9,-.42),(11.35,-.44),(11.05,-.52)]         # (v, d) from its root on the frame over the hem
    c=path3([V((0,d,v)) for v,d in cv],.18);N=len(c);k=[];vs=[];fs=[];seg=12
    for i in range(N):
        t=(c[min(i+1,N-1)]-c[max(i-1,0)]).normalized();nn=V((0,t.z,-t.y));nn=nn if nn.y<0 else -nn
        e=(i/(N-1));w=.95*math.sqrt(max(.03,1-max(0,(e-.8)/.2)**2.2))*math.sqrt(max(.2,1-max(0,(.1-e)/.1)**2*.35))
        for j in range(seg):
            a=2*math.pi*j/seg;ca,sa=math.cos(a),math.sin(a);X=w*math.copysign(abs(ca)**.35,ca);T_=.115*math.copysign(abs(sa)**.6,sa);q=c[i]+nn*T_;vs.append(L(X,q.y,q.z))
    for i in range(N-1):fs+=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for j in range(seg)]
    fs+=[tuple(range(seg)),tuple(range((N-1)*seg,N*seg))];o=fixn(obj('st',vs,fs,'strapmat'));sm(o,50)
    b=lathe('b',[(.56,0),(.56,.06),(.5,.13),(.34,.15),(.3,.1),(0,.09)],L(0,-.52,12.35),-BACK,'metalblk',28);st=lathe('b',[(.36,0),(.36,.12),(.2,.14)],L(0,-.34,12.35),BACK,'metalblk',20)
    r=lathe('b',[(.24,0),(.24,.05),(.15,.09),(0,.1)],L(0,-.24,14.62),-BACK,'metalblk',20)
    n=name('speaker_net_strap',[o,b,st,r],L(0,-.13,14.75));n['late']=2;return n
def grille():
    """punched sheet with real holes, folded rim"""
    p=.42;a=p/2/math.cos(math.pi/6);hr=a*.72;inn=off(GR,-.32);vs=[];idx={};fs=[]
    def vid(q,d):
        k=(round(q[0],3),round(q[1],3),d)
        if k not in idx:idx[k]=len(vs);vs.append(L(q[0],d,q[1]))
        return idx[k]
    x0=min(q[0] for q in GR);v0=min(q[1] for q in GR);sx=a*1.5
    for i in range(int(20/sx)+1):
        for j in range(int(12/p)+1):
            c=(x0+i*sx,v0+j*p+(p/2 if i%2 else 0))
            if not all(inpoly((c[0]+a*math.cos(t),c[1]+a*math.sin(t)),off(GR,-.02)) for t in np.arange(6)*math.pi/3):continue
            O=[(c[0]+a*math.cos(t*math.pi/3),c[1]+a*math.sin(t*math.pi/3)) for t in range(6)];I=[(c[0]+hr*math.cos(t*math.pi/3),c[1]+hr*math.sin(t*math.pi/3)) for t in range(6)]
            o_=[vid(q,.13) for q in O];b=len(vs);vs+=[L(q[0],.13,q[1]) for q in I]+[L(q[0],.2,q[1]) for q in I]
            for t in range(6):
                u=(t+1)%6;fs.append((o_[t],o_[u],b+u,b+t));fs.append((b+t,b+u,b+6+u,b+6+t))
    g=obj('g',vs,[f if 1 else f for f in fs],'metalblk',False)
    bm=bmesh.new();bm.from_mesh(g.data)
    for f in bm.faces:
        if abs(f.normal.y)>.5 and f.normal.y>0:f.normal_flip()
    bm.to_mesh(g.data);bm.free()
    P=off(GR,-.03);k=len(P);R=[];prof=[(0,.5),(0,.14),(-.04,.07),(-.12,.045),(-.26,.06),(-.34,.13)];q=[]
    for e,d in prof:q+=[L(x,d,v) for x,v in off(P,e)]
    rf=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(prof)-1) for j in range(k)];rim=obj('rim',q,rf,'metalblk');fixn(rim);sm(rim,50)
    c=(sum(x for x,_ in GR)/len(GR),sum(v for _,v in GR)/len(GR))
    n=name('speaker_grille_L',[g,rim],L(44.6,.1,19.4),wn=False);n['late']=3
    return n
# ================================================================ speaker
def driver():
    cx,cv=SPK;c=L(cx,0,cv);A=lambda d:L(cx,d,cv);P=[]
    fl=closed(lathe('f',[(2.62,.60),(3.66,.60),(3.7,.64),(3.7,.80),(3.0,.80),(2.92,.9),(2.62,.9)],c,BACK,'metalblk',56))
    fl=closed(slab(circ(cx,cv,3.68,56),rnd(.6,.81,.03,0,2),'metalblk'));boo(fl,slab(circ(cx,cv,2.62,48),rnd(0,2)));boo(fl,[rod(L(cx+3.36*math.cos(a),0,cv+3.36*math.sin(a)),L(cx+3.36*math.cos(a),2,cv+3.36*math.sin(a)),.15,'metalblk',12) for a in SCR]);tidy(fl);P.append(fl)
    P.append(lathe('s',[(2.72,.62),(2.66,.56),(2.6,.5),(2.45,.44),(2.28,.43),(2.12,.48),(2.0,.58),(1.94,.68)][::-1],c,BACK,'rubbersh',56,k=1))          # half-round surround
    P.append(lathe('s',[(1.98,.66),(1.7,.86),(1.3,1.15),(.98,1.4)][::-1],c,BACK,'conemat',56))
    P.append(lathe('s',[(1.02,1.38),(.9,1.18),(.68,1.03),(.4,.94),(0,.91)][::-1],c,BACK,'rubbersh',40))
    bk=slab(circ(cx,cv,2.9,48),[(0,.78),(-.12,1.2),(-.62,2.0),(-.95,2.45),(-.98,2.62)],'metalblk')                                               # basket with windows
    boo(bk,slab(circ(cx,cv,2.8,48),[(0,.5),(0,.8),(-.12,1.2),(-.62,2.0),(-.95,2.4),(-.98,2.5)]))
    boo(bk,[slab(rp([(cx+1.0*math.cos(a-.42),cv+1.0*math.sin(a-.42)),(cx+3.4*math.cos(a-.42),cv+3.4*math.sin(a-.42)),(cx+4*math.cos(a),cv+4*math.sin(a)),(cx+3.4*math.cos(a+.42),cv+3.4*math.sin(a+.42)),(cx+1.0*math.cos(a+.42),cv+1.0*math.sin(a+.42))]),rnd(1.05,2.3)) for a in [math.pi/4+i*math.pi/2 for i in range(4)]]);tidy(bk);P.append(bk)
    P.append(lathe('s',[(1.0,1.36),(1.9,1.75),(1.95,2.3)],c,BACK,'spider',40))
    P+=[lathe('m',[(1.55,2.6),(1.75,2.6),(1.78,2.64),(1.78,2.84),(0,2.84)],c,BACK,'zinc',40),lathe('m',[(1.7,2.84),(1.95,2.86),(1.98,2.92),(1.98,3.72),(1.94,3.78),(1.7,3.78)],c,BACK,'magnet',40),lathe('m',[(1.72,3.76),(1.76,3.8),(1.76,3.98),(1.7,4.04),(.5,4.04),(.45,3.9),(0,3.9)],c,BACK,'zinc',40)]
    P+=[phil(L(cx+3.36*math.cos(a),.6,cv+3.36*math.sin(a)),-BACK,.26,'metalblk',.15,.75,.1) for a in SCR]
    # terminals on the basket and the short pigtail to its half of the plug
    tx=cx+1.35;tv=cv-2.0;P+=[box('t',L(tx,2.2,tv+.02),(1.5,.5,.12),'pcb',.02)]
    for i,m in((-1,'w_green'),(1,'wirered')):
        P.append(box('t',L(tx+i*.4,2.32,tv-.24),(.28,.05,.5),'zinc',.01));P.append(lathe('t',[(.09,0),(.11,.12),(.06,.2),(0,.22)],L(tx+i*.4,2.3,tv-.3),BACK,'steel',10))
        P.append(wire([L(tx+i*.4,2.38,tv-.38),L(tx+i*.4+.15,2.55,tv-.9),L(48.0+i*.22,3.2,tv-2.1),L(48.6+i*.13,3.52,14.2),L(48.6+i*.13,3.55,12.7),L(48.4+i*.16,3.6,11.2),L(48.0+i*.26,3.5,9.8),L(48.15+i*.26,3.33,8.7),L(48.15+i*.26,3.28,8.0)],.1,m,7))
    # its half of the 2-way plug: sleeve with latch window, sits on its foot in the end bay
    s=block(47.35,48.95,2.9,3.72,6.0,8.2,'cloud',.06,.06);boo(s,slab(rect(47.47,48.83,5.5,7.5,.03),rnd(3.02,3.6)));boo(s,slab(rect(47.95,48.35,6.35,6.95,.02),rnd(3.5,4)));boo(s,[rod(L(48.15+i*.26,3.28,7.3),L(48.15+i*.26,3.28,9),.125,'bore',10) for i in(-1,1)]);tidy(s);P.append(s)
    P+=[block(47.75,48.55,2.84,2.95,6.2,7.0,'cloud',.03,.02)]+[block(47.3,47.38,3.0,3.6,6.3+k*.3,6.42+k*.3,'cloud',0,.01) for k in range(5)]+[block(48.92,49.0,3.0,3.6,6.3+k*.3,6.42+k*.3,'cloud',0,.01) for k in range(5)]
    n=name('speaker_driver_L',P,L(cx,.8,cv));n['late']=1;return n
mat('tin',(178,177,170),.4,.7,'cast',.1,tex=T+'tank.png',uvs=.17);mat('w_orange',(224,96,44),.42);mat('conemat',(30,30,31),.8,0,'rubber',.4,uvs=.8);mat('spider',(150,112,58),.8);mat('magnet',(44,45,47),.55,.2)
def plug():
    """the wiring's half: slides 1.2 cm into the speaker's half"""
    P=[];b=block(47.53,48.77,3.08,3.54,4.6,7.3,'cloud',.04,.03);b2=block(47.4,48.9,2.98,3.64,4.6,5.75,'cloud',.05,.05);add(b2,b);boo(b2,[slab(rect(48.15+i*.26-.17,48.15+i*.26+.17,4,5.2,.03),rnd(3.12,3.44)) for i in(-1,1)]);tidy(b2);P.append(b2)
    P+=[slab(rp([(3.6,5.2),(3.78,5.3),(3.8,6.3),(3.72,6.55),(3.6,6.6),(3.68,6.2),(3.66,5.4)]),rnd(47.98,48.32,.02,.02,2),'cloud','x')]                                         # latch arm
    P+=[box('t',L(48.15+i*.26,3.28,6.9),(.12,.07,.9),'gold',.01) for i in(-1,1)]
    n=name('speaker_plug_L',P,L(48.15,3.28,6.0));n['late']=1;return n
# ================================================================ amplifier
AX0,AX1=2.45,11.65
def amp():
    P=[]
    # folded steel box: two shells with a seam, holes, pressed ribs, bent tabs
    out=rp([(AX0,5.3,.12),(AX1,5.3,.12),(AX1,11.75,.12),(10.6,11.75,.05),(10.6,12.75,.12),(4.95,12.75,.12),(4.95,12.3,.05),(4.0,12.3,.12),(AX0,11.6,.12)],3)
    s=slab(out,rnd(1.95,4.08,.05,.1,3),'tin');boo(s,slab(off(out,-.09),rnd(2.03,3.98)))
    cyl=[]
    for r in range(8):
        for c in range(7 if r%2==0 else 6):
            x=4.0+c*.9+(.45 if r%2 else 0)+.1;v=5.95+r*.44;cyl.append(rod(L(x,3.7,v),L(x,4.4,v),.165,'alu',12))
    boo(s,join('c',cyl))
    fr=[rod(L(3.0+i*.62,3.35,5.0),L(3.0+i*.62,3.35,5.7),.12,'alu',10) for i in range(14)];boo(s,join('c',fr))                 # row of holes in the front fold
    boo(s,[slab(rect(x-.3,x+.3,v-.13,v+.13),rnd(3.9,4.4)) for x,v in((9.0,12.3),(6.2,12.35))])
    boo(s,rod(L(3.55,3.6,11.75),L(3.55,4.4,11.75),.2,'alu',18));boo(s,[slab(rect(x-.1,x+.18,v-.32,v+.32),rnd(3.55,4.4)) for x,v in((AX1-.05,7.7),(AX0-.05,7.7))])
    boo(s,[slab(rect(x-.35,x+.35,5.1,5.45),rnd(3.3,3.62)) for x in(8.6,5.2)]);tidy(s,30);P.append(s)
    for x in(11.0,3.1):P.append(slab(rp([(x-.23,5.95,.19),(x+.23,5.95,.19),(x+.23,9.1,.19),(x-.23,9.1,.19)],4),[(.1,4.07),(.03,4.12),(-.04,4.155),(-.09,4.165)],'tin'))      # pressed ribs
    P+=[slab(out,[(.012,2.98),(.012,3.02)],'dark')]                                                                                      # seam of the two halves
    for x,v in((9.0,12.3),(6.2,12.35)):P.append(slab(rp([(3.9,v-.1),(4.12,v-.1),(4.14,v+.08),(3.9,v+.1)]),rnd(x-.24,x+.24),'steel','x'))
    for x in(8.6,5.2):P+=[box('t',L(x,3.46,5.27),(.5,.24,.06),'steel',.02),box('t',L(x,3.72,5.26),(1.0,.12,.05),'alu',.02)]
    for x,g in((AX1+.0,1),(AX0-.0,-1)):P+=[box('t',L(x-.06*g,3.78,7.7),(.07,.4,.42),'steel',.02)]
    # board with its edge outside the box, header, parts seen through the holes
    P+=[block(2.7,11.45,2.2,2.36,3.95,12.0,'pcb',.08,.01),block(2.95,10.55,2.34,2.62,4.0,4.95,'cloud',.03,.02)]
    b=P[-2];boo(b,rod(L(AMPSC[0],1.8,AMPSC[1]),L(AMPSC[0],3,AMPSC[1]),.2,'pcb',14));P.append(lathe('p',[(.21,0),(.38,0)],L(AMPSC[0],2.366,AMPSC[1]),BACK,'gold',20))
    P+=[rod(L(3.7+i*.8,2.3,7.9),L(3.7+i*.8,3.5,7.9),.3,'yellow' if i%3==0 else 'orange' if i%3==1 else 'dark',12) for i in range(8)]
    P+=[rod(L(3.9+i*1.5,2.3,6.6),L(3.9+i*1.5,3.45,6.6),.52,'dark' if i%2 else 'w_green',14) for i in range(5)]+[block(3.4,7,2.3,3.2,9,10.8,'dark',.05,.03),block(8,10.8,2.3,3.4,8.8,10.6,'alu',.05,.03)]
    # label: upside down as on the unit
    P.append(slab(rect(4.15,10.35,9.45,11.45,.16),rnd(4.075,4.1),'markw'));R=Matrix((SX,V((0,0,-1)),BACK)).transposed()
    P+=[text('t','BOSE',L(8.85,4.1,10.25),.92,R,'dark',FO,.006,1.0),text('t','AUDIO AMPLIFIER',L(5.95,4.1,10.05),.36,R,'dark',FM,.006,.8)]
    P+=[box('t',L(5.95,4.1,10.55),(2.6,.014,.03),'dark',0),box('t',L(5.95,4.1,10.72),(1.9,.014,.03),'dark',0)]
    n=name('speaker_amp',P,L(AMPSC[0],2.2,AMPSC[1]));n['late']=1;return n
NC=12;CELL=[10.17-i*.622 for i in range(NC)];CV=4.475
def amp_plug():
    b=block(2.98,10.52,2.63,3.42,4.02,4.93,'cloud',.04,.03);boo(b,[slab(rect(x-.25,x+.25,4.12,4.76,.02),rnd(2.95,4)) for x in CELL]);boo(b,[slab(rect(x-.13,x+.13,4.7,5.2,.02),rnd(2.95,3.2)) for x in CELL]);tidy(b)
    P=[b]+[box('t',L(x,2.98,CV),(.26,.2,.36),'gold',.02) for x in CELL]+[box('t',L(x,3.06,4.87),(1.1,.5,.14),'cloud',.03) for x in(4.6,8.9)]
    n=name('speaker_amp_plug',P,L(6.75,2.63,CV));n['late']=2;return n
def amp_screw():
    n=name('speaker_amp_screw',[phil(L(AMPSC[0],2.37,AMPSC[1]),BACK,.36,'metalblk',.24,.6,.125)],L(AMPSC[0],2.37,AMPSC[1]));n['late']=2;return n
def amp_cover():
    out=rect(-10.45,13.85,3.6,14.05,.4)
    o=slab(out,[(-.12,4.34),(-.04,4.36),(0,4.42),(0,DR-.16),(-.05,DR-.05),(-.17,DR)],'leather')
    sk=slab(off(out,-.14),rnd(4.0,4.45),'leather');boo(sk,slab(off(out,-.36),rnd(3,4.5)));boo(sk,slab(rect(-7.6,11.4,2,4.12),rnd(3,4.3)));add(o,sk)
    R=[block(x-a*.36,x+a*.36,4.0,4.45,v-b*.32,v+b*.32,'moulding',0,0) for x,a,v,b in SLOTS]
    add(o,[slab(rect(-7.5,-7.35,4.6,11.8),rnd(4.1,4.5)),slab(rect(11.95-.35,11.75,4.8,12.6),rnd(4.15,4.5))]);tidy(o);P=[o]
    for x,a,v,b in SLOTS:                                                                    # snap tabs: leg with a hook
        if b>a:P+=[slab(rp([(4.42,v-b*.38),(3.0,v-b*.38,.1),(3.0,v+b*.38,.1),(4.42,v+b*.38)],3),rnd(x-.09,x+.09,.02,.02,2),'moulding','x'),slab(rp([(x-.05,3.3),(x+.24,3.62),(x+.24,3.72),(x-.05,3.72)]),rnd(v-b*.3,v+b*.3),'moulding','v')]
        else:P+=[slab(rp([(x-a*.38,4.42),(x-a*.38,3.0,.1),(x+a*.38,3.0,.1),(x+a*.38,4.42)],3),rnd(v-.09,v+.09,.02,.02,2),'moulding','v'),slab(rp([(3.3,v+.05),(3.62,v+.2),(3.72,v+.2),(3.72,v+.05)]),rnd(x-a*.3,x+a*.3),'moulding','x')]
    n=name('speaker_amp_cover',P,L(1.7,4.0,14.0));n['late']=3;return n
def end_cover():
    o=slab(rect(46.82,53.95,2.72,12.48,.25),[(-.12,4.3),(-.04,4.32),(0,4.38),(0,DR-.16),(-.05,DR-.05),(-.17,DR)],'leather')
    add(o,[slab(rect(46.85,47.0,5,12.4),rnd(3.2,4.4)),slab(rect(49.4,53.6,12.3,12.45),rnd(3.0,4.4))]);tidy(o);P=[o]
    for x,a,v,b in ENDSLOT:
        if b>a:P+=[slab(rp([(4.4,v+.12),(2.6,v+.12),(2.6,v+.25),(1.95,v+.25,.1),(1.95,v+b-.25,.1),(2.6,v+b-.25),(2.6,v+b-.12),(4.4,v+b-.12)],3),rnd(x+a/2-.09,x+a/2+.09,.02,.02,2),'moulding','x')]
        else:
            w=.12 if v>5 else .1;q=[(x+w,4.4),(x+w,2.6),(x+.25,2.6),(x+.25,1.95,.1),(x+a-.25,1.95,.1),(x+a-.25,2.6),(x+a-w,2.6),(x+a-w,4.4)];P+=[slab(rp(q,3),rnd(v+b/2-.09,v+b/2+.09,.02,.02,2),'moulding','v')]
    n=name('speaker_end_cover_L',P,L(50.4,2.6,7.6));n['late']=4;return n
# ================================================================ wiring
WR=.105
CX,CXV,CXD=-.1,6.9,3.66                       # 6-way connector: end where the unit's wires go in, its middle (v, d)
def pins6():return [(CXV+(c-1)*.58,CXD+(r-.5)*.5) for r in range(2) for c in range(3)]
def splice(ps,r,seg=12):
    p=path3(ps,.2);n=len(p);return tube('s',p,lambda s,L_:r*(.62+.38*math.sin(math.pi*min(1,max(0,s/L_)))**.45)*(1+.09*math.sin(s*5.1)+.05*math.sin(s*11.3+1)),'tapeblk',seg,raw=True)
def run_pts(x0,x1,d=2.05,amp_=.16):
    """way along the channel through the clips, slack between them"""
    xs=sorted([c for c in CLIPS if min(x0,x1)<c<max(x0,x1)],reverse=x1<x0);o=[];k=[x0]+xs+[x1]
    for i,x in enumerate(xs):
        o.append(L(x,2.02,CHV+.03))
        if i<len(xs)-1:m=(x+xs[i+1])/2;s=(-1)**i;o.append(L(m,2.05+.1*s,CHV-.3-.16*(i%3)/2+.1*s))
    return o
def harness():
    P=[]
    # driver's side pair: plug L <- channel <- taped splice <- amplifier cells 0, 1
    q=[L(8.6,2.1,1.75),L(10.6,2.05,1.85)]+run_pts(11,46)+[L(47.0,2.25,2.05),L(47.75,2.75,2.7),L(48.1,3.15,3.5)]
    t,e=twist(q,WR,'wirered','w_green',3.4,6,9);P+=t
    P+=[wire([e[2],L(48.41,3.28,4.1),L(48.41,3.28,4.95)],WR,'wirered',6),wire([e[3],L(47.89,3.28,4.1),L(47.89,3.28,4.95)],WR,'w_green',6)] if (e[2]-L(48.41,3.28,4.1)).length<(e[3]-L(48.41,3.28,4.1)).length else [wire([e[2],L(47.89,3.28,4.1),L(47.89,3.28,4.95)],WR,'wirered',6),wire([e[3],L(48.41,3.28,4.1),L(48.41,3.28,4.95)],WR,'w_green',6)]
    P.append(splice([L(9.2,2.1,1.76),L(8,2.12,1.68),L(6.6,2.18,1.7),L(5.0,2.25,1.78),L(4.3,2.3,1.85)],.36))
    # passenger's side: purple/black from the splice, further on spliced to red/green
    q=[L(4.6,2.3,1.82),L(3.4,2.5,1.9),L(1.8,2.62,2.0),L(-.4,2.5,2.1),L(-3,2.3,1.95),L(-5.5,2.1,1.72),L(-7.8,2.02,1.8),L(-9.2,2.02,CHV+.03),L(-10.8,2.05,1.85),L(-12,2.1,1.8)]
    t,_=twist(q,WR*1.08,'w_purple','loom',2.0,7,11,ph=.6);P+=t
    P.append(splice([L(-11.4,2.08,1.82),L(-12.4,2.1,1.78),L(-13.6,2.1,1.74),L(-14.8,2.08,1.78)],.3))
    q=[L(-14.4,2.08,1.78),L(-15.8,2.03,1.84)]+run_pts(-16,-46)+[L(-47.0,2.25,2.05),L(-47.75,2.75,2.7),L(-48.1,3.15,3.5)]
    t,e=twist(q,WR,'wirered','w_green',3.4,6,9,ph=1.1);P+=t
    a,b=L(-48.41,3.28,4.1),L(-47.89,3.28,4.1);a,b=(a,b) if (e[2]-a).length+(e[3]-b).length<(e[2]-b).length+(e[3]-a).length else (b,a)
    P+=[wire([e[2],a,a+UP*.85],WR,'wirered',6),wire([e[3],b,b+UP*.85],WR,'w_green',6)]
    # from the amplifier plug: two pairs into the splice, six through the sleeve to the 6-way connector
    def up(x,h=3.75):return [L(x,3.02,CV),L(x,3.3,CV),L(x,h-.12,CV-.03)]
    for i,m,h,mid,e in((0,'w_green',3.72,[(9.6,3.95,3.3),(8.0,3.6,2.35),(6.4,3.0,1.75)],(6.3,2.16,1.72)),(1,'wirered',3.8,[(8.6,4.05,3.4),(6.8,3.95,2.75),(4.5,3.75,2.45),(3.35,3.3,2.0),(3.5,2.72,1.68),(4.5,2.36,1.7)],(6.2,2.12,1.7)),
                       (4,'w_green',3.6,[(6.9,3.6,3.2),(5.9,3.3,2.35),(5.75,2.75,1.9)],(6.7,2.16,1.7)),(5,'wirered',3.65,[(6.0,3.72,3.15),(4.5,3.45,2.6),(3.75,2.95,2.12),(4.05,2.5,1.88)],(6.0,2.2,1.74))):
        P.append(wire(up(CELL[i],h)+[L(*q) for q in mid]+[L(*e)],WR,m,7,.3))
    sm0=L(1.55,3.62,4.1);sdir=U(L(.25,3.72,5.9)-sm0)
    x_,y_,_=frame(sdir);P6=pins6()
    six=[(2,'w_orange',4.0,3.5),(3,'loom',3.95,3.75),(6,'w_orange',3.88,3.25),(7,'wirered',3.8,3.5),(8,'loom',3.86,4.0),(10,'yellow',3.8,3.85)]
    for k,(i,m,h,v) in enumerate(six):
        a=2*math.pi*k/6+.4;e=sm0+(x_*math.cos(a)+y_*math.sin(a))*.19;x=CELL[i]
        P.append(wire(up(x,h-.1)+[L(x-.45,h,v+.55*(CV-v)),L((x+2.3)/2+.3*(i<6),h-.02,v-.05),L(2.45,3.72+.03*k,(v+4)/2)]+[e,e+sdir*.6],WR,m,7,.3))
    P.append(splice([sm0-sdir*.05,sm0+sdir*.5,L(.85,3.74,5.1),L(.62,3.75,5.75),L(.55,3.74,6.3)],.43,16))
    for k,(m,(v,d)) in enumerate(zip([s[1] for s in six],[P6[j] for j in(1,0,4,5,2,3)])):
        a=2*math.pi*k/6+.4;s=L(.58,3.74,6.1)+V((math.cos(a),math.sin(a),0))*.17;P.append(wire([s,L(.5,3.74+(d-3.74)*.6,6.45+(v-6.45)*.35),L(.22,d,v),L(CX-.5,d,v)],WR*.95,m,6,.2))
    n=name('speaker_harness',P,L(3.2,2.3,2.9),wn=False);n['late']=2;return n
def conn6(a,b,v,d,hv,hd,m='cloud',r=.06):
    return slab(rect(v-hv,v+hv,d-hd,d+hd,r),rnd(min(a,b),max(a,b),.05,.05,2),m,'c')
FR['c']=lambda a,b,c:L(c,b,a)                 # outline (v, d) along x
def unit_conn():
    b=conn6(CX,-1.75,CXV,CXD,.92,.50);t=conn6(-1.6,-3.0,CXV,CXD,.78,.38);add(b,t)
    boo(b,[slab(rect(v-.17,v+.17,d-.17,d+.17,.03),rnd(-.55,1),'bore','c') for v,d in pins6()]);boo(b,[slab(rect(v-.12,v+.12,d-.1,d+.1),rnd(-4,-2.2),'bore','c') for v,d in pins6()]);tidy(b)
    P=[b]+[box('t',L(-2.55,d,v),(.9,.05,.14),'gold',.01) for v,d in pins6()]
    P+=[slab(rp([(-.5,4.12),(-.5,4.2),(-1.4,4.24),(-2.35,4.21),(-2.6,4.06),(-2.55,4.02),(-1.8,4.12)]),rnd(CXV-.28,CXV+.28,.03,.03,2),'cloud','v')]                # latch arm
    P+=[block(-1.8,-1.1,3.0,3.2,6.65,7.15,'cloud',.03,.03)]+[slab(rp([(-1.8,2.6),(-1.1,2.6),(-1.2,2.35,.05),(-1.7,2.35,.05)]),rnd(6.7,7.1),'cloud','v'),block(-1.62,-1.28,2.55,3.05,6.7,7.1,'cloud',0,.01)]   # foot in the bridge
    P+=[slab(rect(CXV-.95,CXV+.95,3.14,4.2),rnd(-1.2,-1.08),'cloud','c')]
    n=name('speaker_connector',P,L(-1.45,3.05,CXV));n['late']=2;return n
CARC=['blue','loom','blue','yellow','w_green','w_green'];CARS=['w_orange',None,'yellow',None,'w_orange','loom']
def car_conn():
    b=conn6(-1.85,-4.45,CXV,CXD,1.02,.60);boo(b,slab(rect(CXV-.82,CXV+.82,CXD-.42,CXD+.42,.04),rnd(-3.25,0),'cloud','c'));boo(b,[slab(rect(v-.17,v+.17,d-.17,d+.17,.03),rnd(-6,-3.9),'bore','c') for v,d in pins6()]);boo(b,slab(rect(-2.75,-2.1,CXV-.31,CXV+.31),rnd(3.9,6)));tidy(b)
    P=[b]+[block(-4.45,-3.4,CXD+.5,CXD+.62,CXV+s*.95-.05,CXV+s*.95+.05,'cloud',0,.02) for s in(1,-1)]+[box('t',L(-3.6,CXD+.0,CXV+s*1.03),(1.2,.7,.06),'cloud',.02) for s in(1,-1)]
    n=name('speaker_car_connector',P,L(-1.85,CXD,CXV));n['late']=3;return n
GROM=(-5.6,3.9)                               # where the car's wires come up through the deck (x, d)
def car_harness():
    P=[]
    for k,((v,d),m,s) in enumerate(zip(pins6(),CARC,CARS)):
        a=2*math.pi*k/6+.3;g=lambda r:V((math.cos(a)*r,math.sin(a)*r,0));o=.1*(k%3-1)
        P.append(wire([L(-3.95,d,v),L(-4.6,d,v),L(-5.35+o,d+.03,v-.32),L(-5.75-.12*k%.3,3.45+.09*(k%3),4.9),L(GROM[0],3.05,3.3)+V((o*1.6,.12*(k//3)*2-.1,0)),L(GROM[0],3.1,1.7)+g(.26),L(GROM[0],3.62,.55)+g(.25),L(GROM[0],3.88,-.15)+g(.23),L(*GROM,-.9)+g(.23),L(*GROM,-2.6)+g(.23)],WR,m,8,.3,s))
    P.append(splice([L(GROM[0],3.0,2.55),L(GROM[0],3.08,1.9),L(GROM[0],3.28,1.25),L(GROM[0],3.6,.62)],.44,14))
    P.append(tube('g',[L(*GROM,-3.2),L(*GROM,-2.2)],.42,'loom',12,.5));ENDS.clear()
    n=name('speaker_car_harness',P,L(*GROM,-.6),wn=False);n['late']=1;return n
# ================================================================ brackets, bolts, deck
BZ=2.6;TH=.26;FX=55.7                         # floor of the end bay, sheet thickness, outer face of the flange
BOB=[(4.45,9.7),(6.9,4.7)]                    # flange bolts (d, v)
def bracket():
    # base plate on the housing, folded flange towards the rear. One bent sheet: section along v
    ri=.22;a=slab(rect(49.75,FX-.4,3.35,11.75,.0),rnd(BZ,BZ+TH),'metalblk')
    a=slab(rp([(49.75,3.35,.5),(FX-.1,3.35),(FX-.1,11.75),(49.75,11.75,.5)]),rnd(BZ,BZ+TH,.03,.03,2),'metalblk')
    f=slab(rp([(BZ+.1,1.7,.1),(8.3,1.3,.7),(8.75,5.6,1.0),(5.5,12.2,.9),(BZ+.1,11.75,.05)],5),rnd(FX-TH,FX,.03,.03,2),'metalblk','x');add(f,a)
    q=[(FX-TH-.45,BZ+TH-.05)];n=6
    for i in range(n+1):t=math.pi/2*i/n;q.append((FX-TH-.4+.4*math.sin(t),BZ+TH+.4-.4*math.cos(t)))
    add(f,slab(q+[(FX-TH+.05,BZ+TH+.4),(FX-TH+.05,BZ+TH-.05)],rnd(3.4,11.7),'metalblk','v'))
    ro=.5;c=[(FX+.1,BZ-.1),(FX+.1,BZ+ro)]+[(FX-ro+ro*math.cos(t),BZ+ro-ro*math.sin(t)) for t in np.linspace(0,math.pi/2,7)]+[(FX-ro,BZ-.1)]
    boo(f,slab(c,rnd(0,13),'metalblk','v'))
    boo(f,[rod(L(x,0,v),L(x,5,v),.34,'metalblk',20) for x,v in BRB]+[slab(rp([(d-.36,v-.5,.35),(d+.36,v-.5,.35),(d+.36,v+.5,.35),(d-.36,v+.5,.35)],6),rnd(50,60),'metalblk','x') for d,v in BOB]);tidy(f)
    n=name('speaker_bracket_L',[f],L(BRB[0][0],BZ,7.5));n['late']=2;return n
def bolts_():
    n=name('speaker_bracket_bolts_L',[hexb(L(x,BZ+TH,v),BACK,1.0,'metalblk',.85,.28) for x,v in BRB],L(BRB[0][0],BZ+TH,7.5));n['late']=3
    P=[]
    for d,v in BOB:P+=[closed(lathe('w',[(.34,0),(.85,0),(.87,.03),(.87,.12),(.84,.15),(.34,.15)],L(FX-TH,d,v),-SX,'zinc',28)),hexb(L(FX-TH-.15,d,v),-SX,1.0,'zinc',2.2,.3)]
    n=name('speaker_body_bolts_L',P,L(FX-TH,sum(d for d,_ in BOB)/2,sum(v for _,v in BOB)/2));n['late']=5
def deck():
    z=-.62                                    # shelf, just under the unit
    # shelf and front face as one bent carpet panel, 0.9 thick, rounded edge
    q=[];R=1.8;f=-3.6;q=[(f,-20.5)]+[(f+R-R*math.cos(t),z-R+R*math.sin(t)) for t in np.linspace(0,math.pi/2,9)]+[(26,z),(26,z-.9)]+[(f+R-(R-.9)*math.cos(t),z-R+(R-.9)*math.sin(t)) for t in np.linspace(math.pi/2,0,9)]+[(f+.9,-20.5)]
    o=slab(q,rnd(-66,66,.12,.12,2),'carpet','x')
    boo(o,rod(L(*GROM,-3),L(*GROM,1),.75,'carpet',24));tidy(o,40);P=[o]
    for s in(1,-1):
        # side upright: trimmed tower with a flat steel face towards the bracket
        t=slab(rp([(-1.5,z-.5),(18.5,z-.5),(16.5,6.0,2.5),(12.2,15.6,3.0),(2.2,15.6,2.6),(-.6,5,2.0)],7),[(-.7,s*55.98),(-.25,s*56.12),(0,s*56.5),(0,s*62.6),(-.35,s*63.5),(-1.2,s*64)],'leather','x')
        fp=slab(rp([(2.6,.6,.5),(9.6,.6,.5),(9.6,6.4,.8),(6.2,13,.8),(2.6,13,.5)],5),rnd(s*FX,s*56.4,0,0),'metalblk','x');C=[rod(L(s*50,d,v),L(s*58.6,d,v),.33,'bore',18) for d,v in BOB]
        add(t,fp);boo(t,C);tidy(t);P.append(t)
        for d,v in BOB:P.append(lathe('n',[(.34,0),(.31,.1),(.31,1.6)],L(s*(FX+.05),d,v),SX*s,'zinc',18))
    P.append(lathe('g',[(.46,-1.05),(.46,.14),(.55,.2),(.95,.2),(1.05,.1),(1.05,0),(.74,0),(.74,-1.05)][::-1],L(*GROM,z),UP,'rubbersh',28))
    for x in(-52,-26,0,26,52):P.append(closed(lathe('f',[(0,.2),(.6,.17),(.85,.06),(.88,0),(0,0)][::-1],L(x,22.5,z),UP,'moulding',20)))
    n=name('speaker_deck',P,L(0,0,z));n['late']=0;return n
# ================================================================ joints
def joints():
    J={}
    def j(i,a,b,t,at,dr,size,pads=None,**k):
        p=L(*at);J[i]=dict(a='speaker_'+a,b='speaker_'+b,type=t,on='',at=[round(c,3) for c in p],dir=list(dr),size=size,src='estimate',**k)
        if pads:J[i]['pads']=[[round(c,3) for c in L(*q)-p] for q in pads]
    ring=lambda f,r,n=8:[f(r*math.cos(2*math.pi*(i+.5)/n),r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
    for S,s in(('L',1),('R',-1)):
        bx,bv=BRB[0][0],7.5
        j(f'deck.bracket_{S}','deck',f'bracket_{S}','face',(s*FX,5.4,7),(-s,0,0),[4.8,9.6],[(s*FX,d,v) for d,v in((3.6,3),(3.6,7),(3.6,11),(5.6,2.4),(5.6,7),(5.4,11),(7.4,2.4),(7.6,7.4))],open=False)
        for k,(d,v) in enumerate(BOB):
            j(f'deck.body_bolt_{S}.{k+1}','deck',f'body_bolts_{S}','thread',(s*(FX+.6),d,v),(-s,0,0),.6,ring(lambda a,b:(s*(FX+.6),d+a,v+b),.3))
            j(f'bracket.body_bolt_{S}.{k+1}',f'bracket_{S}',f'body_bolts_{S}','rest',(s*(FX-TH),d,v),(-s,0,0),1.7,ring(lambda a,b:(s*(FX-TH),d+a,v+b),.72))
            x,v2=BRB[k]
            j(f'housing.bracket_bolt_{S}.{k+1}','housing',f'bracket_bolts_{S}','thread',(s*x,2.35,v2),(0,1,0),.56,ring(lambda a,b:(s*x+a,2.35,v2+b),.28))
            j(f'bracket.bracket_bolt_{S}.{k+1}',f'bracket_{S}',f'bracket_bolts_{S}','rest',(s*x,BZ+TH,v2),(0,1,0),1.4,ring(lambda a,b:(s*x+a,BZ+TH,v2+b),.6))
        j(f'housing.bracket_{S}','housing',f'bracket_{S}','face',(s*51.9,BZ,7.5),(0,1,0),[4,8],[(s*x,BZ,v) for x in(50.1,53.6) for v in(4,6,8.8,11.2)],open=False)
        j(f'housing.lid_{S}','housing','lid','bore',(s*33.7,ODD,OV),(-s,0,0),.6,ring(lambda a,b:(s*33.7,ODD+a,OV+b),.31))
        j(f'housing.net_cap_{S}','housing','net','face',(s*50.6,.79,6.9),(0,-1,0),[6.4,13],[(s*x,.79,v) for x in(47.9,50.5,53.4) for v in(.6,5,9,13.2)],open=False)
        g=[(x if s>0 else -x,v) for x,v in off(GR,-.02)];j(f'housing.grille_{S}','housing',f'grille_{S}','face',(s*(min(x for x,_ in GR)+max(x for x,_ in GR))/2,.5,(min(v for _,v in GR)+max(v for _,v in GR))/2),(0,-1,0),[17,8.4],[(x,.5,v) for x,v in g[::4]],open=False)
        cx=s*SPK[0];j(f'housing.driver_{S}','housing',f'driver_{S}','face',(cx,.81,SPK[1]),(0,-1,0),7.2,ring(lambda a,b:(cx+a,.81,SPK[1]+b),3.3,12),open=False)
        for k,a in enumerate(SCR):j(f'housing.driver_screw_{S}.{k+1}','housing',f'driver_{S}','thread',(cx+s*3.36*math.cos(a),1.1,SPK[1]+3.36*math.sin(a)),(0,-1,0),.2,ring(lambda p,q:(cx+s*3.36*math.cos(a)+p,1.1,SPK[1]+3.36*math.sin(a)+q),.1,4))
        px=s*48.15;j(f'housing.driver_plug_{S}','housing',f'driver_{S}','rest',(px,2.85,6.6),(0,1,0),.8,[(px+a,2.85,6.6+b) for a in(-.3,.3) for b in(-.3,.3)])
        j(f'driver.plug_{S}',f'driver_{S}',f'plug_{S}','plug',(px,3.31,6.4),(0,0,-1),1.3,[(px+a,d,v) for a in(-.65,.65) for d in(3.1,3.5) for v in(6.3,7.1)])
        for i in(-1,1):j(f'plug.wire_{S}.{(i+3)//2}',f'plug_{S}','harness','plug',(px+s*i*.26,3.28,4.95),(0,0,-1),.3,ring(lambda a,b:(px+s*i*.26+a,3.28+b,4.95),.13,4))
        j(f'housing.end_cover_{S}','housing',f'end_cover_{S}','rest',(s*50.4,2.6,8),(0,1,0),7,[(s*47.25,2.6,10.09),(s*47.25,2.6,11.01),(s*47.07,2.6,4.29),(s*47.07,2.6,5.01),(s*50.09,2.6,12.27),(s*51.01,2.6,12.27),(s*52.79,2.6,12.27),(s*53.31,2.6,12.27)])
        for k,x in enumerate([c for c in CLIPS if c*s>0 and abs(c)>10 or s<0 and c==-9.2]):j(f'housing.clip_{S}.{k+1}','housing','harness','rest',(x,2.02,CHV),(0,1,0),.8,[(x-.25,1.80,CHV),(x+.05,1.80,CHV),(x-.25,2.24,CHV),(x+.0,2.24,CHV)])
    j('housing.net_hem','housing','net','rest',(0,-.01,13.4),(0,-1,0),92,[(x,-.01,13.5) for x in range(-44,45,8)])
    j('housing.net_edge','housing','net','rest',(0,1.5,0),(0,0,-1),92,[(x,1.5,-.05) for x in range(-44,45,8)])
    j('housing.strap','housing','net_strap','face',(0,-.01,14.7),(0,-1,0),1.4,[(a,-.01,v) for a in(-.5,0,.5) for v in(14.5,14.8)],open=False)
    j('net.strap','net','net_strap','rest',(0,-.27,13.1),(0,-1,0),1.7,[(a,-.27,v) for a in(-.7,.7) for v in(12.6,13.3)]+[(0,-.25,12.35)])
    j('housing.amp','housing','amp','rest',(7,1.95,8.7),(0,1,0),[8,5.6],[(x+a,1.95,v+a) for x in(3.45,10.55) for v in(6.35,11.05) for a in(-.2,.2)])
    j('housing.amp_board','housing','amp','rest',(AMPSC[0],2.2,AMPSC[1]),(0,1,0),.8,ring(lambda a,b:(AMPSC[0]+a,2.2,AMPSC[1]+b),.3))
    j('housing.amp_screw','housing','amp_screw','thread',(AMPSC[0],1.95,AMPSC[1]),(0,1,0),.26,ring(lambda a,b:(AMPSC[0]+a,1.95,AMPSC[1]+b),.13,6))
    j('amp.amp_screw','amp','amp_screw','rest',(AMPSC[0],2.37,AMPSC[1]),(0,1,0),.72,ring(lambda a,b:(AMPSC[0]+a,2.37,AMPSC[1]+b),.3))
    j('amp.plug','amp','amp_plug','plug',(6.75,2.625,CV),(0,1,0),[7.5,.9],[(x,2.625,v) for x in(3.3,5,8.5,10.2) for v in(4.15,4.8)])
    for i in(0,1,2,3,4,5,6,7,8,10):j(f'amp_plug.wire.{i+1}','amp_plug','harness','plug',(CELL[i],3.05,CV),(0,1,0),.3,ring(lambda a,b:(CELL[i]+a,3.05,CV+b),.12,4))
    j('housing.amp_cover','housing','amp_cover','rest',(1.7,4.0,9),(0,1,0),[24,9.5],[(x,4.0,v) for x in(-10.2,13.6) for v in(5,9.5,13)]+[(x,4.0,13.8) for x in(-7,-3,7,11)])
    j('harness.connector','connector','harness','plug',(CX,CXD,CXV),(1,0,0),[1,1.6],[(CX-.2,d,v) for v,d in pins6()])
    j('housing.connector','housing','connector','rest',(-1.45,3.05,CXV),(0,1,0),.8,[(-1.45+a,3.04,CXV+b) for a in(-.25,.25) for b in(-.15,.15)])
    j('connector.car','connector','car_connector','plug',(-2.4,CXD,CXV),(-1,0,0),[.9,1.7],[(-2.4,CXD+a*.42,CXV+b) for a in(-1,1) for b in(-.5,.5)]+[(-2.4,CXD+a,CXV+b*.82) for a in(-.2,.2) for b in(-1,1)])
    for k,(v,d) in enumerate(pins6()):j(f'car_connector.wire.{k+1}','car_connector','car_harness','plug',(-4.1,d,v),(-1,0,0),.3,ring(lambda a,b:(-4.1,d+a,v+b),.12,4))
    j('deck.car_harness','deck','car_harness','bore',(*GROM,-.62),(0,0,1),.88,ring(lambda a,b:(GROM[0]+a,GROM[1]+b,-.7),.44))
    json.dump({k:v for k,v in J.items()},open(ROOT+'/spec/anchors.json','w'),indent=1);print('JOINTS',len(J))
# ================================================================ build
STEP=[deck,housing,lid,net,strap,grille,driver,plug,amp,amp_plug,amp_screw,amp_cover,end_cover,harness,unit_conn,car_conn,car_harness,bracket,bolts_]
LATE=[('deck',0),('housing',1),('car_harness',3),('amp_cover',8),('amp_plug',6),('amp_screw',6),('amp',4),('harness',5),('connector',5),('driver',5),('plug',6),('car_connector',7),('bracket_bolts',7),('bracket',6),
 ('end_cover',8),('lid',8),('grille',8),('net_strap',9),('net',8),('body_bolts',9)]
def build(only=None):
    import time
    global OUT
    for f in STEP:
        if only and f.__name__ not in only:continue
        t=time.time();f();print('built',f.__name__,round(time.time()-t,1),'s')
    for n in('grille','driver','plug','end_cover','bracket','bracket_bolts','body_bolts'):
        if f'speaker_{n}_L' in OUT:mirror(f'speaker_{n}_R',f'speaker_{n}_L')
if __name__=='__main__':
    a=sys.argv[1:];build(a or None)
    for n,o in OUT.items():o['late']=next(v for k,v in LATE if n.startswith('speaker_'+k))            # shadow order for the bake: what comes off first has the highest number
    keep=set(OUT.values())
    for o in list(bpy.data.objects):
        if o not in keep:print('LEFT OVER',o.name);bpy.data.objects.remove(o)
    n=0
    for o in OUT.values():
        o.data.calc_loop_triangles();k=len(o.data.loop_triangles);n+=k if not o.name.endswith('_R') else 0;print(f'{o.name:26s} {k:6d} tris')
    print('TOTAL unique',n);joints()
    for im in {n.image for o in OUT.values() for m in o.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE'}:im.pack()          # the .blend carries its textures
    bpy.data.libraries.write(WORK+'/x_speakers.blend',keep,fake_user=True,compress=True);print('SAVED')
