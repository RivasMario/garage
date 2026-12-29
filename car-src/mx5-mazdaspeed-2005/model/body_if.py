"""Shared outline of the car's structure: every sheet-metal seam is written here once, so parts that meet use the same numbers. Places where another part mounts are joints (spec/anchors.json), not numbers here.
cm; x driver's side, y rearward, z up. s = +1 driver's side (left), -1 passenger's side (right)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
SIDE={1:'left',-1:'right'}
def table(T,y,k):T=np.asarray(T,float);return float(np.interp(y,T[:,0],T[:,k]))
# ---- firewall: upright wall, slope of the toe board, floor
FIRE_F,FIRE_R=52.0,54.0          # front and rear face of the wall
WALL_LOW=-34.7                   # the wall ends here, then the toe board slopes: (0,.517,-.856)
FLOOR=-54.75;FLOOR_BEAD=-53.6    # top face of the flat floor, top of its beads
FLOOR_X=62.35;FLOOR_FLANGE=-50.0 # outer edge of the floor, upturned against the sill's inner wall, up to this z
TOE=[(FIRE_F,WALL_LOW),(63.42,FLOOR_BEAD),(64.35,-55.0)]    # front face of wall/toe board (y,z): bend, height of the bead tops, underside of the floor
def toe(y):return WALL_LOW-1.6557*(y-FIRE_F)               # z of the toe board's front face at y
BOOSTER=dict(y=56.4,x=41.9,z=-12.4,half=(10.3,10.3),flat=(5.0,6.0))   # dished field: front face y; outline half width/height, flat field on the cabin side half width/height (rear face y 58.4)
COWL_LIP=dict(y=(50.8,54.0),z=[(-66,3.4),(-55,4.5),(-30,5.6),(0,6.7),(30,5.6),(55,3.8),(66,3.2)])   # raised lip at the rear of the bay: y of front and rear edge, (x, z top)
TUN=(.7,-47.8,12.2,72)           # gearbox tunnel: middle x, z, inside radius, sides of the circle
Y_END=80.0                       # the front body ends here, square; rear floor, rear rails and sills go on
# ---- frame rail, box section: y, inner |x|, outer |x|, top z, bottom z. Straight lines between stations
RAIL=np.array([(-44,38.6,46.4,-24.6,-37),(-20,38.6,46.4,-24.6,-37),(-14,36.5,46.4,-24.6,-37),(27.7,36.5,46.4,-24.6,-37),(41.7,26,46.4,-43.5,-54),(51.6,26,46.4,-46.5,-54),(56.7,26,46.4,-46.8,-60),(59.3,26,46.4,-46.8,-60),(64.35,26,46.4,-55,-60),(69.5,26,46.4,-55,-60),(80,26,46.4,-55,-65)],float)
RAIL_ON_BOARD=59.3               # from here back the rail is an open hat with flanges on the underside of toe board and floor; its top follows them
def rail(y):
    """inner |x|, outer |x|, top z, bottom z at y"""
    return tuple(float(np.interp(y,RAIL[:,0],RAIL[:,k])) for k in(1,2,3,4))
# ---- inner fender: seam with the rail = outer top edge of the rail. Upper edge = ledge under the wing: y, |x| of the inside (bay side) of the outer wall, z of the ledge top
_LX={1:[(-14,61.3),(14,61.3),(20,62.5),(52,62.5)],-1:[(-14,63),(-8,63),(0,63.6),(8,64),(24,64),(32,64.6),(40,64),(46,64.6),(52,64.6)]}
_LZ=[(-14,-4.7),(-8,-2.6),(0,-.9),(8,.45),(12.3,.95),(16,1.1),(20,1.5),(24,1.9),(28,2.2),(32,2.45),(36,2.65),(40,2.75),(46,2.95),(52,3.0)]      # underside of the fender's top flange, the same on both sides
LEDGE={s:np.array([(y,np.interp(y,*zip(*_LX[s])),np.interp(y,*zip(*_LZ))) for y in sorted({q[0] for q in _LX[s]+_LZ})],float) for s in(1,-1)}
LEDGE_END=66.6                   # the ledge ends here at the latest, further out is the fender's skin
def ledge(s,y):
    """|x| of the inner face of the outer wall, z of the ledge"""
    return table(LEDGE[s],y,1),table(LEDGE[s],y,2)
LEDGE_W=5.0                      # width of the ledge, outward from that wall; then a rolled edge down
SHELF=-24.6                      # floor of the bay above the wheel, level with the rail's top
STEP,STEP_OUT,STEP_TOP=43.6,47.6,-19.8;STEP_Y=(-17.0,11.0)     # driver's side: raised step on the rail over this y; |x| of the inboard face (air box and reservoir bolt to it) and of the outboard face (duct bracket), z of its top
FENDER_Y=(-14.0,FIRE_F)          # inner fender runs from the corner panel to the firewall
# ---- strut tower: round top, stands on the inner fender and laps the rail's top. The hole in the inner fender is its foot circle
TOWER=dict(x=49.0,y=20.7,top=-13.6,r_top=7.2,r_foot=9.6,foot=-24.6)
STRUT_STUDS=[(-3.9,-3.9),(3.9,3.9)]     # x (times s), y from the tower axis: two studs with nuts
BAR={1:(42.75,20.6,-3.0),-1:(-44.5,20.9,-2.5)}      # where the strut bar's foot rests on the strut bracket
BAR_NUTS={1:[(42.8,23.5),(42.7,17.7)],-1:[(-44.5,23.8),(-44.5,18.0)]}
SPRING=dict(low=(55.6,20.1,-53.7),top=(49.0,20.7,-13.6),r=5.8,above=-31.0,r_low=3.0)     # keep clear: radius r round this line above z -31, r_low below; also in the rail's outer face
WHEEL=dict(y=17.7,z=-45.3,r=29.8,x=(60.2,81.4))      # front tyre, straight ahead
# ---- upper radiator support: top face (y,z), rear edge, bosses of the side arms (x,y,z)
RAD_TOP=[(-41.0,-15.0),(-40,-14.7),(-39,-14.3),(-36,-12.9),(-35,-12.75),(-34,-12.0),(-33,-12.2),(-31.7,-12.6)];RAD_REAR=-31.7
def rad_top(y):return table(RAD_TOP,y,1)
RAD_BOSS=[(-46.4,-27.9,-8.2),(-54.5,-20.8,-6.3),(44.2,-27.7,-9.0),(54.5,-20.8,-6.3)]
# ---- cowl: everything from the wall's top edge rearward to the windshield's lower edge; own part `cowl`, welded to `body`
COWL_SEAM=2.0                    # the wall of `body` ends at this z, y 52..54; the cowl goes on from there with the same faces up to the lip
TOWER_FLAT=42.4                  # |x|: inboard of it the foot of the strut tower is cut flat, beside it the rail's top stays free
# ---- front crossmember
CM=dict(tower_z=-37.0,tower_x=(36.6,45.2),tower_y=(10.6,27.0),studs_x=40.6,studs_y=(15.0,22.7),beam_y=(3.0,10.2),beam_z=(-60.4,-53.6),
        mount=(27.0,22.394,-53.02),arm=(30.0,46.9,-54.0),tongue=(30.0,(60.1,66.2),-60.0),rack_y=-3.8,rack_z=-55.4,rack_x=(-19.0,13.5),tray=(24.2,1.6,-59.0),
        low=(36.0,(13.3,47.3),-58.5),low_sleeve=6.0,up=(35.5,(7.8,29.8),-42.5),up_sleeve=5.6)     # arm pivots: |x|, y of the front and rear bushing middle, z; bolts along y
TRAY_SIDE=[(43.4,-16.6),(43.4,-30.3)];TRAY_CORNER=(42.4,-45.8)     # undertray: |x|, y of the bolts into the rail underside, and of the stud near the front end
STAB_PAD=(37.9,-12.2,-42.8,5.0)    # stabilizer bracket under the rail: |x|, y, z of the flat pad facing down, distance of its two threaded holes along y
TRAY_CORNER_Z=-43.0               # face of the small bracket that carries the undertray's corner stud (M6, facing down)
BEAM_BOX=(40.0,46.6,-53.8,-34.15,-26.93,-51.73)     # box bracket on the rail's front end for the bumper beam: |x| from, to, y of its front, z bottom, z top, y of the M8 threads in top and bottom
# ---- front door pillar (hinge pillar) with the front end of the sill
KICK_X=69.3                      # inner wall of the pillar = side wall of the footwell, y 52..80, above the sill. Wall and toe board of `body` reach out to it above z -47.5; below that `body` ends at FLOOR_X beside the sill
SILL_Y=84.0                      # seam between the pillar's foot and the sill of the rear body (floor and rails end at Y_END)
PILLAR_FRONT=54.0                # front wall of the pillar box and front end of the sill (closed), behind the wheel; `body`'s wall is y 52..54 in front of it, |x| <= KICK_X
PILLAR_TOP=-3.0                  # the pillar box ends here, the cowl's side goes on up
PILLAR_Y=76.0                    # hinge face, looks rearward
def SILL():
    """first shape of the sill's section (x,z), driver's side, from the inner bottom corner on"""
    b=-58.15;return [(62.6,b+.6),(62.6,-47.5),(75.9,-47.5),(75.9,-48.6),(75.0,-52.5),(75.0,-55.3),(73.3,-55.3),(73.3,b+.25),(75.5,b+.25),(75.5,b),(63.6,b)]
PINCH=(70.3,-61.0)               # pinch flange under the sill: x, lower edge
