"""Writes jobs/spare/anchors.json and kinds.json: where every part of this folder sits. World cm.
Run (from model-src): python3 jobs/spare/model/joints.py"""
import json,os,numpy as np
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J={}
def j(k,a,b,t,at,d,size,by,src='estimate',**o):J[k]=dict(a=a,b=b,type=t,at=[round(float(q),2) for q in at],dir=[round(float(q),3) for q in d],size=size,src=src,by=by,**o)
unit=lambda v:np.array(v,float)/np.linalg.norm(v)
C=np.array((2.6,288.6,-29.9));AX=unit((.009,.129,.992))                             # spare in the trunk (scan)
OWN='manual owner 7-3, 7-4, 7-5; place from the scan'
# ---- in the trunk
j('spare_tire.wheel','spare_wheel','spare_tire','plug',C+AX*2.6+(-20.6,0,.19),(-1,0,.01),2,'itself',OWN)
j('spare_tire.floor','trunk_floor','spare_tire','rest',(18.6,273.4,-35.3),AX,2,'rests',OWN,open=False)
j('spare_wheel.floor','trunk_floor','spare_wheel','face',C-AX*7.33+(-20.4,0,.19),AX,2,['spare_hold_down'],OWN)
j('spare_hold_down.wheel','spare_wheel','spare_hold_down','rest',C-AX*.65+(-2.7,0,.02),AX,2,'rests',OWN,open=False)
j('spare_hold_down.floor','trunk_floor','spare_hold_down','thread',C-AX*6.3,AX,.8,'itself',OWN)
w=unit((.016,-.208,-.978))
j('spare_jack_bracket.floor','trunk_floor','spare_jack_bracket','weld',(-25.3,285.2,-37.62),(0,.13,.99),2,'weld',OWN)
j('spare_jack.bracket','spare_jack_bracket','spare_jack','face',(-25.26,289.87,-33.39),-w,1.5,['spare_jack_wing_bolt'],OWN)
j('spare_jack_wing_bolt.bracket','spare_jack_bracket','spare_jack_wing_bolt','thread',(-25.25,289.73,-34.07),w,.8,'itself',OWN)
j('spare_jack_wing_bolt.jack','spare_jack','spare_jack_wing_bolt','rest',(-25.35,291.0,-28.0),-w,1.2,'rests',OWN,open=False)
j('spare_jack_handle.tire','spare_tire','spare_jack_handle','rest',(-21.24,285.4,-26.8),(-1,0,.3),1,'rests',OWN,open=False)
j('spare_lug_wrench.floor','trunk_floor','spare_lug_wrench','rest',(62.7,284.2,-32.9),(0,0,1),2,'rests',open=False)
j('spare_trunk_mat.floor','trunk_floor','spare_trunk_mat','rest',(20,240.5,-21.2),(0,0,1),10,'rests',open=False)
j('spare_hold_wrench.bolt','spare_hold_down','spare_hold_wrench','bore',C+AX*.0,AX,2.1,'itself',OWN)
x_=unit(np.cross((0,1,0),AX));y_=np.cross(AX,x_);t_=np.radians(46.9);up=x_*np.cos(t_)+y_*np.sin(t_)      # towards the valve, as in x_spare_wheel.py
VA=(.26,18.2,(.925,-.38))                                                          # valve: height over the middle, radius, direction (out, up)
j('spare_valve.wheel','spare_wheel','spare_valve','plug',C+AX*VA[0]+up*VA[1],AX*VA[2][0]+up*VA[2][1],1.1,'itself')
# ---- on the car
for e,(hx,y),stud in(('front',(74.75,17.7),'front_wheel_studs'),('rear',(76.0,244.2),'rear_wheel_studs')):
    z=-45.3;m=f'spare_mounted_{e}'
    j(f'{m}.hub',f'{e}_brake_disc',m,'face',(hx,y,z),(1,0,0),8,[f'lug_nuts_{e}'],'manual owner 7-8, 7-9')
    j(f'{m}_tire.wheel',m,f'{m}_tire','plug',(hx+3.6,y,z+20.6),(0,0,1),2,'itself','manual owner 7-8')
    j(f'{m}_valve.wheel',m,f'{m}_valve','plug',(hx+1+VA[0],y,z+VA[1]),(VA[2][0],0,VA[2][1]),1.1,'itself')
    j(f'lug_wrench_{e}.nut',f'lug_nuts_{e}',f'lug_wrench_{e}','bore',(hx+2.35,y+3.54,z+3.54),(1,0,0),2.1,'itself','manual owner 7-6')
# ---- jack under the sill
for e,y in(('front',95.0),('rear',193.9)):
    p=f'sill_jack_{e}_';S='manual owner 7-6, 7-7'
    j(p+'saddle.sill','sill_left',p+'saddle','rest',(70.3,y,-61.0),(0,0,-1),3,'rests',S,open=False)
    for q,x in(('a',67.7),('b',70.5)):
        j(p+f'upper_{q}.saddle',p+'saddle',p+f'upper_{q}','bore',(x,y+1.98,-63.15),(0,1,0),.8,'itself')
        j(p+f'lower_{q}.base',p+'base',p+f'lower_{q}','bore',(x,y+2.24,-72.15),(0,1,0),.8,'itself')
    for q,x in(('a',55.72),('b',82.48)):
        j(p+f'nut_{q}.upper',p+f'upper_{q}',p+f'nut_{q}','bore',(x,y+1.98,-67.65),(0,1,0),.9,'itself')
        j(p+f'nut_{q}.lower',p+f'lower_{q}',p+f'nut_{q}','bore',(x,y+2.24,-67.65),(0,1,0),.9,'itself')
        j(p+f'screw.nut_{q}',p+f'nut_{q}',p+'screw','thread' if q=='a' else 'bore',(x,y,-67.65),(1,0,0),1.0,'itself')
    j(p+'handle.screw',p+'screw',p+'handle','bore',(85.21,y,-67.65),(.87,0,.5),.94,'itself')
for e,y in(('front',17.7),('rear',244.2)):
    j(f'diagonal_chocks_{e}.tire',f'tire_{e}_r',f'diagonal_chocks_{e}','rest',(-71.5,y,-74.5),(0,0,-1),20,'rests','manual owner 7-6',open=False)
def kinds():
    parts={v['b'] for v in J.values()}|{'sill_jack_front_base','sill_jack_rear_base'};F={'spare_hold_down','spare_jack_wing_bolt'};soft={'spare_trunk_mat'};sets={'diagonal_chocks_front','diagonal_chocks_rear'}
    return dict(solid=sorted(parts-F-soft-sets),set=sorted(sets),fastener=sorted(F),soft=sorted(soft))
def app_poses():
    """data/spare/poses.js: the jack under the sill, one entry for each moving part"""
    P=json.load(open(HERE+'/model/poses.json'));part=lambda n,E:'sillJack'+E+''.join(q.capitalize() for q in n.split('_')[3:] if q!='base')
    n=lambda v:'['+', '.join(f'{round(q,4)+0:g}' for q in v)+']';o=['// The car\'s own jack under the sill: slides in, touches, car raised. Written by car-src/mx5-mazdaspeed-2005/jobs/spare/model/joints.py from the model\'s poses.json: change the places there.','export default {']
    for e in('front','rear'):
        E=e.capitalize();o.append(f'  {E}: {{')
        for k in('low','home','up'):o.append(f'    {k}: ['+', '.join("{ parts: ['"+part(q['parts'][0],E)+"'], pivot: "+n(q['pivot'])+", axis: "+n(q['axis'])+f", deg: {round(q['deg'],3)+0:g}, move: "+n(q['move'])+' }' for q in P[e][k])+'],')
        o.append('  },')
    return '\n'.join(o+['};',''])
if __name__=='__main__':
    MS=os.path.dirname(os.path.dirname(HERE));d=f'{MS}/../../cars/{os.path.basename(MS)}/data/spare';os.makedirs(d,exist_ok=True);open(d+'/poses.js','w').write(app_poses())
    for n,d in(('anchors',J),('kinds',kinds())):open(f'{HERE}/{n}.json','w').write(json.dumps(d,indent=1)+'\n')
    print(len(J),'joints',{k:len(v) for k,v in kinds().items()})
