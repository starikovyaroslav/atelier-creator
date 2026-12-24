// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18847/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-art-browser';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport:{width:Number(process.env.HIVE_WIDTH||960),height:Number(process.env.HIVE_HEIGHT||540)}}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});}
async function walk(x,z,tol=18){await grab();const xx=x*36,yy=-z*36;for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,await pose(),{x,z});}throw Error('Blocked route '+JSON.stringify({x,z,actual:await pose()}));}
async function visit(id,x,y,z){await walk(x,z);const q=await pose();assert(Math.abs(q[2]-(y*36+36))<18,id+' wrong deck '+q[2]);visits.push({id,position:q});console.log('visit',id,q);await shot(id);}
async function face(x,z){for(let i=0;i<36;i++){const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<7)return;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(130,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}throw Error('could not face target');}


async function faceExact(deg){for(let i=0;i<60;i++){const yaw=(await pose())[4],d=((deg-yaw+540)%360)-180;if(Math.abs(d)<2.5)return;const k=d>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(k);await p.waitForTimeout(Math.min(110,Math.max(10,Math.abs(d)*2.4)));await p.keyboard.up(k);await p.waitForTimeout(125);}throw Error('could not align native yaw '+deg);}
async function cross(x,z,toX){await walk(x,z,8);await p.waitForTimeout(250);await faceExact(toX>x?0:180);await p.keyboard.down('w');try{await p.waitForFunction(({x,toX})=>{const q=Number(document.body.dataset.nativePose.split(',')[0])/36;return toX>x?q>=toX-.4:q<=toX+.4;},{x,toX},{timeout:16000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(200);}
async function stepStair(up){await faceExact(up?90:270);await p.keyboard.down('w');try{await p.waitForFunction(up=>{const q=document.body.dataset.nativePose.split(',').map(Number);return up?q[2]>135&&q[1]>-60:q[2]<55&&q[1]<-290;},up,{timeout:16000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(250);}

const report={samples:[],effects:[],errors,external};
const log=()=>p.locator('#log').textContent();
const snap=()=>p.evaluate(()=>({time:Number(document.body.dataset.shiftNpcTime),actors:JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'),native:JSON.parse(document.body.dataset.shiftNpcNative||'{}')}));
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality='+String(process.env.HIVE_QUALITY||.85)+'&debug=1',base).href);
 await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 assert.equal(await p.locator('body').getAttribute('data-shift-cast-art'),'true');
 await grab();await walk(0,4,12);await face(0,2);await p.waitForTimeout(500);await shot('clerk-close');
 await walk(0,15,12);await faceExact(90);await p.waitForTimeout(800);await shot('plaza');
 await p.keyboard.press('v');await p.waitForFunction(()=>document.body.dataset.cameraMode==='third',{},{timeout:10000});await p.waitForTimeout(750);await shot('player-third');assert.match(await log(),/HIVE_ACTOR_LOADED models\/hive\/hive_player.mdl/);
 if(process.env.HIVE_PLAYER_MOTION==='1'){
  await p.keyboard.down('Control');await p.waitForFunction(()=>Number(document.body.dataset.nativePose.split(',')[5])<=14,{},{timeout:8000});await shot('player-crouch');assert.match(await log(),/HIVE_PLAYER_ANIM 5 /);await p.keyboard.up('Control');await p.waitForFunction(()=>Number(document.body.dataset.nativePose.split(',')[5])>=24,{},{timeout:8000});
  await p.keyboard.press('Space',{delay:130});await p.waitForFunction(()=>Number(document.body.dataset.nativePose.split(',')[6])===1,{},{timeout:8000});await p.waitForTimeout(500);assert.match(await log(),/HIVE_PLAYER_ANIM [678] /);report.playerMotion='native duck and airborne sequence';
 }
 await p.keyboard.press('v');await p.waitForFunction(()=>document.body.dataset.cameraMode==='first',{},{timeout:10000});
 const enabled=await log();assert.match(enabled,/HIVE_SHIFT_FX_MODE 1/);assert([...enabled.matchAll(/HIVE_SHIFT_FX (\d+) (\d+)/g)].some(m=>Number(m[1])>0&&Number(m[2])<=18));report.effects.push('native particles visible');if(process.env.HIVE_EXPECT_SHAFTS==='1'){assert([...enabled.matchAll(/HIVE_SHIFT_SHAFTS (\d+)/g)].some(m=>Number(m[1])>0&&Number(m[1])<=4));report.effects.push('world-space light shafts submitted');}
 const loaded=[...new Set([...enabled.matchAll(/HIVE_ACTOR_LOADED (\S+)/g)].map(m=>m[1]))];report.loaded=loaded;console.log('loaded models',loaded);assert(loaded.filter(x=>x.includes('shift_hero')).length>=6);assert(loaded.filter(x=>/a_[a-f0-9]{20}/.test(x)).length>=7);
 for(let i=0;i<24;i++){report.samples.push(await snap());await p.waitForTimeout(500);}
 assert(report.samples.some(f=>Object.values(f.native).some(a=>a.sequence>=11&&a.submitted)));
 await p.keyboard.press('Escape');const check=p.getByText('Динамические свет и эффекты',{exact:true}).locator('..').locator('input');await check.waitFor({timeout:10000});await check.uncheck();await p.waitForTimeout(1200);assert.match(await log(),/HIVE_SHIFT_FX_MODE 0/);report.effects.push('disabled');
 await check.check();await p.waitForTimeout(500);assert.match(await log(),/HIVE_SHIFT_FX_MODE 1/);report.effects.push('enabled again');
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);report.status='pass';
 await writeFile(out+'/report.json',JSON.stringify(report,null,2));console.log('ART CAST FX PASS',report.effects);
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),...report,pose:await pose().catch(()=>null),log:(await log()).slice(-50000)},null,2));throw e;}finally{await b.close();}
