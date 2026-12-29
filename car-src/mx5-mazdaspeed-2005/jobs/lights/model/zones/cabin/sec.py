"""sections: python3 sec.py out.png  axis=val:u0,u1,v0,v1 ... (mine drawn thick)"""
import sys,pickle,numpy as np
from PIL import Image,ImageDraw
N=pickle.load(open('/root/pl/z4/r4/w/nb.pkl','rb'))
try:MI=pickle.load(open('/root/pl/z4/r4/w/mine.pkl','rb'))
except:MI={}
def sec(ax,val,box,W=900):
    u0,u1,v0,v1=box;s=W/(u1-u0);H=int((v1-v0)*s);I=Image.new('RGB',(W,H),'white');D=ImageDraw.Draw(I);a=[i for i in range(3) if i!=ax]
    f=lambda p:((p[0]-u0)*s,H-(p[1]-v0)*s)
    for g in range(int(u0),int(u1)+1):
        if g%5==0:D.line([f((g,v0)),f((g,v1))],fill=(225,225,225) if g%10 else (190,190,190));D.text((f((g,0))[0]+1,H-11),str(g),fill=(120,120,120))
    for g in range(int(v0),int(v1)+1):
        if g%5==0:D.line([f((u0,g)),f((u1,g))],fill=(225,225,225) if g%10 else (190,190,190));D.text((1,f((0,g))[1]),str(g),fill=(120,120,120))
    L=[]
    for k,(n,q) in enumerate(list(N.items())+[('+'+n,q) for n,q in MI.items()]):
        if n in('pedal_harness',):continue
        v,t=q[0],q[1];x=v[t][:,:,ax]-val;m=(x.min(1)<0)&(x.max(1)>0);T=v[t[m]];X=x[m]
        if not len(T):continue
        c=tuple(int(z) for z in np.random.default_rng(sum(map(ord,n))).integers(0,190,3));P=[]
        for tr,d in zip(T,X):
            p=[]
            for i,j in((0,1),(1,2),(2,0)):
                if d[i]*d[j]<0:w=d[i]/(d[i]-d[j]);p.append((tr[i]+(tr[j]-tr[i])*w)[a])
            if len(p)==2:D.line([f(p[0]),f(p[1])],fill=c if n[0]!='+' else (255,90,0),width=2);P+=p
        if P:
            P=np.array(P);P=P[(P[:,0]>u0)&(P[:,0]<u1)&(P[:,1]>v0)&(P[:,1]<v1)]
            if len(P):L.append((f(P[len(P)//2]),n,c))
    for p,n,c in L:D.text(p,n.replace('cluster','cl').replace('pedal','pd'),fill=c)
    D.text((W//2,2),'xyz'[ax]+'='+str(val),fill=(255,0,0));return I
ims=[]
for a in sys.argv[2:]:
    h,b=a.split(':');ax,val=h.split('=');ims.append(sec('xyz'.index(ax),float(val),list(map(float,b.split(',')))))
W=max(i.width for i in ims)*2;y=0;rows=[ims[i:i+2] for i in range(0,len(ims),2)];o=Image.new('RGB',(W,sum(max(i.height for i in r) for r in rows)),'white')
for r in rows:
    for k,i in enumerate(r):o.paste(i,(k*W//2,y))
    y+=max(i.height for i in r)
o.save(sys.argv[1])
