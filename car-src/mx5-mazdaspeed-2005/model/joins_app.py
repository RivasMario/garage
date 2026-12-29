"""Connected parts for the app, from spec/anchors.json and jobs/*/anchors.json.
node dump.mjs APP app.json; python3 model/joins_app.py app.json APP/data     (app.json = the app's parts, needed for names, nodes and from / to. BAY=folder with spec/ if this file is elsewhere)
Writes joins.js: { part: { ends | on | through | holds | around: [other parts] } }. Each join stands there once, js/app.js shows it on both parts.
  ends: what a hose, pipe or cable is joined to. Which way the fluid flows is not in the joints: that is from / to in data/details.js, and nothing else is.
  on: carrier of a part.   through: a hose runs inside this part.   holds: what a clamp or bolt fastens.   around: pulleys of a belt.
Prints: from / to without a joint, two lines that both start or end at each other, joints left out and why, parts without a join."""
import glob,json,re,sys,os
from collections import defaultdict
R=os.environ.get('BAY') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)));app={k:p for k,p in json.load(open(sys.argv[1])).items() if not p.get('hidden')};out=sys.argv[2];J=json.load(open(R+'/spec/anchors.json'))
for f in sorted(glob.glob(R+'/jobs/*/anchors.json')):J.update(json.load(open(f)))          # parts outside the engine bay: one folder per model file
node={}
for k,p in app.items():
    for n in p['nodes']:node.setdefault(n,k)
# carrier and carried part the other way round than a and b of the joint
FLIP={('engineBlock','engineMounts'),('heatShield','turbo'),('heatShield','jointPipe'),('gearbox','oilPan'),('airBypassValve','airPipe1'),
 ('pedalClutch','pedalBushings'),('pedalBushings','pedalPivotBolt'),('pedalBrake','pedalBrakeBracket'),('pedalAccelerator','pedalAcceleratorBracket'),('pedalInterlock','pedalHarness'),('pedalClutchPlug','pedalHarness'),('pedalBrakeSwitch','pedalHarness')}
THROUGH={('strutBar','ventBranch')}
# joints that are no connection for the owner of the car
SKIP={('pedalClutchSwitch','pedalStopper'):'touches, the switch sits on the bracket',('camSensor','valveCover'):'touches, sits on the cylinder head',('timingCoverUpper','valveCover'):'edges meet, each is bolted to the cylinder head',
 ('gearbox','oxygenSensorFront'):'only its wire connector hangs there, see Connector location',('gearbox','oxygenSensorRear'):'only its wire connector hangs there, see Connector location'}
LINE={k for k,p in app.items() if any(s[0] in('Runs from','Runs to') for s in p.get('specs') or [])};WIRE={k for k in LINE if k.endswith('Harness')}
FAST=re.compile(r'bolt|_nut_[a-c]$|_nuts?$|locknut|clamp|loom_clips|adjusting|screw');fast=lambda k:all(FAST.search(n) for n in app[k]['nodes']);belt=lambda k:app[k]['nodes'][0].endswith('_belt')
flow=lambda x,y:y in(app[x].get('from'),app[x].get('to'))
E=defaultdict(list);lost=set()
for i,j in J.items():
    if i=='block':continue
    A,B=(node.get(n) or n.endswith('_r') and node.get(n[:-2]) or None for n in(j['a'],j['b']));lost|={n for n,k in((j['a'],A),(j['b'],B)) if not k}
    if A and B and A!=B:E[A,B].append(j)
def relation(a,b,L):
    """(part, relation, other) of a pair, a carries b"""
    s=tuple(sorted((a,b)))
    if s in SKIP:return SKIP[s]
    if belt(a) or belt(b):return (a,'around',b) if belt(a) else (b,'around',a)
    if a.startswith('wireLoom')!=b.startswith('wireLoom') and all(k in LINE or k.startswith('wireLoom') for k in(a,b)):return (b,'through',a) if a.startswith('wireLoom') else (a,'through',b)   # a wire inside the tape of a harness
    if fast(b):return b,'holds',a
    if fast(a):return a,'holds',b
    if s in THROUGH:return b,'through',a
    x=next((x for x in(b,a) if x in LINE),None);y=a if x==b else b;ty={j['type'] for j in L}
    if x:
        if 'body' in s:                                                # clips and brackets hold a line; where it only passes the sheet metal its text says what is behind it
            if not ty&{'face','thread'}:return 'goes on behind the body panels, or lies against them'
        elif not ty or a in LINE and b in LINE and ty=={'clamp'} and not s[0] in WIRE|{0} and not s[1] in WIRE:return 'a clip or bracket keeps them side by side'
        elif flow(x,y) or flow(y,x) or 'nipple' in ty or any(j.get('line') for j in L) or x in WIRE:
            if y in LINE and flow(y,x) and not flow(x,y):x,y=y,x
            return x,'ends',y
    return (a,'on',b) if (a,b) in FLIP else (b,'on',a)
D=defaultdict(lambda:defaultdict(set));why=[];many={}
for (a,b),L in E.items():
    if (b,a) in E:
        if (b,a)<(a,b):continue
        L=L+E[b,a]
    r=relation(a,b,L)
    if isinstance(r,str):why.append(f'  {a} - {b}: {r}')
    else:D[r[0]][r[1]].add(r[2]);many[r[0],r[2]]=len(L)
pair={frozenset((k,o)) for k in D for r in D[k].values() for o in r};bad=[]
for k,p in app.items():
    for e in('from','to'):
        o=p.get(e)
        if not o:continue
        if frozenset((k,o)) not in pair:bad.append(f'  {k} {e} {o}: no joint')
        q=app[o]
        if o in LINE and q.get(e)==k:bad.append(f'  {k} and {o}: both {e} each other')
K=list(app);REL=['ends','on','through','holds','around']
# main carrier first; the bolts of a part that sits on another one go with that part, so it comes first
order=lambda k,r,v:sorted(v,key=lambda o:(not v&D[o].get('on',set()) if r=='holds' else -many[k,o] if r=='on' else 0,K.index(o)))
rows=[f"  {k}: {{ "+', '.join(f"{r}: ["+', '.join(f"'{o}'" for o in order(k,r,D[k][r]))+']' for r in REL if r in D[k])+' },\n' for k in K if k in D]
open(out+'/joins.js','w').write('// What is joined to what. Written by model/joins_app.py from the joints of the 3D model: do not edit, run it again.\n// ends: what a hose, pipe or cable is joined to. on: what the part is mounted on. through: what a hose runs through. holds: what a clamp or bolt fastens. around: the pulleys a belt runs on.\nexport default {\n'+''.join(rows)+'};\n')
print(len(pair),'joins');print('from / to:\n'+'\n'.join(bad) if bad else 'from / to all have a joint')
both=set(E)|{(b,a) for a,b in E}
for t in[*FLIP,*THROUGH,*SKIP]:
    if t not in both:print('rule without a joint, take it out:',t)
print('left out:\n'+'\n'.join(sorted(why)));print('no join:',', '.join(k for k in K if not any(k in s for s in pair)));print('objects of no app part:',', '.join(sorted(lost)) or 'none')
