"""Battery, hold-down, vent hose, terminals and the ends of the two battery cables -> ../x_power.blend and ../anchors.json
Run: python3 battery.py    after a change of PLACES in ../../lights/model/zones/back/x_battery_parts.py or of the ways below. cm, car axes.
The main cable is cut at CUT, behind its cover: from there on it is an object of its own, so it swings off the post with its terminal."""
import sys,os,json,math,shutil
HERE=os.path.dirname(os.path.abspath(__file__));JOB=os.path.dirname(HERE);BACK=os.path.join(HERE,*['..']*2,'lights','model','zones','back')
sys.path.insert(0,BACK);os.makedirs(BACK+'/w',exist_ok=True)
import x_battery_parts as B
from h import *
CUT=256.0;CABLE='pwr_cable_battery';LEAD='pwr_cable_battery_end';GROUND='pwr_ground_battery'
cav=lambda k:(np.array(B.CAV[k]['cavities']['B']),np.array(B.CAV[k]['out'],float))
(plus,dp),(minus,dm),(earth,de)=(cav(k) for k in('pwr_battery_plus','pwr_battery_minus','pwr_ground_battery_bolt'))
# ways: over the wheelhouse, down between battery and outer wall, into the boot; and down behind the battery to the bolt in the floor
LEAD_WAY=[(-61.9,260.6,-12.4),(-64.2,265.6,-16.6),(-66.8,270.3,-21.0),(-68.4,274.3,-24.3),(-67.2,277.0,-25.7)]
GROUND_WAY=[(-64.6,299.9,-26.7),(-65.3,301.2,-29.8),(-65.3,301.9,-34.0),(-65.1,302.3,-38.2),(-63.9,302.6,-41.6)]
S=bpy.context.scene.collection
def bend(p):
    a,b,c=p[:-2],p[1:-1],p[2:];u,v,w=np.linalg.norm(b-a,axis=1),np.linalg.norm(c-b,axis=1),np.linalg.norm(c-a,axis=1);s=np.linalg.norm(np.cross(b-a,c-a),axis=1);return float((u*v*w/np.maximum(2*s,1e-9)).min())
def wire(n,pts,r):
    p=spline(pts,8);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.linspace(0,d[-1],int(d[-1]/.7));p=np.c_[[np.interp(t,d,p[:,i]) for i in range(3)]].T
    print(n,'smallest bend',round(bend(p),2));done(n,paint(pipe(p,r,14,raw=True),'wire_col_B'),'wire_col_B');return p
# the finished set, with the old objects out and the main cable cut
NEW=['pwr_battery','pwr_battery_tray','pwr_battery_mounts','pwr_battery_clamp','pwr_battery_clamp_bolt','pwr_battery_vent','pwr_battery_plus','pwr_battery_minus','pwr_ground_battery_bolt']
with bpy.data.libraries.load(JOB+'/x_power.blend') as(src,dst):dst.objects=[n for n in src.objects if n not in NEW+[LEAD,GROUND]]
for o in dst.objects:S.objects.link(o)
c=bpy.data.objects[CABLE];b=bmesh.new();b.from_mesh(c.data);b.transform(c.matrix_world);c.matrix_world=Matrix()
r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,CUT,0),plane_no=(0,1,0),clear_outer=True);ring=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
if ring:bmesh.ops.contextual_create(b,geom=ring)
q=np.array([v.co for v in b.verts if abs(v.co.y-CUT)<1e-3]);mid=(q.max(0)+q.min(0))/2;b.to_mesh(c.data);b.free();print('cut at',mid.round(2))
lead=wire(LEAD,[tuple(mid)]+LEAD_WAY+[plus-dp*.3],.65);wire(GROUND,[minus-dm*.3]+GROUND_WAY+[earth-de*.3],.55)
# joints
f=JOB+'/anchors.json';A=json.load(open(f));J=json.load(open(BACK+'/w/anch_a.json'))
for k in[k for k in A if k.startswith('back.pwr.battery.')]:
    if k[5:] not in J:del A[k]
A.update({'back.'+k:v for k,v in J.items()})
def plug(k,a,b,at,d,size,**x):A[k]={'a':a,'b':b,'type':'plug','at':[round(float(q),3) for q in at],'dir':[round(float(q),3) for q in d],'size':size,'src':'estimate','by':'itself',**x}
A.pop('back.pwr_cable_battery.0.b',None);d=lead[1]-lead[0];d/=np.linalg.norm(d)
plug('back.pwr_cable_battery.end',CABLE,LEAD,mid,d,1.3);A['back.pwr_cable_battery.end']['type']='weld';A['back.pwr_cable_battery.end']['by']='weld'
plug('back.pwr_cable_battery_end.b','pwr_battery_plus',LEAD,plus,dp,1.3);plug('back.pwr_ground_battery.0.a','pwr_battery_minus',GROUND,minus,dm,1.1);plug('back.pwr_ground_battery.0.b','pwr_ground_battery_bolt',GROUND,earth,de,1.1)
json.dump(A,open(f,'w'),indent=1,ensure_ascii=False)
for m_ in list(bpy.data.materials):                                   # one material per name
    k=m_.name.split('.')[0]
    if k!=m_.name and k in bpy.data.materials:m_.user_remap(bpy.data.materials[k])
bpy.context.preferences.filepaths.save_version=0;bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=JOB+'/x_power_new.blend',compress=True);os.replace(JOB+'/x_power_new.blend',JOB+'/x_power.blend');print(len([o for o in bpy.data.objects if o.type=='MESH']),'objects')
shutil.rmtree(BACK+'/w')
