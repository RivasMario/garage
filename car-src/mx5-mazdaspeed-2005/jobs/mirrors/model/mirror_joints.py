"""Connection points of the power mirrors -> anchors.json
python3 model/mirror_joints.py OUT.json (cm, axes of the bay, driver's side; the passenger's side is x mirrored).
Each point is checked: both parts must have a surface near it. Distances are printed."""
import json,sys
from mx import *
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Vector(ORIGIN);w=lambda p:Vector(p)+O;v=lambda p:w(g(*p));NN=Vector((.24,0,.971));GNN=Vector(g(0,0,1))-Vector(g(0,0,0));GUU=Vector(g(1,0,0))-Vector(g(0,0,0));SD=Vector((0,.94,.34)).normalized()
D='door_shell';J=[]
def j(k,a,b,t,at,d,size,src='estimate',**kw):J.append((k,dict(a='mirror_'+a if a not in(D,'door_harness','dash_shell') else a,b='mirror_'+b if b!=D else b,type=t,at=[round(x,3) for x in at],dir=[round(x,3) for x in Vector(d).normalized()],size=size,src=src,**kw)))
P=Vector(PV);S=lambda y,h:w((0,y,0))+NN*h
j('pivot.housing','base','arm','bore',w(P)+NN*1.0,NN,2.3)
j('housing.arm','arm','housing','rest',w(P)+NN*3,NN,4)
j('gasket.base','base_gasket','base','face',S(4.2,.15),NN,9)
j('gasket.door',D,'base_gasket','face',S(4.2,.02),NN,9,'power-windows/interface.json')
for n,y in(('front',-3.3),('rear',3.3)):
    j(f'screw.{n}.seat','base','screw_'+n,'rest',S(y,.62),-NN,.9);j(f'screw.{n}.thread',D,'screw_'+n,'thread',S(y,-.5),-NN,.5,'power-windows/interface.json')
j('actuator.arm','arm','actuator','rest',v((0,0,-3.95)),GNN,6)
for i,(a,b) in enumerate(((-1.75,1.75),(-1.4,-2.76),(2.45,2.25)),1):j(f'actuator.screw.{i}','actuator','actuator_screws','rest',v((a,b,-2.49)),-GNN,.6)
for n,p in(('outer',(2.6,0)),('lower',(0,-2.6))):
    j(f'pin.{n}.bore','actuator','pin_'+n,'bore',v((*p,-2.08)),GNN,.8,'manual p. 3926: which pins there are');j(f'pin.{n}.ball','pivot_plate','pin_'+n,'ball',v((*p,-1.45)),GNN,.6,'manual p. 3926: which pins there are')
j('plate.ball','actuator','pivot_plate','ball',v((0,0,-1.9)),GNN,2)
j('plate.screw','pivot_plate','pivot_screw','rest',v((0,0,-1.52)),-GNN,1)
for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)),1):j(f'glass.clip.{i}','pivot_plate','glass_holder','clip',v((a*2.81,b*2.81,-1.27)),-GNN,.5,'manual p. 3174: 4 clips')
j('glass.holder','glass_holder','glass','face',v((0,3.4,-.2)),GNN,12)
j('wires.actuator','actuator','head_wires','plug',v((-1.5,-1.5,-4.86)),-GNN,.7)
j('wires.cable','cable','head_wires','wire',w((1.5,0,5.7)),NN,.7)
j('cable.base','base','cable','through',w((0,0,.4)),NN,2.4)
j('plug.mirror','cable','connector','wire',w((-.2,-18.7,-33.08)),(0,1,0),.8)
j('plug.door','connector','door_connector','plug',w((-.2,-21.5,-33.08)),(0,-1,0),2,'manual p. 3173: behind the speaker')
j('plug.harness','door_harness','door_connector','wire',(73.97,95.15,-14.8),(0,0,1),.8,'power-windows/x_door.blend')
C=Vector((18.5,75.4,-13.05))
j('switch.dash','dash_shell','switch','clip',C-SD*.35,SD,4.4,'center-trim/interface.json');j('switch.knob','switch','switch_knob','rest',C,SD,1);j('switch.plug','switch','switch_connector','plug',(18.5,72.76,-14.27),-SD,2)
bpy.ops.wm.open_mainfile(filepath=WORK+'/x_mirrors.blend');bpy.context.view_layer.update();T={};bad=0
def tree(n):
    if n not in T:o=bpy.data.objects.get(n);T[n]=o and BVHTree.FromPolygons([o.matrix_world@x.co for x in o.data.vertices],[p.vertices for p in o.data.polygons])
    return T[n]
for k,x in J:
    d=[(n,tree(n).find_nearest(Vector(x['at']))[3]) for n in(x['a'],x['b']) if tree(n)];far=max(q for _,q in d)>x['size']/2+.25;bad+=far
    print('FAR ' if far else 'ok  ',k,*[f'{n} {q:.2f}' for n,q in d])
used={n for _,x in J for n in(x['a'],x['b'])};no=[o.name for o in bpy.data.objects if not o.name.endswith('_r') and '_off' not in o.name and o.name not in used];print('no joint:',no,' far:',bad)
json.dump(dict(J),open(sys.argv[1],'w'),indent=1)
