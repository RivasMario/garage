import sys,os;sys.path.insert(0,'/root/pl/z4/r3')
from pic import *
N=pickle.load(open('/root/pl/z4/r3/w/all.pkl','rb'))
def nb(only=None,hide=(),lo=(-999,)*3,hi=(999,)*3,fade=1.):
    o=[]
    for n,(v,t,k) in N.items():
        if n.startswith(tuple(hide)) or (only and not n.startswith(tuple(only))):continue
        if (v.max(0)<np.array(lo)).any() or (v.min(0)>np.array(hi)).any():continue
        c=v[t];m=((c.min(1)>=np.array(lo))&(c.max(1)<=np.array(hi))).all(1)
        if m.any():o.append((v,t[m],np.asarray(col(n))*fade+230*(1-fade)))
    return o
def mine(files=('mine',),only=None,hide=()):
    o=[]
    for f in files:
        if not os.path.exists(f'/root/pl/z4/r3/w/{f}.pkl'):continue
        for n,q in pickle.load(open(f'/root/pl/z4/r3/w/{f}.pkl','rb')).items():
            if only and not n.startswith(tuple(only)) or n.startswith(tuple(hide)):continue
            v,t=np.asarray(q[0]),np.asarray(q[1])
            if len(q)>2:
                c=np.array(q[2])**(1/2.2)*255
                for a in np.unique(c,axis=0):o.append((v,t[(c==a).all(1)],np.maximum(a,40)))
            else:o.append((v,t,col(n)))
    return o
def shot(f,parts,view,c,w,res=(1000,1000)):raster(parts,(VIEW[view] if isinstance(view,str) else view),c,w,res).save(f'/root/pl/z4/r3/w/{f}.png')
