import json
C="'check'"
def q(s):return "'"+s.replace("'","’")+"'"
T=[ # id, node(s), name, does, specs, axis
('seatBack','seat_back','Seat back','Supports the back and head. Tilts forward and back on the recliner.',[]),
('seatCushion','seat_cushion','Seat cushion','Foam and leather cover on the seat frame.',[]),
('seatFrame','seat_frame','Seat frame','Steel pan that carries the cushion, the recliner and the seat belt buckle. It bolts to the slide rails.',[]),
('seatSlide','seat_slide','Seat slide rails','Let the seat move forward and back. The bar under the front edge releases them.',[('Rails','2 per seat')]),
('seatBolts','seat_bolts','Seat bolts','Hold the slide rails to the floor.',[('Torque','28–38 ft-lb'),('Bolts','4 per seat'),('Before removal','Battery off, wait over 1 minute, unplug the buckle switch')]),
('seatFrameBolts','seat_frame_bolts','Seat frame bolts','Hold the seat frame to the slide rails.',[('Bolts','4 per seat',1)]),
('seatRecliner','seat_recliner','Seat recliner','Joins the seat back to the frame and locks it at the chosen angle.',[]),
('seatReclinerBolts','seat_recliner_bolts','Recliner bolts','Hold the recliner to the seat frame and the seat back.',[('Torque','27–39 ft-lb'),('Bolts','4 per seat',1)]),
('seatReclinerLever','seat_recliner_lever','Recliner lever','Pull up to release the seat back.',[]),
('seatReclinerCover','seat_recliner_cover','Recliner cover, lower','Covers the recliner on the door side of the seat.',[]),
('seatReclinerCoverScrew','seat_recliner_cover_screw','Lower recliner cover screw','Holds the lower recliner cover.',[('Screws','1')]),
('seatReclinerKnuckle','seat_recliner_knuckle','Recliner cover, upper','Covers the upper arm of the recliner.',[]),
('seatReclinerKnuckleScrew','seat_recliner_knuckle_screw','Upper recliner cover screw','Holds the upper recliner cover.',[('Screws','1')]),
('seatHingeBolt','seat_hinge_bolt','Seat back hinge bolt','Pivot of the seat back on the tunnel side.',[('Torque','27–39 ft-lb',1),('Bolts','1 per seat')]),
('seatHingeCover','seat_hinge_cover','Seat back hinge cover','Caps the hinge on the tunnel side.',[]),
('beltWebbing','belt_webbing','Seat belt','Holds the occupant in a crash. Runs from the retractor over the guide to the lower anchor.',[]),
('beltRetractor','belt_retractor','Seat belt retractor','Winds the belt up and locks it in a hard stop. The pre-tensioner pulls the belt tight in a crash.',[('Warning','Pre-tensioner has a charge: battery off, wait over 1 minute')]),
('beltRetractorBolt','belt_retractor_bolt','Retractor bolt','Holds the seat belt retractor in the belt tower.',[('Torque','29–57 ft-lb')]),
('beltRetractorScrew','belt_retractor_screw','Retractor screw','Keeps the upper end of the retractor in place.',[]),
('beltGuide','belt_guide','Seat belt guide','Turns the belt from the retractor toward the shoulder.',[]),
('beltUpperBolt','belt_upper_bolt','Upper belt anchor bolt','Holds the belt guide on the belt tower.',[('Torque','29–57 ft-lb')]),
('beltAnchorCover','belt_anchor_cover','Upper belt anchor cover','Covers the upper anchor bolt. Clips on.',[]),
('beltBezel','belt_bezel','Belt slot bezel','Frames the slot the belt leaves the trim through.',[]),
('beltTongue','belt_tongue','Belt tongue','Clicks into the buckle.',[]),
('beltLowerBolt','belt_lower_bolt','Lower belt anchor bolt','Holds the lower end of the belt to the body.',[('Torque','29–57 ft-lb')]),
('beltBuckle','belt_buckle','Seat belt buckle','Locks the tongue. Bolts to the seat frame and moves with the seat.',[('Connector','Buckle switch, under the seat')]),
('beltBuckleBolt','belt_buckle_bolt','Buckle bolt','Holds the buckle to the seat frame.',[('Torque','29–57 ft-lb')]),
('cabinCarpet','trim_carpet','Floor carpet','Covers the floor, the tunnel and the step behind the seats. Its edges are held under the scuff plates.',[]),
('cabinCarpetFasteners','trim_carpet_fasteners','Carpet fasteners','Hold the carpet to the floor.',[('Fasteners','3'),('Location','2 on the tunnel, 1 behind the console',1)]),
('floorMat','trim_floor_mat','Floor mat','Protects the carpet. Take the driver’s mat out before measuring the pedals.',[('Held by','Rubber back, no fasteners',1)]),
('rearEndMat','trim_rear_mat','Rear end mat','Carpet on the wall behind the seats.',[]),
('rearEndMatFasteners','trim_rear_mat_fasteners','Rear end mat fasteners','Hold the rear end mat to the bulkhead.',[('Fasteners','7',1)]),
('scuffPlate','trim_scuff_plate','Scuff plate','Covers the sill and holds down the carpet edge. Pull up to release the clips.',[]),
('quarterTrim','trim_quarter','Quarter trim','Covers the belt tower and the body behind the door.',[('Before removal','Scuff plate, belt line cover and seaming welt off')]),
('quarterTrimBolt','trim_quarter_bolt','Quarter trim bolt','Holds the quarter trim, under a small cover.',[('Bolts','1 per side'),('Location','Top of the belt tower, inner side',1)]),
('quarterTrimFastener','trim_quarter_fastener','Quarter trim fastener','Holds the quarter trim next to the bolt.',[('Fasteners','1 per side'),('Location','Top of the belt tower, inner side',1)]),
('quarterTrimCover','trim_quarter_cover','Quarter trim bolt cover','Covers the quarter trim bolt. Pry off.',[]),
('frontSideTrim','trim_front_side','Front side trim','Kick panel at the side of the footwell.',[]),
('frontSideTrimFastener','trim_front_side_fastener','Front side trim fastener','Holds the front side trim.',[('Fasteners','1 per side')]),
('seamingWelt','trim_seaming_welt','Seaming welt, rear','Rubber edge along the rear of the door opening.',[]),
('seamingWeltFront','trim_seaming_welt_front','Seaming welt, front','Rubber edge along the front of the door opening.',[]),
('headerTrim','trim_header','Header trim','Covers the top of the windshield frame. Take off the sun visors, mirror and map light first.',[('Clips','6'),('Pins','1')]),
('sunVisor','trim_visor','Sun visor','Swings down against the sun.',[]),
('sunVisorScrews','trim_visor_screws','Sun visor screws','Hold the sun visor to the windshield frame.',[('Screws','3 per side',1)]),
('sunVisorLabel','trim_visor_label','Airbag label','Airbag warning on the sun visor.',[]),
('aPillarTrim','trim_a_pillar','A-pillar trim','Covers the side of the windshield frame.',[('Clips','2 per side'),('Pins','2 per side')]),
('insideMirror','trim_mirror','Rearview mirror','View to the rear.',[]),
('mapLight','trim_map_light','Map light','Light with a switch at the top of the windshield.',[]),
('parkingBrakeLever','trim_hbrake','Parking brake lever','Pulls the cable to the rear brakes. The button at the tip releases the ratchet.',[('Stroke','5–7 notches when pulled with 22 lb')]),
('parkingBrakeLeverBolts','trim_hbrake_bolts','Parking brake lever bolts','Hold the lever bracket to the tunnel.',[('Bolts','2',1)]),
('parkingBrakeBoot','trim_hbrake_boot','Parking brake lever boot','Leather boot that covers the lever bracket.',[])]
import re,sys
A=json.load(open('cabin/anchors.json'));P="export default {\n";D="export default {\n";ids=set();nodes=set()
for i,n,name,does,sp in T:
    assert i not in ids;ids.add(i);nodes.add(n)
    s=', '.join('['+', '.join([q(x) for x in r[:2]]+([C] if len(r)>2 else []))+']' for r in sp)
    ax=''
    if re.search('bolt|screw',n):
        J=[j for k,j in A.items() if j['b']==n]
        if len({tuple(j['dir']) for j in J})==1:x,y,z=J[0]['dir'];ax=f", axis: [{round(x,3)}, {round(z,3)}, {round(-y,3)}]"
    P+=f"  {i}: {{ name: {q(name)}, file: 'interior', nodes: ['{n}']{ax}{', specs: ['+s+']' if s else ''} }},\n";D+=f"  {i}: {{ does: {q(does)} }},\n"
open('deliver/parts.js','w').write(P+'};\n');open('deliver/details.js','w').write(D+'};\n')
have={j['b'] for j in A.values()};print('nodes w/o part',{h for h in have if h[:-2] not in nodes and h not in nodes},'parts w/o joint',nodes-have,len(T))
