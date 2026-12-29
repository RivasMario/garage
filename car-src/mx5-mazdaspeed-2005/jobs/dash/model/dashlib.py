"""Shared start of the dash model (file key "dash"). Each module builds its own objects and saves them on their own:
  from dashlib import *;  begin();  ...objects named dash_*...;  end('shell')      -> work/dash_shell.blend
x_dash.py joins the three into work/x_dash.blend. World cm: x driver side, y rearward, z up."""
import os,sys,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import csg
FIRST=os.environ.get('DASH_FIRST','')                                                # 'panel': build in the first model's coordinates, end() moves the result to its final place (place.py)
_S=ROOT+'/spec/'+('first/' if FIRST else '')
IF=json.load(open(_S+'interface.json'));J=json.load(open(_S+'dash_anchors.json'))
TILT=math.radians(22 if FIRST else 10);PO=V(IF['panel_plane']['origin']);PN=V((0,math.cos(TILT),math.sin(TILT)));PD=V((0,math.sin(TILT),-math.cos(TILT)))
def PP(u,v,w=0):
    """point of the center panel plane: u cm to the PASSENGER side of the car's middle, v down from the top of the radio face, w out towards the seats"""
    return PO+V((-u,0,0))+PD*v+PN*w
PR=Matrix(((-1,0,0),(0,-PD.y,PN.y),(0,-PD.z,PN.z)))   # local (right as seen from the seats, up along the panel, out) -> world; use as R in box(), poly()
def at(i):
    """world position of a joint in spec/dash_anchors.json"""
    j=J[i];return V(j['at'])+(at(j['on']) if j.get('on') else V((0,0,0)))
def axis(i):return V(J[i]['dir']).normalized()
def dashmats():
    mat('dashpad',(37,38,40),.62,0,'rubber',.75,uvs=.35)        # grained soft dash skin
    mat('dashhard',(40,41,43),.55,0,'rubber',.4,uvs=.3)          # grained hard plastic: lower dash, console, glovebox
    mat('panelblk',(30,31,33),.5,0,'rubber',.12,uvs=.2)          # smooth satin black: center panel, heater panel
    mat('gloss',(12,12,14),.16,0);mat('screen',(14,18,30),.08,0,coat=1);mat('lcd',(150,164,112),.3,0);mat('silver',(150,152,155),.38,.7)
    mat('leather',(26,26,28),.55,0,'rubber',.9,uvs=.5);mat('stitch',(170,40,44),.7);mat('printw',(226,228,224),.55);mat('printred',(200,34,40),.5);mat('printblue',(40,120,205),.5);mat('amber',(214,130,40),.4)
    mat('steelblk',(44,45,47),.5,.6);mat('chrome',(205,206,208),.14,1)
def begin():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    dashmats()
def text(n,s,p,size,m='printw',R=None,depth=.012,font=None):
    """flat printed lettering on a surface: middle at p, R as in PR (x right, y up, z out)"""
    c=bpy.data.curves.new(n,'FONT');c.body=s;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=depth/2;c.resolution_u=3
    o=bpy.data.objects.new(n,c);lib.col.objects.link(o);o.matrix_world=Matrix.LocRotScale(V(p),fixR(R or PR).to_quaternion(),None);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(o.matrix_world);bpy.data.objects.remove(o)
    q=bpy.data.objects.new(n,me);lib.col.objects.link(q);me.materials.clear();me.materials.append(MATS[m]);return q
def origin(o,p):
    """move the object's origin to p (its joint or turning axis) without moving the mesh"""
    p=V(p);o.data.transform(Matrix.Translation(-p));o.location=p;return o
def end(name):
    os_=[o for o in bpy.data.objects if o.type=='MESH'];bad=[o.name for o in os_ if not o.name.startswith('dash_') or '.0' in o.name]
    if bad:raise SystemExit('BAD NAMES (every object must be joined into a dash_* part): '+', '.join(bad))
    for o in os_:finalize(o)
    if FIRST:
        import place
        for o in os_:place.move(o,FIRST)
    f=f'{WORK}/dash_{name}.blend';bpy.data.libraries.write(f,set(os_),fake_user=True)
    for o in sorted(os_,key=lambda o:o.name):print('  ',o.name,len(o.data.polygons),'faces')
    print('SAVED',f,len(os_),'objects',sum(len(o.data.polygons) for o in os_),'faces')
