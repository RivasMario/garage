"""round texture coordinates in a .glb to 1/1024 so they compress (python round_uv.py in.glb out.glb)"""
import json,struct,sys,numpy as np
b=bytearray(open(sys.argv[1],'rb').read());n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);o=28+n;done=set()
for m in g['meshes']:
    for p in m['primitives']:
        i=p['attributes'].get('TEXCOORD_0')
        if i is None or i in done:continue
        done.add(i);a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];assert a['componentType']==5126 and v.get('byteStride',8)==8
        x=np.frombuffer(b,np.float32,a['count']*2,o+v.get('byteOffset',0)+a.get('byteOffset',0));x[:]=np.round(x*1024)/1024
open(sys.argv[2],'wb').write(b)
