import bpy,bmesh,math,os,sys,numpy as np
from mathutils import Vector as V,Matrix,noise
H=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(H);sys.path.insert(0,H)
from cams import W,px
bpy.ops.wm.read_factory_settings(use_empty=True)
col=bpy.context.scene.collection
MATS={};ENDS=[]
def P0(u,v,z):return V([float(a) for a in W(u,v,z=z)])
S=1500/2576
def C1(u,v,z):return P0((u/1.5+600)*S,(v/1.5+650)*S,z)
def C3(u,v,z):return P0((u+1500)*S,(v+350)*S,z)
def C4(u,v,z):return P0(u*S,(v+100)*S,z)
def mat(n,c,rough=.6,metal=0,nrm=None,ns=1,tex=None,alpha=1,uvs=1,coat=0):
    if n in MATS:return MATS[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    f=lambda x:(x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4)
    b.inputs['Base Color'].default_value=(*[f(x) for x in c],alpha);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if alpha<1:b.inputs['Alpha'].default_value=alpha;m.surface_render_method='BLENDED'
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.15
    uv=None
    def img(p,cs):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p,check_existing=True);t.image.colorspace_settings.name=cs;return t
    if tex:nt.links.new(img(tex,'sRGB').outputs[0],b.inputs['Base Color'])
    if nrm:
        t=img(f'{H}/tex/{nrm}.png','Non-Color');q=nt.nodes.new('ShaderNodeNormalMap');q.inputs[0].default_value=ns;nt.links.new(t.outputs[0],q.inputs['Color']);nt.links.new(q.outputs[0],b.inputs['Normal'])
    m['uvs']=uvs;MATS[n]=m;return m
def obj(n,vs,fs,m,smooth=True,uv=None):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(v) for v in vs],[],fs);me.update()
    o=bpy.data.objects.new(n,me);col.objects.link(o)
    if m:me.materials.append(MATS[m])
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap')
        for i,lp in enumerate(me.loops):l.data[i].uv=uv[i] if len(uv)==len(me.loops) else uv[lp.vertex_index]
    return o
def frame(d):
    d=V(d).normalized();a=V((0,0,1)) if abs(d.z)<.9 else V((0,1,0));x=a.cross(d).normalized();return x,d.cross(x),d
def spline(ps,step=.35):
    ps=[V(p) for p in ps]
    if len(ps)==2:
        n=max(2,int((ps[1]-ps[0]).length/step));return [ps[0].lerp(ps[1],i/n) for i in range(n+1)]
    q=[2*ps[0]-ps[1]]+ps+[2*ps[-1]-ps[-2]];out=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];n=max(2,int((c-b).length/step))
        ta=[0];
        for u,w in((a,b),(b,c),(c,d)):ta.append(ta[-1]+max((w-u).length,1e-3)**.5)
        t0,t1,t2,t3=ta
        for k in range(n):
            t=t1+(t2-t1)*k/n
            A1=a*((t1-t)/(t1-t0))+b*((t-t0)/(t1-t0));A2=b*((t2-t)/(t2-t1))+c*((t-t1)/(t2-t1));A3=c*((t3-t)/(t3-t2))+d*((t-t2)/(t3-t2))
            B1=A1*((t2-t)/(t2-t0))+A2*((t-t0)/(t2-t0));B2=A2*((t3-t)/(t3-t1))+A3*((t-t1)/(t3-t1));out.append(B1*((t2-t)/(t2-t1))+B2*((t-t1)/(t2-t1)))
    out.append(ps[-1]);return out
def tube(n,ps,r,m,seg=16,step=.35,cap=True,uvs=None,raw=False,wall=0,flat=None):
    p=ps if raw else spline(ps,step);N=len(p);T=[(p[min(i+1,N-1)]-p[max(i-1,0)]).normalized() for i in range(N)]
    x,y,_=frame(T[0]);vs=[];uv=[];L=[0]
    for i in range(1,N):L.append(L[-1]+(p[i]-p[i-1]).length)
    k=uvs or MATS[m]['uvs'];r0=r(0,L[-1]) if callable(r) else r;ru=max(1,round(2*math.pi*r0*k))
    for i in range(N):
        t=T[i];x=(x-t*x.dot(t)).normalized();y=t.cross(x);R=r(L[i],L[-1]) if callable(r) else r
        for j in range(seg+1):
            a=2*math.pi*j/seg;fx=flat or 1;vs.append(p[i]+(x*math.cos(a)*fx+y*math.sin(a))*R);uv.append((j/seg*ru,L[i]*k))
    s=seg+1;fs=[(i*s+j,i*s+j+1,(i+1)*s+j+1,(i+1)*s+j) for i in range(N-1) for j in range(seg)]
    if cap:
        if not wall:
            f=sys._getframe(1)
            for q,d,R in((p[0],-T[0],(vs[0]-p[0]).length),(p[-1],T[-1],(vs[(N-1)*(seg+1)]-p[-1]).length)):ENDS.append((q.copy(),d.copy(),R,m,seg,f.f_lineno if f.f_code.co_name!='hose' else f.f_back.f_lineno))
        for e,i in((0,0),(1,N-1)):
            b=len(vs);R=(vs[i*s]-p[i]).length
            if wall:
                for j in range(s):vs.append(vs[i*s+j].copy());uv.append(uv[i*s+j])
                for j in range(s):vs.append(p[i]+(vs[i*s+j]-p[i])*(1-wall/R));uv.append((0,0))
                for j in range(s):vs.append(p[i]+(vs[i*s+j]-p[i])*(1-wall/R)+T[i]*(1 if e==0 else -1)*R*1.5);uv.append((0,0))
                for g in(0,1):
                    for j in range(seg):
                        q=(b+g*s+j,b+g*s+j+1,b+(g+1)*s+j+1,b+(g+1)*s+j);fs.append(q if e else q[::-1])
                b2=b+2*s;
                f=tuple(range(b2,b2+seg));fs.append(f if e else f[::-1])
            else:
                for j in range(seg):vs.append(vs[i*s+j].copy());uv.append((0,0))
                f=tuple(range(b,b+seg));fs.append(f if e else f[::-1])
    return obj(n,vs,fs,m,uv=uv)
def lathe(n,prof,o,d,m,seg=40,lobes=None,k=1):
    x,y,z=frame(d);o=V(o);vs=[];uv=[];fs=[];pr=[]
    for i,(r,h) in enumerate(prof):   # split sharp corners
        pr.append((r,h))
        if 0<i<len(prof)-1:
            a=V((prof[i][0]-prof[i-1][0],prof[i][1]-prof[i-1][1]));b=V((prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]))
            if a.length>1e-6 and b.length>1e-6 and a.angle(b)>.6:pr.append(None);pr.append((r,h))
    row=[];h0=0;last=None
    for q in pr:
        if q is None:last=None;continue
        r,h=q;b=len(vs)
        for j in range(seg+1):
            a=2*math.pi*j/seg;R=r*(lobes(a,r,h) if lobes else 1);vs.append(o+(x*math.cos(a)+y*math.sin(a))*R+z*h);uv.append((math.cos(a)*r*k,math.sin(a)*r*k) )
        if last is not None:fs+=[(last+j,last+j+1,b+j+1,b+j) for j in range(seg)]
        last=b
    if prof[-1][1]<prof[0][1]-1e-6 and prof[-1][0]>=prof[0][0]:fs=[f[::-1] for f in fs]
    return obj(n,vs,fs,m,uv=uv)
def fin(o,bev=0,seg=2,sub=0,ang=40,weld=False):
    bpy.context.view_layer.objects.active=o
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(ang);b.harden_normals=False
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    app(o);sm(o,ang);return o
def app(o):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
def sm(o,ang=35):
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.set_sharp_from_angle(angle=math.radians(ang))
def rot(d,up=(0,0,1)):
    z=V(d).normalized();x=V(up).cross(z);x=x.normalized() if x.length>1e-4 else V((1,0,0));return Matrix((x,z.cross(x),z)).transposed()
def fixR(R):
    R=(R or Matrix.Identity(3)).copy()
    if R.determinant()<0:R=R@Matrix.Diagonal((-1,1,1))
    return R
def box(n,c,s,m,bev=.15,R=None,seg=2,taper=1):
    a,b,h=[q/2 for q in s];vs=[V((x*a*(taper if z>0 else 1),y*b*(taper if z>0 else 1),z*h)) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    R=fixR(R);vs=[V(c)+R@v for v in vs]
    o=obj(n,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m);return fin(o,bev,seg) if bev else (sm(o),o)[1]
def poly(n,pts,h,m,bev=.1,R=None,c=(0,0,0),seg=2):
    k=len(pts);R=R or Matrix.Identity(3);vs=[V(c)+R@V((p[0],p[1],z)) for z in(0,h) for p in pts]
    ar=sum(pts[i][0]*pts[(i+1)%k][1]-pts[(i+1)%k][0]*pts[i][1] for i in range(k))
    fs=[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    if ar<0:fs=[f[::-1] for f in fs]
    o=obj(n,vs,fs,m);return fin(o,bev,seg) if bev else (sm(o),o)[1]
def rrect(w,h,r,n=5):
    o=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n);o.append((sx*(w/2-r)+r*math.cos(a),sy*(h/2-r)+r*math.sin(a)))
    return o
def join(n,os):
    os=[o for o in os if o];bpy.ops.object.select_all(action='DESELECT')
    for o in os:o.select_set(True)
    bpy.context.view_layer.objects.active=os[0]
    if len(os)>1:bpy.ops.object.join()
    os[0].name=n;return os[0]
def closed(o):
    """weld seams and cap open ends: the remesh in cast() eats any shell that is not closed"""
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    e=[x for x in bm.edges if x.is_boundary]
    if e:bmesh.ops.holes_fill(bm,edges=e,sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def crumbs(o,size=.6):
    """drop specks the remesh leaves behind"""
    bm=bmesh.new();bm.from_mesh(o.data);seen=set();out=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];g=[];seen.add(v)
        while st:
            q=st.pop();g.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen:seen.add(w);st.append(w)
        if max(max(q.co[k] for q in g)-min(q.co[k] for q in g) for k in range(3))<size:out+=g
    if len(out)<len(bm.verts):bmesh.ops.delete(bm,geom=out,context='VERTS')
    bm.to_mesh(o.data);bm.free()
def cast(n,os,m,vox=.3,sm_=6,dec=1,keep=False,cap=True):
    if cap:
        for q in os:closed(q)
    o=join(n,os);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox
    s=o.modifiers.new('s','SMOOTH');s.iterations=sm_;s.factor=.5
    if dec<1:d=o.modifiers.new('d','DECIMATE');d.ratio=dec
    app(o);crumbs(o);o.data.materials.clear();o.data.materials.append(MATS[m])
    if o.data.uv_layers:
        for l in list(o.data.uv_layers):o.data.uv_layers.remove(l)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def cubeuv(o):
    me=o.data;k=me.materials[0]['uvs'] if me.materials else 1;l=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        a=max(range(3),key=lambda i:abs(p.normal[i]));u,v=((1,2),(0,2),(0,1))[a]
        for li in p.loop_indices:
            q=me.vertices[me.loops[li].vertex_index].co;l.data[li].uv=(q[u]*k,q[v]*k)
def bolt(p,d,af=1.2,m='zinc',h=None,flange=1.55,name='bolt'):
    x,y,z=frame(d);h=h or af*.72;flange=min(flange,1.45);R=Matrix((x,y,z)).transposed();r=af/2/math.cos(math.pi/6)
    a=lathe(name,[(0,0),(af*flange/2,0),(af*flange/2,.08),(r*.98,.2),(0,.2)],p,d,m,20)
    b=poly(name,[(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3)) for i in range(6)],h,m,.05,R,V(p)+z*.12)
    c=lathe(name,[(r*.62,h+.12),(r*.56,h+.15),(r*.5,h+.1),(0,h+.1)],p,d,m,18)
    return join(name,[a,b,c])
def strip(n,o,ax,r,a0,a1,w0,w1,m,th=.09,ref=None):
    x,y,z=frame(ax)
    if ref:
        x=(V(ref)-z*V(ref).dot(z)).normalized();y=z.cross(x)
    k=max(2,int(abs(a1-a0)/(2.5 if callable(w0) or callable(w1) else 8)));vs=[];fs=[]
    for i in range(k+1):
        a=math.radians(a0+(a1-a0)*i/k)
        A=a0+(a1-a0)*i/k;W0=w0(A) if callable(w0) else w0;W1=w1(A) if callable(w1) else w1
        for R,w in((r,W0),(r+th,W0),(r+th,W1),(r,W1)):vs.append(V(o)+(x*math.cos(a)+y*math.sin(a))*R+z*w)
    for i in range(k):
        b=4*i;fs+=[(b+j,b+(j+1)%4,b+4+(j+1)%4,b+4+j) for j in range(4)]
    fs+=[(3,2,1,0),(4*k,4*k+1,4*k+2,4*k+3)];ob=obj(n,vs,fs,m,False);bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free();return ob
def sclamp(n,o,ax,r,ref,m='clamp',w=1.1):
    """spring clamp: wide band, keyhole plate, two standing tabs at ref direction"""
    ax=V(ax).normalized();x=(V(ref)-ax*V(ref).dot(ax)).normalized()
    if ax.cross(x).dot(V((.1,-.6,.8)))<0:ax=-ax
    z=ax;y=z.cross(x);h=w/2;a=[]
    a.append(strip(n,o,ax,r,60,74,-h,h,m,ref=ref));a.append(strip(n,o,ax,r,112,300,-h,h,m,ref=ref))
    def hole(A):
        u=(A-74)/38;return w*max(.02,.1*min(1,u*8) if u<.4 else .1+.13*math.sin(min(1,(u-.4)/.6)*math.pi)**.7 if u<.97 else .02)
    a+=[strip(n,o,ax,r,74,112,-h,lambda A:-hole(A),m,ref=ref),strip(n,o,ax,r,74,112,hole,h,m,ref=ref)]
    a+=[strip(n,o,ax,r,300,372,-h,-h*.45,m,ref=ref),strip(n,o,ax,r,300,372,h*.45,h,m,ref=ref),strip(n,o,ax,r,318,330,-h*.5,h*.5,m,ref=ref)]
    a.append(strip(n,o,ax,r+.02,-14,60,-h*.32,h*.32,m,ref=ref))
    def ear(ang,wd,s):
        t=math.radians(ang);rd=x*math.cos(t)+y*math.sin(t);tg=(-x*math.sin(t)+y*math.cos(t));L=.62;R=Matrix((z,tg,rd)).transposed()
        e=[box(n,V(o)+rd*(r+L/2),(wd,.09,L),m,.03,R,1),box(n,V(o)+rd*(r+L)+tg*s*.12,(wd,.3,.09),m,.03,R,1)];return e
    a+=ear(-14,h*.75,-1);a+=ear(12,w*.98,1)
    q=join(n,a);sm(q,35);return q
def worm(n,o,ax,r,ref,m='steel',w=1.2,screw='steel'):
    x,y,z=frame(ax);x=(V(ref)-z*V(ref).dot(z)).normalized();y=z.cross(x);p=V(o)+x*(r+.35)
    a=[strip(n,o,ax,r,0,360,-w/2,w/2,m,.08),box(n,p,(.75,1.5,w*1.05),m,.15,Matrix((x,y,z)).transposed()),bolt(p+y*.75+x*.1,y,.7,screw,.5,1.3)]
    a+= [box(n,V(o)+(x*math.cos(t)+y*math.sin(t))*(r+.09),(.05,.16,w*.6),'dark',0,Matrix((x*math.cos(t)+y*math.sin(t),-x*math.sin(t)+y*math.cos(t),z)).transposed()) for t in np.radians(range(25,100,8))]
    q=join(n,a);sm(q,35);return q
def text(n,s,p,h,R,m,font,dep=.12,sx=1,bev=0,align='CENTER'):
    c=bpy.data.curves.new(n,'FONT');c.body=s;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=h;c.extrude=dep;c.align_x=align;c.align_y='CENTER';c.resolution_u=3;c.bevel_depth=bev
    o=bpy.data.objects.new(n,c);col.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    me.transform(Matrix.Translation(V(p))@R.to_4x4()@Matrix.Diagonal((sx,1,1,1)));me.materials.clear();me.materials.append(MATS[m]);q=bpy.data.objects.new(n,me);col.objects.link(q);sm(q,30);return q
def hull(cs,off):
    """belt path round circles [(x,z,r)] in xz plane, counterclockwise"""
    pts=[]
    for x,z,r in cs:
        for i in range(120):a=2*math.pi*i/120;pts.append((x+(r+off)*math.cos(a),z+(r+off)*math.sin(a)))
    pts=sorted(set((round(a,5),round(b,5)) for a,b in pts));cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(P):
        h=[]
        for p in P:
            while len(h)>1 and cr(h[-2],h[-1],p)<=0:h.pop()
            h.append(p)
        return h[:-1]
    h=half(pts)+half(pts[::-1]);out=[]
    for i in range(len(h)):
        a,b=h[i],h[(i+1)%len(h)];d=math.dist(a,b);k=max(1,int(d/.8))
        out+=[(a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k) for j in range(k)]
    return out
def belt(n,cs,y,m,mr,w=1.42):
    """ribbed belt: smooth back, 4 V ribs inside"""
    o=hull(cs,.42);k=len(o);prof=[(-w/2,0),(w/2,0)];ribs=[(w/2,-.16)]
    for i in range(4):
        c=w/2-(i+.5)*w/4;ribs+=[(c+.1,-.42),(c-.1,-.42),(c-w/8,-.18)]
    ribs[-1]=(-w/2,-.16);pr=prof+ribs;vs=[];uv=[];L=0
    for i in range(k+1):
        a,b=o[(i-1)%k],o[(i+1)%k];p=o[i%k];t=V((b[0]-a[0],b[1]-a[1])).normalized();nx,nz=t.y,-t.x
        for q,(dy,dn) in enumerate(pr):vs.append(V((p[0]+nx*dn,y+dy,p[1]+nz*dn)));uv.append((q/len(pr) if q>1 else q,L/11.36))
        L+=math.dist(p,o[(i+1)%k])
    s=len(pr);back=[];rib=[]
    for i in range(k):
        for q in range(s):
            f=(i*s+q,i*s+(q+1)%s,(i+1)*s+(q+1)%s,(i+1)*s+q);(back if q==0 else rib).append(f)
    A=obj(n,vs,back,m,uv=uv);B=obj(n,vs,rib,mr,False,uv=uv)
    for ob in(A,B):
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(ob.data);bm.free()
    q=join(n,[A,B]);return q
