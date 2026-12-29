"""cross sections of neighbours + ours: sec(axis, values, window(u0,u1,w0,w1))"""
import sys;sys.path.insert(0,'/root/pl/z4/r3')
from v import *
from PIL import ImageDraw as D_
def cutseg(v,t,ax,q):
    c=v[t];s=c[:,:,ax]-q;m=(s.min(1)<0)&(s.max(1)>=0);c,s=c[m],s[m];o=[]
    for tri,a in zip(c,s):
        P=[]
        for i,j in((0,1),(1,2),(2,0)):
            if (a[i]<0)!=(a[j]<0):P.append(tri[i]+(tri[j]-tri[i])*a[i]/(a[i]-a[j]))
        if len(P)==2:o.append(P)
    return np.array(o)
def sec(f,ax,vals,win,cols=2,S=None,extra=None,skip=(),pts=None):
    u0,u1,w0,w1=win;S=S or 900/(u1-u0);W,H=int((u1-u0)*S),int((w1-w0)*S);R=-(-len(vals)//cols);I=Image.new('RGB',(W*cols,H*R),'white');d=ImageDraw.Draw(I);k=[(1,2),(0,2),(0,1)][ax]
    A=[(n,q[0],q[1],col(n)*.75) for n,q in N.items() if not n.startswith(tuple(skip))]
    for g in('parts','wires'):
        p=f'/root/pl/z4/r3/w/{g}.pkl'
        if os.path.exists(p):A+=[('*'+n,np.asarray(q[0]),np.asarray(q[1]),(230,0,0) if g=='parts' else (0,0,230)) for n,q in pickle.load(open(p,'rb')).items()]
    for i,q in enumerate(vals):
        ox,oy=i%cols*W,i//cols*H;T=lambda p:(ox+(p[k[0]]-u0)*S,oy+H-(p[k[1]]-w0)*S);seen=set()
        for n,v,t,c in A:
            if v[:,ax].min()>q or v[:,ax].max()<q:continue
            s=cutseg(v,t,ax,q)
            if not len(s):continue
            m=((s[:,:,k[0]].max(1)>u0)&(s[:,:,k[0]].min(1)<u1)&(s[:,:,k[1]].max(1)>w0)&(s[:,:,k[1]].min(1)<w1));s=s[m]
            for a in s:
                e=(T(a[0]),T(a[1]))
                if all(ox<=z[0]<ox+W and oy<=z[1]<oy+H for z in e):d.line(e,fill=tuple(int(x) for x in c),width=2)
            if len(s):p=s.mean(1)[len(s)//2];z=T(p);d.text((min(max(z[0],ox+20),ox+W-110),min(max(z[1],oy),oy+H-12)),n,fill=tuple(int(x*.7) for x in c))
        st=5 if u1-u0>25 else 1
        for z in np.arange(np.ceil(u0/st)*st,u1,st):x=ox+(z-u0)*S;d.line([(x,oy+H-6),(x,oy+H)],fill=0);d.text((x,oy+H-18),f'{z:g}',fill=(120,0,0))
        for z in np.arange(np.ceil(w0/st)*st,w1,st):y=oy+H-(z-w0)*S;d.line([(ox,y),(ox+6,y)],fill=0);d.text((ox+8,y-5),f'{z:g}',fill=(120,0,0))
        d.rectangle([ox,oy,ox+W-1,oy+H-1],outline=0);d.text((ox+W/2,oy+2),f'{"xyz"[ax]}={q}',fill=(200,0,0))
    I.save(f'/root/pl/z4/r3/w/{f}.png');print(I.size)
