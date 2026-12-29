"""Cabin and rear parts for the starting, charging and lighting wiring: engine computer, X-04, switch plugs, flasher, reversing switch, lamp sockets and plugs, plate lamp relay, ground 8.
Run:  python3 /root/pl/c/x_cabin_rear_parts.py [json]    writes x_cabin_rear.blend, cavities.json, anchors.json ('json': only the two json files)
cm, car axes (x driver's side, y rearward, z up). Move a part: change one line of PLACES. Every connector is drawn as in the manual, seen from the wire side."""
import sys,os,json,math,numpy as np
OUT=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,OUT)
# ================================================================ PLACES: one point and direction per part (driver's side of a pair)
CD=(0,-.921,-.391);BD=(0,.991,.134);HD=(0,-.9272,-.3746);TN=(-.559,-.829,0);SLOPE=(0,-.61,.7924);ROOF=(-.0995,0,.995);LD=(0,-.832,.555);BRD=(0,-.956,.292)
PLACES={
 'pcm':          ((61.05,59.1,-28.7),(0,1,0)),        # middle of the back of the case; dir = face with the sockets. Firewall at y 57.6
 'pcm_bolts':    ((0,57.6,0),(0,1,0)),                # firewall face the bracket is bolted to
 'x04':          ((32.2,64.0,-14.0),(1,0,0)),         # mating plane; dir = wires of the F half
 'x04_bracket':  ((32.4,69.33,-4.62),(0,-.951,-.309)),# front facet of the dash crossbar
 'interlock':    ((61.74,61.9,-8.9),(0,0,1)),         # mouth of the switch's shell
 'brake_switch': ((41.9,78.04,-19.222),BD),           # wire face, where the switch model now ends
 'column':       ((34.8,101.0,-12.43),CD),            # mating plane, beside the column tube; dir = wires of the harness half
 'column_end':   ((35.0,120.65,-4.0),(0,.921,.391)),  # grey block on cluster_switch where the short cable ends
 'flasher':      ((30.0,74.45,-10.5),(0,0,-1)),       # mouth of its socket; dir = wires
 'flasher_bolt': ((30.0,71.55,-6.19),(0,0,-1)),       # flat underside of the dash crossbar
 'hazard':       ((0,83.549-.9272*2.2,-2.007-.3746*2.2),HD), # rear end of the hazard switch
 'reverse':      ((7.2,77.0,-44.0),(1,0,0)),          # seat on the gearbox
 'reverse_plug': ((7.9,87.5,-43.0),(0,1,0)),         # mating plane; dir = harness side
 'x17':          ((-53.0,266.0,-17.61),(.0995,0,.995)),# on the roof of the right wheelhouse, middle of the pair
 'tail_stop':    ((54.58,295.67,-6.9),TN),'tail_turn':((44.52,302.46,-5.0),TN),'tail_reverse':((37.67,307.08,-6.2),TN), # socket axes; faces at h -276.05
 'tail_conn':    ((0,0,-6.6),TN),                    # height of the connector on the wall, see TC
 'high_brake':   ((0,321.2,7.75),BRD),                # back of the third brake light
 'plate':        ((13.0,323.6,4.58),LD),              # start of the bulb socket in the lid
 'plate_relay':  ((50.0,266.0,-17.93),ROOF),          # on the roof of the left wheelhouse
 'trunk_switch': ((-.2,312.95,-4.9),(0,-1,0)),         # front plate of the trunk latch
 'ground_rear':  ((-39.4,232.6,-11.03),SLOPE),        # sloped wall behind the package shelf
}
P={k:np.array(v[0],float) for k,v in PLACES.items()};DR={k:np.array(v[1],float)/np.linalg.norm(v[1]) for k,v in PLACES.items()}
X=np.array((1.,0,0));Y=np.array((0,1.,0));Z=np.array((0,0,1.));cr=np.cross
def FRn(o,r,d):
    """frame: z along d, x along r, y = d x r"""
    d=np.array(d,float);d/=np.linalg.norm(d);r=np.array(r,float);r-=d*(r@d);r/=np.linalg.norm(r);return np.c_[r,cr(d,r),d,np.array(o,float)]
def at(F,p):return F[:,:3]@np.array(p,float)+F[:,3]
# ================================================================ connectors: cells [(key or '*', u, v)], u right and v up as drawn
def grid(rows,px,vy):n=len(rows[0]);return [(k,(c-(n-1)/2)*px,vy[r]) for r,q in enumerate(rows) for c,k in enumerate(q) if k]
def pos(px,n,row,v,used):return [(used.get(i,'*'),(q-(n-1)/2)*px,v) for i,q in enumerate(row)]
OD={'W/B':.32,'B/R':.32,'GY':.24,'GY/R':.24,'BR/R':.24,'W/G':.32,'G':.32,'B':.32,'R/Y':.28,'V/W':.28,'BR/W':.28,'G/W':.28,'G/B':.28,'R/B':.28,'B/Y':.28,'W':.32,'LG':.24,'G/Y':.24,'L/R':.24,'R/L':.24,'G/O':.24,'O':.24,'R':.24}
q=.3
C={}
C['pcm2']=grid([['*']*6]*3,.3,(.42,0,-.42))
C['pcm3']=pos(q,9,[.1,1.3,2.46,3.66,4.85,7,8],.42,{1:'BR/R',3:'GY/R'})+pos(q,9,range(9),0,{})+pos(q,9,[0,1,2,4,5,6,7,8],-.42,{})
C['pcm4']=pos(q,12,[0,1.8,3,4,5,6.3,7.5,10,11],.42,{})+pos(q,12,range(12),0,{})+pos(q,12,[0,1,2,4,5,7,8,9,10,11],-.42,{4:'GY'})
def x04(em):
    p=.48;g=[]
    def k(r,c):return {(0,1):'GY',(3,3):'GY/R',(4,3):'BR/R'}.get((r,c),'*')
    for r,v in((0,1.47),(1,1.0),(3,-1.0),(4,-1.47)):g+=[(k(r,c),(c-5)*p,v) for c in range(11) if not(c==5 and r in(0,4))]
    g+=[('*',(c-5)*p,v) for c in(3.5,4.5,5.5,6.5) for v in(.28,-.28)]+[('*',s*(x),0) for s in(-1,1) for x in(1.45,2.1)]
    return [(a,-u if em else u,v) for a,u,v in g]
C['x04_f'],C['x04_em']=x04(0),x04(1)
C['interlock']=[('*',0,.27),('B/R',-.3,-.13),('W/B',.3,-.13)]
C['brake']=[('W/G',0,.36),('G',0,-.36)]
C['column']=grid([['*','R']+['*']*7,['B','R/Y@lamp_head_switch','R/Y@lamp_head_switch#2','W','*','*','*','*',''],['*']*9,['*','V/W','B/R','G/Y','*','*','*','*','LG']],.42,(.63,.21,-.21,-.63))
C['flasher']=grid([['B/R','G/W','','','BR/W'],['G/Y','O','B','G/B','*']],.52,(.3,-.3))
C['hazard']=grid([['*','*','','','*','*'],['B','O','*','*','*','*']],.44,(.26,-.26))
C['reverse']=[('B/Y',0,.25),('R/Y',0,-.25)]
C['x17_r']=grid([['R/Y','*'],['*','*']],.5,(.25,-.25));C['x17_e']=grid([['*','R/Y'],['*','*']],.5,(.25,-.25))
def tail(c):return grid([[c,'','*',''][:2]+['','*'],['G','R/Y','R/B','B']],.5,(.27,-.27))
C['tail']=tail('G/B');C['tail_r']=tail('G/W')
C['high']=[('B',-.25,0),('G',.25,0)];C['plate']=[('B',-.22,0),('R/L',.22,0)]
C['relay']=[('L/R@coil',-.68,.62),('R/B',0,.62),('G/O',.68,.62),('L/R@contact',0,-.05),('R/L',0,-.7)]
C['trunk']=[('B',-.44,0),('G/O',0,0),('*',.44,0)]
# frames of the wire faces
HX=2.4;HC=2.2;H7=1.9;HT=1.9                                 # wire face to mating plane: X-04, column, X-17, tail lamps
PZ_=(-22.95,-26.05,-30.05);PX_=63.4                          # heights of the three computer plugs
T_=np.array((.829,-.559,0));TC=-126.2                       # along the tail lamp wall; middle of the lead connector on it
def tcp(side=1):return T_*TC+DR['tail_conn']*(-276.46+1.15)+Z*P['tail_conn'][2]
R17=DR['x17'];c17=P['x17']+R17*1.08
F={'pcm2':FRn((PX_,64.5,PZ_[0]),-Z,Y),'pcm3':FRn((PX_,64.5,PZ_[1]),-Z,Y),'pcm4':FRn((PX_,64.5,PZ_[2]),-Z,Y),
 'x04_f':FRn(P['x04']+X*HX,Y,X),'x04_em':FRn(P['x04']-X*HX,-Y,-X),
 'interlock':FRn(P['interlock']+Z*1.2,X,Z),'brake':FRn(P['brake_switch'],-X,BD),
 'column':FRn(P['column']+DR['column']*HC,cr(X,CD),CD),'column_s':FRn(P['column']-DR['column']*HC,-cr(X,CD),-DR['column']),
 'flasher':FRn(P['flasher']-Z*1.7,-X,-Z),'hazard':FRn(P['hazard']+DR['hazard']*1.5,X,HD),
 'reverse':FRn(P['reverse_plug']+Y*1.7,-X,Y),
 'x17_r':FRn(c17-Y*H7,cr(R17,-Y),-Y),'x17_e':FRn(c17+Y*H7,cr(R17,Y),Y),
 'tail':FRn(tcp()+T_*HT,cr(DR['tail_conn'],T_),T_),'tail_s':FRn(tcp()-T_*HT,-cr(DR['tail_conn'],T_),-T_),
 'high':FRn(P['high_brake']+DR['high_brake']*3.6,X,BRD),'plate':FRn(P['plate']+DR['plate']*3.1,X,LD)}
RZ=DR['plate_relay'];RC=P['plate_relay']+RZ*(.12+1.42)       # middle of the relay, lying on its bracket, plug towards the front
RT=np.array((.995,0,.0995));F['relay']=FRn(RC-RT*2.0,cr(-RZ,-RT),-RT)                       # drawing's top row lies towards the bracket
F['trunk']=FRn(P['trunk_switch']+(3.15,-.78,0),Y,X)
GF=[FRn(P['ground_rear']+X*s,-X,SLOPE) for s in(1.35,-1.35)]
for s_,f in enumerate(GF):
    z=f[:,2];GF[s_]=np.c_[-cr(cr(z,X),z)*-1,f[:,1:]]
def gframe(p):
    z=DR['ground_rear'];y=-cr(X,z);y=y if y[1]<0 else -y;return np.c_[cr(y,z),y,z,p]     # y: way of the wires, down and forward
GF=[gframe(P['ground_rear']+X*s) for s in(1.35,-1.35)]
def mir(p):return np.array((-p[0],p[1],p[2]))
r4=lambda p:[round(float(v),4) for v in p]
NAME={'pcm2':'pwr_pcm_plug','pcm3':'pwr_pcm_plug','pcm4':'pwr_pcm_plug','x04_f':'pwr_x04_f','x04_em':'pwr_x04_em','interlock':'pwr_interlock_plug','brake':'lamp_brake_switch_plug','column':'lamp_column_plug','flasher':'lamp_flasher_plug','hazard':'lamp_hazard_plug',
 'reverse':'lamp_reverse_switch_plug','x17_r':'lamp_x17_rear','x17_e':'lamp_x17_e','tail':'lamp_tail_plug','high':'lamp_high_brake_plug','plate':'lamp_plate_plug','relay':'lamp_plate_relay_plug','trunk':'lamp_trunk_switch_plug'}
def mirF(f):
    """same connector on the other side of the car: turned, not mirrored (right stays right on the drawing)"""
    m=np.diag((-1.,1,1));z=m@f[:,2];y=m@f[:,1];return np.c_[cr(y,z),y,z,m@f[:,3]]
FR_={'tail_r':mirF(F['tail']),'plate_r':mirF(F['plate'])}
def cavities():
    D={'_about':'Middle of every round cavity ON the wire face (cm, car axes). Push the wire end 0.3 cm further in, against out. KEY@wire_name where one color sits twice in a connector.',
     '_notes':['lamp_plate_relay_plug: L/R sits twice. L/R@coil is terminal E (top left on the drawing), L/R@contact is C (middle); both belong to lamp_plate_feed_r.','lamp_column_plug: R/Y@lamp_head_switch is F, R/Y@lamp_head_switch#2 is J; both belong to lamp_head_switch. lamp_fog_switch_f ends in R.',
       'lamp_ground_rear: middle of the crimp barrels, 0.45 cm inside the open end, as in wire_ground_console. Ring 1 (driver side of the two): lamp_rear_ground_left and lamp_trunk_switch_ground; ring 2: lamp_rear_ground_right, whose two branches each have a hole.',
       'wire_*, cluster_plug_*: places for holes that those finished parts do not have yet, on their own wire faces (see needs.md).','cluster_plug_2 is the 10-pin plug of the cluster model: the manual calls it connector 3 (3A, 3B, 3I).']}
    for k,n in NAME.items():
        for m,ff,nm in([(k,F[k],n)]+([(k+'_r',FR_[k+'_r'],n+'_r')] if k in('tail','plate') else [])):
            e=D.setdefault(nm,{'out':r4(ff[:,2]),'cavities':{}});cs=C.get(m,C[k])
            for a,u,v in cs:
                if a!='*':e['cavities'][a]=r4(at(ff,(u,v,0)))
    g={}
    for i,(f,ks) in enumerate(zip(GF,(('B@lamp_rear_ground_left','B@lamp_trunk_switch_ground'),('B@lamp_rear_ground_right','B@lamp_rear_ground_right#2')))):
        for s,k in zip((-1,1),ks):g[k]=r4(at(f,(s*.135,1.5,.27)))
        g[f'stud_{i+1}']=r4(f[:,3])
    D['lamp_ground_rear']={'out':r4(GF[0][:,1]),'cavities':g,'stud_out':r4(DR['ground_rear'])}
    D.update(others());json.dump(D,open(OUT+'/cavities.json','w'),indent=1);return D
def others():
    """holes the finished connectors must get: from their own grids in ref/wiring/model/x_wiring_parts.py and the cluster model"""
    D={};FX=[62.7,60.06,57.4];fz=lambda r:-26.2+5.18-1.48*r;FU={2:(0,2),3:(0,3),5:(0,5),9:(1,2),10:(1,3),12:(1,5),13:(1,6),18:(2,3)}
    a=lambda n,s:[round(FX[FU[n][0]]+s*.68,4),71.5,round(fz(FU[n][1]),4)]
    c={'R/Y@lamp_head_left':a(2,1),'G@lamp_head_right':a(3,1),'V@pwr_start_cluster':a(5,1),'G/Y@lamp_fog_left':a(9,1),'G/Y@lamp_fog_right':a(9,1),'R/B@lamp_park_left':a(10,1),'R/B@lamp_park_right':a(10,1),'R/B@lamp_tail_f':a(10,1),
       'B/Y@lamp_reverse_feed_f':a(12,1),'V/W@lamp_turn_feed':a(13,1),'BR/W@lamp_hazard_feed':a(18,1),
       'B/L@lamp_head_power':a(3,-1),'B/L@lamp_head_power#2':a(2,-1),'W/B@pwr_start_sense':a(5,-1),'W@lamp_fog_power':a(9,-1),'Y/G@lamp_tail_power':a(10,-1),'L@lamp_turn_key':a(13,-1),'L@bar_12':a(12,-1),'R/G@bar_18':a(18,-1),
       'L/R@lamp_plate_feed_f':[round(FX[2]+.68,4),71.5,round(fz(7),4)]}
    D['wire_fuse_block']={'out':[0,-1,0],'cavities':c}
    d=np.array((0,-.921,-.391));d/=np.linalg.norm(d);e=cr(d,X);X3=np.array((30.9,99.5,-16.56))-e*.56;p3=lambda i,r:r4(X3+d*2.6+X*(i-1)*.62+e*(r-.5)*.66)
    D['wire_x03']={'out':r4(d),'cavities':{'W/B':p3(2,0),'L':p3(0,1)}}
    def half(n,o,r,u,out,px,vy,nc,cs):D[n]={'out':list(out),'cavities':{k:r4(np.array(o)+np.array(r,float)*(c-(nc-1)/2)*px+np.array(u,float)*vy[w]) for k,w,c in cs}}
    v5=(.925,.375,-.375,-.925);k5=lambda s:[('P/L',2,6),('R/Y',2,7),('R@lamp_fog_switch_'+s,0,5)]
    half('wire_x05_f',(47.0,75.3,-9),(0,1,0),(0,0,1),(1,0,0),.5,v5,9,k5('f'));half('wire_x05_i',(42.0,75.3,-9),(0,1,0),(0,0,1),(-1,0,0),.5,v5,9,k5('i'))
    half('wire_x06_f',(-60.2,72,-20),(0,-1,0),(0,0,1),(-1,0,0),.43,(.275,-.275),10,[('O',1,7)]);half('wire_x06_i',(-55.8,72,-20),(0,-1,0),(0,0,1),(1,0,0),.43,(.275,-.275),10,[('O',1,7)])
    k7=lambda t:[('G/W',3,0),('G/B@'+t,3,1),('R/B',3,3),('L/R',3,4),('G',3,6)]
    half('wire_x07_f',(58,197,-24.5),(-1,0,0),(0,1,0),(0,0,-1),.5,v5,9,k7('lamp_turn_rear_f'));half('wire_x07_rear',(58,197,-19.5),(-1,0,0),(0,1,0),(0,0,1),.5,v5,9,k7('lamp_turn_rear_left'))
    n=np.array((0,.94,.3412));n/=np.linalg.norm(n);u=np.array((-1.,0,0));v=cr(n,u);O=np.array((31.,97,4));SO=[(-7.73,1.26,22.2,5.3,16),(0,3.23,0,3.5,10),(7.73,1.26,-22.2,5.3,16)]
    def pin(i,j):
        a,b,g,L,m=SO[i];pt=(L-.5)/m;g=math.radians(g);x=(j-(m-1)/2)*pt;y=-.305;return r4(O+u*(a+x*math.cos(g)-y*math.sin(g))+v*(b+x*math.sin(g)+y*math.cos(g))+n*(-6.5+.12))
    D['cluster_plug_1']={'out':r4(-n),'cavities':{'V':pin(0,15),'G':pin(0,8),'W':pin(0,7)}};D['cluster_plug_2']={'out':r4(-n),'cavities':{'G/B':pin(1,0),'BR/R':pin(1,1),'G/W':pin(1,8)}}
    return D
# ================================================================ joints
JO={}
def J(i,a,b,t,at_,d,size,by,src='estimate',**k):
    JO[i]={'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in at_],'dir':[round(float(q),3) for q in d],'size':size,'src':src,'by':by,**k}
PB=[(66.5,-22.4),(66.5,-25.4),(53.0,-24.0)];PS=[(57.4,-21.75),(61.6,-21.75),(57.4,-35.65),(61.6,-35.65)]     # bracket bolts, case screws (x,z)
HB=4.3                                                                                           # relay bracket bolt
def anchors():
    M=lambda *n:'manual '+' '.join(n)
    J('pwr.pcm_bracket.firewall','body','pwr_pcm_bracket','face',(60,57.6,-24),(0,1,0),[14,4],['pwr_pcm_fasteners'],'estimate')
    for i,(x,z) in enumerate(PB):J(f'pwr.pcm_bolt.{i+1}','body','pwr_pcm_fasteners','thread',(x,57.6,z),(0,1,0),.6,'itself');J(f'pwr.pcm_bolt_head.{i+1}','pwr_pcm_bracket','pwr_pcm_fasteners','rest',(x,57.72,z),(0,1,0),1.5,'rests')
    J('pwr.pcm.seat','pwr_pcm_bracket','pwr_pcm','face',P['pcm'],(0,1,0),[8.6,14.6],['pwr_pcm_fasteners'])
    for i,(x,z) in enumerate(PS):J(f'pwr.pcm_screw.{i+1}','pwr_pcm_bracket','pwr_pcm_fasteners','thread',(x,59.1,z),(0,1,0),.5,'itself');J(f'pwr.pcm_screw_head.{i+1}','pwr_pcm','pwr_pcm_fasteners','rest',(x,59.6,z),(0,1,0),1.1,'rests')
    for i,z in enumerate(PZ_):J(f'pwr.pcm_plug.{i+2}','pwr_pcm','pwr_pcm_plug','plug',(PX_,63.1,z),(0,1,0),[1.4,2*(1.05,1.5,1.95)[i]],'itself',M('B1-01'))
    J('pwr.x04_bracket.bar','dash_crossbar','pwr_x04_bracket','face',P['x04_bracket'],DR['x04_bracket'],[1.4,1.4],['pwr_x04_bracket_bolt']);J('pwr.x04_bolt','dash_crossbar','pwr_x04_bracket_bolt','thread',P['x04_bracket'],DR['x04_bracket'],.5,'itself');J('pwr.x04_bolt_head','pwr_x04_bracket','pwr_x04_bracket_bolt','rest',P['x04_bracket']+DR['x04_bracket']*.12,DR['x04_bracket'],1.2,'rests')
    J('pwr.x04.hanger','pwr_x04_bracket','pwr_x04_f','plug',(P['x04_bracket'][0],P['x04'][1]+.6,P['x04'][2]+2.2),(0,0,-1),[1.2,.15],'itself');J('pwr.x04.plug','pwr_x04_f','pwr_x04_em','plug',P['x04'],(-1,0,0),[5.4,3.5],'itself',M('X-04'))
    J('pwr.interlock_plug','pedal_interlock_switch','pwr_interlock_plug','plug',P['interlock'],(0,0,1),[1.2,.8],'itself',M('A-04'))
    J('lamp.brake_switch_plug','pedal_brake_switch','lamp_brake_switch_plug','plug',P['brake_switch']-DR['brake_switch']*2.2,BD,[1.5,1.7],'itself',M('F3-01'))
    J('lamp.column_socket.strap','cluster_column','lamp_column_socket','clamp',(31.0,103.0,-11.58),CD,4.7,'itself');J('lamp.column_socket.cable','cluster_switch','lamp_column_socket','plug',P['column_end'],-DR['column_end'],.8,'itself');J('lamp.column_plug','lamp_column_socket','lamp_column_plug','plug',P['column'],CD,[4.0,1.9],'itself',M('D-01'))
    J('lamp.flasher_bracket.bar','dash_crossbar','lamp_flasher_bracket','face',P['flasher_bolt'],(0,0,-1),[1.6,1.5],['lamp_flasher_bracket_bolt']);J('lamp.flasher_bolt','dash_crossbar','lamp_flasher_bracket_bolt','thread',P['flasher_bolt'],(0,0,-1),.5,'itself');J('lamp.flasher_bolt_head','lamp_flasher_bracket','lamp_flasher_bracket_bolt','rest',P['flasher_bolt']-Z*.12,(0,0,-1),1.2,'rests')
    J('lamp.flasher.tongue','lamp_flasher_bracket','lamp_flasher','plug',(30.0,72.93,-8.4),(0,0,-1),[1.2,.12],'itself',M('F1-01 location'));J('lamp.flasher_plug','lamp_flasher','lamp_flasher_plug','plug',P['flasher'],(0,0,-1),[2.9,1.4],'itself',M('F1-01'))
    J('lamp.hazard_plug','dash_hazard_switch','lamp_hazard_plug','plug',P['hazard'],HD,[2.7,1.0],'itself',M('F1-02'))
    J('lamp.reverse_switch','gearbox','lamp_reverse_switch','thread',P['reverse'],X,1.4,'itself',M('back-up lamp switch, 25-34 N·m'));J('lamp.reverse_plug','lamp_reverse_switch','lamp_reverse_switch_plug','plug',P['reverse_plug'],Y,[.9,1.2],'itself',M('F2-01'))
    J('lamp.x17.clip','rear_wheelhouse_right','lamp_x17_rear','plug',P['x17']-Y*.6,-R17,.8,'itself');J('lamp.x17.plug','lamp_x17_rear','lamp_x17_e','plug',c17,Y,[1.4,1.4],'itself',M('X-17'))
    for k in('stop','turn','reverse'):p=P['tail_'+k];q_=p+DR['tail_conn']*(-276.05-p@DR['tail_conn']);J('lamp.tail_socket.'+k,'tail_lamp','lamp_tail_sockets','bore',q_,TN,2.6,'itself',M('E3-03 page'))
    q_=tcp();J('lamp.tail_conn.clip','tail_lamp','lamp_tail_sockets','face',q_-DR['tail_conn']*1.15,DR['tail_conn'],[1.5,1.2],'itself');J('lamp.tail_plug','lamp_tail_sockets','lamp_tail_plug','plug',q_,T_,[2.2,1.2],'itself',M('E3-03'))
    J('lamp.high_brake_socket','high_brake_lamp','lamp_high_brake_socket','bore',P['high_brake'],BRD,1.6,'itself',M('F3-02'));J('lamp.high_brake_plug','lamp_high_brake_socket','lamp_high_brake_plug','plug',P['high_brake']+DR['high_brake']*2.2,BRD,[1.2,.7],'itself',M('F3-02'))
    J('lamp.plate_light','trunk_lid','lamp_plate_light','plug',(13,323.4,3.2),(0,0,-1),[4.0,1.9],'itself');J('lamp.plate_socket','lamp_plate_light','lamp_plate_socket','bore',P['plate'],LD,1.3,'itself',M('E3-05'));J('lamp.plate_plug','lamp_plate_socket','lamp_plate_plug','plug',P['plate']+DR['plate']*2.1,LD,[1.1,.7],'itself',M('E3-05'))
    J('lamp.plate_relay_bracket','rear_wheelhouse_left','lamp_plate_relay_bracket','face',P['plate_relay'],RZ,[2.4,6.5],['lamp_plate_relay_bracket_bolt']);b=P['plate_relay']+RT*HB;J('lamp.plate_relay_bolt','rear_wheelhouse_left','lamp_plate_relay_bracket_bolt','thread',b,RZ,.6,'itself');J('lamp.plate_relay_bolt_head','lamp_plate_relay_bracket','lamp_plate_relay_bracket_bolt','rest',b+RZ*.12,RZ,1.5,'rests')
    J('lamp.plate_relay','lamp_plate_relay_bracket','lamp_plate_relay','face',P['plate_relay']+RZ*.12,RZ,[2.4,3.2],'itself');J('lamp.plate_relay_plug','lamp_plate_relay','lamp_plate_relay_plug','plug',RC,-RT,2.5,'itself',M('E3-07'))
    J('lamp.trunk_switch','lock_trunk_latch','lamp_trunk_switch','face',P['trunk_switch'],(0,-1,0),[2.4,2.0],'itself');J('lamp.trunk_switch_plug','lamp_trunk_switch','lamp_trunk_switch_plug','plug',P['trunk_switch']+(1.95,-.78,0),X,[1.6,.7],'itself',M('E3-08'))
    for i,f in enumerate(GF):J(f'lamp.ground_rear.{i+1}','rear_bulkhead','lamp_ground_rear','face',f[:,3],f[:,2],1.3,['lamp_ground_rear_bolts'],M('ground 8'),side='one');J(f'lamp.ground_rear_bolt.{i+1}','rear_bulkhead','lamp_ground_rear_bolts','thread',f[:,3],f[:,2],.6,'itself',M('ground 8'),side='one');J(f'lamp.ground_rear_head.{i+1}','lamp_ground_rear','lamp_ground_rear_bolts','rest',at(f,(0,0,.1)),f[:,2],1.45,'rests',side='one')
    json.dump(JO,open(OUT+'/anchors.json','w'),indent=1)
cavities();anchors()
if __name__=='__main__' and 'json' in sys.argv:sys.exit()
# ================================================================ shapes
from h import *
import h
I=lambda g,f:g.transform(f)
def prof(p,x0,x1,mt,b=.02):
    """outline in (z, y), extruded along x"""
    return sl(p,x0,x1,None,mt,b).transform(np.array([[0,0,1.,0],[0,1,0,0],[1,0,0,0]]))
def flipv(g):return g.mirror((0,1,0))
def od(k):return OD.get(k.split('@')[0],.24)
def seals(cs,R=.2,dense=False):
    """rubber plugs with the holes for the wires at the wire face z 0; '*' = blind plug (dense: only the closed cavity)"""
    a=[];c=[]
    for k,u,v in cs:
        o=(u,v,0);r=max(R,0) if k!='*' else R
        if k!='*':
            a.append(turn([(0,-.5),(r,-.5),(r,.02),(r-.025,.05),(od(k)/2+.03,.05),(0,.05)],o,(0,0,1),'w_seal',14))
            c.append(turn([(0,-.42),(od(k)/2+.008,-.42),(od(k)/2+.008,.2),(0,.2)],o,(0,0,1),'w_hole',12))
        elif dense:c.append(turn([(0,-.12),(R-.05,-.12),(R-.03,.2),(0,.2)],o,(0,0,1),'w_hole',6))
        else:a.append(turn([(0,-.4),(R-.02,-.4),(R-.02,.02),(R-.05,.05),(0,.05)],o,(0,0,1),'w_seal',10));c.append(turn([(0,-.1),(.06,-.1),(.06,.2),(0,.2)],o,(0,0,1),'w_hole',6))
    return a,c
def ribs(w,h_,mt,n=3,z0=-.2):return [bx(s*w-.05,s*w+.05,-h_*.7,h_*.7,z0-.22*i-.1,z0-.22*i,mt,.02) for s in(-1,1) for i in range(n)]
def slots(cs,z,mt='w_hole',s=.11,d=.5):return [bx(u-s,u+s,v-s,v+s,z-.2,z+d,mt,0) for k,u,v in cs]
def insert(cs,w,h_,H,mt='w_white',lx=0,flip=0,R=.2,dense=False,lat=1,clip=None,extra=()):
    """connector half that goes into the other: wire face z 0, nose at -(H+.55)"""
    y=h_;f0=rr(2*w,2*h_,.08,2);g=[sl(f0,-.6,-(H+.55),None,mt,.0,.05),sl(off(f0,.2),0,-.95,None,mt,.05)]
    zt=-(H+.5);zh=-(H-.5);L=[(zt,y-.05),(zt,y+.03),(zt+.3,y+.2),(zh-.32,y+.2),(zh,y+.33),(zh+.02,y+.2),(-.62,y+.2),(-.5,y+.34),(-.1,y+.34),(-.07,y+.28),(-.07,y+.15),(-.5,y+.1),(zt+.5,y+.1),(zt+.42,y-.05)]
    cu=[bx(lx-.5,lx+.5,y+.0,y+2,-1.5,1,mt,0)];g2=[prof(L,lx-.32,lx+.32,mt)]+[bx(lx-.28,lx+.28,y+.28,y+.38,-.44+.12*i,-.39+.12*i,mt,.015) for i in range(3)]+[bx(lx-.45,lx-.38,y-.05,y+.3,-.9,-.05,mt,.02),bx(lx+.38,lx+.45,y-.05,y+.3,-.9,-.05,mt,.02)]+ribs(w+.2,h_,mt)
    a,c=seals(cs,R,dense);b=union([cut(union(g),cu)]+g2)
    if flip:b=flipv(b)
    return cut(union([b]+a+list(extra)),c+slots(cs,-(H+.55),s=min(.11,R-.06),d=.9))
MIR=lambda cs:[(k,-u,v) for k,u,v in cs]
def shell(cs,w,h_,H,mt='w_white',lx=0,flip=0,R=.2,dense=False,extra=(),floor=-1.25,wires=True):
    """half with the shroud: wire face z 0, mouth at -(H+.62)"""
    f0=rr(2*w,2*h_,.08,2);O=off(f0,.05+.17);zt=-(H+.62);top=h_+.42
    g=union([sl(O,0,zt,None,mt,.05),sl(off(O,.06),-.95,-1.1,None,mt,.04),sl([(lx-.72,h_-.02),(lx+.72,h_-.02),(lx+.72,top+.02),(lx+.6,top+.14),(lx-.6,top+.14),(lx-.72,top+.02)],-1.1,zt,None,mt,.03)]+ribs(w+.22,h_,mt))
    zw=-2*H+(H-.5);g=cut(g,[sl(off(f0,.05),floor,zt-1,None,mt,0),bx(lx-.5,lx+.5,h_-.3,top,floor,zt-1,mt,0),bx(lx-.36,lx+.36,top-.2,top+1,zw-.06,zw+.4,mt,0)])
    a,c=seals(cs,R,dense) if wires else ([],[])
    if flip:g=flipv(g)
    return cut(union([g]+a+[bx(u-.04,u+.04,v-.05,v+.05,floor-.75,floor+.15,'w_tin',.015) for k,u,v in cs]+list(extra)),c)
def plug(cs,w,h_,L,nose,mt='w_white',R=.2,lat=1,dense=False,lw=.3,m_=.2,lx=0):
    """small plug: wire face z 0, shoulder at -L against the socket's mouth, nose further in, latch arm over the socket"""
    f0=rr(2*w,2*h_,.08,2);g=[sl(off(f0,m_),0,-L,None,mt,.05),sl(f0,-L+.1,-(L+nose),None,mt,.0,.05)]+ribs(w+m_,h_,mt,min(3,int((L-.35)/.22)))
    if lat:y=h_+m_;g+=[prof([(-.25,y-.05),(-.25,y+.12),(-.4,y+.16),(-(L+.62),y+.16),(-(L+.68),y+.1),(-(L+.66),y+.025),(-(L+.47),y+.025),(-(L+.45),y+.07),(-(L-.05),y+.06),(-(L-.1),y-.05)],lx-lw,lx+lw,mt)]+[bx(lx-lw+.04,lx+lw-.04,y+.1,y+.21,-.4-.12*i,-.35-.12*i,mt,.012) for i in range(3)]
    a,c=seals(cs,R,dense);return cut(union([union(g)]+a),c+slots(cs,-(L+nose),s=min(.11,R-.06),d=.8))
def mouth(w,h_,cs,depth,nub=1,mt='w_white',D=1.4,m_=.2,lx=0):
    """socket for plug(): mouth plane z 0, solid behind to -D ... built with the way out = +z. Returns (solid, cavity)"""
    f0=rr(2*w,2*h_,.08,2);g=[sl(off(f0,m_-.01),0,-D,None,mt,.04)]
    if nub:g.append(prof([(-.22,h_+m_-.1),(-.24,h_+m_+.05),(-.42,h_+m_+.0),(-.42,h_+m_-.1)],lx-.26,lx+.26,mt,.01))
    return union(g),sl(off(f0,.03),-depth,1,None,mt,0),[bx(u-.04,u+.04,v-.08,v+.08,-depth-.2,-.35,'w_tin',.015) for k,u,v in cs]
def tree(p,d,mt='w_clip'):
    """push-in clip: seat plate at p, barbed stud along d"""
    pr=[(0,-.3),(.24,-.3),(.24,-.1),(.5,-.1),(.52,0),(.2,.02)]
    for i in range(3):e=.12+.24*i;pr+=[(.2,e),(.37-.03*i,e+.03),(.22,e+.2)]
    return turn(pr+[(.12,.95),(0,.95)],p,d,mt,14)
def strip(pts,x0,x1,t,mt='w_sheet',r=.2):
    """bent sheet strip: middle line (y, z), thickness t, from x0 to x1"""
    p=np.array(pts,float);n=len(p);A=[];B_=[]
    for i in range(n):
        a=p[i]-p[i-1] if i else p[1]-p[0];b=p[i+1]-p[i] if i<n-1 else a;a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);na=np.array((-a[1],a[0]));nb=np.array((-b[1],b[0]));m_=na+nb;m_/=max((m_@na),.3)
        A.append((*(p[i]+m_*t/2),r if 0<i<n-1 else 0));B_.append((*(p[i]-m_*t/2),r if 0<i<n-1 else 0))
    return sl(rp(A+B_[::-1],3),x0,x1,None,mt,.02).transform(np.array([[0,0,1.,0],[1,0,0,0],[0,1,0,0]]))
def wrap(n,g,base,**k):return done(n,g,base,**k)
# ---------------------------------------------------------------- engine computer
def pcm():
    k='pwr_alu';f=np.c_[-X,Z,Y,P['pcm']];g=[sl(rr(8.6,14.6,.5,4),0,1.6,None,k,.06),sl(rr(8.1,14.1,.45,4),1.5,2.3,None,k,.1,0)]        # base and lid with a seam step
    for sx in(-1,1):
        for sy in(-1,1):g.append(sl(rr(1.3,1.0,.3,3,(sx*4.85-(0 if sx<0 else 0),sy*7.0)),0,.5,None,k,.04)) if 0 else None
    g=[q_ for q_ in g if q_]
    g+=[bx(-.55+.72*i-.09,-.55+.72*i+.09,-6.3,6.3,2.2,2.7,k,.05) for i in range(7)]                                                  # cooling ribs
    g+=[sl(rr(2.75,13.7,.2,3,(P['pcm'][0]-PX_-.12,0)),1.5,2.9,None,k,.06)]
    cu=[];wh=[]
    for z,w,ck in zip(PZ_,(1.05,1.5,1.95),('pcm2','pcm3','pcm4')):
        c=(P['pcm'][0]-PX_,z-P['pcm'][2]);fr=np.array([[0,-1.,0,c[0]],[1,0,0,c[1]],[0,0,1,4.0]]);fr=np.c_[np.array((0,-1.,0)),np.array((1.,0,0)),np.array((0,0,1.)),np.array((c[0],c[1],4.0))]       # right = down, up = +local x (towards the middle of the car)
        s,ca,te=mouth(w,.65,[],1.15,1,'w_white',1.7);wh.append(cut(s,[ca]).transform(fr));wh+=[bx(-.025,.025,-.025,.025,2.4,3.75,'w_tin',0).translate((c[0]+v,c[1]-u,0)) for k_,u,v in C[ck]]
    g=union(g)
    g=cut(g,[sl(rr(1.3,1.3,.64,6,(P['pcm'][0]-x,z-P['pcm'][2])),.5,9,None,k,0) for x,z in PS]+[turn([(0,-1),(.27,-1),(.27,2),(0,2)],(P['pcm'][0]-x,z-P['pcm'][2],0),(0,0,1),k,14) for x,z in PS])
    g=union([g]+wh+[turn([(0,2.25),(.2,2.25),(.2,2.36),(.13,2.4),(0,2.4)],(x,y,0),(0,0,1),'w_zinc',10) for x,y in((-.7,-6.75),(1.5,-6.75),(3.72,-5.6),(3.72,5.6),(1.5,6.75),(-.7,6.75))])
    return I(g,f)
done('pwr_pcm',pcm(),'pwr_alu')
def pcm_bracket():
    m_='w_sheet';y=P['pcm'][1];w=P['pcm_bolts'][1];t=.12;f=lambda y0:np.c_[-X,Z,Y,np.array((0,y0,0))]
    def ear(x0,x1,z0,z1):  # from the plate behind the case forward to the firewall
        s=np.sign(x1-x0);A=[(x0,y-t/2),(x0+s*.55,y-t/2),(x0+s*.95,w+t/2),(x1,w+t/2)];q_=strip([(a,b) for a,b in A],z0,z1,t,m_,.12);return q_.transform(np.array([[0,1.,0,0],[0,0,1,0],[1,0,0,0]]))
    g=[sl(rp([(-65.2,-36,.3),(-56.8,-36,.3),(-56.8,-21.35,.3),(-65.2,-21.35,.3)]),-t,0,f(y),m_,.02)]
    g=[cut(g[0],[sl(rr(4.4,9.6,1.0,4,(-61.1,-29)),-1,1,f(y),m_,0)])]+[ear(65.0,67.3,-26.2,-21.6),ear(57.0,52.2,-25.0,-23.0)]+[bx(-65.15+.0,-65.05,-35.0,-27,-t,.0,m_,0,f(y))]
    g=union(g);return cut(g,[rod((x,w-1,z),(x,w+1,z),.33,16) for x,z in PB]+[rod((x,y-1,z),(x,y+.5,z),.24,12) for x,z in PS])
done('pwr_pcm_bracket',pcm_bracket(),'w_sheet')
done('pwr_pcm_fasteners',union([fbolt((x,P['pcm_bolts'][1]+.12,z),Y,1.0,.3,1.3) for x,z in PB]+[fbolt((x,P['pcm'][1]+.5,z),Y,.7,.23,.95,fl=.7) for x,z in PS]),'w_zinc',pieces=7)
def pcm_plug():
    return union([I(plug(C[k],w,.65,1.4,.95,'w_white',.142,dense=True,lw=.55),F[k]) for k,w in(('pcm2',1.05),('pcm3',1.5),('pcm4',1.95))])
done('pwr_pcm_plug',pcm_plug(),'w_white',pieces=3)
# ================================================================ save
import pickle
pickle.dump({n:(np.array(g.to_mesh64().vert_properties)[:,:3],np.array(g.to_mesh64().tri_verts)) for n,g in SOL.items()},open(OUT+'/w/mine.pkl','wb'))
print('TOTAL',sum(g.num_tri() for g in SOL.values()),len(SOL))
bpy.data.libraries.write(OUT+'/x_cabin_rear.blend',set(PARTS.values()),fake_user=True)
