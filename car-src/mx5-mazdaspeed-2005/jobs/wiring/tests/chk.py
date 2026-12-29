import pickle,numpy as np
from scipy.spatial import cKDTree
S=pickle.load(open('/root/w/b/solve.pkl','rb'));U=S['U']
def rad(p):
    a,b,c=p[:-2:1],p[1:-1],p[2:];
    k=6;a,b,c=p[:-2*k],p[k:-k],p[2*k:];A=np.linalg.norm(b-a,axis=1);B=np.linalg.norm(c-b,axis=1);C=np.linalg.norm(c-a,axis=1);cr=np.linalg.norm(np.cross(b-a,c-a),axis=1);return A*B*C/np.maximum(2*cr,1e-6)
for n,u in U.items():
    r=rad(u['CC']);i=r.argmin();print(f"{n:22} L{u['s'][-1]:6.0f} R{u['R']:.2f} minbend {r[i]:.1f} at {np.round(u['CC'][i+6],1)}  maxD {np.abs(u['D']).max():.2f}",' colour min', [round(float(rad(q)[2:-2].min()),1) for q in u['Q']] if len(u['Q'])>1 else '')
