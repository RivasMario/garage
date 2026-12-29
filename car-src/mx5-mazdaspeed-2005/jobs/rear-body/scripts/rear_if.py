"""Shared outline of the rear body. Anchors first: a place where another part mounts is read from that part's joint (P(...)), a seam between two of our own sheets is written here once.
cm; x driver's side, y rearward, z up; points for the driver's side, the other side is x mirrored. Heights are the TOP (cabin or trunk) face of a sheet unless noted.
Places: joints of exterior (measured on photos of a complete car), chassis, windbreaker trim; floor height from Mazda's underbody chart. Shapes and seams: estimates from the manual's drawings."""
# BUILD FRAME: made for a rear axle at y 242.3, z -44.7. rear/place.py moves the finished meshes to the settled places (axle 244.2, -45.3) with one smooth function, so read neighbors here only from rear/joints and ~/rb/w, never from the new files.
import os,sys,json;_H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_H)
import numpy as np
T=.25                                  # sheet thickness (shock tower top .3)
_J={}
for _f in('exterior','chassis','windbreaker-speakers'):
    for _r in(os.path.join(_H,'../rear/joints'),os.path.join(_H,'../../incoming')):
        _p=f'{_r}/{_f}.json' if 'joints' in _r else f'{_r}/{_f}/anchors.json'
        if os.path.exists(_p):_d=json.load(open(_p));_J[_f]=_d.get('joints',_d);break
def P(f,i):
    """place of a neighbor's joint, as delivered (not moved)"""
    return tuple(_J[f][i]['at'])
DY=-3.8;DZ=1.3                         # what hangs on the rear axle, the tank, shelf and trim move by this from the first chassis model. The exterior's joints are already final: never move them
RY=242.3;RZ=-44.7                      # rear axle
def A(x,y,z):return (x,y+DY,z+DZ)      # a first-model point at its final place
def Q(f,i):return A(*P(f,i))
Y0=80.0                                # front body ends here, cut square: `body` (floor, tunnel) and `frame_rail_left/_right`
# ---- sill: closed box under the door, from Y0 to 205.5 (closed end). x and z per corner; SZ(y) = its bottom, on the side step clips
_c=np.array([P('exterior',f'side_step_clips.low{i}') for i in(2,3,4,5)])
def SZ(y):return float(np.interp(y,np.r_[Y0,_c[:,1]],np.r_[_c[0,2]-.3,_c[:,2]]))
SILL_TOP=-47.5                         # flat, for the scuff plate; the door's lower edge is at -46.2
def SILL(y):
    "outside of the section (x,z), driver's side, from the inner bottom corner on"
    b=SZ(y);return [(62.6,b+.6),(62.6,SILL_TOP),(75.9,SILL_TOP),(75.9,-48.6),(75.0,-52.5),(75.0,-55.3),(73.3,-55.3),(73.3,b+.25),(75.5,b+.25),(75.5,b),(63.6,b)]
# the fender's lower flange (z -55.6..-55.35, x 73.5..76.6) lies under the step at -55.3; its upper return stands outside x 75.95. The lip x 73.3..75.5 at the bottom goes into the side step molding and has its clip holes
SILL_START=84.0                        # the front pillar's foot (body) reaches to here with the same section
SILL_END=205.5;PINCH=(70.3,-61.0)      # pinch flange under the box: x, lower edge; two notches at each jacking point
JACK_Y=((92.0,98.0),(189.0,195.0))
# ---- cabin floor
FLOOR=-54.75;FLOOR_X=62.35             # outer edge: upturned flange against the sill's inner wall, up to z -50. Where the floor is higher than SILL_TOP it reaches out to |x| 66.05 with an upturned flange on the quarter
FLOOR_PROFILE=[(Y0,FLOOR),(168.5,FLOOR),(182.5,-36.2),(188.2,-32.7),(198.6,-32.7)]     # (y,z): floor, ramp behind the seats, shelf under the windbreaker trim. Rounded bends
SEAT_BEAMS=[(115.0,123.0),(159.0,167.0)]  # y from, to: pressed cross beams, top 8.0 above the floor (z -46.75, only a little below the tunnel shoulder), sloped front and rear faces, |x| 26..62.3
SEAT_BOLTS=[(28.5,119.0),(57.0,119.0),(28.5,163.0),(57.0,163.0)]   # x,y; flat pad on the beam top z -46.75, thread 1.0, weld nut below (clear of the floor rail)
# tunnel section (x, top z). Front end = the section of `body` at y 80; it becomes TUNNEL by y 87
TUNNEL=[(0,-38.1),(7.5,-38.2),(9.6,-38.5),(11.6,-39.3),(13.0,-41.2),(14.2,-42.6),(24.4,-42.6),(25.2,-43.4),(25.2,FLOOR)]
BRAKE_LEVER=[(18.0,152.0),(18.0,159.0)]   # x,y on the tunnel shoulder z -42.6: flat, thread 0.8, weld nut below; both sides
# on the ramp the tunnel keeps its height, so it sinks into the ramp; behind that floor and shelf run right across, underside free above z -41 for |x| < 25
# ---- rails under the cabin floor (floor_rail_left/_right): go on from frame_rail at y 80, hollow, .2 thick. Top = underside of the floor
FRAIL=[(Y0,26,46.4,-65.0),(150,26,46.4,-64.6),(184.5,24.5,46.4,-58.2),(193.2,24.5,46.4,-58.2)]   # ends at y 193.3; only the BRACKET_PAD tab goes on below z -52. y, inner |x|, outer |x|, bottom
CROSSBAR_PAD=Q('chassis','rear_crossbar.floor')        # flat face down, thread 1.2
BRACKET_PAD=Q('chassis','rear_crossmember_bracket.floor')   # flat face down, thread 1.0, on a tab of the rail that reaches inboard to |x| 19.6. Exhaust: radius 3.5 round (16, 196.2, -54.7): stay outside
TUNNEL_HANGER=(24.27,166.7,-44.0)      # driver's side: small bracket under the tunnel shoulder, flat face down, thread 0.8
FREE=dict(y=(193.5,199.5),z=(-45.6,-33.4),x=(22,44))     # pipes and parking brake cables cross here, both sides: nothing of ours
PIPE_CLIPS=[(-24.95,y,-46.5) for y in(100.0,128.0,156.0)]   # passenger's tunnel wall, pads facing inboard (+x), thread 0.6
CABLE_TAB=dict(x=(13.0,24.5),y=186.1,z=(-48.4,-42.4),t=.3,slots=(15.5,20.0),w=1.3)   # driver's floor rail: tab reaching inboard; two slots open downward
BRAKE_CLIP=(24.5,186.1,-42.1)           # passenger's floor rail, inner wall: thread 0.6 for the brake pipe clip
HARNESS_PILLAR=(68.45,189.15,-24.9)     # driver's side: the harness leaves the cabin through the pillar sheet, hole 2.6 along y
HARNESS_BACK=(66.18,202.0,-22.6)        # and comes back in through the side wall below the belt retractor, hole 2.7 along x
LIGHT_PILLAR=(67.2,189.15,-24.9)        # both holes are widened toward here, radius .65, for the lighting wires
LIGHT_BACK=(66.18,202.5,-21.25)
HARNESS_SIDE=(55.6,203.0,-22.5)        # driver's side: the rear harness goes through riser flange and inner wall here, hole 2.4, along x
CHAMBER_PIN=(-28.5,198.6,-29.9)        # hole 0.6 in the riser for the pin of the evap chamber
LEVER_HOLE=(18.0,164.5,-42.6)          # in the tunnel shoulder, driver's side, radius 1.3
CANISTER=[(-1.0,185.1),(17.0,185.1),(-1.0,195.1),(17.0,195.1)]   # threads 0.6 facing down in the underside of the floor shelf, all four faces at one height z -33.0 (small bosses)
PUMP=[(-8.0,185.6),(-19.0,185.6)]      # the same
# ---- bulkhead, |x| <= BULK_X
BULK_X=55.7                            # outboard of it: belt pocket (rear_quarter_inner), then top_well_side
RISER_Y=198.6                          # front face of the riser behind the windbreaker trim, z shelf -32.7 .. SHELF
SHELF=-13.75                           # package shelf, y RISER_Y..229.2
SERVICE_HOLE=(.5,15.5,202.7,217.7)     # x, y: hole in the shelf over the fuel pump cover, own cover plate and 4 screws
TANK_WALL_Y=229.2                      # front face of the wall between tank and trunk, z TANK_Z .. SHELF
def WELL_X(y):return float(np.interp(y,[214,222,229.2,243],[55.7,51.5,50.5,49.0]))   # |x| of the well's side: seam between rear_bulkhead (inboard) and top_well_side (outboard). Filler pipe outside: x 52..67, z -14.6 at y 227.8
# soft top studs, driver's side, front to rear, last one on x 0: the upright flange passes through these points, studs look inward / forward (0.58 thread, 1.5 long)
TOP_STUDS=[P('exterior',f'rain_rail_nuts.{i}') for i in(106,83,60,51,38,26,13,0)]
_t=np.array(TOP_STUDS)
# the outer face of soft_top, measured along the studs (first front, last x 0): the flange face
_FL=np.array([(74.26, 198.81, 3.75), (74.06, 203.31, 4.61), (73.6, 207.74, 5.43), (72.77, 212.01, 6.19), (72.2, 214.04, 6.54), (71.32, 216.04, 6.89), (69.53, 219.8, 7.53), (67.49, 223.39, 8.1), (65.13, 226.95, 8.64), (62.47, 230.43, 9.13), (59.79, 233.95, 9.59), (57.06, 237.32, 10.0), (54.05, 240.39, 10.39), (50.58, 242.95, 10.7), (46.91, 244.96, 10.86), (42.82, 246.5, 10.97), (38.6, 247.56, 11.03), (34.4, 248.33, 10.97), (30.11, 248.88, 10.81), (25.81, 249.25, 10.67), (21.52, 249.54, 10.59), (17.22, 249.74, 10.52), (12.91, 249.85, 10.49), (8.61, 249.93, 10.5), (4.31, 249.99, 10.52), (-0.0, 250.01, 10.58)])
def FLANGE(n=60):
    "smooth curve of the flange face, n x 3 from the pillar (x 74.26) to the middle. Follows the real soft top's outer face between the studs"
    from scipy.interpolate import PchipInterpolator as I
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_FL[:,:2],axis=0),axis=1))];u=np.linspace(0,s[-1],n);q=np.stack([I(s,_FL[:,k])(u) for k in range(3)],1);return q
FLANGE_UP=2.4                          # flange goes this far above the studs (behind the lip of rear_deck / rear_fender) and down to the ledge
LEDGE_DROP=4.7                         # ledge / well wall meets the flange this far below the studs, so the rain rail (a J, 4 deep, 4.2 below the studs) has room
WELL_WALL=[(229.2,SHELF),(241.0,0.0),(242.6,5.0)]   # (y,z) back wall of the well for |x| < 30; from its top a short ledge to the flange. Toward the sides it keeps 7.4 in front of the flange
HINGE_PAD=[P('exterior','trunk_hinge_nuts.body1.d'),P('exterior','trunk_hinge_nuts.body2.d')]    # on a bracket behind the well wall, flat top z 1.1, x 41.3..47.3, y 242.8..253, threads 0.6; part of rear_bulkhead
# ---- belt pocket and tower: rear_quarter_inner
TOWER_BOX=dict(x=(BULK_X,66.3),y=(201.0,214.0),floor=-25.45,top=6.0)   # inner wall at BULK_X (y 203..214), back wall y 214, top plate; open to the front below z -1 for the retractor
SPEAKER_BOLTS=[Q('windbreaker-speakers','deck.body_bolt_L.1'),Q('windbreaker-speakers','deck.body_bolt_L.2')]  # threads 0.6 in the tower's inner wall, facing inboard; bracket lies on x 55.7
BELT=dict(top=(60.5,208.0,6.0),retractor=(66.05,205.0,-20.0),retractor_screw=(66.05,205.0,-6.0),lower=(66.05,195.5,-27.5))  # top: from above, 1.1; others face inboard: 1.1, 0.6, 1.1
QUARTER_X=66.3                         # inboard side wall (inner face x 66.05, sheet to 66.3), y 191.9..214, z SILL_TOP..top ledge
JAMB_Y=189.01                          # front face of the door jamb round the striker, x 66.3..79.5, then angled back to the fender return, z SILL_TOP..3.8; ends in a flange inside the fender's return (x 80.8..83.4, y 190.2..191.7)
STRIKER=[(72.75,JAMB_Y,-12.09),(73.25,JAMB_Y,-17.19)]     # 2 screws 0.8, seat middle (73, -14.64); reinforced
COVER_PAD=P('exterior','beltline_covers.d')     # ledge x 57..69, y 186.8..201, top z 4.1, thread 0.5
LEDGE_X=69.3                           # outboard of it the ledge steps down to stud height - LEDGE_DROP, then the flange goes up at the studs
# ---- floor over the tank and trunk floor (one sheet, trunk_floor)
TANK_Z=-25.7                           # UNDERSIDE of the sheet round the tank, y RISER_Y..TANK_WALL_Y, |x| <= BULK_X (to 60 behind y 214), opening round the tank .8 wider than it
TRUNK=[(TANK_WALL_Y,-20.95),(266.7,-20.95),(271.8,-32.45),(319.2,-32.45)]     # top face between the rails; the wall at TANK_WALL_Y closes the step
# ---- rear frame rail: box, y, inner |x|, outer |x|, bottom z, top z (= underside of what lies on it). In front it meets the sill's inner wall
RRAIL=[(191.0,51.5,62.4,-47.5,-33.0),(199.7,49.0,61.0,-44.7,-25.95),(206.2,48.0,59.0,-39.7,-25.95),(213.2,45.6,54.5,-33.7,-25.95),(217.7,36.6,46.0,-29.2,-25.7),(220.2,35.6,45.2,-29.2,-21.2),(267.2,35.6,45.2,-29.2,-21.2),(273.2,35.6,45.8,-32.7,-23.3),(319.2,35.6,45.8,-32.7,-23.3)]
SUB_STUDS=[Q('chassis','rear_subframe.body_front'),Q('chassis','rear_subframe.body_rear')]      # flat face down 5 x 5; stud 1.2 dia hanging 3.1 down, part of the rail
RAIL_THREADS=[A(43.7,215.5,-27.0),A(32.1,229.5,-27.0),A(38.94,205.96,-27.0)]   # fuel tank bolts, 0.8, face down (trunk_floor, weld nuts on top)
HANGERS=dict(driver=[Q('chassis','exhaust_hanger_brackets.inlet_body')],passenger=[Q('chassis','exhaust_hanger_brackets.tail_front_body'),Q('chassis','exhaust_hanger_brackets.tail_rear_body')])    # flat face down 2.6 x 2.6, thread 0.8. driver: under trunk_floor; passenger: under the right rail
SIDE_POCKET=dict(x=(45.8,68.0),y=(274.2,318.0),z=-32.45)  # trunk floor outboard of the rail, behind the wheel; outer edge = CORNER curve less .3
# ---- wheelhouse with shock tower
ARCH_R=33.0                            # inside radius round (RY, RZ) for |x| 59.4..74; tire 29.8, x 61..83
HOUSE_X=59.4                           # |x| of the inner wall's inboard face; it goes down to the rail (|x| 45.2) in a smooth bowl round the tower
HOUSE_OUT=74.0                         # from here the outer half widens to the fender's opening: exterior curve C['archrear'] (shell.py), its edge lies on the inside of rear_fender's arch flange (x about 80.7..82.5)
TOWER=dict(x=52.0,y=252.3,top=-10.7,t=.3,hole=4.4,studs=[(0,-5.5),(0,5.5)],stud_r=.5,axis=((56.0,251.7,-54.9),(52.0,252.3,-10.7)),clear=5.9,flat=6.9)   # top = UNDERSIDE of the seat
ABS=dict(plug=A(47.0,231.7,-34.6),bolts=A(47.0,230.7,-42.4))   # flat vertical wall, outboard face |x| 47.0: a plate hanging from the rail, thread 0.8
CABLE_CLIP=A(38.6,215.2,-38.8)         # clip of the parking brake cable: small tab from the front rail
FILLER_PAD=[A(50.14,218.83,-24.1),A(56.1,215.99,-24.1)]  # driver's side: raised pad on the tank sheet, face up, threads 0.6
FILTER_PAD=[A(-58.6,214.15,-27.0),A(-51.4,214.15,-27.0)] # passenger's side: face down, threads 0.6
FILLER_NECK=A(66.0,238.0,-1.0)
# ---- rear end panel: y of its REAR face, z -36.5..; sheet T in front of it
RAIL_PLATE_Y=P('exterior','rbeam.1')[1] # flat across |x| <= 44, z -36.5..-22: the beam's two plates bolt here
BEAM_STUDS=[P('exterior',f'rbeam.{i}') for i in(1,2,3,4)]      # 0.72 thread, 2.2 long, rearward, both sides mirrored
PRESS_Z=-30.0                          # pressed ribs of the flat plate only above this: trunk_floor's flange lies in front of it below
def RECESS(z):return 321.92-.27*(z+3.08)     # |x| < 27.5, z -16..0.6: lies on the bumper cover's recess. z -22..-16: slopes back from RAIL_PLATE_Y
PLATE_SCREW=P('exterior','rbumper_plate_screw')   # both sides, thread 0.54
LAMP=dict(studs=[P('exterior','tail_lamp.stud.1'),P('exterior','tail_lamp.stud.2')],n=(-.56,-.83,0),tab=P('exterior','tail_lamp.tab'),x=(34.4,70.4),z=(-12.9,3.03))   # pocket for the lamp: back wall through the two points square to n (nuts from the trunk side, clear holes 0.7), inner side wall x 34.4, floor -12.9, roof top 3.28 (tab, thread 0.6). Bulb holes where the lamp's sockets come through
INNER_Y=315.9                          # front face of the inner sheet that carries the trunk lock: |x| <= 30, z -20..3.5 (was the wall of lock_trunk_panel at y 321.9; same holes, moved (0,-5.9,0))
LID_FLANGE_Y=315.0                     # upright flange for the trunk weatherstrip in the rear, top z 6.0 for |x| < 30; rounds into the side gutters
CORNER=[(42,319.48),(50,316.9),(52,316.0),(57,313.0),(63,306.5),(67.5,298.0),(70.5,288.0),(72.5,279.0)]   # (x,y) outside of the lower corner, z -46.5..-13; seam end panel / rear_corner at |x| 57
CORNER_SEAM=57.0
ARCH_BOLT=P('exterior','rbumper_arch_bolt');LOW_BOLT=P('exterior','rbumper_low_bolt');SNAP=P('exterior','rbumper_snap.body')   # on rear_corner: flat tabs facing as in the joints, threads 0.54, snap hole 1.4
# ---- openings for wiring, battery and belts (build frame)
SHIFTER=(0.0,123.5,4.8)                 # round opening in the tunnel top: x, y, radius, rolled edge
HARNESS_HOLE=(66.05,193.3,-21.25)       # driver's quarter wall, hole .8, facing inboard
SHELF_HOLE=(-5.6,205.1,1.2)            # package shelf: x, y, radius
BELT_SLOT=dict(x=(57.5,63.5),y=(201.0,204.2))    # slot in the tower's top plate, open to the front through the band z -1..6
TRIM_HOLES=dict(wall=[(55.7,205.6,1.0),(55.7,211.5,1.0)],top=(60.5,212.4,6.0))   # threads .6
WELL_GROUND=[(-38.05,232.6),(-40.75,232.6)]      # rear_bulkhead's well wall, passenger's side: x,y; threads .6 square to the sheet, bare flat 1.6 across
BATTERY=dict(tray=((-62.6,-48.1),(274.2,295.1)),strap=((-67.1,-64.7),(282.5,286.5)),stand=((-45.0,-39.4),(282.5,286.5)),vent=(-50.3,298.2,.65),ground=(-57.5,304.0))   # trunk_floor, passenger's side, flat z -32.45 without beads; stand: flat on the rail, top z -23.05; vent: x,y,radius; ground: thread .8 up, bare flat 1.6 r and 3.2 long along (-.5,-.866,0)
HOUSE_CLIP=(-53.0,265.4,-17.6)         # rear_wheelhouse_right: hole .8 square to the roof (-.0995,0,.995)
HOUSE_GROUND=(54.28,266.0,-17.5)       # rear_wheelhouse_left: thread .6, dir (-.0995,0,.995), roof flat x 46.5..56, y 264..268
HOOK_X=33.7                            # tie-down hook (wire loop 1.0) under each rail end, y 315..318, down to z -39.5
def lerp(P,y,k):P=np.array(P,float);return float(np.interp(y,P[:,0],P[:,k]))
def floor(y):return lerp(FLOOR_PROFILE,y,1)
def trunk(y):return lerp(TRUNK,y,1)
def frail(y):return (lerp(FRAIL,y,1),lerp(FRAIL,y,2),lerp(FRAIL,y,3),floor(y)-T)
def rrail(y):return tuple(lerp(RRAIL,y,k) for k in(1,2,3,4))
def arch(y,r=ARCH_R):
    """z of the arch at y"""
    return RZ+float(np.sqrt(max(0,r*r-(y-RY)**2)))
ANTENNA=((66.5,293.02,4.3),(.6806,.2101,.7019))     # driver's side: middle of the antenna's foot and its axis; its lead goes down through roof and back wall of the lamp pocket
