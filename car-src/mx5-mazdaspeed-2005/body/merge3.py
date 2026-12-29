"""Three-way merge of the body's joints and lines onto the current model-src: base = anchors_before.json."""
import json,sys
S,OUT=sys.argv[1],sys.argv[2]
L=lambda p:json.load(open(p))
def tri(base,mine,theirs):
    r=json.loads(json.dumps(theirs));log=[]
    for k in mine:
        if k not in base: r[k]=mine[k];log.append(('new',k));continue
        if mine[k]==base[k]:continue
        if k not in r:log.append(('GONE THERE',k));continue
        if not isinstance(mine[k],dict):r[k]=mine[k];log.append(('set',k));continue
        for f in set(mine[k])|set(base[k]):
            m,b,t=mine[k].get(f),base[k].get(f),theirs[k].get(f)
            if m==b:continue
            if t!=b and t!=m:log.append(('CONFLICT',k,f,b,m,t))
            if m is None:r[k].pop(f,None)
            else:r[k][f]=m
        log.append(('chg',k))
    for k in base:
        if k not in mine and k in r:del r[k];log.append(('del',k))
    return r,log
a,l=tri(L('/root/m/body/anchors_before.json'),L('/root/m/body/spec_body_only.json'),L(S+'/spec/anchors.json'))
json.dump(a,open(OUT+'/spec/anchors.json','w'),indent=1)
from collections import Counter
print(Counter(x[0] for x in l));[print(x) for x in l if x[0] in('CONFLICT','GONE THERE','del')]
