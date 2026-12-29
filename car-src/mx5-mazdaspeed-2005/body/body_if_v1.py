"""Shared outline of the car's structure round the engine bay: every sheet-metal seam is written here once, so parts that meet use the same numbers.
cm; x driver's side, y rearward, z up. s = +1 driver's side (left), -1 passenger's side (right)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
SIDE={1:'left',-1:'right'}
# frame rail, box section: y, inner |x|, outer |x|, top z, bottom z. Straight lines between stations
RAIL=np.array([(-44,38.6,46.4,-27.5,-37),(-20,38.6,46.4,-27.5,-37),(-14,36.5,46.4,-27.5,-37),(31.5,36.5,46.4,-27.5,-37),(45.5,26,46.4,-45,-54),(55.4,26,46.4,-47,-54),(60.5,26,46.4,-50,-60),(80,26,46.4,-50,-60)],float)
def rail(y):
    """inner |x|, outer |x|, top z, bottom z at y"""
    return tuple(float(np.interp(y,RAIL[:,0],RAIL[:,k])) for k in(1,2,3,4))
# inner fender: seam with the rail = outer top edge of the rail. Upper edge = ledge under the wing: y, |x| of the inside of the outer wall, z of the ledge top
LEDGE={1:np.array([(-14,66.5,-10.5),(4,65.2,-6.9),(26,65.4,-6.27),(40,65.6,-6.3),(55.4,66.3,-6)],float),-1:np.array([(-14,68.5,-10.5),(4,70.7,-6.9),(26,71.8,-6.3),(40,72.6,-6.3),(55.4,73.3,-6)],float)}
def ledge(s,y):
    """|x| of the inner face of the outer wall, z of the ledge"""
    L=LEDGE[s];return float(np.interp(y,L[:,0],L[:,1])),float(np.interp(y,L[:,0],L[:,2]))
SHELF=-27.5                      # floor of the bay above the wheel, outboard of the step
STEP=48.0                        # |x| of the inboard face of the raised step on the driver's side (air box and reservoir bolt to it, faces inboard)
STEP_OUT=52.6                    # |x| of its outboard face at y -2.6 (duct bracket), top z -24
FENDER_Y=(-14.0,55.4)            # inner fender runs from the corner panel to the firewall
# strut tower: round top, stands on the inner fender. The hole in the inner fender is its foot circle
TOWER=dict(x=54.0,y=24.4,top=-16.5,r_top=7.2,r_foot=9.6,foot=-27.5)
STRUT_STUDS=[(-3.9,-3.9),(3.9,3.9)]     # x (times s), y from the tower axis: two studs with nuts
BAR={1:(49.731,25.209,-5.014),-1:(-49.478,25.016,-5.23)}      # where the strut bar rests on the strut bracket
FIRE_F,FIRE_R=55.4,57.4          # firewall, front and rear face
TUN=(.7,-47.8,12.2,72)           # gearbox tunnel: middle x, z, inside radius, sides of the circle
# front crossmember
CM=dict(tower_z=-37.0,tower_x=(36.6,45.2),tower_y=(14.4,30.8),studs_x=40.6,studs_y=(18.8,26.5),beam_y=(6.8,14.0),beam_z=(-60.4,-53.6),
        mount=(27.0,22.394,-53.02),arm=(30.0,50.7,-54.0),tongue=(30.0,(63.9,70.0),-60.0),rack_y=0.0,rack_z=-55.4,rack_x=(-19.0,13.5),tray=(24.2,5.4,-59.0),
        low=(36.0,(17.1,51.1),-58.5),low_sleeve=6.0,up=(35.5,(11.6,33.6),-42.5),up_sleeve=5.6)     # arm pivots: |x|, y of the front and rear bushing middle, z; bolts along y
TRAY_SIDE=[(43.4,-12.8),(43.4,-26.5)];TRAY_CORNER=(42.4,-42.0)     # undertray: |x|, y of the bolts into the rail underside, and of the stud near the front end
WHEEL=dict(y=19.6,z=-46.0,r=29.8,x=(60.2,81.4))      # front tyre, straight ahead
STAB_PAD=(37.9,-8.4,-42.8,5.0)    # stabilizer bracket under the rail: |x|, y, z of the flat pad facing down, distance of its two threaded holes along y
TRAY_CORNER_Z=-43.0               # face of the small bracket that carries the undertray's corner stud (M6, facing down)
BEAM_BOX=(40.0,46.6,-53.8,-34.15,-26.93,-51.73)     # box bracket on the rail's front end for the bumper beam: |x| from, to, y of its front, z bottom, z top, y of the M8 threads in top and bottom
