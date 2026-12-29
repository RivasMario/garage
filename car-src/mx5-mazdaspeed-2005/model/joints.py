"""Checks every joint of spec/anchors.json on the real surfaces of both parts.
  ./b.sh model/joints.py
  ./b.sh model/joints.py -- --with FILE.blend  the objects in FILE too; they replace the ones with the same name. Only their joints and what they touch are checked (a few seconds)
  ./b.sh model/joints.py -- --add FOLDER       a job that isn't merged yet (anchors.json and x_<key>.blend): its joints, and what its parts touch
That a part hangs on something is proved by model/attach.py.
  options: --only ID-PREFIX  just these joints (2 s)    --json OUT  results as a file    --max N  lines per kind (default 80)
One line per failure:
  APART               the surfaces don't meet at the joint, or meet at too few of its places (gap in cm)
  MISALIGNED          both parts meet at another place than the joint says, or an opening, a face or a line's end is beside the joint or points another way
  WRONG SIZE          opening, hose or contact has another size than the joint says
  CUTTING IN          the two parts go deeper into each other than the type allows, or cut each other away from their joints
  NO JOINT            two parts touch and no joint is declared, or a part has no joint at all (spec/allowed_contacts.json lists harmless touches)
How each type is measured (p = joint point, dir out of part a):
  with "pads"         the contact places measured on the parts: at least 70 % of them must still have both surfaces within TOL,
                      and the contact round p must have the joint's size
  face without pads   an opening of `size` in both parts: rim contact at 12 places, both openings centred on p and as large as `size`.
                      "open": false: a pad or a bolt pattern, only the contact round it is measured
  bore without pads   contact round the rim at 12 places; "open": true: part a must have a real hole there
  nipple              rays across the hose at three depths: pipe inside, hose outside, wall between them; clamp: the same, clamp outside
  "sink": 1.5         this mount is modelled that deep inside the other part (hidden); deeper than that is CUTTING IN
  "line": "id:a"      this end of that line sits here: end within .3 (metal .05), leaving along dir within 25 degrees
Exit code 1 on any failure."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from check import *
import hashlib,pickle,multiprocessing
import anchors
from anchors import JOINTS
TOL=.13;REACH=.6
DEEP=dict(face=.5,rest=.35,clamp=.6,nipple=.6,plug=2.5,thread=4,bore=5,weld=9e9)       # how far one part may sink into the other, cm
SOFT={'rubber','braid','weave','plastic'}                                            # line materials that bend: they hold no solid part
METAL={'steel','alu','cast'}
f_=ROOT+'/spec/allowed_contacts.json';OK_=json.load(open(f_)) if os.path.exists(f_) else {'contacts':[],'hangs':{}}

def two(s):return (float(s),float(s)) if isinstance(s,(int,float)) else (float(s[0]),float(s[1]))
def axes(d):
    """directions of size[0] and size[1] seen along d: the two car axes nearest to the plane, x before y before z"""
    d=V(d).normalized();k=max(range(3),key=lambda i:abs(d[i]));r=[]
    for i in range(3):
        if i==k:continue
        e=V([float(i==m) for m in range(3)]);e-=d*e.dot(d)
        if r:e-=r[0]*e.dot(r[0])
        r.append(e.normalized())
    return r
def ring(p,d,rx,ry,n=12):
    u,v=axes(d);return [p+u*(rx*math.cos(2*math.pi*i/n))+v*(ry*math.sin(2*math.pi*i/n)) for i in range(n)]
class Group:
    """a line together with its own fittings"""
    def __init__(s,*P):s.P=P;s.name=P[0].name;s.v=np.concatenate([q.v for q in P]);s.lo=s.v.min(0);s.hi=s.v.max(0)
    def near(s,q,m):r=[x for x in(near(P,q,m) for P in s.P) if x];return min(r,key=lambda x:x[1]) if r else None
    def ray(s,o,d,m):r=[x for x in(ray(P,o,d,m) for P in s.P) if x is not None];return min(r) if r else None
    def inside(s,q,need=4):return any(P.inside(q,need) for P in s.P)
    def dist(s,q,m=1e9):return min(P.dist(q,m) for P in s.P)
def near(P,q,m):
    if isinstance(P,Group):return P.near(q,m)
    h=P.bvh.find_nearest(q,m);return None if h[0] is None else (h[0],h[3],h[1])
def ray(P,o,d,m):
    if isinstance(P,Group):return P.ray(o,d,m)
    return P.bvh.ray_cast(o,d,m)[3]
def gap_at(A,B,q,reach=REACH):
    """smallest distance between the surfaces of A and B near q"""
    best=9.99
    for X,Y in((A,B),(B,A)):
        h=near(X,q,reach)
        if not h:continue
        for _ in range(8):
            k=near(Y,h[0],3)
            if not k:break
            if k[1]<best and (k[0]-q).length<reach*1.5:best=k[1]
            if k[1]<.01:return best
            h2=near(X,k[0],3)
            if not h2 or (h2[0]-q).length>reach*1.5 or h2[1]>k[1]-1e-4:break
            h=h2
    if .02<best<9:                                         # one surface may lie wholly under the other
        for X,Y in((A,B),(B,A)):
            h=near(X,q,reach)
            if h and Y.inside(h[0]):return 0.
    return best
def radii(P,c,d,r0,r1,n=12):
    """distance from the axis at which rays coming from r0 towards (r1<r0) or away from the axis meet P, per direction"""
    u,v=axes(d);R=[]
    for i in range(n):
        e=u*math.cos(2*math.pi*(i+.5)/n)+v*math.sin(2*math.pi*(i+.5)/n);s=1 if r1>r0 else -1;t=ray(P,c+e*r0,e*s,abs(r1-r0));R.append(None if t is None else r0+s*t)
    return R
med=lambda x:float(np.median(x)) if len(x) else None
def hole(P,p,d,w,h):
    """opening of P at p, looking along d into P: (shift of its middle, width, height) or None"""
    n=24;u,v=axes(d);o=None
    for deep in(.12,.3,.6):
        if P.inside(p+d*deep):continue
        L=[];far=max(w,h)*1.6
        for i in range(n):
            a=2*math.pi*i/n+.01;e=u*math.cos(a)+v*math.sin(a);t=ray(P,p+d*deep,e,far)                  # not along the axes: a ray through a corner of the mesh can miss
            if t is not None:L.append((t*math.cos(a),t*math.sin(a)))
        if len(L)<n*.7:continue
        L=np.array(L);lo=L.min(0);hi=L.max(0);c=(lo+hi)/2;o=(float(np.linalg.norm(c)),*(hi-lo));break
    return o

def facing(P,p,d,places):
    """share of the places round p where P has a face that looks along d, up to 2.6 cm in front of or behind the joint"""
    k=n=0
    for q in places:
        for x in(.3,.6,.85,.97,1.1):
            o=p+(q-p)*x;n+=1;h=P.bvh.ray_cast(o+d*2.6,-d,5.2) if isinstance(P,Part) else (P.near(o,1) or (None,)*3)[2:]
            h=h[1] if isinstance(P,Part) else h[0];k+=h is not None and abs(h.dot(d))>.9
    return k/max(1,n)
def zone(i):
    """[(point, radius)] balls that cover the joint"""
    j=JOINTS[i];p=anchors.at(i);d=anchors.axis(i);w=max(two(j['size']))
    if j['type'] in('nipple','clamp') and not j.get('pads'):
        s=[-.3,.4,1.1,1.9,2.7] if j['type']=='nipple' else [-.6,0,.6];r=w/2*1.15+.6;return [(p+d*(t*max(1,w/2.5)),r) for t in s if j['type']!='nipple' or t<=0 or t*max(1,w/2.5)<max(3.2,w*1.5)]
    if j.get('pads'):return [(p,.5+max([w/2]+[V(q).length for q in j['pads']]))]
    return [(p,w/2*1.42+1)]
def covered(ids,P):
    P=np.asarray(P).reshape(-1,3);m=np.zeros(len(P),bool)
    for i in ids:
        for c,r in zone(i):m|=((P-np.array(c))**2).sum(1)<=r*r
    return m
def sink(A,B,X):
    """how deep one part reaches into the other round the crossing points X"""
    lo=X.min(0)-.6;hi=X.max(0)+.6;best=0;who=A
    for P,Z in((A,B),(B,A)):
        k=np.where(((P.v>=np.maximum(lo,Z.lo))&(P.v<=np.minimum(hi,Z.hi))).all(1))[0]
        if len(k)>200:k=k[np.linspace(0,len(k)-1,200).astype(int)]
        for q,n in sorted(((Z.dist(P.v[n]),n) for n in k),reverse=True):
            if q<=best:break
            if Z.inside(P.v[n]):best=q;who=P;break
    return best,who.name

def test(i,A,B,cloud,ends):
    """one joint -> [(kind, gap or size, text)]"""
    j=JOINTS[i];p=anchors.at(i);d=anchors.axis(i);w,h=two(j['size']);R=(w+h)/4;t=j['type'];F=[];pads=[p+V(q) for q in j.get('pads',[])]
    # the end of the line that belongs here
    if j.get('line'):
        l,e=j['line'].split(':');q=ends.get((l,e))
        if q is None:F.append(('APART',9.99,f'line {l} is not built'))
        else:
            off=(q[0]-p).length;lim=.05 if q[2] in METAL else .3
            if off>lim:F.append(('MISALIGNED',off,f'end {e} of {l} is {off:.2f} away from the joint'))
            a=math.degrees(d.angle(-q[1] if A.name!=j.get('_line_part') else q[1]));a=min(a,180-a) if t in('weld','rest','clamp','plug') or pads else a
            if a>25 and not pads:F.append(('MISALIGNED',off,f'{l} leaves the joint {a:.0f} degrees off its direction'))
    if t in('nipple','clamp') and not pads:
        H,I=(B,A) if t=='nipple' else (A,B)                   # H = the hose; I = pipe in it, or clamp round it
        ts=[x*min(2.2,max(.8,w)) for x in(.2,.4,.65)] if t=='nipple' else (-.25,0,.25);best=None
        for x in ts:
            c=p+d*x
            if t=='clamp':
                k=near(H,c,R*2)
            hr=[r for r in radii(H,c,d,R*1.3+.1,0) if r is not None]
            if t=='nipple':o=[r for r in radii(I,c,d,R*1.12+.02,0) if r is not None];inn=[r for r in radii(H,c,d,0.,R*1.3) if r is not None]
            else:o=[r for r in radii(I,c,d,R*.55,R*1.7+.4) if r is not None]
            q=(len(o),len(hr),med(o),med(hr),med(inn) if t=='nipple' else None)
            if t=='nipple' and x==ts[0] and len(hr)<7:F.append(('APART',H.dist(p,20),f'the mouth of {H.name} is not at the joint'));break
            if best is None or min(q[0],q[1])>min(best[0],best[1]):best=q
        if best is None:return F
        no,nh,ro,rh,ri=best;nm=I.name
        if nh<7:F.append(('APART',H.dist(p,20),f'{H.name} is not there: met in {nh} of 12 directions'))
        elif no<(7 if t=='nipple' else 6) or ro<R*.3:F.append(('APART',gap_at(A,B,p,3) if no<3 else (ri or rh)-ro if t=='nipple' else ro-rh,f'{nm} is met in {no} of 12 directions'+(' inside the hose' if t=='nipple' else ' round the hose')))
        else:
            if abs(rh-R)>.09*R+.06:F.append(('WRONG SIZE',abs(rh-R)*2,f'{H.name} is {2*rh:.2f} thick, joint says {2*R:.2f}'))
            if t=='nipple':
                if ro>rh+.03:F.append(('CUTTING IN',ro-rh,f'{nm} is {2*ro:.2f} thick and comes through the hose of {2*rh:.2f}'))
                elif ri and ri-ro>.2+.06*R:F.append(('WRONG SIZE',ri-ro,f'{nm} is {2*ro:.2f} thick in a bore of {2*ri:.2f}'))
            elif ro-rh>.2:F.append(('WRONG SIZE',ro-rh,f'{nm} stands {ro-rh:.2f} off the hose'))
            elif rh-ro>DEEP['clamp']:F.append(('CUTTING IN',rh-ro,f'{nm} is {rh-ro:.2f} deep in the hose'))
        return F
    if pads:P_=pads;need=.7
    else:P_=ring(p,d,w/2+.25,h/2+.25);need=.7
    reach=REACH if pads else max(.8,R*.35);g=[gap_at(A,B,q,reach) for q in P_];good=sum(x<=TOL for x in g)
    if good<need*len(g):
        far=sum(x>9 for x in g);x=med([min(x,A.dist(q)+B.dist(q)) for x,q in zip(g,P_) if x>TOL])
        o=np.linalg.norm(cloud-np.array(p),axis=1).min() if cloud is not None and len(cloud) else 99
        if good<.2*len(g) and x>.5 and .3<o<4 and t!='thread':F.append(('MISALIGNED',o,f'the two parts do meet, but {o:.1f} away from the joint'))   # both sides sit elsewhere together
        else:F.append(('APART',x,f'contact at {good} of {len(g)} places'+(f', {far} with nothing there' if far else '')))
    elif pads and cloud is not None and len(cloud):
        C=cloud[covered([i],cloud)]
        if len(C)>3 and max(w,h)>.6:
            u,v=axes(d);q=C-np.array(p);o=np.array([list(x) for x in pads]);n=C[(((C[:,None]-o[None])**2).sum(2).min(1))<.8**2]
            if t in('face','thread') and not j.get('line') and len(n)>3:            # middle of the contact, without what belongs to a neighbour
                for x,z in((u,w),(v,h)):
                    k=(n-np.array(p))@np.array(x);k=abs(k.min()+k.max())/2
                    if k>max(.4 if t=='thread' else .25,.04*z):F.append(('MISALIGNED',k,f'the contact has moved {k:.2f} sideways'));break
            s=max(np.ptp(q@np.array(u)),np.ptp(q@np.array(v)));k=max(w,h)
            if s<.6*k-.2:F.append(('WRONG SIZE',k-s,f'contact is {s:.1f} wide, joint says {k:.1f}'))
    if j.get('open'):
        o=hole(A,p,-d,w,h)
        if o is None:F.append(('MISALIGNED',near(A,p,50)[1],f'{A.name} has no hole here for {B.name}'))
        elif o[0]>max(.15,.12*w):F.append(('MISALIGNED',o[0],f'hole of {A.name} is {o[0]:.2f} off the joint'))
    if not pads and t=='face' and j.get('open') is not False:                                    # the openings themselves
        for P,s in((A,-1),(B,1)):
            o=hole(P,p,d*s,w,h)
            if o is None:F.append(('MISALIGNED',(near(P,p,50) or (0,50))[1],f'{P.name} has no opening at the joint'));continue
            if o[0]>max(.15,.08*min(w,h)):F.append(('MISALIGNED',o[0],f'opening of {P.name} is {o[0]:.2f} off the joint'))
            if abs(o[1]-w)>.12*w+.1 or abs(o[2]-h)>.12*h+.1:F.append(('WRONG SIZE',max(abs(o[1]-w),abs(o[2]-h)),f'opening of {P.name} is {o[1]:.1f} x {o[2]:.1f}, joint says {w:g} x {h:g}'))
    if t=='face':
        for P,s in((A,1),(B,-1)):                                 # the faces must look at each other
            x=facing(P,p,d*s,P_)
            if x<.15:F.append(('MISALIGNED',0,f'no face of {P.name} is square to the joint'))
    for q in anchors.bolts(i):
        x=[P.dist(q,5) for P in(A,B)]
        if max(x)>j.get('bolt',.8)/2+.4:F.append(('APART',max(x),f'nothing at the bolt place {f3(q)}'))
    return F

def open_file(f):
    with bpy.data.libraries.load(f) as(a,b):b.objects=list(a.objects)
    return {re.sub(r'\.\d+$','',o.name):o for o in b.objects if o and o.type=='MESH' and len(o.data.polygons) and o.name!='Cube'}
def line_table():
    """(line, 'a'|'b') -> (end, direction out of the line, material)"""
    L={}
    for s in SYSTEMS:
        f=f'{WORK}/sys_{s}.json'
        if os.path.exists(f):
            for l in json.load(open(f)):
                p=[V(q) for q in l['path']];L[l['id'],'a']=(p[0],U(p[0]-p[1]),l['material']);L[l['id'],'b']=(p[-1],U(p[-1]-p[-2]),l['material'])
    return L
CACHE=WORK+'/pairs.pkl';OLD={};USED={}
def key(P):
    if not hasattr(P,'key'):P.key=hashlib.md5(np.round(P.v,4).tobytes()+P.t.tobytes()).digest()
    return P.key
def cloud_of(A,B,g=TOL):
    """points where two parts cross, points where they come within g, and middles of loose pieces that lie wholly inside the other part.
    Remembered in work/pairs.pkl by the two shapes, so only pairs with a changed part are worked out again"""
    if (A.lo>B.hi+g).any() or (B.lo>A.hi+g).any():return (np.empty((0,3)),)*3
    k=(key(A),key(B),g)
    if k not in OLD:OLD[k]=meet(A,B,g)
    USED[k]=OLD[k];return OLD[k]
def meet(A,B,g):
    ov=A.bvh.overlap(B.bvh);X=crossings(A,B,np.array(ov)) if ov else np.empty((0,3));pr=near_pairs(A,B,g);f=lambda x:np.asarray(x,float).reshape(-1,3)
    return f(X),f(gaps(A,B,pr,g)[1] if len(pr) else []),f(swallowed(A,B)+swallowed(B,A))
def ahead(L):
    """works out many pairs at once, on all but one of the processor's cores"""
    global TODO
    TODO=[(A,B,g) for A,B,g in L if (key(A),key(B),g) not in OLD and not((A.lo>B.hi+g).any() or (B.lo>A.hi+g).any())]
    if len(TODO)<40:return
    TODO.sort(key=lambda q:-min(len(q[0].t),len(q[1].t)))
    with multiprocessing.get_context('fork').Pool(max(1,(os.cpu_count() or 2)-1)) as p:
        for k,r in p.imap_unordered(one,range(len(TODO)),4):OLD[k]=r
def one(i):A,B,g=TODO[i];return (key(A),key(B),g),meet(A,B,g)
def part_of(P,j,k):
    """the part of side k; a line without own pads counts with its fittings"""
    p=P.get(j[k])
    if p is not None and not j.get('pads') and j['type'] in('bore','face') and p.line and j[k]+'_fittings' in P:return Group(p,P[j[k]+'_fittings'])
    return p
def datum(j):return j['a']=='body' and not j.get('on') and not any(j['at'])          # the car axes themselves
RIGID={'fuel_distributor','dipstick_tube'}                                             # built as lines, but they are solid parts on their own bolts
def soft(P,ends):return P.role!='solid' and P.line not in RIGID and (P.role!='line' or ends.get((P.line,'a'),(0,0,'rubber'))[2] in SOFT)

def main():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];val=lambda k,d=None:a[a.index(k)+1] if k in a else d
    t0=time.time();only=val('--only');
    if os.path.exists(CACHE):OLD.update(pickle.load(open(CACHE,'rb')))
    use={o.name:o for o in load()}
    if '--with' in a:
        new=open_file(val('--with'))
        for k,o in new.items():
            if k in use:                                                 # keeps the place of the old one
                for q in('sys','line','role'):
                    if q in use[k]:o[q]=use[k][q]
        use.update(new);changed=set(new)
    else:changed=None
    add=[a[k+1] for k,x in enumerate(a) if x=='--add'];new=set()
    if add:                                                              # a job with all its neighbours: only what it brings is tested
        import glob
        for f in [f for d in [ROOT+'/jobs/'+x for x in os.listdir(ROOT+'/jobs')]+add for f in glob.glob(d+'/x_*.blend')]:
            for k,o in open_file(f).items():
                use[k]=o
                if any(f.startswith(d.rstrip('/')+'/') for d in add):new.add(k)
                if k not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update();anchors.add(add,use)
        import graph;mine={i for i,q in graph.load(add,use)[0].items() if any(q['file'].startswith(d.rstrip('/')) for d in add)}
    ends=line_table();F=[];n=defaultdict(lambda:[0,0]);passed=set()
    use={k:o for k,o in use.items() if not re.search(r'_off(_r)?$',k)}                  # loose copies, shown in the hand
    ids=[i for i,j in JOINTS.items() if not datum(j) and (not only or i.startswith(only)) and (not add or i in mine) and (changed is None or j['a'] in changed or j['b'] in changed)]
    if add:ids=[i for i in ids if JOINTS[i]['type'] in('bore','nipple','clamp','weld') or JOINTS[i].get('pads') or JOINTS[i].get('open')]          # a plain mount of a job: attach.py sees whether it meets and holds, there is no measured contact to compare
    if only:nm={JOINTS[i][k] for i in ids for k in'ab'};use={k:o for k,o in use.items() if k in nm or k.replace('_fittings','') in nm}
    P={k:Part(o) for k,o in use.items()}
    for k,x in P.items():x.name=k
    pairs={}
    for i in ids:pairs.setdefault((JOINTS[i]['a'],JOINTS[i]['b']),[]).append(i)
    both=defaultdict(list)                                         # every joint of two parts, whichever carries the other
    for i,j in JOINTS.items():
        if not datum(j):both[frozenset((j['a'],j['b']))].append(i)
    ahead([(P[x],P[y],TOL) for x,y in pairs if x in P and y in P])
    for (na,nb),js in pairs.items():
        miss=[k for k in(na,nb) if k not in P]
        if miss and add:print('waiting for',', '.join(miss)+':',', '.join(js));continue
        if miss:
            for i in js:F.append(('APART',i,9.99,'part does not exist: '+', '.join(miss)));n[JOINTS[i]['type']][1]+=1
            continue
        X,Y,S=cloud_of(P[na],P[nb]);C=np.concatenate([X,Y])
        for i in js:
            j=JOINTS[i];A,B=part_of(P,j,'a'),part_of(P,j,'b')
            if j.get('line'):j['_line_part']=next((k for k in(nb,na) if P[k].role=='line' and j['line'].split(':')[0] in P[k].lines),nb)
            r=test(i,A,B,C,ends)
            if j['type'] in('face','rest') and len(X):
                x=X[covered([i],X)]
                if len(x):
                    s,who=sink(A,B,x)
                    if s>j.get('sink',DEEP[j['type']]-.1)+.1:r.append(('CUTTING IN',s,f'{who} is {s:.2f} deep in the other part'))
            for k,g,txt in r:F.append((k,i,g,txt))
            n[j['type']][bool(r)]+=1
            if not r:passed.add(i)
        if len(S):
            o=S[~covered(both[frozenset((na,nb))],S)];o=o[~allowed(na,nb,o)] if len(o) else o
            if len(o):F.append(('CUTTING IN',f'{na} x {nb}',.5,f'{len(o)} loose piece(s) of one lie wholly inside the other, at {f3(o[0])}'))
        if len(X):                                              # the same two parts cut each other somewhere else
            o=X[~covered(both[frozenset((na,nb))],X)] if js[0]==next((i for i in both[frozenset((na,nb))] if i in ids),None) else X[:0];o=o[~allowed(na,nb,o)] if len(o) else o
            if len(o):
                s,who=sink(P[na],P[nb],o)
                if s>.05:F.append(('CUTTING IN',f'{na} x {nb}',s,f'{who} reaches in at {f3(o.mean(0))}, away from their joint'))
    print('time',round(time.time()-t0,1)) if '-v' in a else 0
    if not only:
        import graph;known={frozenset((j['a'],j['b'])) for J in(JOINTS,graph.load(add,set(P))[0]) for j in J.values()};L=sorted(P.values(),key=lambda p:p.name);seen={x for k in known for x in k}
        def due(A,B):return not(add and A.name not in new and B.name not in new or changed is not None and A.name not in changed and B.name not in changed or frozenset((A.name,B.name)) in known)
        ahead([(A,B,.05) for k,A in enumerate(L) for B in L[k+1:] if due(A,B)])
        for k,A in enumerate(L):
            if A.name not in seen and (not add or A.name in new) and (changed is None or A.name in changed):F.append(('NO JOINT',A.name,0,'part has no joint at all'))
            for B in L[k+1:]:
                if not due(A,B):continue
                if (A.lo>B.hi+.05).any() or (B.lo>A.hi+.05).any():continue
                X,Y,S=cloud_of(A,B,.05);C=np.concatenate([X,Y,S])
                if not len(C):continue
                C=C[~allowed(A.name,B.name,C)]
                if not len(C):continue
                s,who=sink(A,B,C) if len(X) else (0,'');F.append(('NO JOINT',f'{A.name} x {B.name}',s,f'they touch at {f3(C.mean(0))}'+(f', {who} is {s:.2f} deep' if s else '')))
    if not add and not only and changed is None:pickle.dump(USED,open(CACHE+'.new','wb'));os.replace(CACHE+'.new',CACHE)
    F=[f for f in F if not(f[0] in('NO JOINT','CUTTING IN') and f[2]<=.1 and re.match(r'wire_\w+ x wire_\w+$',f[1]))]              # wires of one bundle lie against each other
    mx=int(val('--max',80));order=['APART','MISALIGNED','WRONG SIZE','CUTTING IN','NO JOINT'];F.sort(key=lambda f:(order.index(f[0]),-f[2]))
    for k in order:
        L=[f for f in F if f[0]==k]
        for f in L[:mx]:print(f'{k} | {f[1]} | {f[2]:.2f} | {f[3]}')
        if len(L)>mx:print(f'  ... {len(L)-mx} more {k}')
    if val('--json'):json.dump(dict(fail=[dict(kind=f[0],joint=f[1],gap=round(float(f[2]),3),text=f[3]) for f in F],passed=sorted(passed),types=n),open(val('--json'),'w'),indent=0)
    print('-- joints by type (pass/fail): '+', '.join(f'{k} {v[0]}/{v[1]}' for k,v in sorted(n.items())),'| total %d/%d'%(sum(v[0] for v in n.values()),sum(v[1] for v in n.values())),'|',', '.join(f'{k} {sum(f[0]==k for f in F)}' for k in order),'| %.0f s'%(time.time()-t0))
    sys.stdout.flush();os._exit(1 if F else 0)
def allowed(a,b,X):
    m=np.zeros(len(X),bool)
    for c in OK_['contacts']:
        if {c['a'],c['b']}=={a,b}:m|=((np.asarray(X)-np.array(c['at']))**2).sum(1)<=c['r']**2
    return m
if __name__=='__main__':main()
