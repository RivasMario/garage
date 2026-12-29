// Saving to the account: two browsers that take turns, a cleared browser, an account that doesn't answer. APP=app node scripts/test-account.mjs
// The page's database is played by a small stand-in here
import {start} from './serve.mjs';const {files}=await import((await import('path')).resolve(process.env.APP)+'/cars/mx5-mazdaspeed-2005/data/areas.js');
let bad=0;const ok=(n,v,x='')=>{if(!v)bad++;console.log(v?'ok  ':'FAIL',n,x)},W=ms=>new Promise(r=>setTimeout(r,ms));
const {g,b,end}=await start(1280,720,false),url=g.url(),docs={},pages=new Set;let down=false;
const push=()=>Promise.all([...pages].map(p=>p.evaluate(d=>window.fakeSnap?.(d),docs).catch(()=>{})));
async function open(late,to=b,at=url){const c=await to.createBrowserContext(),p=await c.newPage();p.on('pageerror',e=>{bad++;console.log('ERR',e.message)});
 await p.exposeFunction('fakeGet',()=>docs);await p.exposeFunction('fakeSet',async(id,v)=>{if(down)throw Error('down');docs[id]=v;push()});
 await p.evaluateOnNewDocument(late=>{window.claude={use:async n=>n==='user'?{id:async()=>'u_1'}:n==='db'?{collection:path=>({doc:id=>({set:async v=>{if(!/^[\w.~:@+-]+$/.test(id))throw Error('bad id '+id);await fakeSet(id,JSON.parse(JSON.stringify(v)))}}),onSnapshot(next){if(path!=='data/users/u_1')throw Error(path);window.fakeSnap=d=>next({docs:Object.entries(d).map(([id,v])=>({id,data:()=>v})),metadata:{fromCache:false}});next({docs:[],metadata:{fromCache:true}});(window.answer=()=>fakeGet().then(window.fakeSnap));if(!late)window.answer()}})}:null}},late);
 const c2=await p.createCDPSession();await c2.send('Network.enable');await c2.send('Network.setBlockedURLs',{urls:Object.values(files).map(f=>'*'+f.model)}); // no 3D file is needed here
 await p.goto(at);await p.waitForFunction('window.garage',{timeout:90000});await p.evaluate(()=>garage.debug.stop());pages.add(p);await W(500);return p}
const car=p=>p.evaluate(()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('garage-fit-')).map(k=>[k.slice(11),JSON.parse(localStorage[k])]).filter(([,v])=>v.option))),pick=(p,k,i)=>p.evaluate((k,i)=>{garage.openFitted();document.querySelectorAll(`input[name=${k}]`)[i].click()},k,i),text=p=>p.evaluate(()=>{garage.openFitted();return document.getElementById('sheet').textContent});
const A=await open();ok('says where it is saved',(await text(A)).includes('in your Claude account'));
await pick(A,'gaugeCluster',1);await A.evaluate(()=>garage.finish('undertray/regular'));await A.evaluate(()=>garage.guide('centerPanel/factory',3));await W(500);
ok('it is in the account',docs['fit-gaugeCluster']?.v.option==='mazdaspeed'&&!!docs['at-centerPanel:factory'],Object.keys(docs).join(' '));
const B=await open();ok('a second browser has it',(await car(B)).undertray?.option==='regular');ok('with the finished job',/Undertray, Regular Miata undertray/.test(await text(B)));ok('and the place in a job',await B.evaluate(()=>!!localStorage['garage-at-centerPanel/factory']));
await pick(B,'gaugeCluster',0);await W(500);ok('a change there comes back',!(await car(A)).gaugeCluster&&(await car(A)).undertray?.option==='regular');
await A.evaluate(()=>{garage.guide('psBelt',3)});await W(300);await pick(B,'latchCaps',1);await W(500);ok('and leaves an open step alone',await A.evaluate(()=>document.body.dataset.mode==='guide'&&document.getElementById('count').textContent.startsWith('Step 4')));
await A.evaluate(()=>localStorage.clear());await A.reload();await A.waitForFunction('window.garage',{timeout:90000});await W(700);ok('a cleared browser gets it back',(await car(A)).undertray?.option==='regular');
await B.evaluate(()=>{garage.openFitted();[...document.querySelectorAll('button')].find(b=>b.textContent==='Remove').click()});await W(500);ok('a removed entry is gone in both',!/Regular Miata undertray2|Undertray, Regular/.test(await text(A)+await text(B)));
await B.evaluate(()=>{garage.openJobs();[...document.querySelectorAll('button')].find(b=>b.textContent==='Reset all jobs').click();[...document.querySelectorAll('button')].find(b=>b.textContent==='Clear').click()});await W(700);
ok('Reset all jobs clears both, not the car',await A.evaluate(()=>!Object.keys(localStorage).some(k=>/^garage-(at|done)-/.test(k)))&&(await car(A)).undertray?.option==='regular');
await A.evaluate(()=>garage.openJobs());await pick(B,'undertray',0);await W(500);const wanted=A.waitForRequest(r=>r.url().endsWith(files.undertray.model),{timeout:60000}).then(()=>true,()=>false);await pick(B,'undertray',2);
ok('a part put on there loads its model here, without leaving Jobs',await wanted&&await A.evaluate(()=>document.getElementById('title').textContent==='Jobs'));
down=true;await pick(A,'centerPanel',1);await W(300);ok('account away: kept here, and it says so',(await car(A)).centerPanel?.option==='factory'&&(await text(A)).includes('this browser only'));
down=false;await pick(A,'latchCaps',0);for(let i=0;i<20&&!(docs['fit-centerPanel']&&(await text(A)).includes('in your Claude account'));i++)await W(250);ok('sent with the next change',docs['fit-centerPanel']?.v.option==='factory'&&(await text(A)).includes('in your Claude account'));
await pick(A,'gaugeCluster',1);await W(300);const C=await open(true);await pick(C,'latchCaps',1);await W(200);await C.evaluate(()=>window.answer());await W(500);
ok('a choice made before the account answers leaves the other places alone',docs['fit-latchCaps'].v.option==='fitted'&&docs['fit-undertray'].v.option==='regular'&&docs['fit-gaugeCluster'].v.option==='mazdaspeed'&&(await car(C)).undertray?.option==='regular'&&(await car(A)).latchCaps?.option==='fitted');
// with saving of the car off
const off=await start(1280,720,false,{saveCar:false}),was=JSON.stringify(docs),D=await open(false,off.b,off.g.url());
const picked=p=>p.evaluate(()=>{garage.openFitted();return document.querySelectorAll('input[name=undertray]')[0].checked?'None':'a part'}),ofCar=d=>JSON.stringify(Object.entries(d).filter(([k])=>/^(fit|done|log)-|^moved$/.test(k)).sort());
ok('saving off: starts as the car came, whatever was saved',docs['fit-undertray'].v.option==='regular'&&await picked(D)==='None');
await pick(D,'undertray',1);ok('a part can still be put on',await picked(D)==='a part'&&(await text(D)).includes('Not saved for now'));
await D.evaluate(()=>{garage.finish('latchCaps');garage.guide('psBelt',2)});await W(500);ok('nothing about the car is saved, but the place in a job is',ofCar(docs)===ofCar(JSON.parse(was))&&!!docs['at-psBelt']&&!await D.evaluate(()=>Object.keys(localStorage).some(k=>/^garage-(fit|done|log|moved)/.test(k))));
await D.evaluate(()=>{localStorage['garage-done-undertray']='1';localStorage['garage-fit-undertray']='{"option":"regular"}'});await D.reload();await D.waitForFunction('window.garage',{timeout:90000});await W(700);
ok('a reload takes it off again, and leaves what this browser had',await picked(D)==='None'&&await D.evaluate(()=>localStorage['garage-done-undertray']==='1'&&!!localStorage['garage-fit-undertray']&&!!localStorage['garage-at-psBelt']));
await off.end();const E=await open();ok('saving on again: the saved car is back',(await car(E)).undertray?.option==='regular');
await end();process.exit(bad?1:0);
