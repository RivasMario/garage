from look import *
import shutil
nt=['trunk_opening_frame']
V('01_from_above_rear',(.25,.75,.9),(0,250,-10),150,(1500,1000),lo=(-80,185,-60),hi=(80,330,3),hide=nt+['top_well','rear_bulkhead'])
V('02_from_passenger_side',(-1,.05,.25),(-50,190,-25),270,(1700,700),only=['trunk_floor','rear_floor','gearbox','rear_wheelhouse_right','trunk_hinges_r','rear_bulkhead'])
V('03_from_below',(.05,-.1,-1),(0,150,-50),200,(900,1300),only=['gearbox','body','rear_floor','trunk_floor'])
V('04_battery',(-.5,-.4,.75),(-54,285,-14),38,lo=(-75,240,-34),hi=(-30,300,2.9),hide=nt+['trunk_h'])
V('05_driver_belt_pocket',(-.6,-.5,.6),(62,200,-14),26,lo=(40,186,-34),hi=(66.2,218,4),hide=['sill','lock'])
V('06_hinge_loop',(-1,.1,.25),(-43,257,3),28,lo=(-75,225,-34),hi=(-38,300,16))
V('07_rear_grounds',(0,-.82,.57),(-39.4,233,-11),12,lo=(-60,205,-25),hi=(-20,250,0))
V('08_driver_tail_lamp',(-.3,-.5,.8),(48,293,-4),36,lo=(20,240,-34),hi=(80,318,2.9),hide=nt)
V('09_reversing_switch',(-1,-.3,-.5),(-14,76,-50),40,lo=(-30,55,-70),hi=(10,120,-30),only=['gearbox','body','rear_floor'])
V('10_relay',(-.7,-.5,.8),(50,267,-15),18,lo=(35,216,-34),hi=(80,290,-1),hide=nt+['trunk_h','top_well','rear_bulkhead'])
import glob
for f in glob.glob('/root/pl/z4/r3/w/[01][0-9]_*.png'):shutil.move(f,'/root/pl/z4/r3/pictures/'+f.split('/')[-1])
