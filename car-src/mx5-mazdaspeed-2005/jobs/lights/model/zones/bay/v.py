import sys;sys.path.insert(0,'/root/pl/z4/f1')
from pic import *
HIDE=('hood','front_fender','front_bumper','bumper','front_lower_lip','pedal','dash','cluster','vent_')
def parts(hide=(),only=None,lo=(-999,)*3,hi=(999,)*3):
    N=pickle.load(open('/root/pl/z4/f1/w/nb.pkl','rb'));o=[]
    for n,(v,t) in N.items():
        if n.startswith(HIDE+tuple(hide)) or (only and not n.startswith(only)):continue
        c=v[t];k=((c.min(1)>=np.array(lo))&(c.max(1)<=np.array(hi))).all(1) if (np.array(lo)>-900).any() or (np.array(hi)<900).any() else slice(None)
        o.append((v,t[k],col(n)))
    return o
def shot(f,view,c,w,res=(1100,1100),hide=(),lo=(-999,)*3,hi=(999,)*3,extra=()):raster(parts(hide,None,lo,hi)+list(extra),VIEW.get(view,view),c,w,res).save(f'/root/pl/z4/f1/w/{f}.png')
def mine(lo=(-999,)*3,hi=(999,)*3,skip=()):
    o=[]
    for n,(v,t,c) in pickle.load(open('/root/pl/z4/f1/w/mine.pkl','rb')).items():
        if n in skip:continue
        c=np.array(c)**(1/2.2)*255
        for q in np.unique(c,axis=0):
            m=(c==q).all(1);T=t[m];k=((v[T].min(1)>=lo)&(v[T].max(1)<=hi)).all(1);o.append((v,T[k],np.maximum(q,38)))
    return o
OLDH=('front_harness','abs_harness','wire_')
def full(f,view,c,w,res=(1100,1100),hide=(),lo=(-999,)*3,hi=(999,)*3,mylo=(-999,)*3,myhi=(999,)*3):
    P=[(v,t,q*.45+140) if 1 else 0 for v,t,q in ((v,t,np.asarray(q,float)) for v,t,q in parts(tuple(hide),None,lo,hi))];raster(P+mine(mylo,myhi),VIEW.get(view,view),c,w,res).save(f'/root/pl/z4/f1/w/{f}.png')
