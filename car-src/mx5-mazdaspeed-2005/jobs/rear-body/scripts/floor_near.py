import bpy,numpy as np
R='/root/rb/'
def load(f,n):
    with bpy.data.libraries.load(R+f+'.blend') as (a,b):b.objects=list(n)
    r={}
    for o in b.objects:
        M=np.array(o.matrix_basis);r[o.name]=(np.array([w.co for w in o.data.vertices]).reshape(-1,3)@M[:3,:3].T+M[:3,3],[list(p.vertices) for p in o.data.polygons])
    return r
def parts(v,F):
    p=list(range(len(v)))
    def f(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for q in F:
        for a in q[1:]:p[f(a)]=f(q[0])
    l=np.array([f(i) for i in range(len(v))]);return [v[l==k] for k in np.unique(l)]
U=load('chassis/x_rear_underside',['fuel_tank_hoses','exhaust_hanger_brackets','rear_crossbar','rear_crossbar_bolts','rear_crossmember_bracket','rear_crossmember_bracket_bolts','ppf'])
v=U['fuel_tank_hoses'][0]
for y in np.arange(200.5,204,.5):
    k=v[abs(v[:,1]-y)<.3]
    for a in range(-64,-38,3):
        q=k[(k[:,0]>=a)&(k[:,0]<a+3)]
        if len(q):print('hose y',y,'x',a,a+3,'z',q[:,2].min().round(2),q[:,2].max().round(2))
v=U['exhaust_hanger_brackets'][0];v=v[(v[:,1]<172)]
for z in np.arange(-50,-42.9,.5):
    q=v[abs(v[:,2]-z)<.26]
    if len(q):print('bracket z',z,q.min(0).round(2),q.max(0).round(2))
for n in('rear_crossbar_bolts','rear_crossmember_bracket_bolts'):
    for q in parts(*U[n]):print(n,q.min(0).round(2),q.max(0).round(2),'tip r',np.hypot(*(q[q[:,2]>q[:,2].max()-1][:,:2]-q[:,:2].mean(0)).T).max().round(2))
for n in('rear_crossbar','rear_crossmember_bracket'):
    v=U[n][0];q=v[v[:,2]>v[:,2].max()-.4];print(n,'top',np.unique(q.round(1),axis=0)[::max(1,len(q)//25)].tolist())
v=U['ppf'][0];q=v[v[:,1]<88];print('ppf front',q[q[:,0]<-10.5].min(0),q[q[:,0]<-10.5].max(0),q[:,1].min())
W=load('w/wiring',['wire_loom_clips','wire_loom_front'])
for q in parts(*W['wire_loom_clips']):
    if q[:,0].min()>40 and q[:,2].max()<-40:
        b=q[q[:,2]<q[:,2].min()+.3];print('clip',q.min(0).round(2),q.max(0).round(2),'low',b.min(0).round(2),b.max(0).round(2))
