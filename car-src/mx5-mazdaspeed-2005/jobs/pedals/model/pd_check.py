"""Checks of the clutch pedal assembly on the exact solids: joints, overlaps at rest and while pressed.  ./b.sh model/pd_check.py"""
import sys;from pd_clutch import *
import pd_pose as PP
from mathutils.bvhtree import BVHTree
build();joints();N=list(O);PX+=DX;RZ+=DZ
def mesh(g):
    k=g.to_mesh64();v=np.array(k.vert_properties)[:,:3];return BVHTree.FromPolygons([V(p) for p in v],np.array(k.tri_verts).tolist())
bvh={n:mesh(g) for n,g in O.items()}
def load(f):
    with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects
    r={}
    for o in b.objects:
        me=o.data;me.calc_loop_triangles();q=m.Mesh64(np.array([o.location+v.co for v in me.vertices]),np.array([t.vertices for t in me.loop_triangles]).astype('uint64'));q.merge();r[o.name]=M(q);bvh[o.name]=mesh(r[o.name])
    return r
bay=load(WORK+'/baynuts.blend');sheet=load(WORK+'/sheet2.blend');wall=sheet['SHEET'];bvh['body']=bvh['SHEET']      # stand-ins: throwaway sheet, nuts and flange of the bay
carpet=load(WORK+'/pd_floor.blend')['pedal_carpet'];toe=union([bay['clutch_master_cylinder'],bay['clutch_master_cylinder_nuts']])
TOL=dict(rest=.06,plug=.12,bore=.10);bad=0
for i,j in J.items():
    if i.startswith('harness') or j['b'] not in bvh:continue
    if i in('pedal.bracket_stud.1','pedal.bracket_stud.2') and '-v' in sys.argv:print('wall joint',i,j['at'])
    p=V(j['at']);d=V(j['dir']);x,y,_=frame(d)
    pts=[p+V(q) for q in j['pads']] if 'pads' in j else [p+(x*math.cos(a)+y*math.sin(a))*j['size']/2 for a in np.arange(12)*math.pi/6]
    t=TOL.get(j['type'],.075);r=[]
    for n in(j['a'],j['b']):
        dd=[bvh[n].find_nearest(q)[3] for q in pts];r.append((sum(e<=t for e in dd),max(dd)))
    need=math.ceil(len(pts)*.6);ok=all(a>=need for a,_ in r);bad+=not ok
    if not ok or '-v' in sys.argv:print('ok  ' if ok else 'FAIL',i,j['type'],[(f'{a}/{len(pts)}',round(e,3)) for a,e in r])
print(f'JOINTS {len(J)-bad}/{len(J)} pass')
seen={'body'};more=True
while more:
    more=False
    for j in J.values():
        for a,b in((j['a'],j['b']),(j['b'],j['a'])):
            if a in seen and b not in seen:seen.add(b);more=True
print('NOT TIED TO THE SHEET:',[n for n in N if n not in seen] or 'none')
def posed(n,deg):
    k=n[6:];g=O[n]
    if deg==0:return g
    dy,dz=PP.slide(deg)
    if k in PP.SWING:
        t=math.radians(deg);c,s=math.cos(t),math.sin(t);T=np.array([[1,0,0,0],[0,c,s,PP.PIV[0]-PP.PIV[0]*c-PP.PIV[1]*s],[0,-s,c,PP.PIV[1]+PP.PIV[0]*s-PP.PIV[1]*c]]);return g.transform(T)
    if k in PP.SLIDE:return g.translate((0,dy,dz))
    if k in PP.PUSH:return g.translate((0,dy,0))
    return g
STOP=O['pedal_bracket']^M.cube((3,3,4)).translate((60.2+DX,59.75+DY,-21+DZ))
for deg in([0,6,12,18,23.5]+([28.4] if "full" in sys.argv else [])):
    G={n:posed(n,deg) for n in N};G['WALL']=wall;G['CARPET']=carpet;G['BAYNUTS']=toe;K=list(G);B={n:g.bounding_box() for n,g in G.items()};c=0;tight=[]
    for a in range(len(K)):
        for b in range(a+1,len(K)):
            A_,B_=B[K[a]],B[K[b]]
            if any(A_[q]>B_[q+3] or B_[q]>A_[q+3] for q in range(3)):continue
            if K[a] in('WALL','CARPET','BAYNUTS') and K[b] in('WALL','CARPET','BAYNUTS'):continue
            I=G[K[a]]^G[K[b]];vol=I.volume()
            if vol>2e-5:c+=1;bb=np.round(I.bounding_box(),2);ar=I.surface_area();print(f'  {deg:4} deg OVERLAP {K[a]} | {K[b]}  vol {vol:.4f} depth~{2*vol/ar:.3f} at {bb.tolist()}')
    mv=[n for n in N if n[6:] in PP.SWING+PP.SLIDE];st=[n for n in K if n not in mv and n!='pedal_return_spring' and n[6:] not in PP.PUSH]
    q=min((G[a].min_gap(G[b],1.0),a,b) for a in mv for b in st if not(a[6:] in('bushings','clutch') and b[6:] in('pivot_spacer','pivot_bolt','bracket')) and not(a[6:]=='push_rod'))
    print(f'{deg:4} deg: {c} overlaps; closest moving/still pair {q[1]} | {q[2]} {q[0]:.3f} cm; interlock plunger to clevis bolt {G["pedal_clevis"].min_gap(G["pedal_interlock_switch"],3):.3f}; pedal to its stop {G["pedal_clutch"].min_gap(STOP,30):.3f}')
