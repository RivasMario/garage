import json,os,numpy as np
J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cal.json')));K={c:(np.array(v['M']),np.array(v['C']),v['f']) for c,v in J['cams'].items()}
def ray(c,u,v):
    M,C,f=K[c];d=M.T@np.array([(u-750)/f,(v-562)/f,1.]);return C,d/np.linalg.norm(d)
def W(u,v,z=None,y=None,x=None,c='0223'):
    C,d=ray(c,u,v);t=((z-C[2])/d[2] if z is not None else (y-C[1])/d[1] if y is not None else (x-C[0])/d[0]);return tuple(np.round(C+t*d,2))
def px(p,c='0223'):
    M,C,f=K[c];q=M@(np.array(p,float)-C);return 750+f*q[0]/q[2],562+f*q[1]/q[2]
def tri(a,b):  # triangulate [(cam,u,v),...]
    A=np.zeros((3,3));B=np.zeros(3)
    for c,u,v in (a,b):
        C,d=ray(c,u,v);Q=np.eye(3)-np.outer(d,d);A+=Q;B+=Q@C
    return tuple(np.linalg.solve(A,B).round(1))
