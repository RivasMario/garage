"""Engine bay parts of the lighting and power wiring: connector X-08, relay group, fog light relay under the dash, plugs at the lamps, front ground points 1 and 3.
Run:  python3 /root/pl/z4/f1/x_lamp_bay.py [json]     writes x_lamp_bay.blend, cavities.json, anchors.json ('json': only the two json files)
Cavities follow the manual's drawings, read as seen from the wire side. cm, car axes (x driver's side, y rearward, z up), final places."""
import os,sys,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
def un(v):v=np.array(v,float);return v/np.linalg.norm(v)
# ================================================================ PLACES: part -> one point and direction (cm). Change a place here and nowhere else
PLACES={
 'pwr_x08':        dict(at=(-63.02,35.0,-13.5),dir=(0,-1,0)),            # middle of the mated pair; dir: wires of the front half leave forward. Lies flat on the inside of the passenger's fender wall |x| 64
 'lamp_relay_group':dict(at=(-49.3,28.5,-4.0),dir=(0,0,-1)),             # middle relay: x, front face of the bracket plate y, underside of the relays z; wires leave down
 'lamp_relay_stud':dict(at=(-54.65,21.29,-13.6),dir=(0,0,1)),              # M6 stud on the strut tower top (power.strut_tower_stud), takes the nut
 'lamp_relay_foot':dict(at=(-56.0,30.2,-24.6),dir=(0,0,1)),              # M6 thread in the floor of the bay (shelf of the inner fender)
 'lamp_high':      dict(at=(58.606,-24.186,-22.618),dir=(-.508,.861,.006)), # end of the stock socket on the headlamp and the way the plug pulls off
 'lamp_high_r':    dict(at=(-53.614,-27.239,-22.793),dir=(.527,.85,0)),
 'lamp_low':       dict(at=(48.0,-23.62,-15.9),dir=(0,0,1)),             # input of the owner's lamp harness: end of the small socket on its loom
 'lamp_low_r':     dict(at=(-48.5,-23.62,-15.9),dir=(0,0,1)),            # parking block on the other side
 'lamp_turn':      dict(at=(42.905,-36.68,-17.9),dir=(-.5227,.8525,0)),  # end of the turn/parking socket of the headlamp
 'lamp_turn_r':    dict(at=(-42.905,-36.68,-17.9),dir=(.5227,.8525,0)),
 'lamp_marker':    dict(at=(67.27,-34.27,-32.02),dir=(-.8098,.5728,-.1266)), # middle of the round boss on the back of the side marker
 'lamp_marker_r':  dict(at=(-67.27,-34.27,-32.02),dir=(.8098,.5728,-.1266)),
 'lamp_fog':       dict(at=(56.465,-37.72,-50.35),dir=(0,0,-1)),         # lower end of the fog light's socket
 'lamp_fog_r':     dict(at=(-56.465,-37.72,-50.35),dir=(0,0,-1)),
 'lamp_fog_pair':  dict(at=(47.9,-33.0,-31.0),dir=(0,0,1)),              # middle of the plug pair at the outer face |x| 46.4 of the frame rail
 'lamp_fog_pair_r':dict(at=(-47.9,-33.0,-31.0),dir=(0,0,1)),
 'lamp_ground_left': dict(at=(42.5,-20.5,-24.6),dir=(0,0,1),out=(1,0,0)),   # ring on top of the frame rail (power.ground.left); out: way of the connector. Only y -22.2..-19.8 is free, so it points outboard
 'lamp_ground_right':dict(at=(-42.5,-20.5,-24.6),dir=(0,0,1),out=(-1,0,0)),
}
P={k:np.array(v['at'],float) for k,v in PLACES.items()};DR={k:un(v['dir']) for k,v in PLACES.items()}
# ================================================================ cavities. (key, u right, v up) on the wire face; '*' closed
OD={'GY':.24,'GY/R':.24,'B/R':.32,'R/B':.28,'LG/R':.36,'W/G':.32,'B/Y':.28,'R/Y':.36,'G':.36,'W':.32,'B':.28,'G/B':.28,'G/W':.28,'G/Y':.28,'B/L':.42,'LG':.24,'Y/G':.32,'P/L':.24}
OX={'pwr_x08':{'R/B':.42},'lamp_head':{'R/B':.42,'R/Y':.24},'lamp_fog_relay':{'R/Y':.24},'lamp_low':{'B':.32},'lamp_ground':{'lamp_low_ground':.32,'lamp_low_ground_right':.32,'lamp_ground_link':.32}}
def hole(n,k):
    if k=='*':return 0
    c,_,w=k.partition('@')
    for a,m in OX.items():
        if n.startswith(a) and (w in m or c in m):return m.get(w,m.get(c))
    return OD[c]
PX,PV,PM=.46,.24,.6              # X-08: spacing of the small cavities, half the row distance, spacing of the three big ones
XU=[-(PM*1.5+.05)-PX*(4.5-i) for i in range(5)]
XF=[['GY','*','*','*','*'],['GY/R','*','*','','*'],['*','R/B','B/R'],['*','*','W/G','*','B/Y'],['LG/R','','*','*','*']]      # left block top/bottom, middle, right block top/bottom ('' = moulded shut)
X08=[(k,u,PV) for k,u in zip(XF[0],XU)]+[(k,u,-PV) for k,u in zip(XF[1],XU)]+[(k,(i-1)*PM,0) for i,k in enumerate(XF[2])]+[(k,-u,PV) for k,u in zip(XF[3],XU[::-1])]+[(k,-u,-PV) for k,u in zip(XF[4],XU[::-1])]
X08=[c for c in X08 if c[0]]
XH=2.5                           # half the length of the mated pair
REL=lambda a,b,c,d:[(a,-.65,.55),(b,.65,.55),(c,0,-.1),(d,0,-.75)]       # relay plug: left, right (A), middle (C), bottom
GP=.5;GY_,GZ_=5.6,2.0            # ground connector like wire_ground_joint
def frame_(k,up):                # (o, r, u, d) for a wire face at P[k], up is turned square to dir
    d=DR[k];u=un(np.array(up,float)-d*(d@np.array(up,float)));return P[k],np.cross(u,d),u,d
FACE={};BACK=1.7                 # BACK: wire face to socket end of the small lamp plugs
def face(n,cs,o,r,u,d):FACE[n]=([(k,a,b,hole(n,k)) for k,a,b in cs],np.array(o,float),np.array(r,float),np.array(u,float),np.array(d,float))
o=P['pwr_x08'];face('pwr_x08_f',X08,o+(0,-XH,0),(0,0,-1),(1,0,0),(0,-1,0));face('pwr_x08_e',[(k,-a,b) for k,a,b in X08],o+(0,XH,0),(0,0,1),(1,0,0),(0,1,0))
RP=2.8;RY=.12+.35+1.3            # relay spacing; front of plate to middle of relay
G=P['lamp_relay_group'];RX={'lamp_tns_relay':G[0]-RP,'lamp_head_relay':G[0],'other':G[0]+RP}
dn=((1,0,0),(0,-1,0),(0,0,-1))
face('lamp_head_relay_plug',REL('R/Y','R/B@A','R/B@C','B/L'),(RX['lamp_head_relay'],G[1]+RY,G[2]-2),*dn)
face('lamp_tns_relay_plug',REL('LG','LG/R@A','LG/R@C','Y/G'),(RX['lamp_tns_relay'],G[1]+RY,G[2]-2),*dn)
for s,a in(('',['W','R/Y']),('_r',['W','G'])):o,r,u,d=frame_('lamp_high'+s,(0,0,1));face('lamp_high_plug'+s,[(a[0],-.48,0),(a[1],.48,0)],o+d*BACK,r,u,d)
for s,a in(('',['R/Y','B']),('_r',['G','B'])):o,r,u,d=frame_('lamp_low'+s,(0,1,0));face('lamp_low_plug'+s,[(a[0],0,.34),(a[1],0,-.34)],o+d*BACK,r,u,d)
for s,a in(('','G/B'),('_r','G/W')):o,r,u,d=frame_('lamp_turn'+s,(0,0,1));face('lamp_turn_plug'+s,[(a,-.46,0),('B',0,0),('R/B',.46,0)],o+d*1.6,r,u,d)
MS=2.05                          # length of the marker's bulb socket
for s in('','_r'):o,r,u,d=frame_('lamp_marker'+s,(0,0,1));face('lamp_marker_plug'+s,[('B',-.33,0),('R/B',.33,0)],o+d*(MS+1.5),r,u,d)
FH=2.7                           # fog light pair: half length
for s,x in(('',1),('_r',-1)):face('lamp_fog_plug'+s,[('B',-.33,0),('G/Y',.33,0)],P['lamp_fog_pair'+s]+(0,0,FH),(0,-x,0),(x,0,0),(0,0,1))
GO={n:un(PLACES[n]['out']) for n in('lamp_ground_left','lamp_ground_right')}
JC={'lamp_ground_right':['*','*','B@lamp_fog_ground_right','B@lamp_front_ground_right','B@lamp_low_ground_right'],'lamp_ground_left':['B@lamp_ground_link','B@lamp_low_ground','*','B@lamp_front_ground_left','B@lamp_fog_ground_left']}   # E D C B A
for n,k in JC.items():face(n,[(q,(i-2)*GP,0) for i,q in enumerate(k)],P[n]+GO[n]*GY_+(0,0,GZ_),np.cross((0,0,1),GO[n]),(0,0,1),GO[n])
for n,f in FACE.items():assert np.allclose(np.cross(f[2],f[3]),f[4],atol=1e-6),n
def write_cav():
    D={'_about':'Middle of every round cavity ON the wire face (cm, car axes). Push the wire end 0.3 cm further in, against out. Holes are made for the wire diameters of power.json and lights.json. KEY@... where one color sits twice in a connector.',
     '_notes':['lamp_head_relay_plug: the feed R/B ends twice, in R/B@A (coil) and R/B@C (contact). lamp_tns_relay_plug: the same for LG/R@A and LG/R@C. Split the wire in the tape just before the plug.',
               'lamp_ground_right (JC-01) has only three cavities for black wires; lamp_ground_link leaves from cavity C together with lamp_fog_ground_right: same point, join it to that wire in the tape 3 cm before the connector.',
               'lamp_ground_left (JC-03): cavity C belongs to B/L of another system (closed). lamp_ground_right: cavity D belongs to B/Y of another system (closed), E is vacant.',
               'lamp_fog_plug: only the harness half of the pair takes wires. The short cord to the lamp is part of the mesh.',
               'lamp_low_plug sits on the input of the owner-fitted lamp harness, lamp_low_plug_r is parked: both get their wires.',
               'Wires leave the relay plugs straight down; keep them at y above 28.7 for the first 3 cm (bracket plate in front).']}
    for n,(cs,o,r,u,d) in FACE.items():D[n]={'out':[round(float(q),5) for q in d],'cavities':{k:[round(float(q),4) for q in o+r*a+u*b] for k,a,b,w in cs if w}}
    c=D['lamp_ground_right']['cavities'];c['B@lamp_ground_link']=c['B@lamp_fog_ground_right']
    for n in('lamp_ground_left','lamp_ground_right'):D[n+'_ring']={'out':[0,0,1],'cavities':{'ring':[float(q) for q in P[n]]}}
    D['lamp_relay_stud']={'out':[0,0,1],'cavities':{'stud':[float(q) for q in P['lamp_relay_stud']]}}
    json.dump(D,open(os.path.dirname(os.path.abspath(__file__))+'/w/cav_b.json','w'),indent=1)
write_cav()
# joints the body already has: same ids
BODY={'lamp_relay_bracket.nut':'power.strut_tower_stud','lamp_relay_bracket.bolt':'power.shelf_thread','pwr_x08.clip':'power.wall_clip','lamp_ground_left.thread':'power.ground.left','lamp_ground_right.thread':'power.ground.right','lamp_fog_plug.clip':'power.rail_clip.left','lamp_fog_plug_r.clip':'power.rail_clip.right'}
JO={}
def joint(i,a,b,t,at,d,size,by,src='estimate'):
    assert i not in JO,i;JO[BODY.get(i,i)]={'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in at],'dir':[round(float(q),4) for q in d],'size':size,'src':src,'by':by}
def joints():
    S='manual X-3 (order), place E-1, exact spot estimate';o=P['pwr_x08']
    joint('pwr_x08.plug','pwr_x08_f','pwr_x08_e','plug',o,(0,1,0),6.4,'itself',S);joint('pwr_x08.clip','inner_fender_right','pwr_x08_f','plug',(-64.0,o[1]-XH+.6,o[2]),(-1,0,0),.74,'itself')
    M='manual 194561227, place estimate';s=P['lamp_relay_stud'];f=P['lamp_relay_foot'];F_='lamp_relay_bracket_fasteners'
    joint('lamp_relay_bracket.stud','strut_tower_right','lamp_relay_bracket','face',s,(0,0,1),1.8,[F_],M);joint('lamp_relay_bracket.foot','inner_fender_right','lamp_relay_bracket','face',f,(0,0,1),2.0,[F_],M)
    joint('lamp_relay_bracket.nut','strut_tower_right',F_,'thread',s+(0,0,.12),(0,0,1),.6,'itself',M);joint('lamp_relay_bracket.bolt','inner_fender_right',F_,'thread',f,(0,0,1),.6,'itself',M)
    joint('lamp_relay_bracket.nut_seat','lamp_relay_bracket',F_,'rest',s+(0,0,.12),(0,0,1),1.55,'rests',M);joint('lamp_relay_bracket.bolt_seat','lamp_relay_bracket',F_,'rest',f+(0,0,.12),(0,0,1),1.45,'rests',M)
    joint('lamp_relay_cover.hooks','lamp_relay_bracket','lamp_relay_cover','plug',(G[0],G[1],G[2]+1.2),(0,0,1),[5.2,.5],'itself',M)
    for n in('lamp_head_relay','lamp_tns_relay'):
        joint(n+'.mount','lamp_relay_bracket',n,'plug',(RX[n],G[1]+.12,G[2]+.55),(0,1,0),.44,'itself',M);joint(n+'.plug',n,n+'_plug','plug',(RX[n],G[1]+RY,G[2]),(0,0,-1),2.5,'itself','manual E-1a pins')
    for s in('','_r'):
        L='left' if s=='' else 'right'
        for n,z,src in(('high',2.6,'model of the headlamp, pins manual E-1'),('turn',1.2,'model of the headlamp, pins manual E-3')):joint(f'lamp_{n}_plug{s}.socket','headlamps',f'lamp_{n}_plug{s}','plug',P[f'lamp_{n}{s}'],DR[f'lamp_{n}{s}'],z,'itself',src)
        q=('lamp_low_input','lamp_low_rest_r')[s=='_r'];h=P['lamp_low'+s];joint(q+'.band','headlamp_relay_harness',q,'clamp',LOOM[s][0],LOOM[s][1],1.4,'itself');joint('lamp_low_plug'+s+'.socket',q,'lamp_low_plug'+s,'plug',h,DR['lamp_low'+s],1.4,'itself','estimate, pins manual E-1')
        m,d=P['lamp_marker'+s],DR['lamp_marker'+s];joint('lamp_marker_socket'+s+'.boss','side_marker'+s,'lamp_marker_socket'+s,'plug',m,d,2.6,'itself');joint('lamp_marker_plug'+s+'.socket','lamp_marker_socket'+s,'lamp_marker_plug'+s,'plug',m+d*MS,d,1.3,'itself','estimate, pins manual E-3')
        joint('lamp_fog_plug'+s+'.socket','fog_lamp'+s,'lamp_fog_plug'+s,'plug',P['lamp_fog'+s],DR['lamp_fog'+s],2.07,'itself','manual 763695314, pins E-4')
        x=1 if s=='' else -1;o=P['lamp_fog_pair'+s];joint('lamp_fog_plug'+s+'.clip','frame_rail_'+L,'lamp_fog_plug'+s,'plug',(x*46.4,o[1],o[2]+CLZ),(-x,0,0),.74,'itself')
        n='lamp_ground_'+L;g=P[n];S2=('manual Y-4 point 3 with JC-03' if s=='' else 'manual Y-4 point 1 with JC-01')+', exact spot estimate';R_='frame_rail_'+L
        joint(n+'.seat',R_,n,'face',g,(0,0,1),1.3,[n+'_bolt'],S2);joint(n+'.thread',R_,n+'_bolt','thread',g,(0,0,1),.6,'itself',S2);joint(n+'.head',n,n+'_bolt','rest',g+(0,0,.1),(0,0,1),1.45,'rests',S2)
    json.dump(JO,open(os.path.dirname(os.path.abspath(__file__))+'/w/anc_b.json','w'),indent=1)
LOOM={'':((48.16,-25.23,-17.2),un((.28,.1,-1.77))),'_r':((-48.5,-25.22,-17.1),un((-.05,.02,-1)))}      # where the band sits round the owner's loom (on its middle line), and the way of the loom
LOOM2=((48.44,-25.28,-18.4),un((.33,-.15,-1)))        # second band, where the socket's two wires join the loom
CLZ=1.6                          # fog light pair: height of the clip above the middle
joints()
if 'json' in sys.argv:sys.exit()
from wp import *
import wp
mat('wire_col_B',(26,26,28),.38);mat('wire_col_W',(226,226,220),.38);mat('w_gray',(112,116,120),.45);mat('w_tape',(20,20,21),.6)
def M_(n):cs,o,r,u,d=FACE[n];return FR(o,r,u,d)
def solid(o,M):o.data.transform(M);return norm(o)
# ================================================================ X-08
CL,WL=.05,.17
XW,XT=max(-c[1] for c in FACE['pwr_x08_f'][0])+PX/2+.04,PV+.27
def x08f():
    cs,o,r,u,d=FACE['pwr_x08_f'];w,h,H=XW,XT,XH;m='w_white';full=rr(2*w,2*h,.08,2);y=h
    b=sl(full,-.6,-(H+.6),m,.05,0);b=add(b,[sl(off(full,CL+WL),0,-1.0,m,.05)]);b=add(b,[sl(off(full,CL+WL),-1.15,-1.35,m,.03)])
    b=boo(b,[bx(-.78,.78,y+.02,h+2,-1.6,1,m,0)])
    b=add(b,[bx(s*(w+CL+WL)-.08,s*(w+CL+WL)+.06,-h*.7,h*.7,-.25-.25*i,-.13-.25*i,m,.02) for i in range(3) for s in(-1,1)])
    b=add(b,[bx(s*(w-.05)-.05,s*(w-.05)+.05,h-.05,h+CL+WL,-1.35,-1.1,m,.02) for s in(-1,1)])                       # the two small ears of the drawing
    b=add(b,[bx(s*2.1-.06,s*2.1+.06,-h-.04,-h+.05,-(H+.5),-1.3,m,.02) for s in(-1,1)])
    zt=-(H+.55);zh=-(H-.55);L=[(zt,y-.06),(zt,y+.04),(zt+.3,y+.23),(zh-.32,y+.23),(zh,y+.36),(zh+.02,y+.23),(-.62,y+.23),(-.5,y+.36),(-.12,y+.36),(-.08,y+.3),(-.08,y+.2),(-.5,y+.13),(zt+.5,y+.13),(zt+.42,y-.06)]
    b=add(b,[side(L,-.5,.5,m,.02)]);b=add(b,[bx(-.45,.45,y+.3,y+.39,-.45+.12*i,-.4+.12*i,m,.015) for i in range(3)])
    b=grid(b,cs);nf=-(H+.6);b=boo(b,[bx(x-(.17 if abs(v)<.01 else .11),x+(.17 if abs(v)<.01 else .11),v-.13,v+.13,nf-.2,nf+.95,'w_hole',0) for k,x,v,q in cs])
    q=V((0,-(h+CL+WL+.28),-.6));b=add(b,[tree(q,(0,-1,0),m)]);return done('pwr_x08_f',b,M_('pwr_x08_f'))
def grid(b,cs):
    small=[c for c in cs if abs(c[2])>.01];big=[c for c in cs if abs(c[2])<.01]
    a,c=seals(small,R=.205);a2,c2=seals(big,R=.27,m='w_sealb',seg=16);b=add(b,a+a2);return boo(b,c+c2)
def x08e():
    cs,o,r,u,d=FACE['pwr_x08_e'];w,h,H=XW,XT,XH;m='w_white';y=h;zt=-(H+.75);fl=-1.35;full=rr(2*w,2*h,.08,2);O=off(full,CL+WL);top=y+.42
    b=sl(O,0,zt,m,.05);b=add(b,[sl([(-.86,h-.02),(.86,h-.02),(.86,top+.02),(.74,top+.14),(-.74,top+.14),(-.86,top+.02)],-1.15,zt,m,.03)])
    b=boo(b,[sl(off(full,CL),fl,zt-1,m,0)]);b=boo(b,[bx(-.64,.64,h-.3,top,fl,zt-1,m,0)]);b=boo(b,[bx(s*2.1-.1,s*2.1+.1,-h-.12,-h+.05,fl,zt-1,m,0) for s in(-1,1)])
    zw=-2*H+(H-.55);b=boo(b,[bx(-.56,.56,top-.2,top+1,zw-.06,zw+.42,m,0)])
    b=add(b,[bx(s*(w+CL+WL)-.08,s*(w+CL+WL)+.06,-h*.75,h*.75,-.3-.25*i,-.18-.25*i,m,.02) for i in range(3) for s in(-1,1)])
    b=add(b,[bx(s*(w+CL)-.05,s*(w+CL)+.17,h+CL+WL-.1,h+CL+WL+.14,zt+.05,-.9,m,.03) for s in(-1,1)])                       # raised corners of the drawing
    b=grid(b,cs)
    b=add(b,[loft([(x-t,v-.055),(x+t,v-.055),(x+t,v+.055),(x-t,v+.055)],[(-.022,-H),(0,-(H-.12)),(0,fl+.2)],'w_tin') for k,x,v,q in cs for t in[.1 if abs(v)<.01 else .04]]);return done('pwr_x08_e',b,M_('pwr_x08_e'))
x08f();x08e()
# ================================================================ relays
def relay_solid(x,y,z0,blades):
    m='w_relay';b=sl(rr(2.6,2.6,.16),0,.5,m,.03);b=add(b,[sl(rr(2.48,2.48,.2,4),.4,3.2,m,.12,0)])
    b=add(b,[bx(-.95,.95,1.0,1.27,.75,2.8,m,.03)]);b=boo(b,[bx(-.85,.85,1.24,2,.85,2.7,m,0)]);b=add(b,[bx(-.3,.3,1.2,1.45,.42,.6,m,.05)])
    pts=[(u,-v,k) for k,u,v in REL('a','b','c','d')]
    if blades:b=add(b,[bx(u-p,u+p,v-q,v+q,-.95,.2,'w_tin',.02) for u,v,k in pts for p,q in[(.05,.3) if k in 'ab' else (.3,.05)]])
    b=add(b,[bx(-.22,.22,-(1.3+.35+.12+.14),-1.2,.3,.8,m,.03)]);b=add(b,[bx(-.3,.3,-(1.3+.35)+.02,-1.2,.2,.9,m,.03)])          # tongue into the bracket's window, with a shoulder
    b.data.transform(Matrix.Translation((x,y,z0)));return b
def relay_plug(cs):
    m='w_black';b=sl(rr(2.6,2.6,.22),0,-1.3,m,.05);b=add(b,[sl(rr(2.5,2.5,.18),-1.2,-2.0,m,.03)]);b=add(b,[bx(s*1.3-.05,s*1.3+.04,-.8,.8,-.3-.22*i,-.18-.22*i,m,.02) for s in(-1,1) for i in range(4)])
    L=[(-.7,-1.2),(-.7,-1.33),(-1.0,-1.56),(-2.85,-1.56),(-2.85,-1.31),(-2.66,-1.31),(-2.64,-1.47),(-1.7,-1.47),(-1.35,-1.2)];b=add(b,[side(L,-.36,.36,m,.02)])
    a,c=seals(cs,R=.27,m='w_sealb',seg=16);b=add(b,a);b=boo(b,c)
    return boo(b,[bx(u-(.09 if v>.3 else .34),u+(.09 if v>.3 else .34),v-(.34 if v>.3 else .09),v+(.34 if v>.3 else .09),-3,-.9,'w_hole',0) for k,u,v,w in cs]) if any(q[3] for q in cs) else b
for n in('lamp_head_relay','lamp_tns_relay'):done(n,relay_solid(RX[n],G[1]+RY,G[2],True))
for n in('lamp_head_relay_plug','lamp_tns_relay_plug'):done(n,relay_plug(FACE[n][0]),M_(n))
def exy(p,x0,x1,m='w_sheet',b=.02):
    """outline in (y,z), extruded along x"""
    o=sl(p,x0,x1,m,b);o.data.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))));return norm(o)
def exz(p,y0,y1,m='w_sheet',b=.02):
    """outline in (x,z), extruded along y"""
    o=sl(p,y0,y1,m,b);o.data.transform(Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1))));return norm(o)
T=.12
def bracket():
    x,y,z=G;s=P['lamp_relay_stud'];f=P['lamp_relay_foot'];X0,X1=x-RP-1.45,x+RP+1.45;zb=z-2.9
    b=exz(rp([(X0,z+2.45,.3),(X0,zb,.3),(X1,zb,.3),(X1,z+2.45,.3)],3),y,y+T)
    b=add(b,[bx(X0+.6,X1-.6,y-.1,y+.05,q-.12,q+.12,'w_sheet',.05) for q in(z-1.9,)])                         # pressed stiffening rib
    # arm to the strut tower: down, bent forward, flat under the nut
    zs=s[2];zr=zs+1.55;a=.78;p=rp([(y,zb-1.2),(y,zr+T,.25),(s[1]+2.1,zr+T,.2),(s[1]+.74,zs+T,.08),(s[1]-.95,zs+T),(s[1]-.95,zs),(s[1]+.84,zs,.2),(s[1]+2.2,zr,.32),(y+T,zr,.37),(y+T,zb-1.2)],4);b=add(b,[exy(p,s[0]-a,s[0]+a)])
    b=boo(b,[sl([(s[0]+k*1.0,s[1]-1.2),(s[0]+k*.4,s[1]-1.2),(s[0]+k*1.0,s[1]-.45)],zs-1,zs+1,'w_sheet',0) for k in(-1,1)])
    # leg to the floor of the bay: at the outer end, with a turned edge, foot bent rearward
    zf=f[2];q=rp([(y,z-1.0),(y,zf,.37),(f[1]+.95,zf),(f[1]+.95,zf+T),(y+T,zf+T,.25),(y+T,z-1.0)],4);x0,x1=f[0]-.9,f[0]+.9
    b=add(b,[exy(q,x0,x1)]);b=add(b,[exz(rp([(x0,zb+2.2,.5),(X0+1.2,zb+2.2),(X0+1.2,zb,.3),(x1,zb-1.2,.5),(x1,zb-3),(x0,zb-3)],3),y,y+T)])
    b=add(b,[bx(x1-T,x1,y+.02,y+.62,zf+1.0,zb-1.6,'w_sheet',.02)])
    b=boo(b,[turn([(0,-1),(.34,-1),(.34,1),(0,1)],(*q[:2],q[2]),(0,0,1),'w_sheet',18) for q in(s,f)])
    b=boo(b,[bx(rx-.25,rx+.25,y-.2,y+.3,z+.25,z+.85,'w_sheet',0) for k,rx in RX.items() if k!='other']+[bx(x+k*RP/2-.36,x+k*RP/2+.36,y-.2,y+.3,z+1.1,z+1.55,'w_sheet',0) for k in(-1,1)]+[turn([(0,-.5),(.3,-.5),(.3,.5),(0,.5)],(rx,y,z-1.1),(0,1,0),'w_sheet',16) for rx in(x-RP/2,x+RP/2)])
    # third relay with its plug: another system, moulded on so the slot isn't empty
    b=add(b,[relay_solid(RX['other'],y+RY,z,False)]);p=relay_plug([(k,u,v,0) for k,u,v in REL('*','*','*','*')]);solid(p,FR((RX['other'],y+RY,z-1.98),*dn));b=add(b,[p])
    done('lamp_relay_bracket',b)
bracket()
s_,f_=V(P['lamp_relay_stud']),V(P['lamp_relay_foot'])
done('lamp_relay_bracket_fasteners',grp([fnut(s_+V((0,0,T)),(0,0,1)),screw(f_+V((0,0,T)),(0,0,1),1.0,1.4,.3)]))
def cover():
    x,y,z=G;m='w_black';X0,X1=x-RP-1.55,x+RP+1.55;y0,y1=y+T+.08,y+RY+1.3+.4;zt=z+3.2;p=rr(X1-X0,y1-y0,.32,4,((X0+X1)/2,(y0+y1)/2))
    b=sl(p,z+1.0,zt+.2,m,.16,.03);b=add(b,[sl(off(p,.07),z+1.0,z+1.3,m,.03)]);b=boo(b,[bx(X0-1,X1+1,y-1,y0,z,zt+2,m,0)])
    i=off(p,-.14);b=boo(b,[sl(i,z-.5,zt,m,.12)])
    b=add(b,[sl(rr(X1-X0-1.1,y1-y0-1.0,.2,3,((X0+X1)/2,(y0+y1)/2)),zt+.1,zt+.27,m,.05,0)])                       # raised field on top
    for k in(-1,1):
        c=x+k*RP/2;L=[(y0+.1,z+2.95),(y-.2,z+2.95,.12),(y-.2,z+.95),(y-.06,z+.95),(y+.09,z+1.22),(y+.09,z+1.3),(y-.05,z+1.34),(y-.05,z+2.75,.1),(y0+.1,z+2.75)];b=add(b,[exy(rp(L,3),c-.3,c+.3,m)])       # spring hook over the plate's upper edge
        b=add(b,[bx(c-.3,c+.3,y-.3,y-.12,z+1.7+.2*j,z+1.78+.2*j,m,.02) for j in range(3)])
    for k,e in((-1,X0),(1,X1)):b=add(b,[bx(e-.08 if k<0 else e-.05,e+.05 if k<0 else e+.08,(y0+y1)/2-.5+.4*j-.1,(y0+y1)/2-.5+.4*j+.1,z+1.6,z+2.6,m,.03) for j in range(3)])
    done('lamp_relay_cover',b)
cover()
# ================================================================ small sealed plugs. local: wire face z 0, socket end at z -T1, sleeve on to -(T1+S)
def lplug(cs,w,h,T1,S,m,nub=None,ears=0,feet=0,R=.2,seal='w_seal',oval=False,lw=.36,bw=None,nubd=1.0,slots=True):
    """w, h: the socket it goes over. nub: height of the socket's latch nub above its side"""
    c=.04;t=.15;W,H=w+2*c+2*t,h+2*c+2*t;r=min(W,H)/2-.02 if oval else .22;n=6 if oval else 3
    us=[q[1] for q in cs];vs=[q[2] for q in cs];bw=bw or max(us)-min(us)+2*R+.32;bh=max(vs)-min(vs)+2*R+.32
    b=sl(rr(bw,bh,min(bw,bh)/2-.02 if oval else .16,6 if oval else 3),0,-T1+.1,m,.05)
    b=add(b,[sl(rr(W,H,r if not oval else .3,n),-(T1-.3),-(T1+S),m,.05)]);b=add(b,[sl(rr(min(W,bw+.22),min(H,bh+.22),.2,3),-(T1-.62),-(T1-.2),m,.05,.05)])
    b=add(b,[bx(k*bw/2-.05,k*bw/2+.05,-bh*.28,bh*.28,-.28-.2*i,-.17-.2*i,m,.02) for k in(-1,1) for i in range(3)])
    top=h/2+c;nz=nub or .16
    b=add(b,[bx(-lw-.17,lw+.17,top-.02,top+nz+.2,-(T1+S),-(T1-.25),m,.05)])                                             # hood over the nub
    b=boo(b,[sl(rr(w+2*c,h+2*c,.12,2),-T1,-(T1+S+1),m,0)]);b=boo(b,[bx(-lw-.03,lw+.03,top-.1,top+nz+.04,-(T1-.06),-(T1+S+1),m,0)])
    yb=bh/2;yt=top+nz+.2;zk=-(T1+.02)
    if nub:b=boo(b,[bx(-lw+.06,lw-.06,top+nz-.05,yt+.3,-(T1+min(S,nubd)-.06),zk-.02,m,0)])                                                # window: the nub shows
    L=[(-(T1-.3),yt-.12),(-(T1-.3),yt),(-.62,yt+.02),(-.5,yt+.12),(-.12,yt+.12),(-.08,yt+.05),(-.08,yt-.04),(-.5,yt-.1),(-(T1-.55),yt-.12)]
    b=add(b,[side(L,-lw,lw,m,.02)]);b=add(b,[bx(-lw+.05,lw-.05,yt+.06,yt+.15,-.44+.12*i,-.39+.12*i,m,.015) for i in range(3)])
    if yb+.02<yt-.14:b=add(b,[bx(k*(lw-.06)-.05,k*(lw-.06)+.05,yb-.06,yt-.06,-(T1-.35),-(T1-.75),m,.02) for k in(-1,1)])               # two posts under the lever
    if ears:b=add(b,[bx(k*W/2-.05,k*W/2+.16,-.2,.2,-(T1+S*.7),-(T1-.2),m,.04) for k in(-1,1)])
    if feet:b=add(b,[bx(k*W*.28-.12,k*W*.28+.12,-H/2-.13,-H/2+.05,-(T1+S*.8),-(T1-.2),m,.03) for k in(-1,1)])
    a,q=seals(cs,R=R,m=seal,seg=14);b=add(b,a);b=boo(b,q);return b if not slots else boo(b,[bx(u-.1,u+.1,v-.1,v+.1,-(T1+.3),-(T1-.4),'w_hole',0) for k,u,v,_ in cs])
for s,w in(('',2.70),('_r',3.0)):done('lamp_high_plug'+s,lplug(FACE['lamp_high_plug'+s][0],w,2.6,BACK,.9,'w_black',nub=.2,R=.26,seal='w_sealb',oval=True),M_('lamp_high_plug'+s))
def smooth(p,k=8):
    p=[V(q) for q in p];o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for j in range(k):t=j/k;o.append(((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)/2)
    return o+[p[-1]]
LW,LH=1.0,1.45                   # block that takes the low beam plug
for s in('','_r'):
    done('lamp_low_plug'+s,lplug(FACE['lamp_low_plug'+s][0],LW,LH,BACK,.85,'w_black',nub=.16,R=.25,seal='w_sealb'),M_('lamp_low_plug'+s))
    done('lamp_turn_plug'+s,lplug(FACE['lamp_turn_plug'+s][0],1.2,1.0,1.6,1.2,'w_gray',R=.19,oval=True,ears=1,lw=.3),M_('lamp_turn_plug'+s))
def lowblock(s):
    """small socket on the owner's loom, latch nub rearward, band round the loom"""
    n=('lamp_low_input','lamp_low_rest_r')[s=='_r'];o,r,u,d=frame_('lamp_low'+s,(0,1,0));m='w_black';M=FR(o,r,u,d);l,ld=LOOM[s];l=V(l);ld=V(ld)
    b=sl(rr(LW,LH,.12,2),0,-2.0,m,.05);b=add(b,[sl(rr(LW+.3,LH+.3,.15,2),-.95,-1.15,m,.04)]);b=add(b,[bx(-.28,.28,LH/2-.05,LH/2+.16,-.8,-.1,m,.05)]);b=boo(b,[bx(-LW/2+.13,LW/2-.13,v-.22,v+.22,-.6,1,'w_hole',0) for v in(.34,-.34)] if s=='' else [bx(-.25,.25,-.4,.4,-.3,1,'w_hole',0)])
    if s=='':b=add(b,[bx(-.05,.05,v-.12,v+.12,-.7,-.08,'w_tin',.02) for v in(.34,-.34)])
    b.data.transform(M);norm(b)
    R=.71;q=turn([(0,-.7),(R+.13,-.7),(R+.16,-.62),(R+.16,.62),(R+.13,.7),(0,.7)],l,ld,'w_tape',28)
    b=add(b,[bx(l.x-.38,l.x+.38,l.y+.3,o[1]-LH/2+.1,o[2]-1.9,o[2]-1.2,m,.05)]);b=add(b,[q])                         # arm from the block to the band
    if s=='':
        q,qd=V(LOOM2[0]),V(LOOM2[1]);b=add(b,[turn([(0,-.42),(R+.12,-.42),(R+.15,-.35),(R+.15,.35),(R+.12,.42),(0,.42)],q,qd,'w_tape',28)])
        for k in(-1,1):b=add(b,[tube(smooth([(o[0]+k*.2,o[1]-.15,o[2]-1.8),(o[0]+k*.2,o[1]-.17,o[2]-2.25),(q.x+k*.2,q.y+1.0,q.z-.05),(q.x+k*.2,q.y+.72,q.z-.2)],4),.15,'wire_col_B',10)])       # two wires into the loom
        b=boo(b,[turn([(0,-1),(R,-1),(R,1),(0,1)],q,qd,'w_tape',28)])
    b=boo(b,[turn([(0,-.9),(R,-.9),(R,.9),(0,.9)],l,ld,'w_tape',28)]);done(n,b)
lowblock('');lowblock('_r')
# ================================================================ side marker: bulb socket (turns into the round boss) and plug
MW,MH=1.25,.85
def marker(s):
    o,r,u,d=frame_('lamp_marker'+s,(0,0,1));M=FR(o,r,u,d);m='w_gray'
    b=turn([(0,0),(1.12,0),(1.2,.05),(1.2,.17),(1.1,.22),(0,.22)],(0,0,0),(0,0,1),'w_rub',32);b=add(b,[turn([(0,.18),(1.3,.18),(1.34,.23),(1.34,.42),(1.28,.48),(.95,.52),(.9,.6),(.86,.95),(.8,1.0),(0,1.0)],(0,0,0),(0,0,1),m,32)])
    b=add(b,[bx(k*.75-.45,k*.75+.45,-.11,.11,.4,1.15,m,.05) for k in(-1,1)])                       # wings to turn it by
    b=add(b,[sl(rr(MW,MH,.15,3),.9,MS,m,.05)]);b=add(b,[bx(-.27,.27,MH/2-.05,MH/2+.15,MS-.8,MS-.12,m,.05)]);b=boo(b,[sl(rr(MW-.24,MH-.24,.1,2),MS-.6,MS+1,'w_hole',0)]);b=add(b,[bx(k*.33-.05,k*.33+.05,-.13,.13,MS-.7,MS-.06,'w_tin',.02) for k in(-1,1)]);done('lamp_marker_socket'+s,b,M)
    done('lamp_marker_plug'+s,lplug(FACE['lamp_marker_plug'+s][0],MW,MH,1.5,.85,m,nub=.15,R=.2,feet=1,lw=.31),M_('lamp_marker_plug'+s))
marker('');marker('_r')
# ================================================================ fog light: plug pair on the frame rail, short cord, plug on the lamp
def fog(s):
    n='lamp_fog_plug'+s;x=1 if s=='' else -1;m='w_gray';cs,o,r,u,d=FACE[n];mid=V(P['lamp_fog_pair'+s])
    # harness half: goes over the short half's nose. u side that carries the latch looks away from the rail, the clip sits opposite
    w,h=1.35,.95;a=lplug(cs,w,h,FH-.4,1.0,m,nub=.15,R=.2,lw=.31,slots=False);B=h/2+.04+.15;a=add(a,[tree((0,-(B+.28),-(FH-CLZ)),(0,-1,0),m)]);
    a=add(a,[bx(-.3,.3,-B-.05,-B+.45,-(FH-CLZ)-.3,-(FH-CLZ)+.3,m,.03)]);solid(a,FR(o,r,u,d))
    # short half, mirrored: B, W
    c2=[('B',.33,0,.28),('W',-.33,0,.28)];b=sl(rr(w,h,.12,2),-1.5,-(FH+.42),m,.05);b=add(b,[sl(rr(w+.3,h+.3,.16,3),0,-1.4,m,.05)]);b=add(b,[sl(rr(w+.36,h+.36,.16,3),-1.33,-1.62,m,.04)]);b=add(b,[bx(-.27,.27,h/2-.05,h/2+.15,-(FH+.3),-(FH-.45),m,.05)])
    b=add(b,[bx(k*(w/2+.15)-.05,k*(w/2+.15)+.05,-.3,.3,-.3-.2*i,-.18-.2*i,m,.02) for k in(-1,1) for i in range(4)]);q,k_=seals(c2,R=.2);b=add(b,q);b=boo(b,k_);e1=mid-V((0,0,FH));solid(b,FR(e1,tuple(-V(r)),u,(0,0,-1)))
    # lamp end: from below on the socket of the fog light, latch rearward
    p0,r3,u3,d3=frame_('lamp_fog'+s,(0,1,0));c3=[('W',-.34,0,.28),('B',.34,0,.28)];L=lplug(c3,2.07,1.44,1.6,.58,'w_black',nub=.27,R=.22,seal='w_sealb',lw=.42,ears=1,nubd=2,bw=1.7);L=boo(L,[bx(-.45,.45,.6,1.08,-1.7,-1.46,'w_black',0),bx(-3,3,-2,-.70,-4,-1.62,'w_black',0)]);solid(L,FR(p0+d3*1.6,r3,u3,d3));e2=V(p0)+V(d3)*1.6
    path=smooth([e1+V((0,0,.0)),e1+V((0,0,-1.2)),V((x*48.9,-33.1,-37.5)),V((x*52.2,-33.6,-43)),V((x*55.6,-34.2,-49.5)),V((x*56.4,-35.4,-53.2)),V((x*56.47,-37.0,-54.0)),e2+V((0,0,-1.2)),e2],5)
    # the two wires, side by side at both ends, in a black sleeve between
    N=len(path);W=[]
    U1=V(r).normalized();U3=V((1,0,0))
    for col,k in(('B',1),('W',-1)):
        q=[]                                                     # sideways from the middle line: turns from the pair's direction to the lamp's, close together inside the sleeve
        for i,pp in enumerate(path):
            t=i/(N-1);v=-U1*k*(1-t)-U3*k*t;v=v.normalized() if v.length>.05 else U3*k;q.append(pp+v*(.145+.19*((1-min(1,i/6))**1.5+(1-min(1,(N-1-i)/6))**1.5)))
        q[0]=e1+V((0,0,.3))-U1*(k*.33);q[-1]=e2+V((0,0,.3))-U3*(k*.34);W.append(tube(q,.136,'wire_col_'+col,10))
    sl_=path[6:-5];z=tube(sl_,.33,'w_tape',14)
    g=add(a,[b]);g=add(g,[z]);g=add(g,W);g=add(g,[L]);done(n,g)
fog('');fog('_r')
# ================================================================ ground points 1 and 3 with joint connector (same shape as wire_ground_joint, ground 2)
def gjoint(n):
    m='w_white';w=5*GP+.34;h=1.1;b=ground(False);b=boo(b,[turn([(0,-1),(.33,-1),(.33,1),(0,1)],(0,0,0),(0,0,1),'w_tin',18)])
    c=sl(rr(w,h,.1),0,-1.3,m,.05);c=add(c,[sl(rr(w+.22,h+.22,.14),-.95,-2.1,m,.05)]);c=add(c,[bx(x-.17,x+.17,h/2-.02,h/2+.17,-.9,-.2,m,.03) for x in(-GP,GP)]+[bx(-.4,.4,h/2-.02,h/2+.24,-1.9,-1.1,m,.04)])
    c=add(c,[bx(s*(w/2+.11)-.05,s*(w/2+.11)+.05,-.4,.4,-1.3-.2*i,-1.2-.2*i,m,.02) for s in(-1,1) for i in range(4)]);q,k=seals(FACE[n][0]);c=add(c,q);c=boo(c,k);c.data.transform(M_(n));norm(c)
    y1=GY_-2.1;p=[]
    for i in range(17):t=i/16;f=min(1,max(0,(t-.18)/.64));p.append((0,1.25+(y1+.25-1.25)*t,.27+(GZ_-.27)*f*f*(3-2*f)))
    R=FR(P[n],np.cross(GO[n],(0,0,1)),GO[n],(0,0,1));t=tube(p,.136,'wire_col_B');t.data.transform(R);norm(t);b.data.transform(R);norm(b);c=add(c,[t]);done(n,add(c,[b]))
    done(n+'_bolt',screw(V(P[n])+V((0,0,.1)),(0,0,1),1.0,1.3,.3))
gjoint('lamp_ground_left');gjoint('lamp_ground_right')
# ================================================================ save
def islands(o):
    p=list(range(len(o.data.vertices)))
    def f(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for e in o.data.edges:p[f(e.vertices[0])]=f(e.vertices[1])
    g={}
    for v in o.data.vertices:g.setdefault(f(v.index),[]).append(v.co)
    if len(g)>1 and not o.name.endswith('s'):
        for q in g.values():print('   piece',len(q),[[round(h(v[i] for v in q),2) for h in(min,max)] for i in range(3)])
    return len(g)
def mcol(m):return tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) if m.use_nodes else tuple(m.diffuse_color[:3])
tot=0;MESH={}
for o in PARTS:                                              # the bay may have 130 000 triangles in all
    if len(o.data.polygons)>700:w=o.modifiers.new('d','DECIMATE');w.ratio=.66;w.use_collapse_triangulate=True;app(o);sm(o,32);w=o.modifiers.new('w','WEIGHTED_NORMAL');w.keep_sharp=True;app(o)
    o.data.calc_loop_triangles();t=len(o.data.loop_triangles);tot+=t;q=[v.co for v in o.data.vertices];bm=bmesh.new();bm.from_mesh(o.data);nm=sum(not e.is_manifold for e in bm.edges);bm.free()
    print(f'{o.name:30}{t:6} tris {islands(o)} pieces {nm:3} open',[[round(f(v[i] for v in q),2) for f in(min,max)] for i in range(3)])
    MESH[o.name]=(np.array([tuple(v.co) for v in o.data.vertices]),np.array([tuple(t.vertices) for t in o.data.loop_triangles]),[mcol(o.data.materials[t.material_index]) for t in o.data.loop_triangles])
print('TOTAL',tot,len(PARTS))
for o in list(bpy.data.objects):
    if o not in PARTS:print('leftover',o.name);bpy.data.objects.remove(o)
bpy.data.libraries.write(OUT+'/w/b.blend',set(PARTS),fake_user=True)
import pickle;pickle.dump(MESH,open(OUT+'/w/mine_b.pkl','wb'))
