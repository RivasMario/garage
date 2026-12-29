"""Everything the wires plug into: harness connectors, fuse block, fuses, relay, door speaker amplifier, ground points. Stage 1 audio, stage 2 windows, central locking, mirrors.
Run:  /root/v/bin/python /root/w/a/x_wiring_parts.py [json]     writes x_wiring_parts.blend, cavities.json, anchors_parts.json ('json': only the two json files)
Cavities follow the manual's drawings (X-2, X-3, J-2a, J-2b), read as seen from the wire side. cm, car axes, final places."""
import os,sys,json,math
OUT=os.path.dirname(os.path.abspath(__file__))
# ================================================================ design numbers
# grid: rows of (color or '*' = no wire here / '' = no cavity), as drawn on the wire side
X05=dict(px=.5,vy=[.925,.375,-.375,-.925],rows=[
 ['B/O','R','L/O','B','*','R@lamp_fog_switch_?','*','B/R','*'],['','G','Y/G','*','L/R','*','*','*','*'],
 ['','G/O','*','*','L/Y','*','P/L','R/Y','*'],['G/B','*','Y','*','BR','BR/Y','G/B@wire_?_mirror_left','L/B','*']])
X07=dict(px=.5,vy=[.925,.375,-.375,-.925],rows=[
 ['*','G/B','G/O','Y','L/Y','B/R','*','*','*'],['','*','*','*','*','L/O','B','*','*'],
 ['','*','*','*','*','*','*','*','*'],['G/W','G/B@lamp_turn_rear_?','*','R/B','L/R','*','G','*','*']])
X06=dict(px=.43,vy=[.275,-.275],rows=[['B/O','*','*','*','','','*','*','*','*'],['Y/R','Y/B']+['*']*5+['O','BR/B','LG/R']])
X10=dict(px=.5,vy=[1.45,.97,.49,-.49,-.97,-1.45],rows=[['','G','Y/G',''],['*','BR','BR/Y','G/B'],['*','*','','*'],['*','','','W/R@wire_f_window_left'],['LG','V','*','*'],['R/Y','R/L','','G/R']])
X11=dict(px=X10['px'],vy=X10['vy'],rows=[['','Y/B','Y/R',''],['*','BR','BR/B','LG/R'],['*','*','','*'],['B@wire_f_key_ground_right','','','R/G@wire_f_window_right'],['L/Y@wire_f_lock_right','V','*','*'],['R/Y','*','','R/B@wire_f_window_right']])      # X-3 page, X-11: same housing as X-10, other places taken
AMPG=dict(px=.52,vy=[.3,-.3],rows=[['B','R','B/O@wire_i_door_right','','','Y/R','L/O'],['G@wire_i_door_signal','W','B/O@wire_i_door_signal','G@wire_i_door_left','Y/G','Y/B','*']])
RELG=dict(pts={'LG/B':(-.65,.55),'B':(.65,.55),'R':(0,-.1),'L/O':(0,-.75)})
OD={'R':.28,'L/O':.28,'L/R':.22,'L/B':.22,'L/Y':.18,'Y':.18,'G/O':.18,'G/B':.18,'B/R':.18,'B':.26,'Y/G':.2,'G':.2,'B/O':.2,'Y/R':.2,'Y/B':.2,'W':.18,'LG/B':.2,'R/G':.32,'R/B':.32,'B/W':.26}
OD.update({'P/L':.2,'G/W':.2,'G/Y':.2,'B/Y':.2,'V/W':.2,'BR/W':.2,'B/L':.26,'W/B':.2,'Y/G':.24,'L':.26,'BR':.18,'BR/Y':.18,'BR/B':.18,'LG/R':.18,'LG':.22,'V':.18,'R/Y':.22,'R/L':.18,'G/R':.26,'O':.22})
W2=json.load(open(OUT+'/../wires2.json'))['wires']
def od(k):
    """hole for a wire: of its own wire where the key names one of stage 2"""
    w=W2.get(k.split('@')[-1].replace('?','f'));return w['od'] if w else OD.get(k.split('@')[0],.16)
def cells(g):
    """[(key, u, v)] u to the right, v up, seen from the wire side"""
    if 'pts' in g:return [(k,u,v) for k,(u,v) in g['pts'].items()]
    n=len(g['rows'][0]);return [(k,(c-(n-1)/2)*g['px'],g['vy'][r]) for r,row in enumerate(g['rows']) for c,k in enumerate(row) if k]
# connector half: middle of the wire face, out, right and up on the drawing in car axes
FACE={
 'wire_x05_f':(X05,(47.0,75.3,-9),(1,0,0),(0,1,0),(0,0,1)),'wire_x05_i':(X05,(42.0,75.3,-9),(-1,0,0),(0,1,0),(0,0,1)),
 'wire_x06_f':(X06,(-60.2,72,-20),(-1,0,0),(0,-1,0),(0,0,1)),'wire_x06_i':(X06,(-55.8,72,-20),(1,0,0),(0,-1,0),(0,0,1)),
 'wire_x07_f':(X07,(58,197,-24.5),(0,0,-1),(-1,0,0),(0,1,0)),'wire_x07_rear':(X07,(58,197,-19.5),(0,0,1),(-1,0,0),(0,1,0)),
 'wire_x10':(X10,(77.4,71.12,-17.25),(0,-1,0),(1,0,0),(0,0,1)),'wire_x10_r':(X11,(-77.4,71.12,-17.25),(0,-1,0),(1,0,0),(0,0,1)),
 'wire_relay_plug':(RELG,(49,75,-18.6),(0,0,-1),(-1,0,0),(0,1,0)),
 'wire_amp_plug':(AMPG,(6.5,64.5,-25),(0,-1,0),(1,0,0),(0,0,1))}
# fuse panel fb3.png: number -> (column, row, ampere); columns at x, rows at z
FBZ=-26.2                                # middle of the cabin fuse box: clear of the lower edge of the dash
FX=[62.7,60.06,57.4];FZ=[FBZ+5.18-1.48*i for i in range(8)]
FUSE={2:(0,2,15),3:(0,3,15),5:(0,5,7.5),7:(1,0,20),8:(1,1,10),9:(1,2,15),10:(1,3,15),11:(1,4,15),12:(1,5,15),13:(1,6,7.5),14:(1,7,10),15:(2,0,20),16:(2,1,30),17:(2,2,7.5),18:(2,3,10),19:(2,4,10),20:(2,5,20),21:(2,6,15),22:(2,7,10)}
BL=.68          # blade and wire spacing from the middle of a fuse
def fpos(n):c,r,_=FUSE[n];return FX[c],FZ[r]
FBW={'B/R@wire_f_window_feed':(16,-1),'BR@wire_f_window_power':(16,1),'O':(19,1),'R/G':(20,-1),'R':(20,1),'R/B':(22,-1),'L/R':(22,1),'B/W':(8,-1),'L/B':(8,1),
 # starting, charging and lights (incoming/wiring-power, wiring-lights)
 'R/Y@lamp_head_left':(2,1),'G@lamp_head_right':(3,1),'V@pwr_start_cluster':(5,1),'G/Y@lamp_fog_left':(9,1),'G/Y@lamp_fog_right':(9,1),'R/B@lamp_park_left':(10,1),'R/B@lamp_park_right':(10,1),'R/B@lamp_tail_f':(10,1),'B/Y@lamp_reverse_feed_f':(12,1),
 'V/W@lamp_turn_feed':(13,1),'BR/W@lamp_hazard_feed':(18,1),'B/L@lamp_head_power':(3,-1),'B/L@lamp_head_power#2':(2,-1),'W/B@pwr_start_sense':(5,-1),'W@lamp_fog_power':(9,-1),'Y/G@lamp_tail_power':(10,-1),'L@lamp_turn_key':(13,-1),'L/R@lamp_plate_feed_f':(22,1)}
FBW={k:FBW[k] for k in sorted(FBW,key=lambda k:k!='L/R@lamp_plate_feed_f')}           # one hole for the two wires of spot 22: L/R is read last      # X1.png, turned to the cabin panel's order
G7=(50,87.9,-9)
G6=(-6.887,78,-38.792);G6O=(-.643,0,.766);G6U=(0,-1,0)      # on the gearbox tunnel, its normal, direction of the barrel
# ground point 2 with JC-02: ring on the dash crossbar, connector towards the front harness. Cavities E..A from the passenger's side; C stays empty (only cars with ABS)
GJ=(20,87.9,-9)                                                         # on the rear of the crossbar tube, connector hanging down
GJY=6.9;GJZ=2.0;GJP=.5
GJC={'key_ground_right':-2*GJP,'window_ground':-GJP,'lock_ground':2*GJP}
# ---- final places. Shapes above are drawn at the first dash's place; every part is then moved as a whole (matrix rows, car axes)
def T_(x,y,z):return [[1,0,0,x],[0,1,0,y],[0,0,1,z]]
_c,_s=math.cos(math.radians(-12)),math.sin(math.radians(-12))
CENTER=[[1,0,0,0],[0,_c,-_s,98.0-(_c*76+_s*8)],[0,_s,_c,-3.7-(_s*76-_c*8)]]            # center frame: (0,76,-8) to (0,110.9,-3.1), turned -12 degrees (center-trim/final-place/PLACE.md)
BAR=T_(2.3,2,-4.21);RELAY=T_(5.5,7,-4.21)                        # everything under the bracket on the crossbar tube (tube y 86, z -9, radius 1.9)
PLUG5=T_(2.7,6,-4.21)
MOVE={'wire_x05':PLUG5,'wire_relay':RELAY,'wire_dash_bracket':BAR,'wire_amp':CENTER,'wire_x07':[[-1,0,0,127.45],[0,0,1,219.1],[0,1,0,-218.5]],
 'wire_x06':[[0,1,0,-66.6-72],[1,0,0,72.3+58],[0,0,-1,-38]],'wire_fuse':T_(4.52,0,0)}
def mv(n):return next((m for k,m in MOVE.items() if n.startswith(k)),None)
def mp(n,p,d=False):
    m=mv(n);return [float(q) for q in p] if m is None else [sum(m[i][j]*p[j] for j in range(3))+(0 if d else m[i][3]) for i in range(3)]
def write_cav():
    D={'_about':'Middle of every round cavity ON the wire face (cm, car axes). Push the wire end 0.3 cm further in, against out. Holes are made for the wire diameters of wires.json. KEY@wire_name where one color sits twice in a connector.',
       '_notes':['wire_x10 / wire_x10_r: wire face at y 71.12, z -17.25: the hole in the door after door_fit.py (power windows, version 5).',
                 'Shields B/O do not go into wire_x10 / _r (drawing J-2b: no cavity): end them in the tape just before the plug.',
                 'wire_amp_plug: the shield of wire_i_door_left has no cavity of its own; it is joined to the signal shield, so its key gives the same cavity (J) as wire_i_door_signal. End it on that wire.',
                 'wire_x07_rear: the key bare is the shield, same cavity as B/R on the front half.',
                 'grounds: middle of the crimp barrel, the wire ends there; the barrel is open 0.45 cm further along out.']}
    for n,(g,o,d,r,u) in FACE.items():
        D[n]={'out':list(d),'cavities':{k.replace('?',n[-1]):[round(o[i]+r[i]*a+u[i]*b,4) for i in range(3)] for k,a,b in cells(g) if k!='*'}}
    _r=D['wire_x07_rear']['cavities'];_r['G/B@lamp_turn_rear_left']=_r.pop('G/B@lamp_turn_rear_r')
    D['wire_x07_rear']['cavities']['bare']=D['wire_x07_rear']['cavities']['B/R']
    a=D['wire_amp_plug']['cavities'];a['B/O@wire_i_door_left']=a['B/O@wire_i_door_signal']
    D['wire_ground_joint']={'out':[0,0,-1],'cavities':{f'B@wire_f_{k}':[round(GJ[0]+x,4),round(GJ[1]+GJZ,4),round(GJ[2]-GJY,4)] for k,x in GJC.items()}}
    D['wire_fuse_block']={'out':[0,-1,0],'cavities':{k:[round(fpos(n)[0]+s*BL,4),70.8,round(fpos(n)[1],4)] for k,(n,s) in FBW.items()}}
    D['wire_ground_dash']={'out':[0,0,-1],'cavities':{'B':[G7[0],round(G7[1]+.27,4),round(G7[2]-1.5,4)]}}
    _x=[G6U[1]*G6O[2]-G6U[2]*G6O[1],G6U[2]*G6O[0]-G6U[0]*G6O[2],G6U[0]*G6O[1]-G6U[1]*G6O[0]]
    D['wire_ground_console']={'out':list(G6U),'cavities':{k:[round(G6[i]+.27*G6O[i]+1.5*G6U[i]+s*_x[i],4) for i in range(3)] for k,s in(('B@wire_i_radio_ground',.135),('B@wire_i_rear_ground',-.135))}}
    for n,v in D.items():
        if n[0]!='_' and mv(n):v['out']=[round(q,6) for q in mp(n,v['out'],True)];v['cavities']={k:[round(q,4) for q in mp(n,p)] for k,p in v['cavities'].items()}
    json.dump(D,open(OUT+'/cavities.json','w'),indent=1)
write_cav()
if "json" in sys.argv:sys.exit()
# ================================================================ helpers
sys.path.insert(0,'/root/w/ms/model')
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
    if not len(o.data.polygons) or n0==len(o.data.polygons):print('BOOLEAN DID NOTHING',op,n0)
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
    if mv(n):o.data.transform(Matrix(mv(n)+[[0,0,0,1]]))
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=8e-4);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=8e-4)
    bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(.3),verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'});bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bm.to_mesh(o.data);bm.free();sm(o,ang);w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;app(o);o.name=n;o.data.name=n;PARTS.append(o);return o
def FR(o,r,u,d):return Matrix.Translation(V(o))@Matrix((V(r),V(u),V(d))).transposed().to_4x4()
def half(n):g,o,d,r,u=FACE[n];return FR(o,r,u,d)
def seals(cs,zf=0,m='w_seal',R=.2,seg=12):
    """rubber plugs and the holes for the wires, at the wire face zf"""
    return ([turn([(0,-.5),(R,-.5),(R,.02),(R-.025,.05),(R-.07,.05),(R-.09,.02),(0,.02)] if k!='*' else [(0,-.45),(R,-.45),(R,.02),(R-.03,.05),(0,.05)],(u,v,zf),(0,0,1),m,seg if k!='*' else 10) for k,u,v in cs],
            [turn([(0,-.42),(od(k)/2+.008 if k!='*' else .065,-.42),(od(k)/2+.008 if k!='*' else .065,.2),(0,.2)],(u,v,zf),(0,0,1),'w_hole',10 if k!='*' else 6) for k,u,v in cs])
def tree(p,d,m='w_clip'):
    """moulded push-in clip: seat plate at p, barbed stud along d"""
    pr=[(0,-.3),(.24,-.3),(.24,-.1),(.5,-.1),(.52,0),(.2,.02)]
    for i in range(3):h=.18+.27*i;pr+=[(.2,h),(.37-.03*i,h+.03),(.22,h+.22)]
    return turn(pr+[(.12,1.1),(0,1.1)],p,d,m,16)
JO={}
def joint(i,a,b,t,at,d,size,by,src='estimate',**k):
    at=mp(b,at);d=mp(b,d,True);JO['wire.'+i]={'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in at],'dir':[round(float(q),3) for q in d],'size':size,'src':src,'by':by,**k}
# ================================================================ harness connectors
CL,WL=.05,.17                          # play and wall of the shroud
def outline(g):
    n=len(g['rows'][0]);w=n*g['px']/2+.05;h=max(g['vy'])+.32
    if g is X06:h=.275+.25
    if len(g['vy'])==4:return rp([(-w,-h,.08),(w,-h,.08),(w,h,.08),(-w,h,.08),(-w,.13,.05),(-w+g['px'],.13,.05),(-w+g['px'],-.13,.05),(-w,-.13,.05)],2),w,h
    return rr(2*w,2*h,.08,2),w,h
def male(n,H,lx,clip=0,drop=0,mt='w_white',tab=0):
    g,o,d,r,u=FACE[n];p,w,h=outline(g);cs=cells(g);full=rr(2*w,2*h,.08,2);y=h-drop;S=2*H
    b=sl(p,-.6,-(H+.6),mt,.05,.0);b=add(b,[sl(off(full,CL+WL),0,-1.0,mt,.05)]);b=add(b,[sl(off(full,CL+WL+.0),-1.15,-1.35,mt,.03)])
    cw,lw=(.42,.3) if drop else (.62,.38)
    b=boo(b,[bx(lx-cw,lx+cw,y+.02,h+2,-1.6 if not drop else -9,1,mt,0)])
    b=add(b,[bx(-w-CL-WL-.03,-w-CL-WL+.12,-h*.7,h*.7,-.25-.25*i,-.13-.25*i,mt,.02) for i in range(3)]+[bx(w+CL+WL-.12,w+CL+WL+.03,-h*.7,h*.7,-.25-.25*i,-.13-.25*i,mt,.02) for i in range(3)])
    # latch: hinged at the nose, hook, ribbed thumb pad at the wire side
    zt=-(H+.55);zh=-(H-.55)
    L=[(zt,y-.06),(zt,y+.04),(zt+.3,y+.23),(zh-.32,y+.23),(zh,y+.36),(zh+.02,y+.23),(-.62,y+.23),(-.5,y+.36),(-.12,y+.36),(-.08,y+.3),(-.08,y+.2),(-.5,y+.13),(zt+.5,y+.13),(zt+.42,y-.06)]
    b=add(b,[side(L,lx-lw,lx+lw,mt,.02)]);b=add(b,[bx(lx-lw+.04,lx+lw-.04,y+.3,y+.39,-.45+.12*i,-.4+.12*i,mt,.015) for i in range(3)])
    a,c=seals(cs,R=min(.21,g['px']/2-.03));b=add(b,a);b=boo(b,c);nf=-(H+.6)
    b=boo(b,[bx(x-.11,x+.11,v-.13,v+.13,nf-.2,nf+.95,'w_hole',0) for k,x,v in cs])
    M=FR(o,r,u,d)
    if clip:
        q=V((clip*(w+CL+WL+.28),0,-.6));b=add(b,[tree(q,(clip,0,0),mt)])
        if not tab:mount(n,M,q,clip)
        else:                                                                             # its clip sits in a sheet tab that hangs from the crossbar
            Q=M@q;t=add(bx(Q.x-.6,Q.x+.6,Q.y-.12,Q.y,Q.z-.7,-6.2,'w_sheet',.02),[bx(Q.x-.59,Q.x+.59,Q.y-.1,Q.y+1.0,-6.31,-6.19,'w_sheet',.02)]);t.data.transform(M.inverted());b=add(b,[t])
            joint(n[5:]+'.clip','wire_dash_bracket',n,'face',(Q.x,Q.y+.45,-6.19),(0,0,1),[1.2,1.1],'itself')
    return done(n,b,M)
def mount(n,M,q,s):joint(n[5:]+'.clip','body',n,'plug',M@q,M.to_3x3()@V((s,0,0)),1.0,'itself')
def female(n,H,lx,clip=0,drop=0,mt='w_white'):
    """lx: latch place on this half's own drawing"""
    g,o,d,r,u=FACE[n];p,w,h=outline(g);cs=cells(g);y=h-drop;zt=-(H+.75);fl=-1.35;O=off(rr(2*w,2*h,.08,2),CL+WL)      # plain outside, the drawing's step is on the inside
    b=sl(O,0,zt,mt,.05);b=add(b,[sl(off(rr(2*w,2*h,.08,2),CL+WL),0,-.95,mt,.05)])
    top=y+.42;b=add(b,[sl([(lx-.72,h-.02),(lx+.72,h-.02),(lx+.72,top+.02),(lx+.6,top+.14),(lx-.6,top+.14),(lx-.72,top+.02)],-1.15,zt,mt,.03)] if not drop else [])
    b=boo(b,[sl(off(p,CL),fl,zt-1,mt,0)]);b=boo(b,[bx(lx-.5,lx+.5,h-.3,top,fl-.0,zt-1,mt,0)] if not drop else [])
    zh=-(H-.55)-0;zw=-2*H-zh                                              # hook of the other half, in this half's z
    b=boo(b,[bx(lx-.44,lx+.44,top-.2,top+1,zw-.06,zw+.42,mt,0)])
    if g is X06:pass
    b=add(b,[bx(s*(w+CL+WL)-.06,s*(w+CL+WL)+.06,-h*.75,h*.75,-.3-.25*i,-.18-.25*i,mt,.02) for i in range(3) for s in(-1,1)])
    if len(g['vy'])==4:b=add(b,[bx(-w-CL-WL-.12,-w-CL-WL+.1,s*(h+CL+WL)-.1,s*(h+CL+WL)+.1,zt+.05,-1.05,mt,.03) for s in(-1,1)])      # the two ears of the drawing
    a,c=seals(cs,R=min(.21,g['px']/2-.03));b=add(b,a);b=boo(b,c)
    b=add(b,[loft([(x-.04,v-.055),(x+.04,v-.055),(x+.04,v+.055),(x-.04,v+.055)],[(-.022,-(H+.0)),(0,-(H-.12)),(0,fl+.2)],'w_tin') for k,x,v in cs])
    M=FR(o,r,u,d)
    if clip:q=V((clip*(w+CL+WL+.28),0,-.6));b=add(b,[tree(q,(clip,0,0),mt)]);mount(n,M,q,clip)
    return done(n,b,M)
male('wire_x05_f',2.5,.25,clip=-1,tab=1);female('wire_x05_i',2.5,.25)
female('wire_x06_f',2.2,0,clip=1,drop=.36);male('wire_x06_i',2.2,0,drop=.36)
male('wire_x07_f',2.5,.0,clip=-1);female('wire_x07_rear',2.5,.0)
for i,a,b,at,d,s in(('x05.plug','wire_x05_f','wire_x05_i',(44.5,75.3,-9),(-1,0,0),4.6),('x06.plug','wire_x06_f','wire_x06_i',(-58,72,-20),(1,0,0),4.3),('x07.plug','wire_x07_f','wire_x07_rear',(58,197,-22),(0,0,1),4.6)):joint(i,a,b,'plug',at,d,s,'itself','manual X-2')
def x10(n):
    """front half of the door plug: two blocks, oval flange, socket ring that takes the end of the grommet"""
    g,o,d,r,u=FACE[n];cs=cells(g);m='w_white';E=-2.35                                  # E: rear face, on the end of the grommet
    b=sl(rr(2.3,3.5,.18),0,-1.55,m,.05)
    b=boo(b,[bx(s*1.15-.22,s*1.15+.22,-.22,.22,-3,.3,m,0) for s in(-1,1)]+[bx(-.24,.24,-2,-1.3,-3,.3,m,0),bx(-.9,.9,-.2,.2,-.7,.3,m,0)])
    b=add(b,[sl(rr(2.95,4.5,1.47,8),-1.35,-1.6,m,.05)]);b=add(b,[sl(rr(2.5,4.0,1.24,8),-1.45,-1.8,m,.05,0)])
    b=add(b,[turn([(0,-1.7),(.98,-1.7),(.98,-1.8),(.8,-1.95),(.78,-2.9),(.72,-2.96),(0,-2.96)],(0,0,0),(0,0,1),m,28)])
    b=boo(b,[turn([(0,E),(.53,E),(.53,-2.88),(.6,-3.1),(0,-3.1)],(0,0,0),(0,0,1),m,28)])
    L=[(-1.45,1.68),(-1.45,1.78),(-1.2,2.02),(-.3,2.02),(-.2,2.1),(-.08,2.1),(-.05,1.96),(-1.1,1.9),(-1.15,1.68)]
    b=add(b,[side(L,-.42,.42,m,.02)]);b=add(b,[bx(s*1.12-.05,s*1.12+.2,-.13,.13,-1.45,-.75,m,.03) for s in(-1,1)])
    b=add(b,[bx(s*.5-.04,s*.5+.04,1.6,2.12,-1.45,-.15,m,.02) for s in(-1,1)])                       # the two guards beside the latch
    a,c=seals(cs,R=.2);b=add(b,a);b=boo(b,c);return done(n,b,FR(o,r,u,d)@Matrix.Diagonal((1,1,2.18/2.35,1)))        # 2.35 long as drawn here, 2.18 between pillar skin and grommet
x10('wire_x10');x10('wire_x10_r');joint('x10.plug','door_grommet','wire_x10','plug',(77.4,73.3,-17.25),(0,-1,0),1.0,'itself','estimate')
# ================================================================ relay group
def relay_solid(x,y,z0=-16.6,m='w_relay',blades=False):
    """relay cube, underside at z0; blades down"""
    b=sl(rr(2.6,2.6,.16),0,.5,m,.03);b=add(b,[sl(rr(2.48,2.48,.2,4),.4,3.2,m,.12,0)])
    b=add(b,[bx(-.95,.95,-1.27,-1.0,.75,2.8,m,.03)]);b=boo(b,[bx(-.85,.85,-2,-1.24,.85,2.7,m,0)])            # framed label field
    b=add(b,[bx(-.3,.3,-1.45,-1.2,.42,.6,m,.05)])                                                       # nub for the plug's latch
    pts=[(-RELG['pts'][k][0],RELG['pts'][k][1],k) for k in RELG['pts']]
    if blades:b=add(b,[bx(u-(.05 if k in('LG/B','B') else .3),u+(.05 if k in('LG/B','B') else .3),v-(.3 if k in('LG/B','B') else .05),v+(.3 if k in('LG/B','B') else .05),-.95,.2,'w_tin',.02) for u,v,k in pts])
    b.data.transform(Matrix.Translation((x,y,z0)));return b
def relay_plug(wired=True):
    """local: wire face z 0, seen from the wire side; upper face z -2"""
    m='w_black';b=sl(rr(2.6,2.6,.22),0,-1.3,m,.05);b=add(b,[sl(rr(2.5,2.5,.18),-1.2,-2.0,m,.03)])
    b=add(b,[bx(s*1.24-.05,s*1.24+.05,-.8,.8,-.3-.22*i,-.18-.22*i,m,.02) for s in(-1,1) for i in range(4)])
    L=[(-.7,-1.2),(-.7,-1.32),(-1.0,-1.42),(-2.7,-1.42),(-2.76,-1.52),(-2.86,-1.52),(-2.86,-1.32),(-2.66,-1.32),(-2.62,-1.24+.0),(-2.4,-1.32),(-1.9,-1.32),(-1.5,-1.2)]
    L=[(-.7,-1.2),(-.7,-1.33),(-1.0,-1.56),(-2.85,-1.56),(-2.85,-1.31),(-2.66,-1.31),(-2.64,-1.47),(-1.7,-1.47),(-1.35,-1.2)]
    b=add(b,[side(L,-.36,.36,m,.02)])
    cs=cells(RELG) if wired else [('*',u,v) for k,u,v in cells(RELG)]
    a,c=seals(cs,R=.27,m='w_sealb',seg=16);b=add(b,a);b=boo(b,c)
    return b if not wired else boo(b,[bx(u-(.09 if v>.3 else .34),u+(.09 if v>.3 else .34),v-(.34 if v>.3 else .09),v+(.34 if v>.3 else .09),-3,-.9,'w_hole',0) for k,u,v in cs])
RM=half('wire_relay_plug')
YP=76.3                                 # rear face of the audio relay = front of the bracket plate
r_=relay_solid(49,75,blades=True);r_=add(r_,[bx(48.78,49.22,YP-.2,YP+.12+.1,-15.2,-14.8,'w_relay',.03)])
done('wire_relay',r_);done('wire_relay_plug',relay_plug(),RM)
def bracket():
    t=.12;m='w_sheet';X0,X1=47.6,54.7
    # one plate: flat under the crossbar, then down behind the relays
    ZB=-6.19;YR=YP+1.35;ZJ=-13.45;W=X0+2.1                                       # riser behind the clutch switch's cable, then forward to the plate the relays hang on
    def ex(a,x0,x1):q=sl(a,x0,x1,m,.02);q.data.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))));return norm(q)
    b=ex(rp([(YP,-16.0),(YP,ZJ+t,.25),(YR,ZJ+t,.2),(YR,ZB-t,.25),(70.7,ZB-t),(70.7,ZB),(YR+t,ZB,.37),(YR+t,ZJ,.32),(YP+t,ZJ,.13),(YP+t,-16.0)],4),X0,W)
    b=add(b,[ex([(70.7,ZB-t),(76.2,ZB-t),(76.2,ZB),(70.7,ZB)],W-.05,X1-.6),ex([(YP,-16.0),(YP,ZJ-.05),(YP+t,ZJ-.05),(YP+t,-16.0)],W-.05,X1)])
    b=boo(b,[turn([(0,-1),(.34,-1),(.34,1),(0,1)],(x,71.6,ZB),(0,0,1),m,16) for x in BSX]+[sl(rr(1.5,2.0,.7,5,(x,74.4)),ZB-1,ZB+1,m,0) for x in(52.7,)])
    b=boo(b,[bx(48.75,49.25,76,77,-15.23,-14.77,m,0)])
    yb=YP+t+.18+1.3
    for x in(50.3,53.2):q=relay_solid(x,yb);q=add(q,[bx(x-.8,x+.8,YP+t-.03,yb-1.1,-14.9,-14.1,'w_relay',0)]);b=add(b,[q])
    for x,y_ in((50.3,yb),(53.2,yb)):
        p=relay_plug(False);p.data.transform(FR((x,y_,-18.6+.02),(-1,0,0),(0,1,0),(0,0,-1)));b=add(b,[p])
    return done('wire_relay_bracket',b)
BSX=(49.0,53.3)
def side_y(y0,y1,x):
    o=turn([(0,0),(.1,0),(.16,.12),(.16,y1-y0-.12),(.1,y1-y0),(0,y1-y0)],(x,y0,-11.77),(0,1,0),'w_sheet',10);return o
bracket()
def dash_bracket():
    """sheet welded to the front of the crossbar tube: the driver's side plug, the relays and two grounds hang under it"""
    t=.12;m='w_sheet';Z=-6.19;X0,X1=42.7,58.4
    b=sl(rp([(X0,75.6,.5),(X1,75.6,.5),(X1,82.8,.2),(X0,82.8,.2)],4),Z,Z+t,m,.03)
    L=[(Z+t-.02,75.6),(Z+t-.02,75.6+t),(Z-.7,75.6+t),(Z-.7,75.6)];b=add(b,[side(L,X0+5.4,X1-.5,m,.02)])                     # front edge folded down
    b=add(b,[turn([(0,0),(.1,0),(.16,.12),(.16,4.4),(.1,4.5),(0,4.5)],(x,77.8,Z+t),(0,1,0),m,10) for x in(53.6,)])                     # pressed ribs
    b=boo(b,[turn([(0,-1),(.34,-1),(.34,1),(0,1)],(x,y,Z),(0,0,1),m,16) for x,y in((BSX[0]+3.2,76.6),(BSX[1]+3.2,76.6))]+[sl(rr(2.9,4.6,.8,5,(49.3,78.5)),Z-1,Z+1,m,0)])
    b=add(b,[turn([(0,0),(.13,.04),(.19,.2),(.19,1.4),(.13,1.56),(0,1.6)],(x,82.8,Z+t/2),(1,0,0),'w_zinc',10) for x in(43.0,47.4,52.0,56.4)])      # welds
    return done('wire_dash_bracket',b)
dash_bracket();joint('dash_bracket.bar','dash_crossbar','wire_dash_bracket','weld',(50.5,82.75,-6.13),(0,-1,0),[15.8,.12],'weld')
def screw(p,d,af=1.0,shank=1.2,r=.29,m='w_zinc',cross=False):
    """flange bolt seated at p, head along d, thread the other way"""
    x,y,z=frame(d);h=turn([(0,-shank),(r*.7,-shank),(r,-shank+.12),(r,-.05),(r,0),(af*.72,0),(af*.74,.07),(af*.55,.16),(0,.16)],p,d,m,18)
    R=af/2/math.cos(math.pi/6);q=sl([(R*math.cos(i*math.pi/3),R*math.sin(i*math.pi/3)) for i in range(6)],.1,.62,m,.06,0);q.data.transform(FR(p,x,y,z));h=add(h,[norm(q)])
    return boo(h,[turn([(0,.5),(R*.45,.5),(R*.62,.8),(0,.8)],p,d,m,14)])
done('wire_relay_bracket_screws',grp([screw((x,71.6,-6.31),(0,0,-1)) for x in BSX]))
joint('relay_bracket.bar','wire_dash_bracket','wire_relay_bracket','face',(sum(BSX)/2,71.6,-6.19),(0,0,-1),[6.8,1.4],['wire_relay_bracket_screws'],'manual 6838 inset 3, place estimate')
for i,x in enumerate(BSX):
    joint(f'relay_bracket.screw.{i+1}','wire_dash_bracket','wire_relay_bracket_screws','thread',(x,71.6,-6.19),(0,0,-1),.58,'itself');joint(f'relay_bracket.head.{i+1}','wire_relay_bracket','wire_relay_bracket_screws','rest',(x,71.6,-6.31),(0,0,-1),1.4,'rests')
joint('relay.mount','wire_relay_bracket','wire_relay','plug',(49,76.3,-15),(0,-1,0),.45,'itself','manual index inset 3');joint('relay.plug','wire_relay','wire_relay_plug','plug',(49,75,-16.6),(0,0,-1),2.5,'itself','manual J-2a')
# ================================================================ door speaker amplifier
STUD=[(x,y) for x in(-7.4,7.4) for y in(69.5,75.2)];ZT=-23.2;ZS=-22.6;TS=.15     # lid, underside of the straps, strap thickness
def amp():
    m='w_sheet';c=lambda x,y:(x,y)
    b=sl(rr(20.2,12.2,.35,3,(0,73)),-26.8,-23.35,m,.12,.12)
    b=boo(b,[bx(-6.4+3.2*i-1.2,-6.4+3.2*i+1.2,66,67.4,-28,-25.9,m,0) for i in(0,1)]+[bx(x-1.2,x+1.2,78.6,80,-28,-25.9,m,0) for x in(-6,-2,2,6)])   # folded corners of the tray
    P=rp([(-10.5,67.6,.2),(-9.4,67.6,.2),(-9.4,66.6,.2),(9.4,66.6,.2),(9.4,67.6,.2),(10.5,67.6,.2),(10.5,78.4,.2),(9.4,78.4,.2),(9.4,79.5,.2),(-9.4,79.5,.2),(-9.4,78.4,.2),(-10.5,78.4,.2)],2)
    b=add(b,[sl(P,-23.45,ZT,'w_lid',.04)])
    b=add(b,[sl(rr(2.0,.5,.24,4,(x,y)),-23.3,ZT+.07,'w_lid',.03) for x in(-2.4,2.4) for y in(70.4,73,75.6)])
    b=add(b,[turn([(0,ZT-.1),(.2,ZT-.1),(.26,ZT+.08),(.1,ZT+.13),(0,ZT+.13)],(x,y,0),(0,0,1),'w_zinc',10) for x,y in((-9.9,70.5),(-9.9,75.5),(9.9,70.5),(9.9,75.5),(0,79),(-4,67.1),(-9,67.1))])
    b=add(b,[bx(s*10.1-.07,s*10.1+.07,69.2+1.1*i,69.6+1.1*i,-26.2,-24.1,m,.03) for s in(-1,1) for i in range(8)])
    # socket for the plug, front edge at y 66.5
    b=add(b,[bx(4.35,8.65,66.5,68.2,-26.02,-23.98,'w_white',.04)]);x,z=6.5,-25
    b=boo(b,[bx(x-1.88,x+1.88,66,67.7,z-.68,z+.68,'w_white',0)]);b=boo(b,[bx(x-.5,x+.5,66,67.4,z+.5,z+.86,'w_white',0)])
    b=add(b,[bx(x+u-.04,x+u+.04,66.75,67.9,z+v-.05,z+v+.05,'w_tin',.015) for k,u,v in cells(AMPG)])
    b=add(b,[turn([(0,-.1),(1.15,-.1),(1.15,.06),(1.0,.16),(.82,.3),(.8,.6),(0,.6)],(x,y,ZT),(0,0,1),'w_rub',24) for x,y in STUD])
    b=add(b,[turn([(0,.5),(.3,.5)]+[(.3-.035*(i%2),.62+.07*i) for i in range(16)]+[(.22,1.78),(0,1.78)],(x,y,ZT),(0,0,1),'w_zinc',14) for x,y in STUD])
    return done('wire_amp',b)
amp()
def hanger():
    m='w_sheet';t=TS;W=10.62;parts=[];z=ZS
    a=rp([(-W,-17.6),(-W,z,.45),(W,z,.45),(W,-17.6),(W-t,-17.6),(W-t,z+t,.3),(-W+t,z+t,.3),(-W+t,-17.6)],4)
    b=None
    for y in(69.5,75.2):
        o=sl(a,y-1.25,y+1.25,m,.02);o.data.transform(Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1))));norm(o);b=add(b,[o]) if b else o
    for s in(-1,1):o=sl(rr(8.2,2.6,.3,3,(73.4,-18.9)),min(s*W,s*(W-t)),max(s*W,s*(W-t)),m,.02);o.data.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))));b=add(b,[norm(o)])
    b=add(b,[turn([(0,0),(.12,0),(.2,.15),(.2,l-.15),(.12,l),(0,l)],(x,y,z+t-.06),(1,0,0),m,10) for y in(69.5,75.2) for x,l in((-6.0,12.0),(-10.3,1.6),(8.7,1.6))])
    return done('wire_amp_hanger',boo(b,[turn([(0,-1),(.36,-1),(.36,1),(0,1)],(x,y,z),(0,0,1),m,18) for x,y in STUD]+[turn([(0,-.6),(.75,-.6),(.75,.6),(0,.6)],(s*W,y,-18.9),(1,0,0),m,20) for s in(-1,1) for y in(70.6,74.6)]))
hanger()
def fnut(p,d,af=1.0,h=.72,m='w_zinc'):
    x,y,z=frame(d);R=af/2/math.cos(math.pi/6);b=turn([(0,0),(af*.78,0),(af*.8,.07),(af*.56,.2),(0,.2)],p,d,m,20)
    q=sl([(R*math.cos(i*math.pi/3),R*math.sin(i*math.pi/3)) for i in range(6)],.12,h,m,.06,0);q.data.transform(FR(p,x,y,z));b=add(b,[norm(q)]);return boo(b,[turn([(0,-1),(.31,-1),(.31,2),(0,2)],p,d,m,14)])
done('wire_amp_nuts',grp([fnut((x,y,ZS+TS),(0,0,1)) for x,y in STUD]))
def ampplug():
    m='w_white';cs=cells(AMPG);b=sl(rr(4.0,1.76,.12),0,-1.2,m,.05);b=add(b,[sl(rr(3.84,1.6,.1),-1.1,-1.98,m,.03)]);b=add(b,[sl(rr(3.66,1.26,.08),-1.9,-2.8,m,.05)])
    b=boo(b,[bx(-.62,.62,.55,2,-9,1,m,0)])
    L=[(-2.7,.5),(-2.7,.57),(-2.45,.68),(-2.3,.78),(-2.26,.68),(-.5,.72),(-.4,.86),(-.1,.86),(-.07,.74),(-.5,.62),(-1.9,.6),(-2.0,.5)]
    b=add(b,[side(L,-.4,.4,m,.015)]);b=add(b,[bx(s*2.0-.05,s*2.0+.03,-.6,.6,-.3-.22*i,-.18-.22*i,m,.02) for s in(-1,1) for i in range(4)])
    a,c=seals(cs,R=.21);b=add(b,a);b=boo(b,c);b=boo(b,[bx(u-.1,u+.1,v-.1,v+.1,-3,-1.3,'w_hole',0) for k,u,v in cs]);return done('wire_amp_plug',b,half('wire_amp_plug'))
ampplug()
for s,n in((1,'left'),(-1,'right')):joint('amp_hanger.'+n,'dash_center_frame','wire_amp_hanger','weld',(s*10.65,74.4,-18.9),(s,0,0),[8.2,2.6],'weld','manual amp drawing, place estimate')
for i,(x,y) in enumerate(STUD):
    joint(f'amp.stud.{i+1}','wire_amp_hanger','wire_amp','face',(x,y,ZS),(0,0,-1),1.6,['wire_amp_nuts'],'manual amp drawing');joint(f'amp.nut.{i+1}','wire_amp','wire_amp_nuts','thread',(x,y,ZS+TS+.3),(0,0,1),.6,'itself','manual amp drawing')
    joint(f'amp.nut_seat.{i+1}','wire_amp_hanger','wire_amp_nuts','rest',(x,y,ZS+TS),(0,0,1),1.55,'rests')
joint('amp.plug','wire_amp','wire_amp_plug','plug',(6.5,66.5,-25),(0,-1,0),3.7,'itself','manual J-2b')
# ================================================================ fuse block and fuses. local: x to the passenger's side, y up, z to the cabin; origin (60,74,-22)
FM_=FR((60,73.3,FBZ),(-1,0,0),(0,0,1),(0,1,0));PZ=1.15;TOP=2.45
def fl(n):x,z=fpos(n);return 60-x,z-FBZ
BIG={1:(-2.72,4.42,'c20','20'),6:(-2.72,-4.42,'c30','30')}
SOCK={**{n:fl(n) for n in FUSE},4:(60-FX[0],FZ[4]-FBZ)}
def block():
    m='w_block';b=sl(rr(8.5,12.0,.35),-2.5,PZ-.3,m,.08,.08);b=add(b,[sl(rr(9.5,13.0,.55,5),PZ-.75,PZ+.62,m,.07)])
    b=boo(b,[sl(rr(9.1,12.6,.4,5),PZ,PZ+2,'w_panel',0)]);b=add(b,[bx(s*4.25-.12,s*4.25+.12,-5.2+1.5*i-.1,-5.2+1.5*i+.1,-2.3,PZ-.5,m,.03) for s in(-1,1) for i in range(8)])
    b=add(b,[sl(rr(2.12,.78,.1,2,p),PZ-.1,PZ+.14,'w_panel',.03) for p in SOCK.values()]+[sl(rr(2.44,2.9,.15,2,q[:2]),PZ-.1,PZ+.14,'w_panel',.03) for q in BIG.values()])
    b=boo(b,[sl(rr(1.96,.58,.06,2,p),PZ-.42,PZ+1,'w_block',0) for p in SOCK.values()]+[sl(rr(2.1,2.56,.1,2,q[:2]),PZ-.9,PZ+1,'w_block',0) for q in BIG.values()])
    b=boo(b,[bx(x+s*BL-.31,x+s*BL+.31,y-.07,y+.07,PZ-1.6,PZ,'w_hole',0) for x,y in SOCK.values() for s in(-1,1)]+[bx(x+s*.6-.09,x+s*.6+.09,y-.45,y+.45,PZ-1.9,PZ,'w_hole',0) for x,y,_,_ in BIG.values() for s in(-1,1)])
    lab=[(n,p[0]-1.33,p[1]) for n,p in SOCK.items()]+[(1,-4.22,4.42),(6,-4.22,-4.42)]
    b=add(b,[txt(str(n),(x,y,PZ+.01),.5,I3,'w_mark',.06,sx=1.05) for n,x,y in lab])
    # wire side: one round cavity a blade
    U={(n,s):k for k,(n,s) in FBW.items()};cs=[(U.get((n,-s),'*'),p[0]+s*BL,p[1]) for n,p in SOCK.items() for s in(-1,1)]+[('*',x+s*.6,y) for x,y,_,_ in BIG.values() for s in(-1,1)]
    a,c=[],[]
    for k,x,y in cs:q,w=seals([(k,-x,y)],R=.29,seg=12);a+=q;c+=w
    for o in a+c:o.data.transform(FR((0,0,-2.5),(-1,0,0),(0,1,0),(0,0,-1)))
    b=add(b,a);b=boo(b,c)
    b=add(b,[turn([(0,-.1),(.45,-.1),(.45,.3),(.34,.36),(0,.36)],(-4.2,y,-.6),(-1,0,0),m,18) for y in(3.6,-3.6)])
    b=add(b,[tree((-4.78,y,-.6),(-1,0,0),m) for y in(3.6,-3.6)]);return done('wire_fuse_block',b,FM_)
block()
def bfuse(x,y,a):
    """blade fuse in its socket"""
    m=f'w_f{a}';ink='w_ink' if a==20 else 'w_mark'
    b=sl(rr(1.62,.4,.05,2),PZ-.4,PZ+.6,m,.0,.03);b=add(b,[sl(rr(1.9,.54,.08,2),PZ+.45,TOP,m,.06,.05)])
    b=boo(b,[bx(s*.82-.09,s*.82+.09,-.14,.14,TOP-.4,TOP+1,'w_tin',0) for s in(-1,1)]);b=add(b,[bx(s*BL-.26,s*BL+.26,-.04,.04,PZ-1.3,PZ-.3,'w_tin',.02) for s in(-1,1)])
    t=str(a);b=add(b,[txt(t,(0,0,TOP+.005),.46,I3,ink,.05,sx=1.15 if a!=7.5 else 1.0)]);b.data.transform(Matrix.Translation((x,y,0)));return b
def cfuse(x,y,c,t):
    m='w_f'+c;b=sl(rr(1.9,2.3,.12),PZ-.85,PZ+.95,m,.08,.04);b=add(b,[sl(rr(1.3,1.6,.12),PZ+.9,PZ+1.2,m,.06,0),bx(-1.02,1.02,-.3,.3,PZ+.3,PZ+.6,m,.03)])
    b=add(b,[bx(s*.6-.05,s*.6+.05,-.4,.4,PZ-1.7,PZ-.8,'w_tin',.02) for s in(-1,1)]);b=add(b,[txt(t,(0,0,PZ+1.205),.9,I3,'w_ink',.06)]);b.data.transform(Matrix.Translation((x,y,0)));return b
OWN={20:'audio',22:'room',8:'radio',16:'window',19:'lock'}      # P.WIND is spot 16, a green 30 A blade; the pink one in spot 6 is the cooling FAN
fs_=[bfuse(*fl(n),v[2]) for n,v in FUSE.items() if n not in OWN]+[cfuse(*BIG[6])]                # spot 1 (AD FAN) stays empty: not on the Mazdaspeed
done('wire_fuses',grp(fs_),FM_)
for n,k in OWN.items():done('wire_fuse_'+k,bfuse(*fl(n),FUSE[n][2]),FM_)
PY=73.3+PZ+.14                             # top of the socket frames
for i,y in(('upper',3.6),('lower',-3.6)):joint('fuse_block.clip.'+i,'body','wire_fuse_block','plug',FM_@V((-4.78,y,-.6)),(1,0,0),1.0,'itself')
for n in FUSE:
    x,z=fpos(n);joint(f'fuse.{n}' if n not in OWN else f'fuse_{OWN[n]}.socket','wire_fuse_block','wire_fuses' if n not in OWN else 'wire_fuse_'+OWN[n],'plug',(x,PY,z),(0,1,0),[1.96,.58],'itself','manual fb3 fuse panel')
for n,q in((6,BIG[6]),):joint(f'fuse.{n}','wire_fuse_block','wire_fuses','plug',(60-q[0],PY,q[1]+FBZ),(0,1,0),[2.1,2.56],'itself','manual fb3 fuse panel')
# ================================================================ ground points. local: ring plane z 0, z out of the seat, barrel along y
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
def circle(x,y,r,n):return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def gnd(n,p,out,up,two):
    z=V(out);y=V(up);x=y.cross(z);M=FR(p,x,y,z);b=ground(two);b=boo(b,[turn([(0,-1),(.33,-1),(.33,1),(0,1)],(0,0,0),(0,0,1),'w_tin',18)]);done(n,b,M);done(n+'_bolt',screw(V(p)+z*.1,out,1.0,1.3,.3))
gnd('wire_ground_dash',G7,(0,1,0),(0,0,-1),False);gnd('wire_ground_console',G6,G6O,G6U,True)
for n,c,p,d,s in(('dash','dash_crossbar',G7,(0,1,0),'manual 6838 ground 7, place estimate'),('console','body',G6,G6O,'manual 6838 ground 6, place estimate')):
    q=V(p)+V(d)*.1;joint(f'ground_{n}.seat',c,'wire_ground_'+n,'face',p,d,1.3,[f'wire_ground_{n}_bolt'],s);joint(f'ground_{n}.thread',c,f'wire_ground_{n}_bolt','thread',p,d,.6,'itself',s);joint(f'ground_{n}.head','wire_ground_'+n,f'wire_ground_{n}_bolt','rest',q,d,1.45,'rests')
# ground 2 with the joint connector JC-02 (page Y): same local axes as ground(); the common pin runs over a short black wire to the ring
def tube(p,rad,m,seg=10):
    vs=[];fs=[];n=len(p);x=None
    for i in range(n):
        t=U(V(p[min(i+1,n-1)])-V(p[max(i-1,0)]));x=V((1,0,0)) if x is None else x;x=U(x-t*x.dot(t));y=t.cross(x);vs+=[V(p[i])+(x*math.cos(a)+y*math.sin(a))*rad for a in[2*math.pi*j/seg for j in range(seg)]]
    for i in range(n-1):
        for j in range(seg):fs.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    return norm(obj('t',vs,fs+[tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))],m))
def ground_joint():
    mat('wire_col_B',(26,26,28),.38);m='w_white';w=5*GJP+.34;h=1.1
    b=ground(False);b=boo(b,[turn([(0,-1),(.33,-1),(.33,1),(0,1)],(0,0,0),(0,0,1),'w_tin',18)])
    # connector: z local to the wire face, u to the driver's side, v up in the car
    c=sl(rr(w,h,.1),0,-1.3,m,.05);c=add(c,[sl(rr(w+.22,h+.22,.14),-.95,-2.1,m,.05)])
    c=add(c,[bx(x-.17,x+.17,h/2-.02,h/2+.17,-.9,-.2,m,.03) for x in(-GJP,GJP)]+[bx(-.4,.4,h/2-.02,h/2+.24,-1.9,-1.1,m,.04)])        # two keys as drawn over D and B, latch of the cap
    c=add(c,[bx(s*(w/2+.11)-.05,s*(w/2+.11)+.05,-.4,.4,-1.3-.2*i,-1.2-.2*i,m,.02) for s in(-1,1) for i in range(4)])
    N={v:k for k,v in GJC.items()};cs=[('B@wire_f_'+N[q] if (q:=i*GJP) in N else '*',q,0) for i in range(-2,3)]
    q,k=seals(cs,R=.2);c=add(c,q);c=boo(c,k)
    c.data.transform(FR((0,GJY,GJZ),(1,0,0),(0,0,-1),(0,1,0)));norm(c)
    # wire: out of the ring's barrel, down to the back of the connector (its back is towards the ring)
    y1=GJY-2.1;p=[]
    for i in range(17):
        t=i/16;f=t*t*(3-2*t);p.append((0,1.25+(y1+.25-1.25)*t,.27+(GJZ-.27)*min(1,max(0,(t-.18)/.64))**2*(3-2*min(1,max(0,(t-.18)/.64)))))
    return done('wire_ground_joint',grp([add(add(c,[tube(p,.136,'wire_col_B')]),[b])]),FR(GJ,(1,0,0),(0,0,-1),(0,1,0)))
ground_joint();done('wire_ground_joint_bolt',screw(V(GJ)+V((0,.1,0)),(0,1,0),1.0,1.3,.3))
joint('ground_joint.seat','dash_crossbar','wire_ground_joint','face',GJ,(0,1,0),1.3,['wire_ground_joint_bolt'],'manual page Y ground 2 and JC-02, place estimate')
joint('ground_joint.thread','dash_crossbar','wire_ground_joint_bolt','thread',GJ,(0,1,0),.6,'itself','manual page Y ground 2 and JC-02, place estimate')
joint('ground_joint.head','wire_ground_joint','wire_ground_joint_bolt','rest',V(GJ)+V((0,.1,0)),(0,1,0),1.45,'rests')
json.dump(JO,open(OUT+'/anchors_parts.json','w'),indent=1)
# ================================================================ save
def islands(o):
    p=list(range(len(o.data.vertices)))
    def f(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for e in o.data.edges:p[f(e.vertices[0])]=f(e.vertices[1])
    g={}
    for v in o.data.vertices:g.setdefault(f(v.index),[]).append(v.co)
    if len(g)>1 and not o.name.endswith(('s',)):
        for q in g.values():print('   piece',len(q),[[round(h(v[i] for v in q),2) for h in(min,max)] for i in range(3)])
    return len(g)
tot=0
for o in PARTS:
    o.data.calc_loop_triangles();t=len(o.data.loop_triangles);tot+=t;q=[v.co for v in o.data.vertices];bm=bmesh.new();bm.from_mesh(o.data);nm=sum(not e.is_manifold for e in bm.edges);bm.free()
    print(f'{o.name:28}{t:7} tris {islands(o):3} pieces {nm:3} open',[[round(f(v[i] for v in q),2) for f in(min,max)] for i in range(3)])
print('TOTAL',tot)
for o in list(bpy.data.objects):
    if o not in PARTS:print('leftover',o.name);bpy.data.objects.remove(o)
bpy.data.libraries.write(OUT+'/x_wiring_parts.blend',set(PARTS),fake_user=True)
