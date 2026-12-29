"""Cabin parts of the starting, charging and light wiring at their final places: engine computer, X-04, switch plugs, flasher, fog light relay, fog light switch.
Run: python3 x_cabin_parts.py -> parts.blend, cavities.json, anchors_parts.json, w/parts.pkl
The shapes come from /root/pl/c/x_cabin_rear.blend, /root/pl/b/x_lamp_bay.blend and /root/pl/d/x_fog_switch.blend and are moved as rigid groups; new here: the holders of X-04 and of the fog light relay.
Move a part = change its line in PLACES. cm, final car axes."""
import sys,os,json,math,pickle,numpy as np
OUT='/root/pl/z4/r4';sys.path.insert(0,OUT)
from h import *
import h
X=np.array((1.,0,0));Y=np.array((0,1.,0));Z=np.array((0,0,1.));U=lambda v:np.array(v,float)/np.linalg.norm(v)
# ================================================================ PLACES: group -> (point in the first model, its final place, turn)
FACE=X@np.zeros(3);HUB0,HUB1=(31,133,1),(35.5,126.2,1.2)                   # middle of the steering wheel, first (live) and final; column 23 -> 22 degrees
NF=U((.1504,.988,-.0352));XF=U(X-NF*(X@NF));ZF=np.cross(XF,NF);FOGSW=XF*44.69+ZF*-4.29+NF*113.74          # outer one of the two openings in the new lower dash, on its front face
rx=lambda d:np.array(((1,0,0),(0,math.cos(math.radians(d)),-math.sin(math.radians(d))),(0,math.sin(math.radians(d)),math.cos(math.radians(d)))),float)
rz90=np.array(((0,-1,0),(1,0,0),(0,0,1.)));ry180=np.diag((-1.,1,-1));I3=np.eye(3)
n0=U((0,.978,.208));x0=X;z0=np.cross(x0,n0)
PLACES={
 'pcm':        ((59.85,57.6,-24),(59.85,54.0,-24),I3),                        # back to the firewall, threads body.pcm.1-3
 'x04':        ((32.2,64.0,-14.0),(58.6,85.5,-3.45),ry180),                   # mating plane; above the crossbar's driver's end
 'interlock':  ((61.74,61.9,-8.9),(61.74,58.35,-6.7),I3),
 'brake':      ((41.9,78.04,-19.222),(42.0,74.49,-11.622),I3),
 'column':     (HUB0,HUB1,rx(-1)),
 'flasher':    ((30.0,72.93,-8.4),(52.9,87.8,-5.72),I3),                       # its lug on the tab of its holder, behind and above the crossbar
 'hazard':     ((0,83.549,-2.007),(0,109.729,2.913),I3),
 'fog_relay':  ((51.4,79.3,-14.4),(61.9,87.9,-11.3),I3),                      # x, front face of its plate, z: behind the crossbar's driver's end
 'fog_switch': ((59.95,107.0,-7.4),tuple(FOGSW),np.c_[XF,NF,ZF]@np.c_[x0,n0,z0].T),
 'cluster':    ((31,97,4),(36.0,97.5,5.0),I3),
}
X04_BOLT=(59.4,40.)                                                           # place along the tube, degrees forward of its top
FL_BOLT=(52.9,40.);TUBE=(86.,-9.,1.9);RBOLT=(58.7,-9.)                         # same for the flasher; crossbar y, z, radius; bolt x, z of the fog relay's holder on the rear of the tube
X03=dict(out=(-.882,-.471,-.03),cav={'W/B':(33.689,90.783,-16.769),'L':(33.087,91.868,-16.109)})      # ignition switch plug wire_x03 (ref/w3): way the wires leave, our two holes in its wire face
# ================================================================
GR={'pcm':'pwr_pcm pwr_pcm_bracket pwr_pcm_fasteners pwr_pcm_plug','x04':'pwr_x04_f pwr_x04_em','interlock':'pwr_interlock_plug','brake':'lamp_brake_switch_plug','column':'lamp_column_plug lamp_column_socket wire_x03','flasher':'lamp_flasher lamp_flasher_plug','hazard':'lamp_hazard_plug','fog_relay':'lamp_fog_relay lamp_fog_relay_plug','fog_switch':'lamp_fog_switch lamp_fog_switch_plug','cluster':'cluster_plug_1 cluster_plug_2'}
OF={n:g for g,l in GR.items() for n in l.split()}
def mv(g,p):a,b,R=PLACES[g];return (np.asarray(p,float)-a)@np.array(R).T+b
def tn(g,d):return np.asarray(d,float)@np.array(PLACES[g][2]).T
r4=lambda v:[round(float(q),4) for q in v]
# ---------------------------------------------------------------- joints and cavities
CV={}
for f in('b','c','d'):
    for n,q in json.load(open(f'/root/pl/{f}/cavities.json')).items():
        if n in OF:CV[n]={'out':r4(tn(OF[n],q['out'])),**{k:{a:r4(mv(OF[n],p)) for a,p in q[k].items()} for k in('cavities','empty') if k in q}}
A={}
for f in('b','c','d'):
    for i,j in {**json.load(open(f'/root/pl/{f}/anchors.json')),**({k:v for k,v in json.load(open(OUT+'/src/anchors.json')).items() if 'pcm' in k} if f=='c' else {})}.items():
        g=OF.get(j['b']) or OF.get(j['a'])
        if g is None or 'x04_bracket' in i or 'x04.hanger' in i or 'x04_bolt' in i or 'fog_relay_bracket' in i or 'flasher_bracket' in i or 'flasher_bolt' in i or 'flasher.tongue' in i:continue
        j=dict(j);j['at'],j['dir']=[[round(float(v),3) for v in q] for q in(mv(g,j['at']),tn(g,j['dir']))]
        if j['a']=='dashboard':j['a']='dash_lower'
        A[i]=j
J=lambda i,a,b,t,p,d,s,by:A.__setitem__(i,{'a':a,'b':b,'type':t,'at':[round(float(q),3) for q in p],'dir':[round(float(q),3) for q in d],'size':s,'src':'estimate','by':by})
# ---------------------------------------------------------------- moved objects
def load(f,names):
    with bpy.data.libraries.load(f) as (s,d):d.objects=[n for n in s.objects if n in names]
    for o in d.objects:
        if o.name.split('.')[0] in OF:
            n=o.name;g=OF[n];v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);M=np.array(o.matrix_basis);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
            o.data.vertices.foreach_set('co',mv(g,v).ravel());o.matrix_basis=Matrix();o.data.update();PARTS[n]=o
PCM=set(GR['pcm'].split())                                                    # src/x_pcm.py: the computer made narrower (8.6 instead of 11), so the pressed clutch pedal passes it
for f in('c/x_cabin_rear.blend','b/x_lamp_bay.blend','d/x_fog_switch.blend'):load('/root/pl/'+f,set(OF)-PCM)
load(OUT+'/src/x_cabin_rear.blend',PCM)
# ---------------------------------------------------------------- holder of X-04: saddle on the crossbar with one bolt, tab up into the housing
m_='w_sheet';t=.12;ty,tz,tr=TUBE
def yz(p,x0,x1,b=.02):return sl(p,x0,x1,None,m_,b).transform(np.array([[0,0,1.,0],[1,0,0,0],[0,1,0,0]]))
pol=lambda r,a:(ty-r*math.sin(math.radians(a)),tz+r*math.cos(math.radians(a)))              # a = degrees forward of the top
def saddle(n,pre,xs,yl,ztop,deg):                                              # strap over the tube with one bolt, tab standing up at y yl to ztop
    o_=[pol(tr+t,a) for a in np.linspace(66,math.degrees(math.asin((ty-yl)/tr)),18) if pol(tr+t,a)[0]<yl-t/2-.02];i_=[pol(tr+.005,a) for a in np.linspace(66,math.degrees(math.asin((ty-yl-t/2)/tr)),18)]
    g=yz(rp(o_+[(yl-t/2,o_[-1][1]+.05),(yl-t/2,ztop),(yl+t/2,ztop)]+i_[::-1],3),xs-.6,xs+.6)
    bd=np.array((0,-math.sin(math.radians(deg)),math.cos(math.radians(deg))));bp=np.array((xs,ty,tz))+bd*tr
    g=cut(g,[rod(bp-bd,bp+bd,.28,16)]);done(n,g,m_);done(n+'_bolt',fbolt(bp+bd*t,bd,.8,.25,1.1,h=.45,fl=.7),'w_zinc')
    J(pre+'_bracket.bar','dash_crossbar',n,'face',bp,bd,[1.2,1.6],[n+'_bolt']);J(pre+'_bolt','dash_crossbar',n+'_bolt','thread',bp,bd,.5,'itself');J(pre+'_bolt_head',n,n+'_bolt','rest',bp+bd*t,bd,1.2,'rests')
x4=PLACES['x04'][1];saddle('pwr_x04_bracket','pwr.x04',x4[0]-.2,x4[1]+.6,x4[2]-1.92,X04_BOLT[1])
J('pwr.x04.hanger','pwr_x04_bracket','pwr_x04_f','plug',(x4[0]-.2,x4[1]+.6,x4[2]-2.16),(0,0,1),[1.2,.15],'itself')
fl=PLACES['flasher'][1];saddle('lamp_flasher_bracket','lamp.flasher',fl[0],fl[1]-.026,fl[2]+.75,FL_BOLT[1])
J('lamp.flasher.tongue','lamp_flasher_bracket','lamp_flasher','plug',fl,(0,0,1),[1.2,.12],'itself')
# ---------------------------------------------------------------- holder of the fog light relay: flat plate against the rear of the tube
fx,fy,fz=PLACES['fog_relay'][1];bx_,bz_=RBOLT
exz=lambda p:sl(p,fy,fy+t,None,m_,.02).transform(np.array([[1.,0,0,0],[0,0,1,0],[0,1,0,0]]))
g=exz(rp([(bx_-.75,bz_-.75,.3),(fx-1.1,bz_-.75,.15),(fx-1.1,fz-.6,.3),(fx+1.35,fz-.6,.3),(fx+1.35,bz_+.75,.3),(bx_-.75,bz_+.75,.3)],3))
g=cut(g,[bx(fx-.25,fx+.25,fy-.2,fy+.3,fz+.25,fz+.85,m_,0),rod((bx_,fy-1,bz_),(bx_,fy+1,bz_),.28,16)]);done('lamp_fog_relay_bracket',g,m_)
done('lamp_fog_relay_bracket_bolt',fbolt(np.array((bx_,fy+t,bz_)),Y,.8,.25,1.1,h=.45,fl=.62),'w_zinc')
p=(bx_,fy,bz_);J('lamp_fog_relay_bracket.bar','dash_crossbar','lamp_fog_relay_bracket','face',p,Y,[1.4,1.5],['lamp_fog_relay_bracket_bolt']);J('lamp_fog_relay_bracket.bolt','dash_crossbar','lamp_fog_relay_bracket_bolt','thread',p,Y,.5,'itself');J('lamp_fog_relay_bracket.head','lamp_fog_relay_bracket','lamp_fog_relay_bracket_bolt','rest',(bx_,fy+t,bz_),Y,1.2,'rests')
if __name__=='__main__':
    # connectors of the other threads that have holes for our wires; the names in RESERVED are free holes picked here
    N=json.load(open('/root/pl/ref/w4/interface.json'))['cavities']
    for k in('wire_x05_f','wire_x05_i','wire_x06_f','wire_x06_i','wire_x07_f','wire_fuse_block','wire_ground_joint','wire_ground_dash'):CV[k]=N[k]
    CV['wire_ground_joint']['cavities'].update({'B@lamp_ground_link':[20.5,89.9,-15.9],'B@lamp_switch_ground':[20.0,89.9,-15.9]})
    CV['wire_ground_dash']['cavities']['B@lamp_hazard_ground']=[49.67,88.17,-10.5]
    CV['wire_fuse_block']['cavities']['L/R@lamp_plate_feed_f']=[62.83,70.8,-31.38]          # shares the terminal of the room fuse with wire_f_radio_battery: two wires in one crimp
    CV['wire_x03']={'out':r4(U(X03['out'])),'cavities':{k:r4(np.array(q)) for k,q in X03['cav'].items()}}
    json.dump(CV,open(OUT+'/cavities.json','w'),indent=1);json.dump(A,open(OUT+'/anchors_parts.json','w'),indent=1)
    for o in PARTS.values():                                                                       # one material per name
        for s in o.material_slots:
            b_=s.material.name.split('.')[0]
            if b_ in bpy.data.materials:s.material=bpy.data.materials[b_]
            else:s.material.name=b_
    D={};T=0
    for n,o in PARTS.items():
        if n in('cluster_plug_1','cluster_plug_2','wire_x03'):continue
        me=o.data;me.calc_loop_triangles();v=np.array([q.co[:] for q in me.vertices]);tt=np.array([q.vertices[:] for q in me.loop_triangles]);T+=len(tt)
        D[n]=(v,tt,[tuple(me.materials[me.polygons[q.polygon_index].material_index].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) for q in me.loop_triangles])
        print(n,len(tt),v.min(0).round(1).tolist(),v.max(0).round(1).tolist())
    print('TRI',T,len(D));pickle.dump(D,open(OUT+'/w/parts.pkl','wb'));pickle.dump(D,open(OUT+'/w/mine.pkl','wb'))
    bpy.data.libraries.write(OUT+'/w/parts.blend',{PARTS[n] for n in D},fake_user=True)
    for k in('lamp_column_plug','wire_x03','cluster_plug_1','cluster_plug_2','lamp_flasher_plug','lamp_fog_relay_plug','pwr_x04_f','pwr_x04_em','lamp_hazard_plug','lamp_fog_switch_plug','pwr_pcm_plug'):print(k,CV[k]['out'],CV[k]['cavities'])
