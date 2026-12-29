// circ.mjs OUT dark? w h [ids]
import fs from 'fs';import {start} from './serve.mjs';
const [out,dark,w,h,...ids]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const {g,end}=await start(+w,+h,dark=='1');
await g.evaluate(()=>garage.debug.stop());
export const snap=async name=>{await g.waitForFunction('garage.ready()',{timeout:90000});const u=await g.evaluate(()=>{document.getElementById('snap')?.remove();garage.debug.set(2.6);garage.debug.draw(1000,true);return garage.debug.renderer.domElement.toDataURL('image/png')});await g.evaluate(u=>{const i=Object.assign(new Image(),{id:'snap'});i.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none';i.src=u;document.getElementById('gl').after(i);return i.decode()},u);await g.screenshot({path:`${out}/${name}.png`});const o=await g.evaluate(()=>{const s=document.getElementById('sheet');return [s.scrollWidth-s.clientWidth,s.scrollHeight]});console.log(name,o[0]>0?'TOO WIDE '+o[0]:'',o[1])};
const all=ids.length?ids:await g.evaluate(async()=>Object.keys((await import('/'+garage.at+'data/circuits.js')).default));
for(const id of all){if(id.includes('.')){const[c,p]=id.split('.');await g.evaluate(c=>garage.openCircuit(c),c);await g.waitForFunction('garage.ready()',{timeout:90000});await g.evaluate(p=>garage.openPart(p),p);await snap(c+'_'+p)}else if(id=='home'){await g.evaluate(()=>{garage.home();document.getElementById('wiring').scrollIntoView()});await snap('home')}else{await g.evaluate(c=>garage.openCircuit(c),id);await snap(id);}}
await end();
