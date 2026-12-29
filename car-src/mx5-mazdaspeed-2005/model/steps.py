"""Plays every step of every job of the app on the graph and the real shapes.
  ./b.sh model/steps.py -- APP [--add FOLDER ...] [--job NAME]
  STILL ON       a step takes a part off while a fastener that holds it is still in
  LEFT HANGING   after a step something is left on the car that nothing holds any more
  OFF TWICE, ON TWICE, NOT BACK   a part is taken off when it's off, fitted when it's on, or still off at the end
  BLOCKED        on its way off, along the path the app shows, a solid part goes through another one that is still on the car (depth in cm)
Hoses and wires bend out of the way, so they aren't tested for BLOCKED. Exit code 1 on any failure."""
import os,sys,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from check import *
import graph,glob
from mathutils import Quaternion
from joints import open_file
STEPS=7;DEEP=.25
def hung(c,on):
    """parts that a chain of holding joints ties to the body. Hoses hold nothing else"""
    if not hasattr(c,'holding'):
        w={k for k in list(c.of) if c.soft(k)}
        c.holding={k:{m for i in c.of[k] for m in [c.other(i,k)] if (c.holds(i) or i=='block') and not(k in w and m not in w)} for k in list(c.of)}
    up={'body'};st=['body']
    while st:
        new=(c.holding.get(st.pop(),set())&on)-up;up|=new;st+=new
    return up
def main():
    t0=time.time();add,r=graph.args(sys.argv[sys.argv.index('--')+1:]);app=r[0];only=r[r.index('--job')+1] if '--job' in r else None;out=WORK+'/steps.json'
    if subprocess.run(['node',ROOT+'/model/steps.mjs',app,out]).returncode:raise SystemExit('steps.mjs failed')
    use={o.name:o for o in load()}
    for f in [f for d in [ROOT+'/jobs/'+x for x in os.listdir(ROOT+'/jobs')]+add for f in glob.glob(d+'/x_*.blend')]:
        for k,o in open_file(f).items():
            use[k]=o
            if k not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update();c=graph.Car(add,use);P={};F={}
    def part(k):
        if k not in P:P[k]=Part(use[k]) if k in use else None
        return P[k]
    boxes={k:part(k) for k in use};say=lambda kind,s,what,txt,d=0:F.setdefault((kind,s,what),(d,txt))
    soft={k for k,o in use.items() if o.get('role') in('line','clamp','fitting') or c.soft(k)}
    for job in json.load(open(out)):
        if only and not job['name'].startswith(only):continue
        on=set(use)-set(job['absent']);swung=set();had=set(on);free=on-hung(c,on)
        for s in job['steps']:
            for ns,deg in s['poses']:swung=swung|set(ns) if deg>=45 else swung-set(ns)          # an open lid isn't in the way
            off={n for n in s['removes'] if n in use};dead=off-on-set(s['fits'])
            if dead and not off&on:say('OFF TWICE',s['id'],s.get('part'),job['name'])
            for k in sorted(off&on):
                for i in c.of[k]:
                    b=c.by(i)[0];o=c.other(i,k)
                    if o not in on or o in off:continue
                    for x in (b if isinstance(b,list) else [])+([k_ for k_ in [o] if c.fastener(o) and c.type(i) in('thread','clamp') and not c.fastener(k)]):
                        if x in on and x not in off and any(y in on and y not in off for y in c.next(x)-{k}):say('STILL ON',s['id'],k,f'{x} still holds it ({job["name"]})')
            for x in s['fits']:
                if x in use and x in on and s['fits'] and all(y in on for y in s['fits']):say('ON TWICE',s['id'],s.get('part'),job['name'])
            m=s.get('motion');mv=[n for n in dict.fromkeys(s['nodes']+s['with']) if n in use and n in on]
            if m and m['kind'] in('pull','turn') and off&on and not s['posed'] and any(n not in soft for n in mv) and ('BLOCKED',s['id']) not in done:
                done.add(('BLOCKED',s['id']));blocked(s,m,mv,on-set(mv)-swung,part,soft,say,job['name'])
            on|={n for n in s['fits'] if n in use};on-=off          # what a step fits and removes is only shown during it
            for k in sorted(on-hung(c,on)-free-set(s['nodes']+s['with'])):say('LEFT HANGING',s['id'],k,job['name'])
            free|=on-hung(c,on)
        for k in sorted(had-on):say('NOT BACK','end',k,job['name'])
    n=defaultdict(int)
    for (k,s,w),(d,t) in sorted(F.items()):n[k]+=1;print(f'{k} | {s}: {w} | {d:.2f} | {t}')
    print('--',', '.join(f'{k} {v}' for k,v in sorted(n.items())) or 'no failures',f'| {time.time()-t0:.0f} s');sys.stdout.flush();os._exit(bool(F))
done=set()
W=lambda v:V((v[0],-v[2],v[1]))*10                                     # app units to cm in car axes
def blocked(s,m,mv,rest,part,soft,say,job):
    M=[part(n) for n in mv if n not in soft];lo=np.min([p.lo for p in M],0);hi=np.max([p.hi for p in M],0);mid=(lo+hi)/2
    if m['kind']=='pull':way=[W(m['out'][0])*t for t in(.33,.66,1)]+[W(m['out'][0])*(1-0)+W(m['out'][1])*t for t in np.linspace(.15,1,STEPS)]
    else:
        if not m.get('lift') or not s.get('axis'):return
        ax=W(s.get('axis')).normalized();way=[ax*(m['lift']*10*t) for t in np.linspace(.15,1,STEPS)]
    a=np.min([lo+np.array(w) for w in way]+[lo],0);b=np.max([hi+np.array(w) for w in way]+[hi],0)
    R=[part(k) for k in sorted(rest) if k not in soft];R=[q for q in R if q is not None and (q.lo<b).all() and (q.hi>a).all()]
    def into(p,q,w):
        """how deep p, moved by w, goes into q"""
        v=p.v+np.array(w);v=v[((v>q.lo)&(v<q.hi)).all(1)]
        if not len(v):return 0
        v=v[np.linspace(0,len(v)-1,min(len(v),250)).astype(int)];d=np.array([q.dist(x) for x in v])
        for i in np.argsort(-d)[:60]:
            if d[i]<DEEP:break
            if q.inside(v[i]):return float(d[i])
        return 0
    for q in R:
        worst=0
        for p in M:
            home=max(into(p,q,(0,0,0)),into(q,p,(0,0,0)))
            for w in way:worst=max(worst,max(into(p,q,w),into(q,p,-w))-home)
        if worst>DEEP:say('BLOCKED',s['id'],s.get('part'),f'goes through {q.name} ({job})',worst)
if __name__=='__main__':main()
