"""Battery, its tray, hold-down, vent, cable ends and ground bolt (zone back; the starter and alternator parts belong to the bay).
Run:  python3 ../../../../power/model/battery.py    builds these parts, lays the two battery cables and puts all of it into x_power.blend and anchors.json
cm, car axes (x driver's side, y rearward, z up), final places. Move a part: change one line of PLACES."""
import sys,os,json,math,numpy as np
OUT=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,OUT)
# ================================================================ PLACES: one point and direction per part
PLACES={
 'starter':   ((-14.3,39.0,-36.2),(0,1,0)),      # shaft axis in the mounting face; dir = where the pinion points
 'alt_ring':  ((-20.38,8.8,-31.45),(0,1,0)),     # on top of the nut that `alternator` already has on its B stud
 'alt_plug':  ((-20.89,9.22,-35.34),(0,1,0)),    # mouth of the socket in `alternator`
 'battery':   ((-57.3,288.3,-43.9),(0,0,1)),     # middle of the tray, floor of the battery well. x, y and the lid's height from the scan of the trunk, the floor from the battery's height
 'bat_ground':((-58.0,303.0,-43.9),(0,0,1)),     # bolt in the trunk floor, estimate
 'vent_hole': ((-51.5,301.6,-43.9),(0,0,-1)),    # hole in the trunk floor, estimate
}
P={k:np.array(v[0],float) for k,v in PLACES.items()}
S=P['starter'];T=np.array([-11.16,-38.76]);TR=2.36        # T: blind tube on `gearbox`, where its model has the starter; the starter's nose passes beside it
def s(dx,y,dz):
    """starter: dx to the driver's side, y as built at 39.0, dz up"""
    return np.array([S[0]+dx,S[1]+y-39,S[2]+dz])
EAR=dict(A=(2.4,4.1),B=(-4.3,2.65),C=(-3.8,-3.8))         # read from drawing 566409745: holes of the plate from the middle of the opening, scale from the motor's diameter
SO=(-.6,5.85);BT=(SO[0],SO[1]+.95);MT=(SO[0],SO[1]-1.0);ST=(SO[0]+1.3,SO[1]-.75)      # solenoid axis, studs B and M, blade S
BD=np.array([-.3,0,.954]);BU=np.array([.954,0,.3]);BL=3.5;BY=27.0                     # starter boot: way of the cables, across, length, y of the barrel
AD=np.array([-.35,0,.937]);AL=2.7                                                     # alternator ring: way of the wire, length
B=P['battery'];TH=.9;ZC=B[2]+TH;ZT=ZC+16.28;LX,LY=12.8,19.7                             # tray height, battery bottom, lid, size
PX,PY=B[0]-3.0,(B[1]-7.8,B[1]+7.8)                                                     # posts on the outer side, + in front (scan)
CX=B[0]+1.7;RZ=ZT+.12+.3                                                               # covers; axis of the hold-down rod
SX=-42.2;HX=-66.9;RAIL=RZ-.3;WALL=(-70.52,.275)                                         # hold-down bolt in the top of the frame rail (scan), outer bracket, the wall it is welded to: x at the battery's middle, slope along y
G=P['bat_ground'];GD=np.array([-.95,-.312,0]);PD=np.array([-.86,-.51,0]);MD=np.array([-.7,.714,0]);H=P['vent_hole']                   # GD, PD, MD: ways of the cables from the ground bolt, the positive and the negative post
r4=lambda p:[round(float(q),4) for q in p]
def cavities():
    bz=s(BT[0],BY,BT[1])
    D={'_about':'Middle of every round cavity ON the wire face (cm, car axes). Push the wire end 0.3 cm further in, against out. KEY@wire_name where one color sits twice.',
     '_notes':['pwr_starter_boot: two cables side by side, 1.3 (battery) and 0.9 (fuse box) thick.','pwr_battery_plus / _minus / pwr_ground_battery_bolt / pwr_alt_ring: the wire face is the open end of the boot or barrel.',
               'stud entries (key stud): middle of the seat of the ring, out = way of the stud.'],
     'pwr_starter_boot':{'out':r4(BD),'cavities':{'B@pwr_cable_battery':r4(bz+BD*BL-BU*.47),'B@pwr_cable_fuse':r4(bz+BD*BL+BU*.67)}},
     'pwr_starter_plug':{'out':[0,-1,0],'cavities':{'B/R':r4(s(ST[0],25.9,ST[1]))}},
     'pwr_alt_ring':{'out':r4(AD),'cavities':{'W':r4(P['alt_ring']+(0,.3,0)+AD*AL)}},
     'pwr_alt_plug':{'out':[0,1,0],'cavities':{'GY/R':r4(P['alt_plug']+(.615,1.05,0)),'GY':r4(P['alt_plug']+(-.615,1.05,0))}},
     'pwr_battery_plus':{'out':r4(PD),'cavities':{'B':r4(np.array((PX,PY[0],ZT+.9))+PD*4.2)}},
     'pwr_battery_minus':{'out':r4(MD),'cavities':{'B':r4(np.array((PX,PY[1],ZT+.9))+MD*3.9)}},
     'pwr_ground_battery_bolt':{'out':r4(GD),'cavities':{'B':r4(G+GD*3.0+(0,0,.68))}},
     'pwr_starter':{'out':[0,-1,0],'cavities':{'stud':r4(s(BT[0],27.6,BT[1])),'blade_s':r4(s(ST[0],27.2,ST[1]))}},
     'pwr_battery':{'out':[0,0,1],'cavities':{'stud_plus':r4((PX,PY[0],ZT+.9)),'stud_minus':r4((PX,PY[1],ZT+.9))}}}
    D={k:v for k,v in D.items() if k[0]=='_' or 'batter' in k}
    json.dump(D,open(OUT+'/w/cav_a.json','w'),indent=1);return D
JO={}
def J(i,a,b,t,at,d,size,by,src='estimate',**k):JO['pwr.'+i]={'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in at],'dir':[round(float(q),3) for q in d],'size':size,'src':src,'by':by,**k}
def anchors():
    m1='manual 566409745';m2='manual 560093114';m3='manual 563424498'
    c=S+(0,0,0)
    J('starter_housing.gearbox','gearbox','pwr_starter_housing','weld',(T[0]-2.36*.77,41.5,T[1]+2.36*.64),(-.77,0,.64),4.0,'weld','estimate')
    J('starter.mount','pwr_starter_housing','pwr_starter','face',s(-3.2,39,-1.8),(0,-1,0),2.0,['pwr_starter_bolts'],m1)
    for k,(x,z) in EAR.items():
        J(f'starter.bolt_{k}.head','pwr_starter_housing' if k!='C' else 'pwr_starter','pwr_starter_bolts','rest',s(x,40.4 if k!='C' else 37.6,z),(0,1 if k!='C' else -1,0),2.0,'rests',m1)
        if k!='C':J(f'starter.bolt_{k}','pwr_starter','pwr_starter_bolts','thread',s(x,38,z),(0,-1,0),1.0,'itself',m1)
    J('starter.bolt_C','pwr_starter_bolt_nut','pwr_starter_bolts','thread',s(*[EAR['C'][0],41.0,EAR['C'][1]]),(0,1,0),1.0,'itself',m1)
    J('starter.bolt_nut','pwr_starter_housing','pwr_starter_bolt_nut','face',s(EAR['C'][0],40.4,EAR['C'][1]),(0,1,0),2.0,['pwr_starter_bolts'],m1)
    J('starter.b_ring','pwr_starter','pwr_starter_boot','face',s(BT[0],27.6,BT[1]),(0,-1,0),1.5,['pwr_starter_nut'],m1)
    J('starter.b_nut','pwr_starter','pwr_starter_nut','thread',s(BT[0],27.0,BT[1]),(0,-1,0),.8,'itself',m1);J('starter.b_nut_seat','pwr_starter_boot','pwr_starter_nut','rest',s(BT[0],27.4,BT[1]),(0,-1,0),1.7,'rests',m1)
    J('starter.s_plug','pwr_starter','pwr_starter_plug','plug',s(ST[0],27.6,ST[1]),(0,-1,0),.7,'itself',m1)
    a=P['alt_ring'];J('alt.ring','alternator','pwr_alt_ring','face',a,(0,1,0),1.2,['pwr_alt_nut'],m3);J('alt.nut','alternator','pwr_alt_nut','thread',a+(0,.35,0),(0,1,0),.8,'itself',m3);J('alt.nut_seat','pwr_alt_ring','pwr_alt_nut','rest',a+(0,.2,0),(0,1,0),1.6,'rests',m3)
    J('alt.plug','alternator','pwr_alt_plug','plug',P['alt_plug'],(0,1,0),2.4,'itself',m3)
    J('battery.tray','trunk_floor','pwr_battery_tray','face',B,(0,0,1),[13.5,20.3],['pwr_battery_clamp'],m2);J('battery.seat','pwr_battery_tray','pwr_battery','face',(B[0],B[1],ZC),(0,0,1),[12.5,19.4],['pwr_battery_clamp'],m2)
    J('battery.strap','rear_corner_right','pwr_battery_mounts','weld',(WALL[0]+.1,B[1],RZ-4.6),np.array((1,-WALL[1],0))/math.hypot(1,WALL[1]),[3.0,3.0],'weld','estimate')
    J('battery.clamp','trunk_floor','pwr_battery_clamp','face',(SX,B[1],RAIL),(0,0,1),2.0,['pwr_battery_clamp_bolt'],'scan');J('battery.clamp_hook','pwr_battery_mounts','pwr_battery_clamp','bore',(HX,B[1],RZ),(-1,0,0),.7,'itself',m2)
    J('battery.clamp_bolt','trunk_floor','pwr_battery_clamp_bolt','thread',(SX,B[1],RAIL-.2),(0,0,1),.8,'itself',m2+', 8.9-13.7 N·m');J('battery.clamp_bolt_seat','pwr_battery_clamp','pwr_battery_clamp_bolt','rest',(SX,B[1],RZ+.3),(0,0,1),1.7,'rests',m2)
    J('battery.clamp_pads','pwr_battery','pwr_battery_clamp','rest',(B[0]+LX/2-.8,B[1],ZT),(0,0,1),[1.5,5.0],'rests',m2)
    J('battery.plus','pwr_battery','pwr_battery_plus','bore',(PX,PY[0],ZT+.9),(0,0,1),1.5,'itself',m2);J('battery.minus','pwr_battery','pwr_battery_minus','bore',(PX,PY[1],ZT+.9),(0,0,1),1.4,'itself',m2)
    J('battery.vent_front','pwr_battery','pwr_battery_vent','nipple',(CX,B[1]-7.3,ZT+.6),(0,-1,0),.55,'itself',m2);J('battery.vent_rear','pwr_battery','pwr_battery_vent','nipple',(CX,B[1]+7.3,ZT+.6),(0,1,0),.55,'itself',m2)
    J('battery.vent_hole','trunk_floor','pwr_battery_vent','plug',H,(0,0,-1),1.3,'itself',m2)
    J('battery.ground','trunk_floor','pwr_ground_battery_bolt','thread',G,(0,0,1),.8,'itself','estimate')
    for k in list(JO):
        if 'battery' not in k:JO.pop(k)
    json.dump(JO,open(OUT+'/w/anch_a.json','w'),indent=1,ensure_ascii=False)
CAV=cavities();anchors()
if 'json' in sys.argv:sys.exit()
from h import *
yl=lambda x,z,pr,y0,mt,n=40:turn([(r,y0-y) for r,y in pr],s(x,y0,z),(0,-1,0),mt,n)          # lathe on a line parallel to the starter axis, profile (r, y)
def cyl(x,z,ya,yb,r,mt,n=24,r2=-1):return paint(rod(s(x,ya,z),s(x,yb,z),r,n,r2),mt)
# ================================================================ battery
def battery():
    x,y=B[0],B[1];k='pwr_case';F=Zu(x,y,0);g=[sl(rr(LX-.4,LY-.4,.45,4),ZC,ZT-1.7,F,k,.12),sl(rr(LX-.1,LY-.1,.5,4),ZC,ZC+1.1,F,k,.12),sl(rr(LX,LY,.55,4),ZT-2.0,ZT,F,'pwr_lid',.18,.08)]
    g+=[sl(rr(LX-1.0,LY-1.0,.4,4),ZT-.1,ZT+.0+.001,F,'pwr_lid',0)][:0]
    sx=x+LX/2-.2
    g+=[bx(sx-.05,sx+.06,y-6.6,y+6.6,ZC+3.6,ZC+11.4,'w_mark',.03)]                                                          # plain label towards the middle of the car
    g+=[text('12V',4.6,.05,FR((sx+.05,y,ZC+7.5),(0,1,0),(0,0,1),(1,0,0)),'w_ink')]
    for q in(-1,1):                                                                                                         # recessed fields on both ends
        g+=[bx(x+q2*4.6-.2,x+q2*4.6+.2,y+q*(LY/2-.25)-.12,y+q*(LY/2-.25)+.12,ZC+1.3,ZT-2.2,k,.06) for q2 in(-1,1)]+[bx(x-4.6,x+4.6,y+q*(LY/2-.25)-.12,y+q*(LY/2-.25)+.12,z,z+.4,k,.06) for z in(ZC+1.6,ZC+12.0)]
    for q in(-1,1):                                                                                                         # two covers, prying notch, breather nipple at the outer end
        a,b=sorted((y+q*.85,y+q*6.95));c=[sl(rr(3.0,b-a,.25,3,(CX,(a+b)/2)),ZT-.1,ZT+1.15,Zu(0,0,0),'pwr_lid',.16)]
        c=cut(c[0],[bx(CX-.05,CX+.05,a+.5,b-.5,ZT+1.05,ZT+2,'pwr_lid',0),bx(CX+1.2,CX+2,(a+b)/2-1,(a+b)/2+1,ZT+.0,ZT+.3,'w_hole',0)]);g+=[c]
        g+=[turn([(0,-.2),(.45,-.2),(.45,.15),(.24,.2),(.24,1.0),(.26,1.05),(.24,1.3),(.18,1.35),(0,1.35)],(CX,y+q*6.95,ZT+.6),(0,q,0),'pwr_lid',18)]
    for (py,r1,sgn) in((PY[0],.77,'+'),(PY[1],.72,'-')):
        g+=[turn([(0,-.1),(1.15,-.1),(1.15,.08),(1.05,.16),(0,.16)],(PX,py,ZT),(0,0,1),'pwr_lid',32),turn([(0,0),(r1+.12,0),(r1+.12,.24),(r1,.3),(r1-.09,1.8),(r1-.19,1.9),(0,1.9)],(PX,py,ZT),(0,0,1),'pwr_lead',28)]
        e=py+(1.75 if sgn=='+' else -1.75);g+=[bx(PX-.5,PX+.5,e-.13,e+.13,ZT-.05,ZT+.06,'w_mark',.02)]+([bx(PX-.13,PX+.13,e-.5,e+.5,ZT-.05,ZT+.06,'w_mark',.02)] if sgn=='+' else [])
    return union(g)
done('pwr_battery',battery(),'pwr_case')
def tray():
    x,y,z=B;k='w_black';F=Zu(x,y,z);O=rr(13.5,20.3,.6,4)
    g=sl(O,TH-.3,TH,F,k,.05);rim=sl(O,.0,TH+.75,F,k,.06)-sl(rr(13.0,19.8,.4,4),-.5,3,F,k,0)
    g=union([g,rim]);d=[(x,y+q*5.1) for q in(-1,1)]
    g=cut(g,[turn([(0,-1),(3.9,-1),(3.9,TH-.35),(3.9,TH+.5),(0,TH+.5)],(a,b,z),(0,0,1),k,44) for a,b in d])
    g=union([g]+[turn([(4.0,TH),(3.8,TH-.02),(3.0,.25),(1.7,.25),(1.6,.18),(1.6,0),(3.05,0),(3.15,.06),(4.0,TH-.3)],(a,b,z),(0,0,1),k,44) for a,b in d])   # two dished feet with a drain hole
    for q in(-1,1):g=union([g,sl(rp([(-1.6,0),(-1.6,2.3,.3),(-.9,2.3,.2),(-.9,1.75,.15),(.9,1.75,.15),(.9,2.3,.2),(1.6,2.3,.3),(1.6,0)],3),0,.25,FR((x+q*2.6,y+q*10.15,z+.3),(-q,0,0),(0,0,1),(0,q,0))@np.vstack([np.c_[np.eye(3),(0,0,-.25)],(0,0,0,1)]),k,.05)])
    return g
done('pwr_battery_tray',tray(),'w_black')
def mounts():
    """bracket on the outer wall that the rod hooks into: a plate along the slanted wall, an arm towards the battery, a tab with the hole"""
    k='w_sheet';y=B[1];t=.2;w=3.4;zp=RZ-3.0;F=FR((0,y-w/2,0),(1,0,0),(0,0,1),(0,-1,0))@np.vstack([np.c_[np.eye(3),(0,0,-w)],(0,0,0,1)])          # outlines (x, z)
    b=[sl(rp([(WALL[0]-.5,zp),(HX+t/2,zp,.35),(HX+t/2,RZ+1.1,.1),(HX-t/2,RZ+1.1,.1),(HX-t/2,zp+t,.18),(WALL[0]-.5,zp+t)],4),0,w,F,k,.04)]
    d=np.array((WALL[1],1,0))/math.hypot(1,WALL[1]);b+=[sl(rr(w,3.6,.4,4),-.04,t,FR((WALL[0],y,zp-1.6),d,(0,0,1),np.cross(d,(0,0,1))),k,.03)]          # plate on the wall
    b=union(b)
    return cut(b,[paint(rod((HX-2,y,RZ),(HX+2,y,RZ),.36,24),'w_hole')])
done('pwr_battery_mounts',mounts(),'w_sheet')
def clamp():
    k='w_black';y=B[1];r=.3;xi=B[0]+LX/2;xo=B[0]-LX/2
    # one rod: free end, round the bolt, across the battery, through the strap, up
    q=.72;pth=[(xi+.4,y-1.44,RZ),(SX-1.0,y-1.44,RZ)]
    arc=[(SX+.72*0+.72*math.cos(a),y+.72*math.sin(a),RZ) for a in np.linspace(-math.pi/2,math.pi/2,9)]
    path=[(xi-2.0,y-1.5,RZ),(xi-1.2,y-1.45,RZ),(xi+.6,y-.75,RZ),(SX-1.2,y-.72,RZ)]+arc+[(SX-1.2,y+.72,RZ),(xi+2.2,y+.7,RZ),(xi+.2,y+.1,RZ),(xi-1.0,y,RZ),(B[0],y,RZ),(xo+.5,y,RZ),(HX+.6,y,RZ),(HX-.45,y,RZ),(HX-.85,y,RZ+.14),(HX-1.05,y,RZ+.5),(HX-1.08,y,RZ+1.3)]
    g=[paint(pipe(path,r,14,5),k)]
    for x0,x1,d in((xi-1.7,xi+.14,1),(xo-.14,xo+1.4,-1)):                                                                      # angle plates on the edges of the lid
        a=sl(rr(x1-x0,5.0,.25,3,((x0+x1)/2,y)),ZT,ZT+.14,Zu(0,0,0),k,.03);e=x1 if d>0 else x0
        g+=[a,bx(min(e,e-d*.13),max(e,e-d*.13),y-2.5,y+2.5,ZT-1.5,ZT+.1,k,.03)]
    return union(g)
done('pwr_battery_clamp',clamp(),'w_black')
done('pwr_battery_clamp_bolt',fbolt((SX,B[1],RZ+.3),(0,0,1),1.2,.4,2.2,fl=.8),'w_zinc')
def vent():
    k='pwr_hose';z=ZT+.6;y=B[1];xi=B[0]+LX/2+1.0;zr=ZT-2.2;r=.42;Tp=(H[0],y+11.9,ZT-1.5);e=7.25
    a=[(CX,y-e,z),(CX,y-e-1.3,z),(CX+.9,y-10.6,z-.15),(xi-1.3,y-11.4,z-.9),(xi,y-9.6,zr+.5),(xi,y-7.0,zr),(xi,y,zr-.1),(xi,y+7.0,zr),(xi,y+9.4,zr+.3),Tp,(H[0]-.05,H[1]-.15,Tp[2]-2.6),(H[0],H[1],Tp[2]-6),(H[0],H[1],H[2]+6),(H[0],H[1],H[2]-3.6)]
    b=[(CX,y+e,z),(CX,y+e+1.3,z),(CX+.7,y+10.3,z-.3),(Tp[0]-1.3,Tp[1]-.1,Tp[2]+.5),Tp]
    g=[paint(pipe(a,r,16,7),k),paint(pipe(b,r,16,7),k)]
    d=np.array(Tp)-np.array((xi,y+9.4,zr+.3));d/=np.linalg.norm(d)
    g+=[turn([(0,-.95),(.52,-.95),(.56,-.88),(.56,.88),(.52,.95),(0,.95)],Tp,d,'w_black',20),turn([(0,0),(.52,0),(.56,.08),(.56,1.2),(.52,1.28),(0,1.28)],Tp,(-.93,-.07,.36),'w_black',20)]          # tee
    g+=[turn([(0,-.65),(.66,-.65),(.86,-.45),(.86,-.29),(.64,-.25),(.64,0),(1.05,0),(1.1,.08),(1.0,.22),(.62,.5),(.55,.9),(0,.9)],H,(0,0,1),'w_rub',28)]                                    # grommet
    p0=[turn([(0,-.1),(.245,-.1),(.245,1.4),(0,1.4)],(CX,y+q*7.25,z),(0,-q*-1,0),'w_hole',14) for q in(-1,1)]
    g=cut(union(g),p0+[paint(rod((H[0],H[1],H[2]-3.8),(H[0],H[1],H[2]-2.6),.27,14),'w_hole')])
    return g
done('pwr_battery_vent',vent(),'pwr_hose')
def plus():
    p=np.array((PX,PY[0],ZT));r='pwr_grey';F=Zu(*p);g=[]
    o=disc_outline([(0,0,1.62),(.55,-.1,1.5)],36)
    dome=[loft(o,[(-.02,.32),(0,.36),(0,1.95),(-.12,2.2),(-.4,2.36)],F,r),loft(rr(2.1,1.62,.6,5),[(-.05,1.0),(0,1.1),(0,2.9)],FR(p+(0,0,.99),(-1,0,0),(0,0,1),(0,-1,0)) if 0 else FR(p+(0,0,1.0),(1,0,0),(0,0,1),(0,-1,0)),r)]
    dome+=[bx(-1.2,1.2,-1.75,-1.55,.5,1.5,r,.05,F)][:0]+[sl(rr(.9,.24,.1),1.45,1.72,F@np.array([[1,0,0,.3],[0,0,1,0],[0,-1,0,1.5],[0,0,0,1]]),r,.04)][:0]
    neck=loft(rr(1.86,1.6,.76,6),[(0,2.75),(0,3.35),(-.07,3.42),(-.07,3.55),(0,3.62),(0,4.1),(-.05,4.17),(-.1,4.2)],FR(p+(0,0,.9),(1,0,0),(0,0,1),(0,-1,0)),'w_rub')
    cv=cut(union(dome),[loft(disc_outline([(0,0,1.44),(.55,-.1,1.32)],32),[(0,-.1),(0,1.95),(-.3,2.18)],F,r),bx(-.6,.6,-.5,.5,.9,2.5,r,0,FR(p+(0,0,.9),(1,0,0),(0,0,1),(0,-1,0)))])
    q=[turn([(1.1,0),(1.15,.05),(1.15,1.0),(1.1,1.05),(.74,1.05),(.77,0)],p+(0,0,.42),(0,0,1),'w_tin',32),bx(-.55,.55,1.0,3.1,-.4,.35,'w_tin',.05,F@np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,.92],[0,0,0,1]]))]
    q+=[bx(1.0,1.75,-.45,.45,.5,1.4,'w_tin',.06,F),paint(rod(p+(1.4,-1.0,.95),p+(1.4,.75,.95),.27,14),'w_zinc'),sl(hexa(.9),0,.4,FR(p+(1.4,.45,.95),(-1,0,0),(0,0,1),(0,1,0)),'w_zinc',.04)]
    lim=loft(disc_outline([(0,0,1.5),(.55,-.1,1.38)],32),[(0,-1),(0,3)],F,'w_tin');q=[q[0],q[1]]+[a^lim for a in q[2:]]
    g=cut(union([cv,neck]+q),[paint(rod((PX,PY[0]-4.4,ZT+.9),(PX,PY[0]-3.4,ZT+.9),.655,24),'w_hole')])
    return g.translate(-p).rotate((0,0,math.degrees(math.atan2(PD[1],PD[0]))+90)).translate(p)      # built towards the front, turned to where the cable comes from
done('pwr_battery_plus',plus(),'pwr_grey')
def minus():
    p=np.array((0,0,ZT));t='w_tin';F=Zu(*p)
    g=[turn([(1.1,0),(1.16,.05),(1.16,1.0),(1.1,1.05),(.69,1.05),(.72,0)],p+(0,0,.4),(0,0,1),t,36)]
    g+=[bx(a,b,-1.75,-.8,.45,1.4,t,.06,F) for a,b in((-.62,-.17),(.17,.62))]                                                  # ears of the split clamp
    g=cut(union(g),[bx(-.17,.17,-2,-.4,0,2,t,0,F)]);b=p+(0,-1.35,.93)
    g=union([g,sl(rp([(-.62,.9),(.62,.9),(.62,2.0,.2),(.5,2.4),(-.5,2.4),(-.62,2.0,.2)],3),.55,.95,F,t,.04),turn([(0,2.2),(.5,2.2),(.74,2.4),(.74,3.85),(.7,3.9),(0,3.9)],p+(0,0,.9),(0,1,0),t,24),
             fbolt(b+(.62,0,0),(1,0,0),.9,.3,2.1,fl=.7),fnut(b+(-.62,0,0),(-1,0,0),.9,.29,.55,flange=0)])
    g=union([g]+[bx(-.5,.5,-.0,.12,.66,.82,t,.03,FR(p+(0,2.75+.45*i,.9),(1,0,0),(0,1,0),(0,0,1))) for i in range(3)])           # crimps
    return cut(g,[paint(rod(p+(0,3.1,.9),p+(0,4.2,.9),.555,22),'w_hole'),paint(rod(p+(0,0,.3),p+(0,0,1.6),.705,32),t)]).rotate((0,0,math.degrees(math.atan2(MD[1],MD[0]))-90)).translate((PX,PY[1],0))      # the cable leaves to the outer rear corner
done('pwr_battery_minus',minus(),'w_tin')
def lug(p,ax,d,R,r,t,end,w,h,mt='w_tin',lift=0):
    """ring at p on a stud along ax, tongue and barrel along d; outline of the barrel w x h, from .. to end"""
    u=np.cross(ax,d);F=FR(p,d,u,ax);g=[sl(disc_outline([(0,0,R),(end[0]*.8,0,min(R,w/2)*.9)],28),0,t,F,mt,.03),
        sl(rr(w,h,h*.45,4),end[0],end[1],FR(np.array(p)+np.array(ax)*(h/2+lift),u,ax,d),mt,.05)]
    return cut(union(g),[paint(rod(np.array(p)-np.array(ax)*.2,np.array(p)+np.array(ax)*(t+.1),r,24),mt)])
def ground():
    z=np.array((0,0,1.));l=lug(G,z,GD,.95,.42,.22,(1.35,3.0),1.5,1.36)
    b=fbolt(G+(0,0,.22),(0,0,1),1.2,.4,1.7)
    return cut(union([l,b]),[paint(rod(G+GD*2.2+(0,0,.68),G+GD*3.3+(0,0,.68),.555,22),'w_hole')])
done('pwr_ground_battery_bolt',ground(),'w_zinc')
