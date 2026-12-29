import sys;sys.path[:0]=['/tmp/w/b','/tmp/w/ext']
import numpy as np,json
import skin as K,tail as T,nose
from scipy.interpolate import make_interp_spline,PchipInterpolator
C=K.C
def res(p,n,closed=False,smooth=0):
    p=np.asarray(p,float);p=np.vstack([p,p[:1]]) if closed else p;t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if closed:
        from scipy.interpolate import CubicSpline;return CubicSpline(t,p,bc_type='periodic')(np.linspace(0,t[-1],n))
    return PchipInterpolator(t,p)(np.linspace(0,t[-1],n))
J={}
J['hoodfender']=res([(62.4,-32.0,0),(63.3,-22,0),(64.2,-10,0),(64.8,2,0),(65.2,14,0),(65.6,27,0),(66.1,42,0),(66.5,57,0),(66.7,70,0),(66.3,82,0)],80)
J['hoodrear']=res([(66.3,82,0),(63,77.6,0),(57.5,73.5,0),(50,69.6,0),(41,66.2,0),(31,63.4,0),(20,61.5,0),(10,60.5,0),(0,60.2,0)],60)
J['archfront']=res([(0,-4.4,-18.4),(0,.3,-16.4),(0,6.9,-14.7),(0,13.9,-13.9),(0,20.7,-14.3),(0,27.8,-16.4),(0,34.1,-19.8),(0,39.4,-24.2),(0,44.9,-30.9),(0,48.5,-37.7),(0,50.9,-45.3),(0,51.9,-52),(0,52,-56.5)],90)
d=C['dr'];J['door']=res([(0,90,3.4),(0,84,2.9),(0,79.5,.6),(0,76.8,-5),(0,75.7,-12),(0,75.6,-20),(0,76.2,-29),(0,77.4,-39),(0,79.4,-45.6),(0,83,-48.0),(0,88,-48.4),(0,110,-48.1),(0,135,-47.8),(0,158,-47.4),(0,169,-46.2),(0,179,-42.6),(0,186.6,-34.8),(0,190.4,-25),(0,191.4,-14),(0,190.8,-2.5),(0,189,3.4),(0,187,6.4)],200)
J['silljoint']=np.array([(0,84.9,-48.3),(0,85.4,-56.2)])
J['sillbottom']=res([(0,52,-56.6),(0,85,-56.2),(0,130,-55.8),(0,165,-54.8),(0,190,-54),(0,208.7,-53.2)],60)
J['archrear']=res([(0,208.7,-53.2),(0,208.6,-44.6),(0,209.4,-34.4),(0,211.7,-27.8),(0,215.4,-21.2),(0,220.9,-16.3),(0,227.5,-13),(0,235.2,-11.2),(0,244.2,-10.9),(0,253.5,-12.1),(0,260.2,-13.6),(0,266.5,-17.4),(0,271.8,-23.5),(0,275.6,-31.5),(0,277.8,-41),(0,278.4,-50.4)],120)
J['bumperfender']=res([(0,260.2,-13.6),(0,270,-13.2),(0,280,-12.7),(0,290,-12.1),(0,300.8,-11.5)],40)
J['trunkside']=res([(50,250.5,0),(50,262,0),(49.8,280,0),(49.8,297,0),(50.3,308,0)],40)
J['trunkfront']=res([(0,255.5,0),(25,254.5,0),(40,253,0),(50,250.5,0)],40)
J['topbase']=res([(75.6,188.9,0),(75.6,200,0),(74.6,211,0),(70.5,221,0),(65,229.5,0),(58.5,237,0),(51,243.5,0),(42,247.3,0),(30,249.4,0),(15,250.3,0),(0,250.5,0)],100)
J['fuellid']=np.array([(65.5+7*np.cos(a),242.8+7*np.sin(a),0) for a in np.linspace(0,2*np.pi,61)])
def body_xy(q):   # z on the skin at (x,y): walk phi
    cb=np.load('/tmp/w/b/skin0.npy');o=[]
    p=np.linspace(np.radians(15),np.pi/2,900)
    for x,y,_ in q:
        S=K.surf(cb,0*p+y,p);x_=S[:,0];i=np.where((x_[:-1]-x)*(x_[1:]-x)<=0)[0];i=i[-1] if len(i) else len(p)-2;u=(x-x_[i])/(x_[i+1]-x_[i]+1e-12);o.append(S[i]*(1-u)+S[i+1]*u if abs(x)>1e-6 else S[-1])
    return np.array(o)
def body_yz(q):
    cb=np.load('/tmp/w/b/skin0.npy');o=[];p=np.linspace(np.radians(-24),np.radians(75),1500)
    for _,y,z in q:
        S=K.surf(cb,0*p+y,p);i=np.where((S[:-1,2]-z)*(S[1:,2]-z)<=0)[0][0];u=(z-S[i,2])/(S[i+1,2]-S[i,2]);o.append(S[i]*(1-u)+S[i+1]*u)
    return np.array(o)
for k in('hoodfender','hoodrear','trunkside','trunkfront','topbase','fuellid'):J[k]=body_xy(J[k])
for k in('archfront','door','silljoint','sillbottom','archrear','bumperfender'):J[k]=body_yz(J[k])
J['lamp_xz']=res([(40.5,0,-1),(44,0,.9),(50,0,1.9),(56,0,1.9),(61,0,1.5),(65.6,0,.3),(68.9,0,-2.5),(70.6,0,-6.5),(70.3,0,-10.6),(67.6,0,-14),(63,0,-15),(57,0,-14.9),(50,0,-14.1),(45,0,-12.7),(41.3,0,-10),(39.5,0,-7.2),(39.5,0,-3.8)],120,True)
J['lamp_xz'][:,0]=38.4+(J['lamp_xz'][:,0]-39.5)*33.1/31.1;J['lamp_xz'][:,2]+=1.5
P=dict(EM=(0,326.2,3.2),BADGE_L=(33,323,2.3),BADGE_R=(-32,323,2.2),LOCK=(-20.7,330.1,-14.1),RM=(75.8,291.7,-26.5),ANT=(66.3,284,8.),HEADER=(0,132.4,45.0),GLASSTOP=(0,124.7,41.9),TOPSTUD=(51.4,247.3,12.4))
J['liptop_rear']=res([(77.8,277.8,-41.2),(72.6,297,-40),(66,309,-39.2),(58,318,-38.3),(42,327,-37.2),(20,331,-36.6),(0,331.5,-36.5)],100)
J['lipbot_rear']=res([(76,278,-50.3),(70,297,-49),(64,308.5,-48),(58.5,314.5,-46.3),(54.5,319,-43),(49.5,323,-40.4),(42,326.5,-39.5),(20,331,-39.4),(0,331.5,-39.4)],120)
np.savez('/tmp/w/s2/shell.npz',body=np.load('/tmp/w/b/skin0.npy'),tail=np.load('/tmp/w/b/tail.npy'),**{'c_'+k:v for k,v in J.items()},**{'p_'+k:np.array(v,float) for k,v in P.items()})
if 0:print(k,v[::max(1,len(v)//6)].round(1).tolist())
