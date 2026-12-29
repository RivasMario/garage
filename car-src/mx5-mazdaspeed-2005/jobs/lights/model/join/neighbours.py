"""test copy with the final neighbours: python3 neighbours.py APP OUT : not for the live app"""
import sys,os,shutil,json,pickle,subprocess;sys.path.insert(0,'/root/pl/z4/i/model');from glbedit import *;import numpy as np,bpy
A0,A=sys.argv[1:3];shutil.rmtree(A,ignore_errors=True);shutil.copytree(A0,A);I='/mnt/project-files/garage-app/incoming/'
for k,p in dict(dash='center-trim/final-place/dash',pedals='clutch-pedal/second/pedals',exterior='exterior/exterior',cluster='gauge-cluster/cluster',wheels='chassis/wheels',front_corner='chassis/front_corner',rear_corner='chassis/rear_corner',rear_underside='chassis/rear_underside').items():shutil.copy(I+p+'.glb.txt',f'{A}/model/{k}.glb.txt')
G='/root/pl/z4/pg/'
def blend(k,f,skip=(),only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as(a,b):b.objects=[o for o in a.objects if o not in skip and (not only or o in only)]
    for m in bpy.data.materials:
        if m.node_tree:
            for q in [q for q in m.node_tree.nodes if q.type=='TEX_IMAGE']:m.node_tree.nodes.remove(q)
    keep={o for o in b.objects if o.type=='MESH'};bpy.data.libraries.write(f'{G}work/x_{k}.blend',keep,fake_user=True)
    r=subprocess.run([sys.executable,G+'model/export_area.py','--',k,'-','0'],cwd=G,capture_output=True,text=True);print(r.stdout[-90:].strip(),r.stderr[-300:] if r.returncode else '');shutil.copy(f'{G}out/{k}.glb.txt',f'{A}/model/');return {o.name for o in keep}
new={}
for k,f in(('t_body','/root/pl/z4/i/nb/body.blend'),('t_floor','/root/pl/z4/i/nb/x_rear_floor.blend'),('t_trunk','/root/pl/z4/i/nb/x_rear_trunk.blend'),('t_grommet','/root/pl/z4/i/work/x_grommet.blend'),('t_gear','/root/pl/ref/fin/x_gearbox.blend'),('t_lamps','/root/pl/ref/fin/parts/headlamps.blend')):new[k]=blend(k,f)
ours={n for k in('power','lights') for n in {x.get('name') for x in rd(f'{A}/model/{k}.glb.txt')[0]['nodes']}}
allnew=set().union(*new.values());print('body',sorted(new['t_body'])[:30])
print('out of base',sorted(drop(A+'/model/bay.glb.txt',allnew)))
# the finished wiring set (its final files are already in APP), with our grommet instead of its own
drop(A+'/model/wiring.glb.txt',{'wire_firewall_grommet'})
for f in('roof','locks','door','speakers','undertray','vents','conlock','mirrors'):drop(f'{A}/model/{f}.glb.txt',allnew|{'speaker_deck','lock_pillar','lock_trunk_panel','lock_trunk_lid'})
# bay parts to their scan places
src=open('/root/pl/z4/f1/nbs.py').read();e={};exec(src[src.index("MV={"):src.index("for f,D in A.items()")],e);AA=pickle.load(open('/root/pl/z4/f1/w/n1.pkl','rb'));off={}
for f,D in AA.items():
    b=f.split('/')[-1][:-6]
    for n in D:off[n]=e['PART'].get(n,e['MV'].get(b,(0,0,0)))
move(A+'/model/bay.glb.txt',{n:o for n,o in off.items() if n not in allnew})
own=set(allnew);par=''.join(f"\n  {k}: {{ name: '{k}', file: '{k}', nodes: {json.dumps(sorted(v-ours))}, hidden: true }}," for k,v in new.items());q=open(A+'/data/parts.js').read();i=q.index('const parts = {')+15;open(A+'/data/parts.js','w').write(q[:i]+par+q[i:])
s=open(A+'/data/areas.js').read();i=s.rindex('\n};');s=s[:i]+''.join(f"\n  {k}: {{ name: '{k}', area: 'cabin', model: 'model/{k}.glb.txt' }}," for k in new)+s[i:];open(A+'/data/areas.js','w').write(s)
