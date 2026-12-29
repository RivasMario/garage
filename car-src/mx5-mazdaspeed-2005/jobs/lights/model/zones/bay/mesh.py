"""Shared mesher of the wire routers:  python3 /root/pl/r1/mesh.py lines.json out.blend anchors.json [prefix]
lines.json
 wires  {NAME:[{"color":"R/B","od":.28,"pts":[...],"a":END,"b":END}, ...]}            one entry per strand, one object per NAME; a splice END gets tape round it
        optional per strand: "splice_len" (cm of tape over the splice, 1.9)
 looms  {NAME:[{"guide":["wire",strand],"from":F,"to":F,"style":"tape"|"tube","tuck":[a,b],"link":.4,"pad":0,"only":[names]}, ...]}
        F = a point (nearest place on the guide) or a number (cm from the guide's start, negative = from its end). Everything that runs within link of the guide goes inside.
        tuck: that many cm at either end sink into the loom it branches from. tube = black corrugated tube with tape at both ends.
 clips  {NAME:[{"loom":["LOOM",i],"at":F(point),"foot":[x,y,z],"normal":[x,y,z],"body":OBJECT,"hole":.7}, ...]}      foot = middle of the hole, on the metal; normal = out of the metal
 extra python: import mesh; mesh.run(data,out,anchors,extra=function returning {name:object})
Units cm, car axes. Looks (colors, tape, clip) as in ref/wiring/model/build_wires.py."""
import sys,json,math,pickle,os
sys.path.insert(0,'/root/g/model')
import numpy as np
from base import *
import lib
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from scipy.spatial import cKDTree
RGB={'B':(26,26,28),'BR':(112,66,36),'G':(16,128,58),'GY':(140,143,147),'L':(22,72,200),'LG':(140,214,66),'O':(240,122,16),'P':(240,140,170),'R':(204,22,28),'V':(116,52,160),'W':(236,236,230),'Y':(248,208,20)}
nrm=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
seglen=lambda p:np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def frames(p):
    t=nrm(np.gradient(p,axis=0));X=np.zeros_like(p);x=nrm(np.cross(t[0],np.array((.31,.52,.79))))
    for i in range(len(p)):x=nrm(x-t[i]*x.dot(t[i]));X[i]=x
    return X,np.cross(t,X),t
def thin(p,tol,far):
    keep={0,len(p)-1};st=[(0,len(p)-1)];L=seglen(p)
    while st:
        a,b=st.pop()
        if b-a<2:continue
        d=p[b]-p[a];q=p[a+1:b]-p[a];t=np.clip(q@d/max(1e-12,d@d),0,1);e=np.linalg.norm(q-t[:,None]*d,axis=1);i=int(e.argmax())
        if e[i]>tol or L[b]-L[a]>far:
            if e[i]<=tol:i=(b-a)//2-1
            m=a+1+i;keep.add(m);st+=[(a,m),(m,b)]
    return sorted(keep)
def wmat(c):n='wire_col_'+c;mat(n,RGB[c],.38);return n
def wire(n,p,r,code,tol=.012):
    """round wire; second color = two narrow stripes opposite each other"""
    b,_,s=code.partition('/');X,Y_,T_=frames(p);k=thin(p,tol,12);seg=16 if r>.35 else 8 if r>=.13 else 6
    if s:
        h=math.radians(19 if seg==8 else 22);m=(seg-4)//2;A=[-h,h];g=(math.pi-2*h)/(m+1);A+=[h+g*(i+1) for i in range(m)];A+=[math.pi-h,math.pi+h]+[math.pi+h+g*(i+1) for i in range(m)]
    else:A=[2*math.pi*i/seg for i in range(seg)]
    A=np.array(A);vs=[];fs=[];mi=[];g=len(A)
    for i in k:vs+=list(p[i]+r*(np.cos(A)[:,None]*X[i]+np.sin(A)[:,None]*Y_[i]))
    for a in range(len(k)-1):
        for j in range(g):fs.append((a*g+j,a*g+(j+1)%g,(a+1)*g+(j+1)%g,(a+1)*g+j));mi.append(1 if s and j in(0,g//2) else 0)
    e=(len(k)-1)*g;fs+=[tuple(range(g))[::-1],tuple(range(e,e+g))];mi+=[0,0];o=obj(n,vs,fs,wmat(b))
    if s:o.data.materials.append(MATS[wmat(s)]);o.data.polygons.foreach_set('material_index',mi)
    sm(o,60);return o
def hose(n,p,rad,m,seg=10,tol=.02,far=12,closed_=False):
    """sleeve with rounded open ends"""
    X,Y_,T_=frames(p);k=thin(p,tol,far);A=np.linspace(0,2*np.pi,seg,endpoint=False);vs=[];fs=[];R=np.broadcast_to(np.asarray(rad,float),(len(p),))
    def ring(c,i,f):vs.extend(list(c+R[i]*f*(np.cos(A)[:,None]*X[i]+np.sin(A)[:,None]*Y_[i])))
    a,b=k[0],k[-1];ring(p[a]+T_[a]*.25,a,.72);ring(p[a],a,.8);ring(p[a],a,.95);ring(p[a]+T_[a]*.04,a,1)
    for i in k[1:-1]:ring(p[i],i,1)
    ring(p[b]-T_[b]*.04,b,1);ring(p[b],b,.95);ring(p[b],b,.8);ring(p[b]-T_[b]*.25,b,.72);N=len(vs)//seg
    for q in range(N-1):
        for j in range(seg):fs.append((q*seg+j,q*seg+(j+1)%seg,(q+1)*seg+(j+1)%seg,(q+1)*seg+j))
    if closed_:fs+=[tuple(range(seg))[::-1],tuple(range((N-1)*seg,N*seg))]
    o=obj(n,vs,fs,m);sm(o,50);return o
SEG=16;PITCH=1.7;TAPE=.075;TP=.42                       # TP: pitch of the corrugated tube
def place(p,F):
    L=seglen(p)
    if np.isscalar(F):return float(F if F>=0 else L[-1]+F)
    return float(L[np.linalg.norm(p-np.asarray(F,float),axis=1).argmin()])
class Loom:
    def __init__(l,p,s0,s1,ST,link=.4,only=None,tuck=(0,0),pad=0,style='tape'):
        L=seglen(p);s0,s1=sorted((s0,s1));i0=np.searchsorted(L,s0);i1=min(len(p)-1,np.searchsorted(L,s1));p=p[i0:i1+1];N=len(p);X,Y_,T_=frames(p);F=np.linspace(0,2*np.pi,36,endpoint=False);H=np.zeros((N,36));cen=np.zeros((N,2));l.sets=[];l.style=style;l.F=F
        for i in range(N):
            c=[]
            for name,q,r,kd in ST:
                I=kd.query_ball_point(p[i],2.2)
                if not I:continue
                I=sorted(I);z=(q[I]-p[i])@T_[i]
                for a,b,za,zb in zip(I,I[1:],z,z[1:]):
                    if b!=a+1 or za*zb>0:continue
                    dq=q[b]-q[a];co=abs(dq@T_[i])/max(np.linalg.norm(dq),1e-9)
                    if co<.7:continue
                    w=za/(za-zb) if za!=zb else 0;v=(q[a]*(1-w)+q[b]*w)-p[i];c.append((v@X[i],v@Y_[i],r/co**.5,name));break
            pts=np.array([k[:2] for k in c]).reshape(-1,2);rr=np.array([k[2] for k in c]);inn={int(np.argmin(np.linalg.norm(pts,axis=1)))};gr=True
            while gr:
                gr=False
                for a in range(len(c)):
                    if a in inn or (only and c[a][3] not in only):continue
                    if any(np.linalg.norm(pts[a]-pts[b])-rr[a]-rr[b]<link for b in inn):inn.add(a);gr=True
            I=sorted(inn);h=(pts[I][:,:1]*np.cos(F)+pts[I][:,1:]*np.sin(F)+rr[I][:,None]).max(0);l.sets.append({c[a][3] for a in inn});H[i]=h;cen[i]=((h[:18]-h[18:])/2)@np.c_[np.cos(F[:18]),np.sin(F[:18])]*2/18
        cs=np.stack([gaussian_filter1d(cen[:,k],6,mode='nearest') for k in(0,1)],1);H=H-(cs[:,:1]*np.cos(F)+cs[:,1:]*np.sin(F));H=np.maximum(H,.05);H=maximum_filter1d(H,9,axis=0,mode='nearest');H=gaussian_filter1d(H,1.8,axis=0,mode='nearest')
        if style=='tube':                                # a tube is round: same radius all along, only a real change of the bundle shows
            r=H.max(1);H=np.repeat(gaussian_filter1d(maximum_filter1d(r,41,mode='nearest'),14,mode='nearest')[:,None],36,1)
        c=np.cos(F[:,None]-F[None]);rad=np.where(c[None]>.15,H[:,None,:]/np.maximum(c[None],.15),9).min(2)
        l.R=np.maximum(gaussian_filter1d(rad,1.5,axis=1,mode='wrap'),rad)/math.cos(math.pi/SEG)+(TAPE if style=='tape' else .14)+pad;sL=seglen(p);tk=np.maximum(np.clip((tuck[0]-sL)/.8,0,1),np.clip((tuck[1]-(sL[-1]-sL))/.8,0,1));l.R=l.R-.05*tk[:,None]
        l.c=p+cs[:,:1]*X+cs[:,1:]*Y_;l.X=X;l.Y=Y_;l.T=T_;l.L=seglen(l.c);l.len=l.L[-1]
    def at(l,s):
        s=np.clip(s,0,l.len);k=min(len(l.L)-2,max(0,int(np.searchsorted(l.L,s)-1)));w=(s-l.L[k])/max(1e-9,l.L[k+1]-l.L[k]);f=lambda a:a[k]*(1-w)+a[k+1]*w;return f(l.c),nrm(f(l.X)),nrm(f(l.Y)),nrm(f(l.T)),f(l.R)
    def rad(l,s,a):R=l.at(s)[4];return float(np.interp(np.mod(a,2*np.pi),np.r_[l.F,2*np.pi],np.r_[R,R[0]]))
    def pt(l,s,a,dr=0):c,X,Y_,T_,R=l.at(s);r=np.interp(a%(2*np.pi),np.r_[l.F,2*np.pi],np.r_[R,R[0]])+dr;return c+(X*math.cos(a)+Y_*math.sin(a))*r
    def ring(l,s,dr,A):c,X,Y_,T_,R=l.at(s);r=np.interp(A%(2*np.pi),np.r_[l.F,2*np.pi],np.r_[R,R[0]])+dr;return c+(X*np.cos(A)[:,None]+Y_*np.sin(A)[:,None])*r[:,None]
    def mesh(l,n):return l.tape(n) if l.style=='tape' else l.tube(n)
    def lip(l,n,e,m,J):
        s=0. if e==0 else l.len;d=1 if e==0 else -1;v=[];f=[];A=np.linspace(0,2*np.pi,J,endpoint=False)
        for dr,ds in((.035,0),(-.055,0),(-.055,.7)):v+=list(l.ring(s+ds*d,dr,A))
        for a in range(2):
            for j in range(J):q=(a*J+j,a*J+(j+1)%J,(a+1)*J+(j+1)%J,(a+1)*J+j);f.append(q[::-1] if e==0 else q)
        w=obj(n,v,f,m);sm(w,50);return w
    def tape(l,n,s0=0,s1=None,dr0=0,ends=True):
        turns=int(math.ceil(l.len/PITCH))+1;lay=[(0,.035),(.55,.012),(.955,-.004)];J=14 if l.R.mean()>.45 else 10;vs=[];fs=[];rows=[(m-1+f,dr) for m in range(turns+1) for f,dr in lay]
        for f0,dr in rows:
            for j in range(J+1):vs.append(l.pt((f0+j/J)*PITCH,2*math.pi*j/J,dr))
        for a in range(len(rows)-1):
            for j in range(J):
                s=[(rows[x][0]+y/J)*PITCH for x,y in((a,j),(a,j+1),(a+1,j+1),(a+1,j))]
                if max(s)<=0 or min(s)>=l.len:continue
                q=a*(J+1)+j;fs.append((q,q+1,q+J+2,q+J+1))
        o=obj(n,vs,fs,'tapeblk');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.002);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();sm(o,55)
        return join(n,[o]+[l.lip(n,e,'tapeblk',J) for e in(0,1)])
    def tube(l,n):
        """corrugated: crest and valley rings; both ends taped"""
        J=12;A=np.linspace(0,2*np.pi,J,endpoint=False);k=int(l.len/TP);t=l.len/k;vs=[];fs=[]
        for i in range(k):
            for f,dr in((.02,-.055),(.3,.035),(.72,.035)):vs+=list(l.ring((i+f)*t,dr,A))
        N=len(vs)//J
        for a in range(N-1):
            for j in range(J):fs.append((a*J+j,a*J+(j+1)%J,(a+1)*J+(j+1)%J,(a+1)*J+j))
        o=obj(n,vs,fs,'loom');sm(o,28);P=[o]
        for e in(0,1):                                    # tape over the end, down onto the wires
            s=np.linspace(-.05,1.5,8) if e==0 else np.linspace(l.len-1.5,l.len+.05,8);c=np.array([l.at(q)[0] for q in s]);v=[];f=[]
            for q,dr in zip(s,(-.02,.05,.062,.05,.066,.052,.066,.05) if e==0 else (.05,.066,.052,.066,.05,.062,.05,-.02)):v+=list(l.ring(q,dr,A))
            for a in range(7):
                for j in range(J):f.append((a*J+j,a*J+(j+1)%J,(a+1)*J+(j+1)%J,(a+1)*J+j))
            w=obj(n,v,f,'tapeblk');sm(w,40);P+=[w]
            P.append(l.lip(n,e,'tapeblk',J))
        return join(n,P)
def clip_mesh(l,s,foot,nm):
    """strap round the loom with its lock, a short leg and the push-in foot with its barbed stem in the hole"""
    foot=np.array(foot,float);nm=nrm(np.array(nm,float));c,X,Y_,T_,R=l.at(s);w=.3;vs=[];fs=[];K=14;up=.05
    for j in range(K):
        a=2*math.pi*j/K
        for ds,dr in((-w,up),(w,up),(w,up+.09),(-w,up+.09)):vs.append(l.pt(s+ds,a,dr))
    for j in range(K):
        for q in range(4):fs.append((j*4+q,j*4+(q+1)%4,((j+1)%K)*4+(q+1)%4,((j+1)%K)*4+q))
    b=obj('c',vs,fs,'wire_clip');bm=bmesh.new();bm.from_mesh(b.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(b.data);bm.free();sm(b,40)
    d=foot-c;d=d-T_*d.dot(T_);d=nrm(d);a=math.atan2(d@Y_,d@X);r=l.rad(s,a);side=np.cross(T_,d);Rm=Matrix((V(side),V(T_),V(np.cross(side,T_)))).transposed();hc=c+d*(r+.28);P=[b,box('c',V(hc),(.85,.76,.42),'wire_clip',.05,Rm,1),box('c',V(hc+side*.47-d*.02),(.16,.36,.2),'wire_clip',.03,Rm,1)]
    e=foot+nm*.22;h0=hc+d*.1;L=np.linalg.norm(e-h0)
    if L>.1:
        z=nrm(e-h0);x=nrm(T_-z*T_.dot(z));P.append(box('c',V((h0+e)/2),(.46,.24,L+.24),'wire_clip',.04,Matrix((V(x),V(np.cross(z,x)),V(z))).transposed(),1))
    P.append(lathe('c',[(0,-.75),(.14,-.72),(.3,-.42),(.31,-.3),(.2,-.26),(.2,0),(.6,0),(.62,.05),(.56,.12),(.3,.2),(.27,.28),(0,.28)],V(foot),V(nm),'wire_clip',12));return join('c',P),c,T_,2*float(R.mean()),float(L)
def run(D,out,anch,extra=None,prefix='bay',src='estimate',keep=None):
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    mat('wire_clip',(38,39,41),.45);mat('wire_rubber',(30,31,33),.62);mat('loom',(36,36,38),.55);mat('tapeblk',(24,24,26),.75)
    objs={};ST=[];Q={};r3=lambda v:[round(float(q),3) for q in v];J={}
    for n,L in D['wires'].items():
        P=[]
        for i,s in enumerate(L):
            p=np.array(s['pts'],float);Q[(n,i)]=p;ST.append((n,p,s['od']/2,cKDTree(p)));P.append(wire(n,p,s['od']/2,s['color']))
            for e,k in((0,'a'),(1,'b')):
                E=s[k];q=p if e==0 else p[::-1];t=nrm(q[0]-q[2])
                if E.startswith('splice:'):
                    m=np.searchsorted(seglen(q),s.get('splice_len',1.9));h=q[:m+1];u=nrm(h[1]-h[0]);h=np.r_[[h[0]-u*.7,h[0]-u*.3],h];host=next(((a,b) for a,b in Q if a==E[7:].split('#')[0] and np.linalg.norm(Q[(a,b)]-q[0],axis=1).min()<.1),None);hr=D['wires'][host[0]][host[1]]['od']/2 if host else s['od']/2
                    P.append(hose(n,h,max(hr,s['od']/2)+s['od']*.3+.05,'tapeblk',10,tol=.01));J[f'{prefix}.{n}.{i}.{k}']={'a':E[7:].split('#')[0],'b':n,'type':'weld','at':r3(q[0]),'dir':r3(t),'size':round(s['od'],2),'src':src,'by':'weld'}
                else:
                    a=E.split(':')[0]
                    if a in('handover','grommet'):continue
                    J[f'{prefix}.{n}.{i}.{k}']={'a':a,'b':n,'type':'plug','at':r3(q[0]),'dir':r3(-t),'size':round(s['od'],2),'src':src,'by':'itself'}
        objs[n]=join(n,P)
    LM={}
    for n,L in D['looms'].items():
        LM[n]=[]
        for g in L:p=Q[(g['guide'][0],g['guide'][1])];LM[n].append(Loom(p,place(p,g['from']),place(p,g['to']),ST,g.get('link',.4),g.get('only'),g.get('tuck',(0,0)),g.get('pad',0),g.get('style','tape')))
        objs[n]=join(n,[l.mesh(n) for l in LM[n]]);got={}
        for l in LM[n]:
            for i,s in enumerate(l.sets):
                for w in s:got.setdefault(w,(l.c[i],l.T[i],float(l.R[i].mean())))
        for w,(c,t,r) in sorted(got.items()):J[f'{prefix}.{n}.on.{w}']={'a':w,'b':n,'type':'rest','at':r3(c),'dir':r3(t),'size':round(2*r,2),'src':src,'by':'rests'}
    for n,L in D.get('clips',{}).items():
        P=[]
        for i,c in enumerate(L):
            l=LM[c['loom'][0]][c['loom'][1]];s=place(l.c,c['at']);s=min(max(s,.5),l.len-.5);o,ce,t,d,leg=clip_mesh(l,s,c['foot'],c['normal']);P.append(o);c['leg']=round(leg,2)
            J[f'{prefix}.{n}.{i+1}.hole']={'a':c['body'],'b':n,'type':'plug','at':r3(c['foot']),'dir':r3(c['normal']),'size':c.get('hole',.62),'src':src,'by':'itself'};J[f'{prefix}.{n}.{i+1}.strap']={'a':n,'b':c['loom'][0],'type':'clamp','at':r3(ce),'dir':r3(t),'size':round(d,2),'src':src,'by':'itself'}
        objs[n]=join(n,P)
    if extra:
        o,j=extra(LM);objs.update(o);J.update(j)
    tot=0;cnt={};M={}
    for n,o in objs.items():
        if not o.data.uv_layers:cubeuv(o)
        o.name=n;o.data.name=n;o.data.calc_loop_triangles();cnt[n]=len(o.data.loop_triangles);tot+=cnt[n];v=np.array([x.co[:] for x in o.data.vertices]);assert np.isfinite(v).all(),n;M[n]=(v,np.array([t.vertices[:] for t in o.data.loop_triangles]))
    bpy.data.libraries.write(out,set(objs.values()),fake_user=True);json.dump(J,open(anch,'w'),indent=1);print({k:v for k,v in cnt.items() if v>1500});print('TRIANGLES',tot,'objects',len(objs),'joints',len(J));return objs,LM,M
if __name__=='__main__':run(json.load(open(sys.argv[1])),sys.argv[2],sys.argv[3],prefix=sys.argv[4] if len(sys.argv)>4 else 'bay')
