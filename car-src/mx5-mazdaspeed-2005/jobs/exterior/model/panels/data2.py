import bpy,numpy as np,re,json
D='/tmp/w/del4/';bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(D+'x_exterior.blend') as (s,d):d.objects=s.objects
BB={}
for o in d.objects:
    bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
for o in d.objects:
    v=np.array([o.matrix_world@x.co for x in o.data.vertices]);BB[o.name]=(v.min(0),v.max(0))
d_,p_=' , driver’s side'.replace(' ,',','),', passenger’s side'
C='check'
# id: name, nodes, text, specs, axis; '*' = one entry per side
L=[
('hood','Hood',['hood'],'Covers the engine bay. Opens on two hinges at the rear.'),
('hoodHinges','Hood hinges',['hood_hinges'],'Hold the hood to the body at its rear corners.'),
('hoodHingeBolts','Hood hinge bolts',['hood_hinge_bolts'],'Hold the hinges to the hood and the body. The holes are oversized, so the hood can be aligned.',[('Quantity','8, four on each side',C),('Torque','18.6–25.5 N·m',C)]),
('hoodStriker','Hood striker',['hood_striker'],'Loop that the hood lock catches.'),
('hoodStrikerBolts','Hood striker bolts',['hood_striker_bolts'],'Hold the striker to the hood.',[('Quantity','2',C),('Torque','18.6–25.5 N·m',C)]),
('hoodStops','Hood rubber stops',['hood_bumpers'],'Support the front corners of the closed hood. Turn them to set its height.',[('Quantity','2',C)]),
('washerNozzles','Windshield washer nozzles',['hood_washer_nozzles'],'Spray washer fluid onto the windshield.',[('Quantity','2',C)]),
('*frontFender','Front fender',['front_fender'],'Painted panel over the front wheel. Bolted on, so it can be replaced.'),
('*frontFenderBolts','Front fender bolts',['front_fender_bolts'],'Hold the fender to the body.',[('Quantity','9',C)]),
('*frontFenderNut','Front fender nut and clip',['front_fender_nut','front_fender_clip'],'Hold the rear of the fender to the door pillar.',[('Quantity','1 nut, 1 clip',C)]),
('*frontSplashShield','Front splash shield',['front_splash_shield'],'Plastic liner in the wheel arch. Keeps water and stones off the engine bay.'),
('*frontSplashShieldClips','Splash shield clips',['front_splash_shield_fasteners'],'Hold the shield to the fender and the body.',[('Quantity','9 per side',C)]),
('*rearFender','Rear fender',['rear_fender'],'Painted panel over the rear wheel. Welded to the body.'),
('rearDeck','Rear deck panel',['rear_deck'],'Painted strip between the soft top and the trunk lid. Welded to the rear fenders.'),
('fuelLid','Fuel filler lid',['fuel_lid'],'Covers the fuel cap.'),
('fuelLidBolts','Fuel filler lid bolts',['fuel_lid_bolts'],'Hold the lid hinge to the body.',[('Quantity','2'),('Torque','3.9–5.9 N·m',C)]),
('antenna','Antenna mast',['antenna'],'Receives radio.'),
('*sideStep','Side step molding',['side_step_molding'],'Plastic trim along the sill between the wheels.'),
('*sideStepClips','Side step molding clips',['side_step_clips','side_step_fasteners'],'Hold the molding to the sill.',[('Quantity','15 clips, 2 fasteners',C)]),
('trunkLid','Trunk lid',['trunk_lid'],'Covers the trunk. Carries the spoiler and the high brake lamp.'),
('rearSpoiler','Rear spoiler',['rear_spoiler'],'Mazdaspeed spoiler on the edge of the trunk lid.'),
('spoilerNuts','Rear spoiler nuts',['spoiler_nuts'],'Hold the spoiler from inside the trunk lid.',[('Quantity','4',C)]),
('highBrakeLamp','High brake lamp',['high_brake_lamp'],'Third brake light in the middle of the spoiler.'),
('trunkBadges','Trunk lid badges',['trunk_emblem','badge_mx5','badge_mazdaspeed'],'Mazda emblem, MX-5 and MAZDASPEED badges, held by adhesive.'),
('*trunkHinge','Trunk lid hinge',['trunk_hinges'],'Holds the trunk lid to the body and lets it open.'),
('*trunkHingeNuts','Trunk lid hinge nuts',['trunk_hinge_nuts'],'Hold the hinge to the lid and the body. Loosen them to align the lid.',[('Quantity','4',C),('Torque','8.8–12.7 N·m',C)]),
('rearBumper','Rear bumper cover',['rear_bumper_cover'],'Painted plastic skin of the rear end. Holds the lip, side markers and license plate.'),
('rearLip','Rear lower lip',['rear_lip'],'Mazdaspeed lip under the rear bumper cover.'),
('rearLipScrews','Rear lower lip screws and nuts',['rear_lip_screws','rear_lip_nuts'],'Hold the lip to the bottom edge of the bumper cover.',[('Quantity','6 screws, 6 nuts',C)]),
('rearValance','Rear lower panel',['rear_valance'],'Black panel between the ends of the rear lip, with room for the exhaust tip.'),
('rearBumperBeam','Rear bumper reinforcement',['rear_bumper_reinforcement'],'Beam behind the rear bumper cover. Takes light impacts and supports the cover.'),
('rearBumperBeamNuts','Rear bumper reinforcement nuts',['rear_bumper_reinforcement_nuts'],'Hold the reinforcement to the rear of the body.',[('Quantity','8, four on each side',C),('Torque','16–22 N·m')]),
('rearBumperFasteners','Rear bumper cover fasteners',['rear_bumper_corner_clips','rear_bumper_arch_bolts','rear_bumper_lower_bolts','rear_bumper_beam_clips','rear_bumper_snaps'],'Hold the cover at the corners, in the wheel arches and along the bottom.',[('Quantity','4 bolts, 6 clips',C)]),
('plateScrews','License plate recess screws',['rear_bumper_plate_screws'],'Hold the bumper cover to the body behind the license plate.',[('Quantity','2',C)]),
('*sideMarkerRear','Rear side marker',['side_marker_rear'],'Red marker light in the rear bumper cover.'),
('sideMarkerRearScrews','Rear side marker screws',['side_marker_rear_screws'],'Hold the rear side markers to the bumper cover.',[('Quantity','4, two on each side',C)]),
('*tailLamp','Tail lamp',['tail_lamp'],'Tail light, brake light, turn signal and backup light in one housing.'),
('*tailLampFasteners','Tail lamp screw and nuts',['tail_lamp_screw','tail_lamp_nuts'],'Hold the lamp. The screw is under the trunk lid, the nuts are inside the trunk.',[('Quantity','1 screw, 2 nuts',C)]),
('windshield','Windshield',['windshield_glass'],'Laminated glass, glued to its frame.'),
('windshieldFrame','Windshield frame',['windshield_frame'],'Steel frame around the windshield. The soft top latches to its upper edge.'),
('*windshieldSideSeal','Windshield pillar seal',['windshield_side_seal'],'Rubber strip that seals the side window against the windshield frame.'),
('windshieldMolding','Windshield molding',['windshield_molding'],'Rubber strip that closes the gap between the glass and the frame.'),
('windshieldSpacers','Windshield spacers',['windshield_spacers'],'Support the lower edge of the glass while the adhesive cures.',[('Quantity','2')]),
('cowlGrille','Cowl grille',['cowl_grille'],'Covers the wiper linkage and lets fresh air into the heater.'),
('cowlGrilleScrews','Cowl grille screws and caps',['cowl_grille_screws','cowl_caps'],'Hold the cowl grille. Pull the caps off to reach the screws.',[('Quantity','7 screws, 7 caps',C)]),
('wiperArms','Wiper arms and blades',['wiper_arms'],'Wipe the windshield.'),
('softTop','Soft top cover',['soft_top'],'Cloth roof, shown closed.'),
('softTopWindow','Rear window',['soft_top_window'],'Glass rear window with defroster, bonded into the soft top.'),
('rainRail','Rain rail',['rain_rail'],'Leads water from the rear edge of the soft top to the body drains.'),
('rainRailPlates','Soft top set plates and nuts',['rain_rail_plates','rain_rail_nuts'],'Clamp the rear edge of the soft top and the rain rail to the body.',[('Quantity','15 nuts',C)]),
('*beltlineCover','Beltline cover',['beltline_covers','beltline_cover_screws'],'Covers the corner of the soft top behind the door.'),
]
P=[];T=[];O=[];used=set()
def add(i,n,nodes,t,sp,r=False):
    used.update(nodes);a,b=BB[nodes[0]];c=(a+b)/2
    if not r and b[0]>20 and a[0]<-20 and b[0]-a[0]<2*b[0]+2 and nodes[0] not in BIG:c[0]=b[0]-3
    u=[c[0]/10,c[2]/10,-c[1]/10];s=''
    if sp:s=', specs: ['+', '.join('['+', '.join(f"'{x}'" for x in q)+']' for q in sp)+']'
    P.append(f"  {i}: {{ name: '{n}', file: 'exterior', nodes: [{', '.join(repr(x) for x in nodes)}], anchor: [{u[0]:.2f}, {u[1]:.2f}, {u[2]:.2f}]{s} }},");T.append(f"  {i}: {{ does: '{t}' }},")
BIG={'hood','rear_deck','trunk_lid','rear_spoiler','rear_bumper_cover','rear_lip','rear_valance','rear_bumper_reinforcement','windshield_glass','windshield_frame','windshield_molding','cowl_grille','soft_top','soft_top_window','rain_rail','wiper_arms'}
for e in L:
    i,n,no,t=e[:4];sp=e[4] if len(e)>4 else None
    if i[0]=='*':
        i=i[1:];add(i,n+d_,no,t,sp);add(i+'R',n+p_,[x+'_r' for x in no],t,sp,True)
    else:add(i,n,no,t,sp)
S='/mnt/project-files/garage-app/incoming/exterior/'
for f,X in(('parts.js',P),('details.js',T)):
    s=open('/tmp/w/deliver_v1_'+f).read() if 0 else open(S+f).read();s=s.split("  hood: {")[0].rstrip();s=s[:-2].rstrip() if s.endswith('};') else s
    open(D+f,'w').write(s+'\n'+'\n'.join(X)+'\n};\n')
known=set(re.findall(r"'([a-z0-9_]+)'",open(D+'parts.js').read()));print('without entry',sorted(set(BB)-known),'missing',sorted(k for k in used if k not in BB))
