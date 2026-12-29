"""quick depth-sorted pictures without a renderer: orthographic numpy z-buffer"""
import numpy as np,pickle
from PIL import Image,ImageDraw
def raster(parts,ax,center,width,res=(1000,800),near=None,grid=True):
    """parts: list (v,t,color); ax: (right,up) unit vectors, view looks along -cross(right,up)... d = right x up points to the viewer"""
    r,u=np.array(ax[0],float),np.array(ax[1],float);r/=np.linalg.norm(r);u=u-r*u.dot(r);u/=np.linalg.norm(u);d=np.cross(r,u);W,H=res;s=W/width;Z=np.full((H,W),-1e9);C=np.full((H,W,3),255,float);c=np.array(center,float);L=(d+.5*u-.4*r);L/=np.linalg.norm(L)
    for v,t,col in parts:
        if not len(t):continue
        q=np.asarray(v,float)-c;X=q@r*s+W/2;Y=H/2-q@u*s;D=q@d;t=np.asarray(t)
        tx,ty,td=X[t],Y[t],D[t];k=(tx.max(1)>0)&(tx.min(1)<W)&(ty.max(1)>0)&(ty.min(1)<H)
        if near is not None:k&=td.max(1)<near
        t=t[k];tx,ty,td=tx[k],ty[k],td[k];V=np.asarray(v,float)[t];n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);n/=np.maximum(1e-9,np.linalg.norm(n,axis=1))[:,None];sh=.45+.55*np.abs(n@L)
        col=np.asarray(col,float)
        for i in range(len(t)):
            x0,x1=max(0,int(tx[i].min())),min(W-1,int(tx[i].max())+1);y0,y1=max(0,int(ty[i].min())),min(H-1,int(ty[i].max())+1)
            if x1<x0 or y1<y0:continue
            a=(tx[i,1]-tx[i,0])*(ty[i,2]-ty[i,0])-(tx[i,2]-tx[i,0])*(ty[i,1]-ty[i,0])
            if abs(a)<1e-9:continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
            w1=((gx-tx[i,0])*(ty[i,2]-ty[i,0])-(tx[i,2]-tx[i,0])*(gy-ty[i,0]))/a;w2=((tx[i,1]-tx[i,0])*(gy-ty[i,0])-(gx-tx[i,0])*(ty[i,1]-ty[i,0]))/a;m=(w1>=-.001)&(w2>=-.001)&(w1+w2<=1.001)
            if not m.any():continue
            z=td[i,0]+w1*(td[i,1]-td[i,0])+w2*(td[i,2]-td[i,0]);zz=Z[y0:y1+1,x0:x1+1];m&=z>zz
            zz[m]=z[m];C[y0:y1+1,x0:x1+1][m]=col*sh[i]
    I=Image.fromarray(C.clip(0,255).astype('uint8'))
    if grid:
        dr=ImageDraw.Draw(I);nm='xyz'
        for a,(vv,W_) in enumerate(((r,W),(u,H))):
            k=np.abs(vv).argmax()
            if abs(vv[k])<.98:continue
            lo,hi=c[k]-W_/2/s,c[k]+W_/2/s;st=1 if width<25 else 5
            for q in np.arange(np.ceil(lo/st)*st,hi,st):
                p=(q-c[k])*vv[k]*s+W_/2
                if a==0:dr.line([(p,0),(p,6 if q%(5*st) else 14)],fill=(0,0,0));(q%(5*st)==0) and dr.text((p+2,2),f'{nm[k]}{q:g}',fill=(200,0,0))
                else:p=H-p;dr.line([(0,p),(6 if q%(5*st) else 14,p)],fill=(0,0,0));(q%(5*st)==0) and dr.text((16,p-5),f'{nm[k]}{q:g}',fill=(200,0,0))
    return I
VIEW={'bot':((1,0,0),(0,-1,0)),'top':((1,0,0),(0,1,0)),'front':((1,0,0),(0,0,1)),'rear':((-1,0,0),(0,0,1)),'left':((0,1,0),(0,0,1)),'right':((0,-1,0),(0,0,1))}
def col(n):
    if n.startswith('P_'):return(205,205,210)
    h=abs(hash(n))%997;g=np.random.default_rng(sum(map(ord,n))*7+len(n));return 110+g.random(3)*120
