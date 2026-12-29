"""Meshes of the wiring, from the finished wire lines (called by x_wiring_wires.py; alone: python build_wires.py uses solve.pkl)."""
import sys,math,json,pickle,os
sys.path.insert(0,'/root/w/ms/model');sys.path.insert(0,'/root/w/b')
import numpy as np
from base import *
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
OUT='/root/w/b/'
RGB={'B':(26,26,28),'BR':(112,66,36),'G':(16,128,58),'GY':(140,143,147),'L':(22,72,200),'LG':(140,214,66),'O':(240,122,16),'P':(240,140,170),'R':(204,22,28),'V':(116,52,160),'W':(236,236,230),'Y':(248,208,20)}
nrm=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def seglen(p):return np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def frames(p):
    t=nrm(np.gradient(p,axis=0));X=np.zeros_like(p);x=nrm(np.cross(t[0],np.array((.31,.52,.79))))
    for i in range(len(p)):x=nrm(x-t[i]*x.dot(t[i]));X[i]=x
    return X,np.cross(t,X),t
def thin(p,tol,far):
    """fewest points that keep the line within tol"""
    keep={0,len(p)-1};st=[(0,len(p)-1)];L=seglen(p)
    while st:
        a,b=st.pop()
        if b-a<2:continue
        d=p[b]-p[a];q=p[a+1:b]-p[a];t=np.clip(q@d/max(1e-12,d@d),0,1);e=np.linalg.norm(q-t[:,None]*d,axis=1);i=e.argmax()
        if e[i]>tol or L[b]-L[a]>far:
            if e[i]<=tol:i=(b-a)//2-1
            m=a+1+int(i);keep.add(m);st+=[(a,m),(m,b)]
    return sorted(keep)
def wmat(c):n='wire_col_'+c;mat(n,RGB[c],.38);return n
def wire(n,p,r,code):
    """one round wire; second colour = two narrow stripes opposite each other, so one shows from every side"""
    b,_,s=code.partition('/');X,Y_,T_=frames(p);k=thin(p,.007,12);seg=8 if r>=.13 else 6
    if s:
        h=math.radians(19 if seg==8 else 22);m=(seg-4)//2;A=[-h,h];g=(math.pi-2*h)/(m+1);A+=[h+g*(i+1) for i in range(m)];A+=[math.pi-h,math.pi+h]+[math.pi+h+g*(i+1) for i in range(m)];R=r
    else:A=[2*math.pi*i/seg for i in range(seg)];R=r
    A=np.array(A);vs=[];fs=[];mi=[];g=len(A)
    for i in k:vs+=list(p[i]+R*(np.cos(A)[:,None]*X[i]+np.sin(A)[:,None]*Y_[i]))
    for a in range(len(k)-1):
        for j in range(g):fs.append((a*g+j,a*g+(j+1)%g,(a+1)*g+(j+1)%g,(a+1)*g+j));mi.append(1 if s and j in(0,g//2) else 0)
    e=(len(k)-1)*g;fs+=[tuple(range(g))[::-1],tuple(range(e,e+g))];mi+=[0,0]
    o=obj(n,vs,fs,wmat(b))
    if s:o.data.materials.append(MATS[wmat(s)]);o.data.polygons.foreach_set('material_index',mi)
    sm(o,60);return o
def hose(n,p,rad,m,seg=10,lip=.0,tol=.02,far=12,drop=None):
    """sleeve with rounded, open looking ends; rad number or function(angle array, i)"""
    X,Y_,T_=frames(p);k=thin(p,tol,far);A=np.linspace(0,2*np.pi,seg,endpoint=False);vs=[];fs=[]
    def ring(c,i,f):
        r=rad(A,i) if callable(rad) else np.full(seg,rad);vs.extend(list(c+(r*f)[:,None]*(np.cos(A)[:,None]*X[i]+np.sin(A)[:,None]*Y_[i])))
    e0,e1=k[0],k[-1];ring(p[e0]+T_[e0]*.35,e0,.72);ring(p[e0],e0,.8);ring(p[e0],e0,.95);ring(p[e0]+T_[e0]*.04,e0,1)
    for i in k[1:-1]:ring(p[i],i,1)
    ring(p[e1]-T_[e1]*.04,e1,1);ring(p[e1],e1,.95);ring(p[e1],e1,.8);ring(p[e1]-T_[e1]*.35,e1,.72);N=len(vs)//seg
    for a in range(N-1):
        for j in range(seg):fs.append((a*seg+j,a*seg+(j+1)%seg,(a+1)*seg+(j+1)%seg,(a+1)*seg+j))
    o=obj(n,vs,fs,m);sm(o,50);return o
# ================================================================ taped looms
SEG=16;PITCH=1.7;TAPE=.075
class Loom:
    """tape round everything that runs together with the guide wire between s0 and s1"""
    def __init__(l,g,s0,s1,ST,link=.5,only=None,tuck=(0,0),pad=0):
        p=g if isinstance(g,np.ndarray) else None;L=seglen(p);i0=np.searchsorted(L,s0);i1=np.searchsorted(L,s1);p=p[i0:i1+1];N=len(p);X,Y_,T_=frames(p)
        F=np.linspace(0,2*np.pi,36,endpoint=False);H=np.zeros((N,36));cen=np.zeros((N,2));l.sets=[]
        for i in range(N):
            c=[]
            for name,q,r,tr in ST:
                d=q-p[i];near=np.linalg.norm(d,axis=1)<2.5
                if not near.any():continue
                z=d@T_[i];cr=np.where((z[:-1]*z[1:]<=0)&near[:-1])[0]
                for a in cr:
                    dq=q[a+1]-q[a];ln=np.linalg.norm(dq);co=abs(dq@T_[i])/max(ln,1e-9)
                    if co<.7:continue
                    w=z[a]/(z[a]-z[a+1]) if z[a]!=z[a+1] else 0;v=d[a]*(1-w)+d[a+1]*w;c.append((v@X[i],v@Y_[i],r/co**.5,name));break
            if not c:print('LOOM EMPTY',p[i],i,N);c=[(0.,0.,.1,'')]
            pts=np.array([k[:2] for k in c]).reshape(-1,2);rr=np.array([k[2] for k in c]);inn={int(np.argmin(np.linalg.norm(pts,axis=1)))};gr=True
            while gr:
                gr=False
                for a in range(len(c)):
                    if a in inn or (only and c[a][3] not in only):continue
                    if any(np.linalg.norm(pts[a]-pts[b])-rr[a]-rr[b]<link for b in inn):inn.add(a);gr=True
            hf=lambda I:(pts[I][:,:1]*np.cos(F)+pts[I][:,1:]*np.sin(F)+rr[I][:,None]).max(0)
            while True:                                                                    # a wire that would lie half in the tape goes inside too
                h=hf(sorted(inn));new=[a for a in range(len(c)) if a not in inn and not(only and c[a][3] not in only) and (pts[a,0]*np.cos(F)+pts[a,1]*np.sin(F)-h-rr[a]).max()<.16]
                if not new:break
                inn|=set(new)
            l.sets.append({c[a][3] for a in inn});H[i]=h;cen[i]=((h[:18]-h[18:])/2)@np.c_[np.cos(F[:18]),np.sin(F[:18])]*2/18
        cs=np.stack([gaussian_filter1d(cen[:,k],6,mode='nearest') for k in(0,1)],1)
        H=H-(cs[:,:1]*np.cos(F)+cs[:,1:]*np.sin(F));H=np.maximum(H,.05);H=maximum_filter1d(H,9,axis=0,mode='nearest');H=gaussian_filter1d(H,1.8,axis=0,mode='nearest')
        c=np.cos(F[:,None]-F[None]);rad=np.where(c[None]>.15,H[:,None,:]/np.maximum(c[None],.15),9).min(2)      # hull outline seen from its middle
        l.R=np.maximum(gaussian_filter1d(rad,1.5,axis=1,mode='wrap'),rad)/math.cos(math.pi/SEG)+TAPE+pad;l.F=F
        sL=seglen(p);tk=np.maximum(np.clip((tuck[0]-sL)/.8,0,1),np.clip((tuck[1]-(sL[-1]-sL))/.8,0,1));l.R=l.R-.05*tk[:,None]              # start hidden inside the loom it branches from
        l.c=p+cs[:,:1]*X+cs[:,1:]*Y_;l.X=X;l.Y=Y_;l.T=T_;l.L=seglen(l.c);l.len=l.L[-1]
    def at(l,s):
        s=np.clip(s,0,l.len);k=min(len(l.L)-2,max(0,int(np.searchsorted(l.L,s)-1)));w=(s-l.L[k])/max(1e-9,l.L[k+1]-l.L[k]);f=lambda a:a[k]*(1-w)+a[k+1]*w;return f(l.c),nrm(f(l.X)),nrm(f(l.Y)),nrm(f(l.T)),f(l.R)
    def rad(l,s,a):R=l.at(s)[4];return np.interp(np.mod(a,2*np.pi),np.r_[l.F,2*np.pi],np.r_[R,R[0]])
    def pt(l,s,a,dr=0):c,X,Y_,T_,R=l.at(s);r=np.interp(a%(2*np.pi),np.r_[l.F,2*np.pi],np.r_[R,R[0]])+dr;return c+(X*math.cos(a)+Y_*math.sin(a))*r
    def mesh(l,n):
        """the tape edge runs round as a real little step: the rows of the mesh follow the lap"""
        turns=int(math.ceil(l.len/PITCH))+1;lay=[(0,.035),(.55,.012),(.955,-.004)];vs=[];fs=[];J=SEG
        rows=[(m-1+f,dr) for m in range(turns+1) for f,dr in lay]
        for f0,dr in rows:
            for j in range(J+1):s=(f0+j/J)*PITCH;vs.append(l.pt(s,2*math.pi*j/J,dr))
        for a in range(len(rows)-1):
            for j in range(J):
                s=[(rows[x][0]+y/J)*PITCH for x,y in((a,j),(a,j+1),(a+1,j+1),(a+1,j))]
                if max(s)<=0 or min(s)>=l.len:continue
                q=a*(J+1)+j;fs.append((q,q+1,q+J+2,q+J+1))
        o=obj(n,vs,fs,'tapeblk');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.002)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();sm(o,55);out=[o]
        for e,s in((0,0.),(1,l.len)):                                                      # thickness at the open ends
            v=[];d=1 if e==0 else -1
            for dr,ds in((.035,0),(-.055,0),(-.055,.9)):
                for j in range(J):v.append(l.pt(s+ds*d,2*math.pi*j/J,dr))
            f=[]
            for a in range(2):
                for j in range(J):q=(a*J+j,a*J+(j+1)%J,(a+1)*J+(j+1)%J,(a+1)*J+j);f.append(q[::-1] if e==0 else q)
            w=obj(n,v,f,'tapeblk');sm(w,50);out.append(w)
        return join(n,out)
def run(U,CAV,ENDS,NODE,NBS,G,REV=(),WI=None,TAIL={}):
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    mat('wire_jacket',(150,153,158),.5);mat('wire_x03_plastic',(214,210,196),.42);mat('wire_clip',(38,39,41),.45);mat('wire_rubber',(30,31,33),.62)
    objs={};names=list(U)
    for n,u in U.items():
        parts=[]
        for k,c in enumerate(u['cs']):
            a,b=u['act'][k];parts.append(wire(n,u['Q'][k][a:b+1],u['r'][k],c if c!='bare' else 'GY'))
        if u['j']:parts.append(hose(n,u['CJ'],u['R'],'wire_jacket',10))
        if 'spl' in u:                                                         # tape over the splice, round both wires
            p=u['Q'][0];h,hk,i,st=u['spl'];q=U[h]['Q'][hk];ps=np.array([(p[j]+q[i+st*j])/2 for j in range(0,8)]);t=nrm(ps[1]-ps[0]);ps=np.r_[[ps[0]-t*.75,ps[0]-t*.4],ps];parts.append(hose(n,ps,u['r'][0]+U[h]['r'][hk]*.6+.02,'tapeblk',10,tol=.01))
        if n=='wire_i_door_left':
            p=u['Q'][-1];a=u['act'][-1][0];t=nrm(p[a+1]-p[a]);parts.append(hose(n,np.array([p[a]-t*.3,p[a],p[a+1],p[a+2],p[a+3]]),.15,'tapeblk',8,tol=.01))
        if n=='wire_d_speaker':
            for q in u['Q']:t=nrm(q[-1]-q[-3]);parts.append(hose(n,np.array([q[-1]-t*.65,q[-1]-t*.3,q[-1],q[-1]+t*.3,q[-1]+t*.55]),.155,'tapeblk',8,tol=.001))
        o=join(n,parts);objs[n]=o
    # ------------------------------------------------ looms
    ST=[]
    for n,u in U.items():
        ja,jb=u['j'] or (10**9,-1)
        for k in range(len(u['cs'])):
            a,b=u['act'][k];q=u['Q'][k]
            if u['j']:
                ST.append((n,q[a:ja+1],u['r'][k],k));ST.append((n,q[jb:b+1],u['r'][k],k))
            else:ST.append((n,q[a:b+1],u['r'][k],k))
        if u['j']:ST.append((n,u['CJ'],u['R'],9))
    ST=[s for s in ST if len(s[1])>1];L_=lambda n:U[n]['CC'];LN=lambda n:U[n]['s'][-1]
    def near(n,pt):return seglen(L_(n))[np.linalg.norm(L_(n)-np.array(pt),axis=1).argmin()]
    D=lambda n,s0,s1,**k:Loom(L_(n),s0,s1 if s1>0 else LN(n)+s1,ST,**k)
    N_=NODE;RUN={
     'wire_loom_front':[D('wire_f_feed',1.9,-5.2),D('wire_f_key_feed',near('wire_f_key_feed',N_['g4'])-4,-4.5,link=.9,tuck=(3,0)),D('wire_f_radio_key',5.2,-5.8),
        D('wire_f_rear_signal',near('wire_f_rear_signal',N_['J'])-6.5,-5.4,tuck=(5,0)),D('wire_f_door_left',near('wire_f_door_left',N_['J'])-3,-7.2,tuck=(3,0)),D('wire_f_door_right',5.4,near('wire_f_door_right',N_['p3'])+3,tuck=(0,3)),
        D('wire_f_window_left',2.6,near('wire_f_window_left',N_['g3b'])+3,tuck=(0,3)),D('wire_f_lock_left',2.6,near('wire_f_lock_left',N_['gl'])+3,tuck=(0,3)),D('wire_f_window_right',near('wire_f_window_right',N_['pm'])-6,-7.2,tuck=(3,0)),
        *[D(w,near(w,N_[a])-1,near(w,N_[b])+3,tuck=(1,3)) for w,a,b in(('wire_f_window_feed','k1','g4'),('wire_f_lock_right','v1','gl'),('wire_f_window_right','t1','g3b'))],D('wire_f_window_ground',near('wire_f_window_ground',N_['k1'])-2,-3,tuck=(3,0))],      # the other leg of each fork
     'wire_loom_dash':[D('wire_i_rear_ground',3.5,-3.6,link=1.0,pad=.075),D('wire_i_turn_on',4.6,near('wire_i_turn_on',N_['d2'])+3,tuck=(0,3)),D('wire_i_turn_on',near('wire_i_turn_on',N_['xi'])-2.5,-4.4,tuck=(3,0)),D('wire_i_amp_power',near('wire_i_amp_power',N_['d2'])-3,-4.6,tuck=(3,0)),
        D('wire_i_door_right',near('wire_i_door_right',N_['d3'])-3,-5.4,tuck=(3,0)),
        D('wire_i_mirror_left',2.4,near('wire_i_mirror_left',N_['dm'])+3,tuck=(0,3)),D('wire_i_mirror_right',near('wire_i_mirror_right',N_['u1'])-1,near('wire_i_mirror_right',N_['dm'])+3,tuck=(1,3))],
     'wire_loom_rear':[D('wire_r_signal',5.4,-.12,link=.9)]}
    for n,ls in RUN.items():objs[n]=join(n,[l.mesh(n) for l in ls])
    # ------------------------------------------------ clips
    JO={}
    r3=lambda v:[round(float(q),3) for q in v]
    def J(i,a,b,t,at,d,size,by='itself',src='estimate',**k):JO['wire.'+i]={'a':a,'b':b,'type':t,'at':r3(at),'dir':r3(d),'size':size,'src':src,'by':by,**k}
    CL=[];ci=[0]
    def NBS_TOP(c):
        from mathutils.bvhtree import BVHTree
        o=[]
        for k in('dash_tunnel','pedal_firewall'):                                         # whichever sheet is on top
            v,t=NBS[k];h=BVHTree.FromPolygons(v.tolist(),t.tolist()).ray_cast(V(c),V((0,0,-1)))
            if h[0]:o.append((h[0].z,k,np.array(h[0]),np.array(h[1] if h[1].z>0 else -h[1])))
        return max(o,key=lambda q:q[0])[1:]
    def clip(loom,l,s,foot,nm,carrier):
        """strap round the loom with its lock, a short leg and a push-in foot flat on the panel. foot: point on the panel, nm: its normal"""
        foot=np.array(foot,float);nm=nrm(np.array(nm,float));c,X,Y_,T_,R=l.at(s);w=.32;vs=[];fs=[];K=20
        for j in range(K):
            a=2*math.pi*j/K
            for ds,dr in((-w,.045),(w,.045),(w,.13),(-w,.13)):vs.append(l.pt(s+ds,a,dr))
        for j in range(K):
            for q in range(4):fs.append((j*4+q,j*4+(q+1)%4,((j+1)%K)*4+(q+1)%4,((j+1)%K)*4+q))
        b=obj('c',vs,fs,'wire_clip');bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(b.data);bm.free();sm(b,40)
        d=foot-c;d=d-T_*d.dot(T_);d=nrm(d);a=math.atan2(d@Y_,d@X);r=float(l.rad(s,a));side=np.cross(T_,d);Rm=Matrix((V(side),V(T_),V(np.cross(side,T_)))).transposed()
        hc=c+d*(r+.3);P=[b,box('c',V(hc),(.95,.84,.46),'wire_clip',.06,Rm,2),box('c',V(hc+side*.52-d*.02),(.16,.4,.22),'wire_clip',.04,Rm,1)]       # lock and the end of the strap
        tail=[l.pt(s,a+.35+q,.2) for q in(0,.18,.36)];ends=foot+nm*.25;h0=hc+d*.2
        leg=np.array([h0,h0+(ends-h0)*.5,ends]);L=np.linalg.norm(ends-h0)
        if L>.12:
            z=nrm(ends-h0);x=nrm(T_-z*T_.dot(z));P.append(box('c',V((h0+ends)/2),(.5,.26,L+.3),'wire_clip',.05,Matrix((V(x),V(np.cross(z,x)),V(z))).transposed(),1))
        P.append(lathe('c',[(0,0),(.62,0),(.66,.05),(.6,.13),(.34,.22),(.3,.3),(0,.3)],V(foot),V(nm),'wire_clip',16));CL.append(join('c',P));ci[0]+=1;k=ci[0]
        J(f'clip.{k}.panel',carrier,'wire_loom_clips','plug',foot,nm,.8);J(f'clip.{k}.strap','wire_loom_clips',loom,'clamp',c,T_,round(2*float(R.mean()),2))
    F_=RUN['wire_loom_front'];DL=RUN['wire_loom_dash'];RL=RUN['wire_loom_rear']
    def sat(l,**k):
        (ax,v),=k.items();i='xyz'.index(ax);return float(l.L[np.abs(l.c[:,i]-v).argmin()])
    def tube(loom,l,s):
        c=l.at(s)[0];v=np.array((0,c[1]-86,c[2]+9));v/=np.linalg.norm(v);clip(loom,l,s,(c[0],86+1.9*v[1],-9+1.9*v[2]),v,'dash_crossbar')      # on the crossbar tube
    for x in(-44,-26,-7,9,27,45):tube('wire_loom_front',F_[0],sat(F_[0],x=x))
    def low(l,y):
        s=float(l.L[(np.abs(l.c[:,1]-y)+(l.c[:,2]>-30)*99).argmin()]);c=l.at(s)[0]
        from mathutils.bvhtree import BVHTree
        o=[]
        for k in NBS:
            if k.startswith(('rear_floor','sill_left','body','rear_quarter_inner_left','front_pillar_left')):
                h=BVHTree.FromPolygons(NBS[k][0].tolist(),NBS[k][1].tolist()).ray_cast(V(c),V((0,0,-1)))
                if h[0]:o.append((h[0].z,np.array(h[0]),np.array(h[1] if h[1].z>0 else -h[1]),k))
        if not o:print('NO FLOOR',y,c);return
        q=max(o,key=lambda q:q[0]);clip('wire_loom_front',l,s,q[1],q[2],q[3])
    for y in(88,104,118):low(F_[6],y)                                                     # tunnel
    from mathutils.bvhtree import BVHTree as _B
    for y in(182,):                                                                        # behind the quarter trim, on the side wall. None under the scuff plate: there it lies flat
        s=sat(F_[3],y=y);c=F_[3].at(s)[0];h=_B.FromPolygons(NBS['rear_quarter_inner_left'][0].tolist(),NBS['rear_quarter_inner_left'][1].tolist()).ray_cast(V(c),V((-1,0,0)),6)
        if h[0]:clip('wire_loom_front',F_[3],s,h[0],(1,0,0),'rear_quarter_inner_left')
        else:print('NO WALL',y,c)
    for x in(27,10.5,-14,-34,-47):l=DL[4] if x<-6 else DL[0];tube('wire_loom_dash',l,sat(l,x=x))
    for x in(46,32,20):s=sat(RL[0],x=x);c=RL[0].at(s)[0];clip('wire_loom_rear',RL[0],s,(c[0],c[1],-14.6),(0,0,-1),'rear_bulkhead')
    # tape wraps where a plug's own taped wires go over into the harness
    for k,nm in(('door_window_switch_connector','wire_loom_front'),('lock_module_plug','wire_loom_front')):
        p,o=(np.array(q,float) for q in TAIL[k]);o=nrm(o);rad=max(np.linalg.norm(np.array(q)-p)+W_/2 for q,W_ in((q,WI[c.split('@')[1]]['od']) for c,q in CAV[k]['cavities'].items()))+.05
        objs[nm]=join(nm,[objs[nm],hose(nm,np.array([p-o*.5,p-o*.2,p,p+o*.3,p+o*.65]),rad,'tapeblk',14,tol=.001)])
    objs['wire_loom_clips']=join('wire_loom_clips',CL)
    # ------------------------------------------------ grommet
    g=G['GR'];o1=lathe('wire_firewall_grommet',[(0,.35),(.62,.35),(.66,0),(2.6,0),(2.7,.08),(2.7,.3),(2.6,.4),(1.45,.46),(1.2,.62),(1.02,.95),(.8,1.25),(.68,1.5),(.7,1.62),(.7,1.72),(.62,1.8),(.62,1.9),(.7,1.98),(.7,2.1),(.63,2.2),(.54,2.2),(.54,1.7),(.54,1.0),(0,1.0)],V(g),V((0,1,0)),'wire_rubber',28);objs['wire_firewall_grommet']=o1
    J('firewall_grommet','body','wire_firewall_grommet','face',g,(0,1,0),4.2)
    # ------------------------------------------------ ignition switch plug, 6-way
    x3,xd,xl=G['X3'],G['X3D'],G['X3L'];u=np.cross((0,0,1.),xd);u/=np.linalg.norm(u);v=np.cross(xd,u);tail=x3.copy();x3=x3-v*.6;Rm=Matrix((V(u),V(v),V(xd))).transposed();P=[]
    bx=lambda c,s,m='wire_x03_plastic',b=.05,sg=2:P.append(box('p',V(x3+u*c[0]+v*c[1]+xd*c[2]),s,m,b,Rm,sg))
    def frame_(w,h,t,z0,z1,m):                                                             # open box: 4 walls as one ring
        a=rrect(w,h,.14,3);b=rrect(w-2*t,h-2*t,.08,3);k=len(a);q=[];f=[]
        for ring,z in((a,z0),(a,z1),(b,z1),(b,z0)):q+=[V(x3+u*p[0]+v*p[1]+xd*z) for p in ring]
        for r in range(4):
            for j in range(k):f.append((r*k+j,r*k+(j+1)%k,((r+1)%4)*k+(j+1)%k,((r+1)%4)*k+j))
        o=obj('p',q,f,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();sm(o,40);P.append(o)
    bx((0,.02,.45),(1.95,1.94,.9));frame_(2.5,2.0,.18,.62,1.55,'wire_x03_plastic');bx((0,0,1.6),(2.0,1.52,1.5),'wire_x03_plastic',.05)          # switch half: root on the cable end, open shroud
    for z in(.2,.42):bx((0,0,z),(2.05,2.02,.08),'wire_x03_plastic',.02,1)
    cy=[(i,r) for i in range(3) for r in range(2)];zf=xl-.42;bx((0,0,(1.5+zf)/2),(2.02,1.56,zf-1.5),'wire_x03_plastic',.05)
    a=rrect(2.02,1.56,.1,3);import itertools                                                 # wire side with 6 real wells
    H=.42;bars=[((x,0,xl-H/2),(.14,1.56,H)) for x in(-.94,-.31,.31,.94)]+[((0,y,xl-H/2),(2.02,.17 if abs(y)<.1 else .2,H)) for y in(-.68,0,.68)]
    for c,s_ in bars:bx(c,s_,'wire_x03_plastic',.015,1)
    bx((0,-1.02,1.35),(.7,.1,1.9),'wire_x03_plastic',.03);bx((0,-.92,2.2),(.7,.24,.18),'wire_x03_plastic',.03);bx((0,-1.12,.72),(.9,.16,.2),'wire_x03_plastic',.04);bx((0,-1.12,2.05),(.7,.14,.3),'wire_x03_plastic',.04)
    objs['wire_x03']=join('wire_x03',P);J('x03.plug','cluster_switch','wire_x03','plug',tail,xd,[1.6,.9],src='manual X-03 ignition switch, place estimate')
    # ------------------------------------------------ door wires, passenger's side
    a=objs['wire_d_speaker'];b=bpy.data.objects.new('wire_d_speaker_r',a.data);bpy.context.scene.collection.objects.link(b);b.scale=(-1,1,1);objs['wire_d_speaker_r']=b
    # ------------------------------------------------ joints
    for n,(f,t) in ENDS.items():
        u=U[n]
        for e,cn in enumerate((f,t)):
            i=0 if e==0 else -1
            if cn is None:h=u['spl'][0];J(f'{n[5:]}.'+('b' if n in REV else 'a'),h,n,'weld',u['Q'][0][0],nrm(u['Q'][0][0]-u['Q'][0][2]),.3,by='weld',src='manual '+' '.join(map(str,WI[n]['pages']))+' joint, place estimate');continue
            cav=CAV[cn]['cavities'];real=[k for k,c in enumerate(u['cs']) if c!=u['sh'] or f'{c}@{n}' in cav or c in cav]
            pl=[u['Q'][k][i] for k in real if (u['act'][k][0]==0 if e==0 else u['act'][k][1]==len(u['Q'][k])-1)]
            carrier={'door_conduit':'door_grommet'}.get(cn,cn);o=nrm(np.array(CAV[cn]['out'],float));m=np.mean(pl,axis=0)
            JO[f'wire.{n[5:]}.{"ab"[e^(n in REV)]}']={'a':carrier,'b':n,'type':'plug','at':r3(m),'dir':r3(o),'size':round(2*max(u['r']),2),'src':'manual '+' '.join(map(str,WI[n]['pages']))+', place estimate','by':'itself',**({'bolts':[r3(q) for q in pl]} if len(pl)>1 else {})}
    for ln,ls in RUN.items():
        got={}
        for l in ls:
            for i,s in enumerate(l.sets):
                for w in s:got.setdefault(w,(l.c[i],l.T[i]))
        for w,(c,t) in sorted(got.items()):JO[f'wire.{ln[5:]}.on.{w[5:]}']={'a':w,'b':ln,'type':'rest','at':r3(c),'dir':r3(t),'size':round(2*U[w]['R'],2),'src':'estimate','by':'rests'}
    json.dump(JO,open(OUT+'anchors_wires.json','w'),indent=1)
    # ------------------------------------------------ save
    tot=0;cnt={}
    for n,o in objs.items():
        for p in o.data.polygons:pass
        if not o.data.uv_layers:cubeuv(o)
        o.data.calc_loop_triangles();cnt[n]=len(o.data.loop_triangles);tot+=cnt[n];o.data.name=n if not n.endswith('_r') else o.data.name
        bad=[x for x in o.data.vertices if not all(map(math.isfinite,x.co))];assert not bad,n
    bpy.data.libraries.write(OUT+'x_wiring_wires.blend',set(objs.values()),fake_user=True)
    print(cnt);print('TRIANGLES',tot,'objects',len(objs),'joints',len(JO))
    pickle.dump({n:[(l.c,l.X,l.Y,l.T,l.R,l.L) for l in ls] for n,ls in RUN.items()},open(OUT+'looms.pkl','wb'))
if __name__=='__main__':
    S=pickle.load(open(OUT+'solve.pkl','rb'));run(S['U'],S['CAV'],S['ENDS'],S['NODE'],None,S['G'],S['REV'],S['W'],S['TAIL'])
