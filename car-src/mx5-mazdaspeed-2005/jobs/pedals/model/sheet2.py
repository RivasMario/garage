"""Throwaway car sheet for checks and pictures: wall, toe board, floor, booster field, kick panel, sill from body/second/outline.py, holes from wall_joints.json. Bay nuts and studs that hold the pedal parts too.
sh b.sh model/sheet2.py -> work/sheet2.blend, work/baynuts.blend. Never delivered."""
import sys;sys.path.insert(0,'/mnt/project-files/garage-app/incoming/body/second')
sys.dont_write_bytecode=True
import outline
from base import *
import csg as c

from csg import M,union,cut,rod,paint,rev,loft,thread
U=outline
WJ=json.load(open('/mnt/project-files/garage-app/incoming/clutch-pedal/second/wall_joints.json'));A=np.array
mat('sheetgrey',(120,122,126),.75,0)
xs=lambda pts,x0,x1:M.extrude(c.cs(pts),x1-x0).transform(A([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
XK,FR,FF=U.KICK_X,U.FIRE_R,U.FIRE_F;tz=lambda y:U.WALL_LOW-(y-FR)*.856/.517;yf=FR+(U.WALL_LOW-U.FLOOR_BEAD)*.517/.856
prof=[(FR,2),(FR,U.WALL_LOW),(yf,U.FLOOR_BEAD),(80,U.FLOOR_BEAD),(80,-55),(U.TOE[2][0],-55),(FF,U.WALL_LOW),(FF,2)]
g=xs(prof,-XK,XK)-M.cube((20,60,20)).translate((U.FLOOR_X,52,-67.5))-M.cube((20,60,20)).translate((-U.FLOOR_X-20,52,-67.5))
B=U.BOOSTER;n=64
def ring(y,hw,hh,p):
    t=np.arange(n)*2*math.pi/n;ct,st=np.cos(t),np.sin(t);k=(abs(ct)**p+abs(st)**p)**(-1/p);return [(B['x']+hw*a*q,y,B['z']+hh*b*q) for a,b,q in zip(ct,st,k)]
hx,hz=B['half'];fx,fz=B['flat'];g=g+loft([ring(53.0,hx,hz,2),ring(FR,hx,hz,2),ring(58.4,fx,fz,5)])-loft([ring(51.0,hx-1.5,hz-1.5,2),ring(52,hx-1.5,hz-1.5,2),ring(56.4,fx,fz,5)])
g=g+xs([(54,U.WALL_LOW),(80,-42.6),(80,-54),(66,-54)],0,25.2)*1 if 0 else g
tun=rod((U.TUN[0],50,U.TUN[1]),(U.TUN[0],82,U.TUN[1]),U.TUN[2]+.25,48);g=union([g,tun^M.cube((60,26,30)).translate((-30,54,-55))])-rod((U.TUN[0],50,U.TUN[1]),(U.TUN[0],82,U.TUN[1]),U.TUN[2],48)
pil=M.cube((.3,26,U.PILLAR_TOP+47.5+1)).translate((XK,FR,-47.5));sill=M.cube((12.8,81,10.6)).translate((62.6,54,-58.1))
for k,j in WJ.items():
    if j['type']=='rest' and 'hole' not in j or 'size' not in j:continue
    p,d=A(j['at'],float),A(j['dir'],float);r=j.get('hole')
    if r is None:
        if j['type']=='thread' and 'accelerator' in k:continue
        r={'thread':.66}.get(j['type']) or j['size']
        if 'accelerator_bracket' in k or 'lock' in k:continue
    h=rod(p-d*4.5,p+d*.3,r/2,40);g=g-h;pil=pil-h
ex=[g]
for k in('1','2'):p=A(WJ['footwell.accelerator_nut.'+k]['at']);ex.append(thread((p[0],53.9,p[2]),(p[0],55.45,p[2]),.3,.15,'zinc',10))
p=WJ['footwell.lock_module_boss']['at'];ex.append(paint(cut(rev([(0,0),(1.05,0),(.98,.1),(.8,.2),(.78,.95),(.72,1.0),(0,1.0)],(p[0],p[1]-1.02,p[2]),(0,1,0),28),[rod((p[0],50,p[2]),(p[0],62,p[2]),.31,16)]),'zinc'))
d=A(WJ['footwell.footrest_support.1']['dir'])
for i in range(1,5):p=A(WJ[f'footwell.footrest_support.{i}']['at']);ex.append(paint(cut(rod(p-d*1.70,p-d*2.2,.6,6),[rod(p-d*4,p,.32,14)]),'zinc'))
o=c.make('SHEET',union(ex),'sheetgrey',lib.col,MATS);o2=c.make('PILLAR',pil,'sheetgrey',lib.col,MATS);o3=c.make('SILL',sill,'sheetgrey',lib.col,MATS)
def nut(p,d,af,h,r,fl):
    p,d=A(p,float),A(d,float);return paint(cut(union([rod(p,p+d*h,af/2/math.cos(math.pi/6),6),rod(p,p+d*.15,fl,24)]),[rod(p-d,p+d*3,r,18)]),'zinc')
bn=[];bs=[]
for x in(38.45,45.35):
    for z in(-9.55,-15.25):bn.append(nut((x,58.7,z),(0,1,0),1.2,.8,.41,.80));bs.append(thread((x,56.4,z),(x,60.1,z),.4,.125,'zinc',18))
cn=[nut((x,50.95,z),(0,-1,0),1.2,.8,.41,.86) for x,z in((59.57,-10.35),(55.23,-14.05))]
fl=cut(c.prism([(a,b) for a,b in c.disc_outline([(-10.35,59.57,1.0),(-14.05,55.23,1.0),(-12.2,57.4,2.4)],24)],1.05,(0,50.95,0),(0,1,0),(0,0,1)),[c.Y(50,53,59.57,-10.35,.43,20),c.Y(50,53,55.23,-14.05,.43,20),c.Y(50,53,57.4,-12.2,1.01,32)])
P=[c.make('brake_booster_nuts',union(bn),'zinc',lib.col,MATS),c.make('brake_booster',union(bs),'zinc',lib.col,MATS),c.make('clutch_master_cylinder_nuts',union(cn),'zinc',lib.col,MATS),c.make('clutch_master_cylinder',fl,'alu',lib.col,MATS)]
bpy.data.libraries.write(WORK+'/sheet2.blend',{o,o2,o3},fake_user=True);bpy.data.libraries.write(WORK+'/baynuts.blend',set(P),fake_user=True)
print('sheet',len(o.data.polygons),[ (round(v),) for v in o.dimensions])
