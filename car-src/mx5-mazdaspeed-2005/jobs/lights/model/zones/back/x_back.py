"""Back wiring: covers, clips, grommets, wires + the battery and rear parts -> zone_back.blend, anchors.json, lines.json, cavities.json.  Run after x_back_routes.py"""
import sys,json,math;sys.path.insert(0,'/root/pl/r1');sys.path.insert(1,'/root/pl/z4/r3')
import types
src=open('/root/pl/r1/mesh.py').read()                     # the shared mesher, unchanged on disk; here with fewer sides: this zone has 90 000 triangles for 15 m of harness
for a,b in(('seg=16 if r>.35 else 8 if r>=.13 else 6','seg=12 if r>.35 else 5'),('19 if seg==8 else 22','18'),('K=14;up','K=10;up'),("'wire_clip',12)","'wire_clip',8)"),('J=14 if l.R.mean()>.45 else 10','J=11 if l.R.mean()>.6 else 8'),('J=12;A=np','J=11;A=np')):
    assert a in src,a;src=src.replace(a,b)
M=types.ModuleType('mesh');M.__file__='/root/pl/r1/mesh.py';sys.modules['mesh']=M;exec(compile(src,'mesh.py','exec'),M.__dict__)
from mesh import *
import x_back_routes as R;from x_back_routes import NODE,HOLE,NB
from util import ray
import util
util.N={k:(v[0],v[1],'') for k,v in NB.items()}
O='/root/pl/z4/r3/';M.PITCH=3.1;M.TP=2.;M.TAPE+=.05                      # wider winding and ribs than in the bay: long runs, few triangles
_w=M.wire
def wire_(n,p,r,code,tol=.03):return _w(n,p,r,code,.05 if r>.4 else .045)
M.wire=wire_
wires=json.load(open(O+'w/wires.json'))
q=lambda w,i,a,b,st='tape',**k:dict(guide=[w,i],**{'from':list(NODE[a]) if isinstance(a,str) else a,'to':list(NODE[b]) if isinstance(b,str) else b},style=st,**k)
BC,T0='pwr_cable_battery','lamp_tail_r'
LOOMS={'pwr_loom_battery':[],'pwr_loom_rear':[q(BC,0,0.,'E9','tube',link=.35),q(BC,0,(-21.6,185.6,-41.8),'T4',link=.35),q('lamp_reverse_feed_e',0,(-21.,70,-57.2),-2.4,tuck=[1,0]),q('lamp_reverse_e',0,'RV1','E3',tuck=[1,1]),q('lamp_reverse_e',0,(-60.3,257.5,-10.8),-1.5,tuck=[1,0])],
 'lamp_loom_rear':[q(T0,0,(64.2,206.4,-22.6),-3.2),q('lamp_turn_rear_left',0,(52.3,231,-10.4),-3.2,tuck=[1,0]),q('lamp_reverse_r',1,'A7',(52.3,242.5,-13.5),tuck=[1,1]),q('lamp_plate_feed_r',0,(60.7,258.5,-10),-2.3,tuck=[1,0]),q('lamp_trunk_switch',0,(49.5,288,5.6),-3.,tuck=[1,0]),
   q('lamp_reverse_r',0,1.6,'G5',tuck=[0,1]),q('lamp_reverse_r',1,.6,'G4',tuck=[0,1]),q('lamp_rear_ground_left',0,'BG',-2.6,tuck=[1,0])],
 'lamp_loom_lid':[q('lamp_plate_power',0,'G2','M5',tuck=[1,0])]}
LOOMS={k:v for k,v in LOOMS.items() if v}
FEET=json.load(open(O+'feet.json'))
def clip(l,i,n,d,body,hole=.62):
    """clip near node n (or a point), pushed into `body` along d; the foot is found on the metal"""
    g=LOOMS[l][i]['guide'];p=np.array(wires[g[0]][g[1]]['pts']);k=NODE[n] if isinstance(n,str) else n;m=p[np.linalg.norm(p-np.array(k),axis=1).argmin()];d=nrm(np.array(d,float));h=[x for x in ray(body,m+(.007,.011,.013),d) if x[0]>0]
    assert h,(l,i,n,body);nm=np.array(h[0][2],float);nm=nm if nm@d<0 else -nm;f=np.array(h[0][1]);
    if h[0][0]>3.4:print('long leg',l,n,h[0][0])
    nm=nrm(nm)
    for q_,m_,b_ in FEET:                                                 # a hole already asked for stays where it is
        if b_==body and np.linalg.norm(np.array(q_)-f)<.35:f,nm=np.array(q_),np.array(m_)
    return dict(loom=[l,i],at=m.tolist(),foot=f.tolist(),normal=nrm(nm).tolist(),body=body,hole=hole)
U_,D_=(0,0,1),(0,0,-1);PB_,RL,LL='pwr_loom_rear','lamp_loom_rear','lamp_loom_lid';TN=(.559,.829,0)
CLIPS={'pwr_loom_rear_clips':[clip(PB_,0,(-23.3,71.5,-57),U_,'body'),clip(PB_,0,(-23,83.5,-56.8),U_,'rear_floor')]+[clip(PB_,0,(-20.7,y,-44.5),U_,'rear_floor') for y in(112,132,150,171)]+[clip(PB_,1,(-36.5,196.4,-31.5),D_,'rear_floor'),clip(PB_,1,(-47,195.4,-32),D_,'rear_floor'),clip(PB_,1,(-57,226.5,-15.5),D_,'rear_wheelhouse_right'),clip(PB_,1,(-60.9,243.5,-10.2),D_,'rear_wheelhouse_right')],
 'lamp_loom_rear_clips':[clip(RL,0,(61.1,213,-18.),(0,1,0),'rear_quarter_inner_left')]+[clip(RL,0,(x,233.2,-19),(0,-1,0),'rear_bulkhead') for x in(30,12,-6,-24)]+[clip(RL,1,(60.9,254,-11.2),D_,'rear_wheelhouse_left'),clip(RL,1,(49.4,276,7.8),U_,'trunk_opening_frame'),clip(RL,1,(49.6,285.5,6.3),U_,'trunk_opening_frame'),
   clip(RL,4,'F1',TN,'rear_end_panel'),clip(RL,4,(36,306,1.3),TN,'rear_end_panel'),clip(RL,4,(24,314,-2),(0,1,0),'rear_end_panel'),clip(RL,0,(-49.4,276,7.8),U_,'trunk_opening_frame'),clip(RL,0,(-49.6,285.5,6.3),U_,'trunk_opening_frame')],
 'lamp_loom_lid_clips':[clip(LL,0,'L1',(1,0,0),'rear_bulkhead'),clip(LL,0,(-42.2,256,8),(1,0,0),'trunk_hinges_r'),clip(LL,0,(-45.6,266,12.1),U_,'trunk_lid'),clip(LL,0,(-43.5,293,12.4),D_,'trunk_lid'),clip(LL,0,'M4',D_,'trunk_lid')]}
D=dict(wires=wires,looms=LOOMS,clips=CLIPS);json.dump(D,open(O+'lines.json','w'))
def grommet(n,at,d,rh,wall,rs,front,rear,flange=.4,seg=18):
    w=wall;ro=rs+.18;P=[(rs,-w-front),(ro-.04,-w-front),(ro,-w-front+.05),(ro,-w-min(.6,front)+0),(rh+flange-.06,-w-.3),(rh+flange,-w-.22),(rh+flange,-w-.02),(rh,-w-.02),(rh,.02),(rh+flange,.02),(rh+flange,.22),(rh+flange-.06,.3),(ro,.6),(ro,rear-.05),(ro-.04,rear),(rs,rear),(rs,-w-front)]
    return lathe(n,P,V(at),V(d),'wire_rubber',seg)
GR={}
def extra(LM):
    o={};J={}
    for n,l,i,h,d,body,rh in(('pwr_floor_grommet',PB_,1,'floor',U_,'rear_floor',1.5),('pwr_quarter_grommet',PB_,1,'quarter_r',(0,1,0),'rear_quarter_inner_right',1.6),('lamp_quarter_grommet',RL,0,'quarter_l',(0,1,0),'rear_quarter_inner_left',None),('lamp_ground_grommet',RL,7,'ground',(-.07,.82,-.568),'rear_bulkhead',None),('lamp_lid_grommet',LL,0,'lid',None,'trunk_lid',None)):
        L=LM[l][i];H=np.array(HOLE[h],float);d=np.array(d if d else (0,-.13,.99),float);d/=np.linalg.norm(d)
        for _ in range(4):                                              # where the harness crosses the sheet
            k=np.linalg.norm(L.c-H,axis=1).argmin();c=L.c[k];t=L.T[k];hit=[x for x in ray(body,c-d*2.5+(.003,.004,.005),d) if x[0]<5]
            x=min(hit,key=lambda x:abs(x[0]-2.5-(np.array(HOLE[h])-c)@d))[0] if hit else None;c2=c-d*2.5+d*x if hit else c+d*((np.array(HOLE[h])-c)@d);H=c2
        r=float(L.R[max(0,k-1):k+2].max())+.03
        if h=='ground':r=min(r,.62)
        rh=max(rh or 0,r+.32);w=.25;o[n]=grommet(n,c2,d,rh,w,r,*((.35,.35) if h=='lid' else (.75,.75)),.35);GR[n]=(body,c2.round(2).tolist(),d.round(3).tolist(),round(2*rh,2),round(float(abs(t@d)),2))
        J[f'back.{n}']={'a':body,'b':n,'type':'bore','at':c2.round(3).tolist(),'dir':d.round(3).tolist(),'size':round(2*rh,2),'src':'estimate','by':'itself'}
        J[f'back.{n}.loom']={'a':n,'b':l,'type':'bore','at':c.round(3).tolist(),'dir':d.round(3).tolist(),'size':round(2*r,2),'src':'estimate','by':'itself'}
    return o,J
if __name__=='__main__':
    objs,LM,MM=M.run(D,O+'w/wires.blend',O+'w/anch_w.json',extra,prefix='back')
    pickle.dump({n:(v,t,[tuple(objs[n].data.materials[p.material_index].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) for p in objs[n].data.loop_triangles]) for n,(v,t) in MM.items()},open(O+'w/wires.pkl','wb'))
    pickle.dump({n:[(l.c,l.R,l.L) for l in L] for n,L in LM.items()},open(O+'w/looms.pkl','wb'));json.dump(GR,open(O+'w/grommets.json','w'));print(GR);print('legs',{n:[c['leg'] for c in L] for n,L in D['clips'].items()})
    json.dump(D,open(O+'lines.json','w'))
