"""the wiring data against the manual's diagrams, typed in again from pages 3607-3609 without looking at wires.json"""
import json,re,subprocess
W=json.load(open('/root/w/wires.json'))['wires'];A=json.load(open('/root/w/anchors.json'));CAV=json.load(open('/root/w/a/cavities.json'))
E={ # page: from, colors, to
3607:[('fuse_box','R/B','wire_fuse_block'),('wire_fuse_block','L/R','wire_x05_f'),('wire_x05_i','L/R','dash_radio_plug'),('fuse_box','W/R','cluster_switch'),('cluster_switch','B/W','wire_fuse_block'),('wire_fuse_block','L/B','wire_x05_f'),('wire_x05_i','L/B','dash_radio_plug'),('fuse_box','R/G','wire_fuse_block'),('wire_fuse_block','R','wire_x05_f'),('wire_x05_i','R','wire_relay_plug'),('dash_radio_plug','LG/B','wire_relay_plug'),('wire_relay_plug','L/O','wire_amp_plug'),('cut','L/O','wire_x05_i'),('wire_relay_plug','B','wire_ground_dash'),('dash_radio_plug','B','wire_ground_console')],
3608:[('dash_radio_plug','B G R W','wire_amp_plug'),('wire_amp_plug','Y/G G','wire_x05_i'),('wire_x05_f','Y/G G','wire_x10'),('wire_x10','Y/G G','door_speaker_connector'),('wire_amp_plug','Y/R Y/B','wire_x06_i'),('wire_x06_f','Y/R Y/B','wire_x10_r')],
3609:[('dash_radio_plug','L/Y Y G/O G/B','wire_x05_i'),('wire_x05_f','L/Y Y G/O G/B','wire_x07_f'),('wire_x07_rear','L/Y Y G/O G/B','speaker_car_harness'),('wire_x05_f','L/O','wire_x07_f'),('wire_x07_rear','L/O','speaker_car_harness'),('wire_x05_i','B','wire_ground_console'),('wire_x05_f','B','wire_x07_f'),('wire_x07_rear','B','speaker_car_harness')],
3612:[('cluster_switch','B/R','wire_fuse_block'),('wire_fuse_block','BR','door_window_switch_connector'),('door_window_switch_connector','B','wire_ground_joint'),('door_window_switch_connector','W/R G/R','wire_x10'),('door_window_switch_connector','R/G R/B','wire_x10_r')],
3613:[('wire_fuse_block','O','lock_module_plug'),('lock_module_plug','LG R/Y','wire_x10'),('lock_module_plug','L/Y R/Y','wire_x10_r'),('lock_module_plug','V R/L','wire_x10'),('lock_module_plug','V','wire_x10_r'),('lock_module_plug','B','wire_ground_joint'),('wire_x10_r','B','wire_ground_joint'),('wire_x10','LG R/Y','lock_actuator_plug'),('wire_x10','R/L B','lock_key_switch_plug'),('wire_x10','V B','lock_switch')],
3614:[('wire_i_radio_key','L/B','mirror_switch_connector'),('mirror_switch_connector','B','wire_ground_dash'),('mirror_switch_connector','G/B BR/Y BR','wire_x05_i'),('mirror_switch_connector','LG/R BR/B','wire_x06_i'),('wire_x05_f','G/B BR/Y BR','wire_x10'),('wire_x06_f','LG/R BR/B','wire_x10_r'),('wire_x05_f','BR','wire_x10_r')]}
for w in W.values():
    for q in('from','to'):w[q]={'door_grommet':'wire_x10','wire_x03':'cluster_switch'}.get(w[q],w[q])
have={(frozenset((w['from'].split()[0],w['to'].split()[0])),' '.join(w['colors'])):n for n,w in W.items()};want=[(frozenset((a,b)),c) for v in E.values() for a,c,b in v]
print(len(want),'wires in the manual,',len(have),'in the data; missing',[x for x in want if x not in have],'extra',[have[x] for x in have if x not in want])
D=json.loads(subprocess.run(['node','--input-type=module','-e',"const p=(await import('/root/w/app3/data/parts.js')).default,c=await import('/root/w/app3/data/circuits.js');console.log(JSON.stringify({p,c:c.default}))"],capture_output=True,text=True,check=True).stdout)
own={n:k for k,p in D['p'].items() if not p.get('hidden') for n in p['nodes']};bad=[n for n,w in W.items() if D['p'][own[n]].get('colors')!=w['colors']];print('colors in the app differ:',bad)
g=set()
import glob
for f in ['/root/w/ms3/spec/anchors.json']+glob.glob('/root/w/ms3/jobs/*/anchors.json'):
    for j in json.load(open(f)).values():
        if 'a' in j:g.add(frozenset((j['a'],j['b'])))
def joined(a,b):
    f=lambda n:{n,n[:-2] if n.endswith('_r') else n}
    return any(frozenset((x,y)) in g for x in f(a) for y in f(b))
out={}
for k,c in D['c'].items():
    for l in c['legs']:
        P=[s if isinstance(s,str) else s.get('node') for s in l['path']];Q=[]
        for i,n in enumerate(P):
            if n is None:continue
            Q.append(n)
            if n.startswith('wire_fuse_') and n!='wire_fuse_block':Q.append('wire_fuse_block')
        gaps=[(a,b) for a,b in zip(Q,Q[1:]) if a!=b and not joined(a,b)];col=[W[n]['colors'] for n in Q if n in W]
        if gaps:print('not joined',k,l.get('name',''),gaps)
        out[k+('/'+l['name'] if l.get('name') else '')]={'path':Q,'wires':col,'src':'manual 3607-3609, 3612-3614'}
json.dump(out,open('/root/w/out/circuits.json','w'),indent=1,ensure_ascii=False)
