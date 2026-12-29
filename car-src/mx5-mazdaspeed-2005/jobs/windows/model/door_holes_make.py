"""every hole of the door shell that takes a fastener or clip -> model/door_holes.json. at = centre on the face the head, nut or part sits on; dir = the way that face looks"""
import json,math,os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from door_shape import *
H={};P=INNER_X
def h(n,y,z,d,**k):H[n]=dict(at=[P,round(y,3),round(z,3)],dir=[-1,0,0],d=d,**k)
h('reg_upper_1',160.4,-5.0,1.0,slot=[1.8,1.0],stud=.8);h('reg_upper_2',148.8,-4.0,1.0,slot=[1.8,1.0],stud=.8)          # rear, front
for i,a in enumerate((20,150,270)):h(f'motor_{i+1}',111.5+6.2*math.cos(math.radians(a)),-25+6.2*math.sin(math.radians(a)),.7)
h('stopper_front',141.5,-5.0,.7,slot=[.7,1.9]);h('stopper_rear',173.0,-5.0,.7,slot=[.7,1.9])
h('front_guide_lower',117.4+FD,-34.0,.7);h('rear_guide_upper',guide_y(REAR_GUIDE,-3.5),-3.5,1.0,slot=[1.8,1.0],stud=.8)
for i,(a,b) in enumerate(((1,1),(-1,1),(1,-1),(-1,-1))):h(f'speaker_{i+1}',97.8+a*6.01,-33+b*6.01,.5)
for i,(y,z) in enumerate(((177.8,-13.2),(138.8,-28.8),(172.2,-38.0),(140.8,-45.0),(107.7,-45.0),(95.4,-43.8),(91.7,-23.5),(96.6,-11.0))):h(f'clip_{i+1}',y,z,.85)
for i,y in enumerate((169.0,131.7,105.1)):h(f'tab_{i+1}',y,-1.6,.7,slot=[2.2,.7])
h('inner_handle_screw',116.2,-7.0,.5);h('trim_screw_1',115.4,-12.6,.5);h('trim_screw_2',116.6,-37.8,.5)
h('lock_bellcrank',180.5,-8.9,.75)
for i,(x,y,z) in enumerate(((70.3,179.4,-30.6),(P,176.8,-3.4),(70.3,184.6,-3.6))):H[f'lock_clip_{i+1}']=dict(at=[x,y,z],dir=[-1,0,0],d=.4)      # 1 and 3 on the shoulder (x 70.3), 2 on the flat panel in front of the rear guide's nut
B=-50.5
def b(n,x,y,z,d,**k):H[n]=dict(at=[x,round(y,3),round(z,3)],dir=[0,0,-1],d=d,**k)
BR=-48.8
b('reg_lower_1',73.0,147.0,B,1.0,slot=[1.8,1.0],stud=.8);b('reg_lower_2',73.0,141.2,B,1.0,slot=[1.8,1.0],stud=.8);b('rear_guide_lower',75.0,guide_y(REAR_GUIDE,BR),BR,1.0,slot=[1.8,1.0],stud=.8)
for i,(x,z) in enumerate(((71.2,-15.2),(77.0,-17.0),(72.4,-24.6))):H[f'latch_{i+1}']=dict(at=[x,SHUT_REAR,z],dir=[0,1,0],d=.6)
for i,(y,z) in enumerate(((167.0,-12.6),(181.3,-10.6))):H[f'handle_{i+1}']=dict(at=[round(skin_x(y,z)-.12,3),y,z],dir=[-1,0,0],d=.6)
for n,y,z in(('pad_a_1',144.6,-30.9),('pad_a_2',138.4,-40.6),('pad_b_1',155.6,-34.6),('pad_b_2',173.4,-34.6)):h(n,y,z,.5)
H['grommet']=dict(at=[77.4,SHUT_FRONT,-20.6],dir=[0,-1,0],d=2.9);H['weatherstrip_clip']=dict(at=[70.3,187.3,-4.2],dir=[-1,0,0],d=.6)
json.dump(H,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'door_holes.json'),'w'),indent=1)
