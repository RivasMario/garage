from look import *
L=dict(lo=(-80,200,-40),hi=(80,330,12))
V('q1',(.6,.3,.7),(-46,257,2),32,hide=['trunk_opening_frame','rear_bulkhead','top_well'],lo=(-75,225,-34),hi=(-30,300,16))
V('q2',(0,-.82,.57),(-39.4,233,-11),12,lo=(-60,205,-25),hi=(-20,250,0))
V('q3',(-.3,-.5,.8),(48,293,-4),34,lo=(20,240,-34),hi=(80,318,2.9),hide=['trunk_opening_frame'])
V('q4',(.5,-.4,.75),(-54,285,-14),38,lo=(-75,240,-34),hi=(-30,300,2.9),hide=['trunk_opening_frame','trunk_h'])
V('q5',(-.8,.0,.6),(54,232,-12),46,lo=(35,216.5,-34),hi=(80,275,-1),hide=['trunk_opening_frame','trunk_h','top_well','rear_bulkhead'])
V('q6',(-.6,-.5,.6),(62,200,-14),26,lo=(40,186,-34),hi=(66.2,218,4),hide=['sill','lock'])
grid_('q',6)
