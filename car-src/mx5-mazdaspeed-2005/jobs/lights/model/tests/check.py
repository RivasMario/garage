"""data checks of one set, with the object names of its .blend: every wire against the manual's diagrams (typed in again from the pages, not from the json), names, circuits, joints, language.
Run: python3 tests/check.py"""
import json,re,subprocess,os,glob
# APP = data folder of the app without our sets; PL = folder with power/ and lights/ (this delivery); NB = folder with the neighbours' anchors files
H=os.path.abspath(__file__).rsplit('/model/tests/',1)[0]+'/';T=os.path.dirname(H[:-1])+'/';PL=T;SETS=['power','lights'];ME=os.path.basename(H[:-1]);APP=os.environ.get('APP','/root/pl/z4/i/app0/data');NB=os.environ.get('NB','/root/pl/ref/')
M={ # diagram: from, colors, to
3591:[('fuse_box','LG/R','pwr_x08_e'),('fuse_box','R/B','pwr_x08_e'),('pwr_x08_f','LG/R','lamp_tns_relay_plug'),('pwr_x08_f','R/B','lamp_head_relay_plug'),('lamp_head_relay_plug','R/Y','lamp_column_plug'),('lamp_head_relay_plug','B/L','wire_fuse_block'),('lamp_tns_relay_plug','LG','lamp_column_plug'),('lamp_tns_relay_plug','Y/G','wire_fuse_block'),('wire_fuse_block','G','lamp_high_plug_r'),('wire_fuse_block','G','lamp_low_plug_r'),('wire_fuse_block','R/Y','lamp_high_plug'),('wire_fuse_block','R/Y','lamp_low_plug'),('lamp_high_plug','W','lamp_column_plug'),('lamp_high_plug_r','W','lamp_column_plug'),('lamp_low_plug','B','lamp_ground_left'),('lamp_low_plug_r','B','lamp_ground_right'),('lamp_column_plug','B','wire_ground_joint'),('cut','G','cluster_plug_1'),('cluster_plug_1','W','cut')],
3593:[('wire_fuse_block','L/R','wire_x07_f'),('wire_x07_rear','L/R','lamp_plate_relay_plug'),('wire_fuse_block','R/B','lamp_turn_plug'),('wire_fuse_block','R/B','lamp_marker_plug'),('wire_fuse_block','R/B','lamp_turn_plug_r'),('wire_fuse_block','R/B','lamp_marker_plug_r'),('wire_fuse_block','R/B','wire_x07_f'),('wire_x07_rear','R/B','lamp_tail_plug'),('wire_x07_rear','R/B','lamp_tail_plug_r'),('wire_x07_rear','R/B','lamp_plate_relay_plug'),('lamp_plate_relay_plug','R/L','lamp_plate_plug'),('lamp_plate_relay_plug','R/L','lamp_plate_plug_r'),('lamp_plate_relay_plug','G/O','lamp_trunk_switch_plug'),('lamp_trunk_switch_plug','B','lamp_ground_rear'),('lamp_tail_plug','B','lamp_ground_rear'),('lamp_tail_plug_r','B','lamp_ground_rear'),('lamp_plate_plug','B','lamp_ground_rear'),('lamp_plate_plug_r','B','lamp_ground_rear')],
3596:[('wire_x03','L','wire_fuse_block'),('wire_fuse_block','V/W','lamp_column_plug'),('lamp_column_plug','B/R G/Y','lamp_flasher_plug'),('wire_fuse_block','BR/W','lamp_flasher_plug'),('lamp_flasher_plug','O','wire_x06_f'),('wire_x06_i','O','lamp_hazard_plug'),('lamp_hazard_plug','B','wire_ground_dash'),('lamp_flasher_plug','G/B','lamp_turn_plug'),('lamp_flasher_plug','G/W','lamp_turn_plug_r'),('cut','G/B G/W','cluster_plug_2'),('cut','G/B G/W','wire_x07_f'),('wire_x07_rear','G/B','lamp_tail_plug'),('wire_x07_rear','G/W','lamp_tail_plug_r'),('lamp_flasher_plug','B','wire_ground_joint'),('lamp_turn_plug','B','lamp_ground_left'),('lamp_turn_plug_r','B','lamp_ground_right')],
3597:[('wire_fuse_block','B/Y','pwr_x08_f'),('pwr_x08_e','B/Y','lamp_reverse_switch_plug'),('lamp_reverse_switch_plug','R/Y','lamp_x17_e'),('lamp_x17_rear','R/Y','lamp_tail_plug'),('lamp_x17_rear','R/Y','lamp_tail_plug_r')],
3598:[('fuse_box','W/G','pwr_x08_e'),('pwr_x08_f','W/G','lamp_brake_switch_plug'),('lamp_brake_switch_plug','G','wire_x07_f'),('wire_x07_rear','G','lamp_tail_plug'),('wire_x07_rear','G','lamp_tail_plug_r'),('wire_x07_rear','G','lamp_high_brake_plug'),('lamp_high_brake_plug','B','lamp_ground_rear')],
3594:[('cut','LG/R','lamp_fog_relay_plug'),('cut','R/Y','lamp_fog_relay_plug'),('cut','R/Y','wire_x05_f'),('wire_x05_f','P/L','lamp_fog_relay_plug'),('wire_x05_f','R','lamp_column_plug'),('wire_x05_i','P/L R/Y R','lamp_fog_switch_plug'),('lamp_fog_relay_plug','W','wire_fuse_block'),('wire_fuse_block','G/Y','lamp_fog_plug'),('wire_fuse_block','G/Y','lamp_fog_plug_r'),('lamp_fog_plug','B','lamp_ground_left'),('lamp_fog_plug_r','B','lamp_ground_right')],
3625:[('lamp_ground_right','B','wire_ground_joint'),('lamp_ground_right','B','lamp_ground_left')],
}
W=json.load(open(H+'wires.json'))['wires'];S=json.load(open(H+'model/'+ME+'.json'));bad=0
def say(ok,*a):
    global bad;bad+=not ok;print('ok ' if ok else 'BAD',*a)
say(set(W)==set(S) and all(all(W[n][k]==S[n][k] for k in('colors','od','from','to','pages')) for n in W),'wires.json is',ME+'.json,',len(W))
# manual against data: each end by the first word of its name, wires with several ends by all object names in the text
OBJ=re.compile(r'\b(?:pwr_|lamp_|wire_|cluster_)\w+|\b(?:fuse_box|alternator|cut)\b')
def ends(t):
    s=set(OBJ.findall(t));return {'cut'} if t.startswith('cut') else s
miss=[]
used=set()
for pg,L in M.items():
    for a,c,b in L:
        hit=[n for n,w in W.items() if set(c.split())<=set(w['colors']) and ((a in ends(w['from']) and b in ends(w['to'])) or (b in ends(w['from']) and a in ends(w['to'])))]
        used|=set(hit)
        if not hit:miss.append((pg,a,c,b))
say(not miss,sum(map(len,M.values())),'connections of the manual found in the data; missing',miss);say(used==set(W),'wires without a line in the manual table',sorted(set(W)-used))
js="const o={};for(const d of ['@APP@',...%s]){o[d]={p:(await import(d+'/parts.js')).default};}const f=await import('%scircuits.js');o.c=f.default;o.col=f.colors;o.d=(await import('%sdetails.js')).default;const all={};for(const s of %s){all[s]=(await import(s+'/circuits.js')).default}o.all=all;console.log(JSON.stringify(o))"%(json.dumps([T+s for s in SETS]),H,H,json.dumps([T+s for s in SETS]))
js=js.replace('@APP@',APP)
D=json.loads(subprocess.run(['node','--input-type=module','-e',js],capture_output=True,text=True,check=True).stdout)
mine=D[T+ME]['p'];own={}
for k,p in mine.items():
    for n in p['nodes']:
        say(n not in own,'object in two parts',n) if n in own else None;own[n]=k
base=lambda n,o:n in o or re.sub('_r$','',n) in o
say(set(mine)==set(D['d']),'parts and details have the same ids,',len(mine));say(not set(mine)&set(D[APP]['p']),'no id taken by the app');say(all(mine[own[n]]['colors']==w['colors'] for n,w in W.items()),'colors in parts.js')
import bpy
objs=[]
with bpy.data.libraries.load(H+'x_'+ME+'.blend') as (a,_):objs=list(a.objects)
say(set(W)<=set(objs),'every wire is an object; missing',sorted(set(W)-set(objs)))
say(all(base(o,own) for o in objs),len(objs),'objects of the .blend files, without a part:',[o for o in objs if not base(o,own)]);say(set(own)<=set(objs),'parts without an object',sorted(set(own)-set(objs)))
AF=[f for f in sorted(glob.glob(NB+'**/*.json',recursive=True)) if 'anchors' in os.path.basename(f)]
JN=[j for f in [T+s+'/anchors.json' for s in SETS]+AF for j in json.load(open(f)).values() if isinstance(j,dict) and 'a' in j and 'b' in j]
known=set(objs)|{j[q] for j in JN for q in 'ab'}
known|={o for p in(T+s for s in SETS) for q in D[p]['p'].values() for o in q['nodes']}
stops=lambda c:[s if isinstance(s,dict) else {'node':s} for l in c['legs'] for s in l['path']]
app={n for p in D[APP]['p'].values() if not p.get('hidden') for n in p['nodes']}|{n for s in SETS for p in D[T+s]['p'].values() for n in p['nodes']}
known|=app
un=set();noname=set();col=[]
for k,c in D['c'].items():
    assert {'name','system','look','does','legs'}<=set(c),k
    un|={x for x in [s.get('node') for s in stops(c)]+c.get('with',[]) if x and x not in known}
    noname|={s['node'] for l in c['legs'] for s in stops({'legs':[{'path':l['path'][1 if l.get('branch') else 0:]}]}) if s.get('node') and not s.get('name') and not base(s['node'],app)}
    for s in stops(c):
        w=W.get(s.get('node'));col+=[(k,s) for x in s.get('colors',[]) if any(y not in D['col'] for y in x.split('/')) or w and x not in w['colors']]
    before=[]
    for l in c['legs']:
        P=[s if isinstance(s,str) else s.get('node') for s in l['path']]
        if l.get('branch') and P[0] not in before:say(False,k,l.get('name'),'starts at',P[0],'which is not in an earlier leg')
        before+=P
say(not un,'object names in circuits that exist nowhere:',sorted(un));say(not noname,'stops without a name in the app:',sorted(noname));say(not col,'colors of stops',col)
cov={s['node'] for c in D['c'].values() for s in stops(c) if s.get('node')};say(set(W)<=cov,len(D['c']),'circuits,',sum(len(c['legs']) for c in D['c'].values()),'legs; wires in no circuit:',sorted(set(W)-cov))
# colors of a bundle in the same leg set: every color of a wire is shown somewhere
sh={n:set() for n in W}
for c in D['c'].values():
    for s in stops(c):
        if s.get('node') in W:sh[s['node']]|=set(s.get('colors') or W[s['node']]['colors'])
say(all(sh[n]==set(W[n]['colors']) for n in W),'every color of every wire is in a circuit')
# neighbours in a leg must be joined: anchors of the parts, or the ends of the wires
g={frozenset((j['a'],j['b'])) for j in JN};OWN=set(W)|{n for s in SETS for n in json.load(open(T+s+'/model/'+s+'.json'))}
AW=json.load(open(NB+'wiring/wires.json'))['wires']                      # wires of the finished set: their ends stand in its wires.json
for n,w in AW.items():
    for q in('from','to'):
        for x in set(re.findall(r'\b(?:wire_|cluster_|door_|dash_|speaker_|lock_|mirror_)\w+|\bfuse_box\b',w[q])):g|={frozenset((n,x)),frozenset((n,'wire_x03' if x=='cluster_switch' else x))}
# joined inside one part of a neighbour: fuse box and its fuses, light lever and the column switch it belongs to
for p in('wire_fuse_block wire_fuses','wire_fuse_block wire_fuse_room'):g.add(frozenset(p.split()))
gaps=[]
for k,c in D['c'].items():
    for l in c['legs']:
        Q=[]
        for s in l['path']:
            n=s if isinstance(s,str) else s.get('node')
            Q.append(n)
            if n and n.startswith('wire_fuse') and n!='wire_fuse_block':Q.append('wire_fuse_block')
        gaps+=[(k,a,b) for a,b in zip(Q,Q[1:]) if a and b and a!=b and frozenset((a,b)) not in g and frozenset((re.sub('_r$','',a),re.sub('_r$','',b))) not in g]
G=sorted({x[1:] for x in gaps});ours=[p for p in G if set(p)&(set(objs)|OWN)];print('    neighbours without a joint:',G)
say(not ours,'every stop of our wires is joined to the next; gaps:',ours)
txt=[(k,d['does']) for k,d in D['d'].items()]+[(k,p['name']) for k,p in mine.items()]+[(k,c['does']) for k,c in D['c'].items()]+[(k,x) for k,p in mine.items() for r in p.get('specs',[]) for x in r]+[(k,s.get('note','')+' '+s.get('name','')) for k,c in D['c'].items() for s in stops(c)]
say(not [t for t in txt if re.search("[—–→'\"]|\\b(owner|buy|manual \\d|chat|easily|simply|seamless|ensure|left side|right side)\\b",t[1])],'language:',[t for t in txt if re.search("[—–→'\"]|\\b(owner|buy|chat|easily|simply|ensure)\\b",t[1])])
long=[(k,len(s.split())) for k,t in txt for s in re.split(r'(?<=[.])\s',t) if len(s.split())>26];print('    long sentences:',long)
print('FAULTS',bad)
