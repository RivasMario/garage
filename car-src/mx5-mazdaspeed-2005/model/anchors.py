"""Connection points (mates). spec/anchors.json is the ONLY place where a joint between two parts has a position.
One entry = one joint = one point shared by both parts, so the two sides can't drift apart:
  "head.intake.1": {"a":"cylinder_head","b":"intake_manifold",   a carries b
     "type":"face"|"bore"|"nipple"|"plug"|"thread"|"clamp"|"weld"|"rest",
     "on":"head.deck",          joint this one is measured from ("" = car axes). Moving a joint moves everything built on it
     "at":[x,y,z], "dir":[x,y,z],   cm in car axes from the "on" joint; dir points out of a, towards b
     "size":[5,4] or 1.6,       opening or outside diameter, cm
     "bolts":[[y,z],...] , "bolt":0.8,   optional: fastener centres from the joint, and their thread size
     "src":"manual 6294"|"photo"|"estimate"}     the manual is the source of truth; what it doesn't show is an estimate
Optional, read by the checks (model/joints.py, model/check.py):
     "pads":[[x,y,z],...]       contact places from the joint, where the two parts meet without a round or square opening. size = how wide the contact is
     "line":"bypass_hose:a"     end a (first point) or b (last) of this line of spec/lines.json sits here: base.py takes the end of the line from the joint
     "open":true                part a has a real hole here (injector seat)     "sink":1.5   how deep the parts are modelled into each other, cm, where it's over the usual
     "open":false               face without a hole through it: a mounting pad, or only the bolt pattern of a flange whose openings are joints of their own
size [w,h]: along the two car axes nearest to the plane of the joint, in the order x, y, z.   nipple: a = pipe or nipple, b = hose, at = mouth of the hose, dir = into the hose.
clamp: a = hose, b = clamp, at on the middle line of the hose, dir along it.
Types: face = two flat faces with a gasket or bolts, bore = one part sits in a hole of the other, nipple = hose over a pipe end, plug = wire connector,
thread = bolt or stud in its hole, clamp = clamp round a hose, weld = one metal part, rest = lies against it.
Use:  from anchors import at,axis,size,bolts     at('head.intake.1') -> Vector in car axes"""
import os,json,bpy   # bpy brings mathutils
from mathutils import Vector as V
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));FILE=ROOT+'/spec/anchors.json'
JOINTS=json.load(open(FILE))
def add(folders,names=()):
    """the joints of all jobs too (jobs/ and folders that aren't merged yet), with the passenger's side: model/graph.py. -> ids of the joints that came in"""
    import graph
    J,_=graph.load(folders,names);new={i for i in J if not J[i]['file'].startswith(ROOT+'/spec')}
    [JOINTS.pop(i) for i in list(JOINTS) if i not in J]
    for i in new:JOINTS[i]=dict(J[i],at=J[i]['pos'],on='',type=graph.OLD.get(J[i]['type'],J[i]['type']))
    return new
def _at(i,seen=()):
    if i in seen:raise SystemExit('ANCHOR LOOP '+' > '.join(seen+(i,)))
    j=JOINTS[i];p=V(j['at']);return p+_at(j['on'],seen+(i,)) if j.get('on') else p
def at(i,along=0):
    """position of joint i, moved `along` cm out of part a"""
    return _at(i)+axis(i)*along
def axis(i):return V(JOINTS[i]['dir']).normalized()
def size(i):return JOINTS[i]['size']
def bolts(i):
    p=at(i);return [p+V(b if len(b)==3 else (0,b[0],b[1])) for b in JOINTS[i].get('bolts',[])]
def of(part):
    """ids of all joints of a part"""
    return [i for i,j in JOINTS.items() if part in(j['a'],j['b'])]
