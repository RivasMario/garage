"""Lets a rubber hose give a little, so that its ends sit exactly on their joints.
flex(path, end_a, end_b, od, dir_a, dir_b) -> new path.  path = control points of the hose; end_a, end_b = where its ends must be;
dir_a, dir_b (may be None) = direction from that end INTO the hose. The shift is spread smoothly over the whole hose.
Raises TooFar if an end has to move more than max(0.8 cm, 6 % of the length) or no gentle bend exists: then a part is misplaced, not the hose.
Rubber only. A metal pipe does not give: see base.fit_ends().
Test: ./b.sh model/flex.py   (every hose of the bay, with random shifts and turns)"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import math,numpy as np
class TooFar(ValueError):pass
MOVE=.8;PART=.06;LONGER=.05                                       # cm, share of the length, allowed change of length
def curve(p,step=.1):
    """the same round curve through the points that lib.spline draws"""
    p=np.asarray(p,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];t=np.linspace(0,1,max(3,int(np.linalg.norm(c-b)/step)),endpoint=False)[:,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o+[p[-1:]])
def along(c):return np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))])
def length(p):return along(curve(p))[-1]
def even(c,n):
    s=along(c);t=np.linspace(0,s[-1],n);return np.stack([np.interp(t,s,c[:,k]) for k in range(3)],1)
def bend(p,od):
    """tightest bend radius of the hose, measured over a piece as long as it is thick"""
    c=curve(p);L=along(c)[-1];h=max(.25,od*.5);n=max(8,int(L/(h/4)));c=even(c,n);k=max(1,int(round(h/(L/(n-1)))))
    if n<=2*k:return 1e3
    a,b,d=c[:-2*k],c[k:-k],c[2*k:];x=np.linalg.norm(np.cross(b-a,d-a),axis=1)*2;m=np.linalg.norm(b-a,axis=1)*np.linalg.norm(d-b,axis=1)*np.linalg.norm(d-a,axis=1)
    return float((m/np.maximum(x,1e-9)).min())
def flex(path,end_a,end_b,od,dir_a=None,dir_b=None):
    P=np.array([tuple(q) for q in path],float);A=np.array(tuple(end_a),float);B=np.array(tuple(end_b),float);L=length(P);R=bend(P,od)
    da=A-P[0];db=B-P[-1];mv=max(np.linalg.norm(da),np.linalg.norm(db));lim=max(MOVE,PART*L)
    if mv>lim+1e-6:raise TooFar(f'an end has to move {mv:.2f} cm, this hose of {L:.0f} cm gives {lim:.2f}: a part is misplaced')
    unit=lambda v:np.array(tuple(v),float)/np.linalg.norm(tuple(v));turn=[]
    for d,t in((dir_a,P[1]-P[0]),(dir_b,P[-2]-P[-1])):
        t=unit(t);d=t if d is None else unit(d);turn.append(d-t if math.degrees(math.acos(max(-1,min(1,float(d@t)))))>1 else 0*d)
    if mv<2e-3 and not any(np.abs(x).any() for x in turn):
        if mv>0:P[0]=A;P[-1]=B
        return P.tolist()
    if len(P)<7:P=even(curve(P),max(7,int(L/max(1.2*od,1.))+1))     # too few points to bend it smoothly
    s=along(P);s/=s[-1];want=min(2*od,R*.9);best=None
    for part in(.3,.45,.6,.8):                                      # how much of the hose takes the turn of an end
        w=s*s*(3-2*s);Q=P+da*(1-w)[:,None]+db*w[:,None];k=part*L
        for x,u in((turn[0],s*L),(turn[1],(1-s)*L)):Q=Q+x*(u*np.clip(1-u/k,0,1)**2)[:,None]
        for soft in(0,2,5,10,20,40,80):                                     # and, where it is still too tight, let the bends even out
            D=Q
            if soft:
                D=even(curve(Q),max(len(Q),int(L/max(.8*od,.8))+1));e0,e1=D[:2].copy(),D[-2:].copy()
                for _ in range(soft):D[1:-1]+=.25*(D[:-2]+D[2:]-2*D[1:-1]);D[:2]=e0;D[-2:]=e1
            D=D.copy();D[0]=A;D[-1]=B;r=bend(D,od);g=length(D)/L-1
            if abs(g)<=LONGER and r>=want:return D.tolist()
            if best is None or r>best[0]:best=(r,g)
    raise TooFar(f'no gentle bend: tightest radius {best[0]:.2f} of {want:.2f} cm needed, length {best[1]*100:+.1f} %: a part is misplaced')
if __name__=='__main__':
    import json,glob,time;H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));rng=np.random.default_rng(4);n=ok=0;bad={};t=time.time();g=[];far=0
    for f in sorted(glob.glob(H+'/work/sys_*.json')):
        for l in json.load(open(f)):
            if l['material'] not in('rubber','braid'):continue
            p=np.array(l['path']);L=length(p);lim=max(MOVE,PART*L);R0=bend(p,l['od'])
            assert np.allclose(flex(p,p[0],p[-1],l['od'],p[1]-p[0],p[-2]-p[-1]),p)       # nothing to do: nothing changes
            for k in range(20):
                q=[rng.normal(size=3) for _ in range(4)];m=.8*rng.random(2)*(min(1,L/12));a=p[0]+q[0]/np.linalg.norm(q[0])*m[0];b=p[-1]+q[1]/np.linalg.norm(q[1])*m[1]
                u=lambda v:v/np.linalg.norm(v);da=u(u(p[1]-p[0])+.1*q[2]/np.linalg.norm(q[2]));db=u(u(p[-2]-p[-1])+.1*q[3]/np.linalg.norm(q[3]));n+=1
                try:
                    r=np.array(flex(p,a,b,l['od'],da,db));assert np.allclose(r[0],a) and np.allclose(r[-1],b) and abs(length(r)/L-1)<=LONGER and bend(r,l['od'])>=min(2*l['od'],R0*.9)*.99
                    e=max(math.degrees(math.acos(min(1,u(r[1]-r[0])@da))),math.degrees(math.acos(min(1,u(r[-2]-r[-1])@db))));g.append(e);ok+=1
                except TooFar as x:bad.setdefault((l['id'],round(L,1),l['od'],round(R0,1)),[]).append(str(x))
            try:flex(p,p[0]+np.array([lim+.05,0,0]),p[-1],l['od'])
            except TooFar:far+=1
    print(f'{ok} of {n} random shifts bent, end directions within {max(g):.1f} degrees (median {np.median(g):.1f}); {far} hoses refuse a shift over the limit; {time.time()-t:.1f} s')
    for k,v in bad.items():print(' refused',k,len(v),'of 20:',v[0])
