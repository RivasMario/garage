import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
# world cm: x to photo-right (driver), y rearward, z up. origin: engine centreline, front of valve cover, cover top plane
P={ # name:(prior, sigma)
'bolt':((3,-9,-14),5),'clampU':((7,-9,-17),5),'tape':((8.5,-9.5,-17),5),'bpvnip':((-1,-17,-12),5),
'nipT':((3,-24,-15),4),'nipB':((3,-24,-18),4),'seam':((5,-25,-18.5),4),'wb1':((0,-10,-24),4),'wb2':((3,-12,-27),4),
'hcl':((4,-8,-8),4),'hcr':((8,-8,-8),4),'screw':((-3,-13,-15),4),'dot':((-3,-10,-9),4),
'cap':((-2,-32,-15.5),3),
'vcL':((-12,1,-4),2),'vcR':((12,1,-4),2),'vcfT':((0,4,0),2),'oil':((6,13,1.5),2),'vcBL':((-7,42,-1),3),'vcBR':((7,42,-1),3),
'rRL':((-31,-24,-18),3),'rRR':((31,-24,-18),3),'rFL':((-31,-32,-18),3),'rFR':((31,-32,-18),3),
'stL':((-47,28,-2),6),'stR':((47,28,-2),6),
}
O={
'0223':{'bolt':(749,628),'clampU':(786,639),'tape':(795,642),'bpvnip':(705,695),'nipT':(735,769),'nipB':(734,794),'seam':(757,797),
 'hcl':(757,602),'hcr':(801,607),'screw':(678,685),'dot':(677,629),'cap':(666,830),'vcL':(568,455),'vcR':(897,455),'vcfT':(731,418),'oil':(817,340),
 'vcBL':(728,103),'vcBR':(848,103),'rRL':(262,752),'rRR':(1112,828),'rFL':(300,850),'rFR':(1140,935),'stL':(281,268),'stR':(1266,312)},
'0224':{'bolt':(832,455),'clampU':(996,682),'tape':(1030,712),'bpvnip':(465,410),'nipT':(440,650),'nipB':(345,745),'seam':(495,872),'wb1':(742,760),'wb2':(815,900),'hcl':(905,215),'screw':(430,628),'dot':(478,163)},
'0216':{'bolt':(757,355),'clampU':(918,508),'tape':(955,535),'bpvnip':(500,440),'nipT':(640,720),'nipB':(610,858),'seam':(797,930),'wb1':(655,605),'wb2':(745,708),'hcl':(815,125),'hcr':(1010,150),'screw':(410,605),'dot':(395,175),'cap':(85,900)},
'0218':{'bolt':(712,425),'clampU':(930,668),'tape':(975,700),'bpvnip':(265,410),'nipT':(320,775),'nipB':(190,920),'wb1':(615,797),'wb2':(720,945),'hcl':(790,100),'screw':(232,705),'dot':(215,85)},
}
C0={'0223':((-2,-45,75),1040),'0224':((-1,-42,12),1040*1.6),'0216':((3,-38,18),1040*1.6),'0218':((2,-32,8),1040*1.6)}
D=[('0224','tape',2.4,80),('0216','tape',2.4,86),('0218','tape',2.4,103)]
tg={'0223':(0,2,-10),'0224':(4,-10,-15),'0216':(4,-10,-15),'0218':(4,-10,-15)}
pn=list(P);cn=list(C0);pi={n:i for i,n in enumerate(pn)}
def look(c,t):
    f=np.array(t,float)-c;f/=np.linalg.norm(f);r=np.cross(f,(0,0,1));r/=np.linalg.norm(r);d=np.cross(f,r);return np.array([r,d,f])
x0=[np.array([P[n][0] for n in pn],float).ravel()]
for c in cn: x0+= [R.from_matrix(look(np.array(C0[c][0],float),tg[c])).as_rotvec(),np.array(C0[c][0],float),[np.log(C0[c][1]/1000)]]
x0=np.concatenate(x0);np_=len(pn)*3
def cam(x,i): q=x[np_+7*i:np_+7*i+7];return R.from_rotvec(q[:3]).as_matrix(),q[3:6],1000*np.exp(q[6])
def proj(M,c,f,X): p=(X-c)@M.T;return np.stack([750+f*p[...,0]/p[...,2],562+f*p[...,1]/p[...,2]],-1),p[...,2]
def res(x):
    X=x[:np_].reshape(-1,3);r=[]
    for i,c in enumerate(cn):
        M,C,f=cam(x,i);k=list(O[c]);uv,z=proj(M,C,f,X[[pi[n] for n in k]]);r.append(((uv-np.array([O[c][n] for n in k]))/6).ravel())
        r.append([(np.log(f/C0[c][1]))/(.12 if c=='0223' else .5)])
        r.append(np.minimum(z-3,0))
    for c,n,d,px in D:
        M,C,f=cam(x,cn.index(c));_,z=proj(M,C,f,X[pi[n]]);r.append([(f*d/z-px)/6])
    pr=np.array([P[n][0] for n in pn]);s=np.array([P[n][1] for n in pn])[:,None];r.append(((X-pr)/s*.7).ravel())
    g=lambda n:X[pi[n]]
    r.append([(g('rRL')[2]-g('rRR')[2])/.3,(g('rRL')[1]-g('rRR')[1])/.3,(g('rFL')[2]-g('rFR')[2])/.3,(g('rRL')[2]-g('rFL')[2])/.5,(g('vcL')[2]-g('vcR')[2])/.2,(g('vcL')[1]-g('vcR')[1])/.3,(g('vcL')[0]+g('vcR')[0])/.3,(g('stL')[2]-g('stR')[2])/.5,(g('stL')[1]-g('stR')[1])/.5,(g('nipB')[0]-g('nipT')[0])/.05,(np.linalg.norm(g('nipT')-g('nipB'))-2.3)/.3,(g('seam')[2]-g('rRL')[2])/1,(g('vcL')[0]+12.2)/.3,(g('vcBL')[2]-g('vcfT')[2])/.5,(g('vcBR')[2]-g('vcfT')[2])/.5])
    return np.concatenate([np.ravel(a) for a in r])
if __name__=='__main__':
    best=None
    for k in range(3):
        rng=np.random.default_rng(k);s=least_squares(res,x0+(rng.normal(0,.05,len(x0)) if k else 0),loss='soft_l1',x_scale='jac',max_nfev=300)
        print(k,s.cost)
        if best is None or s.cost<best.cost:best=s
    x=best.x;X=x[:np_].reshape(-1,3)
    for n,p in zip(pn,X):print(n,p.round(1))
    out={}
    for i,c in enumerate(cn):
        M,C,f=cam(x,i);k=list(O[c]);uv,z=proj(M,C,f,X[[pi[n] for n in k]]);e=np.linalg.norm(uv-np.array([O[c][n] for n in k]),axis=1)
        print(c,'C',C.round(1),'f',round(f),{n:int(v) for n,v in zip(k,e)});out[c]=dict(M=M.tolist(),C=C.tolist(),f=f)
    json.dump(dict(cams=out,pts={n:list(p) for n,p in zip(pn,X)}),open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'cal.json'),'w'))
