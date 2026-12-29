import sys,pickle,numpy as np;sys.path.insert(0,'/root/pl/z4/f1');import solve as S
from scipy.spatial import cKDTree
U,O=pickle.load(open('/root/pl/z4/f1/w/solved.pkl','rb'));lab=lambda n:f'{n[0]}#{n[1]}' if n[1] else n[0]
print('BEND < 4 od');
for n,u in U.items():
    r,p=S.bend(u['Q'])
    if r<(4*2*u['r'] if u['r']<.35 else 3.5):print('  ',lab(n),u['c'] if 'c' in u else '',round(r,2),'want',round(8*u['r'],2) if u['r']<.35 else 3.5,p.round(1))
P=np.concatenate([u['Q'] for u in U.values()]);OW=np.concatenate([np.full(len(u['Q']),i) for i,u in enumerate(U.values())]);SI=np.concatenate([np.arange(len(u['Q'])) for u in U.values()]);R=np.concatenate([np.full(len(u['Q']),u['r']) for u in U.values()]);T=np.concatenate([S.tang(u['Q']) for u in U.values()]);ID=list(U)
pr=cKDTree(P).query_pairs(1.2,output_type='ndarray');i,j=pr.T;m=OW[i]!=OW[j];i,j=i[m],j[m];d=P[i]-P[j];a=(d*T[j]).sum(1);d-=np.clip(a,-.13,.13)[:,None]*T[j];g=np.linalg.norm(d,axis=1)-R[i]-R[j]
B={}
for q in np.where(g<-.005)[0]:
    k=(OW[i[q]],OW[j[q]]);
    if k not in B or g[q]<B[k][0]:B[k]=(g[q],P[i[q]])
print('STRANDS IN EACH OTHER')
for (x,y),(v,p) in sorted(B.items(),key=lambda q:q[1][0]):
    if any('spl' in U[ID[a]] and U[ID[a]]['spl'][0]==ID[b] for a,b in((x,y),(y,x))) and SI is not None:
        # only count beyond the splice
        s=x if 'spl' in U[ID[x]] and U[ID[x]]['spl'][0]==ID[y] else y
        k=((OW[i]==x)&(OW[j]==y)|(OW[i]==y)&(OW[j]==x));idx=np.where(OW[i]==s,SI[i],SI[j]);k&=idx>=9
        if not k.any() or g[k].min()>-.005:continue
        w=np.where(k)[0][g[k].argmin()];v,p=g[w],P[i[w]]
    print('  ',lab(ID[x]),'|',lab(ID[y]),round(float(v),3),p.round(1))
print('NEIGHBOURS under .15 (surface to strand)')
K=cKDTree(O['P']);out={}
for n,u in U.items():
    if n[0][0]=='~':continue
    q=u['Q'];d,_=K.query(q);
    for r in K.query_ball_point(q,u['r']+.15):pass
    I=K.query_ball_point(q,u['r']+.15)
    for a,l in enumerate(I):
        for b in l:
            k=(O['names'][O['own'][b]],);dd=np.linalg.norm(q[a]-O['P'][b])-u['r'];e=min(a,len(q)-1-a)*.25
            if e<1.3 and k[0][0]=='+':continue
            if k not in out or dd<out[k][0]:out[k]=(dd,lab(n),q[a].round(1))
for k,v in sorted(out.items(),key=lambda q:q[1][0]):print('  ',k[0],round(float(v[0]),3),v[1],v[2])
