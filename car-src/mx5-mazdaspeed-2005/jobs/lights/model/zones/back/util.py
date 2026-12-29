import pickle,numpy as np
N=pickle.load(open('/root/pl/z4/r3/w/all.pkl','rb'))
def ray(n,o,d):
    v,t,_=N[n];c=v[t];o=np.array(o,float);d=np.array(d,float);d/=np.linalg.norm(d);e1=c[:,1]-c[:,0];e2=c[:,2]-c[:,0];n_=np.cross(e1,e2);A=np.linalg.norm(n_,axis=1);p=np.cross(d,e2);a=(e1*p).sum(1);ok=(A>1e-7)&(abs(a)>1e-9);a=np.where(ok,a,1);s=o-c[:,0];u=(s*p).sum(1)/a;q=np.cross(s,e1);w=(q@d)/a;k=(q*e2).sum(1)/a;m=ok&(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001);n_/=np.maximum(1e-12,A)[:,None];i=np.where(m)[0];i=i[np.argsort(k[i])];return [(round(float(k[j]),2),(o+d*k[j]).round(2).tolist(),n_[j].round(2).tolist()) for j in i]
