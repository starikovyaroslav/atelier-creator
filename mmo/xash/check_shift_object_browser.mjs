// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-object-browser';await mkdir(out,{recursive:true});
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

async function object(id,action,steps,wrong){
 await grab();await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:10000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:75});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(150);}
 await p.locator('[data-shift-action="'+action+'"]').click({timeout:6000});
 const root=p.locator('.shift-object-workbench');await root.waitFor();await shot(action+'-inspect');assert(await root.locator('[data-object-verb="take"],[data-object-verb="return"]').isDisabled());
 if(wrong){await root.locator('[data-object-field="'+wrong+'"]').click();assert.equal(await root.getAttribute('data-object-step'),'0');}
 for(const [verb,field] of steps){const item=root.locator('[data-object-verb="'+verb+'"][data-object-field="'+field+'"]');await item.click();if(verb==='flip')await shot(action+'-back');}
 await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});const save=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));const evt=save.history.find(e=>e.target===id&&e.action===action);assert(evt);assert.deepEqual(evt.proof,steps.map(([verb,field])=>({verb,field})));console.log('object proof',action,evt.proof);return save;
}
try{
 await p.goto(new URL('/xash/?shift-story=1&quality=0.6&materials=0&debug=1',base).href);await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000});
 await grab();await walk(0,4);await face(0,2);await act('clerk','accept');
 await walk(0,9);await walk(-3,9);await face(-4.8,9);await act('worker','listen');
 await grab();await face(-4.8,9);await object('worker','worker-copy',[['inspect','number'],['flip','back'],['inspect','stamp'],['take','copy']],'holder');
 await walk(-9,9);await walk(-10.3,11.2);await face(-10.3,13);await act('public-regulation','read-rule');
 await walk(-10.3,9);await walk(-10.3,5.5);await face(-10.3,3.8);await object('public-registry','inspect-seal',[['inspect','number'],['flip','back'],['inspect','stamp'],['inspect','correction'],['return','registry']],'section');
 await p.keyboard.press('i');await p.locator('.shift-evidence-journal').waitFor({timeout:5000});assert.match(await p.locator('.shift-evidence-journal').textContent(),/Исходная|Осмотр печати/);await shot('evidence-journal');await p.locator('.arrival-close').click();
 await walk(-10.3,9);await walk(-15,9,8);await p.waitForTimeout(350);await face(-15,0.8);await p.waitForTimeout(250);
 // Long-distance diagonal correction can overshoot a narrow staircase.
 // Align at its center and hold only forward, watching the real hull height.
 await p.keyboard.down('w');try{await p.waitForFunction(()=>{const q=document.body.dataset.nativePose?.split(',').map(Number);return q&&q[2]>135&&q[1]>-60;},{},{timeout:14000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(250);console.log('upper stair',await pose());assert((await pose())[2]>125,'native hull did not reach the upper deck');await walk(-12,0.3,12);assert((await pose())[2]>125,'native hull fell from archive deck');await face(-12,-1);const save=await object('public-archive','archive-copy',[['apply','right'],['take','copy']],'wrong-a');
 assert.equal(save.history.length,6);assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);await writeFile(out+'/report.json',JSON.stringify({status:'pass',save,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external,pose:await pose().catch(()=>null),target:await p.locator('body').getAttribute('data-shift-target'),log:(await p.locator('#log').textContent()).slice(-50000)},null,2));throw e;}finally{await b.close();}
