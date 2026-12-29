"""stand-in for the clutch switch's cable (.36), added to w/nb.pkl; the audio harnesses are real now (ref/w3/x_wiring.blend)"""
import pickle,sys,numpy as np
sys.path.insert(0,'/root/pl/r1');import solve as S
T={'their_clutch_cable':(.36,[(50.6,74.2,-9),(52.5,72.6,-7.7),(54.2,71.35,-7.1),(54.2,66.35,-7.45),(55.5,64.9,-6.4),(59.5,63.5,-5.7),(63,62.6,-6.6),(64.4,60.5,-7.6),(64.45,58,-7.6),(64.45,50,-7.6)])}
N=pickle.load(open('/root/pl/z4/r4/w/nb.pkl','rb'))
for n,(r,P) in T.items():
    p=S.resample(S.smooth(S.resample(np.array(P,float)),1.5,[.5,.5]));t=S.tang(p);x=np.cross(t,(0,0,1.));b=np.linalg.norm(x,axis=1)<.2;x[b]=np.cross(t[b],(0,1.,0));x=S.nrm(x);y=np.cross(t,x);K=12;a=np.arange(K)*2*np.pi/K
    v=(p[:,None]+r*(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None])).reshape(-1,3);f=[]
    for i in range(len(p)-1):
        for j in range(K):A,B=i*K+j,i*K+(j+1)%K;f+=[(A,B,B+K),(A,B+K,A+K)]
    N[n]=(v,np.array(f))
# the bay's file has the booster and the clutch cylinder at their first place; the pedals' wall joints say where they belong
for n,d in(('brake_booster',(-8.1,0,7.6)),('brake_booster_nuts',(-8.1,0,7.6))):N[n]=(N[n][0]+d,N[n][1])
pickle.dump(N,open('/root/pl/z4/r4/w/nb.pkl','wb'))
