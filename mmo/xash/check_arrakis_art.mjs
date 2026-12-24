// Visual QA after model-only correction. Seed only earned prior route prefix
// from a verified receipt; walk and interact with the real native lookout.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
import {freshPersona} from './view/rpg-persona.mjs';
import layout from './view/arrakis-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18801/';
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/tithe-browser';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:720,height:480}}),errors=[],external=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
await p.addInitScript(()=>{localStorage.setItem('hive.production.v1','test-sentinel-do-not-touch');});
const pose=()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
const targets=Object.fromEntries(layout.interactions.map(t=>[t.id,t.position]));
async function grab(){const locked=()=>p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas'));if(await locked())return;await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas')||!document.querySelector('.fps-capture').hidden,{},{timeout:10000});if(!await locked()){try{await p.locator('.fps-capture').click({timeout:3500});}catch(e){if(!await locked())throw e;}}await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});}
async function walkTo(x,y,tol=22){await grab();for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const k of keys)await p.keyboard.down(k);await p.waitForTimeout(Math.min(420,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const k of keys)await p.keyboard.up(k);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,[px,py],{x,y});}throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));}
async function face(id){const [tx,,tz]=targets[id];for(let i=0;i<35;i++){const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-tz*36-y,tx*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}await p.waitForFunction(id=>document.body.dataset.arrakisTarget===id,id,{timeout:20000});}
async function use(id,label,answers=[],final=false){
 const [x,,z]=targets[id];await walkTo(x*36,-(z+1.8)*36);await face(id);
 for(let i=0;i<4;i++){await p.keyboard.press('e');if(await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:1800}).then(()=>true,()=>false))break;}
 await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
 console.log('interaction',layout.zoneId,id,await pose());await shot(layout.zoneId+'-'+id);
 await p.getByRole('button',{name:label,exact:true}).click();for(const a of answers)await p.getByRole('button',{name:a,exact:true}).click();
 if(!final){await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();}
}
try{
 const prior=JSON.parse(await readFile(process.env.ARRAKIS_PREVIOUS_RECEIPT,'utf8'));
 assert.equal(prior.status,'pass');const history=prior.history.slice(0,3);assert.equal(history[0].action,'take-water');assert.equal(history[1].action,'hear-guide');assert(history[2].action.startsWith('route-'));
 const checkpoint={version:1,worldId:'arrakis',zoneId:'basin',history};
 await p.addInitScript(checkpoint=>localStorage.setItem('atelier.arrakis.v1',JSON.stringify(checkpoint)),checkpoint);
 await p.goto(new URL('/xash/?world=arrakis',base).href);await p.locator('#arrakis-continue').click();await p.waitForFunction(()=>document.body.dataset.arrakisReady==='true'&&document.body.dataset.nativePose,{},{timeout:120000});
 await grab();await walkTo(0,-36*19);await walkTo(0,0);await use('lookout','Наблюдать Шай-Хулуда с каменного уступа',[],true);
 await p.waitForFunction(()=>document.body.dataset.arrakisScene==='playing'&&Number(document.body.dataset.arrakisWormSegments)>=3&&Number(document.body.dataset.arrakisWormHeight)>=15,{},{timeout:30000});
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/arrakis_worm_head.mdl'),{},{timeout:20000});await shot('shai-hulud');await p.waitForTimeout(1800);await shot('crest');await p.waitForTimeout(1500);await shot('dive');
 await p.waitForFunction(()=>document.body.dataset.arrakisScene==='complete',{},{timeout:35000});const proof=await p.evaluate(()=>({segments:Number(document.body.dataset.arrakisWormSegments),samples:Number(document.body.dataset.arrakisCameraSamples),dust:document.querySelector('#log').textContent.includes('HIVE_ARRAKIS_DUST')}));assert(proof.dust);assert(proof.segments>=3);assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',fixture:'prior verified native route prefix; native walk and trace to lookout, full scene',proof,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external},null,2));throw e;}finally{await b.close();}
