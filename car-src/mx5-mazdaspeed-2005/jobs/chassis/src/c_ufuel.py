"""Fuel feed pipe and vapor pipe under the floor with their shared clips, and the vapor hose at the toe board (manual 445172214 for the routing, 260333549 for the hose with a branch at the filter; the rest is estimated from the space under the car).
Everything is drawn at its final place. WAY_FUEL, WAY_VAPOR: corners of the middle lines with bend radius; CLIPS: pads and pipe middles."""
from ch import *
import json
c=csg;A_=lambda *p:np.array(p,float);U_=lambda v:np.array(v,float)/np.linalg.norm(v)
mat('ufuel_tube',(92,98,92),.4,.55,'cast',.03,uvs=.25,coat=.3);mat('ufuel_vap',(58,61,64),.42,.5,'cast',.03,uvs=.25,coat=.3);mat('ufuel_clip',(33,34,36),.5,0,'rubber',.18,uvs=.3);mat('ufuel_strap',(176,172,150),.36,.85,'cast',.08,uvs=.3)
R=.4;RB=.24                                                              # pipe radii: fuel and vapor, brake (made by c_ubrake)
# ---------------- toe board: front face through (y 52, z -34.7), normal N, downhill S. B(x,s,d): s cm down the slope, d in front of it
N_=A_(0,-.856,-.517);S_=A_(0,.517,-.856);O_=A_(0,52.0,-34.7);B=lambda x,s,d:A_(x,0,0)+O_+S_*s+N_*d
FZ=-55.0;WX=-24.95                                                       # underside of the floor; inboard face of the tunnel wall
# ---------------- ends in the bay
def bay(i,k):return np.array([l for l in json.load(open(f'{WORK}/sys_vacuum_fuel.json')) if l['id']==i][0]['path'],float)[::1 if k else -1]
_f=c.spline(bay('fuel_feed_hose_rear',0),12);FP=_f[-1];FO=U_(_f[-1]-_f[-2])                 # lower end of the plastic hose and its direction; the connector's mouth is .35 further
_v=c.spline(bay('canister_vapor_pipe',1),40);VY=52.0;k=int(np.argmax(_v[:,1]>=VY));_v=np.vstack([_v[:k],_v[k-1]+(_v[k]-_v[k-1])*(VY-_v[k-1][1])/(_v[k][1]-_v[k-1][1])]);VP=_v[-1];VO=U_(_v[-1]-_v[-2])      # the bay's vapor pipe, cut at y 52 in front of the toe board
# ---------------- rear ends
YN=[A_(-30.0,198.4,-36.6),A_(-30.0,198.4,-38.9)];YZ=(YN[0][2]+YN[1][2])/2;VE=A_(-22.6,184.5,-41.0);SP=1.7        # where the two connectors stop, end of the vapor pipe, length of the spigots
# ---------------- clips: pad (thread), n off the pad, u along the row, v along the pipes, height of the pipes, (u, radius) of brake, fuel, vapor
FX=-22.46;CX={'toe':(-25.0,FX,-20.0),'floor':(-23.6,FX,-19.3)};TZ=(-48.0,-49.5,-51.3);TX=-23.7;TY=(100.0,128.0,156.0)
rad=(RB,R,R);X_=A_(1,0,0);sT=(59.5-52.0)/.517
CLIPS=[dict(n='toe',p=B(-23.5,sT,0),N=N_,u=X_,h=1.0,row=[(x+23.5,r) for x,r in zip(CX['toe'],rad)],a='body'),dict(n='floor',p=A_(-21.5,72.0,FZ),N=A_(0,0,-1),u=X_,h=1.1,row=[(x+21.5,r) for x,r in zip(CX['floor'],rad)],a='body')]
CLIPS+=[dict(n=f'tunnel_{i+1}',p=A_(WX,y,-46.5),N=X_,u=A_(0,0,-1),h=TX-WX,row=[(-46.5-z,r) for z,r in zip(TZ,rad)],a='rear_floor') for i,y in enumerate(TY)]
yF=O_[1]+S_[1]*((-34.7-.517-(FZ-1.1))/.856)-.856                          # y where the line 1.0 in front of the toe board meets the line under the floor
WAY_FUEL=[(FP+FO*.5,0),(tuple(B(-29.55,7.26,3.0)),1.75),(tuple(B(-29.4,9.25,2.85)),1.75),(tuple(B(-26.6,10.25,1.0)),1.75),(tuple(B(FX,10.25,1.0)),1.75),((FX,yF,-56.1),2.4),((FX,85.2,-56.1),6.0),((FX,94.5,TZ[1]),4.0),((TX,98.0,TZ[1]),4.0),
  ((TX,159.0,TZ[1]),8.0),((-22.6,166.0,TZ[1]),8.0),((-22.6,173.46,TZ[1]),3.0),((-22.6,177.4,-45.9),8.0),((TX-.03,181.2,-41.8),6.0),((TX,185.0,YZ),1.9),((TX,198.4,YZ),1.8),((-26.4,198.4,YZ),0)]
sV=8.9;RH=2.08;pV=B(-34.4,0,1.47);tV=(VP-pV)@N_/-(VO@N_);C1=VP+VO*tV
WAY_VAPOR=[(VP,0),(tuple(C1),RH),(tuple(B(-30.3,sV,.85)),2.0),(tuple(B(-20.0,sV,.85)),1.75),(tuple(B(-20.0,12.6,1.0)),8.0),((-20.0,yF,-56.1),2.4),((-19.3,68.6,-56.1),8.0),((-19.3,87.0,-56.1),6.0),((TX,97.0,TZ[2]),6.0),
  ((TX,159.0,TZ[2]),8.0),((-21.3,166.5,TZ[2]),8.0),((-21.3,170.35,TZ[2]),4.0),((-21.3,177.6,-45.5),6.0),((-22.6,181.75,-41.0),1.7),(tuple(VE),0)]
def way(W,step=6.0,da=8):
    """corners with bend radii -> points and exact directions of the middle line"""
    P=[A_(*p) for p,_ in W];o=[(P[0],U_(P[1]-P[0]))]
    for i in range(1,len(P)-1):
        a=U_(P[i]-P[i-1]);b=U_(P[i+1]-P[i]);t=math.acos(np.clip(a@b,-1,1));r=W[i][1]
        if t<1e-3:continue
        L=r*math.tan(t/2);q=P[i]-a*L
        if (q-o[-1][0])@a<-1e-6:print('BEND TOO WIDE at corner',i,P[i].round(2),'short by',round(float(-(q-o[-1][0])@a),2))
        e=U_(b-a*(a@b));m_=max(2,int(math.degrees(t)/da+1))
        for k in range(1,1+int(np.linalg.norm(q-o[-1][0])/step)):o.append((o[-1][0]+a*step,a))
        for w in np.linspace(0,t,m_+1):o.append((q+a*r*math.sin(w)+e*r*(1-math.cos(w)),a*math.cos(w)+e*math.sin(w)))
    a=U_(P[-1]-P[-2])
    for k in range(1,1+int(np.linalg.norm(P[-1]-o[-1][0])/step)):o.append((o[-1][0]+a*step,a))
    o.append((P[-1],a));o=[o[0]]+[q for p,q in zip(o,o[1:]) if np.linalg.norm(q[0]-p[0])>1e-3];return np.array([q[0] for q in o]),np.array([q[1] for q in o])
def tubeof(P,T,r,n=22):
    x=c.basis(T[0])[:,0];a=np.arange(n)*2*math.pi/n;G=[]
    for p,t in zip(P,T):x=x-t*(x@t);x/=np.linalg.norm(x);G.append(p+r*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*np.cross(t,x)))
    return c.loft(G)
FW,FT_=way(WAY_FUEL);VW_all,VT_all=way(WAY_VAPOR)
bead=lambda p,d,r,h=.07,w=.17:c.rev([(0,-w),(r-.01,-w),(r+h*.8,-w*.45),(r+h,0),(r+h*.8,w*.45),(r-.01,w),(0,w)],p,d,18)
# ================ fuel pipe: spigot for the bay hose's connector, pipe, Y with two spigots at the rear
spig=c.rev([(0,-.9),(.24,-.9),(.28,-.82),(.28,0),(.4,.12),(.4,.35),(.54,.36),(.56,.42),(.54,.49),(.4,.52),(0,.52)],FP,FO,20)
br=[]
for q in YN:
    s=1 if q[2]>YZ else -1;w=[(( -25.9,198.4,YZ),0),((-26.9,198.4,YZ),1.6),((-26.9-1.15/math.tan(math.radians(50)),198.4,q[2]),1.6),((q[0]-SP+.3,198.4,q[2]),0)];p,t=way(w,2.0);br.append(tubeof(p,t,R))
    br+=[c.rev([(0,-.3),(R,-.3),(R,.15),(R-.07,.3),(0,.3)],q-(SP-.3,0,0),(-1,0,0),18),c.rev([(0,0),(.4,0),(.54,.02),(.56,.08),(.54,.14),(.4,.16),(0,.16)],q,(1,0,0),20)]       # chamfered end, bead the connector stops at
web=c.hull(*[c.rod((x,198.4-.13,z),(x,198.4+.13,z),.12,10) for x,z in((-26.6,YZ),(-27.9,YZ+.85),(-27.9,YZ-.85))])                       # brazed web in the fork
slv=c.rev([(0,-.5),(.5,-.5),(.54,-.42),(.54,.42),(.5,.5),(0,.5)],(-26.15,198.4,YZ),(1,0,0),20)
fuel=c.cut(c.union([spig,tubeof(FW,FT_,R)]+br+[web,slv]),[c.rod(FP-FO*1.2,FP+FO*.1,.2,12)]+[c.rod(q-(SP+.5,0,0),q-(SP-1.2,0,0),.3,14) for q in YN])
make=lambda n,g,mt,tol=.003:c.make(n,g.simplify(tol),mt,bpy.context.scene.collection,MATS,40)
make('underbody_fuel_pipe',fuel,'ufuel_tube')
# ================ vapor hose over both pipe ends, vapor pipe from there
OV=1.9;hs=1.64+1.0                                                       # the hose covers 1.9 of each pipe
sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(VW_all,axis=0),axis=1))];C2=A_(*WAY_VAPOR[2][0]);iB=int(np.argmin([np.linalg.norm(p-(C1+U_(C2-C1)*RH*math.tan(math.acos(np.clip(VO@U_(C2-C1),-1,1))/2))) for p in VW_all]))    # end of the hose's bend
SV=VW_all[iB];TV=VT_all[iB];SV=SV+TV*.12;HE=SV+TV*OV                       # start of our pipe, end of the hose
bk=_v[::-1];sb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(bk,axis=0),axis=1))];HB=[A_(*[np.interp(t,sb,bk[:,j]) for j in range(3)]) for t in(OV,OV*.66,OV*.33)]     # along the bay's pipe
hp_=np.vstack(HB+[VW_all[:iB+1],[SV,(SV+HE)/2,HE]]);ht=np.gradient(hp_,axis=0);ht/=np.linalg.norm(ht,axis=1)[:,None];ht[-3:]=TV;ht[3:iB+4]=VT_all[:iB+1]
HR=.7;ex=lambda P,T,e:(np.vstack([P[0]-T[0]*e,P[1:-1],P[-1]+T[-1]*e]),T)
hose=tubeof(hp_,ht,HR,22)-tubeof(*ex(hp_,ht,.3),R,18)
make('underbody_vapor_hose',hose,'rubbersh')
VW=np.vstack([SV,HE,VW_all[iB+1:][[(p-HE)@TV>.05 for p in VW_all[iB+1:]]]]);VT=np.vstack([TV,TV,VT_all[iB+1:][[(p-HE)@TV>.05 for p in VW_all[iB+1:]]]])
vap=c.cut(c.union([tubeof(VW,VT,R),bead(SV+TV*.6,TV,R,.05),bead(VE-A_(0,.7,0),(0,1,0),R,.07)]),[c.rod(SV-TV,SV+TV*1.2,.3,14),c.rod(VE-A_(0,1.3,0),VE+A_(0,1,0),.3,14)])
make('underbody_vapor_pipe',vap,'ufuel_vap')
def band(p,ax,r,ref,w=.8):
    """small worm clamp, as on the tank's hoses"""
    ax=U_(ax);R_=c.basis(ax,ref);h=w/2;q=.62;M_=c.M
    b=c.cs([(r-.02,-h),(r+.09,-h),(r+.107,-h+.08),(r+.08,-h+.16),(r+.08,h-.16),(r+.107,h-.08),(r+.09,h),(r-.02,h)]).revolve(24)
    ho_=c.hull(M_.cube((.62*q,1.5*q,w*1.02),True).translate((r+.36*q,0,0)),M_.cube((.1,1.9*q,w*.9),True).translate((r+.08,0,0)))
    s=c.union([c.rod((r+.38*q,-.9*q,0),(r+.38*q,1.15*q,0),.27*q,12),c.rod((r+.38*q,1.1*q,0),(r+.38*q,1.6*q,0),.42*q,6)])-M_.cube((.06,.3,1),True).translate((r+.38*q,1.62*q,0))
    tail=c.hull(M_.cube((.08,.2,w*.7),True).translate((r+.1,-.9*q,0)),M_.cube((.08,.1,w*.7),True).translate((r+.22,-1.7*q,0)))
    return c.union([b,ho_,s,tail]).transform(np.c_[R_,A_(*p)])
KB=(HB[1]+HB[0])/2;KA=SV+TV*1.2;CK=[(KB,U_(HB[1]-HB[0]),-S_*.6+N_),(KA,TV,N_+A_(.0,0,0))]
make('underbody_vapor_hose_clamps',c.union([band(p,a,HR,r) for p,a,r in CK]),'clamp')
# ================ clips: plastic block with rubber lined cradles, open on the pipes' side, closed by one steel strap that hooks over both ends; one flange bolt through strap and block into the pad
M_=c.M;W2=.7;TS=.14
def clipof(q):
    us=[u for u,_ in q['row']];lo=min([-.75]+[u-r-.3 for u,r in q['row']]);hi=max([.75]+[u+r+.3 for u,r in q['row']]);h=q['h'];H=h+R+.1;L=.12
    bx=lambda a,b,w,z0,z1:M_.cube((b-a,2*w,z1-z0)).translate((a,-w,z0))
    def bev(a,b,w,z0,z1,e=.1):return c.hull(bx(a+e,b-e,w,z0+0,z1),bx(a,b,w-e,z0,z1))
    g=c.union([bev(lo,hi,W2,0,H),bev(lo+.02,hi-.02,W2+.12,0,.22),bev(-.62,.62,W2+.12,0,H-.02) if min(abs(u)-r for u,r in q['row'])>.75 else c.Z(0,H-.02,0,0,.42,16)])
    sl=[c.hull(c.rod((u,-3,h),(u,3,h),r+L,22),bx(u-r-L,u+r+L,3,H+.3,H+.4)) for u,r in q['row']]
    pk=[]                                                                  # the block is hollow between the cradles (molded part)
    ed=sorted([(lo,lo)]+[(u-r-L,u+r+L) for u,r in q['row']]+[(-.42,.42),(hi,hi)])
    for (a0,a1),(b0,b1) in zip(ed,ed[1:]):
        if b0-a1>.75:
            for s in(-1,1):pk.append(c.hull(*[M_.cube((b0-a1-.44,.8,H-.85),True).translate(((a1+b0)/2,s*(W2+.05),.42+(H-.85)/2))]))
    g=g-c.union(sl+pk+[c.Z(-1,H+1,0,0,.31,16)])
    ln=[]
    for u,r in q['row']:                                                   # rubber lining, stands out .13 on both sides
        o=c.hull(c.rod((u,-W2-.13,h),(u,W2+.13,h),r+L+.01,22),bx(u-r-L-.01,u+r+L+.01,W2+.13,H-.05,H-.001))
        ln.append(c.paint(o-c.hull(c.rod((u,-3,h),(u,3,h),r,24),bx(u-r,u+r,3,H+.3,H+.4)),'bushrub'))
        ln.append(c.paint(c.cut(bx(u-r-.03,u+r+.03,W2-.12,h+.0,H+.01),[c.rod((u,-3,h),(u,3,h),r,24)])^bx(u-r-.03,u+r+.03,3,h+r*.45,H+.01),'bushrub'))         # cushion under the strap
    st=c.union([c.hull(bx(lo-TS+.05,hi+TS-.05,.5,H,H+TS),bx(lo-TS,hi+TS,.5,H,H+TS-.05)),bx(lo-TS,lo+.005,.5,H-.62,H+.02),bx(hi-.005,hi+TS,.5,H-.62,H+.02),bx(lo-TS,lo+.16,.3,H-.62,H-.5),bx(hi-.16,hi+TS,.3,H-.62,H-.5)])
    rb=[c.hull(*[c.ball((x,0,H+TS-.03),.16,10) for x in(a+.3,b-.3)]) for a,b in((lo,-.72),(.72,hi)) if b-a>1.1]                 # pressed rib along the strap
    st=c.paint(c.cut(c.union([st]+rb),[c.Z(H-1,H+1,0,0,.33,16)]),'ufuel_strap')
    g=c.union([g]+ln+[st]);f=np.c_[np.c_[q['u'],np.cross(q['N'],q['u']),q['N']],q['p']]
    return g.transform(f),H+TS
cl=[clipof(q) for q in CLIPS]
make('underbody_pipe_clips',c.union([g for g,_ in cl]),'ufuel_clip')
def fb(q,H):
    p=q['p']+q['N']*H;r=.52
    return c.union([c.paint(c.union([c.rod(p-q['N']*.01,p+q['N']*.12,.74,22,.68),c.rod(p+q['N']*.1,p+q['N']*.56,r*1.0,6),c.rod(p+q['N']*.56,p+q['N']*.62,r,6,r*.82)])-c.rod(p+q['N']*.55,p+q['N']*.7,.25,12,.33),'zinc'),c.thread(p-q['N']*(H+1.1),p,.3,.2,'zinc',10)])
make('underbody_pipe_clip_bolts',c.union([fb(q,H) for q,(_,H) in zip(CLIPS,cl)]),'zinc')
if __name__=='__main__':
    P=lambda v:[round(float(x),3) for x in v];J={}
    def j(k,a,b,ty,at_,dr,size,src,by):J[k]=dict(a=a,b=b,type=ty,at=P(at_),dir=P(U_(dr)),size=round(float(size),2),src=src,by=by)
    E_='estimate';CB,CO,FU,VA,HO,HC='underbody_pipe_clip_bolts','underbody_pipe_clips','underbody_fuel_pipe','underbody_vapor_pipe','underbody_vapor_hose','underbody_vapor_hose_clamps'
    for i,q in enumerate(CLIPS):
        s='' if i==0 else '_'+q['n'];s='.'+q['n']
        j(CO+s,q['a'],CO,'face',q['p']+q['u']*.5,q['N'],1.4,E_,[CB]);j(CB+s,q['a'],CB,'thread',q['p'],q['N'],.6,E_,'itself')
        for n,(u,r) in zip((None,FU,VA),q['row']):
            if n:j(n+s,CO,n,'clamp',q['p']+q['u']*u+q['N']*q['h'],np.cross(q['N'],q['u'])*(1 if i<2 else -1),2*r,E_,[CB])
    j(FU+'.bay_hose','fuel_feed_hose_rear_fittings',FU,'nipple',FP+FO*.35,FO,.8,'manual 260333549','itself')
    j(HO+'.bay_pipe','canister_vapor_pipe',HO,'nipple',HB[0],VO,2*HR,'manual 445172214',[HC]);j(HO+'.pipe',VA,HO,'nipple',HE,-TV,2*HR,'manual 445172214',[HC])
    j(HC+'.bay_pipe',HO,HC,'clamp',CK[0][0],CK[0][1],2*HR,E_,'itself');j(HC+'.pipe',HO,HC,'clamp',CK[1][0],CK[1][1],2*HR,E_,'itself')
    json.dump(J,open(ROOT+'/../joints3/ufuel.json','w'),indent=1)
    if os.path.isdir('/tmp/uf'):json.dump(dict(fuel=np.vstack([FP,FW]).tolist(),vapor=VW.tolist(),hose=hp_.tolist()),open('/tmp/uf/way.json','w'))
    print('FUEL',P(FP),P(FO),[(P(p),r) for p,r in WAY_FUEL]);print('VAPOR',P(VP),P(VO),'pipe start',P(SV),P(TV),[(P(p),r) for p,r in WAY_VAPOR]);save('ufuel')
