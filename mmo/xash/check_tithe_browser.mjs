// Test fixture seeds a previously completed Arrival only. All Tithe
// movement, traces and decisions are obtained through the running engine.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
import {freshPersona} from './view/rpg-persona.mjs';
import layout from './view/tithe-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18801/';
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/tithe-browser';
await mkdir(out,{recursive:true});
const fixture={version:4,worldId:'hive',zoneId:'atrium-vii',player:{name:'Пилигрим',appearance:CAMPAIGN_DEFAULT,persona:freshPersona('clerk')},progress:{stage:'complete',items:{permit:1,testimony:1,auditReceipt:1,rationReceipt:1},awards:{permit:true},credits:40,xp:25,reputation:{authority:0,residents:2},decision:'witness',checkpoint:'service-passage',completed:true,legacyPermit:false,legacyRation:false,skillUses:{}}};
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:720,height:480}}),errors=[],external=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
await p.addInitScript(s=>{if(!localStorage.getItem('hive.arrival.v1'))localStorage.setItem('hive.arrival.v1',JSON.stringify(s));},fixture);
const pose=()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
const targets=Object.fromEntries(layout.interactions.map(t=>[t.id,t.position]));
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});}
async function walkTo(x,y,tol=22){await grab();for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const k of keys)await p.keyboard.down(k);await p.waitForTimeout(Math.min(420,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const k of keys)await p.keyboard.up(k);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,[px,py],{x,y});}throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));}
async function face(id){const [tx,,tz]=targets[id];for(let i=0;i<35;i++){const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-tz*36-y,tx*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}await p.waitForFunction(id=>document.body.dataset.chapterTarget===id,id,{timeout:20000});}
async function talk(id,label,final=false){const [x,,z]=targets[id];await walkTo(x*36,-(z+1.8)*36);await face(id);await p.keyboard.press('e');await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});console.log('interaction',id,await pose());await shot(id);await p.getByRole('button',{name:label,exact:true}).click();if(id==='cargo-west'||id==='cargo-east'){await p.getByRole('button',{name:id==='cargo-west'?'Фильтры, пломба сломана':'Вчерашняя партия',exact:true}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Сверьте/);await p.getByRole('button',{name:id==='cargo-west'?'Провизия, пломба цела':'Фильтры, сегодняшняя дата',exact:true}).click();}if(!final){await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();}}
try{
 await p.goto(new URL('/xash/?atrium=1&story=1',base).href);
 await p.locator('#hive-campaign-continue').click();await p.waitForURL('**/xash/?chapter=tithe');await p.locator('#demo').click();
 await p.waitForFunction(()=>document.body.dataset.chapterReady==='true'&&document.body.dataset.nativePose&&document.body.dataset.chapterActors==='5',{},{timeout:120000});
 assert.equal(await p.locator('body').getAttribute('data-bootstrap'),'original');assert.equal(await p.locator('body').getAttribute('data-hive-map'),'hive_tithe');await grab();
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_ORIGINAL_BOOTSTRAP_NATIVE')&&document.querySelector('#log').textContent.includes('HIVE_CHAPTER_ENABLED')&&document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive'),{},{timeout:30000});
 await shot('entry');console.log('TITHE_READY',await pose());
 await talk('mara','Взять накладную');
 await talk('cargo-west','Сверить А-17: провизия, пломба цела');
 await walkTo(0,-(9)*36);
 await talk('sari','Записать показание Сари');
 await talk('cargo-east','Сверить Б-04: фильтры, сегодня');
 await walkTo(0,36*2);
 await talk('ledger','Исправить ведомость без обвинения');
 await p.keyboard.press('i');await p.locator('.arrival-journal:not([hidden])').waitFor();await shot('journal');await p.keyboard.press('Escape');await grab();
 await walkTo(4*36,8*36);await walkTo(4*36,18*36);await talk('freight-lift','Перейти к вокс-узлу',true);
 const stored=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.production.v1')));
 assert.deepEqual(stored.history.map(e=>e.action),['open-tithe','inspect-west','hear-sari','inspect-east','tithe-bargain','tithe-depart']);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',history:stored.history,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failed.json',JSON.stringify({error:String(e),errors,external,sockets,pose:await pose().catch(()=>null),log:(await p.locator('#log').textContent().catch(()=>'' )).slice(-12000)},null,2));throw e;}finally{await b.close();}
