"""Brake and clutch pipes. ./b.sh model/sys_brake_clutch.py -> work/sys_brake_clutch.blend/.json. The way of each pipe is in spec/lines.json, its ends and clips are joints of spec/anchors.json
Port order on the ABS unit is the manual's (p.5269): motor side = firewall side, connector side = front of the car, so seen from the front
rear left = master cylinder primary, rear right = master cylinder secondary, front right = left front wheel, front left = rear brakes, side port on the motor side = right front wheel."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
from anchors import at,axis
begin('brake_clutch')
def near(i,q):
    """nearest point of line i to q (a point or a joint id), and its direction"""
    return Run(i).on(q)
def flare(i,e):
    """flare nut with its thread at end e of line i"""
    p,d=ends_of(i)[e];d=-d;fit(i,nut('n',p,d,1.0,1.05,'zinc'),lathe('n',[(0,-.3),(.42,-.3),(.42,.02),(0,.02)],p,d,'zinc',20),lathe('n',[(.45,1.0),(.36,1.25),(.25,1.3)],p,d,'zinc',20))
def sleeve(i,a,b):
    """black sleeving, a tube around the pipe with open ends, from the point of the line nearest a to the one nearest b"""
    p=spline(path(i),.35);f=lambda q:min(range(len(p)),key=lambda k:(p[k]-V(q)).length);k0,k1=sorted((f(a),f(b)));q=p[k0:k1+1]
    T=[(q[min(j+1,len(q)-1)]-q[max(j-1,0)]).normalized() for j in range(len(q))];x=frame(T[0])[0];sg=14;vs=[];fs=[];ro=.4;ri=.325
    for c,t in zip(q,T):
        x=(x-t*x.dot(t)).normalized();y=t.cross(x)
        for r in(ro,ri):vs+=[c+(x*math.cos(2*math.pi*j/sg)+y*math.sin(2*math.pi*j/sg))*r for j in range(sg)]
    n=len(q)
    for k in range(n-1):
        for j in range(sg):
            u=(j+1)%sg;A=2*sg*k;B=A+2*sg;fs+=[(A+j,A+u,B+u,B+j),(A+sg+u,A+sg+j,B+sg+j,B+sg+u)]
    for j in range(sg):
        u=(j+1)%sg;E=2*sg*(n-1);fs+=[(u,j,sg+j,sg+u),(E+j,E+u,E+sg+u,E+sg+j)]
    o=obj('s',vs,fs,'rubbersh');sm(o,50);fit(i,o)
def band(i,q,m='zinc',w=.8,r=.25):
    p,d=near(i,q);fit(i,lathe('c',[(r-.03,-w/2),(r+.12,-w/2),(r+.12,w/2),(r-.03,w/2),(r-.03,-w/2)],p,d,m,18));return p
def wallclip(i,q,wall,m='zinc',down=False):
    """P-clip: band around the pipe, tongue and bolt on the face of the firewall at joint `wall`"""
    p=band(i,q,m);d=near(i,q)[1];s=V((0,0,1)) if abs(d.z)<.7 else V((1,0,0));s=-s if down else s;c=p+s*.85
    ya=p.y+.15;yw=at(wall).y;fit(i,box('c',(p.x+s.x*.75,(ya+yw)/2,p.z+s.z*.75),(.8+abs(s.x)*.75,yw-ya,.8+abs(s.z)*.75),m,.05),bolt((c.x,ya+.02,c.z),(0,-1,0),.7,'zinc',.4))
def atx(i,x,near_z):
    """place on line i where it passes x, along the firewall"""
    R=Run(i);k=min((k for k,p in enumerate(R.p) if p.y>50 and abs(p.z-near_z)<5),key=lambda k:abs(R.p[k].x-x));return R.p[k],R.dir(R.L[k])
def rack(q,ids,m='plastic',w=1.0):
    """clip on the upright firewall: plate at joint q, reaching up to its pipes when they pass higher, a short arm and a band for each. The clip belongs to the first line"""
    Q=at(q);i=ids[0];P=[atx(k,Q.x,Q.z) for k in ids];z0=min(Q.z,*(p.z for p,_ in P))-.4;z1=max(Q.z,*(p.z for p,_ in P))+.4
    if z1>2.2>Q.z+.4:      # reaches up over the seam (z 2.0) to the cowl: foot flat on the firewall, the upper part stands .12 off the sheet
        z1=max(p.z for p,_ in P)+.12;fit(i,box('c',(Q.x,Q.y-.12,(z0+1.9)/2),(w*1.3,.24,1.9-z0),m,.05),box('c',(Q.x,Q.y-.2,(1.6+z1)/2),(w*1.3,.16,z1-1.6),m,.04))
    else:fit(i,box('c',(Q.x,Q.y-.12,(z0+z1)/2),(w*1.3,.24,z1-z0),m,.05))
    for p,d in P:fit(i,lathe('c',[(.23,-w/2),(.38,-w/2),(.38,w/2),(.23,w/2),(.23,-w/2)],p,d,m,18),box('c',(Q.x,(p.y+.33+Q.y-.2)/2,p.z),(w*.8,Q.y-.2-p.y-.33+.04,.4),m,.03) if Q.y-.2-p.y-.33>.02 else None)
def union(i,e,c,s,af=1.0):
    """pipe end through a bracket tab (centre c, size s, welded to 'body'): flare nut above, hose union and lock plate below"""
    p,d=ends_of(i)[e];fit(i,box('b',c,s,'zinc',.05),nut('n',p-d*1.35,d,af,1.2,'zinc'),nut('n',p-d*.05,d,af+.35,1.0,'zinc'),lathe('n',[(.6,.9),(.6,1.5),(.5,1.65),(0,1.65)],p,d,'zinc',20))

A='brake_pipe_primary';B='brake_pipe_secondary';LF='brake_pipe_front_left';RF='brake_pipe_front_right';R='brake_pipe_rear';M='brake_pipe_mc_a';N='brake_pipe_mc_b';C='clutch_pipe';H_='clutch_hose'

# ---------------- pipes
FL={A:(1,1),B:(1,1),LF:(1,1),RF:(1,1),R:(1,0),M:(1,1),N:(1,1),C:(1,0)}      # ends with a flare under the nut
def flared(i):
    r=REG[i]['od']/2;e0,e1=FL[i];return lambda s,L:r+(.15 if i==RF else .1)*max(0,1-s/.3)*e0+.1*max(0,1-(L-s)/.3)*e1
for i in FL:line(i,m='grey',seg=14,step=.4,bore=(.6,.6),r=flared(i))
line(H_,m='rubber',seg=20,step=.4,bore=(1,1))
for i in(A,B,LF,RF,R):flare(i,0)
for i in(A,B,M,N):flare(i,1)
for i in(M,N):flare(i,0)
# clutch master cylinder union, then the nut
cs,cd=ends_of(C)[0];cd=-cd;flare(C,0);fit(C,lathe('u',[(0,-1.5),(.72,-1.5),(.72,0),(0,0)],cs,cd,'zinc',24),lathe('u',[(0,-2.6),(.45,-2.6),(.45,-1.4),(0,-1.4)],cs,cd,'zinc',18))
# brass union between clutch pipe and clutch hose
p,d=ends_of(H_)[0];d=-d
fit(H_,nut('b',p-d*.2,d,1.25,.9,'brass'),lathe('b',[(0,.6),(.6,.6),(.6,1.0),(.68,1.05),(.68,1.4),(.6,1.45),(.6,1.7),(.66,1.75),(.66,3.0),(.56,3.1)],p,d,'brass',24),nut('b',p+d*1.45,d,1.35,.4,'brass'))
# ---------------- ends where a pipe leaves the bay
def bulkhead(i):
    """pipe end screwed into a union that passes through a body panel"""
    flare(i,1);p,d=ends_of(i)[1];fit(i,lathe('w',[(0,-.4),(1.1,-.4),(1.1,.12),(1.0,.2),(0,.2)],p,-d,'zinc',28),nut('n',p-d*.18,-d,1.4,.45,'zinc'))
bulkhead(LF);bulkhead(RF)
union(R,1,at('body.brake_pipe_rear_fittings')-V((0,.9,0)),(2.0,2.0,.3));union(H_,1,at('body.clutch_hose_fittings')-V((0,1.0,0)),(2.2,2.2,.3),1.35)
for i,q in((R,'body.brake_pipe_rear_fittings'),(H_,'body.clutch_hose_fittings')):      # foot of the tab, flat on the sloped toe board
    d=U(axis(q));x=V((1,0,0));fit(i,box('b',at(q)+d*.11,(2.0,1.3,.22),'zinc',.04,Matrix((x,d.cross(x),d)).transposed()))
# rigid pipe from that union to the inlet of the clutch release cylinder (manual 5432 shows a rigid pipe there, its way is an estimate)
p=ends_of(H_)[1][0];q=at('clutch_release_cylinder.clutch_hose_fittings');U_=V((0,0,1))
fit(H_,tube('p',spline([p-U_*1.2,p-U_*2.0,(p+q)/2+V((0,.6,-p.z/2-q.z/2+q.z+1.5)),q+U_*1.6,q-U_*.3],.35),.24,'grey',14),nut('n',q-U_*.1,U_,1.0,1.0,'zinc'))
# ---------------- black sleeving seen in the photo
sleeve(A,(-44,47,.5),(-19.2,51.2,3.4));sleeve(A,(-15.5,51.3,3.5),(9,51.3,3.7));sleeve(A,(25,51.3,3.7),(32.4,51.0,-.8))
sleeve(B,(-42,47.7,2),(-19.4,51.2,4.3));sleeve(B,(-15.5,51.3,4.4),(-12.5,51.3,4.4));sleeve(B,(25.5,51.3,4.6),(35.1,50.6,.5))
sleeve(LF,(-20,50.5,-6.5),(-10,49.7,-2.2));sleeve(LF,(24,51.3,-1.6),(30,48.3,-7));sleeve(RF,(-38.3,45.8,-.5),(-37.2,46.8,-5))
sleeve(C,(39,51.3,2.6),(35.8,51.3,2.6));sleeve(C,(-10,51.3,2.7),(-31,47.2,-1.7));sleeve(M,(48.5,32.6,-11.2),(44,38.8,-20.4))
# ---------------- clips on the firewall
for k in(1,2):rack(f'body.brake_pipe_primary_fittings.{k}',(A,B))
rack('body.brake_pipe_front_left_fittings.2',(LF,))
wallclip(C,'clutch_pipe.fittings','body.clutch_pipe_fittings','yellow',True)
end()
