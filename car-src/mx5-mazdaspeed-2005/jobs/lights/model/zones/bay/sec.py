import sys;sys.path.insert(0,'/root/pl/z4/f1')
from pic import *
N=pickle.load(open('/root/pl/z4/f1/w/nb.pkl','rb'))
def sec(a,val,xl,yl,s=16,extra={},hide=()):
    o=[k for k in(0,1,2) if k!=a];W=int(abs(xl[1]-xl[0])*s);H=int(abs(yl[1]-yl[0])*s);I=Image.new('RGB',(W+26,H+24),(255,255,255));D=ImageDraw.Draw(I)
    f=lambda p:(26+(p[0]-xl[0])/(xl[1]-xl[0])*W,H-(p[1]-yl[0])/(yl[1]-yl[0])*H+12)
    for q in range(int(np.ceil(min(xl))),int(max(xl))+1):
        if q%5==0:x=f((q,yl[0]))[0];D.line([(x,12),(x,H+12)],fill=(225,225,225));D.text((x-6,H+12),str(q),fill=(0,0,0))
    for q in range(int(np.ceil(min(yl))),int(max(yl))+1):
        if q%5==0:y=f((xl[0],q))[1];D.line([(26,y),(W+26,y)],fill=(225,225,225));D.text((1,y-5),str(q),fill=(0,0,0))
    lab=[]
    for n,(v,t) in {**N,**extra}.items():
        if n.startswith(tuple(hide)+('~',)):continue
        c=v[t];lo=c.min(1);hi=c.max(1)
        k=(lo[:,a]<=val)&(hi[:,a]>=val)&(hi[:,o[0]]>min(xl))&(lo[:,o[0]]<max(xl))&(hi[:,o[1]]>min(yl))&(lo[:,o[1]]<max(yl))
        if not k.any():continue
        S=[]
        for q in c[k]:
            P=[]
            for i in range(3):
                p,r=q[i],q[(i+1)%3]
                if (p[a]-val)*(r[a]-val)<0:w=(val-p[a])/(r[a]-p[a]);P.append((p+(r-p)*w)[o])
            if len(P)==2:S.append(P)
        if not S:continue
        cc=tuple(int(x*.7) for x in col(n)) if n[:2]!='P_' else (0,0,0)
        for p,r in S:D.line([f(p),f(r)],fill=cc,width=1 if n[0]!='+' else 2)
        S=np.array(S).reshape(-1,2);k=(S[:,0]>min(xl)+.5)&(S[:,0]<max(xl)-3)&(S[:,1]>min(yl)+.5)&(S[:,1]<max(yl)-.5)
        if k.any():lab.append((S[k][len(S[k])//2],n,cc))
    for m,n,cc in lab:D.text(f(m),n[:20],fill=cc)
    D.text((W//2,0),f'{"xyz"[a]}={val}',fill=(200,0,0));return I
def sheet(f,L,cols=3,s=16,extra={},hide=()):
    I=[sec(*l,s=s,extra=extra,hide=hide) for l in L];w,h=max(i.width for i in I),max(i.height for i in I);S=Image.new('RGB',(w*cols,h*-(-len(I)//cols)),(255,255,255))
    for i,q in enumerate(I):S.paste(q,(i%cols*w,i//cols*h))
    S.save(f'/root/pl/z4/f1/w/{f}.png')
