"""The car as one graph: parts are the nodes, joints are the links. Plain Python, no Blender.
Joints come from spec/anchors.json, every jobs/<key>/anchors.json, and the folders given with --add (a job that isn't merged yet).
A folder may bring a joint of the engine bay again, under the same id: its version counts. removed_joints.json beside it lists ids that are gone.
  python3 model/graph.py port PART [--add DIR ...]     every joint a part has to meet: the list to build or swap it by
  python3 model/graph.py off PART [--add DIR ...]      what holds it, what hangs on it: what has to come off first
  python3 model/graph.py move PART x,y,z               what comes along when a part moves, and what then has to fit again. Doing it: model/move.py
  python3 model/graph.py check [--add DIR ...]         faults in the data alone (1 s)
  python3 model/graph.py fill FILE                     adds `by` to the joints of a file where the other joints already show it, lists the rest
  python3 model/graph.py kinds FOLDER                  writes kinds.json for the parts of a job that have no kind yet
Rules: connections.md"""
import glob,json,os,re,struct,base64,sys,textwrap
from collections import defaultdict
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES={'face','bore','nipple','plug','thread','clamp','weld','rest'}
OLD=dict(ball='bore',clip='plug',wire='weld',through='rest',bolt='thread',screw='thread',nut='thread',connector='plug',hook='plug',pivot='bore',press='bore',slide='bore',seat='face',glue='face',film='face')   # names some jobs used before the rules
WORDS={'itself','weld','rests'}
AXES='block'                                                                          # joint of the car axes themselves, holds nothing
ROOTS=['body']                                                                       # everything hangs on the body in the end, the engine too
KINDS={'solid':'one stiff piece','set':'several loose pieces under one name','fastener':'bolts, nuts, screws, clips, pins: one or several','soft':'hose, wire, cable, their connectors and grommets: bends, holds nothing stiff','soft set':'the same in several pieces, fittings of a hose too','clamp':'fasteners that sit on something soft and hold only that'}
def kinds(add=()):
    """{part: its kind} from the kinds.json beside every anchors.json. A twin (_r) needs no entry of its own"""
    return {p:k for f in files(add) for g in[os.path.join(os.path.dirname(f),'kinds.json')] if os.path.exists(g) for k,L in json.load(open(g)).items() for p in L}
def guess(n):
    """the kind a name suggests, only for `graph.py kinds`, which writes a first list to look over. Nothing else reads names"""
    t=re.sub(r'(_(r|l|d|p|L|R|left|right|\d+|[a-c]|upper|lower|front|rear|side|body|int|ext))+$','',n);s=t.endswith('s') and not t.endswith(('ss','_gas'))
    if re.search(r'(bolt|screw|nut|clip|clamp|stud|pin|fastener|rivet)s?$',t):return 'clamp' if re.search('hose',t) and 'clamp' in t else 'fastener'
    if re.search(r'hose|harness|cable|wires?$|lead|loom|felt|^wire_(?!.*bracket)|connector|grommet|_fittings$',t):return 'soft set' if s else 'soft'
    return 'set' if s else 'solid'
def nodes(f):
    """object names of a packed model"""
    b=open(f,'rb').read();b=base64.b64decode(b) if f.endswith('.txt') else b
    return {n['name'] for n in json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]])['nodes'] if 'mesh' in n and 'name' in n}
def files(add=()):
    F=[ROOT+'/spec/anchors.json',*sorted(glob.glob(ROOT+'/jobs/*/anchors.json'))]
    for d in add:
        L=[d] if d.endswith('.json') else [f for p in('anchors.json','model/anchors.json') for f in glob.glob(os.path.join(d,p))][:1]
        if not L:raise SystemExit(f'{d}: no anchors.json')
        F+=L
    return F
def load(add=(),names=()):
    """{id: joint} of the whole car. Each joint gets its file; `at` becomes the place in the car. names: objects that exist, needed for the passenger's side"""
    J={};bad=[]
    for f in files(add):
        for i,j in json.load(open(f)).items():
            if i in J and not J[i]['file'].startswith(ROOT+'/spec'):
                if (J[i]['a'],J[i]['b'])!=(j['a'],j['b']) or max(abs(x-y) for x,y in zip(J[i]['at'],j['at']))>.05:bad.append(f'joint id used twice: {i} in {f} and {J[i]["file"]}')          # the same joint in the files of both parts is fine
                continue
            j=dict(j,file=f,id=i)                                                     # an id of the engine bay again = its new version (section 4 of the rules)
            if isinstance(j['size'],list) and len(j['size'])==1:j['size']=j['size'][0]
            if any(isinstance(b,str) for b in j.get('bolts',[])):j.setdefault('by',j.pop('bolts'))   # names of fasteners belong in `by`
            J[i]=j
        x=os.path.join(os.path.dirname(f),'removed_joints.json')
        if os.path.exists(x):[J.pop(i,None) for i in json.load(open(x))]
    def place(i,seen=()):
        j=J[i]
        if i in seen:raise SystemExit('joints measured from each other in a circle: '+' > '.join([*seen,i]))
        if not j.get('on'):return j['at']
        if j['on'] not in J:bad.append(f'{i}: `on` names no joint: {j["on"]}');return j['at']
        return [a+b for a,b in zip(j['at'],place(j['on'],(*seen,i)))]
    for i,p in {i:place(i) for i in J}.items():J[i]['pos']=p
    have={frozenset((j['a'],j['b'])) for j in J.values()};names=set(names);known=names|{j[k] for j in J.values() for k in'ab'}
    for i,j in list(J.items()):                                                       # passenger's side: the same joint mirrored
        if j['file'].startswith(ROOT+'/spec'):continue
        n=[j[k]+'_r' if j[k]+'_r' in names else j[k] for k in'ab']
        if n!=[j['a'],j['b']]:n=[q[:-5]+'_right' if q.endswith('_left') and q[:-5]+'_right' in known else q for q in n]         # the body names its pairs _left and _right
        if n==[j['a'],j['b']] or frozenset(n) in have:continue                        # no twin, or its joint is written out
        m=lambda v:[-v[0],*v[1:]] if len(v)==3 else v
        k=dict(j,a=n[0],b=n[1],id=i+':r',pos=m(j['pos']),dir=m(j['dir']),mirror=True)
        for q in('pads','bolts'):
            if q in j:k[q]=[m(v) for v in j[q]]
        if isinstance(j.get('by'),list):k['by']=[x+'_r' if x+'_r' in names else x for x in j['by']]
        J[i+':r']=k
    return J,bad
class Car:
    def __init__(s,add=(),names=()):
        s._by={};s.kinds=kinds(add);s.J,s.bad=load(add,names);s.of=defaultdict(list)
        for i,j in s.J.items():s.of[j['a']].append(i);s.of[j['b']].append(i)
        s.parts=set(s.of)
    def kind(s,p):return s.kinds.get(p) or p.endswith('_r') and s.kinds.get(p[:-2]) or 'solid'
    def fastener(s,p):return s.kind(p) in('fastener','clamp')
    def is_set(s,p):return s.kind(p) in('set','soft set','fastener','clamp')
    def soft(s,p):return s.kind(p) in('soft','soft set','clamp')
    def type(s,i):t=s.J[i]['type'];return OLD.get(t,t)
    def other(s,i,p):j=s.J[i];return j['b'] if j['a']==p else j['a']
    def next(s,p):return {s.other(i,p) for i in s.of[p]}
    def by(s,i):
        if i not in s._by:s._by[i]=s.find_by(i)
        return s._by[i]
    def find_by(s,i):
        """(what holds joint i, sure): a list of fasteners, a word of WORDS, or None if nobody has said. sure: written down, not worked out"""
        j=s.J[i];b=j.get('by');t=s.type(i)
        if b:return ([b] if isinstance(b,str) and b not in WORDS else b),True
        if t=='weld':return 'weld',False
        if t in('thread','clamp','nipple','plug','bore') or j['type'] in('glue','film'):return 'itself',False
        if s.fastener(j['a']) or s.fastener(j['b']):return 'itself',False                 # head of a bolt on its part
        f=sorted(x for x in s.next(j['a'])&s.next(j['b']) if s.fastener(x) and s.type_of(x,'thread'))
        return (f,False) if f else (None,False)
    def type_of(s,p,t):return any(s.type(i)==t for i in s.of[p])
    def holds(s,i):return s.by(i)[0]!='rests'
def port(c,p):
    if p not in c.parts:raise SystemExit(f'no joint names a part {p}. Close: '+', '.join(sorted(x for x in c.parts if p.split("_")[0] in x)[:12]))
    print(f'{p}: {len(c.of[p])} joints. at and dir in cm, car axes; dir points from a to b')
    for i in sorted(c.of[p],key=lambda i:c.other(i,p)):
        j=c.J[i];b,sure=c.by(i);b=', '.join(b) if isinstance(b,list) else b or 'NOT SAID';sure=sure or b=='NOT SAID';where='' if '/spec/' in j['file'] else '  ['+os.path.basename(os.path.dirname(j['file'].replace('/model/anchors','/anchors')))+']'
        print(f"  {'carries' if j['a']==p else 'sits on'} {c.other(i,p):34} {c.type(i):6} at {[round(x,2) for x in j['pos']]} dir {j['dir']} size {j['size']} | held by {b}{'' if sure else ' (worked out)'} | {str(j.get('src','?'))[:40]} | {i}{where}")
def off(c,p):
    """what a part hangs on and what hangs on it -> (fasteners first, joints to open to parts that stay, parts that go with it)"""
    first,open_,ride=set(),set(),set()
    for i in c.of[p]:
        j=c.J[i];o=c.other(i,p);b=c.by(i)[0]
        if b=='rests' :continue
        if isinstance(b,list):first|={x for x in b if x!=p}
        if c.fastener(o):
            if any(x!=p for x in c.next(o)):first.add(o)
        elif j['b']==p:open_.add(o)
        elif {x for x in c.next(o) if x!=p and not c.fastener(x) and any(c.holds(k) for k in c.of[o] if c.other(k,o)==x)}:open_.add(o)
        else:ride.add(o)
    return first,open_,ride
def carried(c,start,stay=()):
    """parts that come along when the parts in start move: those that nothing else holds to the body. -> {part: the part it hangs on}"""
    def reach(first,no,ok,held=c.holds):
        S={p:None for p in first};todo=list(S)
        for p in todo:
            for i in c.of[p]:
                q=c.other(i,p)
                if i!=AXES and q not in S and q not in no and held(i) and ok(q):S[q]=p;todo.append(q)
        return S
    hard=lambda q:not c.soft(q)
    home=reach([r for r in (*ROOTS,*stay) if r in c.parts],set(start),hard);S=reach(start,home,hard);seen=set()
    for q in [q for p in list(S) for i in c.of[p] for q in[c.other(i,p)] if q not in S and c.soft(q)]:
        if q in seen:continue
        W=reach([q],set(),lambda x:c.soft(x),lambda i:True);seen|=set(W);ends={c.other(i,w) for w in W for i in c.of[w] if c.holds(i)}-set(W)      # wires and hoses joined or taped to each other
        if ends<=set(S):S.update({w:w0 or next(x for i in c.of[w] for x in[c.other(i,w)] if x in S) for w,w0 in W.items()})      # every end moves: they go too
    return S
def move(c,start,d,stay=()):
    """moving parts by d (cm, car axes): -> (parts that go along, {id: new `at`} of the joints that move, joints between a part that moves and one that stays)
    The passenger's side goes along mirrored when its joints are the mirrored ones of the driver's side."""
    S=carried(c,start,stay);D={p:list(d) for p in S};m=[-d[0],d[1],d[2]]
    for i,j in c.J.items():
        if j.get('mirror'):
            o=c.J[i[:-2]]
            for k in'ab':
                if o[k] in S and j[k]!=o[k] and j[k] not in S:D.setdefault(j[k],m)
    go={i:D[j['a']] for i,j in c.J.items() if j['a'] in D and not j.get('mirror')};at={}      # a joint is a place on the part that carries, so it goes with a
    for i,j in c.J.items():
        if j.get('mirror'):continue
        t=go.get(i,[0,0,0]);b=go.get(j.get('on'),[0,0,0]);x=[p-q for p,q in zip(t,b)]                                         # measured from another joint: only what that one doesn't do already
        if any(abs(v)>1e-9 for v in x):at[i]=[round(p+q,4) for p,q in zip(j['at'],x)]
    edge=[i for i,j in c.J.items() if i!=AXES and D.get(j['a'])!=D.get(j['b'])]
    return D,S,at,edge
def told(c,start,d,stay=()):
    """move() in words"""
    if set(start)&set(ROOTS):raise SystemExit('everything hangs on the body: move the part instead')
    if [p for p in start if p not in c.parts]:raise SystemExit('no joint names '+', '.join(p for p in start if p not in c.parts))
    D,S,at,edge=move(c,start,d,stay)
    print(f'{len(D)} parts and {len(at)} joints move by {d}:');by=defaultdict(list);[by[on].append(p) for p,on in S.items() if on];todo=[(p,0) for p in start]
    while todo:
        p,n=todo.pop(0);print('  '*(n+1)+p);todo=[(q,n+1) for q in sorted(by[p])]+todo
    if len(D)>len(S):print('  mirrored on the other side:',', '.join(sorted(set(D)-set(S))))
    L=defaultdict(list)
    for i in edge:j=c.J[i];k,o=(j['a'],j['b']) if j['a'] in D else (j['b'],j['a']);L[o,k].append(i)
    print('stays, and has to fit again:' if L else 'nothing else touches them')
    for (o,k),x in sorted(L.items()):print(f"  {o} at {k}{'' if any(c.holds(i) for i in x) else ' (only touches)'} | {', '.join(x[:4])}{' ...' if len(x)>4 else ''}")
    return D,at
def faults(c):
    F=[(f'DATA | {b}') for b in c.bad]
    for i,j in c.J.items():
        if j.get('mirror'):continue
        if c.type(i) not in TYPES:F.append(f'DATA | {i}: unknown type {j["type"]}')
        b=j.get('by')
        if isinstance(b,str) and b not in WORDS and b not in c.parts:F.append(f'DATA | {i}: `by` is {b!r}, neither a part nor one of {sorted(WORDS)}')
        for x in b if isinstance(b,list) else []:
            if x not in c.parts:F.append(f'DATA | {i}: fastener {x} has no joint of its own')
            elif c.kind(x)=='fastener' and not(c.type_of(x,'thread') or c.type_of(x,'clamp') or c.type_of(x,'plug')):F.append(f'DATA | {i}: fastener {x} has no joint of type thread, clamp or plug, so it is screwed into nothing')
        if b and not re.match('manual|photo|estimate',str(j.get('src',''))):F.append(f'DATA | {i}: src must start with manual, photo or estimate: {j.get("src")!r}')
    miss=sorted(p for p in c.parts if p not in c.kinds and not(p.endswith('_r') and p[:-2] in c.kinds))
    if miss:F.append(f'DATA | {len(miss)} parts without a kind, they count as solid until `graph.py kinds FOLDER` writes them down: {", ".join(miss)}')
    F+=[f'DATA | {p}: unknown kind {k!r}, it is one of {", ".join(KINDS)}' for p,k in c.kinds.items() if k not in KINDS]
    return F
def write_kinds(d):
    """kinds.json of a job: adds the parts that have no kind yet, guessed from their names. Look the list over afterwards"""
    f=os.path.join(os.path.dirname(files([d])[-1]),'kinds.json');have=json.load(open(f)) if os.path.exists(f) else {}
    known=kinds([d]);new=[p for p in {j[k] for j in json.load(open(files([d])[-1])).values() for k in'ab'}|{n for g in glbs([d]) for n in nodes(g)} if p not in known]
    for p in sorted(new):
        if not(p.endswith('_r') and (p[:-2] in known or p[:-2] in new)):k=guess(p);have.setdefault(k,[]).append(p);print(f'  {k:9} {p}')
    open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: [\n'+'\n'.join('  '+l for l in textwrap.wrap(', '.join(json.dumps(p) for p in sorted(have[k])),150))+'\n ]' for k in KINDS if have.get(k))+'\n}\n')
    print('written to',f+'. Correct what the names got wrong. Kinds:');[print(f'  {k:9} {t}') for k,t in KINDS.items()]
def circuits(c,add):
    """circuits.json of a job: {name: {"path": [parts in order]}}. Each part has to be joined to the next one, or the picture of the circuit lies"""
    F=[]
    for d in add:
        if os.path.exists(d+'/circuits.json'):
            for n,x in json.load(open(d+'/circuits.json')).items():
                F+=[f'DATA | circuit {n}: {a} is not joined to {b}' for a,b in zip(x['path'],x['path'][1:]) if b not in c.next(a)]
    return F
def fill(f):
    d=json.load(open(f));c=Car([] if os.path.abspath(f) in map(os.path.abspath,files()) else [f]);left=[];n=0
    for i,j in d.items():
        if 'by' in j:continue
        b,_=c.by(i)
        if b is None:left.append(i)
        else:j['by']=b;n+=1
    open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(i)}: {json.dumps(j,ensure_ascii=False)}' for i,j in d.items())+'\n}\n')
    print(n,'joints filled in,',len(left),'still to say what holds them:');[print('  ',i,'|',d[i]['a'],'-',d[i]['b']) for i in left]
def args(a):
    add=[];r=[];it=iter(a)
    for x in it:
        if x=='--add':add.append(next(it))
        else:r.append(x)
    return add,r
def glbs(add):return [f for d in add if os.path.isdir(d) for f in glob.glob(d+'/*.glb.txt')+glob.glob(d+'/model/*.glb.txt')]
if __name__=='__main__':
    add,r=args(sys.argv[1:])
    if not r or r[0] not in('port','off','move','check','fill','kinds'):raise SystemExit(__doc__)
    if r[0]=='kinds':write_kinds(r[1]);sys.exit()
    if r[0]=='fill':fill(r[1]);sys.exit()
    c=Car(add,{n for f in glbs(add) for n in nodes(f)})
    if r[0]=='port':port(c,r[1])
    elif r[0]=='move':told(c,r[1].split(','),[float(x) for x in r[2].split(',')])
    elif r[0]=='off':
        a,b,d=off(c,r[1]);print('comes off first:',', '.join(sorted(a)) or 'nothing');print('has to be let go of:',', '.join(sorted(b)) or 'nothing');print('goes with it:',', '.join(sorted(d)) or 'nothing')
    else:
        F=faults(c)+circuits(c,add+sorted(glob.glob(ROOT+'/jobs/*')));print('\n'.join(F));u=[i for i in c.J if c.by(i)[0] is None];print(f'-- {len(c.parts)} parts, {len(c.J)} joints, {len(F)} faults, {len(u)} joints where nobody says what holds them');sys.exit(bool(F))
