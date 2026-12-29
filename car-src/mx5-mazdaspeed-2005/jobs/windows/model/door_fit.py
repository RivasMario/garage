"""Moves everything on the door from the first door (y 86 to 194) to the measured one: the gap traced in photos of a complete car
(front y 77.5, rear 193.3, bottom z -48.4 / -47.4). cm, car axes, both sides.

    y' = 77.5 + 1.072 (y - 86)      z' = z + 3.4 + 0.014 (y - 86)      x' = x

Round things keep their shape: they are only moved, and the sheet around them (DISCS) follows them.
Use on the OLD coordinates, once.
  at(p)                   where a point of the sheet, the trim or the glass goes
  move(p)                 how far a round or solid part whose middle is p is moved
  python3 door_fit.py js FILE.js ...       views, pivots and anchors in app units, in place (x beyond 3 only: not the console or dash)
  python3 door_fit.py blend FILE.blend ... the lock, mirror and wire objects that sit on the door, in place. Lists what it leaves
  python3 door_fit.py joints FILE.json ... their joints, in place
  python3 door_fit.py shift FILE ...       only the last 1.9 cm rearward, for files that were already moved with version 3 or 4. .blend, .json or .js, once
"""
import sys,re,os
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from door_shape import skin_z,MY
YAW=25.                                                      # the mirror's head stands turned back this much, as in the scan
M0=np.array((78.2,121.,.58))                                 # middle of the mirror's foot where the mirror was built
def base(p):
    p=np.atleast_2d(np.asarray(p,float));t=p[:,1]-86;return np.stack([0*t,-8.5+.072*t,3.4+.014*t],1)
FOOT=skin_z(78.2,MY)-.58                                     # its foot sits on the skin of the outer body
SHIFT=np.array([0,MY-121,FOOT])+base((78.2,MY,.58))[0]       # way of the mirror's foot
HEAD=re.compile(r'mirror_(arm|housing|actuator|pin|pivot|glass|head)')
def turn(v,side=1,deg=YAW):
    v=np.atleast_2d(np.asarray(v,float));a=np.radians(deg)*side;c,s=np.cos(a),np.sin(a);return np.c_[v[:,0]*c-v[:,1]*s,v[:,0]*s+v[:,1]*c,v[:,2]]
def head(p):
    "point(s) of the mirror's head -> new place"
    p=np.atleast_2d(np.asarray(p,float));s=1 if p[:,0].mean()>0 else -1;m=M0*[s,1,1];return turn(p-m,s)+m+SHIFT
def foot(w):
    """mirror base and gasket, already moved: the underside takes the shape of the door's shoulder, the top stays"""
    q=np.array(w,float);b=base(MIRROR)[0];x=abs(q[:,0]);y=q[:,1]-b[1];pl=.58+FOOT-(x-78.2)*.24/.971;h=q[:,2]-b[2]-pl;t=1-np.clip((h-.45)/2.4,0,1);t=t*t*(3-2*t)*np.clip((np.hypot(x-78.2,y-MY)-1.3)/.7,0,1)      # the cable's grommet keeps its flat seat
    q[:,2]+=t*np.array([skin_z(max(a,74.2),b_) for a,b_ in zip(x,y)]-pl);return q
onmirror=lambda p:abs(p[0])>76.3 and 112<p[1]<140 and p[2]>-.3
SWITCH=(61.354,116.664,-16.211);MOTOR=(72,111.7,-26);SPEAKER=(69,97.8,-33);MIRROR=(78.2,MY,.58)
# middle, moved like, stays round to, plain again from, weight of the depth x
DISCS=[(SPEAKER,SPEAKER,9,11.5,.5),(MIRROR,MIRROR,5.6,9,2),((82.8,181.2,-13.4),)*2+(1.5,3.6,2)]+[((69,y,z),MOTOR,1,3.6,2) for y,z in((117.326,-22.879),(106.131,-21.9),(111.5,-31.2))]
DISCS+=[(SWITCH,SWITCH,2.6,5,1)]
CABLES=[((73.5,115,-25.6),MOTOR,7,13,.5),((73.568,149.105,-4.906),)*2+(2.9,6,.5),((70.4,109,-36),MOTOR,2.4,8,.5)]
LATCH=(74,190.3,-19.5);PLUG=(78,99.5,-32.5)
LOCK=[((74,187,-20),LATCH,8,12,1)];MIRR=[(PLUG,PLUG,3.6,6,1)]
def field(p,discs=DISCS):
    p=np.atleast_2d(np.asarray(p,float));q=p.copy();q[:,0]=abs(q[:,0]);d=base(q);out=d.copy()
    for c,like,a,b,k in discs:
        r=np.linalg.norm((q-np.array(c))*[k,1,1],axis=1);w=np.clip((b-r)/(b-a),0,1)*((q[:,0]<72.5) if like is SPEAKER else 1);w=w*w*(3-2*w);out+=w[:,None]*(base(like)-d)
    return out
def at(p):return (np.asarray(p,float)+field(p)).reshape(np.shape(p))
def move(p):return field(p)[0]
SOLID=re.compile(r'_(bolt|nut|screw|clip)s?(_|$)|bushing|pulley$|pad_(front|rear)$|speaker_connector')
def group(n):
    n=re.sub(r'_r$','',n)
    if re.match(r'lock_(latch|actuator$|striker|pillar)',n):return 'solid',LATCH
    if re.match(r'lock_(rod|cable|bellcrank|key|actuator_plug|switch)',n):return 'lock',LOCK
    if n=='mirror_connector':return 'solid',PLUG
    if n in('mirror_cable','mirror_door_connector'):return 'lock',MIRR
    if n.startswith('mirror_'):return 'solid',MIRROR
    if n.startswith(('wire_d_','wire_loom_door')):return 'lock',CABLES
    if re.match(r'door_(window_motor|motor_nut|regulator_drum|regulator_adjuster)',n):return 'solid',MOTOR
    if n in('door_speaker','door_speaker_grille','door_speaker_connector') or n.startswith('door_speaker_screw'):return 'solid',SPEAKER
    if n.startswith('door_window_switch') or not n.startswith('door_'):return 'stay',None
    if n.startswith(('door_regulator_cable_up','door_regulator_cable_down','door_harness','door_grease')) and n!='door_grease_carrier':return 'cable',None
    if SOLID.search(n) and n!='door_inner_handle_screw_cover':return 'own',None
    return 'sheet',None
def cable(p):
    "the mirror's cable goes along with the foot, and its end above the foot with the head"
    p=np.atleast_2d(np.asarray(p,float));s=np.clip((p[:,2:]+16)/14,0,1);s=s*s*(3-2*s);h=np.clip((p[:,2:]-.5)/3,0,1);return s*(SHIFT-base(M0)[0])+h*(head(p)-p-SHIFT)
def of(n,p):
    """how far point p of part n moves"""
    k,c=group(n)
    if HEAD.match(n):return (head(p)-p)[0]
    if re.match(r'mirror_(?!connector|cable|door_conn)',n):return SHIFT
    if n.startswith('mirror_cable'):return field(p,DISCS+c)[0]+cable(p)[0]
    return np.zeros(3) if k=='stay' else base(c)[0] if k=='solid' else field(p,DISCS+c)[0] if k=='lock' else field(p,CABLES)[0] if k=='cable' else move(p)
N=r'-?\d*\.?\d+'
def app(v):
    p=np.array([v[0]*10,-v[2]*10,v[1]*10]);d=(head(p)-p)[0] if onmirror(p) else move(p);return np.array([d[0]/10,d[2]/10,-d[1]/10])
def js(t):
    num=lambda s:[float(x) for x in re.findall(N,s)];out=lambda v:'['+', '.join(f'{round(x,3):g}' for x in v)+']';V=rf'\[ ?{N}, ?{N}, ?{N} ?\]'
    def view(m):
        f,a=num(m[2]),num(m[4])
        if abs(a[0])<3:return m[0]
        d=app(a);return m[1]+out(f+d)+m[3]+out(a+d)
    def one(m):
        v=num(m[2]);return m[0] if abs(v[0])<3 else m[1]+out(v+app(v))
    def vec(m):
        L=m[0]
        if not re.search(r'mirror_(glass|pivot|housing)',L):return L
        w=lambda q:(lambda v:out([v[0]*C_+v[2]*S_,v[1],-v[0]*S_+v[2]*C_]))(num(q));a=re.search(rf'axis: ?({V})',L)
        if a and num(a[1])[1]<.5 and 'pivot: [1.85' not in L:L=L.replace(a[0],'axis: '+w(a[1]))
        return re.sub(rf'(out: ?\[)({V})(, ?)({V})',lambda o:o[1]+w(o[2])+o[3]+w(o[4]) if num(o[2])[1]<.1 else o[0],L)
    C_,S_=np.cos(np.radians(YAW)),np.sin(np.radians(YAW));t=re.sub(r'.*(?:pivot|motion|axis).*',vec,t)
    t=re.sub(rf'(from: ?)({V})(, ?at: ?)({V})',view,t);return re.sub(rf'(\b(?:pivot|anchor): ?|doorNear\()({V})',one,t)
def joint(v):
    """new place of a joint: it goes with the stiffer of its two parts"""
    s=[group(v[x])[0] for x in 'ab'];o=[k for k in('solid','lock','cable','own','sheet') if k in s]
    if not o or all(k=='stay' for k in s):return v['at']
    return [round(float(x),3) for x in np.array(v['at'],float)+of(v['ab'[s.index(o[0])]],v['at'])]
def blend(f):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=f);done={}
    for o in bpy.data.objects:
        k,c=group(o.name)
        if o.type!='MESH':continue
        w=np.array([o.matrix_basis@v.co for v in o.data.vertices])
        if k=='stay' or abs(w[:,0]).max()<66:print('LEFT',o.name);continue
        old=np.array(o.location);new=old+of(o.name,old);
        o.location=new
        if re.match(r'mirror_base',o.name) and o.data.name not in done:
            q=foot(w+of(o.name,old));M=np.linalg.inv(np.array(o.matrix_basis)[:3,:3]);o.data.vertices.foreach_set('co',((q-new)@M.T).ravel().astype('f'));o.data.update()
        elif HEAD.match(o.name) and o.data.name not in done:
            q=head(w);M=np.linalg.inv(np.array(o.matrix_basis)[:3,:3]);o.data.vertices.foreach_set('co',((q-new)@M.T).ravel().astype('f'));o.data.update()
        elif k!='solid' and o.data.name not in done:
            q=w+field(w,DISCS+c)+(cable(w) if o.name.startswith('mirror_cable') else 0);M=np.linalg.inv(np.array(o.matrix_basis)[:3,:3])
            o.data.vertices.foreach_set('co',((q-new)@M.T).ravel().astype('f'));o.data.update()
        done[o.data.name]=1
    m=bpy.data.materials.get('paint')
    if m:P=m.node_tree.nodes['Principled BSDF'].inputs;P['Base Color'].default_value=(.098,.095,.12,1);P['Metallic'].default_value=.6;P['Roughness'].default_value=.3      # the car's paint
    bpy.ops.wm.save_mainfile()
if __name__=='__main__' and sys.argv[1:2]==['blend']:
    for f in sys.argv[2:]:blend(f)
if __name__=='__main__' and sys.argv[1:2]==['joints']:
    import json
    for f in sys.argv[2:]:
        j=json.load(open(f));n=0
        for v in j.values():
            if isinstance(v,dict) and v.get('at') and not v.get('on') and abs(v['at'][0])>60:o=v['at'];v['at']=joint(v);n+=o!=v['at'];h=[HEAD.match(v[k]) for k in 'ab']
            if isinstance(v,dict) and v.get('dir') and v['at'][0]>60 and (h[0] or h[1]) and not v['a'].startswith('mirror_base'):v['dir']=[round(float(x),3) for x in turn(v['dir'])[0]]
        json.dump(j,open(f,'w'),indent=1);print(f,n,'joints moved')
if __name__=='__main__' and sys.argv[1:2]==['js']:
    for f in sys.argv[2:]:
        s=open(f).read();n=js(s);open(f,'w').write(n);print(f,sum(a!=b for a,b in zip(s.split('\n'),n.split('\n'))),'lines moved')
if __name__=='__main__' and sys.argv[1:2]==['shift']:
    D=1.9;door=lambda n:group(n)[0]!='stay'
    for f in sys.argv[2:]:
        n=0
        if f.endswith('.blend'):
            import bpy
            bpy.ops.wm.open_mainfile(filepath=f)
            for o in bpy.data.objects:
                if o.type=='MESH' and door(o.name) and abs(sum((o.matrix_basis@v.co)[0] for v in list(o.data.vertices)[:40]))/min(40,len(o.data.vertices))>60:o.location.y+=D;n+=1
                elif o.type=='MESH':print('LEFT',o.name)
            bpy.ops.wm.save_mainfile()
        elif f.endswith('.json'):
            import json
            j=json.load(open(f))
            for v in j.values():
                if isinstance(v,dict) and v.get('at') and abs(v['at'][0])>60 and any(door(v[k]) for k in 'ab'):v['at'][1]=round(v['at'][1]+D,3);n+=1
            json.dump(j,open(f,'w'),indent=1)
        print(f,n,'moved')
