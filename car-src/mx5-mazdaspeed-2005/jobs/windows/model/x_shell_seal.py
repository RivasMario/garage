RW=.65
def wall(y,z,phi,d=0.):
    "centre of the strip rolled round the outer edge of the shoulder near (y,z): phi 0 on the shoulder, 90 on the side wall; d slides it on"
    k=np.argmin(((W-A((y,z)))**2).sum(1));n=nrm(W)[k];p=W[k];t=A((-n[1],n[0]));p=p+t*((A((y,z))-p)@t);f=math.radians(phi);R=.5+RW-.03
    return A((SX+.5-R*math.cos(f)+d*(phi>45),*(p+n*(-.5+R*math.sin(f)-(d if phi<=45 else 0)))))
sh=lambda y,z:A((SX-RW+.03,y,z))
ww=2.25
def onsash(i,t=-.45-RW+.05,w=ww):y,z=so[i];n=sn[i];q=SW-w;return A((gx(z+n[1]*q)+t,y+n[0]*q,z+n[1]*q))
path=[sh(186.9,-7.4),sh(186.7,-12),sh(185.6,-20),sh(183.2,-28.5),sh(180.0,-36),sh(176.3,-42),sh(171.5,-46),sh(166,-47.95),sh(160,-48.9),sh(150,-49.0),sh(135,-49),sh(118,-49),sh(103,-49),
      wall(96.2,-50.4,12,.25),wall(93.2,-49.4,38),wall(91.2,-46.2,68),wall(90.1,-42.5,90,.25),wall(89.5,-38,90,.4),wall(89.5,-28,90,.4),wall(89.5,-18,90,.4),wall(89.5,-10,90,.4),wall(89.5,-9.0,90,.5),A((71.8,90.6,-5.2)),A((71.8,92.6,-2.6)),A((71.7,95.5,-1.95)),A((71.6,98.6,-1.4)),A((71.4,100.7,.35)),A((71.1,102.6,1.83)),A((70.6,104.2,2.5))]
print("WALL",[np.round(p,1) for p in path[-9:]])
i0=[i for i in range(len(so)) if so[i][1]>4.0][0]
top=[i for i in range(len(so)) if so[i][0]<135.0 and so[i][1]<40];path+=[onsash(i) for i in top if i>=i0]
strip=C.pipe(thin(lib.spline(path,.8),7,14),RW,10,raw=True)
end=path[-1]
# rear end: moulded block with the screw plate, on the shoulder
pl=C.cs(fil([(185.0,-2.2),(188.2,-2.6),(188.6,-4.5),(188.2,-8.4),(185.9,-8.6),(185.0,-7)],.6,4))
PX=SX+.02;plate_=plate(pl,PX-.32,PX)
blk=C.hull(C.ball((PX-.58,186.85,-7.9),.62,10),C.ball((PX-.5,186.9,-6.6),.52,10),Bx((PX-.4,185.9,-6.3),(PX,187.8,-5.5)),Bx((PX-.1,186.1,-8.3),(PX,187.6,-7)))
CL=A((PX-.32,187.3,-4.2));DOT=A((PX-.32,186.0,-3.4))
# corner moulding over the tab of the front guide, and the leg on the guide's cabin face down to the belt

zz=[1.21,8,16,20.5,24.8]
LEG=[(-.74,-.92),(-.98,-.92),(-1.14,-.7),(-1.14,.1),(-.98,.34),(-.74,.34)]
run=C.loft([[(gx(z)+a_-.012*(z>12),GE(z)+b_,z) for a_,b_ in LEG] for z in zz])
E=path[-1];ge=GE(26.8);gz_=gx(26.8)
def bb_(x0,x1,y0,y1,z0,z1,b=.18):
    return C.hull(Bx((x0+b,y0+b,z0),(x1,y1-b,z1)),Bx((x0+b,y0,z0+b),(x1,y1,z1-b)),Bx((x0,y0+b,z0+b),(x1,y1-b,z1-b)))
b1=bb_(gz_-2.3,gz_-1.22,137.9,139.9,25.75,27.85);b2=bb_(gz_-1.95,gz_-1.22,140.4,ge-1.0,25.7,27.7);b3=bb_(gx(25)-1.45,gx(25)-.76,GE(25)-.95,GE(25)+.35,24,25.8)
tabc=C.union([Bx((gz_-1.745,138.0,26.0),(60+30,140.0,27.6)),Bx((gz_-1.49,139.2,25.9),(90,ge-.42,27.7)),C.loft([[(gx(z)-.89,GE(z)-.76,z),(80,GE(z)-.76,z),(80,150,z),(gx(z)-.89,150,z)] for z in(24.9,25.9,26.9,28.0)]),C.X(gz_-2.06,gz_-1.6,gsc[1],gsc[2],.54,16)])
cor=C.union([C.hull(C.ball(E,RW*.98,10),C.ball(E+A((0,-.6,-.25)),RW*.98,10),b1),C.hull(b1,b2),C.hull(b2,b3)])-tabc-Bx((60,ge-.72,25.7),(70,150,29.4))                 # square end where the guide's tab ends
ws=C.union([strip,plate_,blk,run,cor])-shell-C.rod(CL+A((2,0,0)),CL-A((2,0,0)),.3,16)-C.rod(DOT+A((2,0,0)),DOT-A((2,0,0)),.2,12)
