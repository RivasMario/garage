"""The one place where cabin joints get their positions (writes place.json and anchors.json). Driver's side; graph.py mirrors to _r.
z0 = floor sheet top. Everything standing on the floor is written as z0 + height."""
import json,os
C=os.path.dirname(os.path.abspath(__file__))
z0=-54.75      # floor sheet, from incoming/rear-body/rear_if.py
zs=-48.75      # base of the seat group; feet stand on the beams at zs+2
S=(0,0,0)
J={}
def j(i,a,b,t,at,d,size,by,src,note=''):
    J[i]=dict(a=a,b=b,type=t,at=[round(at[k]+S[k],3) for k in range(3)],dir=d,size=size,src=src,by=by);
    if note:J[i]['note']=note
UP=[0,0,1];DN=[0,0,-1];OUT=[1,0,0];IN=[-1,0,0]
# seat on the floor
for n,x,y in(('fi',28.5,119),('fo',57,119),('ri',28.5,163),('ro',57,163)):
    j(f'seat.slide.floor.{n}','rear_floor','seat_slide','face',(x,y,zs+2),UP,3,['seat_bolts'],'manual 4423 (four bolts), places estimate','foot of the slide rail on the raised pad of the floor')
    j(f'seat.bolts.{n}','rear_floor','seat_bolts','thread',(x,y,zs+2),UP,1.0,'itself','manual 4423, 38-51 Nm (28-38 ft-lb)')
for n,x,y in(('fi',28.5,126),('fo',57,126),('ri',28.5,156),('ro',57,156)):
    j(f'seat.frame.slide.{n}','seat_slide','seat_frame','face',(x,y,zs+7),UP,3,['seat_frame_bolts'],'manual 4424 (drawing), places estimate','pan sits on top of the upper rails')
    j(f'seat.frame_bolts.{n}','seat_slide','seat_frame_bolts','thread',(x,y,zs+7),DN,.8,'itself','manual 4424 (drawing), places estimate','heads under the upper rail flange')
j('seat.cushion.frame','seat_frame','seat_cushion','face',(37.5,140,zs+9),UP,[36,36],'itself','manual 4424','foam and cover hook round the edge of the pan; pan top zs+9')
j('seat.recliner.frame','seat_frame','seat_recliner','face',(60.2,160,zs+12),OUT,6,['seat_recliner_bolts'],'manual 4424, 37-53 Nm','recliner knuckle, outboard side only, lower arm on the upturned side of the pan')
j('seat.recliner.back','seat_recliner','seat_back','face',(60.2,171,zs+24),IN,5,['seat_recliner_bolts'],'manual 4424, 37-53 Nm','upper arm on the side of the back frame; the back has a flat pad here')
for n,y,z in(('l1',156,12),('l2',163,12),('u1',170,21.5),('u2',172.5,27)):
    j(f'seat.recliner_bolts.{n}','seat_frame' if n[0]=='l' else 'seat_back','seat_recliner_bolts','thread',(60.2,y,zs+z),OUT,.9,'itself','manual 4424 (drawing), number estimate')
j('seat.hinge.inner','seat_frame','seat_back','bore',(14.3,167,zs+14),IN,2.2,['seat_hinge_bolt'],'manual 4424','inner hinge: bushing and silencer in the upturned ear of the pan; same turning axis as the recliner')
j('seat.hinge_bolt','seat_back','seat_hinge_bolt','thread',(14.3,167,zs+14),IN,.9,'itself','manual 4424')
j('seat.hinge_cover','seat_frame','seat_hinge_cover','face',(13.6,167,zs+14),IN,4,'itself','manual 4424','plastic cap over the inner hinge')
j('seat.recliner_cover','seat_recliner','seat_recliner_cover','face',(62.0,162,zs+13),OUT,6,['seat_recliner_cover_screw'],'manual 4424','long lower cover, one screw and a hook at the top')
j('seat.recliner_cover_screw','seat_recliner','seat_recliner_cover_screw','thread',(62.6,157,zs+12),OUT,.45,'itself','manual 4424')
j('seat.recliner_knuckle','seat_recliner','seat_recliner_knuckle','face',(62.0,171.5,zs+25),OUT,5,['seat_recliner_knuckle_screw'],'manual 4424','upper cover on the back')
j('seat.recliner_knuckle_screw','seat_recliner','seat_recliner_knuckle_screw','thread',(62.6,172.5,zs+26),OUT,.45,'itself','manual 4424')
j('seat.recliner_lever','seat_recliner','seat_recliner_lever','bore',(62.0,165,zs+16),OUT,1.4,'itself','manual 4424')
j('belt.buckle','seat_frame','belt_buckle','face',(13.6,160,zs+12),IN,3,['belt_buckle_bolt'],'manual 4695','buckle strap on the inner side of the seat; red button about zs+24, y 152 (photo)')
j('belt.buckle_bolt','seat_frame','belt_buckle_bolt','thread',(13.2,160,zs+12),IN,1.1,'itself','manual 4695, 39-78 Nm (29-57 ft-lb)')
# seat belt
PIL='rear_quarter_inner_left'
j('belt.upper',PIL,'belt_guide','face',(60.5,209.9,6),UP,3,['belt_upper_bolt'],'manual 4697; place from scan','slotted guide on a long bolt with spacers, stands on the top plate of the tower')
j('belt.upper_bolt',PIL,'belt_upper_bolt','thread',(60.5,209.9,6),UP,1.1,'itself','manual 4697, 39-78 Nm (29-57 ft-lb)')
j('belt.retractor',PIL,'belt_retractor','face',(66.05,206.9,-20.6),IN,4,['belt_retractor_bolt','belt_retractor_screw'],'manual 4697, place estimate','in the pocket of the tower: x 55.7..66, y 202.9..215.9, floor z about -26')
j('belt.retractor_bolt',PIL,'belt_retractor_bolt','thread',(66.05,206.9,-20.6),IN,1.1,'itself','manual 4697, 39-78 Nm (29-57 ft-lb)')
j('belt.retractor_screw',PIL,'belt_retractor_screw','thread',(66.05,206.9,-6.6),IN,.6,'itself','manual 4697')
j('belt.lower',PIL,'belt_webbing','face',(66.05,197.4,-28.1),IN,3,['belt_lower_bolt'],'manual 4697, place estimate','lower end plate of the belt')
j('belt.lower_bolt',PIL,'belt_lower_bolt','thread',(66.05,197.4,-28.1),IN,1.1,'itself','manual 4697, 39-78 Nm (29-57 ft-lb)')
j('belt.webbing.reel','belt_retractor','belt_webbing','bore',(60.5,204.9,-10),UP,4.8,'itself','manual 4697','webbing leaves the reel upward, through the slot in the tower top')
j('belt.webbing.guide','belt_guide','belt_webbing','bore',(59,208.5,9),UP,4.8,'itself','manual 4697','webbing passes the slot of the guide')
j('belt.tongue','belt_webbing','belt_tongue','bore',(61.0,199.9,-8),[0,.43,.9],4.8,'itself','manual 4697','tongue parked on the hanging belt')
j('belt.bezel','trim_quarter','belt_bezel','face',(60.5,204.9,6.9),UP,[4,8],'itself','manual 4697','slot frame in the top of the quarter trim')
j('belt.anchor_cover','belt_guide','belt_anchor_cover','face',(60.5,209.9,9.15),UP,4,'itself','manual 4697','inner ribs of the cover stand on the plate of the guide')
# floor
j('trim.carpet.floor','rear_floor','trim_carpet','rest',(37,140,z0),UP,[40,60],'rests','manual 4530')
for n,p in(('tunnel_f',(12.3,122,-40.25)),('tunnel_r',(-12.3,122,-40.25)),('rear',(0,194,-33.3))):
    j(f'trim.carpet_fasteners.{n}','rear_floor','trim_carpet_fasteners','plug',p,UP if n=='rear' else ([.8,0,.6] if p[0]>0 else [-.8,0,.6]),.7,'itself','manual 4530 (three fasteners, places estimate)')
j('trim.carpet','rear_floor','trim_carpet','face',(0,194,-33.3),UP,3,['trim_carpet_fasteners'],'manual 4530','carpet held by the fasteners and by four tabs under the scuff plates')
j('trim.floor_mat','trim_carpet','trim_floor_mat','rest',(38,96,z0+1.2),UP,[36,40],'rests','photo','loose mat with the red Mazdaspeed mark, one per side')
j('trim.rear_mat','rear_bulkhead','trim_rear_mat','face',(0,200.5,-23.5),[0,-1,0],[110,18],['trim_rear_mat_fasteners'],'manual 4513, places estimate','carpet on the wall behind the seats')
for k,x in enumerate((-48,-24,0,24,48)):j(f'trim.rear_mat_fasteners.u{k+1}','rear_bulkhead','trim_rear_mat_fasteners','plug',(x,200.5,-17),[0,-1,0],.7,'itself','manual 4513 (count from drawing), places estimate')
for k,x in enumerate((-38,38)):j(f'trim.rear_mat_fasteners.l{k+1}','rear_bulkhead','trim_rear_mat_fasteners','plug',(x,200.5,-30),[0,-1,0],.7,'itself','manual 4513, places estimate')
# sill and sides
j('trim.scuff','sill_left','trim_scuff_plate','face',(66,134,-47.5),UP,[9,110],'itself','manual 4520 (clips A, C, pin B)','clips are moulded to the plate')
for n,y in(('a1',92),('a2',120),('a3',146),('a4',176)):j(f'trim.scuff.clip_{n}','sill_left','trim_scuff_plate','plug',(66,y,-47.5),UP,.8,'itself','manual 4520, places estimate')
j('trim.front_side','body','trim_front_side','face',(67,84,-32),IN,[14,26],['trim_front_side_fastener'],'manual 4516','kick panel in front of the door opening')
j('trim.front_side_fastener','body','trim_front_side_fastener','plug',(66.5,79,-22),IN,.7,'itself','manual 4516')
j('trim.quarter',PIL,'trim_quarter','face',(66.5,197,-20),IN,[10,35],['trim_quarter_bolt','trim_quarter_fastener'],'manual 4518','from the scuff plate up the rear door pillar and back along the side to the shelf')
j('trim.quarter_bolt',PIL,'trim_quarter_bolt','thread',(64,218,-10),IN,.6,'itself','manual 4518, place estimate')
j('trim.quarter_fastener',PIL,'trim_quarter_fastener','plug',(64,213,-13),IN,.7,'itself','manual 4518, place estimate')
# windshield side: seat on windshield_frame of incoming/exterior
j('trim.a_pillar','windshield_frame','trim_a_pillar','face',(66,112,22),IN,[3,20],'itself','manual 4517 (clips A x2, pins B x2, tab C)','fit at/dir to windshield_frame in ref/exterior.blend')
j('trim.header','windshield_frame','trim_header','face',(0,131,40),DN,[100,4],'itself','manual 4515 (4 clips A, 2 clips B, pin C)','same')
j('trim.visor','windshield_frame','trim_visor','face',(52,130,40),DN,3,['trim_visor_screws'],'manual 4515, place photo','same')
j('trim.visor_screws','windshield_frame','trim_visor_screws','thread',(52,130,40),DN,.5,'itself','estimate (2 screws)')
j('trim.mirror','windshield_glass','trim_mirror','face',(0,122,37),[0,.6,-.8],3,'itself','photo','stalk on the glass or header, see photos; correct a if it is the header')
# parking brake
j('trim.hbrake','rear_floor','trim_hbrake','face',(18,159.5,-42.6),UP,[3.4,11],['trim_hbrake_bolts'],'metal from rear-body; lever plane from scan','base plate on the flat tunnel shoulder, reaches out under the edge of the seat')
for n,y in(('f',156),('r',163)):j(f'trim.hbrake_bolts.{n}','rear_floor','trim_hbrake_bolts','thread',(18,y,-42.6),UP,.8,'itself','estimate')
# corrections found while modeling (round 1), dz = what they move with
def r1(f,dz=0,keep=None,sub={},dy=0,dx=0):
    for k,v in json.load(open(f'{C}/r1/{f}.joints.json')).items():
        if keep and k not in keep:continue
        v=json.loads(json.dumps(v));v['at']=[round(q+w,3) for q,w in zip(v['at'],(dx,dy,dz))];v.update(sub);J[k]=v
r1('seat_frame',1.25);r1('windshield_trim',dy=1.9)   # the outer body moved back 1.9 after these were modeled; assemble.py moves the meshes too
r1('side_trim',keep=['trim.front_side','trim.front_side_fastener','trim.front_side.clip_a','trim.front_side.pin_b1','trim.front_side.pin_b2','trim.scuff','trim.scuff.pin_b','trim.scuff.clip_c','trim.seaming_welt','trim.seaming_welt.front'])
r1('side_trim',keep=['trim.seaming_welt'],sub=dict(a=PIL))
r1('carpet',z0+50,keep=['trim.floor_mat','trim.floor_mat_r'])
r1('parking_brake',keep=['trim.hbrake_boot'],dx=-1.5)
j('trim.quarter',PIL,'trim_quarter','face',(66.05,197.5,-10),IN,[6,20],['trim_quarter_bolt','trim_quarter_fastener'],'manual 4518','from the scuff plate up the rear door pillar and back round the belt tower')
j('trim.quarter_bolt',PIL,'trim_quarter_bolt','thread',(55.7,213.4,.74),IN,.6,'itself','manual 4518, place estimate')
j('trim.quarter_fastener',PIL,'trim_quarter_fastener','plug',(55.7,207.5,.74),IN,.7,'itself','manual 4518, place estimate')
j('trim.quarter.clip_a1',PIL,'trim_quarter','plug',(66.05,195.5,-12),IN,.8,'itself','manual 4518 (clip A), place estimate','moulded clip')
j('trim.quarter.clip_a2',PIL,'trim_quarter','plug',(66.05,195.5,-40),IN,.8,'itself','manual 4518 (clip A), place estimate','moulded clip')
j('trim.quarter.pin_b1','sill_left','trim_quarter','plug',(65,181,-47.5),UP,.6,'itself','manual 4518 (pin B), place estimate','moulded pin')
j('trim.quarter.pin_b2',PIL,'trim_quarter','plug',(60.5,214.3,6),UP,.6,'itself','manual 4518 (pin B), place estimate','moulded pin into the top plate')
j('trim.quarter_cover','trim_quarter','trim_quarter_cover','face',(55,213.4,1),IN,[2.4,3.4],'itself','manual 4518 (cover), place estimate','small cap over the bolt')
# corrections of round 2
import glob
for f in sorted(glob.glob(C+'/out/*.r2.json')):J.update(json.load(open(f)))
J.pop('trim.hbrake_axis',None)
for k in J:
    if k.startswith('trim.hbrake'):J[k]['at'][1]=round(J[k]['at'][1]-4,3)      # lever 4 further forward than modeled, as in the scan (threads y 152 and 159); assemble.py moves the meshes
for k in('trim.hbrake_boot',):J[k]['at'][0]=10.91      # lever plane 1.5 further inboard than in round 2
P='front_pillar_left'
for k in('trim.front_side','trim.front_side_fastener','trim.front_side.clip_a','trim.front_side.pin_b1','trim.front_side.pin_b2'):J[k]['a']=P
w=J.pop('trim.seaming_welt.front');w.update(a=P,b='trim_seaming_welt_front');J['trim.seaming_welt_front']=w
J['trim.hbrake_cable'].update(type='plug',src='estimate')
J['trim.hbrake']['src']='estimate, lever plane from scan'
j('trim.visor_label','trim_visor','trim_visor_label','face',(16.4,125.3,34.3),[0,-1,0],3,'itself','photo','sticker')
for k in('trim.floor_mat','trim.floor_mat_r'):J[k].update(by='itself',note='nibbed rubber back grips the pile')
json.dump(dict(floor_z=z0,seat_z=zs,shift=list(S),seat=dict(width=48,x_mid=37.5,cushion_front_y=114,cushion_crown=[121,zs+19.5],cushion_rear_surface=[164,zs+11.5],turn_axis=[167,zs+14],back_angle_deg=25,back_front_surface=[[166,zs+13],[185,zs+55],[197,zs+81]],back_rear_limit='y 203.5 below z 13 (windbreaker)',head_width=27),
 sill_top_z=-47.5,door_opening_y=[75.6,191.4]),open(C+'/place.json','w'),indent=1)
json.dump(J,open(C+'/anchors.json','w'),indent=1);print(len(J),'joints')
