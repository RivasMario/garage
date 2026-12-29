"""Door wires of the central locking: driver's and passenger's door, taped loom and clips.
Run: /root/v/bin/python /root/w/d/x_wiring_door.py   -> x_wiring_door.blend, anchors_door.json, solve_door.pkl
bw.py is a copy of b/build_wires.py (wire, hose, Loom); speaker.npy the two strands of wire_d_speaker (b/solve.pkl), which lie beside these in the grommet.
Everything is laid out on the driver's side; the _r objects are those coordinates with scale x -1, like wire_d_speaker_r. cm, car axes."""
import sys,json,math,pickle
sys.dont_write_bytecode=True;sys.path[:0]=['/root/w/d','/root/w/ms/model']
import bpy,numpy as np
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
import bw
from bw import *
OUT='/root/w/d/';DS=.25;A_=lambda *p:np.array(p,float);ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
SPK=np.load(OUT+'speaker.npy')
# ================================================================ tails of the plugs that exist: end point, way INTO the tail, its tape radius
TAIL={'lock':(A_(70.97,176.40,-31.59),nrm(A_(.02,.94,.34)),.30),'key':(A_(69.64,175.10,-3.545),nrm(A_(0,.99,.11)),.24),'switch':(A_(67.76,106.10,-15.12),nrm(A_(-.27,.62,-.74)),.20)}
CARRY={'lock':'lock_actuator_plug','key':'lock_key_switch_plug','switch':'lock_switch'}
SRC={'lock':'manual 3613, place estimate','key':'manual 3613, place estimate','switch':'manual 3613, place estimate'}
# ================================================================ route: middle of the bundle
START=[(77.4,82.1,-20.6),(77.4,86,-20.6),(77.4,91.2,-20.62)]
TRUNK=START+[(77.0,93.6,-20.0),(75.6,97.2,-17.6),(73.2,100.8,-14.6),(71.0,104.2,-12.7),(70.3,107.6,-12.35),(70.27,112.5,-12.7)]
MID=[(70.25,117.5,-14.2),(70.25,121.8,-17.4),(70.25,126.5,-19.0),(70.25,133,-19.2),(70.25,141,-19.2)]
WAY={'lock':TRUNK+MID+[(70.25,146.6,-19.4),(70.25,150.4,-22.4),(70.2,152.2,-27.0),(70.2,154.8,-31.0),(70.2,159,-32.2),(70.25,167,-32.25),(70.7,172.6,-32.6)],
 'key':TRUNK+MID+[(70.2,147,-18.2),(70.15,152,-14.4),(70.1,156.5,-12.2),(69.85,162,-12.3),(69.66,167.2,-11.9),(69.62,169.2,-9.2),(69.95,170.2,-6.2),(70.05,171.6,-4.2),(70.0,173.2,-3.35)],
 'switch':TRUNK[:-1]+[(70.4,110.4,-12.55),(70.75,112.0,-13.3),(71.1,113.1,-14.7),(71.2,113.6,-16.2)]+[(69.7+1.5*math.cos(t),113.7,-17.5-1.5*math.sin(t)) for t in np.linspace(0,math.pi,9)]+[(68.16,112.5,-15.7),(68.16,111.2,-13.8),(68.16,109.6,-12.7),(68.16,108.3,-12.25),(68.16,107.1,-12.15),(68.15,106.1,-12.5),(68.08,105.4,-13.25),(67.95,105.4,-14.2)]}
# places in the grommet tube, beside the speaker wires (at x +-.13): offsets x,z from its middle
TUBE={('lock',0):(.125,.208),('lock',1):(-.125,.208),('key',0):(-.35,.02),('key',1):(.35,.02),('switch',0):(-.30,-.19),('switch',1):(.30,-.19)}
# places in the taped trunk
R={'lock':.11,'key':.09,'switch':.09}
def resample(p,ds=DS):
    L=seglen(p);n=max(8,int(round(L[-1]/ds)));s=np.linspace(0,L[-1],n+1);return np.stack([np.interp(s,L,p[:,k]) for k in range(3)],1)
def smooth(p,sig,k0=1.0,k1=.6):
    """corners rounded by diffusion; less near the two fixed ends. sig may be a list, one per point"""
    n=len(p);s=np.arange(n)*DS;L=s[-1];sig=np.broadcast_to(np.asarray(sig,float),(n,));m=sig.max();w=np.clip((s-k0)/2,0,1)*np.clip((L-s-k1)/1.6,0,1)*.45*(sig/m)**2;p=p.copy()
    for _ in range(int(m**2/(2*.45*DS**2))):p[1:-1]+=w[1:-1,None]*((p[2:]+p[:-2])/2-p[1:-1])
    return p
def centre(g):
    e,d,_=TAIL[g];q=[A_(*p) for p in WAY[g]]+[e-d*{'lock':1.3,'key':.5,'switch':.3}[g],e];p=resample(np.array(q))
    n=len(p);sg=np.full(n,2.3);sg[:int(12.5/DS)]=1.2                                    # in the grommet the bundle stays straight until it leaves the rubber
    if g=='switch':sg[np.linalg.norm(p-A_(70.4,110.4,-12.55),axis=1).argmin()-6:]=.55     # tight turns through the slot and at the tail
    sg=np.convolve(np.pad(sg,8,'edge'),np.ones(17)/17,'valid')
    return resample(smooth(p,sg))
def pack(r,p0,gap,it=600):
    p=np.array(p0,float);r=np.array(r);n=len(r)
    for i in range(it):
        p-=p*(.05*(1-i/it))
        for _ in range(4):
            d=p[:,None]-p[None];L=np.linalg.norm(d,axis=-1)+np.eye(n);o=np.maximum(0,r[:,None]+r[None]+gap-L)*(1-np.eye(n));p+=(d/L[...,None]*o[...,None]).sum(1)*.45
    return p-((p.max(0)+p.min(0))/2)
def frame_xz(p):
    """frame that keeps 'inboard-outboard' (x) as its first axis as far as it can, turned smoothly along the line"""
    X=np.zeros_like(p);t=nrm(np.gradient(p,axis=0));x=A_(1,0,0)
    for i in range(len(p)):x=nrm(x-t[i]*x.dot(t[i]));X[i]=x
    return X,np.cross(X,t),t                                                              # at the start: x, z
NBF='/root/w/b/nb.pkl'
def neighbours():
    nb={k:v for k,v in pickle.load(open(NBF,'rb')).items() if k.startswith(('door_','lock_')) and not k.endswith('_r') and not k.startswith(('lock_trunk','lock_module','door_window_switch'))}
    with bpy.data.libraries.load('/root/w/ms2/jobs/mirrors/x_mirrors.blend') as(s,d):d.objects=[n for n in s.objects if n.startswith('mirror_') and not n.endswith('_r') and '_off' not in n and 'switch' not in n]
    for o in d.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in d.objects:
        if o.type!='MESH':continue
        me=o.data;me.calc_loop_triangles();M=np.array(o.matrix_world);v=np.array([q.co for q in me.vertices])@M[:3,:3].T+M[:3,3];nb[o.name]=(v,np.array([t.vertices[:] for t in me.loop_triangles]))
        bpy.data.objects.remove(o)
    return nb
def bvh(nb,keys):
    vs=[];ts=[];b=0
    for k in keys:v,t=nb[k];vs.append(v);ts.append(t+b);b+=len(v)
    return BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(ts).tolist())
NOPUSH=('door_grommet','door_pillar','door_screen','lock_switch','lock_key_switch_plug','lock_actuator_plug')
def solve(groups):
    keys=[(g,k) for g in groups for k in(0,1)];C={g:centre(g) for g in groups};F={g:frame_xz(C[g]) for g in groups}
    slot=pack([R[g]+.0 for g,_ in keys],[A_(*TUBE[k])*(1 if len(groups)>2 or k[0]=='lock' else .8) for k in keys],.012);slot=dict(zip(keys,slot));P={}
    fork={'lock':A_(70.25,147,-19.4),'key':A_(70.25,146,-18.6),'switch':A_(70.35,110,-12.5)}
    for g in groups:
        c=C[g];X,Z,T=F[g];s=seglen(c);y=c[:,1];sf=s[np.linalg.norm(c-fork[g],axis=1).argmin()]
        a=ss((s-10.2)/4.5)                                                                # out of the grommet: into the packed bundle
        b=ss((s-sf+1)/5)                                                                  # leaves the trunk: only its own pair, middle on the line
        for k in(0,1):
            t=A_(*TUBE[(g,k)]);u=slot[(g,k)]
            w=(1 if k==0 else -1)*nrm(slot[(g,0)]-slot[(g,1)])*(R[g]+.006)                 # the pair keeps the sides it has in the trunk
            o=t[None]*(1-a)[:,None]+u[None]*(a*(1-b))[:,None]+w[None]*(a*b)[:,None]
            P[(g,k)]=c+X*o[:,:1]+Z*o[:,1:]
    if 'switch' in groups:                                                                # its tail is thinner than the pair side by side
        for k in(0,1):q=P[('switch',k)];w=ss((8-np.arange(len(q))[::-1])/6)[:,None];q+=(C['switch']-q)*.12*w
    # push apart: strand against strand, speaker wires, door parts
    BV=bvh(NB,[k for k in NB if not k.startswith(NOPUSH)]);IT=400;spk=np.concatenate([resample(q) for q in SPK]);spk=spk[spk[:,1]<101];D={k:np.zeros_like(v) for k,v in P.items()};loomR={g:.32 for g in groups}
    for it in range(IT):
        Q={k:P[k]+D[k] for k in keys};allp=np.concatenate([Q[k] for k in keys]+[spk]);own=np.concatenate([np.full(len(Q[k]),i) for i,k in enumerate(keys)]+[np.full(len(spk),-1)]);rad=np.concatenate([np.full(len(Q[k]),R[k[0]]) for k in keys]+[np.full(len(spk),.1)])
        T=np.concatenate([nrm(np.gradient(Q[k],axis=0)) for k in keys]+[nrm(np.gradient(spk,axis=0))]);pr=cKDTree(allp).query_pairs(.5,output_type='ndarray');a,b=np.r_[pr[:,0],pr[:,1]],np.r_[pr[:,1],pr[:,0]];m=(own[a]!=own[b])&(own[a]>=0);a,b=a[m],b[m]
        d=allp[a]-allp[b];d-=T[a]*np.clip((d*T[a]).sum(1),-.16,.16)[:,None];l=np.linalg.norm(d,axis=1);o=rad[a]+rad[b]+.015-l;m=o>0;PU=np.zeros_like(allp);np.add.at(PU,a[m],d[m]/np.maximum(l[m],1e-4)[:,None]*o[m][:,None]*.45);worst=(o.max() if len(o) else 0)-.012
        for i,k in enumerate(keys):
            q=Q[k];push=PU[own==i];n=len(q);s=np.arange(n)*DS;w=np.clip((s-.5)/1.5,0,1)*np.clip((s[-1]-s-.4)/1.2,0,1)
            if it%3==0:
                for j in range(n):
                    h=BV.find_nearest(V(q[j]),R[k[0]]+.16)
                    if h[0] is not None:
                        d=q[j]-np.array(h[0]);l=np.linalg.norm(d);o=R[k[0]]+.13-l
                        if o>0 and l>1e-4:push[j]+=d/l*o*.5
            d_=D[k];d_+=push*w[:,None]
            if it<IT-6:d_[1:-1]+=.35*((d_[2:]+d_[:-2])/2-d_[1:-1])*np.minimum(1,w)[1:-1,None]
    print('push done',groups,'worst overlap',round(worst,3),flush=True)
    Q={}
    for k in keys:
        q=P[k]+D[k];n=len(q);w=np.clip((np.arange(n)-3)/4,0,1)*np.clip((n-4-np.arange(n))/4,0,1)
        for _ in range(8):
            for f in(.5,-.51):q[1:-1]+=f*w[1:-1,None]*((q[2:]+q[:-2])/2-q[1:-1])
        Q[k]=q
    return C,Q
def tuckin(q,g):
    """the strands run on a little inside the tape of the tail"""
    e,d,_=TAIL[g];return np.concatenate([q,(q[-1]+d*.12)[None]])
# ================================================================ loom: tape round the trunk and its branches; at a tail it laps over the old tape
class Tape(Loom):
    """like Loom, for strands that are known to run along the guide; so a U-turn can't mix up its two legs"""
    def __init__(l,g,s0,s1,ST,tuck=(0,0)):
        L=seglen(g);i0,i1=np.searchsorted(L,[s0,s1]);p=g[i0:i1+1];N=len(p);X,Y_,T_=frames(p);F=np.linspace(0,2*np.pi,36,endpoint=False);H=np.zeros((N,36))+.03
        for q,r in ST:
            j=None
            for i in range(N):
                d=q-p[i];e=np.linalg.norm(d,axis=1)
                if j is not None:e=e+np.where(np.abs(np.arange(len(q))-j)>6,9,0)
                j=int(e.argmin());z=d[j]-T_[i]*(d[j]@T_[i])
                if abs(d[j]@T_[i])<.25:H[i]=np.maximum(H[i],z@X[i]*np.cos(F)+z@Y_[i]*np.sin(F)+r)
        cen=((H[:,:18]-H[:,18:])/2)@np.c_[np.cos(F[:18]),np.sin(F[:18])]*2/18;cs=np.stack([gaussian_filter1d(cen[:,k],6,mode='nearest') for k in(0,1)],1)
        H=H-(cs[:,:1]*np.cos(F)+cs[:,1:]*np.sin(F));H=gaussian_filter1d(maximum_filter1d(np.maximum(H,.05),9,axis=0,mode='nearest'),1.8,axis=0,mode='nearest')
        c=np.cos(F[:,None]-F[None]);rad=np.where(c[None]>.15,H[:,None,:]/np.maximum(c[None],.15),9).min(2)
        l.R=np.maximum(gaussian_filter1d(rad,1.5,axis=1,mode='wrap'),rad)/math.cos(math.pi/bw.SEG)+.06;l.F=F
        sL=seglen(p);tk=np.clip((tuck[0]-sL)/.8,0,1);l.R=l.R-.05*tk[:,None];l.c=p+cs[:,:1]*X+cs[:,1:]*Y_;l.X=X;l.Y=Y_;l.T=T_;l.L=seglen(l.c);l.len=l.L[-1]
    def lap(l,end_r,over=.55,run=1.5):
        d=(l.len-l.L)[:,None];w=np.where(d<over,1,ss((run+over-d)/run));l.R=l.R*(1-w)+(end_r/math.cos(math.pi/bw.SEG)-.015)*w
def mesh(l,n,pitch):
    bw.PITCH=pitch;return l.mesh(n)                                                       # closer windings where the bends are tight
FORK={'lock':(70.25,147,-19.4),'key':(70.2,145.6,-18.7),'switch':(70.35,109.6,-12.5)}
def loom(name,groups,C,Q):
    bw.SEG=10;runs={};at=lambda c,p:seglen(c)[np.linalg.norm(c-A_(*p),axis=1).argmin()]
    ST=lambda g:[(np.concatenate([Q[(g,k)]]+[(Q[(g,k)][-1]+TAIL[g][1]*z)[None] for z in(.25,.5,.75,1.)]),R[g]) for k in(0,1)]
    def cut(g):                                                                           # what of these wires runs in the trunk
        return [(q[:int(np.linalg.norm(q-A_(*FORK[g]),axis=1).argmin()+(4 if g=='switch' else 5))],r) for q,r in ST(g)]
    c=C['lock'];runs['trunk']=Tape(c,at(c,(76.0,96.4,-18.2)),at(c,(70.25,147.5,-19.6))+.4,[x for g in groups for x in cut(g)])
    for g in groups:
        e,d,rt=TAIL[g];q=np.concatenate([(Q[(g,0)]+Q[(g,1)])/2,[e+d*.25,e+d*.5]]);l=runs[g]=Tape(q,at(q,FORK[g])-(1.2 if g=='switch' else 1.8),seglen(q)[-1],ST(g),(2.0,0));l.lap(rt,.55,1.0 if g=='switch' else 1.5)
    return runs
def clip(l,s,foot,nm):
    """strap with its lock round the loom, push-in foot flat on the panel (as in b/build_wires.py, lighter)"""
    foot=A_(*foot);nm=A_(*nm);c,X,Y_,T_,R_=l.at(s);w=.3;vs=[];fs=[];K=14
    for j in range(K):
        a=2*math.pi*j/K
        for ds,dr in((-w,.03),(w,.03),(w,.115),(-w,.115)):vs.append(l.pt(s+ds,a,dr))
    for j in range(K):
        for q in range(4):fs.append((j*4+q,j*4+(q+1)%4,((j+1)%K)*4+(q+1)%4,((j+1)%K)*4+q))
    b=obj('c',vs,fs,'wire_clip');bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(b.data);bm.free();sm(b,40)
    d=foot-c;d=nrm(d-T_*d.dot(T_));a=math.atan2(d@Y_,d@X);r=float(l.rad(s,a));side=np.cross(T_,d);Rm=Matrix((V(side),V(T_),V(np.cross(side,T_)))).transposed();gap=np.linalg.norm(foot-c)-r
    top=c+d*(r+.02);h=min(.34,max(.2,gap-.2));P=[b,box('c',V(c+d*(r+.02+h/2)),(.8,.72,h),'wire_clip',.05,Rm,1),box('c',V(c+d*(r+h*.55)+side*.45),(.16,.36,.16),'wire_clip',.03,Rm,1)]
    e0=c+d*(r+h-.05);e1=foot+nm*.16;L=np.linalg.norm(e1-e0)
    if gap-h>.12:
        z=nrm(e1-e0);x=nrm(T_-z*T_.dot(z));P.append(box('c',V((e0+e1)/2),(.44,.26,L+.1),'wire_clip',.04,Matrix((V(x),V(np.cross(z,x)),V(z))).transposed(),1))
    P.append(lathe('c',[(0,0),(.58,0),(.62,.05),(.56,.12),(.3,.2),(0,.2)],V(foot),V(nm),'wire_clip',14));return join('c',P),(c,T_,2*float(R_.mean())+.23)
JO={};r3=lambda v:[round(float(q),3) for q in v]
def J(i,a,b,t,at,d,size,src='estimate',by='itself',**k):JO['wire.'+i]={'a':a,'b':b,'type':t,'at':r3(at),'dir':r3(d),'size':size,'src':src,'by':by,**k}
def main():
    global NB
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    NB=neighbours();mat('wire_clip',(38,39,41),.45);objs={};DATA={}
    for sfx,groups in(('',('lock','key','switch')),('_r',('lock','key'))):
        C,Q=solve(groups);DATA[sfx]=dict(C=C,Q=Q)
        cols={'lock':('LG','R/Y'),'key':('R/L','B') if not sfx else ('V','B'),'switch':('V','B')}
        for g in groups:
            n={'lock':'wire_d_lock','key':'wire_d_key','switch':'wire_d_lock_switch'}[g]+sfx
            objs[n]=join(n,[wire(n,tuckin(Q[(g,k)],g),R[g],cols[g][k]) for k in(0,1)])
        runs=loom('wire_loom_door'+sfx,groups,C,Q);DATA[sfx]['L']={k:(l.c,l.X,l.Y,l.T,l.R,l.L) for k,l in runs.items()}
        n='wire_loom_door'+sfx;objs[n]=join(n,[mesh(l,n,.8 if g=='switch' else 1.7) for g,l in runs.items()])
        CL=[];k=0
        for r_,ax,v,x in CLIPS:
            l=runs[r_];s=float(l.L[np.abs(l.c[:,ax]-v).argmin()]);c=l.at(s)[0];foot=A_(x,c[1],c[2]);o,(cc,t,sz)=clip(l,s,foot,(1,0,0));CL.append(o);k+=1
            if not sfx:J(f'door_clip.{k}.panel','door_shell','wire_loom_door_clips','plug',foot,(1,0,0),.8);J(f'door_clip.{k}.strap','wire_loom_door_clips','wire_loom_door','clamp',cc,t,round(sz,2))
        objs[n+'_clips' if not sfx else 'wire_loom_door_clips_r']=join('wire_loom_door_clips'+sfx,CL)
        if not sfx:
            for g in groups:
                n={'lock':'wire_d_lock','key':'wire_d_key','switch':'wire_d_lock_switch'}[g];q=[Q[(g,k)] for k in(0,1)];sz=round(2*R[g],2)
                f=lambda p,d:dict(at=p[0],d=d,size=sz,src=SRC[g],bolts=[r3(p[1]-p[0])])
                J(f'{n[5:]}.a','door_grommet',n,'plug',**f([p[0] for p in q],(0,1,0)));J(f'{n[5:]}.b',CARRY[g],n,'plug',**f([p[-1] for p in q],-TAIL[g][1]))
                J(f'{n[5:]}.x10','wire_x10',n,'plug',q[0][0]+A_(0,.2,0),(0,1,0),sz,'manual 3613, through the door wiring boot')
                l=runs['trunk'];i=len(l.c)//4;c=l.c[i];p=q[0][np.linalg.norm(q[0]-c,axis=1).argmin()];J(f'loom_door.on.{n[5:]}',n,'wire_loom_door','plug',p,l.T[i],sz,by='rests')
                e,d,rt=TAIL[g];J(f'loom_door.tail.{g}',CARRY[g],'wire_loom_door','plug',e,-d,round(2*rt+.06,2),by='rests')
    q=(DATA['']['Q'][('switch',0)]+DATA['']['Q'][('switch',1)])/2;q=q[(q[:,2]<-17)&(q[:,1]>112)];q=q[np.abs(q[:,0]-68.7).argmin()]
    for n in('wire_d_lock_switch','wire_loom_door'):J(f'door_screen.{n[5:]}','door_screen',n,'plug',q,(1,0,0),.18 if 'switch' in n else .4,'estimate, slit in the screen',by='rests')
    # both doors have the same lock wires: one mesh
    bpy.data.objects.remove(objs['wire_d_lock_r']);objs['wire_d_lock_r']=bpy.data.objects.new('wire_d_lock_r',objs['wire_d_lock'].data);bpy.context.scene.collection.objects.link(objs['wire_d_lock_r'])
    cnt={}
    for n,o in objs.items():
        o.name=n
        if n.endswith('_r'):o.scale=(-1,1,1)
        if not o.data.uv_layers:cubeuv(o)
        o.data.calc_loop_triangles();cnt[n]=len(o.data.loop_triangles)
        if n!='wire_d_lock_r':o.data.name=n
        assert all(math.isfinite(c) for v in o.data.vertices for c in v.co),n
    DATA['']['TAIL']=TAIL;pickle.dump(DATA,open(OUT+'solve_door.pkl','wb'));json.dump(JO,open(OUT+'anchors_door.json','w'),indent=1)
    bpy.data.libraries.write(OUT+'x_wiring_door.blend',set(objs.values()),fake_user=True);print(cnt,'\nTRIANGLES',sum(cnt.values()),'joints',len(JO))
# run, axis to measure along, place on it, x of the panel face there
CLIPS=[('trunk',1,109.3,69.14),('trunk',1,129.5,69.14),('trunk',1,143.6,69.14),('lock',1,163.0,69.14),('key',1,156.6,69.14)]
if __name__=='__main__':main()
