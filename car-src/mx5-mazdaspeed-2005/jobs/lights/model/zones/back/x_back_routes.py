"""Back (r3): places and ways of every wire behind X-07, behind y 60 at the gearbox and in the trunk -> lines.json.
Order: python3 x_battery_parts.py; python3 x_rear_parts.py; python3 x_back_routes.py; python3 x_back.py.   Last: ../shift5.py, then ../shift6.py lay the five strands through the hole below the retractor. Move something = change one line of NODE. cm, car axes."""
import sys,json,pickle,numpy as np
sys.path.insert(0,'/root/pl/r1');sys.path.insert(1,'/root/pl/z4/r3');import solve as S
P_='/root/pl/';R3_=P_+'z4/r3/';W={**json.load(open(P_+'power.json')),**json.load(open(P_+'lights.json'))};CAV={}
for f in(R3_+'w/cav_a.json',R3_+'w/cav_c.json'):CAV.update({k:v for k,v in json.load(open(f)).items() if isinstance(v,dict)})
CAV['wire_x07_rear']=json.load(open(P_+'ref/w4/interface.json'))['cavities']['wire_x07_rear']
# ================================================================ PLACES
HOLE=dict(floor=(-21.8,191.3,-33.45),quarter_r=(-60.,215.9,-18.6),quarter_l=(60.5,215.9,-8.6),ground=(-39.4,231.95,-13.1),lid=(-44.65,274.6,13.25))      # where harnesses go through sheet metal
NODE=dict(
 # E: battery cable and reverse light wire. Under the floor beside the frame rail, into the tunnel, up through the shelf behind the seats, along it to the passenger's side, belt pocket, trunk
 E0=(-23.4,61.9,-55.2),E1=(-23.3,66.4,-58.),E2=(-23.3,79,-57.1),E3=(-23.,86,-56.4),E4=(-21.7,94,-52.4),E5=(-20.8,103,-46.8),E6=(-20.7,111,-44.4),E7=(-20.7,171,-44.5),E8=(-21.2,178.5,-44.4),E9=(-21.7,186.6,-41.3),EF1=(-21.8,191.3,-36.6),EF2=(-21.8,191.3,-31),
 E10=(-24.2,193.2,-27.2),E11=(-30.5,195.4,-28.8),E12=(-37.5,196.4,-30.9),E13=(-48,195.6,-30.9),E14=(-54,196.4,-29.4),E15=(-57.3,200.1,-24.),E16=(-57.6,206,-22.6),EQ1=(-60,213,-19.7),EQ2=(-60,219,-17.4),
 T1=(-57,223.5,-15.7),T2=(-56.4,231.1,-15.),T3=(-60.9,240.5,-10.1),T4=(-60.9,256,-10.4),T5=(-59.7,263.5,-13.2),T6=(-59.45,270,-14.7),
 RV0=(-20,72,-57.2),RV1=(-12.6,76.6,-56.8),RV2=(-19.5,83,-57),K0=(-56,264.6,-13.6),K0b=(-53.4,270.8,-13.1),K0c=(-53.1,273,-15),
 # R: rear harness. X-07 outside the side wall, hole below the belt retractor, up behind the retractor, round the soft top well, across the front of the trunk, along both sides to the lamps
 A0=(69.3,203.,-22.95),A1=(67.5,204.3,-22.4),A1b=(66.18,203.9,-22.45),A2=(64.3,206.,-22.6),A3=(61.4,213.,-20.3),A3b=(60.5,212.4,-13.),AQ0=(60.5,213.2,-9.9),AQ1=(60.5,214.9,-8.75),AQ2=(60.2,219.5,-8.7),A4=(54.6,226.5,-9.3),A5=(51.4,232,-10.3),A6=(48.6,236,-12.4),A7=(43.5,235,-16),
 BL=(37,233.2,-19),BG=(-36.6,233.2,-19),BR=(-41.,233.6,-18.4),
 C1=(51.8,241.3,-14),C2=(58.4,245.8,-10.4),C3=(60.9,250,-11),C4=(60.9,257.5,-11.3),C5=(57.8,265,-5),C6=(49.4,275,7.9),C7=(49.6,286.5,6.1),C8=(54.65,291.4,-2.4),
 D1=(54.8,264.2,-15.3),D2=(45.2,265.4,-16.8),
 F1=(48.6,297.4,1.4),F2=(42.5,301.7,1.4),F3=(33.6,307.6,1.2),F4=(28.6,313.8,-.8),F5=(12.5,314.3,-4.6),
 G1=(-46,235.6,-15.2),G2=(-52,240,-10.8),G3=(-60.4,247,-7.7),G4=(-60.4,257.5,-7.9),G5=(-57.8,265,-3),G6=(-49.4,275,7.9),G7=(-49.6,286.5,6.1),G8=(-54.65,291.4,-2.4),K1=(-55.6,263.9,-13.6),
 GT=(-39.4,235,-15.5),GH=(-39.4,230.7,-12.5),
 # into the trunk lid: clip on the hinge bracket, slack loop, along the hinge arm, through the lid's inner panel
 L1=(-47,249.5,-1.2),L2=(-45.2,254.2,-5.6),L3=(-43.4,258.6,-4.4),L4=(-42.45,258.4,2.4),L5=(-42.45,255.7,7.6),L5b=(-42.9,259.4,10.4),L6=(-45.6,262.6,12.),L7=(-45.6,269,12.1),L8=(-45,272.3,11.3),L9=(-44.3,276.9,15.),
 M1=(-43.8,285,13.1),M2=(-43.3,298,12),M3=(-38.3,308,11.7),M4=(-31,314.5,10.2),M5=(-14.5,316.2,9.6),M6=(-3.5,314.6,10.1),M7=(3,314.8,10.1),M8=(11.5,316.6,9.4),
)
HAND={'pwr_cable_battery':((-23.6,60,-51.2),(0,.62,-.78)),'lamp_reverse_feed_e':((-23.,60,-50.25),(0,.62,-.78))}
# ================================================================ strands
STR=[]
def s(w,c,a,b,way,**k):STR.append(dict(w=w,c=c,od=W[w]['od'],a=a,b=b,way=way,**k))
sp=lambda w,i,near,d:('splice',(w,i),NODE[near] if isinstance(near,str) else near,d);at=lambda n:('at','handover:sill',*HAND[n])
EU='E2 E3 E4 E5 E6 E7 E8 E9 EF1 EF2 E10 E11 E12 E13 E14 E15 E16 EQ1 EQ2 T1 T2 T3 T4 '
s('pwr_cable_battery','B',at('pwr_cable_battery'),'pwr_battery_plus:B','E0 E1 '+EU+'T5 T6',exa=2.4,ka=.6,exb=2.5,kb=.6,sig=2.6)
s('pwr_ground_battery','B','pwr_battery_minus:B','pwr_ground_battery_bolt:B','NG1 NG2',exa=1.2,ka=.3,exb=1.6,kb=.4,sig=3.2);NODE.update(NG1=(-67.6,292.9,-19.5),NG2=(-66.8,295.6,-28))
s('lamp_reverse_feed_e','B/Y',at('lamp_reverse_feed_e'),'lamp_reverse_switch_plug:B/Y','E0 E1 RV0 RV1',exa=2.4,exb=2.2,sig=1.3)
s('lamp_reverse_e','R/Y','lamp_reverse_switch_plug:R/Y','lamp_x17_e:R/Y','RV1 RV2 '+EU[3:]+'K0 K0b K0c',exa=2.2,exb=.9,sig=1.2)
A='A0 A1 A1b A2 A3 A3b AQ0 AQ1 AQ2 A4 A5 ';X_=A+'A6 A7 BL BG BR G1 G2 G3 G4 G5 G6 G7 G8';LF='C1 C2 C3 C4 C5 C6 C7 C8';X7='wire_x07_rear:'
rev=lambda q:' '.join(q.split()[::-1])
# passenger's lamp
s('lamp_tail_r','R/B',X7+'R/B','lamp_tail_plug_r:R/B',X_,exa=.9,ka=.35)
s('lamp_stop_r','G',X7+'G','lamp_tail_plug_r:G',X_,exa=.9,ka=.35)
s('lamp_turn_rear_right','G/W',X7+'G/W','lamp_tail_plug_r:G/W',X_,exa=.9,ka=.35)
s('lamp_reverse_r','R/Y','lamp_x17_rear:R/Y','lamp_tail_plug_r:R/Y','K1 G5 G6 G7 G8',exa=1.2)
s('lamp_rear_ground_right','B','lamp_tail_plug_r:B','lamp_ground_rear:B@lamp_rear_ground_right','G8 G7 G6 G5 G4 G3 G2 G1 BR GT GH',exb=.7)
# driver's lamp
s('lamp_turn_rear_left','G/B',X7+'G/B@lamp_turn_rear_left','lamp_tail_plug:G/B',A+LF,exa=.9,ka=.35)
s('lamp_tail_r','R/B',sp('lamp_tail_r',0,(55.6,226,-9.4),1),'lamp_tail_plug:R/B','A5 '+LF)
s('lamp_stop_r','G',sp('lamp_stop_r',0,(56.6,224.6,-9.3),1),'lamp_tail_plug:G','A5 '+LF)
s('lamp_reverse_r','R/Y',sp('lamp_reverse_r',0,(-55.6,264,-12),1),'lamp_tail_plug:R/Y','G4 G3 G2 G1 BR BG BL A7 A6 '+LF)
s('lamp_rear_ground_left','B','lamp_tail_plug:B','lamp_ground_rear:B@lamp_rear_ground_left',rev(LF)+' A6 A7 BL BG GT GH',exb=.7)
# plate light relay, trunk light switch
s('lamp_plate_feed_r','L/R',X7+'L/R','lamp_plate_relay_plug:L/R@contact',A+'C1 C2 C3 C4 D1 D2',exa=.9,ka=.35,exb=1.2)
s('lamp_plate_feed_r','L/R',sp('lamp_plate_feed_r',0,(50.4,264.6,-16),1),'lamp_plate_relay_plug:L/R@coil','D2',exb=1.2)
s('lamp_tail_r','R/B',sp('lamp_tail_r',1,(60.9,253.5,-9.8),1),'lamp_plate_relay_plug:R/B','C4 D1 D2',exb=1.2)
s('lamp_plate_power','R/L','lamp_plate_relay_plug:R/L','lamp_plate_plug_r:R/L','D2 D1 C4 C3 C2 C1 A6 A7 BL BG BR G1 G2 L1 L2 L3 L4 L5 L5b L6 L7 L8 L9 M1 M2 M3 M4 M5',exa=1.2,exb=1.6)
s('lamp_trunk_switch','G/O','lamp_plate_relay_plug:G/O','lamp_trunk_switch_plug:G/O','D2 D1 C4 C5 C6 C7 F1 F2 F3 F4 F5',exa=1.2,exb=1.6)
s('lamp_trunk_switch_ground','B','lamp_trunk_switch_plug:B','lamp_ground_rear:B@lamp_trunk_switch_ground','F5 F4 F3 F2 F1 '+rev(LF)[3:]+' A6 A7 BL BG GT GH',exa=1.6,exb=.7)
# trunk lid
LID='L1 L2 L3 L4 L5 L5b L6 L7 L8 L9 M1 M2 M3 M4 '
s('lamp_rear_ground_right','B','lamp_ground_rear:B@lamp_rear_ground_right#2','lamp_plate_plug_r:B','GH GT BR G1 G2 '+LID+'M5',exa=.7,exb=1.6)
s('lamp_rear_ground_right','B',sp('lamp_rear_ground_right',1,(-19,315.8,9.1),1),'lamp_high_brake_plug:B','M5 M6',exb=1.4)
s('lamp_rear_ground_right','B',sp('lamp_rear_ground_right',2,(-7,315.,9.5),1),'lamp_plate_plug:B','M6 M7 M8',exb=1.6)
s('lamp_plate_power','R/L',sp('lamp_plate_power',0,(-21,315.7,9.1),1),'lamp_plate_plug:R/L','M5 M6 M7 M8',exb=1.6)
s('lamp_stop_r','G',sp('lamp_stop_r',0,(-46.5,236,-14.8),1),'lamp_high_brake_plug:G','G2 '+LID+'M5 M6',exb=1.4)
# ================================================================ neighbours, holes
SKIP=('speaker_deck','lock_trunk_lid','lock_trunk_panel','lock_pillar','rear_bumper','side_','front_','hood','soft_top_window','wire_f','wire_i','wire_d','wire_g','wire_a','wire_c','wire_loom_f','wire_loom_d','wire_loom_clips')
NB={k:(v[0]+((0,-5.9,0) if k.startswith('lock_trunk') else 0),v[1]) for k,v in pickle.load(open(R3_+'w/all.pkl','rb')).items() if not k.startswith(SKIP)}
for f in('battery','rear'):NB.update({'+'+k:(np.asarray(v[0],float),np.asarray(v[1])) for k,v in pickle.load(open(R3_+f'w/{f}.pkl','rb')).items()})
HOLES=[(HOLE['floor'],1.75),(HOLE['quarter_r'],2.6),(HOLE['quarter_l'],1.7),((-57.3,200.1,-24.),2.4),((-21.8,191.5,-32.4),2.2),((66.18,203.9,-23.2),1.35),(HOLE['ground'],1.3),(HOLE['lid'],1.5)]
def cfg():return dict(STR=STR,NODE=NODE,CAV=CAV,NB=NB,ROOT=[('E6','E7'),('BL','BG'),('A2','A3')],SIG=1.4,HOLES=HOLES)
def name_end(e,u):
    E=u[e];return 'splice:'+E[1][0] if E[0]=='splice' else E[1] if E[0]=='at' else E
if __name__=='__main__':
    U,O=S.solve(cfg(),IT=int(sys.argv[1]) if sys.argv[1:] and sys.argv[1].isdigit() else 60 if 'fast' in sys.argv else 300);pickle.dump((U,O),open(R3_+'w/solved.pkl','wb'));wires={};R3=lambda p:[[round(float(x),3) for x in q_] for q_ in p]
    for n,u in U.items():wires.setdefault(n[0],[]).append(dict(color=u['c'],od=u['od'],pts=R3(u['Q']),a=name_end('a',u),b=name_end('b',u)))
    json.dump(wires,open(R3_+'w/wires.json','w'));print(len(wires),'wires',sum(map(len,wires.values())),'strands')
