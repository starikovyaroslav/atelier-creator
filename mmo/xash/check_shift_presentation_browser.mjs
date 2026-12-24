// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {shiftState} from './view/shift-vii-domain.mjs';import {chromium} from '@playwright/test';import {mkdir,writeFile,readFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-npc-ending-browser';await mkdir(out,{recursive:true});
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

const snapshot=()=>p.evaluate(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'));
async function approach(id,actionMode=false){
 for(let i=0;i<10;i++){
   await grab();const a=(await snapshot()).find(x=>x.id===id);assert(a);const q=await pose(),px=q[0]/36,pz=-q[1]/36,dx=px-a.x,dz=pz-a.z,d=Math.hypot(dx,dz);
   if(d>2.2){const n=Math.max(.01,d);await walk(a.x+dx/n*1.35,a.z+dz/n*1.35,12);}
   const now=(await snapshot()).find(x=>x.id===id);await face(now.x,now.z);
   try{await p.waitForFunction(({id,actionMode})=>document.body.dataset[actionMode?'shiftTarget':'shiftQuickTarget']===id,{id,actionMode},{timeout:1600});return;}catch{}
 }
 throw Error('Cannot approach moving '+id);
}
async function greet(id){
 await approach(id);const previous=Number(await p.locator('body').getAttribute('data-shift-quick-count')||0);const count=Number(await p.locator('body').getAttribute('data-shift-event-count'));
 for(let i=0;i<3;i++){await p.keyboard.press('f',{delay:70});try{await p.waitForFunction(n=>Number(document.body.dataset.shiftQuickCount)>n,previous,{timeout:1000});break;}catch{}}
 assert.equal(await p.locator('body').getAttribute('data-shift-quick-spoken'),id);assert.equal(await p.locator('.shift-action-dialog').evaluate(n=>n.open),false);assert(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')));assert.equal(Number(await p.locator('body').getAttribute('data-shift-event-count')),count);
 const r={id,line:await p.locator('.shift-quick-toast').textContent()};console.log('quick',r);await shot('quick-'+id);await p.waitForFunction(()=>document.querySelector('.shift-quick-toast').hidden,{},{timeout:5000});return r;
}
async function directed(id,action,skip=false){
 await approach(id,true);await p.waitForTimeout(180);const before=await pose();
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:70});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(120);}
 await p.locator('[data-shift-action="'+action+'"]').waitFor({timeout:6000});await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='true',{},{timeout:6000});assert.equal(await p.locator('body').getAttribute('data-shift-dialogue-scene'),'shift-dialogue-'+id);const during=await pose();assert(Math.hypot(before[0]-during[0],before[1]-during[1],before[2]-during[2])<12);
 await shot('dialogue-'+id);
 if(skip){await p.locator('[data-dialogue-skip]').click();await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='false',{},{timeout:6000});assert(await p.locator('.shift-action-dialog').evaluate(n=>n.open));}
 await p.locator('[data-shift-action="'+action+'"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='false',{},{timeout:6000});
}

async function crossOpening(x,z,toX){
 await walk(x,z,9);await p.waitForTimeout(300);
 // Align perpendicular to the wall using native turn keys, not lateral
 // pulses, which overshoot the narrow opening at long distances.
 const desired=toX>x?0:180;
 for(let i=0;i<50;i++){const yaw=(await pose())[4],d=((desired-yaw+540)%360)-180;if(Math.abs(d)<2.5)break;const k=d>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(k);await p.waitForTimeout(Math.min(110,Math.max(10,Math.abs(d)*2.4)));await p.keyboard.up(k);await p.waitForTimeout(125);}
 await p.keyboard.down('w');try{await p.waitForFunction(({x,toX})=>{const q=Number(document.body.dataset.nativePose.split(',')[0])/36;return toX>x?q>=toX-.4:q<=toX+.4;},{x,toX},{timeout:18000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(200);
}

const saveKey='hive.shift-vii.lab.v1',saveNow=()=>p.evaluate(key=>JSON.parse(localStorage.getItem(key)),saveKey);
const url=new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=0.6&presentation=1&debug=1',base).href;
try{
 const prior=JSON.parse(await readFile(process.env.HIVE_NATIVE_FIXTURE,'utf8')).save;assert(shiftState(prior).finished);
 // Actual previously recorded native save is a clearly labelled QA fixture.
 await p.goto(url);await p.evaluate(({key,prior})=>localStorage.setItem(key,JSON.stringify(prior)),{key:saveKey,prior});await p.reload();await p.locator('body.shift-production').waitFor();
 assert.equal(await p.locator('#demo').textContent(),'Продолжить смену');
 await p.locator('#demo').click();if(process.env.HIVE_EXPECT_RESUME!=='1')await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000});if(process.env.HIVE_EXPECT_RESUME==='1')assert.equal(await p.locator('body').getAttribute('data-shift-intro'),'resumed');assert.deepEqual(await saveNow(),prior);assert.match(await p.locator('.arrival-goal').textContent(),/закрыта/);await shot('continued');
 await p.reload();await p.getByRole('button',{name:'Новая смена',exact:true}).click();await p.getByRole('button',{name:'Отмена',exact:true}).click();assert.deepEqual(await saveNow(),prior);await p.getByRole('button',{name:'Новая смена',exact:true}).click();await p.getByRole('dialog',{name:'Начать новую смену'}).getByRole('button',{name:'Начать новую смену',exact:true}).click();assert.deepEqual(await saveNow(),prior);
 const backup=await p.evaluate(()=>Object.keys(localStorage).filter(k=>k.startsWith('hive.shift-vii.backup.')).map(k=>JSON.parse(localStorage.getItem(k))));assert(backup.some(s=>JSON.stringify(s)===JSON.stringify(prior)));await p.locator('#shift-origin').selectOption('mechanic');await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000});
 assert.equal(await p.locator('body').getAttribute('data-shift-event-count'),'0');assert.deepEqual(await saveNow(),prior);
 await grab();await walk(0,4);await directed('clerk','accept');const fresh=await saveNow();assert.equal(fresh.history.length,1);assert.equal(fresh.origin,'mechanic');
 await walk(0,9);await directed('worker','listen');await approach('worker',true);await p.keyboard.press('e',{delay:90});await p.locator('[data-shift-action="ivo-home"]').click();await shot('optional-story');const before=shiftState(await saveNow());await p.locator('[data-side-remember="ivo-home"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});const after=shiftState(await saveNow());assert.equal(after.eventCount,before.eventCount+1);assert.deepEqual(after.progress,before.progress);assert.deepEqual(after.facts,before.facts);assert(after.used['ivo-home']);
 if(process.env.HIVE_SECOND_SIDE==='1'){
  await grab();await walk(-3.8,9);await crossOpening(-3.8,9,-9.3);await walk(-10.3,11.2);await face(-10.3,13);await act('public-regulation','read-rule');await grab();await face(-10.3,13);await p.waitForFunction(()=>document.body.dataset.shiftTarget==='public-regulation',{},{timeout:10000});await p.keyboard.press('e',{delay:90});await p.locator('[data-shift-action="registry-deduction"]').click();const b=shiftState(await saveNow());await p.locator('[data-side-remember="registry-deduction"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});const a=shiftState(await saveNow());assert.deepEqual(a.progress,b.progress);assert.deepEqual(a.facts,b.facts);assert(a.used['registry-deduction']);await shot('second-optional');
 }
 await grab();await p.keyboard.press('i');await p.locator('.shift-map-panel').waitFor();assert.match(await p.locator('.shift-evidence-records').textContent(),/Кого ждёт паёк/);if(process.env.HIVE_SECOND_SIDE==='1')assert.match(await p.locator('.shift-evidence-records').textContent(),/Невыданный остаток/);assert.equal(await p.locator('.shift-map-panel svg').count(),1);await p.locator('.shift-evidence-notes summary').click();await p.getByRole('button',{name:'Показать следующую подсказку'}).click();await shot('journal-map');
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',continue:true,newBackup:true,firstAction:true,optionalWithoutReward:true,secondOptional:process.env.HIVE_SECOND_SIDE==='1',mapHint:true,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external,log:(await p.locator('#log').textContent()).slice(-40000)},null,2));throw e;}finally{await b.close();}
