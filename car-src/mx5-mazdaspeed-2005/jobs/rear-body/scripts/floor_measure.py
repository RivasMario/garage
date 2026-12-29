import bpy,numpy as np,sys
def seg(o,y):
    M=np.array(o.matrix_world);v=np.array([w.co for w in o.data.vertices])@M[:3,:3].T+M[:3,3];S=[]
    for p in o.data.polygons:
        q=v[list(p.vertices)];d=q[:,1]-y;P=[]
        for a in range(len(q)):
            b=(a+1)%len(q)
            if d[a]*d[b]<0:t=d[a]/(d[a]-d[b]);P.append((q[a]+(q[b]-q[a])*t)[[0,2]])
        if len(P)==2:S.append(P)
    return np.array(S)
if __name__=='__main__':
    with bpy.data.libraries.load('parts/body.blend') as (a,b):b.objects=['body','frame_rail_left','frame_rail_right']
    for y in (77.5,78.8,79.5,79.9,79.99):
        S=seg(b.objects[0],y);print('\nbody y',y)
        for x in [-70,-69,-68,-67,-40,-20,-14,-13,-12,-11.7,-11.5,-11.3,-11.1,-10.8,-10.4,-10,-9,-8,-6,-4,-2,.7,3,5,7,9,10,11,12,13,14,15,17,20,22,24,24.6,24.8,25,25.2,25.4,25.7,26,27,30,40]:
            z=[p[0][1]+(x-p[0][0])*(p[1][1]-p[0][1])/(p[1][0]-p[0][0]) for p in S if (p[0][0]-x)*(p[1][0]-x)<0];print(x,sorted({round(float(q),2) for q in z}),end='; ')
