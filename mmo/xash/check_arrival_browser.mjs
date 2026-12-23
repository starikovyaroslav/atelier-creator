// Full production-atrium story proof in real Xash3D WASM. Native keyboard
// locomotion and world pose samples; no DOM teleport or reward-state writes.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {ARRIVAL_TARGETS as T} from './view/arrival-content.mjs';
const fixture=await readFile(process.env.HIVE_UPLINK_FIXTURE);
assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const approach=process.env.HIVE_ARRIVAL_APPROACH||'legal';
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18771/';
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/arrival-'+approach;
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await browser.newPage({viewport:{width:720,height:480}}),errors=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
const pose=async()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const stage=()=>p.locator('body').getAttribute('data-arrival-stage');
async function ready(expected){
 await p.waitForFunction(v=>document.body.dataset.arrivalReady==='true'&&document.body.dataset.arrivalStage===v&&document.body.dataset.nativePose,expected,{timeout:120000});
 assert.equal(await p.locator('#error').textContent(),'');assert.equal(await p.locator('body').getAttribute('data-arrival-actors'),'8');
 await grab();
}
async function grab(){
 if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
}
async function walkTo(x,y,tolerance=24){
 await grab();
 for(let i=0;i<100;i++){
  const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;
  if(Math.hypot(dx,dy)<tolerance)return;
  if(i%20===19)console.log('WALK_PROGRESS',i,[px,py],{x,y});
  const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a);
  const keys=[];if(Math.abs(fore)>tolerance*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tolerance*.45)keys.push(right>0?'d':'a');
  for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(420,Math.max(75,Math.hypot(dx,dy)*1.5)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);
 }
 throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));
}
async function face(id){
 const t=T[id];
 for(let i=0;i<30;i++){
  const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-t.z*36-y,t.x*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;
  if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);
 }
 await p.waitForFunction(id=>document.body.dataset.arrivalTarget===id,id,{timeout:15000});
}
async function talk(id,button){
 const t=T[id];await walkTo(t.x*36,-(t.z+1.7)*36,18);await face(id);
 await p.keyboard.press('e');
 await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
 console.log('INTERACTION',id,await p.locator('.arrival-dialog-title').textContent(),await pose());
 if(button){await p.getByRole('button',{name:new RegExp(button)}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});}
}
try{
 await p.goto(new URL('/xash/?atrium=1&story=1&quality=0.6&debug=1',base).href);await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.arrivalIntro==='playing',{},{timeout:120000});if(approach==='witness'&&await p.locator('.arrival-skip').isVisible())await p.locator('.arrival-skip').click({force:true,timeout:8000}).catch(async e=>{if(await p.locator('body').getAttribute('data-arrival-intro')!=='complete')throw e;});await ready('arrival');assert.equal(await p.locator('body').getAttribute('data-arrival-intro'),'complete');
 const introResult=await p.locator('body').getAttribute('data-arrival-intro-result');
 if(approach==='legal'){
  assert.equal(introResult,'landed','cinematic must wait for actual native docking');
  assert(Number(await p.locator('body').getAttribute('data-arrival-lift-camera-samples'))>2);
 }else assert(['skipped','landed'].includes(introResult));
 await p.waitForFunction(()=>document.body.dataset.arrivalLiftStatus==='landed'&&document.body.dataset.arrivalLiftStarted==='true'&&document.body.dataset.arrivalLiftMoving==='true',{},{timeout:30000});
 const liftDelta=Number(await p.locator('body').getAttribute('data-arrival-lift-delta'));assert(Math.abs(liftDelta-162)<=4);
 console.log('NATIVE_LIFT',introResult,liftDelta,await p.locator('body').getAttribute('data-arrival-lift-samples'));
await p.waitForFunction(()=>/HIVE_ACTOR_LOADED models\/hive/.test(document.querySelector('#log').textContent),{},{timeout:30000});
 await p.waitForFunction(()=>/HIVE_NORMAL_LOADED[^\n]*AT_COOL_normal/i.test(document.querySelector('#log').textContent)&&document.querySelector('#log').textContent.includes('HIVE_NORMAL_SHADER_ACTIVE'),{},{timeout:20000});
 const firstCargo=Number(await p.locator('body').getAttribute('data-arrival-cargo-x'));
 await p.waitForFunction(x=>Math.abs(Number(document.body.dataset.arrivalCargoX)-x)>.12,firstCargo,{timeout:15000});
 await p.waitForFunction(()=>/HIVE_ACTOR_SEQUENCE 6 1/.test(document.querySelector('#log').textContent),{},{timeout:20000});
 await p.screenshot({path:out+'/arrival-entry.png',timeout:60000});
 await p.keyboard.press('Escape');
 await p.locator('.arrival-pause:not([hidden])').waitFor({timeout:20000});
 await p.getByLabel('Без звука').check();assert.equal(await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.campaign.settings.v1')).muted),true);
 await p.getByLabel('Без звука').uncheck();
 await p.getByRole('button',{name:'Вернуться в игру'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();
 // The browser's capture click can perturb the initial native yaw. Align
 // with the corridor by actual keyboard look, not by writing view state.
 for(let i=0;i<30;i++){
  const yaw=(await pose())[4],delta=((90-yaw+540)%360)-180;if(Math.abs(delta)<2)break;
  const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(85,Math.max(20,Math.abs(delta)*2)));await p.keyboard.up(key);await p.waitForTimeout(140);
 }
 console.log('ARRIVAL_READY',await pose());
 await talk('clerk','Получить временный наряд');assert.equal(await stage(),'investigate');
 if(approach==='legal')await talk('terminal','VII–17 / действительна');else await talk('worker','Записать свидетельство');
 await talk('clerk',approach==='legal'?'Предъявить подтверждённую печать':'Подтвердить сбой вместе с Иво');
 await p.waitForFunction(()=>document.body.dataset.arrivalStage==='permit'&&document.body.dataset.arrivalGateNative==='true',{},{timeout:30000});
 assert.equal(await p.locator('body').getAttribute('data-arrival-decision'),approach);assert.equal(Number(await p.locator('body').getAttribute('data-arrival-worker-z')),approach==='witness'?-6.4:T.worker.z);
 await p.screenshot({path:out+'/permit.png',timeout:60000});await grab();
 // Walk native geometry through the previously closed gate; do not set origin.
 await walkTo(-360,-100,18);await walkTo(-360,115,20);
 await talk('exit','Продолжить');assert.equal(await stage(),'complete');
 await p.screenshot({path:out+'/complete.png',timeout:60000});
 await p.reload();await p.locator('#arrival-continue').click();await ready('complete');assert.equal(await p.locator('body').getAttribute('data-arrival-intro'),'skipped-continue');await p.waitForFunction(()=>document.body.dataset.arrivalLiftStatus==='landed'&&document.body.dataset.arrivalLiftMoving==='true',{},{timeout:30000});await p.waitForFunction(()=>document.body.dataset.arrivalGateNative==='true');
 assert.equal(await p.locator('body').getAttribute('data-arrival-decision'),approach);assert.equal(sockets,0);assert.deepEqual(errors,[]);
 await writeFile(out+'/report.json',JSON.stringify({approach,stage:await stage(),nativeGate:true,ambientWalk:true,pauseSettings:true,nativeLift:true,liftDelta,introResult,errors,sockets},null,2));console.log('PASS ARRIVAL',approach);
}catch(e){await p.screenshot({path:out+'/failed.png',timeout:60000});const info=await p.evaluate(()=>({body:{...document.body.dataset},error:document.querySelector('#error')?.textContent,log:document.querySelector('#log')?.textContent?.slice(-4000)}));console.log(info);await writeFile(out+'/failed.json',JSON.stringify(info,null,2));throw e;}finally{await browser.close();}
