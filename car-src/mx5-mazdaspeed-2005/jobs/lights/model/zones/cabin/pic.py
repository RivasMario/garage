"""quick software view: python3 pic.py out.png az el cx cy cz size  names-regex[:r,g,b] ..."""
import sys,pickle,re,numpy as np
from PIL import Image
def view(out,az,el,c,size,sets,W=1000,H=800,clip=None):
    a,e=np.radians(az),np.radians(el);f=-np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]);r=np.array([-np.sin(a),np.cos(a),0]);u=np.cross(r,f)
    # az = direction from which we look (0 = from +x)
    S=W/size;Z=np.full((H,W),1e9);I=np.full((H,W,3),255.);L=np.array([.35,.3,.88]);L=L-0;L/=np.linalg.norm(L)
    for v,t,col in sets:
        p=v-np.array(c);x=p@r*S+W/2;y=H/2-p@u*S;d=p@f;T=t
        n=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]);n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True));sh=.45+.35*np.abs(n@L)+.2*np.abs(n@f)
        X=x[T];Y=y[T];D=d[T];ok=(X.max(1)>0)&(X.min(1)<W)&(Y.max(1)>0)&(Y.min(1)<H)
        if clip is not None:ok&=(D.min(1)>clip[0])&(D.max(1)<clip[1])
        cc=np.asarray(col,float)
        for i in np.where(ok)[0]:
            a0=max(0,int(X[i].min()));a1=min(W-1,int(X[i].max())+1);b0=max(0,int(Y[i].min()));b1=min(H-1,int(Y[i].max())+1)
            if a1<a0 or b1<b0:continue
            gx,gy=np.meshgrid(np.arange(a0,a1+1)+.0,np.arange(b0,b1+1)+.0);x0,x1,x2=X[i];y0,y1,y2=Y[i];de=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(de)<1e-9:continue
            l0=((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/de;l1=((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/de;l2=1-l0-l1;m=(l0>=-.001)&(l1>=-.001)&(l2>=-.001)
            if not m.any():continue
            z=l0*D[i,0]+l1*D[i,1]+l2*D[i,2];q=Z[b0:b1+1,a0:a1+1];m&=z<q
            q[m]=z[m];I[b0:b1+1,a0:a1+1][m]=(cc if cc.ndim==1 else cc[i])*sh[i]
    Image.fromarray(np.clip(I,0,255).astype('uint8')).save(out)
PAL=[(200,200,205),(180,200,230),(230,200,170),(190,220,180),(225,190,210),(220,215,160)]
if __name__=='__main__':
    o,az,el,cx,cy,cz,sz=sys.argv[1],*map(float,sys.argv[2:8]);N=pickle.load(open('/root/pl/z4/r4/w/nb.pkl','rb'));S=[];k=0
    for a in sys.argv[8:]:
        if a.startswith('mine'):
            for n,q in pickle.load(open('/root/pl/z4/r4/w/mine.pkl','rb')).items():
                if re.search(a[5:] or '.',n):S.append((q[0],q[1],np.array([np.array(c[:3])**.4545*255 for c in q[2]]) if len(q)>2 else (240,120,40)))
            continue
        a,_,c=a.partition(':')
        for n,(v,t) in N.items():
            if re.fullmatch(a,n):S.append((v,t,tuple(map(int,c.split(','))) if c else PAL[k%6]));k+=1
    view(o,az,el,(cx,cy,cz),sz,S)
