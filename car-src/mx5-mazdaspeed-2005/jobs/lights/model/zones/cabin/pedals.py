"""pedals pressed in steps against my parts and looms"""
import bpy,pickle,re,numpy as np
from mathutils.bvhtree import BVHTree as B
N=pickle.load(open('w/nb.pkl','rb'));M=pickle.load(open('w/mine.pkl','rb'))
PIV=dict(clutch=(64,-8.3,'pedal_clutch|pedal_pad.*'),brake=(64.1,-5.9,'pedal_brake|pedal_brake_pad'),accelerator=(59.9,-13.2,'pedal_accelerator'))
T={k:B.FromPolygons(q[0].tolist(),q[1].tolist()) for k,q in M.items()}
for p,(y,z,rx) in PIV.items():
    for n,(v,t) in N.items():
        if not re.fullmatch(rx,n):continue
        for a in (0,5,10,15,20,25,28):
            r=-np.radians(a);w=v.copy();dy,dz=v[:,1]-y,v[:,2]-z;w[:,1]=y+dy*np.cos(r)-dz*np.sin(r);w[:,2]=z+dy*np.sin(r)+dz*np.cos(r)
            P=B.FromPolygons(w.tolist(),t.tolist())
            for k,q in T.items():
                o=q.overlap(P)
                if o:c=M[k][0][M[k][1][[i for i,_ in o]]].reshape(-1,3);print(p,n,a,k,len(o),c.min(0).round(1).tolist(),c.max(0).round(1).tolist())
