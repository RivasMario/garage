"""Lowers the top of the seat cushions to the height measured on the car. One edit of the finished mesh in jobs/interior/x_interior.blend; it refuses to run twice.
./b.sh jobs/interior/model/cushion_height.py [OUT.blend]      cm: x driver's side, y rearward, z up
Measured to about 1.5 cm on the empty passenger's seat, four times: front of the cushion z -32.6 (was -28.9), then falling towards the back.
Only the foam gets thinner. Frame, slide rails and floor beams stay: a lower frame would run into the shoulder of the tunnel."""
import sys,os;SRC=os.path.abspath(__file__).rsplit('/jobs/',1)[0]
import bpy,numpy as np
FILE=f'{SRC}/jobs/interior/x_interior.blend';OUT=sys.argv[-1] if sys.argv[-1].endswith('.blend') else FILE
PAN=-39.75                                                # top of the seat pan, joint seat.cushion.frame
THICK=((114,.66),(124,.66),(142,.52),(166,.52))           # y, how much of the foam's height above the pan stays
bpy.ops.wm.open_mainfile(filepath=FILE);done=set()
for n in('seat_cushion','seat_cushion_r'):
    o=bpy.data.objects[n];me=o.data
    if me.name in done:continue
    done.add(me.name);c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3);w=np.array(o.matrix_world);p=c@w[:3,:3].T+w[:3,3];top=p[:,2].max()
    assert top>-28,f'{n}: already lowered, top at {top:.1f}'
    p[:,2]=np.where(p[:,2]>PAN,PAN+(p[:,2]-PAN)*np.interp(p[:,1],*zip(*THICK)),p[:,2])
    me.vertices.foreach_set('co',((p-w[:3,3])@np.linalg.inv(w[:3,:3]).T).astype('f').ravel());me.update();print(n,'top',round(float(top),1),'->',round(float(p[:,2].max()),1))
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True)
