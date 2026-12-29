"""triangles of mine that cross a neighbour's (BVH) : python3 hit.py [mine.pkl]"""
import bpy,pickle,sys,numpy as np
from mathutils.bvhtree import BVHTree as B
N=pickle.load(open('w/nb.pkl','rb'));M=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'w/parts.pkl','rb'))
def tree(v,t):return B.FromPolygons(v.tolist(),t.tolist())
NT={}
def run(M,skip=('pedal_harness',)):
    MT={k:tree(q[0],q[1]) for k,q in M.items()};ks=list(M)
    for a,k in enumerate(ks):
        v,t=M[k][:2];lo,hi=v.min(0),v.max(0)
        for n,(w,s) in list(N.items())+[(x,M[x][:2]) for x in ks[a+1:]]:
            if n in skip or (w.min(0)>hi).any() or (w.max(0)<lo).any():continue
            T=MT[n] if n in MT else NT.setdefault(n,tree(w,s));o=MT[k].overlap(T)
            if o:
                c=v[t[[i for i,_ in o]]].reshape(-1,3);d=w[s[[j for _,j in o]]].reshape(-1,3);l=np.maximum(c.min(0),d.min(0));u=np.minimum(c.max(0),d.max(0));print(f'{k:28s}{n:26s}{len(o):5d}',l.round(2).tolist(),u.round(2).tolist())
if __name__=='__main__':run(M)
