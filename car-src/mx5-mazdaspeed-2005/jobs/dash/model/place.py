"""Final place of the dash (2026-12-26). The center panel with everything behind it, the console lid, the vents and the switches were built in the first model's coordinates and are moved as rigid groups.
M(group) = 4x4 matrix, first model -> car. Change the numbers here only."""
import numpy as np,math
def mv(x,y,z):m=np.eye(4);m[:3,3]=(x,y,z);return m
def rx(deg,a,b):
    """turn by deg about x (y towards z), point a goes to b"""
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg));m=np.eye(4);m[1:3,1:3]=((c,-s),(s,c));m[:3,3]=np.array(b)-m[:3,:3]@np.array(a);return m
G={'panel':rx(-12,(0,76.0,-8.0),(0,110.9,-3.1)),                 # center panel, radio, heater panel, switch, lighter, transceiver, frame behind them, loom clips
 'center':mv(0,35.18,4.92),                                       # center vents, hazard switch
 'end_l':mv(3.3,30.3,3.4),'end_r':mv(-3.3,30.3,3.4),              # end vents
 'cluster':mv(5,9.5,1),                                           # cluster, hood
 'column':rx(-1,(31,124,1),(35.5,126.2,1.2)),                     # wheel, column
 'console_front':mv(0,30.0,2.9),'boot':mv(0,32,2.9),'switch':mv(0,32,3.1),'lid':mv(0,35,.5)}
def M(g):return G[g]
def P(g,p):return (G[g]@np.r_[np.array(p,float),1])[:3]
def D(g,d):return G[g][:3,:3]@np.array(d,float)
def move(o,g):
    """move a finished mesh object with the group: the object keeps an unturned frame, its origin moves along"""
    import mathutils
    m=mathutils.Matrix(G[g].tolist());b=o.matrix_basis.copy();w=m@b;r=mathutils.Matrix.Translation(w.translation)
    if any(abs(m[i][j]-(i==j))>1e-9 for i in range(3) for j in range(3)):
        N=[(m.to_3x3()@b.to_3x3()@n.vector).normalized() for n in o.data.corner_normals] if o.data.has_custom_normals else None
        o.data.transform(r.inverted()@w)
        if N:o.data.normals_split_custom_set(N)
        o.matrix_basis=r
    else:o.matrix_basis=w
