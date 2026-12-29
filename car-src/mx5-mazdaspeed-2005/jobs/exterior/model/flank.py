"""Moves the side of the car from the front arch back by 1.9 cm, to the wheel centers settled from the scan: front y 17.7, rear y 244.2, z -45.3.
Nose (y < -22) and tail end (y > 325) stay. python3 flank.py IN_FOLDER OUT_FOLDER moves x_exterior.blend and anchors.json."""
import numpy as np
D=1.9
_s=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def w(y):y=np.asarray(y,float);return y+D*(_s((y+22)/24)-_s((y-262)/63))      # build frame -> car
_Y=np.linspace(-120,420,54001);_WY=w(_Y)
def inv(y):return np.interp(y,_WY,_Y)
if __name__=='__main__':
    import sys,os,json,bpy
    I,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(I+'/x_exterior.blend') as (s,d):d.objects=s.objects
    done=set()
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in d.objects:
        assert not o.modifiers and not o.data.shape_keys,o.name
        if o.data.name in done:continue      # the mirrored twin shares the mesh
        done.add(o.data.name)
        n=len(o.data.vertices);a=np.empty(n*3,'f');o.data.vertices.foreach_get('co',a);M=np.array(o.matrix_world);V=a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        V[:,1]=w(V[:,1]);R=np.linalg.inv(M);o.data.vertices.foreach_set('co',(V@R[:3,:3].T+R[:3,3]).astype('f').ravel());o.data.update()
    J=json.load(open(I+'/anchors.json'))
    for v in J.values():v['at'][1]=round(float(w(v['at'][1])),2)
    bpy.data.libraries.write(O+'/x_exterior.blend',set(d.objects));json.dump(J,open(O+'/anchors.json','w'),indent=0);print(len(done),'objects',len(J),'joints',{k for v in J.values() for k in v})
