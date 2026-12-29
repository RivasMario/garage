"""Start of every chassis script:  from ch import *   ...build objects...   save('front_caliper')"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import csg,hardpoints as hp
mat('armblk',(30,31,33),.5,.25,'cast',.25,uvs=.25);mat('discface',(172,172,170),.34,.9);mat('disccast',(120,117,112),.6,.5,'cast',.5,uvs=.3);mat('calcast',(158,155,147),.5,.65,'cast',.55,uvs=.35)
mat('wheelsil',(128,127,124),.3,.85,'cast',.04,uvs=.3,coat=.6);mat('tirerub',(27,28,29),.72,0,'rubber',.35,uvs=.2);mat('springred',(122,16,22),.42,0,'rubber',.12,uvs=.2,coat=.3);mat('barred',(104,16,22),.42,0,'rubber',.12,uvs=.2,coat=.3)
mat('bilsil',(186,188,190),.36,.75,'cast',.06,uvs=.2);mat('lblblue',(20,84,160),.4);mat('lblyellow',(240,196,20),.4);mat('padfric',(66,62,58),.9,0,'cast',.8,uvs=.6);mat('chrome',(210,212,214),.1,1);mat('bushrub',(30,31,33),.66,0,'rubber',.5,uvs=.3)
# The shapes are drawn with the front axle at y 17. hp is shifted into that frame here, save() moves the finished parts to their place on the car.
STAGE2=os.path.basename(sys.argv[0]) in('c_rsub.py','c_diff.py','c_ppf.py','c_shafts.py','c_exh.py','c_tank.py','c_gbx.py','c_ubrake.py','c_ufuel.py','c_evap.py','c_pbrake.py')      # these draw straight in car coordinates
DY=0 if STAGE2 else hp.AY-17.0
def _s(v):
    if isinstance(v,dict):return {k:(tuple(q-DY for q in w) if k=='bolt_y' else _s(w)) for k,w in v.items() if k not in('ball_y',)}
    if isinstance(v,(tuple,list)) and len(v)==3 and all(isinstance(q,(int,float)) for q in v) and abs(v[2])>1.01:return (v[0],v[1]-DY,v[2])
    if isinstance(v,list) and v and isinstance(v[0],tuple) and len(v[0])==3:return [_s(q) for q in v]
    return v
if DY:
    for _n in('FRONT_WHEEL','REAR_WHEEL','FC_BOLTS','RC_BOLTS','F_UBJ','F_LBJ','F_TIE','F_TIE_IN','F_LOW','F_UP','F_UP_WINDOW','F_SHOCK','F_BAR','R_LOW','R_UP','R_SHOCK','R_BAR','F_HOSE_BODY','R_HOSE_BODY'):setattr(hp,_n,_s(getattr(hp,_n)))
    hp.AY=17.0;hp.F=lambda x,y,z:(x,17.0+y,hp.AZ+z);hp.R=lambda x,y,z:(x,17.0+hp.WB+y,hp.AZ+z);_f,_r=hp.FC,hp.RC;hp.FC=lambda *a:(lambda p:(p[0],p[1]-DY,p[2]))(_f(*a));hp.RC=lambda *a:(lambda p:(p[0],p[1]-DY,p[2]))(_r(*a))
# The rear of the car stands at the scan's place (rear axle y 244.2, z -45.3): everything that hangs on the rear axle was drawn at y 246.1, z -46 and is moved as a whole by x_chassis.py and x_underside.py (REAR).
# What reaches from there to the gearbox, which doesn't move, is drawn between both ends right away: PPF, propeller shaft, exhaust.
REAR=hp.MOVE
if os.path.basename(sys.argv[0]) in('c_ppf.py','c_exh.py','c_shafts.py'):
    _m=lambda p:(p[0],p[1]+REAR[1],p[2]+REAR[2]);hp.PROP.update(rear=_m(hp.PROP['rear']),flange_y=hp.PROP['flange_y']+REAR[1])
    hp.DIFF.update(axis=_m(hp.DIFF['axis']),pinion=(hp.DIFF['pinion'][0],hp.DIFF['pinion'][1]+REAR[2]),**{k:tuple(q+REAR[i] for q in hp.DIFF[k]) for k,i in(('ppf_y',1),('ppf_z',2))})
    hp.EXH.update(after=[(14.5,185,-56.0)]+[_m(p) for p in hp.EXH['after'][1:]],flange2=_m(hp.EXH['flange2']),can=(_m(hp.EXH['can'][0]),_m(hp.EXH['can'][1]),hp.EXH['can'][2]),tip=_m(hp.EXH['tip']));hp.RY+=REAR[1];hp.RZ_UP=REAR[2]
def check(o,want_pieces=1):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4)
    open_=sum(1 for e in bm.edges if len(e.link_faces)!=2);seen=set();n=0
    for v in bm.verts:
        if v in seen:continue
        n+=1;st=[v];seen.add(v)
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w not in seen:seen.add(w);st.append(w)
    t=sum(len(f.verts)-2 for f in bm.faces);bm.free();c=[o.matrix_world@V(q) for q in o.bound_box]
    print(f'{o.name:28} tris {t:6} pieces {n:3} open edges {open_:4}  '+' '.join(f'{"xyz"[k]} {min(q[k] for q in c):.1f}..{max(q[k] for q in c):.1f}' for k in range(3)))
def save(key):
    bpy.context.view_layer.update();ob=[o for o in bpy.data.objects if o.type=='MESH']
    for o in ob:
        if not DY:pass
        elif o.location.length>1e-6:o.location.y+=DY
        else:o.data.transform(Matrix.Translation((0,DY,0)))
    bpy.context.view_layer.update()
    for o in ob:
        if '.' in o.name:raise SystemExit('DOUBLED OR LEFTOVER OBJECT '+o.name)
        finalize(o);check(o)
    f=f'{WORK}/c_{key}.blend';bpy.data.libraries.write(f,set(ob),fake_user=True);print('SAVED',f,len(ob),'objects')
