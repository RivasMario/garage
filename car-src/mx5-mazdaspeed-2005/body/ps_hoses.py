"""Lower ends of the two power steering hoses on the new steering gear: patches spec/lines.json (paths) and spec/anchors.json (joints).
python3 body/ps_hoses.py      absolute numbers, so it can run any number of times; run it after body/joints_make.py. body/steering_gear.py imports the port places from here"""
import json,os,re
from math import sin,cos,radians,sqrt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESS=(26.3,3.1,-48.2)      # seat of the banjo, middle, facing up
RET=(31.3,0.2,-49.6)        # seat of the return nipple = mouth of the hose, facing up
EYE=.46                     # pipe middle above the seat
PATHS={'ps_pressure_hose':[(22.85,6.9,-29.0),(22.9,6.95,-30.0),(23.2,7.15,-36.0),(23.5,7.2,-40.5),(23.95,6.95,-43.3),(24.5,6.35,-45.4),(24.75,5.5,-46.9),(24.85,4.6,-47.55)],
 'ps_return_hose':[(31.32,.13,-47.8),(31.7,-.7,-46.6),(32.5,-2.6,-46.2),(33.3,-4.7,-47.4),(34.0,-6.6,-49.8),(34.9,-8.4,-52.8),(36.2,-9.9,-55.4),(37.708,-10.884,-56.91),(38.0,-11.4,-57.0)]}
def main():
    f=R+'/spec/anchors.json';J=json.load(open(f))
    def ab(i):
        j=J[i];p=j['at'];q=ab(j['on']) if j.get('on') else (0,0,0);return [a+b for a,b in zip(p,q)]
    def put(i,p,**k):
        j=J[i];j.update(k);q=ab(j['on']) if j.get('on') else (0,0,0);j['at']=[round(a-b,4) for a,b in zip(p,q)]
        if 'pads' in j:j['pads']=[[round(c,3) for c in q] for q in j['pads']]
    x,y,z=PRESS
    put('steering_gear.ps_pressure_hose_fittings',PRESS,dir=[0,0,1])
    put('steering_gear.ps_pressure_hose',(x-1.15,y,z),dir=[0,0,1],size=[.5,.5],pads=[(-.1,0,0),(.05,0,0),(-.05,.15,0),(-.05,-.15,0),(.1,.1,0)])
    ring=[(.5*cos(radians(a)),.5*sin(radians(a))) for a in(0,30,-45,-90,-135,150,180)]
    put('ps_pressure_hose_fittings.hose',(x,y,z+EYE),dir=[-1,0,0],pads=[(-sqrt(1.05**2-u*u),u,v) for u,v in ring])
    put('ps_pressure_hose.pipe',(22.8,6.8,-27.199),on='')                       # upper end: stays on the steel pipe
    x,y,z=RET
    put('steering_gear.ps_return_hose_fittings',(x,y,z+.025),pads=[(.9*cos(radians(a)),.9*sin(radians(a)),-.025) for a in range(15,375,60)])
    put('ps_return_hose_fittings.hose',RET)
    put('steering_gear.ps_return_hose',RET,pads=[(.72*cos(radians(a)),.72*sin(radians(a)),0) for a in range(15,375,60)])
    put('ps_return_hose.clamps.1',(38.758,-12.74,-57.233),on='ps_cooler_pipe.ps_return_hose')   # on the cooler pipe, does not move
    put('ps_return_hose.clamps.2',(x,y-.03,z+1.1))
    json.dump(J,open(f,'w'),indent=0)
    f=R+'/spec/lines.json';T=open(f).read().split('\n')                           # only the path of each hose is replaced
    for i,p in PATHS.items():
        k=[n for n,l in enumerate(T) if f'"id": "{i}"' in l];assert len(k)==1,i;k=[next(n for n in range(k[0],len(T)) if T[n].lstrip().startswith('"path"'))]
        T[k[0]]=re.sub(r'"path": ?\[\[.*?\]\]','"path": '+json.dumps([list(q) for q in p],separators=(',',':')),T[k[0]])
    t='\n'.join(T);L={l['id']:l for l in json.loads(t)};assert all(L[i]['path']==[list(q) for q in p] for i,p in PATHS.items())
    open(f,'w').write(t);print('patched',', '.join(PATHS))
if __name__=='__main__':main()
