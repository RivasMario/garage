// What is on the car: the list, the 3D view, steps that follow the fitted part, and resets that leave it alone. APP=app node scripts/test-fitted.mjs
import {start} from './serve.mjs';
const {g,end}=await start(1280,720,false);let bad=0;const ok=(n,v,x='')=>{if(!v)bad++;console.log(v?'ok  ':'FAIL',n,x)};
await g.evaluate(()=>garage.debug.stop());await g.waitForFunction("garage.hasNode('wire_amp')&&garage.ready()",{timeout:290000});await g.evaluate(()=>garage.debug.stop());
const W=ms=>new Promise(r=>setTimeout(r,ms)),seen=n=>g.evaluate(n=>!!garage.debug.nodes[n]?.visible,n),press=t=>g.evaluate(t=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent.startsWith(t)&&!b.closest('[hidden]'));b?.click();return !!b},t);
const pick=async(place,i)=>{await g.evaluate((p,i)=>{garage.openFitted();document.querySelectorAll(`input[name=${p}]`)[i].click()},place,i);await g.waitForFunction('garage.ready()',{timeout:60000});await W(200)};
const store=()=>g.evaluate(()=>JSON.stringify(Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('garage-fit-')).sort().map(k=>[k.slice(11),JSON.parse(localStorage[k])]).filter(([,v])=>v.option))));
ok('standard cluster at first',await seen('cluster_old_case')&&!await seen('cluster_new_case'));
await pick('gaugeCluster',1);ok('choosing the other cluster swaps it',await seen('cluster_new_case')&&!await seen('cluster_old_case'));
await pick('undertray',2);await g.waitForFunction("garage.hasNode('tray_cover')",{timeout:60000});await W(300);ok('undertray loads and shows',await seen('tray_cover'));
{ // the view stays where it is
 const at=()=>g.evaluate(()=>{garage.debug.set(9);return [garage.debug.camera,{position:garage.debug.controls.target}].flatMap(o=>o.position.toArray()).map(v=>v.toFixed(2)).join()}),open=()=>g.evaluate(()=>document.body.dataset.part||''),go=async(k,id)=>{await g.evaluate((k,id)=>document.querySelector(`[data-${k}="${id}"]`).click(),k,id);await g.waitForFunction('garage.ready()',{timeout:60000});await W(200)};
 await g.evaluate(()=>{garage.home();garage.openFitted()});const ids=await g.evaluate(()=>[...document.querySelectorAll('[data-pick]')].map(e=>e.dataset.pick)),on=await g.evaluate(()=>[...document.querySelectorAll('[data-pick]:checked')].map(e=>e.dataset.pick)),was=await at(),moved=[];
 for(const id of ids){await go('pick',id);if(await at()!==was||await open())moved.push(id)}ok('selecting a part leaves the camera alone and opens nothing',ids.length>9&&!moved.length,moved.join(' '));
 for(const id of ids.filter(i=>i.endsWith('/')))await go('pick',id);
 await go('try','headlights/factory');ok('trying on a part in sight too',await at()===was&&!await open());
 await go('try','rollBar/m2sport');ok('one out of sight is shown',await at()!==was&&await open()==='rollBar',await open());
 await go('try','undertray/mazdaspeed');ok('then another one',await open()==='underTray',await open());
 await go('try','undertray/mazdaspeed');ok('taking it off goes back',await at()===was&&!await open());
 for(const id of on)await go('pick',id);
}
ok('its access door is a step of the hose job',await g.evaluate(()=>garage.plan('bypassHose').list.includes('openTrayDoor')));
await pick('centerPanel',1);
ok('steps name the fitted panel',await g.evaluate(async()=>{const R=(await import('/'+garage.at+'data/procedures.js')).default,J=(await import('/'+garage.at+'data/jobs.js')).default;R.testPanel={name:'t',steps:[{part:'dash_center_panel_cut',do:'x',removes:['dash_center_panel_cut']}]};J.testJob={name:'t',area:'cabin',files:['dash'],part:'dash_console',parts:[],procedures:['testPanel']};const s=garage.plan('testJob').steps[0];garage.guide('testJob',0);return s.part==='dash_center_panel'&&s.removes[0]==='dash_center_panel'}));await W(300);
ok('the old panel stays away in that step',await seen('dash_center_panel')&&!await seen('dash_center_panel_cut'));
ok('its own job starts with the old panel',await g.evaluate(()=>garage.plan('centerPanel/factory').steps.some(s=>s.part==='dash_center_panel_cut')));
await g.evaluate(()=>garage.openJob('centerPanel/factory'));await W(400);ok('and shows it',await seen('dash_center_panel_cut')&&!await seen('dash_center_panel'));
const had=await store();await g.evaluate(()=>{garage.guide('psBelt',3);garage.openJobs()});await press('Reset all jobs');await press('Clear');
ok('Reset all jobs keeps the parts',had.length>9&&await store()===had&&await g.evaluate(()=>!localStorage['garage-at-psBelt'])&&await seen('cluster_new_case'),had);
await g.evaluate(()=>{garage.guide('undertray/regular',2);garage.openJob('undertray')});await press('Reset job');ok('Reset job keeps the part',await store()===had);
await pick('undertray',0);ok('None takes it off',!await seen('tray_cover')&&!(await store()).includes('undertray'));
await g.evaluate(()=>{garage.guide('undertray/mazdaspeed',0);garage.finish('undertray/mazdaspeed')});await W(200);ok('finishing the job puts it in the list',JSON.parse(await store()).undertray.option==='mazdaspeed'&&JSON.parse(await store()).undertray.since>0&&await seen('tray_cover'));
// a look at a part, what it changes, and what it can't be together with
const text=()=>g.evaluate(()=>document.getElementById('sheet').innerText);
await pick('undertray',0);ok('without it no job changes',!/Changes these jobs/.test((await text()).split('Gauge cluster')[0]));
const kept=await store();await g.evaluate(()=>document.querySelector('[data-try="undertray/regular"]').click());await g.waitForFunction('garage.ready()',{timeout:60000});await W(300);
ok('Try it on shows it and saves nothing',await seen('tray_cover')&&await store()===kept&&await g.evaluate(()=>!document.querySelector('[data-pick="undertray/regular"]').checked));
ok('and names the jobs it changes',/Changes these jobs: .*Timing belt/.test(await text())&&!/Changes these jobs: .*Undertray/.test(await text()),(await text()).match(/Changes these.*/)?.[0]);
await g.evaluate(()=>garage.home());await W(200);ok('leaving the list takes it off',!await seen('tray_cover'));
await g.evaluate(async()=>{(await import('/'+garage.at+'data/fitted.js')).default.gaugeCluster.clashes={now:{'undertray/regular':'Test.'}};garage.openFitted()});await pick('gaugeCluster',0);
ok('no clash while it is not on',!/Doesn’t fit with/.test(await text()));await g.evaluate(()=>document.querySelector('[data-try="undertray/regular"]').click());
ok('a clash shows on both',((await text()).match(/Doesn’t fit with/g)||[]).length===2);await g.evaluate(()=>garage.openJob('undertray/regular'));ok('and in its job',/Doesn’t fit with Gauge cluster \(Standard\)/.test(await text()));
await pick('gaugeCluster',1);await g.evaluate(()=>garage.openJob('undertray/regular'));ok('and goes with the other part',!/Doesn’t fit with/.test(await text()));
// a mod that takes a stock part off for good, and one that replaces a part that knows nothing about it. The modules change before the app reads them
await g.setRequestInterception(true);const add=async r=>{const u=r.url(),f=/data\/(fitted|parts)\.js$/.exec(u)?.[1];if(!f)return r.continue();const s=await(await fetch(u)).text(),i=s.indexOf('{',s.search(/^(export default|const parts =) \{/m))+1;r.respond({contentType:'text/javascript',body:s.slice(0,i)+(f==='fitted'?"testBar:{name:'Test bar',now:'None',options:{bar:'Bar'},takesOff:{bar:['speaker_housing','speaker_lid']},poses:{bar:[{parts:['seatBack'],move:[0,0,.9]}]}},":"testShift:{name:'Test part',nodes:['tray_cover'],file:'undertray',spare:'testBar/bar',replaces:['speaker_amp'],hidden:true},")+s.slice(i)})};
g.on('request',add);await g.reload();await g.waitForFunction("window.garage?.hasNode('speaker_housing')&&garage.ready()",{timeout:150000});await g.evaluate(()=>garage.debug.stop());
ok('the windbreaker is there without the bar',await seen('speaker_housing'));
await g.waitForFunction("garage.hasNode('seat_back_r')",{timeout:60000});const seats=()=>g.evaluate(()=>['seat_back','seat_back_r'].map(n=>garage.debug.nodes[n].position.z)),z0=await seats();
await g.evaluate(()=>{garage.openFitted();document.querySelector('[data-try="testBar/bar"]').click()});await W(300);
ok('trying the bar takes it off, and what it replaces',!await seen('speaker_housing')&&!await seen('speaker_amp'));ok('and its job is no longer needed',/No longer needed: .*windbreaker/i.test(await text()),(await text()).match(/No longer.*/)?.[0]);
const moved=(z)=>z.every((v,i)=>Math.abs(Math.abs(v-z0[i])-.9)<.01),z1=await seats();ok('both seats move forward for it',moved(z1),z1+' was '+z0);
await g.evaluate(()=>garage.home());await W(200);ok('and the seats go back',(await seats()).every((v,i)=>Math.abs(v-z0[i])<.01));ok('and it comes back',await seen('speaker_housing')&&await seen('speaker_amp'));g.off('request',add);await g.setRequestInterception(false);await g.reload();await g.waitForFunction('window.garage',{timeout:90000});await g.evaluate(()=>garage.debug.stop());
{ // the page of a job shows the car as it is with the part it puts on, its first step the car as it was
 await g.waitForFunction("garage.hasNode('seat_back_r')&&garage.hasNode('speaker_housing')",{timeout:90000});const turned=()=>g.evaluate(()=>['seat_back','seat_back_r'].map(n=>garage.debug.nodes[n].quaternion.x)),was=await turned();await g.evaluate(()=>garage.openJob('rollBar'));await g.waitForFunction("garage.hasNode('rollbar')&&garage.ready()",{timeout:60000});await W(300);
 ok('a job page fits the car around its part',await seen('rollbar')&&!await seen('speaker_housing')&&!await seen('belt_guide')&&(await turned()).every((v,i)=>Math.abs(v-was[i])>.05),await turned());
 await g.evaluate(()=>garage.guide('rollBar',0));await W(300);ok('and its first step starts without it',!await seen('rollbar')&&await seen('speaker_housing')&&await seen('belt_guide'));await g.evaluate(()=>garage.home());await W(200);
}
// notes on a step
await g.evaluate(()=>garage.guide('psBelt',2));await press('Add a note');await g.type('#note textarea','This bolt was 12 mm h');ok('writing a note works, and its letters press no buttons',await g.evaluate(()=>document.querySelector('#note textarea')?.value==='This bolt was 12 mm h'&&document.getElementById('count').textContent.startsWith('Step 3')));
await g.keyboard.press('Enter');ok('Enter saves it',await g.evaluate(()=>document.querySelector('#note p')?.textContent==='This bolt was 12 mm h'));
await g.keyboard.press('ArrowRight');ok('the next step has none',await g.evaluate(()=>!document.querySelector('#note p')));await g.keyboard.press('ArrowLeft');ok('it is there on the way back',await g.evaluate(()=>!!document.querySelector('#note p')));
await g.evaluate(()=>garage.openJobs());await press('Reset all jobs');await press('Clear');await g.evaluate(()=>garage.openFitted());ok('it is under On my car, also after a reset',/Notes\s+This bolt was 12 mm h/.test(await text()));
await g.evaluate(()=>garage.guide('psBelt',2));await press('Edit note');await g.evaluate(()=>{document.querySelector('#note textarea').value=''});await press('Save');ok('an empty note is gone',await g.evaluate(()=>!Object.keys(localStorage).some(k=>k.startsWith('garage-note-'))));
const typed=async()=>{await g.evaluate(()=>garage.guide('psBelt',2));await press(await g.evaluate(()=>document.getElementById('noteOpen').textContent));await g.type('#note textarea',' more')},note=()=>g.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith('garage-note-')).map(k=>JSON.parse(localStorage[k]).text).join('|'));
await typed();await press('Next');ok('Next keeps a note that is being written',await note()==='more'&&await g.evaluate(()=>!document.querySelector('#note p')));
await typed();await g.evaluate(()=>garage.openJobs());ok('and so does leaving the job',await note()==='more more');
await typed();await g.keyboard.press('Escape');await press('Next');ok('Escape drops it',await note()==='more more');await typed();await press('Cancel');await press('Next');ok('and so does Cancel',await note()==='more more');
// a try-on ends before the next screen is worked out: the place in a job stays
await g.evaluate(()=>{garage.guide('timingBelt',12)});const spot=()=>g.evaluate(()=>localStorage['garage-at-timingBelt']),was=await spot();await g.evaluate(()=>{garage.openFitted();document.querySelector('[data-try="undertray/mazdaspeed"]').click()});await g.waitForFunction('garage.ready()',{timeout:60000});
await g.evaluate(()=>garage.openJob('timingBelt'));ok('a job opened from a try-on has its own steps',/Continue at step 13/.test(await text()));await press('Continue');ok('and goes on at the same one',await spot()===was&&await g.evaluate(()=>document.getElementById('count').textContent.startsWith('Step 13 of')),await spot());
// a step opened, and a note begun, before the 3D files are in
await g.evaluate(()=>localStorage.clear());await g.setRequestInterception(true);let go=null;const wait=r=>/paths\.json/.test(r.url())?go=()=>r.continue():r.continue();g.on('request',wait);await g.reload({waitUntil:'domcontentloaded'});
await g.waitForFunction("document.querySelectorAll('#sections button').length",{timeout:60000});while(!go)await W(50);await press('Jobs');await g.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true)});await press('Alternator belt');await press('Start');await press('Add a note');await g.type('#note textarea','half a no');go();await g.waitForFunction('window.garage',{timeout:90000});
ok('a note begun while the car loads is still there',await g.evaluate(()=>document.querySelector('#note textarea')?.value==='half a no'&&document.activeElement.tagName==='TEXTAREA'));await g.type('#note textarea','te');await g.keyboard.press('Enter');ok('and can be finished',await note()==='half a note');g.off('request',wait);await g.setRequestInterception(false);
// saved before there was a list
await g.evaluate(()=>{localStorage.clear();localStorage['garage-done-undertray']='1';localStorage['garage-version-undertray']='"regular"';localStorage['garage-done-gaugeCluster']='1';localStorage['garage-done-centerPanel']='1'});await g.reload();await g.waitForFunction('window.garage',{timeout:90000});
const old=JSON.parse(await store());ok('older saved jobs are taken over',old.undertray?.option==='regular'&&old.gaugeCluster?.option==='mazdaspeed');ok('but not a job whose version is unknown',!old.centerPanel);
await g.evaluate(()=>garage.debug.stop());await g.waitForFunction("garage.hasNode('wire_amp')&&garage.ready()",{timeout:290000});await pick('gaugeCluster',0);await g.evaluate(()=>garage.finish('centerPanel/measure'));await g.reload();await g.waitForFunction('window.garage',{timeout:90000});const then=JSON.parse(await store());ok('a finished job that fits nothing changes nothing after a reload, and the takeover runs once',!then.centerPanel&&!then.gaugeCluster&&then.undertray?.option==='regular',JSON.stringify(then));
// another part is selected, or it is taken off, while the one tried on is still loading
for(const [name,click] of [['selecting another part',()=>document.querySelector('[data-pick="headlights/factory"]').click()],['taking it off',()=>document.querySelector('[data-try="undertray/mazdaspeed"]').click()]]){
 await g.evaluate(()=>localStorage.clear());await g.reload();await g.waitForFunction('window.garage',{timeout:90000});await g.evaluate(()=>garage.debug.stop());await g.waitForFunction("garage.hasNode('wire_amp')&&garage.ready()",{timeout:290000});
 let held=null;const hold=r=>/undertray/.test(r.url())&&!held?held=r:r.continue(),at=()=>g.evaluate(()=>{garage.debug.set(9);return garage.debug.camera.position.toArray().map(v=>v.toFixed(2)).join()});await g.setRequestInterception(true);g.on('request',hold);
 await g.evaluate(()=>garage.openFitted());const was=await g.evaluate(()=>{garage.debug.set(9);document.querySelector('[data-try="undertray/mazdaspeed"]').click();return garage.debug.camera.position.toArray().map(v=>v.toFixed(2)).join()});for(let i=0;!held&&i<200;i++)await W(50);
 const loads=await g.evaluate(()=>!garage.ready());await g.evaluate(click);const clear=await g.evaluate(()=>!/undertray/i.test(document.getElementById('load').hidden?'':document.getElementById('load').textContent));
 held?.continue();await g.waitForFunction("garage.hasNode('tray_cover')",{timeout:60000}).catch(()=>{});await W(500);
 ok(name+' while one tried on is loading: it no longer opens, and its note goes',!!held&&loads&&clear&&await g.evaluate(()=>garage.hasNode('tray_cover')&&!document.body.dataset.part)&&await at()===was,[!!held,loads,clear,await at(),was].join(' '));
 g.off('request',hold);await g.setRequestInterception(false);
}
await end();process.exit(bad?1:0);
