"""Wiring harnesses, sensor leads, accelerator cable, washer hose. ./b.sh model/sys_wiring.py
The way of each line is in spec/lines.json, its ends, plugs and tapes are joints of spec/anchors.json"""
import os,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from anchors import at
begin('wiring')
E_='engine_harness';EF='engine_harness_front';IG='ignition_harness_branch';TP='throttle_sensor_branch';AB='abs_harness';FA='fan_harness';XR='headlamp_relay_harness'
AC='accelerator_cable';HC='hood_release_cable';WA='washer_hose';CM='cam_sensor_lead';CK='crank_sensor_lead';WG='wastegate_valve_lead';X1='xenon_igniter_lead_1';X2='xenon_igniter_lead_2';PS='pressure_switch_lead'
def near(i,p):
    return Run(i).on(p)[0]
def join_to(i,e,t):
    """let end e of a branch end on the middle line of its trunk"""
    p=path(i);p[-1 if e else 0]=near(t,p[-1 if e else 0]);setpath(i,p)
for i,e,t in((CM,1,EF),(CK,1,EF)):join_to(i,e,t)
def sub(i,a,b,step=.15,pts=None):
    """piece of a line between a and b cm (negative: from the end)"""
    q=spline(pts or path(i),step);L=[0]
    for u,v in zip(q,q[1:]):L.append(L[-1]+(v-u).length)
    a=a if a>=0 else L[-1]+a;b=b if b>0 else L[-1]+b;return [c for c,s in zip(q,L) if a<=s<=b]
def corr(R,p=.6,h=.1):return lambda s,L:R-h+h*max(0,math.sin(s/p*2*math.pi))**.5   # corrugated loom, outside radius R
def loom(i,m='loom',seg=14,step=.15,p=.6,**k):return line(i,r=corr(REG[i]['od']/2,p),m=m,seg=seg,step=step,**k)
def taped(i,m='rubbersh',seg=16,**k):R=REG[i]['od']/2;return line(i,r=lambda s,L:R-.03+.03*math.sin(s*2.6),m=m,seg=seg,step=.35,**k)
def wrap(i,j,w,ex=.09,m='tapeblk'):
    """band of tape round line i at joint j, w cm to both sides"""
    s=Run(i).near(j);q=sub(i,s-w,s+w);R=REG[i]['od']/2+ex;fit(i,hol('t',q,lambda s,L:R-.05*(min(s,L-s)<.1),m,wall=ex+.12,bore=(1,1),seg=18,raw=True))
def breakout(i,e,t,L=2.0,w=1.1):
    """moulded breakout: cuff round trunk t and a tapering sleeve on the branch"""
    q=sub(i,0,L) if e==0 else sub(i,-L,0)[::-1];c=q[0];R=REG[t]['od']/2;r=REG[i]['od']/2
    s=spline(path(t),.15);k=min(range(len(s)),key=lambda j:(s[j]-c).length);n=int(w/.15);cu=s[max(0,k-n):k+n+1]
    fit(i,hol('b',cu,lambda s,L:R+.05+.1*min(1,min(s,L-s)/.4),'tapeblk',wall=.2,bore=(1,1),seg=20,raw=True),hol('b',q,lambda s,L:r+.08+max(0,min(R-r,.45))*(1-s/L)**1.5,'tapeblk',wall=.12,bore=(0,.8),seg=18,raw=True))
def taped_on(i,e,j,L=2.0):
    """branch that ends in the harness of another set: a tapering sleeve, taped to the trunk at joint j"""
    R=json.load(open(ROOT+'/jobs/lights/anchors.json'))[j]['size']/2;r=REG[i]['od']/2;q=sub(i,0,L) if e==0 else sub(i,-L,0)[::-1]
    fit(i,hol('b',q,lambda s,L:r+.08+max(0,min(R-r,.45))*(1-s/L)**1.5,'tapeblk',wall=.12,bore=(0,.8),seg=18,raw=True))
def plug(i,e,w,h,l=1.6,up=(0,0,1),m='connector'):
    """connector on end e of line i. The line ends inside its rear boot."""
    p,d=ends_of(i)[e];d=U(d);R=rot(d,up);r=REG[i]['od']/2
    fit(i,box('p',p+d*(l/2),(w,h,l),m,.12,R,2),box('p',p+d*(l*.45)+R.col[1]*(h/2+.06),(w*.4,.22,l*.6),m,.05,R,1),box('p',p+d*(l-.18),(w+.2,h+.2,.3),m,.06,R,1),
        lathe('p',[(r+.03,-.75),(r+.12,-.75),(r+.2,-.1),(max(r+.2,min(w,h)/2-.05),.1)],p,d,'dark',18))
def grommet(i,e,r):
    """rubber grommet where end e goes through a panel"""
    p,d=ends_of(i)[e];d=-U(d);o=REG[i]['od']/2
    fit(i,lathe('g',[(r,-.35),(r,.18),(r*.86,.4),(o+.22,.5),(o+.14,1.0),(o+.03,1.05),(o+.03,.5)],p,d,'dark',26))

# ================= engine harness (one continuous loom)
taped(E_,seg=20);loom(EF);taped(IG,'braidhose');taped(TP)
q=sub(E_,.3,6.2);fit(E_,hol('b',q,lambda s,L:(1.62+.16*math.sin(s/.62*2*math.pi)*(s<L-1.3)-.3*max(0,(s-L+1.3)/1.3)),'dark',wall=.22,bore=(1.5,1.5),seg=24,raw=True))
breakout(IG,0,E_);breakout(TP,0,E_,1.6,.9)
# trunk goes on as the corrugated front branch
fit(EF,hol('t',sub(E_,-1.8,0),lambda s,L:1.27,'tapeblk',wall=.2,bore=(1,0),seg=20,raw=True),hol('t',sub(EF,0,1.7),lambda s,L:1.27-.4*(s/L)**.8,'tapeblk',wall=.12,bore=(0,.8),seg=20,raw=True))
for k,w in((3,.65),(2,.6),(1,.65)):wrap(E_,f'engine_harness.fittings.{k}',w)
# plugs
plug(IG,1,1.5,1.2,.45);plug(TP,1,1.3,1.2,1.3)
p=ends_of(EF)[1][0]+V((0,0,.25));fit(EF,lathe('p',[(.5,-2.2),(.95,-2.1),(.95,-1.0),(1.05,-.95),(1.05,.35),(.7,.35)],p,(0,0,-1),'connector',24))

# sensor leads
for i in(CM,CK,WG):line(i,m='tapeblk',seg=12,step=.3,bore=(1.0,.5));breakout(i,1,EF,1.4,.7)
line(PS,m='tapeblk',seg=12,step=.3,bore=(1.0,.5));taped_on(PS,1,'pressure_switch_lead.lamp_loom',1.4);p=at('ac_cooler_pipe_1_fittings.pressure_switch')
fit(PS,lathe('c',[(0,.78),(.72,.78),(.76,.84),(.76,1.5),(.7,1.6),(.45,1.66),(0,1.66)],p,(0,0,1),'plugbrown',28,lobes=lambda a,r,h:1+(.03*math.cos(8*a) if .9<h<1.5 else 0)))   # plug on the refrigerant pressure switch
for i in(CM,CK):
    p,d=ends_of(i)[0];r=REG[i]['od']/2;fit(i,hol('c',sub(i,0,1.5),lambda s,L:r+.22-.14*s/L,'tapeblk',wall=.12,bore=(1.2,.5),seg=16,raw=True))
plug(WG,0,1.4,1.0,.6)
line('crank_sensor_wire',m='tapeblk',seg=12,step=.4,bore=(.5,.5))                               # from the sensor beside the crankshaft pulley up to its connector on the cover

# ================= branches to the ABS unit and the fans, and lamp harness. The front harness itself is in jobs/lights
taped(AB,seg=18);taped(FA,'tapeblk',14)
taped_on(AB,1,'abs_harness.lamp_loom');taped_on(FA,0,'fan_harness.lamp_loom',1.8)
plug(AB,0,1.9,1.9,.3)
for i,m in enumerate(('wirered','teal','markw','teal')):
    a=2.1*i-3.2;q=sub(AB,.5,2.6);f=frame(q[-1]-q[0]);o=(f[0]*math.cos(a)+f[1]*math.sin(a))
    fit(AB,tube('w',[c+o*(.8+.12*math.sin(math.pi*k/(len(q)-1))) for k,c in enumerate(q)],.11,m,6,raw=True))
for i,e,w in((XR,0,2.0),(XR,1,2.0)):plug(i,e,w,1.8,1.9)
plug(FA,1,1.6,1.2,1.7)
loom(XR)
for k,w,ex in(('_fittings.harness.1',1.1,.16),('.fittings.2',1.1,.16),('.fittings.1',.6,.07),('.fittings.3',.9,.07),('.fittings.4',.9,.07)):wrap(XR,XR+k,w,ex)      # black tape that holds the harness

# ================= igniter leads: rubber boots on the box, one plug each at the headlamp
for i in(X1,X2):
    line(i,m='dark',seg=12,step=.35,bore=(.5,.5));p,d=ends_of(i)[0];p-=d*.2
    fit(i,lathe('b',[(.75,-.5),(.75,.3),(.55,.55),(.5,1.2),(.33,1.3)],p,-d,'grey',20))
    plug(i,1,.85,.85,1.3)

# ================= accelerator cable
line(AC,m='plastic',seg=12,step=.35,bore=(.5,.4))
p,d=ends_of(AC)[0];fit(AC,lathe('g',[(.95,0),(.95,.5),(.6,.8),(.5,2.2),(.36,2.3)],V((p.x,at('body.accelerator_cable_fittings').y+.054,p.z)),(-.03,-1,-.1),'dark',22))
p,d=ends_of(AC)[1];d=U(d);DR=at('throttle_body.accelerator_cable_fittings')+V((.35,0,0));top=DR+V((0,.35,1.62))
fit(AC,lathe('t',[(.42,-1.2),(.42,1.9),(.2,1.9)],p,d,'zinc',18),nut('n',p-d*.75,d,1.35,.5,'zinc'),nut('n',p+d*.18,d,1.35,.5,'zinc'),lathe('w',[(.45,-.25),(1.0,-.25),(1.0,-.14),(.45,-.14)],p,d,'zinc',24),
    lathe('b',[(.44,1.6),(.52,1.7),(.4,2.0),(.48,2.2),(.34,2.45),(.42,2.65),(.2,2.95),(.12,3.1)],p,d,'dark',18),tube('w',[p+d*1.5,p+d*2.9,(p+d*2.9).lerp(top,.5)+V((0,0,.05)),top],.075,'steel',8,.3))
R=rot(d,(0,0,1));xR=R.col[0] if R.col[0].x>0 else -R.col[0]
fit(AC,box('k',p+d*.02+xR*.75-R.col[1]*.1,(3.2,2.1,.2),'metalblk',.06,R,1))
fit(AC,lathe('d',[(.3,-.36),(1.75,-.36),(1.75,-.26),(1.52,-.08),(1.52,.08),(1.75,.26),(1.75,.36),(.3,.36)],DR,(1,0,0),'zinc',36),lathe('e',[(0,-.28),(.2,-.28),(.2,.28),(0,.28)],top+V((0,0,-.02)),(1,0,0),'steel',12))

# ================= line at the driver side cowl corner, and washer hose
line(HC,m='plastic',seg=14,step=.4,bore=(.5,.5));
for e,hole_,s0,s1 in((0,.86,0,-.5),(1,.735,.64,-.06)):      # grommet: neck in the hole of the sheet, flange on the engine bay side of it (s0 = that face of the sheet, along the cable from its end)
    p,d=ends_of(HC)[e];fit(HC,lathe('g',[(.37,s1),(hole_,s1),(hole_,s0),(hole_+.24,s0),(hole_+.24,s0+.16),(hole_,s0+.34),(.55,s0+.4),(.48,s0+(.95 if e==0 else .6)),(.38,s0+(1.0 if e==0 else .65)),(.38,s0+.3)],p,-U(d),'dark',26))
fit(HC,lathe('l',[(.36,-.45),(.375,-.45),(.375,.45),(.36,.45)],*spot(HC,'hood_release_cable.fittings.2'),'markw',18))
line(WA,m='rubber',seg=14,step=.35,bore=(1.6,.5));grommet(WA,1,1.0)

end()
