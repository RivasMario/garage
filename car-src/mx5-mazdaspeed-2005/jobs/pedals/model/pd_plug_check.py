"""Unplugging of the clutch switch connector: one rigid turn about the splice.  python3 model/pd_plug_check.py [max degrees]"""
import sys,os,json,math,numpy as np;D=float(sys.argv[1]) if len(sys.argv)>1 else None;sys.argv=['x','--joined'];R_=os.path.dirname(os.path.abspath(__file__))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open(R_+'/pd_floor_check.py').read())
j=json.load(open(R_+'/../work/pd_clutch_joints.json'))['harness.clutch_switch'];P=np.array(j['at']);X_=np.array(j['swing_axis']);D=D or j['swing_deg'];N='pedal_clutch_switch_plug'
ax=np.array([0,.88295,.46947]);G=S[N];M0=np.array([56.14,74.219,-8.999]);bad=0
print('P',P,'axis',X_)
for g in [0,.5,1,2,3,4,5,6,8,10,12,14,16,18,20,22]:
    if g>D+2.01:break
    t=math.radians(g);K=np.array([[0,-X_[2],X_[1]],[X_[2],0,-X_[0]],[-X_[1],X_[0],0]]);Q=np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K;H=G.transform(np.c_[Q,P-Q@P]);b=H.bounding_box();hit=[];near=[]
    for n,s in S.items():
        if n==N or s is None:continue
        c=s.bounding_box()
        if any(b[i]>c[i+3]+1 or c[i]>b[i+3]+1 for i in range(3)):continue
        v=(H^s).volume();near.append((round(H.min_gap(s,1),3),n[6:]))
        if v>2e-5:hit.append((n,round(v,5)));bad+=1
    m=Q@(M0-P)+P-M0;print(f'{g:4} deg  plug moved {m@ax:.2f} along the axis, {m[0]:.2f} sideways; overlaps {hit or "none"}; closest {sorted(near)[:4]}')
print('UNPLUG SWEEP',"clean" if not bad else f'{bad} overlaps')
