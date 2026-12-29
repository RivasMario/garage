import glob,sys,os
exec(open('/tmp/sup.py').read().split("bpy.ops.wm")[0])
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
src=sys.argv[1:] or ['/root/w/b/x_wiring_wires.blend','/root/w/a/x_wiring_parts.blend']
W={}
for f in src:W.update({k:v for k,v in ld(f,'wire_').items()})
W={k:v for k,v in W.items() if '_d_' not in k and 'door' not in k}
new=[I+'rear-body/next/x_rear_floor.blend',I+'body/with-cabin/front_pillars.blend',I+'cabin/x_interior.blend']
seen=set();LO=min(v.min(0).tolist() for v,_ in W.values())
for f in new+sorted(glob.glob('/root/w/live/**/*.blend',recursive=True)):
    if 'live/wiring' in f or 'interior' in f and '/root' in f:continue
    try:P=ld(f,'')
    except Exception as e:print('!!',f,e);continue
    for k,(p,q) in P.items():
        if k in seen or not len(q) or k.startswith(('wire_','door_')):continue
        seen.add(k);lo,hi=p.min(0),p.max(0);b=None
        for w,(v,t) in W.items():
            if (lo>v.max(0)).any() or (hi<v.min(0)).any():continue
            b=b or BVHTree.FromPolygons(p.tolist(),q);h=BVHTree.FromPolygons(v.tolist(),t).overlap(b)
            if h:c=v[sorted({j for i,_ in h for j in t[i]})];print(os.path.basename(f),w,'x',k,len(h),c.min(0).round(1),c.max(0).round(1))
print('parts compared',len(seen))
