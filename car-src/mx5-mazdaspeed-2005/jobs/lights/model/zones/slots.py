"""new places of our strands in the passenger's grommet: below the finished supply harness, which goes through its upper half -> cross.json"""
import json,pickle,numpy as np
X=json.load(open('/root/pl/cross.json'));A=X['passenger']['at'];A['lamp_fog_feed']=[-62.191,-18.93]
p_={**json.load(open('/root/pl/power.json')),**json.load(open('/root/pl/lights.json'))}
used=[k for k in A if k.split('@')[0] not in('lamp_fog_coil','lamp_fog_switch_f','lamp_fog_power')]
r=np.array([p_[k.split('@')[0]]['od']/2 for k in used]);p=np.array([A[k] for k in used],float)-(-62,-18);p=p*(1,.45)+(0,-.75);G=.03
O=pickle.load(open('w3cl.pkl','rb'))['wire_loom_front']
v,t=pickle.load(open('w3.pkl','rb'))['wire_loom_front'];m=(v[:,0]<-58)&(v[:,1]>49.6)&(v[:,1]<57.4);B=v[m][:,[0,2]]-(-62,-18);print('their loom in the sleeve x',B[:,0].min(),B[:,0].max(),'z',B[:,1].min(),B[:,1].max())
RS=float(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 1.5
# their loom swept over the sleeve, thinned
from scipy.spatial import cKDTree
Bz=B
def over(p):
    d=np.linalg.norm(p[:,None]-p[None],axis=2)+np.eye(len(p))*9;return (r[:,None]+r+G-d).max(),(np.linalg.norm(p,axis=1)+r-RS+.02).max(),(r+.1-np.linalg.norm(p[:,None]-Bz[None],axis=2).min(1)).max()
g=np.random.default_rng(1)
for it in range(6000):
    d=p[:,None]-p[None];L=np.linalg.norm(d,axis=2)+np.eye(len(p));o=np.maximum(0,r[:,None]+r+G-L)*(1-np.eye(len(p)));p=p+(d/L[...,None]*o[...,None]).sum(1)*.4
    q=p[:,None]-Bz[None];e=np.linalg.norm(q,axis=2);j=e.argmin(1);k=np.arange(len(p));w=np.maximum(0,r+.1-e[k,j]);p[:,1]-=w*.8;p[:,0]+=np.sign(p[:,0]-B[:,0].mean())*w*.25
    n=np.linalg.norm(p,axis=1);w=np.maximum(0,n+r-RS+.02);p-=p/n[:,None]*w[:,None]
    if it<4000:p+=g.normal(size=p.shape)*.004*(1-it/4000)
print('left over: each other, sleeve, theirs',[round(float(x),3) for x in over(p)])
A2={k:[round(float(-62+a),3),round(float(-18+b),3)] for k,(a,b) in zip(used,p)};print(A2);print('z',p[:,1].min()-18,p[:,1].max()-18)
X['passenger']['at']=A2;X['passenger']['radius']=RS
import os
if os.path.islink('cross.json'):os.unlink('cross.json')
json.dump(X,open('cross.json','w'))
