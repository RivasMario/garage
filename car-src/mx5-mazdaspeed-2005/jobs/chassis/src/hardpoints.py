"""Suspension, brake and wheel points of the driver's side (passenger's side: x mirrored). cm; x driver's side, y rearward, z up.
The only place with these positions: every chassis script reads them from here. All are estimates unless a source is given.
Front wheel center, crossmember and stabilizer bracket follow Mazda's underbody chart (incoming/body/dimensions.md), rack end and shock tower follow incoming/body/outline.py.
Sources: manual 2820 (17x7 wheel, offset 40, 4 x 100 mm, 205/40R17), manual 5294 (front disc 270 mm), wheelbase 226.5 (published),
track 141.5 / 144 (published), arm spacing measured by owners on a subframe (34 / 22 / 32 / 16.5), manual 5121 (steering axis lean, caster)."""
# FINAL PLACE (26 Dec): front wheel center y 17.7, rear y 244.2, z -45.3. Everything below is written in the frame it was drawn in and then moved as a whole by MOVE in x_chassis.py and x_underside.py
# (only gearbox, frame, propeller shaft and exhaust stay out of it, they are drawn at their final place). Final place of a point here = point + MOVE.
MOVE=(0,-1.9,.7)
AY,AZ=19.6,-46.0                       # front wheel center line as drawn
MZ=MOVE[2];MY=-3.8-MOVE[1]             # what sits on the front crossmember moves by (0, -3.8, 0) instead (incoming/body/SECOND-PASS.md), so it is corrected by (MY, -MZ) here
WB=226.5
def F(x,y,z):return (x,AY+y,AZ+z)      # front point, y and z from the wheel center
def R(x,y,z):return (x,AY+WB+y,AZ+z)   # rear point
GROUND=AZ-29.2
# ---- wheel (same at all four corners). Local frame: origin wheel center plane, axle = x, + outboard
WHEEL=dict(rim_d=43.2,rim_w=17.8,tire_d=59.6,tire_w=21.2,offset=4.0,bore=5.41,pcd=10.0,nuts=4,stud=1.2,nut_af=2.1)   # mounting face at local x +4.0
FRONT_WHEEL=F(70.75,0,0);REAR_WHEEL=R(72.0,0,0)
# ---- front hub and disc. Absolute x, circles about the axle line
FH=dict(wheel_face=74.75,hub_face=74.05,pilot_r=2.70,pilot_end=76.2,stud_end=78.2,stud_angles=(45,135,225,315),barrel_r=4.2,barrel_in=66.6,abs_ring_r=4.9,abs_ring_x=(66.6,67.6),spindle_r=1.55,spindle_seat=65.6,spindle_end=75.6)
FD=dict(od=27.0,ring_x=(70.25,72.45),ring_in_d=16.6,hat_od=15.0,hat_x=(72.45,74.75),hat_t=.7)          # vented, 22 mm; manual 5294
# ---- rear hub and disc
RH=dict(wheel_face=76.0,hub_face=75.3,pilot_r=2.70,pilot_end=77.4,stud_end=79.4,stud_angles=(45,135,225,315),bearing_r=3.7,bearing_x=(66.4,70.4),flange_r=6.6,shaft_r=1.3,shaft_end=77.0)
RD=dict(od=27.6,ring_x=(71.6,72.6),ring_in_d=17.4,hat_od=15.6,hat_x=(72.6,76.0),hat_t=.7)              # solid, 10 mm new (8 mm minimum, manual 5295); 276 mm is the published size of the big brakes
# ---- calipers. u = away from the axle, t = along the disc edge (upwards), both square to the axle
import math
def _frame(c,deg,s):
    a=math.radians(deg);u=(0,s*math.cos(a),math.sin(a));t=(0,-s*math.sin(a),math.cos(a));return lambda x,U,T:(x,c[1]+u[1]*U+t[1]*T,c[2]+u[2]*U+t[2]*T),u,t
FC,FC_U,FC_T=_frame(FRONT_WHEEL,8,1)   # front caliper sits BEHIND the axle (+y), 8 degrees up
RC,RC_U,RC_T=_frame(REAR_WHEEL,6,-1)   # rear caliper sits in FRONT of the axle (-y), 6 degrees up
# bracket bolts: axis x, head inboard, through the knuckle ear, threaded into the mounting support that lies on the outboard face of the ear
FC_BOLTS=[FC(68.0,11.4,-5.6),FC(68.0,11.4,5.6)];FC_EAR=(66.2,68.0);FC_SUPPORT=(68.0,69.7);FC_BOLT=dict(thread=1.2,af=1.7)
RC_BOLTS=[RC(69.3,11.6,-5.0),RC(69.3,11.6,5.0)];RC_EAR=(67.6,69.3);RC_SUPPORT=(69.3,71.0);RC_BOLT=dict(thread=1.0,af=1.4)
# ---- front knuckle: ball joint middles; boss = middle of the tapered hole in the knuckle; stud direction from ball to nut
F_UBJ=dict(ball=F(61.5,1.2,11.0),boss=F(61.9,1.0,7.6),stud=(0.115,-0.06,-1),boss_h=2.0,boss_r=2.0)     # ball in the upper arm, stud DOWN, castle nut + cotter pin below the boss (manual 288448921)
F_LBJ=dict(ball=F(66.5,-1.5,-14.5),boss=F(66.2,-1.4,-11.2),stud=(-0.09,0.03,1),boss_h=2.2,boss_r=2.2)  # ball in the lower arm, stud UP, nut above the boss
F_TIE=dict(ball=F(64.8,-13.0,-9.4),boss=F(64.8,-13.0,-6.4),stud=(0,0,1),boss_h=1.8,boss_r=1.6)         # tie-rod end below the steering arm, stud UP, nut on top (manual 5099)
F_TIE_IN=(47.5,-0.94+MY,-55.15-MZ)              # outer end of the rack: the tie rod comes out of the steering gear boot here (gear: body thread)
# ---- front arms. Bushing: middle, length of steel sleeve, all axes along y
F_LOW=dict(front=F(36.0,-2.5+MY,-12.5-MZ),rear=F(36.0,31.5+MY,-12.5-MZ),sleeve=6.0,tube_len=4.8,tube_r=2.5,bolt=1.2)   # cam bolts with a cam plate at both ends of each (manual 5121)
F_UP=dict(front=F(35.5,-8.0+MY,3.5-MZ),rear=F(35.5,14.0+MY,3.5-MZ),sleeve=5.6,tube_len=4.8,tube_r=2.3,bolt=1.4,bolt_y=(AY-13.0+MY,AY+19.4+MY))  # one long bolt from the front, nut and washers behind (manual 5092)
# crossmember side: lower ears stand at sleeve ends (y +-3.0 from each middle); upper tube fills y from front middle +2.8 to rear middle -2.8
# ---- front shock: the body goes down through the window of the upper arm
F_SHOCK=dict(top=(49.0,20.7-MOVE[1],-13.9-MZ),top_studs=[(-3.9,-3.9),(3.9,3.9)],eye=F(55.6,2.4,-8.4),eye_sleeve=4.0,eye_r=2.1,bolt=1.2,body_r=2.55,seat=.58,coil_r=4.72,wire=1.15)
F_UP_WINDOW=dict(at=F(53.0,2.8,8.0),x=(47.6,58.0),half_y=4.4)          # clear opening the shock body needs in the upper arm
# ---- front stabilizer, 23 mm
F_BAR=dict(d=2.3,bush=(37.9,-8.4+MY,-44.7-MZ),mount_z=-42.8-MZ,bolts_y=5.0,eye=F(54.0,-8.6,-1.6),link_up=F(55.6,-8.6,-1.6),link_low=F(56.2,-7.4,-9.6),lug=F(57.8,-7.4,-9.6))  # bracket bolts up into the frame rail; link studs along x: upper one inboard through the bar eye, lower one outboard through a lug on the lower arm
# ---- rear knuckle and arms, all bolts along y
R_LOW=dict(front=R(30.5,-14.5,-11.5),rear=R(30.5,17.5,-11.5),sleeve=6.0,tube_len=4.8,tube_r=2.5,bolt=1.2,
           out=R(66.0,0,-12.5),out_front_y=-7.5,out_rear_y=7.5,out_len=4.2,out_r=2.3,out_bolt=1.2)   # arm carries two bushed tubes at its outer end, the knuckle tube sits between them (+-5.1), one long bolt from the front (manual 5095)
R_UP=dict(front=R(38.7,-11.2,7.7),rear=R(38.7,5.2,7.7),sleeve=5.2,tube_len=4.4,tube_r=2.2,bolt=1.2,
          out=R(63.5,-3.0,13.5),out_len=5.6,out_r=2.2,out_bolt=1.2)     # the outer bushing is in the KNUCKLE; the arm ends in a fork, inner faces +-2.9 (manual 5096, 5048)
R_SHAFT_R=5.2                          # keep clear round the axle line inboard of x 66 for the drive shaft joint and boot
R_SHOCK=dict(top=(52.0,AY+WB+10.0,-12.0),top_studs=[(0,-5.5),(0,5.5)],eye=R(56.0,9.4,-10.2),eye_sleeve=4.0,eye_r=2.1,bolt=1.2,body_r=2.55,seat=.46,coil_r=5.2,wire=1.05)
R_BAR=dict(d=1.4,bush=R(33.0,28.0,-4.0),mount_z=None,eye=R(47.0,17.5,-1.8),link_up=R(48.4,17.5,-1.8),link_low=R(49.4,16.5,-9.0),lug=R(50.9,16.5,-9.0))
# ---- brake hoses: body end = bracket on the inner fender / rear body, fitting points up
F_HOSE_BODY=(55.6,37.5,-30.5-MZ);R_HOSE_BODY=R(49.0,-19.0,4.0)
# ================================================================ rear underside. Absolute car positions, cm; all estimates scaled from photos from below and the parts around, unless a source is given
RY=AY+WB                                                              # rear axle line
GBX=dict(tail=(0.7,127.5,-46.9),bore_r=2.84,pads_x=(-8.1,-5.1),pads_y=(99.6,111.5),pads_z=(-49.9,-44.0),turret=(0.0,123.5,-39.0))   # rear end middle (oil seal), power plant frame pads on the passenger side, top middle of the shift lever turret (console thread, from the scan)
PROP=dict(front=(0.7,135.3,-46.9),rear=(0.0,RY-33.0,-48.5),flange_y=RY-27.5,flange_r=4.6,bolts=4,pcd=7.4,bolt=.8,tube_r=3.25)      # universal joint middles; companion flange face of the differential, bolts along y
DIFF=dict(axis=(0,RY,-46.0),pinion=(0.0,-48.5),side_x=11.0,seal_r=2.9,mount=(27.0,RY+7.0),mount_z=(-40.0,-34.5),stud=1.2,ppf_x=-8.2,ppf_y=(RY-21.0,RY-13.5),ppf_z=(-52.5,-43.5))
# DIFF: side_x = faces where the drive shafts plug in; mount = vertical stud |x|, y of the two rubber mounts at the ends of the cover's arms, sleeve z from bottom to top; the stud hangs from the rear crossmember, nut and stopper below
# ppf_*: the PPF is bolted to the passenger's side of the differential's nose: x of the web's inner face, y of the two vertical bolts, z of the lower and upper contact faces
PPF=dict(gb_x=-6.6,gb_y=(101.5,109.5),gb_z=(-49.9,-44.0),web_x=(-11.2,-10.4),flange_in=-5.0,height=(-52.5,-43.5),bolt=1.2)            # C-shaped beam, open towards the driver's side; vertical bolts at gb_y (gearbox) and ppf_y (differential)
SHAFT=dict(z=-46.0,y=RY,inner_x=(11.0,21.5),inner_r=4.6,shoulder_x=66.45,outer_x=(56.0,66.45),outer_r=4.75,bar_r=1.35,ring_x=(64.4,65.4),ring_r=5.0,thread_end=77.0)      # drive shaft: inner joint, outer joint, ABS tooth ring; stub in the hub: hp.RH, script c_rhub.py
SUB=dict(bolts=[(40.0,RY-20.0,-30.5),(39.6,RY+20.5,-30.5)],top_z=-30.5,front_beam_y=(RY-24.5,RY-16.0),beam_z=(-44.0,-32.0),rear_beam_y=(RY+17.0,RY+26.6),bar_pad=dict(x=33.0,y=RY+26.6,z=(-47.25+0,-52.75)),ear=.4)
# SUB: upper faces against the body rail, bolts vertical; low arm ears: hp.R_LOW, upper arm ears: hp.R_UP, outside both sleeve ends (inner faces +-sleeve/2 from each bushing middle, .4 thick)
CROSSBAR=dict(sub=[(30.5,RY-19.6),(30.5,RY+22.6)],z=-61.5,front=(27.0,194.0,-59.5))                     # rear crossbar for 16 and 17 inch wheels: bolted under the crossmember's lower ears and, in front, under the floor
EXH=dict(start=(17.3,83.4,-54.4),start_dir=(-.09,.995,0),studs=[(12.9,-54.4),(21.6,-54.4)],pipe_r=2.9,path=[(16.5,100,-55.5),(14.5,120,-56.0)],pre=((13.5,128,-56.0),(12.5,160,-56.0),6.0),after=[(14.5,185,-56.0),(17.0,215,-56.2),(17.0,RY,-56.2),(16.0,RY+18,-56.0)],flange2=(13.0,RY+27.0,-51.5),can=((22.0,RY+40.0,-44.0),(-36.0,RY+40.0,-44.0),(11.0,7.5)),tip=(-50.0,RY+76.0,-40.0))
# EXH: start = rear flange of the catalytic converter; can = ends of the muffler's middle line (across the car) and half axes of its oval section (y, z); tip = end of the tail pipe, passenger's side
TANK=dict(x=(-42.0,42.0),y=(203.5,232.0),top=-17.7,bottom_front=-37.0,step_y=218.0,bottom_rear=-30.5,flange_z=-27.0,filler=(60.1,267.6-MOVE[1],5.5-MOVE[2]),pump=(8.0,214.0),capacity='48 L')  # below the shelf behind the seats, ahead of the rear crossmember
