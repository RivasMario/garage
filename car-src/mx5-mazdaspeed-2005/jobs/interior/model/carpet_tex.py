"""Tileable textures for the carpet group, drawn from random fibres (no photo material)."""
import numpy as np,os
from PIL import Image
from scipy.ndimage import gaussian_filter
def nrm(h,k):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,1,0)-np.roll(h,-1,0))*k;n=np.stack([-gx,-gy,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);return Image.fromarray(((n*.5+.5)*255).astype('uint8'))
def noise(N,s,r):q=gaussian_filter(r.normal(size=(N,N)),s,mode='wrap');return q/q.std()
def fibres(N,n,L,r,curl=.5):
    """short bent fibres: height, brightness of the uppermost one"""
    H=np.zeros((N,N));B=np.zeros((N,N));m=int(L*1.6);a=r.uniform(0,6.28,n);p=r.uniform(0,N,(n,2));c=r.normal(0,curl,n)/m;br=r.normal(0,1,n);top=r.uniform(.35,1,n)
    for i in range(m):
        t=i/m;hh=top*(.35+.65*np.sin(np.pi*(.15+.8*t)))
        for ox,oy,w in((0,0,1),(1,0,.86),(0,1,.86)):
            x=(p[:,0].astype(int)+ox)%N;y=(p[:,1].astype(int)+oy)%N;v=hh*w;o=np.argsort(v);x,y,v,b=x[o],y[o],v[o],br[o];k=v>H[y,x];H[y[k],x[k]]=v[k];B[y[k],x[k]]=b[k]
        p[:,0]+=np.cos(a)*.7;p[:,1]+=np.sin(a)*.7;a+=c
    return H,B
def col(b,g):return Image.fromarray(np.clip(np.stack([b*c for c in g],2),0,255).astype('uint8'))
def make(T):
    if os.path.exists(T+'carpet_red_n.png') and os.path.getmtime(T+'carpet_red_n.png')>os.path.getmtime(__file__):return
    r=np.random.RandomState(7);N=1024
    H,B=fibres(N,150000,13,r,1.6);tuft=noise(N,5,r);H2=gaussian_filter(H,.7,mode='wrap')+.10*tuft
    b=36*(.30+.95*H)*(1+.24*B)*(1+.08*tuft);w=(r.rand(N,N)>.99985);b+=gaussian_filter(w*1.,.8,mode='wrap')*200
    col(b,(1,1.0,1.03)).save(T+'carpet_pile_c.png');nrm(H2,2.6).save(T+'carpet_pile_n.png')
    # mat: flatter needled cloth, a little lighter
    H,B=fibres(N,130000,17,r,1.0);t=noise(N,7,r);H2=gaussian_filter(H,.8,mode='wrap')+.07*t;b=38*(.40+.80*H)*(1+.20*B)*(1+.06*t)
    col(b,(.985,1.0,.99)).save(T+'carpet_mat_c.png');nrm(H2,2).save(T+'carpet_mat_n.png')
    # binding: slanted overlock thread
    n=256;u,v=np.meshgrid(np.arange(n)/n,np.arange(n)/n);h=np.abs(np.sin(np.pi*(v*6+u)))**.7+.12*np.sin(2*np.pi*(u*24-v*8));b=54*(.5+.5*h)*(1+.06*noise(n,1,r));col(b,(1,1,1.03)).save(T+'carpet_bind_c.png');nrm(h,6).save(T+'carpet_bind_n.png')
    n=512;u,v=np.meshgrid(np.arange(n)/n,np.arange(n)/n);wv=.04*noise(n,14,r);h=np.abs(np.sin(np.pi*(u*40+v*8+wv*3)))**.6*(.8+.2*np.sin(2*np.pi*(v*9+np.floor(u*40+v*8)*.37)));b=(.62+.38*h)*(1+.05*noise(n,1,r))
    col(b,(196,24,34)).save(T+'carpet_red_c.png');nrm(h,3).save(T+'carpet_red_n.png')
