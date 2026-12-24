// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-npc-browser';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport:{width:720,height:480}}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});}
async function walk(x,z,tol=18){await grab();const xx=x*36,yy=-z*36;for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,await pose(),{x,z});}throw Error('Blocked route '+JSON.stringify({x,z,actual:await pose()}));}
async function visit(id,x,y,z){await walk(x,z);const q=await pose();assert(Math.abs(q[2]-(y*36+36))<18,id+' wrong deck '+q[2]);visits.push({id,position:q});console.log('visit',id,q);await shot(id);}
async function face(x,z){for(let i=0;i<36;i++){const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<7)return;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(130,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}throw Error('could not face target');}

async function act(id,action){
 await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:10000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:75});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(150);}
 const btn=p.locator('[data-shift-action="'+action+'"]');await btn.waitFor({timeout:6000});await shot(action+'-modal');await btn.click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});
 const save=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));assert(save.history.some(e=>e.action===action&&e.target===id));console.log('verified',id,action,save.history.length);await shot(action+'-after');return save;
}

const frames=[];
const snap=()=>p.evaluate(()=>({time:Number(document.body.dataset.shiftNpcTime),actors:JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'),native:JSON.parse(document.body.dataset.shiftNpcNative||'{}')}));
try{
 await p.goto(new URL('/xash/?shift-story=1&npc=1&npcProbe=1&quality=0.6&materials=0&debug=1',base).href);await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});await grab();
 await walk(0,4);await face(0,2);await p.waitForFunction(()=>document.body.dataset.shiftTarget==='clerk',{},{timeout:10000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:75});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(150);}
 await p.locator('[data-shift-action="accept"]').waitFor({timeout:6000});const first=await snap();await p.waitForTimeout(1600);const next=await snap(),a=first.actors.find(x=>x.id==='clerk'),c=next.actors.find(x=>x.id==='clerk');assert.deepEqual([a.x,a.y,a.z],[c.x,c.y,c.z]);assert.equal(c.state,'talk');await shot('npc-talk');await p.locator('[data-shift-action="accept"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});const durable=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));assert(durable.history[0].observation.witnesses.some(w=>w.id==='clerk'));assert(!durable.history[0].observation.witnesses.some(w=>w.id==='engineer'));await walk(0,15);
 const time0=(await snap()).time;let nextShot=20;
 while(true){const f=await snap();frames.push(f);if(f.time-time0>=nextShot){await shot('world-'+nextShot);nextShot+=40;}if(f.time-time0>=120)break;await p.waitForTimeout(500);}
 const changed=new Set(),nativeChanged=new Set(),roles=new Set(),states=new Set();const last=new Map(),lastNative=new Map();
 for(const sample of frames){
  for(const a of sample.actors){roles.add(a.id);states.add(a.state);const prev=last.get(a.id);if(prev&&Math.hypot(a.x-prev.x,a.y-prev.y,a.z-prev.z)>.03)changed.add(a.id);if(a.id!=='ration-keeper')assert(a.z>-8.7,'closed gate crossed');last.set(a.id,a);}
  for(const [slot,a] of Object.entries(sample.native)){const prev=lastNative.get(slot);if(prev&&a.submitted&&Math.hypot(a.x-prev.x,a.y-prev.y,a.z-prev.z)>.03)nativeChanged.add(slot);lastNative.set(slot,a);}
 }
 assert.equal(roles.size,7);assert(changed.size>=6);assert(nativeChanged.size>=6);assert(states.size>=5);assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',seconds:frames.at(-1).time-time0,roles:[...roles],changed:[...changed],nativeChanged:[...nativeChanged],states:[...states],frames,errors,external,sockets},null,2));console.log('NPC_PASS',frames.length,[...nativeChanged], [...states]);
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),frames,errors,external,pose:await pose().catch(()=>null),log:(await p.locator('#log').textContent()).slice(-50000)},null,2));throw e;}finally{await b.close();}
