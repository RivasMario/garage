"""Everything that is not a line: engine, body, radiator, pulleys, belts, reservoirs, valves, and every fitting a line plugs into.
Blender -b --python model/solids.py  ->  work/solids.blend"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
import csg,intake_side,bosses,oil_filter_side,drive
from anchors import JOINTS,at,bolts
for i_,j_ in JOINTS.items():                                                                 # nipples sit on the joints of their hoses (not the two of the steering pump reservoir: there the hose ends on a pipe of its own)
    if j_.get('line') and j_['type']=='nipple':
        l_,e_=j_['line'].split(':');q_=[list(at(i_)),list(at(i_,1))]
        if (path(l_)[0 if e_=='a' else -1]-at(i_)).length<1:REG[l_]['path'][0 if e_=='a' else -2:2 if e_=='a' else None]=q_ if e_=='a' else q_[::-1]
def shaft(i,y):
    """centre of a pulley: axis of joint i, at y"""
    p=at(i);return p.x,y,p.z
WP=drive.middle('water_pump_pulley');CR=shaft('engine_block.crank_pulley_lock_bolt',-4.5);GN=shaft('alternator.pulley',-4.5);PS=shaft('power_steering_pump.pulley',-7);AC=shaft('ac_compressor.ac_pulley',-7)
def mouth(p,d,r,m='castdk'):
    """open end for a cast outlet: short collar with a dark way in"""
    p=V(p);d=U(d);return [lathe('m',[(r+.02,-.3),(r+.02,.22),(r-.04,.3),(r*.8,.3)],p,d,m,28),lathe('m',[(r*.8,.3),(r*.8,.03),(0,.03)],p,d,'bore',28)]
# ---------------- valve cover
GASKET=drive.part('valve_cover_gasket');BELT=drive.wider(drive.part('timing_belt'))                                                                       # the valve cover has a groove for it
def vc():
    a=[]
    for x0,x1 in((-9.8,-1.3),(3.1,12.1)):
        w=x1-x0;c=(x0+x1)/2;pr=[(-w/2,-7),(-w/2,-2.6),(-w/2+.5,-1.2),(-w/2+1.7,-.25),(0,.05),(w/2-1.7,-.25),(w/2-.5,-1.2),(w/2,-2.6),(w/2,-7)]
        a.append(poly('v',[(-p[0],p[1]) for p in pr],38.5,'red',0,Matrix(((-1,0,0),(0,0,1),(0,1,0))),(c,2.5,0)))
    a.append(box('v',(1.2,22,-5.2),(8,39,3.6),'red',0));a.append(box('v',(1.2,21.5,-6.6),(25,40,1),'red',0))
    pr=[(12.4,-8.6),(12.6,-4.4),(12.1,-2.8),(11.2,-1.8),(6,-1.35),(1,-1.3),(-5,-1.35),(-10.4,-1.8),(-12.1,-2.8),(-12.7,-4.4),(-12.4,-8.6)]
    a.append(poly('v',pr,5.2,'red',0,Matrix(((1,0,0),(0,0,-1),(0,1,0))),(0,4.4,0)))
    for x in(-5.4,7.4):a.append(lathe('v',[(4.4,0),(4.4,.5),(3.9,.95),(0,.95)],(x,-.8,-6.6),(0,-1,.12),'red',32))
    a.append(lathe('v',[(1.7,-1),(1.7,.6),(0,.6)],(1,2.2,-6),(0,-1,0),'red',20))
    a.append(lathe('v',[(3.3,-3),(3.3,.6),(0,.6)],(6.5,9.1,-.2),(0,0,1),'red',32));a.append(box('v',(-9.8,23.3,-3.4),(2.4,3,2.6),'red',0))
    return csg.carve(cast('valve_cover',a,'red',.22,14,.22),[GASKET,BELT])
vc()
Rt=Matrix(((0,1,0),(1,0,0),(0,0,1)));Rt=Matrix(((0,-1,0),(1,0,0),(0,0,1)))
def txt():
    text('l','DOHC 16-VALVE TURBO',(-5.6,23.3,-.02),3.1,Rt,'letter',FM,.1,.82)
    text('l','mazDa',(7.0,22.6,-.02),3.3,Rt,'letter',FO,.1,1.0)
group('valve_cover_lettering',txt)
def seat_(p,d,r,h,m):
    """boss under a bolt head: from the head at p, h deep into the part behind it"""
    return lathe('s',[(r*1.08,-h),(r,0),(0,0)],p,U(d),m,20)
def lbolt(n,p,af,h,L,r):
    """bolt with its shank: L cm of it behind the head"""
    join(n,[bolt(p,Y,af,'zinc',h),lathe('s',[(0,-L),(r*.8,-L),(r,-L+.2),(r,.02)],p,Y,'zinc',16)])
def vcb():
    for n in range(1,12):p=at(f'valve_cover.bolts.{n}');seat_(p,(0,0,1),.76,1.3,'red');bolt(p,(0,0,1),1.0,'steel',.8)
group('valve_cover_bolts',vcb)
def oilcap():
    lathe('o',[(2.6,-1.4),(2.6,0),(2.9,.3),(3.1,.5)],at('valve_cover.oil_cap',-.19),(0,0,1),'dark')
    lathe('o',[(2.6,-.4),(3.3,.0),(3.45,.15),(3.45,1.0),(3.25,1.25),(3.0,1.3),(0,1.3)],at('valve_cover.oil_cap',.36),(0,0,1),'barpaint',72,lambda a,r,h:1+(.05*max(0,math.cos(6*a))**3 if r>3.1 else 0))
    text('o','MAZDASPEED',(6.5,9.1,2.06),.78,Matrix.Rotation(-.5,3,'Z'),'dark',FO,.02,.95)
group('oil_cap',oilcap)
# ---------------- coil packs
def coils():
    for y in(11,30):
        box('c',(1,y+6,-1.6),(2.6,6.5,2.2),'plastic',.35);box('c',(1,y+6,-3.0),(1.9,5.4,1.2),'plastic',.12);box('c',(-.45,y+6.6,-3.1),(1.3,1.3,.9),'plastic',.12);bolt((-.62,y+6.6,-2.65),(0,0,1),.75,'zinc',.4);box('c',(1.1,y+1.4,-.9),(1.9,2.6,1.7),'grey',.2);box('c',(1.1,y-.3,-.9),(1.6,1,1.4),'plastic',.1)
        lathe('c',[(1.5,-.45),(1.5,0),(1.6,.3),(1.3,.6),(1.35,.9),(1.1,1.2),(.6,1.6),(.55,2.4),(0,2.4)],(1,y-3,-3.2),(0,0,1),'dark',28)
        tube('c',[(1,y-3,-1.2),(1.2,y-2.5,.4),(2.4,y+1,1),(2.9,y+7,.8),(2.6,y+13,.6),(1.4,y+13.6,-.4)] if y==11 else [(1,27,-1.2),(1.2,27.5,.2),(2.4,30,-.4),(2.6,37,-.4),(2.5,43,.2),(1.4,43.4,-.6)],.3,'grey',10)
    tube('c',[(.2,10.5,-1.2),(2.3,8.6,-1.6),(2.35,16,-1.8),(2.35,28,-1.9),(2.3,42,-1.8),(1.7,44.6,-1.9)],.42,'loom',10);box('c',(1.6,44.9,-1.8),(2.2,1.8,1.6),'plastic',.2)
group('ignition_coils',coils)
# ---------------- engine block + timing side
csg.make('oil_filter_stud',oil_filter_side.stud(),'zinc',lib.col,MATS)
drive.engine_set(lib.col,MATS)                                               # block, head, belt-driven parts, oil cooler and filter
for n_,o_ in drive.add(lib.col,MATS).items():globals()['D_'+n_]=o_        # timing drive, water pump, transmission, oil pan
drive.structure(lib.col,MATS)                                                # body panels, frame rails, crossmember, engine mounts, steering gear (scripts in body/)
def crc():
    p=V((-20,47,-46));q=p+V((1.2,0,-2.0));o=cast('c',[tube('c',[q+V((0,-3.2,0)),q+V((0,3.6,0))],1.7,'castdk',22),box('c',(-14.4,46.6,-47.6),(10.8,2.2,2.2),'castdk',0),lathe('c',[(0,-2),(.95,-2),(.95,1.2),(0,1.2)],p+V((.2,0,-1.0)),(0,0,1),'castdk')],'castdk',.25,3,.6)
    lathe('c',[(1.5,0),(1.7,.4),(1.4,.8),(1.6,1.2),(1.1,1.7),(.4,1.9),(.4,3.4),(0,3.4)],q+V((0,3.5,0)),(0,1,0),'dark',24)
group('clutch_release_cylinder',crc)
# ---------------- water pump pulley etc
belt('alternator_belt',[(CR[0],CR[2],6.6),(WP[0],WP[2],7.07),(GN[0],GN[2],2.62)],-4.5,'belt','beltrib')
belt('power_steering_belt',[(CR[0],CR[2],6.6),(PS[0],PS[2],5.42),(AC[0],AC[2],5.62)],-7,'belt','beltrib')
# ---------------- thermostat cover, tee, hoses
def thermo():
    fl=[(-4.4,-16.2),(-3.4,-15),(-.6,-14.6),(1.6,-14.7),(2.7,-15.5),(3.0,-17),(2.9,-21),(2.2,-22.4),(.4,-22.7),(-3.4,-22.8),(-4.6,-21.8)]
    a=[poly('a',fl,1.0,'castdk',0,Rf,(0,-6.6,0)),poly('a',[(x*.8-.1,(z+18.6)*.82-18.7) for x,z in fl],.5,'castdk',0,Rf,(0,-7.4,0)),lathe('a',[(1.35,0),(1.35,1.2),(0,1.2)],(1.75,-6.9,-16.75),Y,'castdk'),lathe('a',[(1.1,0),(1.1,1.2),(0,1.2)],(-3.5,-6.9,-22),Y,'castdk')]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=2.75,location=(-.2,-8.5,-20.1));s=bpy.context.object;s.scale=(1,.9,.98);a.append(s)
    a.append(tube('a',[(-.4,-8.5,-19.6),(-2.2,-10.4,-18.5),(-4.4,-12.2,-17.6),(-7.0,-12.85,-17.4)],lambda s,L:2.55-.76*min(1,s/L*1.7),'castdk',24))
    o=cast('thermostat_cover',a,'castdk',.17,6);join('thermostat_cover',[o]+mouth((-7.0,-12.85,-17.4),(-2.6,-.65,.2),1.72))
    poly('thermostat_gasket',[(x*1.02,(z+18.6)*1.02-18.6) for x,z in fl],.14,'teal',0,Rf,(0,-6.55,0))
thermo()
group('thermostat_cover_bolts',lambda:(bolt(at('thermostat_cover.bolts.2'),(0,-1,.05),1.25,'zinc',.95,1.55),bolt(at('thermostat_cover.bolts.1'),Y,1.1,'castdk',.8)))
def tee():
    lathe('t',[(.95,.6),(.95,.8),(.72,.82),(.72,1.9),(.8,1.95),(.8,2.1),(.6,2.15),(.6,3.2),(.42,3.2)],(2.3,-6.9,-21.7),(1,.02,-.2),'brass',28);d=U((1,.02,-.2));hole(V((2.3,-6.9,-21.7))+d*3.2,d,.42)
    tube('t',[(3.6,-6.8,-21.95),(3.25,-6.95,-23.3),(3.0,-7.1,-24.3)],.5,'brass',20);mouth((3.0,-7.1,-24.3),(-.25,-.15,-1),.48)
    box('t',(2.75,-5.97,-21.2),(1.2,.9,1.1),'castdk',.2)
group('coolant_tee',tee)
# ---------------- air bypass valve
def abv():
    hole(V((-1.55,-13.3,-12.6))+U((.1,-1,-.16))*5,(.1,-1,-.16),.24,1.2);lathe('d',[(.24,5.0),(.36,5.0),(.46,4.8),(.42,4.5),(.42,3.35),(1.5,3.2),(1.62,3.05),(1.68,2.5),(2.0,2.36),(2.14,2.15),(2.2,1.55),(2.55,1.42),(2.68,1.2),(2.74,.6),(3.1,.52),(3.22,.35),(3.22,-.25),(3.1,-.4),(2.3,-.5)],(-1.55,-13.3,-12.6),(.1,-1,-.16),'dome',56)
    a=[tube('b',[(-1.6,-13.0,-12.55),(-1.85,-10,-12.0),(-1.95,-8.2,-11.0)],2.35,'plastic',28),tube('b',[(-1.8,-11,-12.1),(-3.0,-11.35,-11.85)],1.75,'plastic',24),tube('b',[(-1.9,-9.2,-11.3),(-1.6,-7.2,-9.6),(1.4,-6.25,-9.4),(2.6,-6.2,-9.45)],1.8,'plastic',24)]
    # steel bracket: plate behind the dome with one bolt, strap back over the harness, foot on the front of the engine
    k=[(2.35*0+3.05*math.cos(t)-1.55,3.05*math.sin(t)-12.6) for t in np.radians(np.arange(20,301,14))]+[(1.5,-15.5),(2.9,-15.3),(3.0,-13.9),(2.2,-13.0),(2.2,-11.8)]
    poly('b',k[::-1],.22,'metalblk',.05,Rf,(0,-12.62,0));bolt((2.0,-12.84,-14.5),Y,1.1,'zinc',.6);lathe('b',[(.75,0),(.75,.5),(0,.5)],(2.0,-12.6,-14.5),(0,1,0),'metalblk',20)
    box('b',(1.5,-7.1,-11.9),(1.35,11.2,.2),'metalblk',.05);box('b',(1.5,-1.38,-10.65),(1.6,.3,2.65),'metalblk',.05);lathe('b',[(.7,-.9),(.7,0),(0,0)],(1.5,-1.25,-10.4),Y,'metalblk',20);bolt((1.5,-1.52,-10.4),Y,1.1,'zinc',.6)
    cast('b',a,'plastic',.2,6,.6);mouth((2.6,-6.2,-9.45),(1.2,.05,-.05),1.72,'plastic')
    port('air_bypass_hose',0,1.5,2.2,'plastic')
group('air_bypass_valve',abv)
def sol():
    p=C1(935,350,-6.6);poly('s',[(-2.4,-2.4),(2.2,-2.4),(2.4,.4),(1.0,1.8),(-.8,1.8),(-2.2,1)],.25,'metalblk',.08,rot((0,-.55,1)),p,2);bolt(p+rot((0,-.55,1))@V((.1,1.0,.25)),(0,-.55,1),1.2,'castdk',.5)
    box('s',C1(1005,375,-6.4),(1.8,3,2.2),'plastic',.25);box('s',C1(870,440,-7.4)+V((0,.7,.4)),(1.9,2.4,1.6),'plastic',.25);port('wastegate_valve_hose',0,1.2,1.4,'plastic');port('wastegate_vent_hose',0,1.4,1.3,'plastic')
group('solenoid_bracket',sol)
def camsens():
    csg.make('s',bosses.cam_sensor(),'plastic',lib.col,MATS);box('s',C1(690,335,-6.6),(2,3,1.8),'plastic',.2)
    for i,m in enumerate(('orange','markw','wirered','markw')):tube('s',[C1(668+i*8,385,-7),C1(670+i*9,420,-7.6),C1(690+i*3,440,-8.6)],.09,m,6)
group('cam_sensor',camsens)
def conn():
    R=Matrix.Rotation(.15,3,'Y')
    box('c',(9.9,-3.6,-17),(3.0,2.3,3.4),'connector',.25,R);box('c',(9.9,-3.8,-19.4),(2.4,1.8,2.0),'connector',.2,R)
    for i in range(4):box('c',(9.05+i*.55,-4.8,-19.3),(.16,.25,1.9),'connector',.04,R)
    for i,m in enumerate(('loom','wirered','loom')):tube('c',[(9.4+i*.35,-3.6,-20.2),(9.6+i*.25,-3,-21.6),(10+i*.2,-1.6,-23.5)],.14,m,8)
group('crank_sensor_connector',lambda:(conn(),box('c',at('timing_cover_upper.crank_sensor_connector',.55),(1.3,1.1,1.3),'plastic',.1)))
# ---------------- throttle body, intake
def intake():
    csg.make('i',intake_side.manifold(),'cast',lib.col,MATS)
    for i,e,b_ in INP:port(i,e,b_,None,'steel')
    port('pcv_hose',0,5.2,None,'zinc')
INP=(('air_bypass_vacuum_hose',1,1.6),('purge_check_valve_hose',1,2.5),('boost_sensor_solenoid_hose',1,1.6),('vtcs_supply_hose',1,1.6),('vtcs_check_valve_hose',0,1.6),('vtcs_check_valve_hose',1,1.8),('brake_vacuum_hose_engine',0,3.8))
group('intake_manifold',intake)
def ibolts():
    for i in intake_side.COVERB:p=at(i);seat_(p,(0,0,1),.85,1.8,'cast');bolt(p,(0,0,1),1.2,'zinc')
    for p in bolts('manifold.throttle'):lbolt('b',p+V((0,-intake_side.TFL,0)),1.1,.8,intake_side.TFL+1.1,.4)       # throttle body to the manifold, four (manual 6294)
group('intake_bolts',ibolts)
def pcv():
    # h, o: engine end of the PCV hose as built in sys_vacuum_fuel.py
    h=V((-12.2,23.3,-2.72));o=U((1.29,.11,-.54));R=rot(o,(0,-.35,1))
    lathe('v',[(0,-1.5),(.45,-1.5),(.55,-1.2),(.55,.1),(.95,.15),(.95,.45),(1.5,.5),(1.58,.58),(1.5,.66),(.85,.68),(.85,1.4)],h,o,'steel',36);box('v',h+R@V((.3,1.75,.58)),(1.1,1.2,.14),'steel',.06,R)
    lathe('v',[(.86,0),(1.12,0),(1.15,.1),(1.15,.28),(1.0,.34),(1.0,.5),(1.15,.56),(1.2,.66),(1.2,1.3),(.86,1.3)],h+o*.72,o,'dark',32)   # rubber grommet
group('pcv_valve',pcv)
def tb():
    a=[box('a',(-24.8,3.0,-8.6),(10,3.4,7.6),'cast',0),lathe('a',[(4.3,-3),(4.3,2.6),(3.7,2.8),(0,2.8)],(-24.4,1,-8.9),(0,-1,-.15),'cast'),box('a',(-24.6,4,-4.6),(4,2,1.2),'cast',0),lathe('a',[(1.7,-1),(1.7,1.5),(0,1.5)],(-29.6,1.8,-8.8),(-1,0,0),'cast')]
    o=cast('b',a,'cast',.22,5,.6);cu,fl=intake_side.throttle_flange(-1);csg.carve(o,cu);csg.make('b',fl,'cast',lib.col,MATS)                # flange and way through, on manifold.throttle
    q=V((-24.4,1,-8.9));d=U((0,-1,-.15));lathe('b',[(3.7,2.7),(3.75,3.1),(3.3,3.1)],q,d,'cast',40);lathe('b',[(3.3,3.1),(3.3,2.84),(0,2.84)],q,d,'bore',40)
    for p in((-29,.4,-5.6),(-20.4,.4,-5.2)):seat_(p,(0,-.6,1),.9,2.4,'cast');bolt(p,(0,-.6,1),1.3,'zinc')
    tube('b',[(-29.8,1.8,-8.8),(-35.3,1.65,-8.7)],.42,'steel',14);tube('b',[(-31.2,1.8,-8.8),(-34.4,1.8,-8.8)],1.06,'steel',20)
    n=int(9*14);tube('b',[V((-31.4-i/n*2.8,1.8+1.15*math.cos(i/14*2*math.pi),-8.8+1.15*math.sin(i/14*2*math.pi))) for i in range(n)],.13,'steel',6,raw=True)
    poly('b',[(-3,-1.2),(2.5,-1.6),(3,.6),(0,2.6),(-2.6,1.8)],.2,'zinc',.05,rot((-1,0,0)),(-34.8,1.6,-8.6))
    for i,e in(('throttle_body_hose_in',1),('throttle_body_hose_out',0)):port(i,e,1.3,None,'steel')
    box('b',(-21.2,2.6,-9.6),(2.4,2.8,2.2),'plastic',.25)
group('throttle_body',tb)
# ---------------- exhaust side: manifold, heat shield, turbocharger (page 2008), wastegate actuator
import turbo_side,exhaust_side                                                              # exact solids, one object per part
for n_,g_,m_ in turbo_side.parts()+exhaust_side.parts():csg.make(n_,g_,m_,lib.col,MATS)
# ---------------- plastic tee of the wastegate hoses (three arms)
def ptee():
    c=V((5.15,-8.4,-11.4))
    for i,e in(('wastegate_pressure_hose',1),('wastegate_actuator_hose',0),('wastegate_valve_hose',1)):
        p,d=ends_of(i)[e];port(i,e,.2,1.2,'plastic');tube('t',[c,p+U(p-c)*.1],.45,'plastic',16)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.6,location=c);s=bpy.context.object;s.data.materials.append(MATS['plastic']);app(s)
group('wastegate_tee',ptee)
# ---------------- airbox + MAF
def airbox():
    p=V((44.4,-1.5,-18.8));d=U((.76,.46,.46));a=[box('a',(36,12.6,-11.5),(14.5,15.8,9),'plastic',0),box('a',(41.2,2,-12),(4.2,9,8),'plastic',0),box('a',(36.2,14.5,-7.4),(14,12.5,3),'plastic',0),box('a',(41,3,-8.2),(4.5,12,3),'plastic',0)]
    o=cast('a',a,'plastic',.4,9,.6);w=box('a',(36,9.2,-21.2),(16,24,11.6),'plastic',.6)
    c=lathe("c",[(0,-2),(3.05,-2),(3.05,4),(0,4)],p-d*.6,d,'bore',40);bm=bmesh.new();bm.from_mesh(c.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(c.data);bm.free()
    q=w.modifiers.new('h','BOOLEAN');q.operation='DIFFERENCE';q.object=c;q.solver='EXACT';q.material_mode='TRANSFER';app(w);bpy.data.objects.remove(c)   # way into the case
    for v in w.data.vertices:
        if v.co.x<30 and v.co.z<-20:v.co.x+=4.0                                  # the inner wall slopes away from the wastegate actuator
    box('a',(36,9.2,-15.8),(16.8,24.8,.8),'plastic',.2)
    for y in(3,8,13,18):box('a',(44.4,y,-20),(.5,.4,10),'plastic',.1)
    p=V((44.4,-1.5,-18.8));d=U((.76,.46,.46));lathe('a',[(4.5,-4.5),(4.5,-.2),(4.75,0),(4.75,.5),(3.05,.5)],p-d*.6,d,'plastic',40);lathe('a',[(3.05,.5),(3.05,-2)],p-d*.6,d,'bore',40)
group('air_box',lambda:(airbox(),box('a',(46.3,12,-26.4),(6.4,4,.9),'zinc',.1)))
def maf():
    tube('m',[(33.0,6,-10.4),(33.1,-1.5,-10.4),(33.4,-3.6,-11.0)],3.02,'plastic',36,wall=.3);mouth((33.4,-3.6,-11.0),(.3,-2.1,-.6),3.0,'plastic');lathe('m',[(3.02,-.5),(3.3,-.5),(3.3,.5),(3.02,.5)],(33,-1.0,-10.4),Y,'plastic',36);box('m',(33.3,1.7,-6.9),(9.6,7,2.2),'plastic',.6,Matrix.Rotation(-.1,3,'Z'),3);lathe('m',[(.5,0),(.5,.03),(0,.03)],(35.4,.6,-5.78),(0,0,1),'blue',20)
    box('m',(33.2,2.2,-5.75),(8.6,6,.15),'plastic',.06,Matrix.Rotation(-.1,3,'Z'))
group('maf_sensor',maf)
# ---------------- radiator
ZT=-16;RX=(-37.2,33.4)
def rad():
    box('r',(-1.9,-27.7,ZT-3.2),(RX[1]-RX[0],7.6,6.4),'tank',.55,None,4);box('r',(-1.9,-27.5,ZT-22),(66,5,32),'fins',.1);box('r',(-1.9,-27.7,ZT-41),(68,7.4,6),'tank',.5)
    for x in(-36,32.2):box('r',(x,-27.6,ZT-22),(1.4,5.6,33),'tank',.2)
    # weld bead
    for i in range(26):
        b=lathe('r',[(.3,0),(.27,.05),(.17,.1),(0,.12)],(5.0+.03*math.sin(i*2.1),-24.1-i*.27,ZT-.04),(0,-.3,1),'tank',14)
    for x in(-10,2.2):
        d=V((0,.9,.45));lathe('r',[(1.2,-1.2),(1.0,-.15),(.8,.1),(.72,.35),(.7,2.1),(.62,2.17),(0,2.17)],(x,-24.3,ZT-.25),d,'tank',28)
    tube('r',[(-26.3,-25,-18.6),(-26.25,-21.2,-17.35)],1.8,'tank',28);mouth((-26.25,-21.2,-17.35),(.05,3.8,1.25),1.72);mouth((22.45,-21.6,-55.4),(0,1,0),1.58);tube('r',[(22.4,-25,-55.4),(22.45,-21.6,-55.4)],1.65,'tank',28);lathe('r',[(2.3,-.4),(2.2,.25),(1.65,.5)],(22.4,-24,-55.4),(0,1,0),'tank',28)
    for i in range(26):
        a=i/26*2*math.pi;lathe('r',[(.36,0),(.3,.12),(0,.2)],(-26.3+2.35*math.cos(a),-24.0,-18.6+2.35*math.sin(a)*1.0),(0,1,.2),'weld',10)
    box('r',(-26.3,-26,ZT+.1),(5,4,.9),'tank',.35);[lathe('r',[(.3,0),(.26,.12),(0,.18)],(-28.8+5*(i%14)/13,-28+4*(i//14),ZT+.05),(0,0,1),'weld',10) for i in range(28)]
    for x in(-33,27):box('r',(x,-25.5,ZT+.7),(4.4,2.6,1.6),'tank',.25);box('r',(x+1.2,-25.5,ZT+1.9),(1.7,1.7,1.6),'tank',.2)
    R=Matrix.Identity(3);    o=obj('r',[(-4.6,-23.75,ZT-.35),(4.6,-23.75,ZT-.35),(4.6,-22.9,ZT-1.2),(-4.6,-22.9,ZT-1.2)],[(0,1,2,3)],'stick',uv=[(0,0),(1,0),(1,1),(0,1)])
    text('r','MISHIMOTO',(12.6,-29.2,ZT+.02),2.1,Matrix(((1,.25,0),(0,1,0),(0,0,1))),'tank',FO,.14,1.0,.03)
def neck():
    p=(-2.7,-28.3,ZT-.3);lathe('r',[(1.75,0),(1.75,1.9),(2.0,2.0),(2.0,2.25),(1.45,2.25),(1.45,.9),(1.0,.9),(1.0,-.6),(0,-.6)],p,(0,0,1),'tank',44);tube('r',[(-4.2,-28.4,-15.1),(-7.2,-28.65,-14.75)],.38,'tank',18);mouth((-7.2,-28.65,-14.75),(-3,-.25,.35),.36)
group('radiator',lambda:(rad(),neck()))
def rcap():
    p=(-2.7,-28.3,ZT-.3)
    lb=lambda a,r,h:1+(.055*math.cos(8*a) if r>2.2 else 0)
    lathe('c',[(2.0,.8),(2.5,.85),(2.6,1.1),(2.6,2.7),(2.45,2.95),(2.2,3.05)],p,(0,0,1),'capbody',96,lb)
    k=64;b=V(p)+V((0,0,3.05));r=2.22;obj('c',[b+V((0,0,.1))]+[b+V((r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),0)) for i in range(k)],[(0,1+i,1+(i+1)%k) for i in range(k)],'captop',uv=[(.5,.5)]+[(.5+.47*math.cos(2*math.pi*i/k+.12),.5+.47*math.sin(2*math.pi*i/k+.12)) for i in range(k)])
group('radiator_cap',rcap)
def drain():
    lathe('d',[(1.0,-.8),(1.0,.9),(.6,1.0),(0,1.0)],at('radiator.drain_plug'),(0,1,0),'tank',28);lathe('d',[(.9,.4),(1.25,.9),(1.25,1.9),(.9,2.1),(0,2.1)],at('radiator.drain_plug'),(0,1,0),'metalblk',30,lambda a,r,h:1+(.07*math.cos(8*a) if r>1 else 0));box('d',(27,-21.7,-57.5),(1.9,.6,.5),'metalblk',.1)
group('radiator_drain_plug',drain)
def fans():
    for x0,x1 in((-31.5,-7.5),(9.5,31.5)):
        cx=(x0+x1)/2;w=x1-x0;R=w/2-.6
        pr=[(-w/2,-52),(w/2,-52),(w/2,-24)]+[(w/2*math.cos(t),min(-24+5.2*math.sin(t)**.6,-21.2 if x0<0 and -10.6<w/2*math.cos(t)<-2.6 else 0)) for t in np.linspace(.12,math.pi-.12,22)]+[(-w/2,-24)]
        poly('f',pr,3.4,'plastic',.3,Rf,(cx,-19.6,0))
        lathe('f',[(R,0),(R+.3,.2),(R+.3,.9),(R,1.1),(R-.4,.9),(R-.4,0)],(cx,-19.6,-34),(0,1,0),'plastic',72)
        lathe('f',[(4,0),(4,2),(3.4,2.5),(0,2.6)],(cx,-19.4,-34),(0,1,0),'plastic',40)
        for i in range(7):
            a=2*math.pi*i/7;box('f',(cx+7*math.cos(a),-19.2,-34+7*math.sin(a)),(8,.3,4.2),'dark',.1,Matrix.Rotation(-a,3,'Y')@Matrix.Rotation(.5,3,'X'))
        for x in(x0+2.5,x1-2.5):box('f',(x,-22.2,-21.4),(2.2,4.6,1.6),'plastic',.15);box('f',(x,-22.0,-53.4),(2.2,5,3.4),'plastic',.2);box('f',(x,-19.7,-22.6),(2.4,3.8,2.6),'plastic',.2);bolt((x,-17.8,-22.5),(0,1,0),1.0,'zinc',.6)
        for s in(-.6,.6):box('f',(cx-2+s,-20.6,-18.75),(.3,3.6,1.3),'plastic',.06)
group('cooling_fans',fans)
def rmb():
    for x,yy,m in((-33.4,-31.2,1),(29.6,-32.6,0)):
        R=Matrix.Rotation(.06 if m else -.03,3,'Z');poly('m',rrect(5.2,11.5,2),.5,'metalblk',.18,R,(x,yy,-14.6),3);poly('m',rrect(3.6,9.2,1.5),.3,'metalblk',.12,R,(x,yy,-14.3),2)
        lathe('m',[(1.1,-2.6),(1.1,0),(0,0)],(x,yy+3,-14.2),(0,0,1),'dark',24);lathe('m',[(.7,-2.2),(.7,0),(0,0)],(x,yy-3.9,-14.2),(0,0,1),'zinc',20);lathe('m',[(1.7,0),(1.6,.5),(1.0,.9),(.9,1.3),(0,1.4)],(x,yy+3,-14.1),(0,0,1),'dark',28);lathe('m',[(1.25,0),(1.25,.12),(0,.12)],(x,yy-3.9,-14.1),(0,0,1),'steel',24);bolt((x,yy-3.9,-14),(0,0,1),1.4,'steel',1.1)
    box('m',(-33.4,-32.2,-13.6),(2,1.6,1.2),'yellow',.12);box('m',(29.6,-33.4,-13.98),(1,1,.06),'dark',.02)
group('radiator_mounts',rmb)
# ---------------- strut bar
def bar():
    Z=3
    tube('s',[(-20,28.2,Z),(27.5,28.4,Z)],1.55,'barpaint',32)
    for s,x0,x1,x2 in((-1,-20,-33,-48),(1,27.5,34,48.6)):
        for off in(0,):
            pts=[(x0-s*2,28.3,Z),(x1,28.6,Z+.2),((x1+x2)/2,25.5,-1),(x2,22.3,-4.6)]
            p=spline(pts,.8);vs=[];fs=[];N=len(p);prof=[(-3.0,-.9),(-2.7,-.4),(-2.1,-.1),(-1.5,1.0),(-.6,1.4),(.6,1.4),(1.5,1.0),(2.1,-.1),(2.7,-.4),(3.0,-.9)]
            for i in range(N):
                t=(p[min(i+1,N-1)]-p[max(0,i-1)]).normalized();sd=t.cross(V((0,0,1))).normalized();up=sd.cross(t);fl=max(0,(i/N-.8)/.2)
                for a,b in prof:vs.append(p[i]+sd*a*(1+.12*fl)+up*(b*(1-.55*fl)-0.3))
            k=len(prof);fs=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(N-1) for j in range(k-1)];o=obj('s',vs,fs,'barpaint')
            q=o.modifiers.new('s','SOLIDIFY');q.thickness=.3;app(o);sm(o,60)
            if s<0:
                h,c,n,_=o.ray_cast(V((-42.0,26.3,40)),V((0,0,-1)));print('ARM',h,c,n);n=n if n.z>0 else -n;lathe('s',[(.95,-.2),(.95,.1),(0,.1)],c,n,'zinc',24);bolt(c+n*.08,n,1.3,'zinc',.9)
        poly('s',rrect(11,5.6,2.4),.45,'barpaint',.15,Matrix.Rotation(s*-1.05,3,'Z')@Matrix.Rotation(0,3,'X'),(x2-s*.8,24.4,-5.4),3)
        for q in((x2+s*.6,21.6,-4.9),(x2-s*2.6,28.2,-4.9) if s>0 else (-47.6,27.6,-4.9)):lathe('s',[(1.35,0),(1.35,.12),(0,.12)],q,(0,0,1),'zinc',24);bolt(q,(0,0,1),1.7,'zinc',1.1)
        for i in range(10):a=i/10*2*math.pi;lathe('s',[(.4,0),(.3,.2),(0,.25)],(x0,28.3+1.42*math.cos(a),Z+1.42*math.sin(a)),(s*.3,math.cos(a),math.sin(a)),'weld',10)
group('strut_bar',bar)
def dip():
    tube('d',[(17.08,35.3,-2.6),(17.1,35.2,-1.6),(17.3,35.0,-.9),(17.5,34.85,-.35)],.4,'yellow',12);lathe('d',[(.62,-.2),(.62,.35),(.4,.5)],(17.1,35.0,-2.0),(.02,.1,1),'yellow',18)
    c=V((17.61,36.4,0));tube('d',[c+V((1.6*math.cos(a)*.8,1.6*math.sin(a),.3*math.sin(a))) for a in np.linspace(0,2*math.pi,25)],.35,'yellow',10,raw=True)
group('dipstick',lambda:(dip(),csg.make('d',oil_filter_side.blade(),'steel',lib.col,MATS)))
# ---------------- front: charge air cooler, condenser with receiver, oil cooler and filter
def cac():
    box('c',(0,-42,-45),(22,6,18),'fins',.1)
    for s,z in((1,-47),(-1,-42)):
        a=[box('q',(s*13,-42,-45),(4.4,6.4,18.6),'cast',0),lathe('q',[(3.0,-1.5),(2.6,.6)],(s*15,-42,z),(s,0,0),'cast')];cast('c',a,'cast',.3,4,.5)
        lathe('c',[(2.5,0),(2.5,3.6),(2.62,3.8),(2.45,4.2),(2.1,4.2),(2.1,1),(0,1)],(s*15.6,-42,z),(s,0,0),'cast',40)
group('charge_air_cooler',lambda:(cac(),[box('c',(x,-42.6,-30.6),(2.2,.7,13),'metalblk',.1) for x in(-8,8)]))
def cond():
    box('c',(0,-36.4,-37.4),(64,2.2,32),'fins',.1)
    for s in(-1,1):box('c',(s*32.4,-36.4,-37.4),(1.4,2.4,33),'alu',.3)
    lathe('c',[(0,-1),(2.0,-1),(2.2,0),(2.2,25),(1.9,26),(0,26)],(-35.6,-36.4,-51),(0,0,1),'alu',32)
    box('c',(33.4,-37.1,-50.4),(2.4,2.6,1.6),'alu',.2);box('c',(-34.6,-36.2,-51.2),(2,2.2,1.6),'alu',.2)
group('ac_condenser',lambda:(cond(),[box('c',(x,-39.6,-22.2),(2.4,7,.7),'alu',.1) for x in(-27,27)],[box('c',(-33.6,-36.4,z),(2,1.6,1),'alu',.1) for z in(-45,-30)]))
# ---------------- reservoirs etc
def on_top(o,x,y):
    """height of the surface at x, y, a hair below it"""
    h,p,n,i=o.ray_cast(V((x,y,60)),V((0,0,-1)));return p.z-.06
def resv():
    a=[poly('a',[(-9.6,-7),(6.5,-10),(9.4,-4.4),(5.6,1.4),(4.4,9),(-3,9.6),(-11,5)],11,'cloud',0,None,(-55.4,4,-21)),poly('a',[(-9,2),(4,-3),(4.6,5),(2,8.6),(-3,9.2),(-10,5)],4,'cloud',0,None,(-55.4,4,-12)),box('a',(-46.6,-7,-19),(6,4,1.2),'cloud',0)]+[box('a',(x,11.4,-10.2),(3.2,8.4,.9),'cloud',0) for x in(-64.9,-55.2)]
    T_=cast('r',a,'cloud',.4,12,.6);p=(-59.2,9.6,-8);lathe('r',[(3.2,-1),(3.2,.7),(2.9,1),(1.2,1.1),(0,1.1)],p,(0,0,1),'cloud',36)
    port('reservoir_hose',0,1.4,1.2,'cloud');seat_((-45.6,-7,-18.2),(0,0,1),1.0,1.4,'cloud');bolt((-45.6,-7,-18.2),(0,0,1),1.4,'zinc')
    for x in(-64.9,-55.2):bolt((x,14.2,-9.78),(0,0,1),1.4,'zinc',.8,1.3);lathe('r',[(.75,0),(.75,1.2),(0,1.2)],(x,14.2,-11.6),(0,0,1),'zinc',20)
    [box('r',(p.x,p.y,p.z+4),(2.4,2.4,8),'cloud',.2) for p in(at('body.coolant_reservoir.1'),at('body.coolant_reservoir.2'))]
    text('r','COOLANT',(-52.2,-1.4,on_top(T_,-52.2,-1.4)),1.3,Matrix.Rotation(1.25,3,'Z'),'cloud',FA,.06);text('r','BP8J',(-50.4,1.4,on_top(T_,-50.4,1.4)),1.8,Matrix.Rotation(1.25,3,'Z'),'cloud',FA,.06)
group('coolant_reservoir',resv)
def canister():
    c=(-43.9,7.4,-23.0);lathe('k',[(4.6,0),(4.7,.8),(4.7,7.6),(4.3,8.5),(0,8.8)],c,(0,0,1),'metalblk',40);lathe('k',[(4.85,.0),(4.85,.7),(4.7,.7)],c,(0,0,1),'steel',40)
    port('purge_tank_hose',1,.8,1.4,'metalblk');port('canister_vapor_hose',0,.8,1.4,'metalblk')
group('purge_canister',lambda:(canister(),box('k',(-43.9,7.4,-25.05),(3,.5,4.9),'zinc',.1),box('k',(-43.9,7.4,-27.3),(3,2.5,.4),'zinc',.1),box('k',(-43.9,7.4,-23.1),(7,6,.5),'zinc',.1)))
def osep():
    a=[box('a',(-45.4,29.2,-19),(8,10,8),'plastic',0),tube('a',[(-46.2,30.2,-16),(-46.0,30.0,-12.4),(-44.8,28.4,-9.6)],1.4,'plastic',18),tube('a',[(-47.4,26,-17),(-47.4,23.4,-15.6),(-46.9,22.85,-14.7)],1.3,'plastic',18)]
    cast('o',a,'plastic',.3,5,.6);port('oil_separator_hose',1,1.0,None,'plastic',r=1.19);port('oil_separator_drain_hose',0,.8,None,'plastic')
group('oil_separator',lambda:(osep(),box('o',(-49.3,29.2,-11.4),(1.4,3,10),'zinc',.1)))
def absu():
    c=C4(610,65,-8);box('a',c+V((0,0,-1.5)),(9.4,5.6,3.4),'alu',.3);box('a',c+V((0,-.6,-7)),(9.6,6.2,8),'plastic',.5);box('a',c+V((.4,-3.6,-9)),(10.4,6,7),'plastic',.7)
    p,d=ends_of('abs_harness')[0];box('a',p+U(d)*.9,(2.6,2.6,2.6),'plastic',.2,rot(d))
    p,d=ends_of('brake_pipe_front_right')[0];box('a',(-45.5,p.y-.3,-8.9),(1.6,2.4,1.9),'alu',.2)
group('abs_unit',lambda:(absu(),box('a',(-51,54.8,-15),(7,2.4,.6),'zinc',.1),box('a',(-51,55.1,-17),(7,.8,5),'zinc',.1)))
def fuse():
    c=C4(365,75,-7)+V((1.35,-1.6,0));R=Matrix.Rotation(-.12,3,'Z');box('f',c+V((0,0,-4)),(13,13.5,8),'plastic',.8,R);box('f',c+V((0,0,.2)),(11.4,11.6,1.2),'plastic',.4,R)
    for i in range(6):box('f',c+V((-2.6+.1*i,4.2-i*1.6,.83)),(3,1,.04),'markw',0,R);box('f',c+V((-2.6+.1*i,4.2-i*1.6,.86)),(2.8,.8,.04),'plastic',0,R)
group('fuse_box',lambda:(fuse(),box('f',(-64,54.6,-12.4),(8,2.6,1.2),'zinc',.1)))
def vbr():
    b=C4(240,290,-10.6);box('f',b+V((1.3,-.5,0)),(6.4,3.4,1),'zinc',.15,Matrix.Rotation(-.4,3,'Z'));box('f',b+V((5,-6.6,-1)),(3,14,.7),'zinc',.1,Matrix.Rotation(.45,3,'Z'));box('f',(-61.6,17.2,-11.3),(3.4,6,.8),'zinc',.1)
    box('f',b+V((3.2,-3,-.5)),(5,5,.8),'zinc',.1);box('f',(-66,29.4,-10),(9,3,.5),'zinc',.1);p=at('body.valve_bracket');box('f',(p.x,p.y,p.z+8.15),(3,.7,16.3),'zinc',.1)
group('valve_bracket',vbr)
group('egr_boost_solenoid',lambda:(box('f',(-69.3,27.8,-8.4),(2.4,3.2,3.4),'plastic',.25),port('boost_sensor_solenoid_hose',0,1.0,1.0,'plastic')))
group('boost_sensor',lambda:(box('f',(-65.5,30.7,-8.4),(3.6,3,2.6),'plastic',.25),box('f',(-65.5,30.7,-7.06),(2.4,1.6,.06),'yellow',.01)))
group('vtcs_switch',lambda:(lathe('f',[(1.9,-2.2),(1.9,1.0),(1.5,1.4),(0,1.4)],(-60.0,28.4,-8.6),(0,0,1),'plastic',28),port('vtcs_switch_hose',0,.6,.9,'plastic'),tube('f',[(-60.19,26.38,-7.9),(-60.1,26.8,-7.6),(-60.0,27.6,-7.8)],.3,'plastic',12)))
group('purge_solenoid',lambda:(box('f',(-60.8,16.5,-8.4),(3.4,5,3.4),'plastic',.3),box('f',(-61.0,20.1,-8.4),(2.2,2.6,2),'plastic',.2),box('f',(-61,17,-10.4),(2.4,3.6,1.4),'plastic',.1),port('purge_tank_hose',0,1.8,1.2,'plastic'),port('purge_intake_hose',0,1.8,1.2,'plastic')))
def evap():
    a,b_=ends_of('purge_intake_hose')[1],ends_of('purge_check_valve_hose')[0];c=(a[0]+b_[0])/2
    lathe('e',[(0,-.3),(1.0,-.3),(1.1,-.15),(1.1,.15),(1.0,.3),(0,.3)],c,b_[0]-a[0],'plastic',28);port('purge_intake_hose',1,.3,1.1,'plastic');port('purge_check_valve_hose',0,.3,1.1,'plastic')
group('evap_check_valve',evap)
def damper():
    lathe('d',[(0,0),(2.2,0),(2.5,.3),(2.5,2.2),(2.2,2.6),(0,2.6)],(-37,15.5,-21.6),(0,0,1),'zinc',36);box('d',(-39,15.5,-21.8),(6.4,3,.5),'zinc',.1);box('d',(-42,15.5,-24.55),(.5,3,5.9),'zinc',.1);box('d',(-42,15.5,-27.3),(2.5,3,.4),'zinc',.1)
    for i,e in(('fuel_feed_hose_rear',1),('fuel_feed_hose_front',0)):p,d=ends_of(i)[e];tube('d',[(p.x,p.y,-20),(p.x,p.y,-18),p],.32,'steel',14);port(i,e,.2,.8,'steel',r=.28)
group('pulsation_damper',damper)
def vtcs():
    p=at('manifold.vtcs_valve');box('v',p+V((-2.1,0,.1)),(3.9,2.4,2.2),'plastic',.25);box('v',p+V((-.12,0,.1)),(.24,2.4,3.2),'zinc',.05);port('vtcs_control_hose',0,.9,.8,'plastic');port('vtcs_supply_hose',0,.8,.8,'plastic')
    lathe('v',[(0,-3.6),(1.6,-3.5),(2.1,-3),(2.2,-2),(2.35,-1.9),(2.35,-1.5),(2.1,-1.4),(1.4,-.8),(0,-.8)],(-15.2,2.2,-18.4),(0,0,1),'zinc',32);port('vtcs_control_hose',1,1.0,.8,'zinc');box('v',(-16.0,5.6,-20.4),(4.8,6.2,.5),'zinc',.08)
group('vtcs_valves',vtcs)
def rightstuff():
    c=C3(385,60,-9);a=[box('a',c+V((0,2,-5)),(11,11,10),'cloud',0),lathe('a',[(4,-6),(4,2.4),(3.4,3.2),(0,3.2)],c+V((-.4,3,0)),(0,0,1),'cloud')];cast('w',a,'cloud',.4,9,.6)
    q=P0(1105,125,-4);lathe('w',[(2.3,-3),(2.3,.6),(2,.9),(0,1)],q,(0,0,1),'cloud',32);tube('w',[q+V((0,0,-2)),q+V((0,-4,-7))],2.0,'cloud',28)
    p,d=ends_of('washer_hose')[0];lathe('w',[(1.1,-2),(1.1,1.4),(0,1.4)],p+V((-.6,-.4,-1.6)),(0,0,1),'plastic',22);port('washer_hose',0,.8,.8,'plastic')
group('washer_tank',lambda:(rightstuff(),box('w',(30.2,48,-13),(1.3,15.6,.6),'zinc',.1)))
def ballast():
    h=P0(1452,262,-3);R=Matrix.Rotation(.1,3,'Z');box('w',h,(10.5,8.2,3.4),'grey',.6,R,3);box('w',h+V((0,0,1.74)),(7.4,5.4,.06),'plastic',.02,R);box('w',h+V((-1.8,.3,1.78)),(2.4,2,.06),'blue',.01,R);box('w',h+V((0,-2.3,1.78)),(7.4,.9,.06),'blue',.01,R)
    box('w',(64.3,22,-4.95),(10.8,17,.5),'zinc',.1);box('w',(66.4,26,-5.6),(3,5,1.4),'zinc',.1)
group('xenon_ballast',ballast)
def igniter():
    R=Matrix.Rotation(.1,3,'Z')
    g=P0(1482,362,-3.6);box('w',g,(8,5,2.4),'plastic',.4,R);box('w',g+V((0,.6,1.24)),(6.4,1.2,.05),'yellow',.01,R);lathe('w',[(.7,0),(0,.03)],g+V((-1.8,1.7,1.25)),(0,0,1),'wirered',18)
group('xenon_igniter',igniter)
def dbracket():
    poly('w',[(-6,-9),(-4.6,-9),(-4.6,-3),(1,-3),(1,5),(3,5),(3,8),(1.6,8),(1.6,6.4),(-.4,6.4),(-.4,-1.6),(-6,-1.6)],2.2,'metalblk',.2,None,C3(800,700,-14));c=C3(800,700,-14);box('w',c+V((.4,1.5,-6.4)),(1.2,3,13.4),'metalblk',.15)
group('duct_bracket',dbracket)
def psres():
    w=(41.7,-9.3,-25);lathe('w',[(0,-8),(4.2,-8),(4.5,-7.4),(4.6,-3.6),(4.1,-2),(2.6,-1),(0,-1)],w,(0,0,1),'metalblk',40);lathe('w',[(2.1,-1),(2.1,1),(1.7,1.4),(0,1.4)],w,(0,0,1),'dark',28);box('w',V(w)+V((0,0,1.7)),(2.6,3.8,.7),'dark',.25)
    port('ps_suction_hose',0,1.6,None,'steel',back=1.5);port('ps_reservoir_return_hose',1,1.6,None,'steel',back=2.6)
group('power_steering_reservoir',lambda:(psres(),box('w',(47,-9.3,-26.6),(5,3,.6),'zinc',.1)))
def brakes():
    d=P0(1240,118,-4.6);lathe('w',[(3.8,0),(3.9,.2),(3.9,2.6),(3.5,2.9),(0,3)],d,(0,0,1),'dark',48,lambda a,r,h:1+(.012*math.cos(30*a) if r>3.7 else 0));lathe('w',[(0,-6.7),(3.4,-6.7),(3.5,-6.5),(3.7,-5.6),(3.7,0)],d,(0,0,1),'cloud',36);lathe('w',[(2,-11),(2,-6.5)],d,(0,0,1),'alu',24)
    a=[lathe('a',[(0,0),(2.0,0),(2.3,.4),(2.3,5)],(48.6,45.6,-17.4),(0,1,0),'alu')];cast('w',a,'alu',.2,3);q=V((49.0,46.3,-16.7));e=V((50.4,45.9,-15.0));lathe('w',[(.9,0),(.9,(e-q).length-.1),(.8,(e-q).length),(0,(e-q).length)],q,e-q,'alu',28)
group('brake_master_cylinder',brakes)
def booster():
    lathe('w',[(0,0),(3,0),(7.4,.5),(8.2,1.6),(8.4,2.2),(8.4,5.6),(0,5.6)],(50,50.2,-20),(0,1,0),'metalblk',56)
    p,e=ends_of('brake_vacuum_hose_booster')[1];port('brake_vacuum_hose_booster',1,.3,None,'plastic');tube('w',[p,p+U(e)*.9,V((52.9,48.2,-15.2)),V((52.8,50.8,-15.6))],.75,'plastic',18)
group('brake_booster',booster)
def clutchmc():
    e=P0(1372,118,-5);lathe('w',[(0,-6.1),(2.4,-6),(2.4,-1),(2.9,-.8),(2.9,1),(2.3,1.3),(1,1.4),(0,1.4)],e,(0,0,1),'dark',36);lathe('w',[(1.4,-10),(1.4,-5.9)],e,(0,0,1),'alu',22)
    a=[lathe('a',[(0,0),(1.7,0),(1.7,12)],(61.66,43.6,-14.4),(0,1,0),'alu')];cast('w',a,'alu',.2,3);q=V((61.8,44.6,-14.4));e=V((64.0,45.8,-9.6));lathe('w',[(1.2,0),(1.2,(e-q).length-.15),(1.05,(e-q).length),(0,(e-q).length)],q,e-q,'alu',28);box('w',(61.66,55,-14.4),(6,.8,5),'zinc',.2)
group('clutch_master_cylinder',clutchmc)
def bjoint():
    box('j',(35.75,49.6,-18.2),(4.6,2.6,3.4),'brass',.25);box('j',(35.75,52.4,-18.6),(6,.4,5.4),'zinc',.1);box('j',(35.75,54,-20.8),(5,3.6,.4),'zinc',.1);box('j',(35.75,51.6,-18.4),(2,2,1.6),'zinc',.1)
group('brake_pipe_joint',bjoint)
def gst():
    b=(-34.5,-10.4,-17.5);box('l',b,(4.6,3.4,1.6),'castdk',.3);bolt(V(b)+V((0,0,.8)),(0,0,1),1.4,'zinc');lathe('l',[(1.7,0),(1.7,1.4),(0,1.5)],V(b)+V((.4,2.4,.6)),(0,0,1),'wirered',24);lathe('l',[(1.5,1.4),(1.5,2),(0,2)],V(b)+V((.4,2.4,.6)),(0,0,1),'markw',24)
    box('l',(-35.6,-12.6,-22.0),(1.2,1.6,8.6),'castdk',.2);tube('l',[(-35.6,-12.6,-26.0),(-37.2,-12.6,-26.9),(-39.4,-12.6,-27.22),(-43.4,-12.6,-27.22)],.28,'zinc',12,flat=3.2)
group('front_bracket',gst)
def lamps():
    for s in(-1,1):box('h',(s*58,-31,-22.4),(20,11,8.4),'plastic',1.2,Matrix.Rotation(s*.55,3,'Z'),3);box('h',(s*56,-28.6,-16.9),(4,3,3.6),'metalblk',.2)
group('headlamps',lamps)
# ================= remodeled parts: each takes the place of the one of the same name
names,new=[],[]
for f_ in('remodel','brake_master_open'):                                                                 # the second one: master cylinder with an open reservoir and its cap
    with bpy.data.libraries.load(f'{drive.A.ROOT}/parts/{f_}.blend') as(a,b):names+=a.objects;b.objects=list(a.objects)
    new+=b.objects
for n,o in zip(names,new):
    old=bpy.data.objects.get(n)
    if old and old is not o:bpy.data.objects.remove(old)
    o.name=n;lib.col.objects.link(o)
    for q in o.material_slots:
        k=q.material.name.split('.')[0]
        if k in MATS:q.material=MATS[k]
# ================= save
for o in list(lib.col.objects):
    if o.type!='MESH':continue
    o['sys']='solids'
    if not o.get('finished'):finalize(o)
print('SOLIDS',len(lib.col.objects),sum(len(o.data.polygons) for o in lib.col.objects))
for m in bpy.data.materials:m.use_fake_user=True   # keep the ones only the lines use
os.makedirs(WORK,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=WORK+'/solids.blend')
