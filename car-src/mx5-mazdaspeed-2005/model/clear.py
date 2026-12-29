"""Fast gap check between centre lines (no meshes).  .venv/bin/python model/clear.py SYSTEM [min_gap]
Uses each system's current paths (work/sys_*.json) and the register for systems not built yet."""
import json,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));me=sys.argv[1];G=float(sys.argv[2]) if len(sys.argv)>2 else .1
L={l['id']:l for l in json.load(open(R+'/spec/lines.json'))};built=[]
for s in('air','coolant','vacuum_fuel','oil_ps_ac','brake_clutch','wiring'):
    f=f'{R}/work/sys_{s}.json'
    if os.path.exists(f):
        built.append(s);L={i:l for i,l in L.items() if l['owner']!=s};L.update({l['id']:l for l in json.load(open(f))})
def cr(p,n=10):
    p=np.array(p,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];t=np.linspace(0,1,max(3,int(np.linalg.norm(c-b)/.25)),endpoint=False)[:,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[p[-1:]])
D={i:cr(l['path']) for i,l in L.items() if l.get('path')};print('built:',built or 'none')
out=[]
for i in D:
    if L[i]['owner']!=me:continue
    for j in D:
        if j==i or (L[j]['owner']==me and j<i):continue
        A,B=D[i],D[j];ro=(L[i]['od']+L[j]['od'])/2;d=np.linalg.norm(A[:,None]-B[None],axis=2)-ro;k=np.unravel_index(d.argmin(),d.shape)
        if d[k]<G:
            e=min(np.linalg.norm(A[k[0]]-q) for q in(A[0],A[-1]));f=min(np.linalg.norm(B[k[1]]-q) for q in(B[0],B[-1]))
            out.append((d[k],i,j,L[j]['owner'],A[k[0]].round(1).tolist(),'near an end of '+i if e<3 else 'near an end of '+j if f<3 else 'mid-run'))
for o in sorted(out):print(f'{o[0]:.2f}',*o[1:])
print(len(out),'pairs closer than',G)
