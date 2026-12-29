"""Cabin (r2): places and ways of every starting, charging and light wire between the firewall grommets (y 54) and connector X-07 -> lines.json
Run: python3 nbs.py; python3 w/theirs.py; python3 x_cabin_parts.py; python3 x_cabin_routes.py [rounds | clips = only covers and clips]; python3 x_cabin.py
Move something = change one line of NODE. cm, final car axes."""
import bpy,sys,json,pickle,numpy as np
sys.path.insert(0,'/root/pl/r1');import solve as S
P_='/root/pl/z4/';R2=P_+'r4/';W={**json.load(open(P_+'power.json')),**json.load(open(P_+'lights.json'))};X=json.load(open(P_+'cross.json'));CAV=json.load(open(R2+'cavities.json'))
# ================================================================ PLACES
NODE=dict(
 PG=(-62,58,-18),P1=(-62,61,-18),P2=(-61.4,69,-18),P3=(-58,78.8,-13.4),P3b=(-54.9,82.4,-9.7),P4=(-51.2,82.6,-6.5),T1=(-44,82,-5.9),TJ=(15.5,82,-5.9),TK=(22,82,-5.9),TB=(42.6,82,-5.9),T2=(50,82.25,-5.7),T3=(56.6,82.1,-6.2),T4=(60.4,82.2,-7.7),   # front harness: passenger's grommet, along the front of the crossbar
 X6=(-65.2,68.5,-18.5),X1=(53,83.2,-4.6),
 M=(63.1,82.2,-10.6),D1=(63.3,80.3,-13.8),D2=(66.5,75.6,-16.4),O1=(68.15,70.5,-17.1),O2=(66.6,67.3,-20.8),F1=(66.2,66.4,-23.6),F2=(64.9,66.,-26.8),F3=(64.7,66.4,-30.5),         # driver's side: M = where all bundles meet; O = round the front of the finished harness, over the top edge of trim_front_side; down to the fuse block
 HPa=(67.4,68.5,-22.4),HP=(67.5,70.3,-24.8),HP2=(67.5,70.3,-23.6),HP3=(67.45,70.2,-28.),E1=(63,81.4,-7.2),
 DG=(65.6,58,-7.6),DG1=(65.6,61,-7.6),DG2=(67.2,64.4,-6.3),GB=(65.7,77.9,-14.6),GA=(67.4,74,-12.3),G2=(67.7,69,-9.6),I1=(62.8,61.2,-3.8),I2=(65.1,64.4,-6.2),
 S1=(64.6,68.3,-36.3),S2=(64.4,72.6,-42.2),S3=(64,77.4,-45.4),S3b=(63.8,82.5,-46.4),S4=(63.88,92,-46.76),S5=(63.88,167,-46.78),S6=(64.45,171.6,-46.68),S6b=(64.8,173,-46.2),S6c=(65.1,174.4,-45.35),S7=(65.35,176,-43.85),S8=(65.7,178.5,-40.8),S8b=(66.25,182.5,-35.7),S9=(66.75,187,-29.9),S9b=(67.2,189.,-27.),S10=(67.47,190.1,-25.55),S11=(67.7,191.05,-24.9),      # last fit of S4 to S11: ../shift5.py, then ../shift6.py (the final way through the pillar hole). sill: beside the carpet edge under the scuff plate, inboard of the finished harness; behind the quarter trim; pillar hole; X-07 outside the side wall
 L4=(61.9,85.1,-12.5),L3=(58.2,86.5,-12.9),L2b=(56,86.6,-12.92),L2=(53.8,86.7,-12.95),L1=(49.2,86.8,-13.2),K2=(46,87.7,-13.5),K1=(43,89.3,-14.2),K0=(40,88.6,-16.8),KA=(35.8,88.1,-18.8),KB=(32.4,88.5,-19),KC=(31.3,90,-17.9),KD=(31.5,90.7,-15.2),KE=(33.6,88.4,-16.3),    # under the crossbar to the steering column; KA to KC under the column to the ignition switch
 BK=(43.1,83.05,-8.75),B2=(42.5,79.2,-9.75),B1=(42.05,76.7,-10.95),SG=(43.7,84.7,-11.8),                                                      # brake light switch, and ground of the light lever up to the front harness
 JA=(18.4,82.5,-8),JB=(20.6,83.3,-11.4),JC=(22.4,85.6,-15),JD=(21.9,88.5,-18.6),                                                              # ground connector JC-02 on the crossbar
 FL=(53,88.5,-11.3),FR1=(61.8,87,-15.3),XF=(51.6,85.2,-13.4),
 CP1=(40.6,86.7,2.2),CP2=(46.3,86,-1.2),C1=(51.6,86.4,-2.1),C2=(56,89.6,-3.8),C3=(56.7,90.2,-8.6),                                            # instrument cluster, between flasher and X-04
 H0=(-67.4,77.8,-18.5),H1=(-63,84.8,-14.9),H2=(-59.6,88.8,-10.9),H3=(-54,87.2,-6),H4=(-47,85.6,-6.6),H5=(-3.2,85.6,-6.6),hz1=(-.9,90.6,-2.2),hz2=(-.9,97,1.7),H6=(1.4,85.6,-6.6),G1=(44.5,85.8,-6.55),G5=(48,88,-6.9),G6=(49.1,90.2,-9.2),G7=(49.4,90.1,-11.9),    # hazard light switch and its ground, on top of the crossbar
 Y1=(43.2,84,-13.2),Y2=(43.9,86,-13.7),FS1=(57.4,90.6,-13),FS2=(62.3,94.6,-11.2),FS3=(60.9,97.3,-8.3),                                          # fog light switch
)
# ================================================================ strands
G=lambda g,n:('at','grommet:'+g,(X[g]['at'][n][0],54.,X[g]['at'][n][1]),(0,1,0))
STR=[]
def s(w,c,a,b,way,**k):STR.append(dict(w=w,c=c,od=W[w]['od'],a=a,b=b,way=way,**k))
sp=lambda w,i,near,d=1:('splice',(w,i),NODE[near] if isinstance(near,str) else near,d)
ga=dict(exa=6.2);gb=dict(exb=6.2);rv=lambda w:' '.join(w.split()[::-1])
IN='PG P1 P2 P3 P3b P4 T1 TJ TK TB T2 T3 T4 M ';OUTP=rv(IN)+' ';DN='M D1 D2 O1 O2 F1 ';LO='M L4 L3 L2b L2 L1 ';DR_='GB GA G2 DG2 DG1 DG';SL='F3 S1 S2 S3 S3b S4 S5 S6 S6b S6c S7 S8 S8b S9 S9b S10 S11';UP=rv(DN)+' ';RI=rv(LO)+' '
j=lambda *a:' '.join(q for i,q in enumerate(' '.join(a).split()) if i==0 or q!=' '.join(a).split()[i-1])
FB='wire_fuse_block:'
# --- power
for c in('GY','GY/R'):s('pwr_alt_control_f',c,G('passenger','pwr_alt_control_f@'+c),'pwr_x04_f:'+c,'PG P1 P2 P3 P3b P4 T1 TJ TK TB T2 X1',**ga)
s('pwr_alt_control_em','GY','pwr_x04_em:GY','pwr_pcm_plug:GY','E1 D1 D2 O1 O2 F1 F2',exa=1.1);s('pwr_alt_control_em','GY/R','pwr_x04_em:GY/R','pwr_pcm_plug:GY/R','E1 D1 D2 O1 O2 F1',exa=1.1)
s('pwr_charge_lamp_em','BR/R','pwr_pcm_plug:BR/R','pwr_x04_em:BR/R','F1 O2 O1 D2 D1 E1',exb=1.1);s('pwr_charge_lamp_f','BR/R','pwr_x04_f:BR/R','cluster_plug_2:BR/R','X1 C1 CP2 CP1',exa=1.2,exb=1.8)
s('pwr_start_key','W/B','wire_x03:W/B','pwr_interlock_plug:W/B',j('KC KB KA K0 K1 K2',RI,'M D1 GB GA G2 DG2 I2 I1'),exa=.8,exb=.9)
s('pwr_start_sense','W/B',sp('pwr_start_key',0,(63.4,81.4,-11.8)),FB+'W/B@pwr_start_sense','D2 O1 O2 HPa HP3',exb=.3,kb=.05)
s('pwr_start_cluster','V',FB+'V@pwr_start_cluster','cluster_plug_1:V',j('O2 O1 D2 D1 M L4 L3 L2b C3 C2 C1 CP2'),exb=1.8)
s('pwr_start_f','B/R','pwr_interlock_plug:B/R',G('passenger','pwr_start_f'),j('I1 I2 DG2 G2 GA GB D1',OUTP),exa=.9,**gb)
# --- headlights
s('lamp_head_switch','R/Y',G('passenger','lamp_head_switch'),'lamp_column_plug:R/Y@lamp_head_switch',j(IN,LO,'K2 K1'),exb=1.2,**ga)
s('lamp_head_switch','R/Y',sp('lamp_head_switch',0,(43.6,89.3,-14.1)),'lamp_column_plug:R/Y@lamp_head_switch#2','',exb=1.,sig=1.)
s('lamp_head_power','B/L',G('passenger','lamp_head_power'),FB+'B/L@lamp_head_power',j(IN,'M D1 D2 O1 O2 HPa HP'),exb=.3,kb=.05,**ga)
s('lamp_head_power','B/L',sp('lamp_head_power',0,(66.6,67.4,-21.2)),FB+'B/L@lamp_head_power#2','HP2',exb=.3,kb=.05,sig=1.)
s('lamp_head_left','R/Y',FB+'R/Y@lamp_head_left',G('driver','lamp_head_left'),'O2 O1 GA G2 DG2 DG1 DG',**gb)
s('lamp_head_right','G',FB+'G@lamp_head_right',G('passenger','lamp_head_right'),j('O2 O1 D2 D1',OUTP),**gb)
s('lamp_high_return','W','lamp_column_plug:W',G('driver','lamp_high_return'),j('K1 K2',RI,'M D1',DR_),exa=1.2,**gb)
s('lamp_high_return','W',sp('lamp_high_return',0,(59.8,86.1,-12.8)),G('passenger','lamp_high_return'),OUTP,**gb)
s('lamp_high_sign_feed','G',sp('lamp_head_right',0,(63.45,80.6,-12.9)),'cluster_plug_1:G','L4 L3 L2b C3 C2 C1 CP2',exb=1.8)
s('lamp_high_sign_return','W',sp('lamp_high_return',0,(51.5,86.8,-13.1)),'cluster_plug_1:W','L2 L2b C3 C2 C1 CP2',exb=1.8)
s('lamp_switch_ground','B','lamp_column_plug:B','wire_ground_joint:B@lamp_switch_ground','K1 K2 SG BK TB TK JA JB JC JD',exa=1.2,exb=.9)
s('lamp_tns_switch','LG',G('passenger','lamp_tns_switch'),'lamp_column_plug:LG',j(IN,LO,'K2 K1'),exb=1.2,**ga)
s('lamp_tail_power','Y/G',G('passenger','lamp_tail_power'),FB+'Y/G@lamp_tail_power',j(IN,DN),**ga)
s('lamp_park_left','R/B',FB+'R/B@lamp_park_left',G('driver','lamp_park_left'),'F1 O2 O1 GA G2 DG2 DG1 DG',**gb)
s('lamp_park_right','R/B',sp('lamp_park_left',0,(66.8,67.8,-20.2)),G('passenger','lamp_park_right'),j('O1 D2 D1',OUTP),**gb)
s('lamp_tail_f','R/B',sp('lamp_park_left',0,(65.26,69.7,-25.46)),'wire_x07_f:R/B','F2 '+SL,exb=.9,kb=.35)
s('lamp_plate_feed_f','L/R',FB+'L/R@lamp_plate_feed_f','wire_x07_f:L/R',SL,exb=.9,kb=.35)
# --- turn signals
s('lamp_turn_feed','V/W',FB+'V/W@lamp_turn_feed','lamp_column_plug:V/W',j('F2',UP,LO,'K2 K1'),exb=1.2)
s('lamp_turn_key','L','wire_x03:L',FB+'L@lamp_turn_key',j('KD KE KA K0 K1 K2',RI,DN,'F2'),exa=.8)
for c in('B/R','G/Y'):s('lamp_turn_switch',c,'lamp_column_plug:'+c,'lamp_flasher_plug:'+c,'K1 K2 L1 L2 FL',exa=1.2,exb=.9)
s('lamp_hazard_feed','BR/W',FB+'BR/W@lamp_hazard_feed','lamp_flasher_plug:BR/W',j(UP,'M L4 L3 L2b L2 FL'),exb=.9)
s('lamp_hazard_switch_f','O','lamp_flasher_plug:O','wire_x06_f:O',j('FL L2 L2b L3 L4 M',rv(IN).replace(' P1 PG',''),'X6'),exa=.9)
s('lamp_hazard_switch_i','O','wire_x06_i:O','lamp_hazard_plug:O','H0 H1 H2 H3 H4 H5 hz1 hz2',exa=.35,ka=.05)
s('lamp_hazard_ground','B','lamp_hazard_plug:B','wire_ground_dash:B@lamp_hazard_ground','hz2 hz1 H6 G1 G5 G6 G7',exb=.7,sig=1.1)
s('lamp_flasher_ground','B',sp('lamp_switch_ground',0,(43.4,89.1,-14.1)),'lamp_flasher_plug:B','K2 L1 L2 FL',exb=.9)
s('lamp_turn_left','G/B','lamp_flasher_plug:G/B',G('driver','lamp_turn_left'),j('FL L2 L2b L3 L4 M D1',DR_),exa=.9,**gb)
s('lamp_turn_right','G/W','lamp_flasher_plug:G/W',G('passenger','lamp_turn_right'),j('FL L2 L2b L3 L4 M',OUTP),exa=.9,**gb)
for h,c in(('lamp_turn_left','G/B'),('lamp_turn_right','G/W')):s('lamp_turn_sign',c,sp(h,0,(54,86.7,-12.8)),'cluster_plug_2:'+c,'L2b C3 C2 C1 CP2 CP1',exb=1.8)
s('lamp_turn_rear_f','G/B',sp('lamp_turn_left',0,(59.6,86.2,-12.8)),'wire_x07_f:G/B@lamp_turn_rear_f',j(DN,'F2',SL),exb=.9,kb=.35)
s('lamp_turn_rear_f','G/W',sp('lamp_turn_right',0,(58.8,86.4,-12.9)),'wire_x07_f:G/W',j('L4',DN,'F2',SL),exb=.9,kb=.35)
# --- brake lights, reversing light
s('lamp_stop_feed','W/G',G('passenger','lamp_stop_feed'),'lamp_brake_switch_plug:W/G','PG P1 P2 P3 P3b P4 T1 TJ TK TB BK B2 B1',exb=.45,kb=.15,sig=1.2,**ga)
s('lamp_stop_f','G','lamp_brake_switch_plug:G','wire_x07_f:G',j('B1 B2 BK TB T2 T3 T4',DN,'F2',SL),exa=.45,ka=.15,exb=.9,kb=.35)
s('lamp_reverse_feed_f','B/Y',FB+'B/Y@lamp_reverse_feed_f',G('passenger','lamp_reverse_feed_f'),j('F2',UP,OUTP),**gb)
# --- fog lights
s('lamp_fog_feed','LG/R',G('passenger','lamp_fog_feed'),'lamp_fog_relay_plug:LG/R',j(IN,'L4 FR1'),exb=1.2,**ga)
s('lamp_fog_coil','R/Y',sp('lamp_head_left',0,(66.8,67.8,-20.2)),'lamp_fog_relay_plug:R/Y',j('O1 D2 D1','M L4 FR1'),exb=1.)
s('lamp_fog_coil','R/Y',sp('lamp_fog_coil',0,(62.8,82.9,-11.1)),'wire_x05_f:R/Y','L4 L3 L2b L2 XF',exb=1.)
s('lamp_fog_switch_f','P/L','wire_x05_f:P/L','lamp_fog_relay_plug:P/L','XF L2 L2b L3 L4 FR1',exa=1.,exb=1.);s('lamp_fog_switch_f','R','wire_x05_f:R@lamp_fog_switch_f','lamp_column_plug:R','XF L1 K2 K1',exa=.5,ka=.1,exb=1.2)
for c,k in(('P/L','P/L'),('R/Y','R/Y'),('R','R@lamp_fog_switch_i')):s('lamp_fog_switch_i',c,'wire_x05_i:'+k,'lamp_fog_switch_plug:'+c,'Y1 Y2 K2 L1 L2 FS1 FS2 FS3',exa=.8)
s('lamp_fog_power','W','lamp_fog_relay_plug:W',FB+'W@lamp_fog_power',j('FR1 L4',DN),exa=1.)
s('lamp_fog_left','G/Y',FB+'G/Y@lamp_fog_left',G('driver','lamp_fog_left'),'F1 O2 O1 GA G2 DG2 DG1 DG',**gb)
s('lamp_fog_right','G/Y',sp('lamp_fog_left',0,(66.8,67.8,-20.2)),G('passenger','lamp_fog_right'),j('O1 D2 D1',OUTP),**gb)
# --- ground
s('lamp_ground_link','B',G('passenger','lamp_ground_link'),'wire_ground_joint:B@lamp_ground_link','PG P1 P2 P3 P3b P4 T1 TJ JA JB JC JD',exb=.9,**ga)
s('lamp_ground_link','B',sp('lamp_ground_link',0,(11,82,-5.9)),G('driver','lamp_ground_link'),j('TK TB T2 T3 T4 M D1',DR_),**gb)
def ids():
    c={};o=[]
    for q in STR:i=c.get(q['w'],0);c[q['w']]=i+1;o.append((q['w'],i))
    return o
FIX={}
for g,e in(('passenger',('P1','PG')),('driver',('DG','DG1'))):
    m=X[g]['middle'];FIX[e]={}
    for q,i in zip(STR,ids()):
        for E in(q['a'],q['b']):
            if E[0]=='at' and E[1]=='grommet:'+g:FIX[e][i]=(E[2][0]-m[0],0,E[2][2]-m[2])
# five wires flat under the scuff plate: three below, two on top
for i_,(n_,x_,z_) in enumerate(((('lamp_stop_f',0),-.33,.02),(('lamp_turn_rear_f',1),0,0),(('lamp_turn_rear_f',0),.31,0),(('lamp_plate_feed_f',0),-.17,.29),(('lamp_tail_f',0),.15,.27))):FIX.setdefault(('S4','S5'),{})[n_]=(x_,0,z_)
GHOST=[]
SKIP=('pedal_harness','wire_firewall','clutch_master','wire_fuses','cluster_plug','dash_console','conlock')
def cfg():
    NB={k:v for k,v in pickle.load(open(R2+'w/nb.pkl','rb')).items() if not k.startswith(SKIP)};NB.update({'+'+k:q[:2] for k,q in pickle.load(open(R2+'w/parts.pkl','rb')).items()})
    return dict(STR=STR,NODE=NODE,CAV=CAV,NB=NB,ROOT=[('PG','P1'),('DG','DG1'),('T1','T2')],FIX=FIX,GHOST=GHOST,SIG=1.5,HOLES=[((-62,53,-18),2.6),((65.6,53,-7.6),1.8),((68.45,191.05,-24.9),1.3)])
# ================================================================ covers and clips
q=lambda w,i,a,b,**k:dict(guide=[w,i],**{'from':list(NODE[a]) if isinstance(a,str) else a,'to':list(NODE[b]) if isinstance(b,str) else b},style='tape',**k)
N1=dict(tuck=[1.2,0])
LOOMS={
 'lamp_loom_cabin':[q('lamp_head_power',0,4.0,(60.4,82.2,-7.7),pad=.03),                                                               # 0 along the crossbar
  q('lamp_tail_power',0,(60.7,82.2,-8),(67.3,73.6,-16.6),tuck=[.6,0]),                                                                              # 1 down to the fuse block
  q('lamp_turn_feed',0,(62.9,82.8,-11),-3,tuck=[1.2,0]),                                                                               # 2 under the crossbar to the steering column
  q('lamp_turn_key',0,6.0,'K1',tuck=[0,1.2]),q('lamp_hazard_feed',0,'L2',-1.9,**N1),q('lamp_stop_feed',0,'TB',-2.4,**N1),              # 3-5 ignition switch, flasher, brake switch
  q('lamp_fog_feed',0,'L4',-2.2,**N1),q('lamp_fog_switch_f',0,1.9,'L2',tuck=[0,1.2]),q('lamp_turn_sign',1,(55.8,87.2,-12.6),-3.4,**N1),     # 6-8 fog relay, X-05, cluster
  q('lamp_ground_link',1,'D1',-3.0,**N1),q('lamp_head_left',0,'O1','GA',tuck=[1.2,1.2],only=['lamp_head_left','lamp_park_left','lamp_fog_left']),                                                 # 9, 10 driver's grommet
  q('lamp_stop_f',0,(65,66.7,-24),(63.63,168.3,-46.7),tuck=[1.2,0]),q('lamp_hazard_switch_f',0,(-61.4,69.2,-18),-5.,**N1),                            # 11 sill to X-07, 12 X-06
  q('lamp_ground_link',0,'TJ',-2.2,**N1),q('lamp_switch_ground',0,'K2','BK',tuck=[1.2,1.2]),q('lamp_stop_f',0,(65.5,177,-42.6),(67.05,189.7,-26.1))],                                           # 13 JC-02, 14 ground of the light lever, 15 behind the quarter trim (no tape between: only 1.0 of height under the corner of the trim)
 'pwr_loom_cabin':[q('pwr_alt_control_f',0,(48,82,-5.7),-2.2,**N1),q('pwr_alt_control_em',0,2.2,(63.4,79.9,-13.2),tuck=[0,1.2]),q('pwr_alt_control_em',0,'F2',-1.8,**N1),q('pwr_alt_control_em',1,'F1',-1.8,**N1),q('pwr_start_f',0,2.0,'DG2',tuck=[0,1.2]),q('pwr_charge_lamp_f',0,2.2,'C1',tuck=[0,1.2])],
 'lamp_loom_dash':[q('lamp_fog_switch_i',2,2.0,'K2',tuck=[0,1.2]),q('lamp_fog_switch_i',2,(55,87.4,-13),-2.2,**N1),q('lamp_hazard_switch_i',0,3.4,-2.4),q('lamp_hazard_ground',0,(-.9,89.6,-2.9),-2.2,tuck=[.8,0])]}
FEET=json.load(open(R2+'feet.json'))
LC,LD='lamp_loom_cabin','lamp_loom_dash';_T={}
def hole(l,i,near,d,body,P):
    """clip on loom l,i nearest to near: the hole is where a ray along d really meets the sheet of body, square to it; it reports a hole or an edge there"""
    if not _T:_T['nb']=pickle.load(open(R2+'w/nb.pkl','rb'))
    if body not in _T:
        from mathutils.bvhtree import BVHTree as B;v,t=_T['nb'][body];_T[body]=B.FromPolygons(v.tolist(),t.tolist())
    g=LOOMS[l][i]['guide'];p=P[(g[0],g[1])];p=p[np.linalg.norm(p-near,axis=1).argmin()];d=np.array(d,float)
    if body=='dash_crossbar' and not d.any():d=np.array((0,86-p[1],-9-p[2]))
    d/=np.linalg.norm(d);h,n,_,L=_T[body].ray_cast(p.tolist(),d.tolist(),9.)
    if h is None:print('NO SHEET',l,i,near,body);h=p+d*2;n=-d;L=2
    n=np.array(n);n=n if n@d<0 else -n
    if body=='dash_crossbar':n=-d                                             # the tube is round, its facets are not
    x=np.cross(n,(0,0,1.) if abs(n[2])<.8 else (0,1.,0));x/=np.linalg.norm(x);y=np.cross(n,x);bad=0
    for a in range(8):
        o=np.array(h)+.55*(x*np.cos(a*.7854)+y*np.sin(a*.7854))+n*.5;k=_T[body].ray_cast(o.tolist(),(-n).tolist(),2.);bad+=k[0] is None or abs(k[3]-.5)>.25
    print(f'clip {l} {i} {body} {np.round(h,2).tolist()} from the wire {L:.2f}'+('  EDGE OR HOLE' if bad else ''))
    for a,m,b in FEET:                                                        # a hole already asked for stays where it is
        if b==body and np.linalg.norm(np.array(a)-h)<.95:h,n=a,m
    return dict(loom=[l,i],at=[round(float(v),3) for v in p],foot=[round(float(v),3) for v in h],normal=[round(float(v),3) for v in n],body=body,hole=.62)
def clips(P):
    h=lambda *a:hole(*a,P);T=(0,0,0);X_='dash_crossbar';DN_=(0,0,-1);OU=(1,0,0)
    return {'lamp_loom_cabin_clips':[h(LC,0,(x,82,-5.9),T,X_) for x in(-47,-27,-9.5,13,26.5,45.5)]+[h(LC,2,(56.5,86.6,-12.9),T,X_),h(LC,2,(47.6,87.2,-13.3),T,X_),h(LC,13,(19.8,83.5,-11.4),T,X_),
      h(LC,1,(66.9,74.3,-16.6),OU,'front_pillar_left'),h(LC,9,NODE['DG2'],OU,'front_pillar_left'),h(LC,8,(48.6,86.2,-1.7),DN_,'dash_lower')],
     'lamp_loom_dash_clips':[h(LD,2,(x,85.6,-6.6),T,X_) for x in(-40,-20)]+[h(LD,3,(x,85.6,-6.6),T,X_) for x in(9,24,38)]+[h(LD,2,(-.9,100,1),(0,-.24,-.97),'dash_center_frame'),h(LD,1,NODE['FS2'],OU,'dash_lower')]}
def name_end(e,u,U):
    E=u[e]
    if E[0]=='splice':return 'splice:'+E[1][0]
    return E[1] if E[0]=='at' else E
if __name__=='__main__':
    U,O=pickle.load(open(R2+'w/solved.pkl','rb')) if sys.argv[1:]==['clips'] else S.solve(cfg(),IT=int(sys.argv[1]) if len(sys.argv)>1 else 240);pickle.dump((U,O),open(R2+'w/solved.pkl','wb'));wires={};R3=lambda p:[[round(float(x),3) for x in q_] for q_ in p]
    for n,u in U.items():
        if n[0][0]=='~':continue
        wires.setdefault(n[0],[]).append(dict(color=u['c'],od=u['od'],pts=R3(u['Q']),a=name_end('a',u,U),b=name_end('b',u,U)))
    json.dump(dict(wires=wires,looms=LOOMS,clips=clips({n:u['Q'] for n,u in U.items()})),open(R2+'lines.json','w'));print(len(wires),'wires',sum(map(len,wires.values())),'strands')
