"""joints of the vents, console lid lock, mirror switch and window switch: live file (first model +9 cm) -> final place"""
import json,sys,numpy as np;sys.path.insert(0,'/root/w/src2/model');import place
F='/mnt/project-files/garage-app/incoming/center-trim/final-place/'
I=json.load(open('/root/w/src2/spec/interface.json'));place.G['mirror']=np.array(I['mirror_switch']['move_from_first'])
L='/root/w/fin/src/jobs/'
for k in('vents','conlock','mirrors','windows'):
    R=json.load(open(f'{L}{k}/anchors.json'));A=R.get('joints',R);n_=0
    for n,v in A.items():
        if not isinstance(v,dict) or 'a' not in v or v.get('on'):continue
        s=v['a']+' '+v['b']
        g={'vents':'center' if n.startswith(('vent_cl','vent_cr')) else 'end_l' if n.startswith('vent_l') else 'end_r','conlock':'lid','mirrors':'mirror' if 'mirror_switch' in s else None,'windows':'switch' if 'window_switch' in s else None}[k]
        if not g:continue
        M=np.array(place.G[g]);v['at']=[round(float(x),3) for x in (M@np.array([v['at'][0],v['at'][1]-9,v['at'][2],1]))[:3]]
        for q in('dir','axis','x','y','up'):
            if isinstance(v.get(q),list) and len(v[q])==3:v[q]=[round(float(x),4) for x in M[:3,:3]@np.array(v[q])]
        n_+=1;print(k,n,v['at'])
    json.dump(R,open(F+f'anchors_{k}.json','w'),indent=0)
