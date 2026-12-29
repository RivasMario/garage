"""Coolant lines. ./b.sh model/sys_coolant.py -> work/sys_coolant.blend/.json"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from anchors import at,axis,bolts
begin('coolant')
def spring(n,i,j,ref,w=1.1):
    """spring clamp of line i at joint j"""
    p,d=spot(i,j);return tag(sclamp(n,p,d,REG[i]['od']/2+.005,ref,w=w),i,'clamp')
def pair(i,j0,r0,j1,r1,w=1.1):
    """both clamps of a hose as one object"""
    n=i+'_clamps';return tag(join(n,[spring('c',i,j0,r0,w),spring('c',i,j1,r1,w)]),i,'clamp')
def wormc(n,i,j,ref,w=1.2,s=1):p,d=spot(i,j);return tag(worm(n,p,d*s,REG[i]['od']/2+.005,ref,w=w),i,'clamp')
# ---------------- bypass hose, tape, clamps (the owner's job: every part on its own, nipples stay)
B='bypass_hose'
line(B,seg=32,wall=.2,bore=(2.0,2.6),step=.25)
random_=[(5.2,0,.028),(2.1,1,.03)]
tp=spline(path(B),.2);d=[0]
for a,b in zip(tp,tp[1:]):d.append(d[-1]+(b-a).length)
sg=[q for q,s in zip(tp,d) if 2.15<s<6.2]
tag(tube('tape',sg,lambda s,L:1.0+sum(a*math.sin(s*f+g) for f,g,a in random_)-.035*(s<.12 or s>L-.12),'tape',36,raw=True),B,'fitting')
spring('bypass_clamp_upper',B,'bypass_hose.clamp_upper',(.1,-.5,-1),1.15)
spring('bypass_clamp_lower',B,'bypass_hose.clamp_lower',(-.55,-1,.1),1.1)
# ---------------- throttle body hoses
T_='throttle_body_hose_in'
line(T_,'throttle_body_hose',seg=24,bore=(2,2.2),step=.3)
spring('throttle_body_hose_clamp',T_,'throttle_body_hose.clamp',(1,-.4,-.4),1.0)
spring('throttle_body_hose_clamp_rear',T_,'throttle_body_hose.clamp_rear',(-1,-.6,.3),1.0)
O='throttle_body_hose_out';line(O,seg=20,bore=(2.2,2.0),step=.4);pair(O,O+'.clamps.1',(-1,-.6,.1),O+'.clamps.2',(-1,-.5,.4),1.0)
# ---------------- upper radiator hose
R='upper_radiator_hose';line(R,m='rubbersh',seg=40,bore=(3.6,3.2),step=.4)
wormc('upper_hose_clamp_engine',R,R+'.upper_hose_clamp_engine',(.1,-.55,-1));wormc('upper_hose_clamp_radiator',R,R+'.upper_hose_clamp_radiator',(-1,.1,.3),s=-1)
# ---------------- lower radiator hose
L_='lower_radiator_hose';line(L_,m='rubbersh',seg=36,bore=(3,3.4),step=.6);pair(L_,L_+'.clamps.2',(.2,.3,1),L_+'.clamps.1',(.5,.1,1),1.3)
# ---------------- heater hoses and the water bypass pipe
H1='heater_hose_supply';H2='heater_hose_return';P_='water_bypass_pipe'
line(H1,wall=.3,bore=(4.2,2.4));pair(H1,H1+'.clamps.2',(-.3,0,1),H1+'.clamps.1',(0,-.6,1))
line(H2,wall=.3,bore=(4.2,2.7));pair(H2,H2+'.clamps.2',(.5,0,1),H2+'.clamps.1',(0,-.5,1))
line(P_,m='steel',seg=20,wall=.12,bore=(1.5,0),bead=(.0,0),step=.45)
# ---------------- turbo coolant pipes: metal, banjo joint at both ends (page 2008)
def ring_pipe(i,d0,d1,h0,h1):
    """pipe between two banjo rings; d0, d1 = axes of the rings, away from their seats; h0, h1 = how far the cast boss under each ring goes back"""
    od=REG[i]['od'];p=path(i);f=[];line(i,m='steel',bore=(0,0),seg=16,step=.3)
    for e,u,d,h in((p[0],p[1]-p[0],d0,h0),(p[-1],p[-2]-p[-1],d1,h1)):
        c=e-U(u)*od*.7-U(d)*od*.42;f+=[banjo('b',c,d,od),lathe('b',[(1.15,-h),(1.15,.0),(0,0)],c,d,'castdk',24)]
    tag(join(i+'_fittings',f),i,'fitting')
ring_pipe('turbo_coolant_in',(0,0,1),(1,0,0),2.9,.6)
ring_pipe('turbo_coolant_out',(1,0,0),(1,0,0),1.8,.6)
# ---------------- reservoir hose: cap, over the tank edge, down beside the canister, under the tank, up along the radiator side
V_='reservoir_hose';line(V_,'overflow_hose',seg=18,bore=(1.6,1.8),step=.45)
def clips():
    a=[]
    for k_ in(1,2):
        p,d=spot(V_,f'reservoir_hose_fittings.overflow_hose.{k_}');zt=at(f'radiator.reservoir_hose_fittings.{k_}').z;a+=[strip('c',p,d,.66,k*112,k*62,-.35,.35,'tank',ref=(0,0,1)) for k in(-1,1)];t=U(d.cross(V((0,0,1))))
        for k in(-1,1):a.append(box('c',(p.x+t.x*k*.98,p.y+t.y*k*.98,zt+.07),(.7,.75,.12),'tank',.03,Matrix.Rotation(math.atan2(d.y,d.x),3,'Z')))
        for k in(-1,1):a.append(box('c',(p.x+t.x*k*.72,p.y+t.y*k*.72,(p.z+zt)/2),(.7,.1,p.z-zt),'tank',0,Matrix.Rotation(math.atan2(d.y,d.x),3,'Z')))
    return a
tag(join(V_+'_fittings',clips()),V_,'fitting')
end()
