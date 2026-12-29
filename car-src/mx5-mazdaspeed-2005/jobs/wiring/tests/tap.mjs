import {start} from './serve.mjs';
const {g,end}=await start(390,844,false,{touch:true});const say=(...a)=>console.log(...a);
await g.evaluate(()=>garage.debug.stop());
await g.evaluate(i=>{if(i.length)window.__ids=i},process.argv.slice(2));const out=await g.evaluate(async()=>{const res=[],D=garage.debug,C=(await import('/'+garage.at+'data/circuits.js')).default;const ready=async()=>{for(let i=0;i<600&&!garage.ready();i++)await new Promise(r=>setTimeout(r,100));D.set(2.6);D.draw(1000,true)};
 for(const id of (window.__ids||Object.keys(C))){garage.openCircuit(id);await ready();const bs=[...document.querySelectorAll('.circuit button')];let ok=0;const n=bs.length;
  for(let i=0;i<n;i++){const b=document.querySelectorAll('.circuit button')[i],name=b.querySelector('span:nth-child(2)').childNodes[0].textContent;b.click();D.set(2.6);D.draw(1000,true);const h=document.querySelector('#part h2').textContent,note=[...document.querySelectorAll('.block h2')].map(x=>x.textContent);if(!note.includes('Wiring'))res.push(id+': no way back at '+name);if(h===name||/connector|Fuse/.test(name))ok++;else res.push(id+': '+name+' opened '+h);garage.closePart();D.set(2.6);D.draw(1000,true)}
  res.push(id+' '+ok+' of '+n+' stops open');
  // taps on the picture
  const seen={},P=new D.camera.position.constructor();D.set(2.6);D.draw(1000,true);const w=390,hh=D.renderer.domElement.clientHeight;let bad=0,hit=0;
  const nodes=[...new Set(C[id].legs.flatMap(l=>l.path.map(s=>s.node||s)))].filter(n=>D.nodes&&D.nodes[n]&&/^wire_[fird]_/.test(n));
  for(const n of nodes){let got=null;for(const c of D.cloudsOf(D.nodes[n])){const i=Math.floor(c.n/2)*3;P.set(c.p[i],c.p[i+1],c.p[i+2]).project(D.camera);D.pick((P.x+1)/2*w,(1-P.y)/2*hh);got=document.querySelector('#part h2')?.textContent;garage.closePart();D.set(2.6);D.draw(1000,true);if(got)break}got?hit++:bad++;}
  res.push(id+' taps on wires: '+hit+' hit, '+bad+' missed')}
 // isolate, undo, home
 garage.openCircuit('soundRear');await ready();garage.openPart('wireX07');document.getElementById('isolate').click();const iso=garage.isolated();document.getElementById('undo').click();res.push('isolate '+iso+', undone '+garage.isolated()+', signal wire solid '+!D.faint('wire_f_rear_signal')+', door faint '+D.faint('door_shell'));garage.closePart();garage.home();D.draw(1000,true);res.push('home: door solid '+!D.faint('door_shell'));garage.openJob(Object.keys((await import('/'+garage.at+'data/jobs.js')).default)[0]);res.push('job opens');
 return res});out.forEach(x=>say(x));await end();
