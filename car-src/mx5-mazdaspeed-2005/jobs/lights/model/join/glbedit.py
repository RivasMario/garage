"""edit the node list of a packed .glb.txt: drop nodes, move nodes (model units: 1 = 10 cm, x driver's side, y up, z forward)"""
import base64,json,struct
def rd(f):
    b=base64.b64decode(open(f).read());n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[20+n:]
def wr(f,j,rest):
    s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);b=b'glTF'+struct.pack('<II',2,20+len(s)+len(rest))+struct.pack('<I',len(s))+b'JSON'+s+rest;open(f,'w').write(base64.b64encode(b).decode())
def drop(f,names):
    j,r=rd(f);k={i for i,n in enumerate(j['nodes']) if n.get('name') in names};got={j['nodes'][i]['name'] for i in k}
    for s in j['scenes']:s['nodes']=[i for i in s['nodes'] if i not in k]
    for i in k:j['nodes'][i]['name']=''
    wr(f,j,r);return got
def move(f,off):
    j,r=rd(f)
    for n in j['nodes']:
        if n.get('name') in off:
            x,y,z=off[n['name']];t=n.get('translation',[0,0,0])
            if 'matrix' in n:raise SystemExit(n['name'])
            n['translation']=[t[0]+x/10,t[1]+z/10,t[2]-y/10]
    wr(f,j,r)
