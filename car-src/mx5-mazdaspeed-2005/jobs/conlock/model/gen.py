# writes the app snippets for the console lid lock job
import json
J=lambda v:json.dumps(v,ensure_ascii=False)
def q(s): return "'"+s.replace("'","’")+"'"
def js(v):
    if isinstance(v,str):return q(v)
    if isinstance(v,bool):return 'true' if v else 'false'
    if isinstance(v,(list,tuple)):return '['+', '.join(map(js,v))+']'
    if isinstance(v,dict):return '{ '+', '.join(f'{k}: {js(x)}' for k,x in v.items())+' }' if v else '{}'
    return repr(v)
p='conlock_'
OUTER=[p+x for x in('lid_outer','latch','latch_base','latch_spring','latch_screw')]
CATCH=[p+'stay',p+'stay_screws']
INNER=[p+'lid_inner',p+'cushions']
LID=OUTER+INNER+CATCH
LOCK=[p+x for x in('lock_body','lock_barrel','lock_pin')]
LS=p+'lock_screws'
ALL=LID+[p+'hinge_pin']+LOCK+[LS]
H=[-.71,-2.37,-14.2];K=[-.13,-2.075,-15.54]
def lid(d):return dict(parts=LID,pivot=H,axis=[0,0,1],deg=d)
def turnkey(on,parts=(p+'lock_barrel',p+'key')):return [dict(parts=list(parts),pivot=K,axis=[0,1,0],deg=-90 if on else 0),dict(parts=[p+'lock_pin'],pivot=K,axis=[0,1,0],deg=0,move=[0,0,.11 if on else 0])]
VP2={'from':[1.3,-.6,-13.4],'at':[-.1,-2.1,-15.45]}
VO={'from':[2.6,-.2,-12.6],'at':[-.35,-1.9,-14.75]}       # open lid, underside
VC={'from':[1.5,-1.75,-13.2],'at':[-.55,-1.85,-15.15]}     # catch close up, lid open
VP={'from':[.75,-1.55,-13.7],'at':[-.12,-2.3,-15.3]}         # pin and key
VT={'from':[3.0,.5,-17.6],'at':[.05,-2.25,-14.5]}
VF={'from':[3.4,.4,-11.8],'at':[0,-1.9,-14.3]}
VR={'from':[.9,-.9,-16.9],'at':[-.5,-1.7,-15.1]}           # closed lid
FLIP=dict(parts=['dash_console','dash_shift_boot']+ALL,pivot=[0,-2.35,-14.2],axis=[0,0,1],deg=180,move=[0,2.2,0])
UP=dict(FLIP,deg=0,move=[0,0,0])
VB={'from':[.42,2.25,-15.72],'at':[.1,-.2,-15.48]}
VU={'from':[3.4,4.6,-18.6],'at':[0,.1,-14.4]}
PH='Phillips screwdriver'
def s(part,do,specs,stuck,view,**k):return dict(part=part,do=do,specs=specs,stuck=stuck,**k,view=view)
openlid=lambda **k:s(p+'latch','Pull the finger latch and open the lid.',[['Tool','By hand'],['Location','Middle of the lid’s driver’s side edge','check']],['If the lid is locked, turn the key back first.'],VF,pose=lid(88),**k)
C='check'
key=lambda **k:k
P={}
P['removeLidCatch']=dict(name='Remove the lid catch',tools=[PH,'Small flat screwdriver'],safety=[],steps=[
 openlid(),
 s(p+'stay','Press the tab at the lower end of the strap and pull the strap up out of its slot.',[['Tool','Small flat screwdriver',C],['Location','Rear corner of the box, hinge side']],['Hold the lid. Nothing stops it from opening too far once the strap is out.','The tab snaps behind the edge of the slot.'],VC,pose=lid(94)),
 s(p+'stay_screws','Remove the 2 catch screws.',[['Screws','2'],['Tool',PH]],['Lay a cloth in the box so a dropped screw doesn’t disappear.'],VC,pose=lid(94),motion=dict(kind='pull',out=[[.25,0,0],[.9,.1,.1]]),removes=[p+'stay_screws']),
 s(p+'stay','Pull the catch off the lid.',[['Tool','By hand'],['Locating pins','2',C]],['The two pins on its back can sit tight. Pull straight.'],VC,pose=lid(94),motion=dict(kind='pull',out=[[.2,.05,0],[1.0,.7,.2]]),removes=[p+'stay']),
])
P['fitLidCatch']=dict(name='Fit the lid catch',tools=[PH],safety=[],steps=[
 s(p+'stay','Push the catch onto the lid.',[['Tool','By hand'],['Locating pins','2',C]],['The strap points toward the hinge.','The plate must lie flat before you fit the screws.'],VC,pose=lid(94),motion=dict(kind='fit',out=[[.2,.05,0],[1.0,.7,.2]]),fits=[p+'stay']),
 s(p+'stay_screws','Fit the 2 catch screws and tighten them.',[['Screws','2'],['Tool',PH]],['Stop when the head touches. The screws cut into plastic and strip easily.'],VC,pose=lid(94),motion=dict(kind='fit',out=[[.25,0,0],[.9,.1,.1]]),fits=[p+'stay_screws']),
 s(p+'stay','Push the strap into its slot until the tab clicks.',[['Tool','By hand'],['Location','Rear corner of the box, hinge side']],['Lower the lid a little to line the strap up with the slot.'],VC,pose=lid(80)),
 s(p+'lid_outer','Open and close the lid twice.',[['Check for','Strap slides freely']],['If the strap rubs, loosen the 2 screws, straighten the catch and tighten them again.'],VT,pose=lid(0)),
])
P['tightenLidCatch']=dict(name='Tighten the lid catch',tools=[PH],safety=[],steps=[
 openlid(),
 s(p+'stay','Push the catch flat against the lid.',[['Tool','By hand']],['The two pins on its back must sit in their holes.'],VC,pose=lid(88)),
 s(p+'stay_screws','Tighten the 2 catch screws.',[['Screws','2'],['Tool',PH]],['If a screw keeps turning, its hole is stripped. Fit a slightly thicker screw of the same length.'],VC,pose=lid(88)),
])
P['alignLidCatch']=dict(name='Align the lid catch',tools=[PH],safety=[],steps=[
 openlid(),
 s(p+'stay_screws','Loosen the 2 catch screws one turn.',[['Screws','2'],['Tool',PH]],[],VC,pose=lid(88)),
 s(p+'stay','Move the catch so its pocket lines up with the lock pin.',[['Move it','Toward the chalk mark']],['The locating pins allow only a little movement.','If that isn’t enough, check that the plate lies flat and nothing is stuck behind it.'],VC,pose=lid(88)),
 s(p+'stay_screws','Hold the catch in place and tighten the 2 screws.',[['Screws','2'],['Tool',PH]],['Stop when the catch no longer moves. The screws cut into plastic.'],VC,pose=lid(88)),
])
P['measureLidCatch']=dict(name='Measure for a printed catch',tools=['Caliper','Key'],safety=[],steps=[
 s(p+'lock_pin','Turn the key to lock and measure how far the pin sticks out.',[['Location','Rear wall of the box'],['Write down','Length, width and height']],['Use the depth end of the caliper for the length.'],VP,pose=[lid(94)]+turnkey(1),fits=[p+'key']),
 s(p+'lock_pin','Measure from the top edge of the rear wall down to the top of the pin.',[['Write down','Height of the pin']],['This sets the height of the pocket in the catch.','If the old block is whole, measure its pocket too.'],VP),
 s(p+'lock_pin','Measure from the pin to the strap slot.',[['Write down','Middle of the pin to middle of the slot']],['Measure straight across the car.'],VP),
 s(p+'lid_inner','Measure between the 2 screw holes in the lid.',[['Write down','Middle to middle']],['Measure the diameter of the holes too.'],VC),
 s(p+'key','Turn the key back and take it out.',[],['The pin goes back into the wall.'],VP2,pose=turnkey(0),motion=dict(kind='pull',out=[[0,.15,0],[0,.8,0]]),removes=[p+'key']),
])
P['removeLidShell']=dict(name='Remove the lid top',tools=['Plastic trim tool'],safety=[],steps=[
 s(p+'lid_outer','Unclip the lid top from its inner panel, starting at the driver’s side edge.',[['Tool','Plastic trim tool'],['Clips','9',C]],['Work along the edge a little at a time. Old plastic breaks easily.','The inner panel stays on the hinge.'],VO,pose=lid(80),with_=OUTER[1:]),
 s(p+'lid_outer','Take the lid top off.',[['Tool','By hand']],['Pull the hinge side out last.'],VO,pose=lid(80),with_=OUTER[1:],motion=dict(kind='pull',out=[[-.35,.05,0],[-1.2,1.0,0]]),removes=OUTER),
])
VL={'from':[.9,1.7,-12.9],'at':[-.5,-.2,-14.2]}
BENCH=dict(parts=OUTER,pivot=[0,-2.2,-14.2],axis=[0,0,1],deg=180,move=[0,2.0,0])
P['replaceLidLatch']=dict(name='Replace the finger latch',tools=[PH],safety=[],steps=[
 s(p+'lid_outer','Lay the lid top upside down on a soft cloth.',[],['The cloth keeps the grained side free of scratches.'],VL,pose=BENCH,fits=OUTER,with_=OUTER[1:]),
 s(p+'latch_screw','Remove the latch screw.',[['Screws','1'],['Tool',PH]],['Keep a finger on the spring as the screw comes out.'],VL,motion=dict(kind='pull',out=[[0,.2,0],[.3,.9,.1]]),removes=[p+'latch_screw']),
 s(p+'latch_base','Lift the latch out.',[['Tool','By hand'],['Locating pins','2',C]],['The spring comes out with it.'],VL,with_=[p+'latch',p+'latch_spring'],motion=dict(kind='pull',out=[[0,.25,0],[-.6,1.1,0]]),removes=[p+'latch_base',p+'latch',p+'latch_spring']),
 s(p+'latch_base','Set the new latch on its locating pins.',[['Tool','By hand']],['Pull the handle. It should spring back by itself.'],VL,with_=[p+'latch',p+'latch_spring'],motion=dict(kind='fit',out=[[0,.25,0],[-.6,1.1,0]]),fits=[p+'latch_base',p+'latch',p+'latch_spring']),
 s(p+'latch_screw','Fit the latch screw and tighten it.',[['Screws','1'],['Tool',PH]],['Stop when the plate no longer moves. The screw cuts into plastic.'],VL,motion=dict(kind='fit',out=[[0,.2,0],[.3,.9,.1]]),fits=[p+'latch_screw']),
])
P['fitLidShell']=dict(name='Fit the lid top',tools=[],safety=[],steps=[
 s(p+'lid_outer','Turn the lid top over and hook its hinge side over the inner panel.',[['Tool','By hand']],['The latch goes through the cutout in the inner panel.'],VO,pose=lid(80),with_=OUTER[1:]),
 s(p+'lid_outer','Press the edges together until every clip clicks.',[['Clips','9',C]],['The gap should be even all around.'],VO,with_=OUTER[1:]),
])
ROW=[['Work on','Console, off the car']]
turnover=s('dash_console','Lay the console upside down on a soft cloth.',[],['Tape the lid shut first.'],VU,pose=FLIP,fits=['dash_console','dash_shift_boot']+ALL,with_=['dash_shift_boot']+ALL)
back=s('dash_console','Turn the console the right way up.',[],['Take the tape off the lid.'],VT,pose=UP,with_=['dash_shift_boot']+ALL)
testpin=s(p+'lock_pin','Turn the key and check that the pin moves out and back.',[['Pin moves','About 1 cm',C]],['It should move smoothly and stay out when you press on its tip.'],VB)
P['tightenLidLock']=dict(name='Tighten the lid lock',tools=[PH,'Key'],safety=[],steps=[turnover,
 s(p+'lock_body','Push the lock flat against the 2 screw posts.',[['Tool','By hand']],['If a post is cracked, glue it with plastic epoxy and let it cure first.'],VB),
 s(LS,'Tighten the 2 lock screws.',[['Screws','2'],['Tool',PH]],['If a screw keeps turning, its hole is stripped. Fit a slightly thicker screw of the same length.'],VB),
 testpin,back])
OUTL=dict(kind='pull',out=[[0,.3,0],[.2,1.2,-.5]]);INL=dict(OUTL,kind='fit')
P['replaceLidLock']=dict(name='Replace the lid lock',tools=[PH,'Key'],safety=[],steps=[turnover,
 s(LS,'Remove the 2 lock screws.',[['Screws','2'],['Tool',PH]],['Spray penetrating oil on rusty screws and wait a few minutes.'],VB,motion=dict(kind='pull',out=[[0,.25,0],[.3,.9,0]]),removes=[LS]),
 s(p+'lock_body','Lift the lock out.',[['Tool','By hand']],['Pull the pin out of the hole in the box wall first, then lift.'],VB,with_=LOCK[1:],motion=OUTL,removes=LOCK),
 s(p+'lock_body','Set the new lock in place.',[['Tool','By hand']],['The round end goes into the key hole. The pin goes into the square hole in the box wall.'],VB,with_=LOCK[1:],motion=INL,fits=LOCK),
 s(LS,'Fit the 2 lock screws and tighten them.',[['Screws','2'],['Tool',PH]],['Stop when the lock no longer moves. The screws cut into plastic.'],VB,motion=dict(kind='fit',out=[[0,.25,0],[.3,.9,0]]),fits=[LS]),
 testpin,back])
P['testLidLock']=dict(name='Test the lid lock',tools=['Key'],safety=[],steps=[
 s(p+'lid_outer','Close the lid until the latch clicks.',[],['The lid should lie level with the console.'],VT,pose=lid(0)),
 s(p+'key','Turn the key to lock.',[['Turn','A quarter turn',C]],['Don’t force the key. If it stops early, press the rear of the lid down and try again.'],VT,pose=turnkey(1),fits=[p+'key']),
 s(p+'latch','Pull the finger latch and try to lift the lid.',[['Result','Lid stays closed']],['A few millimeters of play at the rear is normal.'],VT,pose=turnkey(1)),
 s(p+'key','Turn the key back and take it out.',[],[],VT,pose=turnkey(0),motion=dict(kind='pull',out=[[0,.15,0],[0,.8,0]]),removes=[p+'key']),
])
# ---- checks
A=lambda **k:k
steps={
'catch':A(part=p+'stay',do='Open the lid and wiggle the block on its underside.',specs=[['Location','Rear end of the lid']],stuck=['The block sits on the same plate as the curved strap.','Look for cracks around the 2 screws.'],view=VC,pose=lid(88),ask='How is the block?',answers=[['Whole and tight','pin'],['It moves','looseCatch'],['Cracked, broken or missing','brokenCatch'],['None of these','none']]),
'pin':A(part=p+'lock_pin',do='Turn the key to lock and press on the pin.',specs=[['Location','Square hole at the rear of the box']],stuck=['Leave the lid open.','Press from the tip and from the side.'],view=VP,pose=[lid(88)]+turnkey(1),fits=[p+'key'],ask='What does the pin do?',answers=[['Comes out and stays firm','shut'],['Comes out but wobbles','looseLock'],['Stays in or slips back','wornLock'],['None of these','none']]),
'shut':A(part=p+'lid_outer',do='Turn the key back and close the lid.',specs=[['Look at','Gap around the lid']],stuck=['Take everything out of the box that could hold the lid up.'],view=VT,pose=[lid(0)]+turnkey(0),fits=[p+'key'],ask='How does the lid sit?',answers=[['Clicks shut and lies level','press'],['Springs back up','brokenLatch'],['Shut, but high or crooked','crooked'],['None of these','none']]),
'press':A(part=p+'lid_outer',do='Press the rear end of the lid down while you turn the key to lock.',specs=[['Press','Next to the key hole']],stuck=['Let go, then pull the finger latch and lift the lid to test it.'],view=VT,pose=[lid(0)]+turnkey(1),fits=[p+'key'],ask='Does the lid stay locked now?',answers=[['Yes','misaligned'],['No','chalk'],['None of these','none']]),
'chalk':A(part=p+'stay',do='Chalk the pin tip, then lock and open the closed lid once.',specs=[['Look at','Rear face of the block']],stuck=['Turn the key to lock with the lid open to reach the pin.','Lipstick or a dry-erase marker works too.','Use a phone camera to see the rear face.'],view=VR,pose=[lid(88)]+turnkey(0),ask='Where is the mark on the block?',answers=[['On the edge of the pocket','misaligned'],['Inside the pocket','wornCatch'],['There is no pocket','noPocket'],['No mark anywhere','shortPin']]),
}
aft=lambda no:dict(ask='Does the lid stay locked?',no=no)
newcatch=['removeLidCatch','fitLidCatch','testLidLock'];printed=['removeLidCatch','measureLidCatch','fitLidCatch','testLidLock']
lock=lambda x:['disconnectBattery','removeWindowSwitch','removeConsole',x,'refitConsole','fitWindowSwitch','connectBattery','testLidLock']
S=p+'stay'
ends={
'looseCatch':A(name='Loose lid catch',why='The block moves, so the lock pin misses it.',part=p+'stay_screws',parts=[],procedures=['tightenLidCatch','testLidLock'],after=aft('pin')),
'brokenCatch':A(name='Broken lid catch',why='The lock pin has nothing to hold on to.',part=S,parts=[S],procedures=printed,after=aft('pin')),
'wornCatch':A(name='Worn lid catch',why='The pin reaches the pocket, but the pocket doesn’t hold it.',part=S,parts=[S],procedures=printed,after=aft('none')),
'noPocket':A(name='Lid catch without a pocket',why='The block has no opening for the lock pin. It may be a copy that only stops the lid.',part=S,parts=[S],procedures=printed,after=aft('none')),
'misaligned':A(name='Lid catch out of line',why='The pin and the pocket in the block don’t meet.',part=S,parts=[],procedures=['alignLidCatch','testLidLock'],after=aft('chalk')),
'brokenLatch':A(name='Broken finger latch',why='The latch doesn’t hold the lid down, so the lock pin can’t reach the block.',part=p+'latch',parts=[p+'latch'],procedures=['removeLidCatch','removeLidShell','replaceLidLatch','fitLidShell','fitLidCatch','testLidLock'],after=aft('press')),
'crooked':A(name='Lid sits crooked',why='The lid is too high for the lock pin to reach the block.',part=p+'hinge_pin',advice=['Check that the strap isn’t caught in its slot.','Press the edges of the lid together. An open clip makes it sit high.','Look at the hinge at both ends of the lid for cracks and wear.','If the hinge is worn or cracked, replace the lid.']),
'looseLock':A(name='Loose lid lock',why='The whole lock moves instead of holding the pin steady.',part=LS,parts=[],procedures=lock('tightenLidLock'),after=aft('shut')),
'wornLock':A(name='Worn lid lock',why='The key turns, but the pin doesn’t stay out.',part=p+'lock_body',parts=[p+'lock_body'],procedures=lock('replaceLidLock'),after=aft('shut')),
'shortPin':A(name='Lock pin too short',why='The pin never touches the block. The lock is probably worn or its pin is bent.',part=p+'lock_pin',parts=[p+'lock_body'],procedures=lock('replaceLidLock'),after=aft('none')),
'none':A(name='Cause not found',advice=['Write down what each check showed.','Compare the height of the pin with the height of the block.','Take the console out and look at the lock from below while you turn the key.']),
}
parts={
'lid_outer':('Console lid',dict(number='NC72-64-450E-02',specs=[['Sold as','Whole lid'],['Color code','02, black']],anchor=[.2,-2.04,-13.7])),
'lid_inner':('Lid inner panel',dict(specs=[['Held by','9 clips',C]],anchor=[-.2,-2.3,-13.9])),
'cushions':('Lid cushions',dict(number='B092-64-046',specs=[['Count','2']])),
'hinge_pin':('Lid hinge pin',dict(specs=[['Location','Rear end of the lid',C]],axis=[0,0,-1])),
'latch':('Finger latch',dict(number='NC72-64-453B-02',specs=[['From Mazda','Discontinued',C],['Print material','ABS'],['Location','Driver’s side edge of the lid',C]])),
'latch_base':('Finger latch plate',dict(specs=[['Fastened by','1 screw']])),
'latch_spring':('Finger latch spring',dict(specs=[['Count','1',C]])),
'latch_screw':('Finger latch screw',dict(specs=[['Screws','1'],['Tool',PH]],axis=[0,-1,0])),
'stay':('Lid catch',dict(number='N066-64-452-02',specs=[['Also called','Console lid stopper'],['From Mazda','Discontinued',C],['Print material','ABS'],['Pocket','Opens to the rear',C]],anchor=[-.07,-2.5,-15.15])),
'stay_screws':('Lid catch screws',dict(specs=[['Screws','2'],['Tool',PH]],anchor=[.13,-2.38,-15.17],axis=[0,-1,0])),
'lock_body':('Lid lock',dict(number='N1Y1-76-2B0',specs=[['Sold as','Lock with key'],['Fastened by','2 screws from below']],anchor=[-.13,-2.45,-15.55])),
'lock_barrel':('Key cylinder',dict(specs=[['Turn to lock','A quarter turn',C]],anchor=[-.13,-2.08,-15.54],axis=[0,1,0])),
'lock_pin':('Lock pin',dict(specs=[['Moves','About 1 cm',C]],anchor=[-.06,-2.47,-15.33])),
'lock_screws':('Lid lock screws',dict(specs=[['Screws','2'],['Tool',PH]],anchor=[.07,-2.3,-15.5],axis=[0,-1,0])),
'key':('Key',dict(spare=True,anchor=[-.13,-1.9,-15.54],axis=[0,1,0])),
}
det={
'lid_outer':'Covers the storage box and serves as the armrest. It hinges along one side.',
'lid_inner':'Closes the lid from below and carries the hinge and the lid catch.',
'cushions':'Soften the closing lid and stop it from rattling.',
'hinge_pin':'The lid turns on it at the rear end.',
'latch':'Hooks into the edge of the box and holds the lid shut. It works without the key.',
'latch_base':'Holds the finger latch and its spring on the lid.',
'latch_spring':'Pushes the finger latch back so it hooks in by itself.',
'latch_screw':'Holds the finger latch on the lid.',
'stay':'Does two jobs: the block catches the lock pin, and the curved strap stops the lid from opening too far.',
'stay_screws':'Hold the lid catch on the underside of the lid.',
'lock_body':'Sits under the console behind the lid and guides the lock pin.',
'lock_barrel':'Takes the key. Turning it moves the lock pin.',
'lock_pin':'Slides through the rear wall of the box into the block on the lid.',
'lock_screws':'Hold the lock on the underside of the console.',
'key':'Turns the lock.',
}
def fix(st):
    st=dict(st)
    if 'with_' in st:
        w=st.pop('with_');o={}
        for k,v in st.items():
            o[k]=v
            if k=='part':o['with']=w
        st=o
    return st
D='// Console lid lock job. Goes into data/%s.js\nexport default {\n'
W=lambda n,t:open(n+'.js','w').write(D%n+t+'};\n')
sub=lambda t:t
W('parts',''.join(f"  {p+k}: {js(dict(name=n,file='conlock',nodes=[p+k],**x))},\n" for k,(n,x) in parts.items()))
W('details',''.join(f"  {p+k}: {js(dict(does=v))},\n" for k,v in det.items()))
W('safety','  // nothing new: the battery steps are part of the shared procedures\n')
W('jobs',"  consoleLock: {\n    name: 'Console lid doesn’t lock', area: 'cabin', files: ['conlock', 'dash', 'door'], part: 'conlock_lid_outer', parts: [], view: "+js(VT)+",\n    procedures: [],\n  },\n")
def proc(k,v):
    r=f"  {k}: {{\n    name: {js(v['name'])}, tools: {js(v['tools'])}, safety: {js(v['safety'])},\n    steps: [\n"
    return r+''.join(f"      {js(fix(x))},\n" for x in v['steps'])+"    ],\n  },\n"
W('procedures',"// removeConsole and refitConsole come from the center trim job, removeWindowSwitch and fitWindowSwitch from the power window job, disconnectBattery and connectBattery are shared.\n"+''.join(proc(k,v) for k,v in P.items()))
W('checks',"  consoleLock: {\n    start: 'catch', tools: ['Key', 'Chalk'], safety: [],\n    steps: {\n"+''.join(f"      {k}: {js(v)},\n" for k,v in steps.items())+"    },\n    ends: {\n"+''.join(f"      {k}: {js(v)},\n" for k,v in ends.items())+"    },\n    undo: {},\n  },\n")
