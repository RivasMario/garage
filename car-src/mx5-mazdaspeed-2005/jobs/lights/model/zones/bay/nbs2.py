"""nb0 + my own parts -> w/nb.pkl"""
import pickle,numpy as np
N=pickle.load(open('w/nb0.pkl','rb'))
for f in'ab':
    for k,q in pickle.load(open(f'w/mine_{f}.pkl','rb')).items():N['+'+k]=(np.asarray(q[0],float),np.asarray(q[1]))
pickle.dump(N,open('w/nb.pkl','wb'));print(len(N))
