"""Wiring of the Miata (stage 1 audio, stage 2 windows, central locking, mirrors): every wire of wires.json and wires2.json (not wire_d_*), the taped looms, their clips, the firewall grommet and the ignition switch plug.
Run:  /root/v/bin/python /root/w/b/x_wiring_wires.py [fast]
Reads interface.json + wires.json (garage-app/incoming/wiring) and /root/w/a/cavities.json (where each colour ends); writes x_wiring_wires.blend, anchors_wires.json, solve.pkl.
How: 1. routes = named places (NODE) and the way of every wire through them (WAY). 2. each stretch between two places gets a packed cross-section, so every wire has its own place in the bundle.
3. corners are rounded by diffusion. 4. wires that still come too close are pushed apart smoothly, against each other and the neighbour models. 5. meshes. cm, car axes."""
import sys,os,json,math,pickle
sys.path.insert(0,'/root/w/ms/model')
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from base import *
from mathutils.bvhtree import BVHTree
OUT='/root/w/b/';INC='/mnt/project-files/garage-app/incoming/';A_='/root/w/a/'
W=json.load(open(INC+'wiring/wires.json'))['wires'];W.update({n:w for n,w in json.load(open('/root/w/wires2.json'))['wires'].items() if not n.startswith('wire_d_')});[W.pop(n) for n in list(W) if n.startswith('wire_d_') and n!='wire_d_speaker'];CAV=json.load(open(A_+'cavities.json'))
DS=.25;GAP=.06;DRAIN=.16
a_=lambda *p:np.array(p,float)
nrm=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def pack(r,p0,gap,it=500):
    p=np.array(p0,float)+np.random.default_rng(3).normal(size=(len(r),2))*1e-3;r=np.array(r);n=len(r)
    if n==1:return p*0
    for i in range(it):
        p-=p*(.04*(1-i/it));p-=(p*r[:,None]**2).sum(0)/(r**2).sum()
        for _ in range(4):
            d=p[:,None]-p[None];L=np.linalg.norm(d,axis=-1)+np.eye(n);o=np.maximum(0,r[:,None]+r[None]+gap-L)*(1-np.eye(n));p+=(d/L[...,None]*o[...,None]).sum(1)*.45
    return p
def frm(t,ref):
    x=ref-t*ref.dot(t)
    if np.linalg.norm(x)<1e-3:x=np.cross(t,a_(.3,.5,.8))
    x=nrm(x);return x,np.cross(t,x)
# ================================================================ places the parts model does not have
X3=a_(35.4,92.4,-15.77);X3D=nrm(a_(-.88,-.47,-.03));X3U=nrm(np.cross(a_(0,0,1),X3D))                                       # end of the wiring tail of cluster_switch (already 9 cm back)
X3L=2.6;X3V=np.cross(X3D,X3U);X3=X3-X3V*.6                          # the plug hangs lower than the cable, clear of the column tube
def x3at(i,row):
    u=X3U;v=np.cross(X3D,u);return X3+X3D*X3L+u*(i-1)*.62+v*(row-.5)*.66
CAV['wire_x03']={'out':list(X3D),'cavities':{'B/R':list(x3at(0,0)),'W/R':list(x3at(1,0)),'B/W':list(x3at(2,1))}}      # page X-1, X-03: W/B W/R B/R over B/W W/R L, seen from the wire side; the latch is at the bottom here
GR=a_(-62,54,-18)
CAV['fuse_box']={'out':[0,0,-1],'cavities':{'R/G':[-58.55,36,-7.4],'R/B':[-58,36,-7.4],'W/R':[-57.45,36,-7.4]}}   # underside of the fuse box in the engine bay, at its scan place (parts/scan_places.json)
E3=a_(-5.6,207.0,-15.9)                                                                  # taped end of speaker_car_harness, looking down
CAV['speaker_car_harness']={'out':[0,0,-1],'cavities':{k:list(E3+a_(x,y,0)) for k,x,y in(('L/O',-.15,.19),('B',.17,.19),('L/Y',.325,-.06),('Y',.112,-.11),('G/O',-.112,-.11),('G/B',-.325,-.06))}}
RO=nrm(a_(0,-.9848,-.1736));RP=a_(0,105.66,-9.1)+RO*.835;RV=np.cross(RO,a_(1,0,0))        # dash_radio_plug, center-trim/interface.json, 9 cm back. Which cavity a wire takes is an estimate
if RV[2]<0:RV=-RV
def rp(x,r):return list(RP+a_(1,0,0)*x+RV*r)
_w=lambda i:1.38+(i-1.5)*.33                                                              # white plug: the 8 signals
_k=lambda i:3.72+(i-3.5)*.37                                                              # black plug: power, ground, shields
CAV['dash_radio_plug']={'out':list(RO),'cavities':{**{c:rp(_w(i),.3) for i,c in enumerate(('L/Y','Y','G/O','G/B'))},**{c:rp(_w(i),-.3) for i,c in enumerate(('B@wire_i_door_signal','G','R','W'))},
 'B/R':rp(_k(0),.3),'B/O':rp(_k(0),-.3),'B@wire_i_radio_ground':rp(_k(2),.3),'LG/B':rp(_k(4),-.3),'L/B':rp(_k(5),.3),'L/R':rp(_k(7),.3)}}
CAV['door_conduit']={'out':[0,1,0],'cavities':{'Y/G':[77.53,82.1,-20.6],'G':[77.27,82.1,-20.6]}}
CAV['door_speaker_connector']={'out':[0,1,0],'cavities':{'Y/G':[69.74,101.6,-42.26],'G':[69.74,101.6,-42.54]}}
def tail(conn,at,out,sets,gap=.012):
    """taped end of a plug's own wires: every strand gets a place in one tight round bundle"""
    o=nrm(a_(*out));x,y=frm(o,a_(1,0,0));K=[(f'{c}@{n}',W[n]['od']/2) for n in sets for c in W[n]['colors']];k=len(K);t=np.arange(k)*2*np.pi/k
    P=pack([r for _,r in K],np.c_[np.cos(t),np.sin(t)]*.3,gap);CAV[conn]={'out':list(o),'cavities':{q:list(a_(*at)+x*p[0]+y*p[1]) for (q,_),p in zip(K,P)}}
TAIL=dict(door_window_switch_connector=((0,141.5,-31.68),(0,.87,-.49)),mirror_switch_connector=((14.862,98.333,-13.52),(0,.06,-.998)),lock_module_plug=((49.9,60.69,-14.45),(0,0,1)))      # lock module at its place of module-final (nut in the firewall at x 50.3)
EX={'lock_module_plug':.8,'wire_x05_f':1.6,'wire_ground_joint':1.2,'wire_x07_f':1.6,'wire_x07_rear':1.2,'wire_x06_f':1.5,'wire_x06_i':.75,'wire_relay_plug':1.1,'wire_x05_i':.7,'mirror_switch_connector':2.4,'speaker_car_harness':.45}                                                              # how far a wire runs straight out of a plug, cm (2 elsewhere): here the bracket bolt is above
NOPUSH=('speaker_car_harness','door_conduit','door_speaker_connector','wire_ground_dash','wire_ground_console','dash_radio_plug')
# ================================================================ routes
Y_F,Z_F=80.4,-8.3                                                                          # front harness, along the crossbar tube (y 86, z -9, radius 1.9), between the cluster hood and the bracket
Y_D,Z_D=80.7,-11.7                                                                         # dash harness, under it
NODE={k:a_(*v) for k,v in dict(
 gf=(-62,49.8,-17.9),ba=(-61.2,45.5,-15.6),bb=(-58.7,38.5,-12.4),gr=(-62,54,-18),
 g0=(-62,64,-14.5),g1=(-56,79,-8.8),g2=(-40,Y_F,Z_F),g3=(-12,Y_F,Z_F),g3b=(13.5,Y_F,Z_F),g4=(20.5,Y_F,Z_F),ga=(36,80.1,-7.3),gl=(46.5,80.3,-8),gm=(51.8,Y_F,-7.8),g6=(58,80.3,-7.7),gn=(63.4,77.2,-9),J=(66,71,-13.5),
 fb=(63,66.6,-25.6),x2=(51.8,81,-12.6),
 kg=(20.6,84,-17.6),k1=(20.9,77.3,-10.6),k2=(22,79.5,-15.8),k4=(24.2,82.6,-16.6),k5=(26.6,85.6,-17),k3=(29,88.2,-17.0),
 h1=(66.8,68.5,-32),h2=(66.4,69.5,-41),b1=(64.95,92,-46.95),b2=(64.95,125,-46.95),b3=(64.95,150,-46.95),b4=(65.1,170.5,-46.78),s2=(66.9,174.6,-45.65),s2b=(68,178.5,-42.3),s3=(68,184,-37),s4=(67.8,188.6,-30),s5=(68.1,191.05,-24.4),
 hs=(66.5,73.2,-44.7),hq=(65,83,-46.7),
 e1=(67.6,66,-17.2),e2=(75.6,66,-17),p1=(-66.4,68.5,-17.8),p3=(-68,65.9,-16.6),p4=(-75.6,66,-17),pm=(-64.3,71,-13),
 xi=(43.1,80,-12.6),dq=(40.8,80.5,-10.5),dp=(30.6,80.5,-10.5),d1=(24,80.7,-11.2),dm=(15.5,Y_D,Z_D),d2=(5.5,Y_D,Z_D),d3=(-9,Y_D,Z_D),d4=(-20.5,Y_D,Z_D),d5=(-52,Y_D,Z_D),d6=(-65.4,79.8,-16.6),
 c1=(5,84.4,-13.3),c2=(4.8,91.5,-11.6),r1=(3.6,99.2,-8.7),m1=(6.4,79.8,-15.6),
 q1=(-9.6,78.6,-15.5),q2=(-8.6,77.6,-28),q3=(-7.3,73.4,-36.6),
 l1=(54.4,81.8,-24.4),lm=(51.8,81.8,-23.6),l2=(48.9,81.2,-21.2),l3=(43.2,79.8,-17.8),n1=(51.6,84.4,-22.4),n2=(50.4,87.6,-18),n3=(50,88.4,-13.6),
 t1=(13.6,77.3,-11),t2=(13.2,78.4,-25),t3=(9.6,82,-35.2),t4=(8.2,92,-36.5),t5=(5.6,108,-36.4),t6=(5,124,-36.3),t7=(4.9,137,-36),t8=(4.3,145,-34),t9=(1.4,146,-33.6),
 v1=(48,74,-7.5),v0=(46.8,63.4,-9.6),v2=(47.8,62.9,-12.6),u1=(15,85.5,-13.4),u2=(14.6,91.5,-15.6),u3=(14.7,96.4,-16.8),
 o1=(68.8,202.4,-22.2),o2=(66.2,204.6,-23.4),o2b=(61,204.6,-23.4),o3=(55.55,204.6,-23.4),o3b=(52.3,205.2,-21.6),o4=(46,206,-17.4),o5=(3,206.3,-16.9),o5b=(-1.5,206.1,-16.45),o6=(-4.4,206.2,-16.35)).items()}
C_='c2 c1 d2'.split();LX='d1 dp dq xi'.split();TN='t9 t8 t7 t6 t5 t4 t3 t2 t1 g3b';MI='u3 u2 u1 dm'
WAY={'wire_f_feed':'bb ba gf gr g0 g1 g2 g3 g4 g5 gm g6 gn J fb','wire_f_room_feed':'bb ba gf gr g0 g1 g2 g3 g4 g5 gm g6 gn J fb','wire_f_key_feed':'bb ba gf gr g0 g1 g2 g3 g4 k1 k2 k4 k5 k3','wire_f_key':'k3 k5 k4 k2 k1 g4 g5 gm g6 gn J fb',
 'wire_f_audio':'fb J gn g6 gm x2','wire_f_radio_battery':'fb J gn g6 gm x2','wire_f_radio_key':'fb J gn g6 gm x2',
 'wire_f_rear_signal':'x2 gm g6 gn J h1 h2 hs hq b1 b2 b3 b4 s2 s2b s3 s4 s5','wire_f_rear_power':'x2 gm g6 gn J h1 h2 hs hq b1 b2 b3 b4 s2 s2b s3 s4 s5','wire_f_rear_ground':'x2 gm g6 gn J h1 h2 hs hq b1 b2 b3 b4 s2 s2b s3 s4 s5',
 'wire_f_door_left':'x2 gm g6 gn J e1 e2','wire_f_door_right':'p1 p3 p4',
 'wire_i_relay_feed':'l2 l1','wire_i_amp_power':'l1 l2 l3 xi dq dp d1 d2 m1','wire_i_rear_power':'','wire_i_turn_on':'r1 c2 c1 d2 d1 dp dq xi l3 l2 l1','wire_i_relay_ground':'l1 lm n1 n2 n3',
 'wire_i_radio_battery':'xi dq dp d1 d2 c1 c2 r1','wire_i_radio_key':'xi dq dp d1 d2 c1 c2 r1','wire_i_radio_ground':'r1 c2 c1 d2 d3 q1 q2 q3','wire_i_rear_ground':'xi dq dp d1 d2 d3 q1 q2 q3',
 'wire_f_window_feed':'k3 k5 k4 k2 k1 g4 ga gl gm g6 gn J fb','wire_f_window_power':'fb J gn g6 gm gl ga g4 g3b '+' '.join(TN.split()[-2::-1]),'wire_f_window_ground':TN+' g4 k1 kg',
 'wire_f_window_left':TN+' g4 ga gl gm g6 gn J e1 e2','wire_f_window_right':TN+' g3 g2 g1 pm p3 p4',
 'wire_f_lock_power':'fb J gn g6 gm gl v1 v0 v2','wire_f_lock_left':'v2 v0 v1 gl gm g6 gn J e1 e2','wire_f_lock_signal':'v2 v0 v1 gl gm g6 gn J e1 e2','wire_f_lock_ground':'v2 v0 v1 gl ga g4 k1 kg',
 'wire_f_lock_right':'v2 v0 v1 gl ga g4 g3b g3 g2 g1 pm p3 p4','wire_f_lock_signal_right':'v2 v0 v1 gl ga g4 g3b g3 g2 g1 pm p3 p4','wire_f_key_ground_right':'p4 p3 pm g1 g2 g3 g3b g4 k1 kg',
 'wire_f_mirror_left':'x2 gm g6 gn J e1 e2','wire_f_mirror_right':'p3 p4','wire_f_mirror_common':'x2 gm gl ga g4 g3b g3 g2 g1 pm p3 p4',
 'wire_i_mirror_power':'d1 dm u1 u2 u3','wire_i_mirror_ground':'dq dp d1 dm u1 u2 u3','wire_i_mirror_left':MI+' d1 dp dq xi','wire_i_mirror_right':MI+' d2 d3 d4 d5 d6',
 'wire_i_rear_signal':'r1 c2 c1 d2 d1 dp dq xi','wire_i_door_signal':'r1 c2 c1 m1','wire_i_door_left':'m1 d2 d1 dp dq xi','wire_i_door_right':'m1 d2 d3 d4 d5 d6',
 'wire_r_signal':'o1 o2 o2b o3 o3b o4 o5 o5b o6','wire_r_power':'o1 o2 o2b o3 o3b o4 o5 o5b o6','wire_r_ground':'o1 o2 o2b o3 o3b o4 o5 o5b o6','wire_d_speaker':''}
def via(w):
    """stage 1 routes run through the new branch points as well"""
    w=w.split()
    for a,b,m in(('g3','g4',['g3b']),('g4','g5',['ga']),('d1','d2',['dm']),('l1','l2',['lm'])):
        for p,q,k in((a,b,m),(b,a,m[::-1])):
            for i in range(len(w)-1):
                if (w[i],w[i+1])==(p,q):w[i+1:i+1]=k;break
    for i,x in enumerate(w):
        if x=='g5':w[i]='gl'
    return w
WAY={k:via(v) for k,v in WAY.items()}
FREE={'wire_f_mirror_right':[(-67.2,72.4,-20.6),(-67.6,69.4,-18.6)],'wire_i_mirror_ground':[(47.4,86.6,-15.8),(44.4,83.4,-15.8),(43,80.6,-14.4)],'wire_i_relay_feed':[(42.8,81.4,-15.2),(44,81.2,-17)],'wire_i_rear_power':[(44.8,81.3,-19.8),(43.9,81.5,-17.2),(42.8,81.8,-15.2)],

 'wire_d_speaker':[(77.4,91.5,-20.6),(77.2,93.3,-20.6),(75.9,97.2,-21.6),(75.7,98.5,-26),(75.6,99.5,-33),(75.4,101.5,-40.6),(73.2,105,-42.6),(69.8,104.9,-42.4)]}
SIG={'wire_d_speaker':1.5,'wire_i_rear_power':1.8,'wire_i_relay_ground':1.8,'wire_i_mirror_ground':2.2,'wire_f_window_ground':1.7,'wire_f_lock_ground':2.0,'wire_i_relay_feed':2.4,'wire_r_signal':3.8,'wire_r_power':3.8,'wire_r_ground':3.8}            # how round the corners get, cm
SIG0=3.1
# starts as a splice on that wire: (wire, strand, this far from its first end or the nearest place to this point, direction along it)
SPL={'wire_i_rear_power':('wire_i_amp_power',0,5.6,1),'wire_f_mirror_common':('wire_f_mirror_left',2,2.9,1),'wire_i_mirror_power':('wire_i_radio_key',0,(23,80.7,-11.7),1),'wire_i_mirror_ground':('wire_i_relay_ground',0,(50.2,88,-15.4),-1)}
REV={'wire_i_mirror_ground'}                                                             # drawn from its second end (the splice) to its first
ENDS_={}
for n,w in W.items():
    f,t=w['from'],w['to'];f={'wire_x10 through door_grommet':'door_conduit','cluster_switch':'wire_x03'}.get(f,f);t={'cluster_switch':'wire_x03'}.get(t,t)
    ENDS_[n]=(None if n in SPL else f,f if n in REV else t)
for k,(p,o) in TAIL.items():tail(k,p,o,[n for n in W if k in(W[n]['from'],W[n]['to'])])
def cavof(conn,wire,code):
    c=CAV[conn]['cavities'];k=f'{code}@{wire}'
    return a_(*c[k]) if k in c else a_(*c[code]) if code in c else None
# ================================================================ units: one wire object = one cable or one wire
U={}
for n,w in W.items():
    cs=list(w['colors']);r=[w['od']/2]*len(cs);sh=w.get('shield')
    if sh:cs.append(sh);r.append(DRAIN/2)
    if len(cs)>1:
        k=len(cs);t0=np.arange(k)*2*np.pi/k;O=pack(r,np.c_[np.cos(t0),np.sin(t0)]*.3,.012 if sh else GAP);R=max(np.linalg.norm(O,axis=1)+r)+(.035 if sh else 0)
        c=(O.max(0)+O.min(0))/2*0;O=O-c
    else:O=np.zeros((1,2));R=r[0]
    U[n]=dict(cs=cs,r=r,O=O,R=R,sh=sh)
# frames of the stretches
adj={}
for n,wy in WAY.items():
    for p,q in zip(wy,wy[1:]):
        e=tuple(sorted((p,q)));adj.setdefault(e,[]).append(n)
EF={};SLOT={}
def edges_of(node):return [e for e in adj if node in e]
def solve_slots():
    todo=set(adj)
    for root in(('g3b','g4'),('d1','dm'),('o4','o5'),('p1','p3')):
        root=tuple(sorted(root));Q=[(root,None,None)];
        while Q:
            e,par,nd=Q.pop(0)
            if e not in todo:continue
            todo.discard(e);t=nrm(NODE[e[1]]-NODE[e[0]]);us=adj[e]
            if par is None:x,y=frm(t,a_(0,0,1))
            else:
                tp=nrm(NODE[par[1]]-NODE[par[0]]);s=1 if (par[1]==nd)==(e[0]==nd) else -1;ax=np.cross(tp*s,t);c=np.dot(tp*s,t);sn=np.linalg.norm(ax)
                q=Matrix.Rotation(math.atan2(sn,c),3,V(ax if sn>1e-6 else (0,0,1)));rot_=lambda v:np.array(q@V(v));x,y=frm(t,rot_(EF[par][0]))
            EF[e]=(x,y);p0=[]
            for u in us:
                if par and u in SLOT[par]:
                    v=rot_(SLOT[par][u]);p0.append([v.dot(x),v.dot(y)])
                else:
                    wy=WAY[u];i=wy.index(e[0]);j=wy.index(e[1]);v=a_(0,0,0)
                    for a,b in((i,j),(j,i)):
                        k=a+(a-b);pt=NODE[wy[k]] if 0<=k<len(wy) else None
                        if pt is None:
                            cn=ENDS_[u][0 if k<0 else 1];pt=np.mean([c for c in(cavof(cn,u,q_) for q_ in U[u]['cs']) if c is not None],axis=0) if cn else NODE[wy[a]]
                        v=v+(pt-NODE[wy[a]])*(1 if a in(i,j) else 0)
                    p=a_(v.dot(x),v.dot(y));p0.append(p/max(1,np.linalg.norm(p))*(1.0 if par else .6))
            P=pack([U[u]['R'] for u in us],p0,GAP);SLOT[e]={u:x*P[i][0]+y*P[i][1] for i,u in enumerate(us)}
            for m in e:
                for f in edges_of(m):
                    if f in todo:Q.append((f,e,m))
    assert not todo,todo
solve_slots()
# ================================================================ middle lines
def resample(p,ds):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n=max(8,int(round(L[-1]/ds)));s=np.linspace(0,L[-1],n+1);return np.stack([np.interp(s,L,p[:,k]) for k in range(3)],1)
def smooth(p,sig,keep=(1.2,1.2)):
    n=len(p);s=np.arange(n)*DS;L=s[-1];k=np.clip((s-keep[0])/2.5,0,1)*np.clip((L-s-keep[1])/2.5,0,1)*.45;it=int(sig**2/(2*.45*DS**2));p=p.copy()
    for _ in range(it):p[1:-1]+=k[1:-1,None]*((p[2:]+p[:-2])/2-p[1:-1])
    return p
def endmean(n,e):
    cn=ENDS_[n][e];u=U[n];pts=[];o=nrm(a_(*CAV[cn]['out']))
    for c in u['cs']:
        q=cavof(cn,n,c);pts.append(None if q is None else q-(0 if cn in NOPUSH else .3)*o)
    real=[q for q,c in zip(pts,u['cs']) if q is not None and c!=u['sh']] ;return np.mean(real,axis=0),o,pts
def line_of(n):
    wy=WAY[n];pts=[]
    if n in SPL:
        h,hk,d,st=SPL[n];P=U[h]['C'];i=int(d/DS) if np.isscalar(d) else int(np.linalg.norm(P-a_(*d),axis=1).argmin());U[n]['spl']=(h,hk,i,st);pts=[P[i],P[i+5*st],P[i+10*st]+a_(0,0,.02)]
    else:m,o,_=endmean(n,0);pts=[m,m+o*EX.get(ENDS_[n][0],2.0)]
    if n in FREE:pts+=[a_(*p) for p in FREE[n]]
    prev=None;L=[]
    for p,q in zip(wy,wy[1:]):
        o=SLOT[tuple(sorted((p,q)))][n];a,b=NODE[p]+o,NODE[q]+o;pts+=[a+(b-a)*.12,a+(b-a)*.88] if n!='wire_i_mirror_power' or p!='d1' else [a+(b-a)*.88]
    if len(wy)==1:pts.append(NODE[wy[0]])
    m,o,_=endmean(n,1);pts+=[m+o*EX.get(ENDS_[n][1],2.0),m];p=smooth(resample(np.array(pts),DS),SIG.get(n,SIG0),(1.3 if n in SPL else .7 if EX.get(ENDS_[n][0],2)<1 else 1.6,.7 if EX.get(ENDS_[n][1],2)<1 else 1.6));return resample(p,DS)
for n in sorted(W,key=lambda n:n in SPL):U[n]['C']=line_of(n)
# ================================================================ colours round their middle line
def tangents(p):t=np.gradient(p,axis=0);return nrm(t)
def transport(p,x0=None):
    t=tangents(p);X=np.zeros_like(p);x=np.cross(t[0],a_(.31,.52,.79)) if x0 is None else x0
    for i in range(len(p)):x=nrm(x-t[i]*x.dot(t[i]));X[i]=x
    return X,np.cross(t,X),t
JL=5.0;ST=[]                                                                              # strands
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
for n,u in U.items():
    C=u['C'];N=len(C);s=np.arange(N)*np.linalg.norm(C[1]-C[0]);L=s[-1];u['s']=s;X,Y_,T_=transport(C);k=len(u['cs']);u['j']=None
    off=np.zeros((k,N,3));act=[[0,N-1] for _ in range(k)]
    if k>1:
        ph=[];E=[]
        for e in(0,1):
            m,o,pts=endmean(n,e);i=0 if e==0 else N-1;q=[None if p is None else a_((p-m).dot(X[i]),(p-m).dot(Y_[i])) for p in pts];best=None
            for a in np.linspace(0,2*np.pi,72,endpoint=False):
                R=a_([math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]);c=sum(nrm(R@u['O'][j]).dot(q[j]) for j in range(k) if q[j] is not None and np.linalg.norm(u['O'][j])>.02)
                if best is None or c>best[0]:best=(c,a)
            ph.append(best[1]);E.append(q)
        d=(ph[1]-ph[0]+np.pi)%(2*np.pi)-np.pi;an=ph[0]+d*ss((s-JL)/max(1,L-2*JL))
        jl=min(JL,L*.32);fan=[ss((jl-s)/(jl-1.2)),ss((jl-(L-s))/(jl-1.2))]
        if not u['sh']:fan=[ss((3-s)/2),ss((3-(L-s))/2)]
        for j in range(k):
            o2=u['O'][j];px=np.cos(an)*o2[0]-np.sin(an)*o2[1];py=np.sin(an)*o2[0]+np.cos(an)*o2[1];base=np.stack([px,py],1)
            for e in(0,1):
                q=E[e][j]
                if q is not None:base=base*(1-fan[e][:,None])+q[None]*fan[e][:,None]
                elif e==0:act[j][0]=int((jl+.8)/DS)
                else:act[j][1]=N-1-int((jl+.8)/DS)
            off[j]=X*base[:,:1]+Y_*base[:,1:]
        if u['sh']:u['j']=(int(jl/DS),N-1-int(jl/DS))
        if n=='wire_i_door_left':act[k-1][0]=int(1.6/DS)                                   # its shield is joined to the signal shield just before the plug
    P0=C[None]+off
    if u['sh']:                                                                            # soften the fan-outs
        f=np.maximum(ss((jl-.3-s)/1.2),ss((jl-.3-(L-s))/1.2))[:,None]
        for j in range(k):P0[j]=P0[j]*(1-f)+smooth(P0[j],1.0,(.9,.9))*f
    u['off']=off;u['act']=act;u['P0']=P0;u['D']=np.zeros_like(u['P0'])
# ================================================================ neighbours
def neighbours():
    f=OUT+'nb.pkl'
    if not os.path.exists(f):raise SystemExit('run nb.py first')
    import nb as NB;nb=pickle.load(open('/root/w/n/nb.pkl','rb'));nb.update({k:v for k,v in pickle.load(open(f,'rb')).items() if k.startswith('door_') and not k.startswith(('door_pillar','door_window_switch'))});g=A_+'x_wiring_parts.blend'
    if os.path.exists(g):
        with bpy.data.libraries.load(g) as (s,d):d.objects=list(s.objects)
        for o in d.objects:
            if o and o.type=='MESH':
                bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        for o in d.objects:
            if o and o.type=='MESH':nb[o.name]=NB.tris(o);bpy.data.objects.remove(o)
    return nb
sys.path.insert(0,OUT);NBS=neighbours()
for _k in('trim_scuff_plate','trim_carpet'):                                                 # a free lane under the scuff plate (cabin thread): its two clip pads and two carpet tabs give way
    _v,_t=NBS[_k];_l,_h=_v[_t].min(1),_v[_t].max(1);NBS[_k]=(_v,_t[~((_h[:,0]>63.9)&(_l[:,0]<66.2)&(_h[:,1]>84)&(_l[:,1]<173)&(_l[:,2]<-46.85)&(_h[:,2]>-47.6)|(_k=='trim_scuff_plate')&(_h[:,0]>63.9)&(_l[:,0]<67.5)&(_h[:,1]>165)&(_l[:,2]<-46.2))])
SHS=[a_(55.55,204.9,-23.1),a_(66.18,203.9,-23.2),a_(68.45,191.05,-24.9)]                     # openings (rear body thread): shelf's side wall, side wall below the belt retractor, pillar behind the seaming welt
for _k,SH in[(k,h) for k in('rear_bulkhead','rear_quarter_inner_left') for h in SHS]:
    _v,_t=NBS[_k];_a,_b,_c=(_v[_t[:,i]] for i in range(3));_w=np.random.default_rng(0).dirichlet((1,1,1),60)
    _m=np.min([np.linalg.norm(_a*w[0]+_b*w[1]+_c*w[2]-SH,axis=1) for w in np.r_[_w,np.eye(3)]],axis=0)<1.5;NBS[_k]=(_v,_t[~_m])
SKIP=('door_grommet','cluster_old')
def tree(keys):
    vs=[];ts=[];b=0;own=[]
    for k in keys:
        v,t=NBS[k];vs.append(v);ts.append(t+b);b+=len(v);own+=[k]*len(t)
    return BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(ts).tolist()),own
ALLP=np.concatenate([u['P0'].reshape(-1,3) for u in U.values()]);KT=cKDTree(ALLP)
near=[k for k,(v,t) in NBS.items() if not k.startswith(SKIP) and len(t) and KT.query(v[t].mean(1),distance_upper_bound=6)[0].min()<6]
BV,OWN=tree(near)
# ================================================================ push apart
R_=[];OW=[];SI=[];off_=0;IDX=[]
for ui,(n,u) in enumerate(U.items()):
    N=len(u['C']);ja,jb=u['j'] or (N,-1)
    for k in range(len(u['cs'])):
        i=np.arange(N);inact=(i<u['act'][k][0])|(i>u['act'][k][1]);inj=(i>=ja)&(i<=jb);IDX.append((n,k));R_.append(np.where(inact,-9,np.where(inj,-9 if k else u['R'],u['r'][k])));OW.append(np.full(N,len(IDX)-1));SI.append(i)
OW=np.concatenate(OW);R_=np.concatenate(R_);SI=np.concatenate(SI);UID=np.array([list(U).index(IDX[o][0]) for o in OW])
def gather():
    P=[];T=[]
    for n,u in U.items():
        Q=u['P0']+u['D'];ja,jb=u['j'] or (1,0)
        for k in range(len(Q)):
            q=Q[k].copy()
            if k==0 and u['j']:q[ja:jb+1]=(u['C']+u['D'][0])[ja:jb+1]
            P.append(q);T.append(tangents(Q[k]))
    return np.concatenate(P),np.concatenate(T)
def pairs(P,T,rad):
    ok=np.where(R_>0)[0];pr=cKDTree(P[ok]).query_pairs(rad,output_type='ndarray');i,j=ok[pr[:,0]],ok[pr[:,1]];m=OW[i]!=OW[j];i,j=i[m],j[m]
    d=P[i]-P[j];a=(d*T[j]).sum(1);d-=np.clip(a,-DS*.6,DS*.6)[:,None]*T[j];L=np.linalg.norm(d,axis=1);return i,j,d,L
SPQ=[(IDX.index((n,0)),IDX.index((v[0],v[1]))) for n,v in SPL.items()]
def excluded(i,j):
    """pairs that are meant to touch: the splice, the two shields in one cavity"""
    m=np.zeros(len(i),bool);k=int(3.0/DS)
    for x,y in((i,j),(j,i)):
        for a,b in SPQ:m|=(OW[x]==a)&(OW[y]==b)&(SI[x]<k)
        q=IDX.index(('wire_i_door_left',2));w=IDX.index(('wire_i_door_signal',4));m|=(OW[x]==q)&(OW[y]==w)&(SI[x]<int(3.8/DS))
    return m
NE=np.concatenate([np.minimum(np.arange(len(U[n]['C'])),np.arange(len(U[n]['C']))[::-1])<5.5/DS for n,k in IDX])                  # in a fan-out: a little more room
fast='fast' in sys.argv;IT=100 if fast else 500
slices=[];b=0
for n,u in U.items():
    for k in range(len(u['cs'])):N=len(u['C']);slices.append(slice(b,b+N));b+=N
for it in range(IT):
    P,T=gather();i,j,d,L=pairs(P,T,.95);need=R_[i]+R_[j]+GAP+.05*(NE[i]&NE[j]);m=(L<need)&~excluded(i,j);i,j,d,L,need=i[m],j[m],d[m],L[m],need[m]
    push=np.zeros_like(P);cnt=np.zeros(len(P))
    if len(i):
        f=d/np.maximum(L,1e-4)[:,None]*(need-L)[:,None]*.5;np.add.at(push,i,f);np.add.at(push,j,-f);np.add.at(cnt,i,1);np.add.at(cnt,j,1);push/=np.maximum(1,cnt)[:,None]**.6
    if it%4==0:
        nbp=np.zeros_like(P);far=np.zeros(len(P))
        for q in np.where(R_>0)[0]:
            h=BV.find_nearest(V(P[q]),float(R_[q])+.25)
            if h[0] is not None:
                e=P[q]-np.array(h[0]);l=np.linalg.norm(e);g=R_[q]+.12-l
                if g>0 and l>1e-4:nbp[q]=e/l*g*.6
    push+=nbp;b=0;worst=(need-L).max() if len(i) else 0
    for (n,k),sl in zip(IDX,slices):
        u=U[n];u.setdefault('dp',np.zeros_like(u['D']))[k]=push[sl]
    for n,u in U.items():
        D=u['D'];dp=u['dp'];N=D.shape[1];s=u['s'];L_=s[-1]
        if u['j']:
            ja,jb=u['j'];dp[:,ja:jb+1]=dp[0,ja:jb+1][None]
        w=np.clip((s-.9)/1.2,0,1)*np.clip((L_-s-.9)/1.2,0,1) if n not in SPL else np.clip((L_-s-.6)/1.2,0,1)
        D+=dp*1.25*np.clip(w*4,0,1)[None,:,None]
        for _ in range(3 if it<IT*.6 else 1):
            D[:,1:-1]+=.5*((D[:,2:]+D[:,:-2])/2-D[:,1:-1])*np.minimum(1,w)[None,1:-1,None]
            if u['j']:D[:,ja:jb+1]=D[:,ja:jb+1].mean(0)[None]
        D*=np.where(w<1,w*.2+.8,1)[None,:,None]
        if n in SPL:
            h,hk,i0,st=u['spl'];hd=U[h]['D'][hk]+U[h]['P0'][hk];c=8
            tgt=hd[i0+st*np.arange(c)]-u['C'][:c];wt=ss((c-np.arange(c))/3.)[:,None];D[0,:c]=tgt*wt+D[0,:c]*(1-wt)
    if it%40==0 or it==IT-1:print('push',it,'worst overlap of the wanted gap',round(float(worst),3),'pairs',len(i),flush=True)
# ================================================================ finished lines
def taubin(p,it,keep=5):
    p=p.copy();N=len(p);w=np.clip((np.arange(N)-keep+1)/4,0,1)*np.clip((N-np.arange(N)-keep)/4,0,1)
    for _ in range(it):
        for f in(.5,-.51):p[1:-1]+=f*w[1:-1,None]*((p[2:]+p[:-2])/2-p[1:-1])
    return p
for n,u in U.items():
    u['Q']=np.stack([taubin(p,12) for p in u['P0']+u['D']]);u['CC']=u['C']+u['D'][0] if u['j'] else u['Q'][0]
    if u['j']:
        ja,jb=u['j'];cc=u['CC'].copy();cc[:ja]=0;u['CJ']=taubin(u['CC'][ja:jb+1],12,2)
for a in U.values():
    for k in('dp',):a.pop(k,None)
pickle.dump(dict(U=U,REV=REV,W=W,TAIL=TAIL,GAP=GAP,DS=DS,CAV=CAV,ENDS=ENDS_,NODE=NODE,G=dict(X3=X3+X3V*.6,X3D=X3D,X3L=X3L,GR=GR,E3=E3)),open(OUT+'solve.pkl','wb'))
import build_wires
build_wires.run(U,CAV,ENDS_,NODE,NBS,dict(X3=X3+X3V*.6,X3D=X3D,X3L=X3L,GR=GR,E3=E3),REV,W,TAIL)
