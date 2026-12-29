// tap_ours.mjs [ids] : copy to next-tools/, run with APP=folder. Computer layout. Every stop of the list must open its part, and a click on each of our objects in the picture must open that part.
import {start} from './serve.mjs';
const {g,end}=await start(1280,720,false);await g.evaluate(()=>garage.debug.stop());await g.waitForFunction('garage.ready()',{timeout:90000});
for(const id of process.argv.slice(2)){await g.evaluate(i=>garage.openCircuit(i),id);await g.waitForFunction('garage.ready()',{timeout:90000});
 console.log(await g.evaluate(async id=>{const D=garage.debug,C=(await import('/'+garage.at+'data/circuits.js')).default,P=(await import('/'+garage.at+'data/parts.js')).default,c=D.renderer.domElement,V=new D.camera.position.constructor(),set=()=>{D.set(2.6);D.draw(1000,true)};set();
  const owner={};for(const k in P)if(!P[k].hidden)for(const n of P[k].nodes)owner[n]=k;const own=n=>P[owner[n]||owner[n.replace(/_r$/,'')]];
  let n=document.querySelectorAll('.circuit button').length,ok=0;const wrong=[];
  for(let i=0;i<n;i++){const b=document.querySelectorAll('.circuit button')[i];b.click();const h=document.querySelector('#part h2')?.textContent;h?ok++:wrong.push(b.textContent);garage.closePart()}
  garage.home();garage.openCircuit(id);set();
  const nodes=[...new Set(C[id].legs.flatMap(l=>l.path.map(s=>s.node||s)))].filter(x=>typeof x==='string'&&D.nodes[x]&&/^(pwr_|lamp_)/.test(x)),miss=[];let hit=0;
  for(const x of nodes){let got=false;for(const cl of D.cloudsOf(D.nodes[x])){for(let s=1;s<14&&!got;s++){const i=Math.floor(cl.n*s/14)*3;V.set(cl.p[i],cl.p[i+1],cl.p[i+2]).project(D.camera);const px=(V.x+1)/2*c.clientWidth,py=(1-V.y)/2*c.clientHeight;if(px<0||py<0||px>c.clientWidth||py>c.clientHeight)continue;D.pick(px,py);const h=document.querySelector('#part h2')?.textContent;if(h){got=h===own(x).name;garage.closePart()}set()}if(got)break}got?hit++:miss.push(x)}
  return id+': stops '+ok+' of '+n+' '+wrong.join()+', clicks '+hit+' of '+nodes.length+' '+miss.join(' ')},id))}
await end();
