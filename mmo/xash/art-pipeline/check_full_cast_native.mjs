// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile,readFile} from 'node:fs/promises';import layout from '../view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18847/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-art-browser';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport:{width:Number(process.env.HIVE_WIDTH||1280),height:Number(process.env.HIVE_HEIGHT||720)}}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});}
async function walk(x,z,tol=18){await grab();const xx=x*36,yy=-z*36;for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,await pose(),{x,z});}throw Error('Blocked route '+JSON.stringify({x,z,actual:await pose()}));}
async function visit(id,x,y,z){await walk(x,z);const q=await pose();assert(Math.abs(q[2]-(y*36+36))<18,id+' wrong deck '+q[2]);visits.push({id,position:q});console.log('visit',id,q);await shot(id);}
async function face(x,z){for(let i=0;i<36;i++){const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<7)return;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(130,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}throw Error('could not face target');}


async function faceExact(deg){for(let i=0;i<60;i++){const yaw=(await pose())[4],d=((deg-yaw+540)%360)-180;if(Math.abs(d)<2.5)return;const k=d>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(k);await p.waitForTimeout(Math.min(110,Math.max(10,Math.abs(d)*2.4)));await p.keyboard.up(k);await p.waitForTimeout(125);}throw Error('could not align native yaw '+deg);}
async function cross(x,z,toX){await walk(x,z,8);await p.waitForTimeout(250);await faceExact(toX>x?0:180);await p.keyboard.down('w');try{await p.waitForFunction(({x,toX})=>{const q=Number(document.body.dataset.nativePose.split(',')[0])/36;return toX>x?q>=toX-.4:q<=toX+.4;},{x,toX},{timeout:16000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(200);}
async function stepStair(up){await faceExact(up?90:270);await p.keyboard.down('w');try{await p.waitForFunction(up=>{const q=document.body.dataset.nativePose.split(',').map(Number);return up?q[2]>135&&q[1]>-60:q[2]<55&&q[1]<-290;},up,{timeout:16000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(250);}


const report={samples:[],shots:[],errors,external};
const log=()=>p.locator('#log').textContent();
const snap=()=>p.evaluate(()=>({time:Number(document.body.dataset.shiftNpcTime),actors:JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'),native:JSON.parse(document.body.dataset.shiftNpcNative||'{}')}));
const manifest=JSON.parse(await readFile(process.env.HIVE_CAST_MANIFEST,'utf8')).filter(m=>m.style!=='default');
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.7&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1',base).href);
 await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 let weighted=await p.locator('body').getAttribute('data-shift-weighted-cast');assert.equal(weighted.split(';').filter(Boolean).length,7);report.weighted=weighted;
 await grab();
 const close=async(id,x,z)=>{
   await walk(x,z,12);let actor=(await snap()).actors.find(a=>a.id===id);
   if(actor){await face(actor.x,actor.z);await p.waitForTimeout(220);actor=(await snap()).actors.find(a=>a.id===id);}
   const pos=await pose();const dist=actor?Math.hypot(pos[0]/36-actor.x,-pos[1]/36-actor.z):null;await shot(id);
   report.shots.push({id,actor,pose:pos,distance:dist});console.log('shot',id,dist);
 };
 await walk(0,12,12);
 await close('worker',-3.6,10.2);
 await close('queue-resident',-1.3,8.6);
 await close('clerk',0,4);
 await walk(3.5,9.4,12);await cross(5.5,9.4,9.0);
 await close('engineer',11.5,9.0);
 await walk(10.0,9.4,14);await cross(8.0,9.4,5.0);
 await walk(0,9.4,12);await cross(-5.5,9.4,-9.0);
 await close('queue-witness',-9.4,10.7);
 await walk(-9.0,9.4,14);await cross(-8.0,9.4,-5.0);await walk(0,9.4,14);
 await walk(0,3.8,15);await walk(3.5,3.8,12);await close('guard',3.7,-3.6);
 for(let i=0;i<28;i++){report.samples.push(await snap());await p.waitForTimeout(700);}
 const nativeLog=await log(),loaded=[...new Set([...nativeLog.matchAll(/HIVE_ACTOR_LOADED (\S+)/g)].map(m=>m[1]))];
 report.loaded=loaded;assert(manifest.every(m=>loaded.includes('models/hive/'+m.file)));
 assert(report.samples.some(f=>Object.values(f.native).some(a=>a.sequence===13&&a.submitted)));
 assert(report.samples.some(f=>Object.values(f.native).some(a=>a.sequence===1&&a.submitted)));
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 report.status='pass';await writeFile(out+'/report.json',JSON.stringify(report,null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({...report,error:String(e),pose:await pose().catch(()=>null),log:(await log()).slice(-30000)},null,2));throw e;}finally{await b.close();}
