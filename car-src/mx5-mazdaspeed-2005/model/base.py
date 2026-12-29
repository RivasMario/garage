"""Shared start for every model file: materials, helpers, the line register, hose/pipe/fitting builders.
A system file does:  from base import *; begin('air') ... line objects ... end()
Run:  ./b.sh model/sys_air.py     (needs work/solids.blend from solids.py)"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,bisect,lib,anchors
from lib import *
from flex import flex,TooFar
T=H+'/tex/';FM=H+'/fonts/michroma.ttf';FO=H+'/fonts/orbitron.ttf';FA=H+'/fonts/anton.ttf';WORK=ROOT+'/work'
def materials():
    mat('red',(138,8,18),.5,.0,'crinkle',1.25,uvs=.42);mat('cast',(150,147,140),.55,.75,'cast',.8,uvs=.3);mat('castdk',(126,124,119),.52,.4,'cast',.35,tex=T+'d_cast.png',uvs=.12)
    mat('alu',(186,188,191),.33,.95,'cast',.12,uvs=.2);mat('barpaint',(170,172,175),.36,.8,'cast',.15,uvs=.25);mat('zinc',(150,136,106),.44,.85,'cast',.2,uvs=.6);mat('steel',(190,190,186),.32,.95);mat('clamp',(186,180,164),.45,.75)
    mat('brass',(168,140,100),.42,.85,'cast',.3,uvs=.6);mat('rubber',(46,47,49),.56,0,'rubber',.5,tex=T+'d_rub.png',uvs=.2);mat('rubbersh',(34,35,37),.33,0,'rubber',.12,tex=T+'d_sh.png',uvs=.12);mat('braidhose',(60,62,65),.58,0,'braid',.7,tex=T+'d_br.png',uvs=.3)
    mat('weave',(40,41,43),.45,0,'weave',1.1,uvs=.16);mat('plastic',(38,39,41),.46,0,'rubber',.2,tex=T+'d_pl.png',uvs=.15);mat('dome',(34,35,37),.36,0,'rubber',.06,uvs=.2);mat('dark',(12,12,13),.7);mat('metalblk',(26,26,28),.4,.2)
    mat('body',(134,132,138),.34,.6,'cast',.05,uvs=.1,coat=.5);mat('bodydk',(66,65,70),.45,.4,'cast',.1,uvs=.1,coat=.3)
    mat('tank',(205,203,197),.48,.3,'cast',.13,tex=T+'tank.png',uvs=.09);mat('weld',(200,196,186),.36,.7);mat('fins',(30,30,32),.6,.4,'fins',1,uvs=.25)
    mat('stain',(110,108,100),.65,.0,'cast',.4,tex=T+'stain.png',uvs=.1);mat('belt',(62,66,68),.72,0,'rubber',.4,tex=T+'belt.png');mat('beltrib',(22,22,23),.75)
    mat('pulley',(84,82,78),.55,.2,'cast',.15,tex=T+'d_pul.png',uvs=.12);mat('pulleyrust',(74,64,58),.62,.2,'cast',.5,uvs=.3)
    mat('tape',(22,58,205),.28,0,'tape',.9,uvs=.12,coat=.5);mat('white',(205,212,190),.4,0,'rubber',.2,alpha=.93,uvs=.2);mat('cloud',(204,208,190),.38,0,'rubber',.2,uvs=.2)
    mat('capbody',(20,21,22),.4,0,'rubber',.5,uvs=.3);mat('captop',(255,255,255),.35,0,tex=T+'cap.png');mat('stick',(255,255,255),.4,0,tex=T+'sticker.png');mat('connector',(84,88,84),.6,0,'cast',.5,uvs=.4)
    mat('yellow',(236,184,20),.4);mat('plugbrown',(122,52,40),.5);mat('orange',(214,150,30),.5);mat('grey',(112,113,115),.5);mat('teal',(92,116,106),.7);mat('letter',(178,176,172),.4,.7);mat('loom',(36,36,38),.55);mat('wirered',(190,30,40),.5);mat('wirebrown',(112,66,34),.5);mat('wiregreen',(38,130,62),.5);mat('blue',(30,130,220),.4)
    mat('tapeblk',(24,24,26),.75);mat('mark',(214,176,40),.6);mat('markw',(225,228,226),.7);mat('shield',(178,176,170),.5,.6,'cast',.8,uvs=.25);mat('glass',(120,126,132),.18,1)
    mat('bore',(9,9,10),.85)
    mat('iron',(112,97,86),.72,.3,'cast',.9,uvs=.3);mat('castiron',(118,113,106),.6,.45,'cast',.5,uvs=.3)
materials()
Y=V((0,-1,0));Rf=Matrix(((1,0,0),(0,0,-1),(0,1,0))) # local xy -> world xz facing front
def group(n,f):
    a=set(bpy.data.objects);f();return join(n,[o for o in bpy.data.objects if o not in a])
def rings(b,ribs):  # radius fn with ribs [(center,width,height)]
    return lambda s,L:(b(s,L) if callable(b) else b)+sum(h*max(0,1-((s-c)/w)**2)**.7 for c,w,h in ribs if abs(s-c)<w)
REG={l['id']:l for l in json.load(open(ROOT+'/spec/lines.json'))}
def at_end(i):
    """{0: joint id, 1: joint id}: the joints of spec/anchors.json that hold end a and end b of line i"""
    return _HELD.get(i,{})
_HELD={};_NOFIT={}
for _k,_j in anchors.JOINTS.items():
    if _j.get('line'):_l,_e=_j['line'].split(':');_HELD.setdefault(_l,{}).setdefault('ab'.index(_e),_k)
def fit_ends(i):
    """Puts the ends of line i on their joints: lines.json has only the way between them. A hose leaves its nipple straight and bends gently from there (flex.py)"""
    l=REG[i];J=at_end(i);p=[V(q) for q in l['path']]
    if 0 in J:p=[anchors.at(J[0])]+p
    if 1 in J:p=p+[anchors.at(J[1])]
    if l['material'] in('rubber','braid') and len(p)>2:
        dr=[anchors.axis(J[e]) if e in J and anchors.JOINTS[J[e]]['type']=='nipple' else None for e in(0,1)];an=[d.angle(t) if d else 0 for d,t in zip(dr,(p[1]-p[0],p[-2]-p[-1]))]
        if max(an)>1:_NOFIT[i]=f'it would have to leave its nipple at {math.degrees(max(an)):.0f} degrees'
        elif max(an)>.02:
            try:p=[V(q) for q in flex(p,p[0],p[-1],l['od'],*dr)]
            except TooFar as x:_NOFIT[i]=str(x)
    l['path']=[[round(c,4) for c in q] for q in p]
for _i in REG:fit_ends(_i)
SYS=None
def begin(sys_):
    """open the finished solids; everything you add from here on belongs to your system"""
    global SYS
    SYS=sys_
    bpy.ops.wm.open_mainfile(filepath=WORK+'/solids.blend');lib.col=bpy.context.scene.collection
    MATS.clear();MATS.update({m.name:m for m in bpy.data.materials});materials()      # solids.blend keeps only the materials it uses
def end():
    """check names/tags and save only your own objects to work/sys_<name>.blend"""
    for i,o in FIT.items():fittings(i,o)
    mine=[o for o in bpy.data.objects if o.type=='MESH' and 'sys' not in o];bad=[]
    for o in mine:
        o['sys']=SYS
        if o.get('line') not in REG:bad.append(o.name)
    if bad:raise SystemExit('NO LINE ID (use tag()): '+', '.join(bad))
    ids=sorted({i for o in mine for i in [o['line'],*o.get('lines',o['line']).split(',')]})
    for i in ids:
        if i in _NOFIT:raise SystemExit(f'HOSE DOES NOT REACH ITS JOINTS {i} ({", ".join(at_end(i).values())}): {_NOFIT[i]}. A part is misplaced, or its way in spec/lines.json has to change')
        for e,k in at_end(i).items():
            d=(path(i)[-e]-anchors.at(k)).length
            if d>.002:raise SystemExit(f'LINE ENDS BESIDE ITS JOINT {i}: end {"ab"[e]} is {d:.2f} cm off {k}')
    for o in mine:finalize(o)
    json.dump([REG[i] for i in ids],open(f'{WORK}/sys_{SYS}.json','w'),indent=1)
    f=f'{WORK}/sys_{SYS}.blend';bpy.data.libraries.write(f,set(mine),fake_user=True)
    print('SAVED',f,len(mine),'objects',sum(len(o.data.polygons) for o in mine),'faces')
def tag(o,line,role='line'):
    """role: line (the hose/pipe itself), clamp, fitting (nut, banjo, connector, sleeve that belongs to the line)"""
    o['line']=line;o['role']=role;return o
def U(v):return V(v).normalized()
def path(i):return [V(p) for p in REG[i]['path']]
def wallof(od):return min(.4,max(.1,.17*od))
def setpath(i,pts):
    """for the few lines whose way is worked out from other parts by their script (a branch that ends in its trunk, a pipe between two ring joints)"""
    REG[i]['path']=[[round(float(c),4) for c in p] for p in pts]
class Run:
    """dense middle line of a line (its id, or points), with places by distance from its start (negative: from its end)"""
    def __init__(s,i,step=.05):
        s.p=spline(path(i) if isinstance(i,str) else i,step);s.L=[0]
        for a,b in zip(s.p,s.p[1:]):s.L.append(s.L[-1]+(b-a).length)
        s.len=s.L[-1]
    def s(s,q):return min(s.len,max(0,q if q>=0 else s.len+q))
    def at(s,q):
        q=s.s(q);k=max(0,min(len(s.p)-2,bisect.bisect_right(s.L,q)-1));return s.p[k].lerp(s.p[k+1],(q-s.L[k])/max(1e-9,s.L[k+1]-s.L[k]))
    def dir(s,q):q=s.s(q);return U(s.at(min(q+.15,s.len))-s.at(max(q-.15,0)))
    def near(s,p):
        """distance along the line at its point nearest to p (a point or a joint id)"""
        p=anchors.at(p) if isinstance(p,str) else V(p);b=(9e9,0)
        for a,c,l in zip(s.p,s.p[1:],s.L):
            d=c-a;t=min(1,max(0,(p-a).dot(d)/max(1e-12,d.length_squared)));e=(a+d*t-p).length
            if e<b[0]:b=(e,l+t*d.length)
        return b[1]
    def on(s,p):q=s.near(p);return s.at(q),s.dir(q)
    def cut(s,a,b=None,step=.4):
        a=s.s(a);b=s.len if b is None else s.s(b);n=max(3,int((b-a)/step));return [s.at(a+(b-a)*k/n) for k in range(n+1)]
def spot(i,j):
    """place on line i at joint j (clamps and clips sit there), and the direction of the line"""
    return Run(i).on(j)
def clamp_at(i,j,ref,r=None,m='clamp',w=1.1):
    """spring clamp on line i (or a list of points) at joint j, its two tabs towards ref. r: radius of the hose there, from the register when left out"""
    return sclamp('c',*Run(i).on(j),(r or REG[i]['od']/2)+.02,ref,m,w)
def clamps(i,cs,name=None,m='clamp',w=1.1,more=()):
    """all spring clamps of hose i as one object. cs = {joint, or its number in NAME.clamps.N: ref, or (ref, radius)}; more: clamps made another way"""
    n=name or i+'_clamps';o=[]
    for k,v in cs.items():ref,r=v if isinstance(v[0],(tuple,list)) else(v,None);o.append(clamp_at(i,k if isinstance(k,str) else f'{n[:-7]}.clamps.{k}',ref,r,m,w))
    return tag(join(n,o+list(more)),i,'clamp')
def fittings(i,parts,name=None):
    """nuts, clips, blocks and nipples of line i as one object"""
    return tag(join(name or i+'_fittings',parts),i,'fitting')
FIT={}
def fit(i,*parts):
    """collects fittings of line i from anywhere in a script; end() makes one object per line of them"""
    FIT.setdefault(i,[]).extend(q for q in parts if q)
def collar(p,d,r0,r1,w,m='steel',seg=24):
    """flat ring round a pipe or hose, centred at p, w wide along d"""
    return lathe('r',[(r0,-w/2),(r1,-w/2),(r1,w/2),(r0,w/2),(r0,-w/2)],p,d,m,seg)
def ends_of(i):
    """[(point, direction pointing out of the line)] for end a and end b"""
    p=path(i);return [(p[0],U(p[0]-p[1])),(p[-1],U(p[-1]-p[-2]))]
def hol(n,ps,r,m,wall=None,bore=(2,2),bead=(0,0),seg=24,step=.35,raw=False,uvs=None,flat=None):
    """Hollow hose or pipe with real open ends. r = outer radius or f(s,L). bore = how deep the hole goes at each end (0 = closed flat).
    bead = height of the rolled lip at each end (pipes: .08 to .15). The hole is lined and closed deep inside with dark material."""
    p=[V(q) for q in ps] if raw else spline(ps,step);N=len(p);Lc=[0]
    for i in range(1,N):Lc.append(Lc[-1]+(p[i]-p[i-1]).length)
    L=Lc[-1];r0=r(L/2,L) if callable(r) else r;wall=wall or wallof(2*r0)
    if bead[0] or bead[1]:   # denser rings where the lip is
        extra=[s for e,b in enumerate(bead) if b for s in [(x if e==0 else L-x) for x in (.1,.2,.3,.4,.5,.6,.75)]]
        S=sorted(set([round(x,4) for x in Lc]+[round(x,4) for x in extra if 0<x<L]));q=[];j=0
        for s in S:
            while j<N-2 and Lc[j+1]<s:j+=1
            q.append(p[j].lerp(p[j+1],min(1,max(0,(s-Lc[j])/max(1e-9,Lc[j+1]-Lc[j])))))
        p=q;Lc=S;N=len(p)
    def R(s):
        v=r(s,L) if callable(r) else r
        for e,b in enumerate(bead):
            if b:
                d=s if e==0 else L-s
                if d<.75:v+=b*math.exp(-((d-.38)/.17)**2)
        return v
    Tn=[(p[min(i+1,N-1)]-p[max(i-1,0)]).normalized() for i in range(N)];x,y,_=frame(Tn[0]);k=uvs or MATS[m]['uvs'];ru=max(1,round(2*math.pi*r0*k))
    fr=[];vs=[];uv=[];fs=[];fm=[];sg=seg+1
    for i in range(N):
        t=Tn[i];x=(x-t*x.dot(t)).normalized();y=t.cross(x);fr.append((x.copy(),y.copy()))
    def ring(i,rad,u=None):
        b=len(vs);X,Yy=fr[i]
        for j in range(sg):
            a=2*math.pi*j/seg;vs.append(p[i]+(X*math.cos(a)*(flat or 1)+Yy*math.sin(a))*rad);uv.append(u or (j/seg*ru,Lc[i]*k))
        return b
    def strip_(a,b,flip,mi):
        for j in range(seg):
            f=(a+j,a+j+1,b+j+1,b+j);fs.append(f[::-1] if flip else f);fm.append(mi)
    q=[ring(i,R(Lc[i])) for i in range(N)]
    for i in range(N-1):strip_(q[i],q[i+1],False,0)
    for e in (0,1):
        i0=0 if e==0 else N-1;out=ring(i0,R(Lc[i0]));fl=(e==1)
        if not bore[e]:
            f=tuple(range(out,out+seg));fs.append(f if e else f[::-1]);fm.append(0);continue
        ri=lambda i:max(.03,R(Lc[i])-wall if not callable(r) else min(R(Lc[i])-wall,R(Lc[i0])-wall))
        inn=ring(i0,ri(i0))
        for j in range(seg):
            f=(out+j,out+j+1,inn+j+1,inn+j);fs.append(f if e else f[::-1]);fm.append(0)
        prev=ring(i0,ri(i0));i=i0
        while 0<=(i+1 if e==0 else i-1)<N and (Lc[i] if e==0 else L-Lc[i])<min(bore[e],L*.45):
            i+=1 if e==0 else -1;cur=ring(i,ri(i))
            for j in range(seg):
                f=(prev+j,prev+j+1,cur+j+1,cur+j);fs.append(f if e else f[::-1]);fm.append(1)
            prev=cur
        f=tuple(range(prev,prev+seg));fs.append(f if e else f[::-1]);fm.append(1)
    o=obj(n,vs,fs,m,uv=uv);o.data.materials.append(MATS['bore']);o.data.polygons.foreach_set('material_index',fm);sm(o,50);return o
def line(i,name=None,r=None,m=None,pts=None,**k):
    """build register line i as one hollow hose/pipe, tagged. Defaults come from the register."""
    l=REG[i];mm={'rubber':'rubber','alu':'alu','steel':'steel','braid':'braidhose','weave':'weave','plastic':'plastic','cast':'castdk'}[l['material']]
    k.setdefault('seg',max(10,min(48,int(14+l['od']*5))))
    return tag(hol(name or i,pts or path(i),r or l['od']/2,m or mm,**k),i)
def nut(n,p,d,af,h,m='zinc',hole=True):
    """hex flare nut: starts at p and runs h along d"""
    x,y,z=frame(d);r=af/2/math.cos(math.pi/6);return poly(n,[(r*math.cos(a*math.pi/3),r*math.sin(a*math.pi/3)) for a in range(6)],h,m,min(.08,af*.08),Matrix((x,y,z)).transposed(),p)
def banjo(n,p,d,od,m='zinc'):
    """banjo joint seated at p, bolt head pointing along d (away from the engine)"""
    r=od;return join(n,[lathe(n,[(r*1.05,-.15),(r*1.05,r*.95),(0,r*.95)],p,d,'steel',24),bolt(V(p)+U(d)*r*.95,d,r*1.7,m,r*.7)])
def hole(p,d,r,h=1.2):
    """dark lining of an open tube end: mouth at p facing d, h deep"""
    return lathe('n',[(r,0),(r,-h),(0,-h)],p,d,'bore',24)
def nipple(p,d,r,base,ins,m='zinc',flange=1.35):
    """metal nipple on a solid: sits at p, reaches 'base' back into the solid and 'ins' forward along d into the hose"""
    d=U(d);p=V(p);h=min(1.2,(base+ins)*.6)
    return join('n',[lathe('n',([(r*flange,-base),(r*flange,-.35),(r,-.3)] if base>.35 else [(r,-base)])+[(r,ins*.62),(r*1.1,ins*.74),(r*.92,ins),(r*.62,ins)],p,d,m,24),hole(p+d*ins,d,r*.62,h)])
def port(i,e,base=1,ins=None,m='zinc',r=None,flange=1.35,back=0):
    """nipple that receives end e (0/1) of register line i. back: it starts this far behind the mouth of the hose"""
    p,out=ends_of(i)[e];od=REG[i]['od'];r=r or max(.12,(od/2-wallof(od)-.02)/1.1);return nipple(p+out*back,-out,r,base,ins or min(2.2,max(.8,od*.9)),m,flange)
def finalize(o):
    """split long edges (for baked shading) and give every face a texture projection"""
    L=5 if o.name=='body' else 3;me=o.data
    bm=bmesh.new();bm.from_mesh(me);big=[e for e in bm.edges if e.calc_length()>L]
    if big:
        bmesh.ops.triangulate(bm,faces=list({f for e in big for f in e.link_faces}))
        for _ in range(4):
            big=[e for e in bm.edges if e.calc_length()>L]
            if not big:break
            bmesh.ops.subdivide_edges(bm,edges=big,cuts=1,use_grid_fill=False);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.to_mesh(me)
    bm.free()
    if not me.uv_layers:cubeuv(o);return
    l=me.uv_layers[0];a=np.zeros(len(me.loops)*2);l.data.foreach_get('uv',a);a=a.reshape(-1,2)
    for p in me.polygons:
        s=p.loop_start;e=s+p.loop_total
        if np.ptp(a[s:e],axis=0).max()<1e-7:
            k=me.materials[p.material_index]['uvs'];ax=max(range(3),key=lambda i:abs(p.normal[i]));u,v=((1,2),(0,2),(0,1))[ax]
            for li in range(s,e):q=me.vertices[me.loops[li].vertex_index].co;l.data[li].uv=(q[u]*k,q[v]*k)
SYSTEMS=('air','coolant','vacuum_fuel','oil_ps_ac','brake_clutch','wiring')
def load(systems=SYSTEMS):
    """open the solids and append the finished system files that exist"""
    bpy.ops.wm.open_mainfile(filepath=WORK+'/solids.blend');lib.col=bpy.context.scene.collection
    MATS.clear();MATS.update({m.name:m for m in bpy.data.materials})
    for s in systems:
        f=f'{WORK}/sys_{s}.blend'
        if not os.path.exists(f):print('no file yet for',s);continue
        with bpy.data.libraries.load(f) as (src,dst):dst.objects=list(src.objects)
        for o in dst.objects:
            if o is None:continue
            n=o.name.split('.')[0];new=lib.col.objects.get(n)
            if new and new is not o and new.get('finished'):          # a remodeled part takes the place of the drawn one
                for k in o.keys():
                    if k not in new:new[k]=o[k]
                bpy.data.objects.remove(o);continue
            lib.col.objects.link(o)
            for sl in o.material_slots:
                b=sl.material.name.split('.')[0] if sl.material else None
                if b in MATS:sl.material=MATS[b]
    return [o for o in lib.col.objects if o.type=='MESH']
