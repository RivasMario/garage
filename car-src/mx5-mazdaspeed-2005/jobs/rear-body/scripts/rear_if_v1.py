"""Shared outline of the rear body: every seam between two of its sheets is written here once, so parts that meet use the same numbers.
cm; x driver's side, y rearward, z up; points for the driver's side, the other side is x mirrored. Heights are the TOP (cabin or trunk) face of a sheet unless noted.
Sources: joints of incoming/chassis (needs-from-others.md) and incoming/body for the places, the manual for what bolts where. Shapes and seams: estimates."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
T=.25                                  # sheet thickness (tower top .3)
# ---- what moves. First merge: these. Second pass: DY -3.8, DZ 1.3 for all that hangs on the rear axle; FLOOR_DZ is the drop of the cabin floor
DY=0.0;DZ=0.0;FLOOR_DZ=0.0
RY=246.1+DY;RZ=-46.0+DZ                # rear axle
def A(x,y,z):return (x,y+DY,z+DZ)      # a point that moves with the rear axle
Y0=80.0                                # front body ends here, cut square: `body` (floor, tunnel) and `frame_rail_left/_right`
# ---- cabin floor
FLOOR=-49.75+FLOOR_DZ;FLOOR_X=69.0     # flat part; outer edge: upturned flange x 68.85..69.43, z up to -45, welded to the sill
FLOOR_PROFILE=[(Y0,FLOOR),(170.0,FLOOR),(192.0,-34.0+DZ),(202.4+DY,-34.0+DZ)]     # (y,z) floor, ramp behind the seats, shelf under the windbreaker trim (that trim stands on z -33.9)
SEAT_BEAMS=[(98.0,106.0),(146.0,154.0)]  # y from, to: cross beams on the floor for the seat rails, 3.5 high, |x| 28..66
# tunnel section (x from the middle x .0, top face z). Front end = the section of `body` at y 80 (crown -36.2 at x .7, shoulder -43.06 for |x| 14..25, wall down at |x| 25.1). It becomes TUNNEL by y 87
TUNNEL=[(0,-38.1),(7.5,-38.2),(9.6,-38.7),(11.2,-40.0),(12.4,-42.0),(13.8,-43.06),(24.4,-43.06),(25.2,-43.8),(25.2,FLOOR)]   # keeps clear of the frame arm (x -11.3, z -41.8) below and the console's tunnel cover above
# on the ramp the tunnel keeps its height, so it sinks into the ramp: from y ~183 on the crown (-38.1) is lower than the floor and ends; behind that floor and shelf run right across at floor height, underside free above z -41 for |x| < 25
# ---- rails under the cabin floor (floor_rail_left/_right): go on from frame_rail at y 80 (|x| 26..46.4, z -60..-50, hollow, .2 thick)
FRAIL=[(Y0,26,46.4,-60.0,-50.0),(120,26,46.4,-59.8,-50.0),(188,24.5,46.4,-59.5,-50.0),(199,24.5,46.4,-59.5,-36.0)]   # y, inner |x|, outer |x|, bottom, top (= underside of the floor)
CROSSBAR_PAD=(29.0,194.0,-59.5)        # flat face down, thread 1.2 for the rear crossbar
BRACKET_PAD=(21.3,200.0,-58.0)         # flat face down, thread 1.0, on a tab of the rail that reaches inboard to |x| 19.6 (y 198.2..201.8). Exhaust: radius 3.5 round (16, 200, -56): stay outside
# ---- bulkhead: (y,z) of the rear/upper line, sheet T, |x| <= BULK_X
RISER_Y=202.4+DY                       # front face of the riser behind the windbreaker trim (trim ends y 202.3); z shelf -34 .. SHELF
SHELF=-15.05+DZ;SHELF_X=66.0           # top of the package shelf (trim lies on it: underside -14.95), y RISER_Y..233
SERVICE_HOLE=(.5,15.5,206.5,221.5)     # x, y: hole in the shelf over the fuel pump cover, with its own cover plate and 4 screws
TANK_WALL_Y=233.0+DY                   # front face of the wall between tank and trunk, z -27 .. SHELF; tank ends y 232.2
WELL=[(TANK_WALL_Y,SHELF),(249.0+DY,-2.6+DZ),(253.0+DY,-1.9+DZ)]     # soft top well: shelf rises to the deck in front of the trunk opening; |x| <= 49.5, side walls at 49.5
WELL_X=49.5
# ---- floor over the tank and trunk floor (one sheet, trunk_floor)
TANK_Z=-27.0+DZ                        # UNDERSIDE of the sheet round the tank, y RISER_Y..TANK_WALL_Y, |x| <= 60, opening round the tank .8 wider than it
TRUNK=[(TANK_WALL_Y,-22.25+DZ),(270.5+DY,-22.25+DZ),(275.6+DY,-33.75+DZ),(321.8+DY,-33.75+DZ)]     # top face between the rails; the wall at TANK_WALL_Y closes the step -27..-22.25
# ---- rear frame rail: box, y, inner |x|, outer |x|, bottom z, top z (= underside of trunk_floor, which runs over it). In front it sweeps out to the sill
RRAIL=[(203.5,49.0,60.0,-46.0,-27.25),(210.0,48.0,59.0,-41.0,-27.25),(217.0,45.6,54.5,-35.0,-27.25),(221.5,36.6,46.0,-30.5,-27.0),(224.0,35.6,45.2,-30.5,-22.5),(271.0,35.6,45.2,-30.5,-22.5),(277.0,35.6,45.8,-34.0,-24.6),(321.8,35.6,45.8,-34.0,-24.6)]
RRAIL=[(y+DY,a,b,c+DZ,d+DZ) for y,a,b,c,d in RRAIL]
SUB_STUDS=[A(40.0,226.1,-30.5),A(39.6,266.6,-30.5)]      # flat face down 5 x 5; stud 1.2 dia hanging down to z -33.6, part of the rail
RAIL_THREADS=[A(43.7,215.5,-27.0),A(32.1,229.5,-27.0),A(38.94,205.96,-27.0)]   # fuel tank bolts, 0.8, face down (trunk_floor, weld nuts on top)
HANGERS=dict(driver=[A(29.57,278.5,-34.0)],passenger=[A(-44.67,278.3,-34.0),A(-44.67,290.7,-34.0)],tunnel=(24.27,168.6,-44.0))    # flat face down 2.6 x 2.6 or more, thread 0.8 with weld nut. tunnel: a small bracket under the shoulder, face at z -44
WELL_SIDE=dict(x=(45.8,68.0),y=(278.0+DY,321.8+DY),z=-33.75+DZ)  # side pockets of the trunk floor outboard of the rail, behind the wheel
# ---- wheelhouse with shock tower
ARCH_R=33.0                            # inside radius round (RY, RZ); tire 29.8, x 61..83
HOUSE_X=59.4                           # |x| of the inner wall's inboard face; the wall goes down to the rail (|x| 45.2, z -24) in a smooth bowl round the tower
HOUSE_OUT=74.0                         # |x| where the inner wheelhouse ends in a flange; the outer half belongs to the rear fender
TOWER=dict(x=52.0,y=256.1+DY,top=-12.0+DZ,t=.3,hole=4.4,studs=[(0,-5.5),(0,5.5)],stud_r=.5,axis=((56.0,255.5+DY,-56.2+DZ),(52.0,256.1+DY,-12.0+DZ)),clear=5.9,flat=6.9)   # top = UNDERSIDE of the seat
ABS=dict(plug=A(47.0,231.7,-34.6),bolts=A(47.0,230.7,-42.4))   # flat vertical wall, outboard face at |x| 47.0: a plate hanging from the rail, y 228.5..234, z -44..-30. Rail and crossmember stand inboard
CABLE_CLIP=A(38.6,215.2,-38.8)         # clip of the parking brake cable: small tab from the front rail
FILLER_PAD=[A(50.14,218.83,-24.1),A(56.1,215.99,-24.1)]  # driver's side only: raised pad on the tank sheet, face up, threads 0.6
FILTER_PAD=[A(-58.6,214.15,-27.0),A(-51.4,214.15,-27.0)] # passenger's side only: face down, threads 0.6
FILLER_NECK=A(66.0,238.0,-1.0)         # driver's side: the filler pipe passes the shelf near (54, 232) and ends in the wing here
# ---- sill, box under the door: x inner, outer, z bottom, top
SILL=dict(y=(Y0,212.0+DY),x=(69.45,79.0),z=(-62.0,-53.2),flange_top=-45.0,pinch=(74.0,-64.6),jack_y=((92.0,98.0),(196.0,202.0)))   # door skin above it: x to 83, lower edge z -52. Pinch flange 2.6 high with two notches at each jacking point
# ---- inner quarter (cabin side behind the door)
JAMB_Y=194.5                           # front face of the door jamb sheet, x 66.3..79, z sill top..-2; lock_pillar (y 191.8..194.3, x 69..79.2, z -26..-13) lies in front of it and welds to it
QUARTER_X=66.3                         # inboard face of the cabin side wall, y JAMB_Y..wheelhouse, z floor..DECK
DECK=-1.9+DZ                           # height of the inner deck under the outer skin, beside the well and round the trunk opening
# ---- trunk opening and rear end. TO BE REPLACED by the measured curves of incoming/exterior/model/shell.npz
OPENING=dict(x_front=52.0,x_rear=55.0,y=(253.0+DY,322.0),r=8.0,flange=1.3)       # rounded rectangle; upright flange for the weatherstrip
END_Y=322.0;END_X=70.0                 # rear end panel, front face; lock_trunk_panel (|x| <= 30.1, z -24..4.7, y 308..325) sits in a window of it
END_WINDOW=(30.2,-24.1,4.8)            # |x|, z from, to
def lerp(P,y,k):P=np.array(P,float);return float(np.interp(y,P[:,0],P[:,k]))
def floor(y):return lerp(FLOOR_PROFILE,y,1)
def trunk(y):return lerp(TRUNK,y,1)
def frail(y):return tuple(lerp(FRAIL,y,k) for k in(1,2,3,4))
def rrail(y):return tuple(lerp(RRAIL,y,k) for k in(1,2,3,4))
def arch(y,r=ARCH_R):
    """z of the arch at y"""
    return RZ+float(np.sqrt(max(0,r*r-(y-RY)**2)))
FILLER_NOTCH=dict(x=(51.0,66.3),y=(230.6+DY,233.3+DY))   # driver's side: rear outer corner of the shelf is cut out for the filler pipe (it rises from (54, 231.6, -16) to FILLER_NECK); flanged edge, rubber-free
