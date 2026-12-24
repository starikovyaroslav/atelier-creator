// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-legal-ending-browser';await mkdir(out,{recursive:true});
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

try{
 await p.goto(new URL('/xash/?shift-story=1&quality=0.6&debug=1'+(process.env.HIVE_SHIFT_ART==='1'?'&art-pass=1&cast=1':'&materials=0'),base).href);await p.locator('#shift-origin').selectOption('mechanic');await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000});
 await grab();await walk(0,4);await face(0,2);await act('clerk','accept');
 await walk(0,9);await walk(11.5,9);await face(11.5,7);await act('engineer','service-access');
 await walk(11.5,-3.9);await walk(14,-3.0);await face(14,-3.9);
 await p.waitForFunction(()=>document.body.dataset.shiftTarget==='service-panel',{},{timeout:12000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:75});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(150);}
 await p.locator('[data-shift-action="skill-selftest"]').click();await p.locator('[data-panel-confirm]').click();assert.equal(await p.locator('body').getAttribute('data-shift-panel-mode'),'mismatch');assert.equal(await p.locator('body').getAttribute('data-shift-event-count'),'2');
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/shift_panel_mismatch.mdl'),{},{timeout:15000});await shot('panel-mismatch');
 await p.getByRole('button',{name:'Самодиагностика линии VII'}).click();assert.match(await p.locator('.shift-panel-reading').textContent(),/6.0/);await p.locator('[data-panel-confirm]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});assert.equal(await p.locator('body').getAttribute('data-shift-panel-mode'),'matched');
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/shift_panel_matched.mdl'),{},{timeout:15000});await shot('panel-matched');
 await grab();await face(14,-3.9);await p.waitForFunction(()=>document.body.dataset.shiftTarget==='service-panel',{},{timeout:10000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:75});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(150);}
 await p.locator('[data-shift-action="print-counter-copy"]').click();await p.locator('[data-object-verb="inspect"][data-object-field="number"]').click();await p.locator('[data-object-verb="take"]').click();
 const save=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));assert.equal(save.history.length,4);assert.deepEqual(save.history[2].proof,{channel:'B',multiplier:2,confirmed:true});await shot('panel-receipt');
 await walk(9,-3.5);await walk(0,-3.5);await walk(-3.2,-2);await walk(-3.2,2);await walk(0,4);await face(0,2);await act('clerk','legal');
 await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true',{},{timeout:15000});assert.equal(await p.locator('body').getAttribute('data-shift-decision'),'legal');assert.equal(await p.locator('body').getAttribute('data-shift-ivo-state'),'waiting');
 await p.keyboard.press('i');await p.locator('.shift-evidence-journal').first().waitFor({timeout:5000});assert.match(await p.locator('.shift-action-dialog').textContent(),/Кредиты: 20/);await p.locator('[data-shift-train="communication"]').click();assert(await p.locator('[data-shift-train="technique"]').isDisabled());await shot('skill-trained');await p.locator('.arrival-close').click();
 await walk(-3.2,2);await walk(-3.2,-2);await walk(0,-6);await walk(0,-10);await walk(-4,-13.3);await face(-4,-15);await act('ration','ration');
 await walk(0,-23.2);await face(0,-25);const finished=await act('exit','exit');assert.equal(finished.history.length,8);assert.equal(finished.origin,'mechanic');assert.equal(await p.locator('body').getAttribute('data-shift-ivo-state'),'waiting');await shot('legal-ending');
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);await writeFile(out+'/report.json',JSON.stringify({status:'pass',save:finished,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external,pose:await pose().catch(()=>null),log:(await p.locator('#log').textContent()).slice(-50000)},null,2));throw e;}finally{await b.close();}
