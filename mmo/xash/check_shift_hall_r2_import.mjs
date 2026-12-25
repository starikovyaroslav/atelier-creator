// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {shiftState} from './view/shift-vii-domain.mjs';import {chromium} from '@playwright/test';import {mkdir,writeFile,readFile} from 'node:fs/promises';import {createHash} from 'node:crypto';import {fileURLToPath} from 'node:url';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-npc-ending-browser';await mkdir(out,{recursive:true});
// QA-only viewport controls. Game assets, mechanics, original BSP and
// art-quality screenshot fixtures are unchanged; engine quality stays .6.
const viewport={width:Number(process.env.HIVE_TEST_WIDTH||720),height:Number(process.env.HIVE_TEST_HEIGHT||480)};
assert(Number.isInteger(viewport.width)&&Number.isInteger(viewport.height)&&viewport.width>=540&&viewport.height>=400);
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const bspSha=createHash('sha256').update(await readFile(process.env.HIVE_HALL_BSP)).digest('hex');
assert.equal(bspSha,'5be9382abb226fa371c1b93e5c90207543e2f2390f3d5b2e87bb38cf524f579b');
const nativeRequests=[];p.on('response',r=>{if(new URL(r.url()).pathname.endsWith('/hive_shift_vii_art.bsp'))nativeRequests.push({status:r.status(),size:r.headers()['content-length']||null});});
const nativeMotion=[];const retainShots=new Set(['decision-reaction','ration-consequence','restored-consequence','failure']);
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>retainShots.has(n)?p.screenshot({path:out+'/'+n+'.png',timeout:60000}):Promise.resolve();
async function grab(){
 const state=await p.evaluate(()=>({locked:document.pointerLockElement===document.querySelector('canvas'),dialog:document.querySelector('.shift-action-dialog')?.open,title:document.querySelector('.shift-action-dialog .arrival-dialog-title')?.textContent}));
 if(state.dialog&&state.title==='Пауза'){console.log('recover actual pause/pointer capture');await p.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click({timeout:10000});await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:10000});}
 else if(state.dialog)throw Error('Unexpected non-pause dialogue during movement: '+state.title);
 else if(state.locked)return;
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
}
async function walk(x,z,tol=18,approachActor=null,maxSteps=100){await grab();const xx=x*36,yy=-z*36;for(let i=0;i<maxSteps;i++){if(i%4===0)await grab();const [px,py,pz,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;
 // Use the existing approach range, not a fictional position. Physical
 // collisions can stop us before a computed stand point, yet within real
 // interaction range; directed() still must acquire native shiftTarget.
 if(approachActor){const actor=(await snapshot()).find(a=>a.id===approachActor);if(actor&&Math.abs(pz/36-1-actor.y)<.55&&Math.hypot(px/36-actor.x,-py/36-actor.z)<=2.2)return;}const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,await pose(),{x,z});}throw Error('Blocked route '+JSON.stringify({x,z,actual:await pose()}));}
async function visit(id,x,y,z){await walk(x,z);const q=await pose();assert(Math.abs(q[2]-(y*36+36))<18,id+' wrong deck '+q[2]);visits.push({id,position:q});console.log('visit',id,q);await shot(id);}
async function face(x,z){
 for(let i=0;i<20;i++){
  const q=await pose(),desired=Math.atan2(-z*36-q[1],x*36-q[0])*180/Math.PI,delta=((desired-q[4]+540)%360)-180;
  if(Math.abs(delta)<12)return;
  const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.press(key,{delay:Math.abs(delta)<20?6:Math.min(100,Math.abs(delta))});await p.waitForTimeout(200);
 }
 throw Error('bounded real face failed '+JSON.stringify({x,z,pose:await pose()}));
}

async function act(id,action){
 await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:10000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:75});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(150);}
 const btn=p.locator('[data-shift-action="'+action+'"]');await btn.waitFor({timeout:6000});await shot(action+'-modal');await btn.click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});
 const save=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));assert(save.history.some(e=>e.action===action&&e.target===id));console.log('verified',id,action,save.history.length);await shot(action+'-after');return save;
}

const snapshot=()=>p.evaluate(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'));
// Optional actual gameplay viewpoints before dialogue. Record physical pose
// and live actor as well as native screenshots; never force animation or target.
const castCloseups=[],attemptedCloseups=new Set();
async function captureCastCloseup(id){
 if(process.env.HIVE_CAPTURE_CAST_BEFORE_DIALOGUE!=='1'||attemptedCloseups.has(id))return;
 attemptedCloseups.add(id);const actor=(await snapshot()).find(x=>x.id===id);if(!actor)return;
 const q=await pose(),distance=Math.hypot(q[0]/36-actor.x,-q[1]/36-actor.z);if(distance>2.3)return;
 const file='native-closeup-'+id;try{await p.screenshot({path:out+'/'+file+'.png',timeout:20000});castCloseups.push({id,file:file+'.png',actor,pose:q,distance});}catch(e){console.log('optional native closeup unavailable',id,String(e));}
}
async function approach(id,actionMode=false){
 const find=()=>p.evaluate(({id,actionMode})=>document.body.dataset[actionMode?'shiftTarget':'shiftQuickTarget']===id,{id,actionMode});
 for(let i=0;i<10;i++){
  await grab();if(await find()){if(actionMode)await captureCastCloseup(id);return;}
  const a=(await snapshot()).find(x=>x.id===id);assert(a);const q=await pose(),rad=q[4]*Math.PI/180;
  const dLive=Math.hypot(q[0]/36-a.x,-q[1]/36-a.z);if(dLive<=2.2&&Math.abs(q[2]/36-1-a.y)<.55){try{await face(a.x,a.z);if(await find()){if(actionMode)await captureCastCloseup(id);return;}}catch(e){console.log('bounded actual near aim failed',id,i,String(e));}}
  // Real movement around a live actor to place the actor ahead of the
  // current view, avoiding frame-quantized look turns when possible.
  const d=[1.35,1.7,1.15][i%3],x=a.x-Math.cos(rad)*d,z=a.z+Math.sin(rad)*d;
  try{await walk(x,z,12,null,24);}catch(e){console.log('physical reapproach blocked, refreshing live actor',{id,i,x,z,error:String(e)});}
  if(await find()){if(actionMode)await captureCastCloseup(id);return;}
  const now=(await snapshot()).find(x=>x.id===id);assert(now);
  if(i>=2){try{await face(now.x,now.z);}catch(e){console.log('native aim correction failed, trying physical reapproach',id,i);}}
  try{await p.waitForFunction(({id,actionMode})=>document.body.dataset[actionMode?'shiftTarget':'shiftQuickTarget']===id,{id,actionMode},{timeout:2000});if(actionMode)await captureCastCloseup(id);return;}catch{}
 }
 throw Error('Cannot approach actual moving '+id);
}
async function greet(id){
 await approach(id);const previous=Number(await p.locator('body').getAttribute('data-shift-quick-count')||0);const count=Number(await p.locator('body').getAttribute('data-shift-event-count'));
 for(let i=0;i<3;i++){await p.keyboard.press('f',{delay:70});try{await p.waitForFunction(n=>Number(document.body.dataset.shiftQuickCount)>n,previous,{timeout:1000});break;}catch{}}
 assert.equal(await p.locator('body').getAttribute('data-shift-quick-spoken'),id);assert.equal(await p.locator('.shift-action-dialog').evaluate(n=>n.open),false);assert(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')));assert.equal(Number(await p.locator('body').getAttribute('data-shift-event-count')),count);
 const r={id,line:await p.locator('.shift-quick-toast').textContent()};console.log('quick',r);await shot('quick-'+id);await p.waitForFunction(()=>document.querySelector('.shift-quick-toast').hidden,{},{timeout:process.env.HIVE_SLOW_SOFTWARE==='1'?20000:5000});return r;
}
async function directed(id,action,skip=false){
 // An NPC may begin another scheduled movement between acquisition and E.
 // Reacquire the live target rather than blindly pressing E at stale coordinates.
 let before,opened=false;const btn=p.locator('[data-shift-action="'+action+'"]');
 for(let i=0;i<6&&!opened;i++){
  await approach(id,true);before=await pose();await p.keyboard.press('e',{delay:70});
  try{await btn.waitFor({timeout:process.env.HIVE_SLOW_SOFTWARE==='1'?8000:2000});opened=true;}catch{
   if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('Wrong dialogue/action for '+id+' / '+action);
  }
 }
 assert(opened,'Could not open live dialogue '+id+' / '+action);await p.waitForFunction(mode=>document.body.dataset.shiftDialogueFocus===(mode?'false':'true'),reduceMode,{timeout:6000});assert.equal(await p.locator('body').getAttribute('data-shift-dialogue-scene'),'shift-dialogue-'+id);const during=await pose();assert(Math.hypot(before[0]-during[0],before[1]-during[1],before[2]-during[2])<12);
 await shot('dialogue-'+id);
 if(skip&&!reduceMode){await p.locator('[data-dialogue-skip]').click();await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='false',{},{timeout:6000});assert(await p.locator('.shift-action-dialog').evaluate(n=>n.open));}
 await p.locator('[data-shift-action="'+action+'"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='false',{},{timeout:6000});
}

// Real native keyboard crossing with physical pose feedback. The previous
// unbounded yaw pulses silently accepted a 10.5deg error and walked off the
// narrow opening centerline. Never teleport or change NPC/story state.
async function crossOpening(x,z,toX){
 await walk(x,z,10);const dir=toX>x?1:-1;let stagnant=0;
 for(let i=0;i<60;i++){
  if(i%5===0)await grab();const before=await pose();
  if(dir*(before[0]/36-toX)>=-.35){await p.waitForTimeout(120);nativeMotion.push({kind:'actual-opening',x,z,toX,pose:await pose()});return;}
  // Actual movement projected onto the current native orientation. Target
  // beyond the reach threshold to avoid the deadband that stopped R3.
  const dx=dir*Math.min(65,Math.abs((toX+dir*.55)*36-before[0])),dy=-z*36-before[1],a=before[4]*Math.PI/180;
  const advance=Math.abs(dy)>18?0:dx,fore=advance*Math.cos(a)+dy*Math.sin(a),right=advance*Math.sin(a)-dy*Math.cos(a),keys=[];
  if(Math.abs(fore)>4)keys.push(fore>0?'w':'s');if(Math.abs(right)>4)keys.push(right>0?'d':'a');
  for(const key of keys)await p.keyboard.down(key);
  try{await p.waitForTimeout(Math.min(250,Math.max(75,Math.hypot(advance,dy)*3)));}finally{for(const key of keys)await p.keyboard.up(key);}
  await p.waitForTimeout(100);const after=await pose();stagnant=Math.hypot(after[0]-before[0],after[1]-before[1])<2?stagnant+1:0;
  if(i%5===0)console.log('actual projected opening',i,after,stagnant);
  if(stagnant>7)break;
 }
 throw Error('blocked actual opening '+JSON.stringify({x,z,toX,pose:await pose()}));
}

const outcome=process.env.HIVE_SHIFT_OUTCOME||'witness',cinema=process.env.HIVE_SHIFT_CINEMA==='1',scenes=[];let reduceMode=false;
const castWitness=[];const expectedCast=process.env.HIVE_CAST_MANIFEST?JSON.parse(await readFile(process.env.HIVE_CAST_MANIFEST,'utf8')).filter(x=>x.style!=='default').map(x=>({file:x.file,marker:x.style+':'+x.stride+';'})):null;
async function verifyActualCast(stage){if(!expectedCast)return;await p.waitForFunction(rows=>rows.every(x=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+x.file)&&(document.body.dataset.shiftWeightedCast||'').includes(x.marker)),expectedCast,{timeout:30000});castWitness.push({stage,weighted:await p.locator('body').getAttribute('data-shift-weighted-cast'),loaded:expectedCast.map(x=>x.file)});}

async function openTarget(id,action){
 await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:12000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:70});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(120);}
 await p.locator('[data-shift-action="'+action+'"]').click({timeout:6000});
}
async function objectAction(id,action,steps,moving=true){
 if(moving){
  const btn=p.locator('[data-shift-action="'+action+'"]');let opened=false;
  for(let attempt=0;attempt<5&&!opened;attempt++){
   await approach(id,true);
   const live=await p.locator('body').getAttribute('data-shift-target');if(live!==id)continue;
   // Match the previously verified core runner's repeated genuine input
   // pattern. Slow SwiftShader may postpone native interaction trace.
   for(let pulse=0;pulse<4&&!opened;pulse++){
     if(await p.locator('body').getAttribute('data-shift-target')!==id)break;
     await p.keyboard.press('e',{delay:120});
     try{await btn.waitFor({timeout:3000});opened=true;}catch{
      if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('Wrong actual object target '+id);
      console.log('actual object E retry',{id,attempt,pulse,pose:await pose()});
     }
   }
   if(!opened){
    // If a valid target remains but trace is delayed/occluded, physically
    // change the stand point rather than retry forever at one location.
    const actor=(await snapshot()).find(a=>a.id===id);
    if(actor){const q=await pose(),rad=q[4]*Math.PI/180,offset=attempt%2?.38:-.38,d=1.30;
      const x=actor.x-Math.cos(rad)*d+Math.sin(rad)*offset,z=actor.z+Math.sin(rad)*d+Math.cos(rad)*offset;
      try{await walk(x,z,10,null,20);}catch(e){console.log('actual object reapproach blocked',id,attempt,String(e));}
    }
   }
  }
  assert(opened,'Could not open live object '+id);await btn.click();
 }else{await grab();await openTarget(id,action);}
 for(const [verb,field] of steps)await p.locator('[data-object-verb="'+verb+'"][data-object-field="'+field+'"]').click();
 await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});
}
async function simple(id,action){await openTarget(id,action);await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});}
const saveNow=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.slot.v1.2'))?.save??null);
const checkpoint=async stage=>{const save=await saveNow();await writeFile(out+'/actual-progress.json',JSON.stringify({status:'partial-actual-native',outcome,stage,viewport,bspSha,pose:await pose(),save,history:save?.history||[],nativeMotion,scenes,errors,external,sockets},null,2));console.log('ACTUAL CHECKPOINT',stage,save?.history?.length);};
async function checkScene(kind,skip=false){
 if(!cinema)return;
 if(reduceMode){await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&document.body.dataset.shiftSceneState==='reduced',kind,{timeout:10000});assert.equal(await p.locator('.shift-consequence-overlay').evaluate(n=>n.open),false);const save=await saveNow();await p.waitForTimeout(500);assert.deepEqual(await saveNow(),save);scenes.push({kind,mode:'reduced',events:save.history.length});return;}
 // This map-only integration runner checks genuine scene completion, not the skip-button feature.
 // V26 normal baseline separately proved skip and motion lock. Software readback may consume the
 // entire short cinematic; no input is injected after the overlay has naturally disappeared.
 await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&['playing','complete'].includes(document.body.dataset.shiftSceneState),kind,{timeout:15000});
 const before=await pose(),save=await saveNow(); const initial=await p.locator('body').getAttribute('data-shift-scene-state');
 if(initial==='playing')await shot('scene-'+kind+'-observed');
 await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&document.body.dataset.shiftSceneState==='complete',kind,{timeout:20000});
 const after=await pose();assert(Math.hypot(...before.slice(0,3).map((v,i)=>v-after[i]))<2,'scene moved native hull');
 assert.deepEqual(await saveNow(),save,'scene modified story ledger');scenes.push({kind,mode:'complete',initial,before,after,events:save.history.length,scope:'map integration natural completion; independent baseline skip/input-lock not retested'});
}
const fixtureBase='./art-pipeline/replay/tithe-ux-r2-shift-'+outcome+'-import';const importPath=process.env.HIVE_IMPORT_FILE||fileURLToPath(new URL(fixtureBase+'.json',import.meta.url)),importRaw=await readFile(importPath),imported=JSON.parse(importRaw),provenance=JSON.parse(await readFile(process.env.HIVE_IMPORT_PROVENANCE||new URL(fixtureBase+'.provenance.json',import.meta.url)));
assert.equal(imported.format,'atelier-shift-vii');assert.equal(imported.version,1);assert.equal(createHash('sha256').update(importRaw).digest('hex'),provenance.importFileSha256);const seed=imported.save,seedState=shiftState(seed);assert(!seedState.finished);assert.deepEqual(seed.history.map(e=>e.action),provenance.priorActions);assert(outcome==='witness'?seedState.decision===null:[null,'legal'].includes(seedState.decision));const legalEarly=outcome==='legal'&&!seedState.decision;
const url=new URL('/xash/?shift-story=1&npc=1&npcProbe=1&quality=0.6&debug=1&art-pass=1&cast=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1&cinematic=1&presentation=1&slots=1&slot=2',base).href;
async function startNative(){await p.locator('#demo').click();await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:120000});await verifyActualCast('initial');}
try{
 await p.goto(url);await p.getByRole('button',{name:'Сохранения · слот 2',exact:true}).click();const slotDialog=p.getByRole('dialog',{name:'Слоты сохранений'});await slotDialog.getByRole('button',{name:'Слот 2 · Пусто',exact:true}).waitFor();await slotDialog.locator('input[type=file]').setInputFiles(importPath);await slotDialog.getByRole('button',{name:'Подтвердить действие',exact:true}).waitFor();
 await Promise.all([p.waitForEvent('framenavigated',{predicate:f=>f===p.mainFrame(),timeout:30000}),slotDialog.getByRole('button',{name:'Подтвердить действие',exact:true}).click()]);await p.waitForLoadState('domcontentloaded');await p.locator('#demo').waitFor();assert.deepEqual(await saveNow(),seed);assert.match(await p.locator('.shift-title-save').textContent(),/Сохранено/);await p.screenshot({path:out+'/normal-import-slot.png',timeout:45000});
 await startNative();await grab();await walk(0,4);let quick=null;
 assert.deepEqual(await saveNow(),seed);await checkpoint('actual-prior-import-resumed');
 if(outcome==='witness'){await directed('clerk','witness');await checkpoint('clerk-witness');await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true',{},{timeout:15000});const first=await saveNow(),s=shiftState(first);assert.equal(s.decision,'witness');assert(s.memory.clerk.events.some(e=>e.action==='witness'));await checkScene('witness');quick=await greet('clerk');assert.match(quick.line,/запомнил/i);await shot('decision-reaction');}
 else if(legalEarly){
  await walk(0,9.4);await crossOpening(0,9.4,11.5);await directed('engineer','service-access');await checkpoint('engineer-access');
  await walk(11.5,-3.9);await walk(14,-3);await face(14,-3.9);await openTarget('service-panel','record-signal');await p.locator('[data-panel-channel="B"]').click();await p.locator('[data-panel-multiplier="2"]').click();await p.locator('[data-panel-confirm]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});await checkpoint('service-signal');
  await grab();await face(14,-3.9);await objectAction('service-panel','print-counter-copy',[['inspect','number'],['take','copy']],false);await checkpoint('service-printed');await crossOpening(9,-3.5,0);await walk(-3.2,-2);await walk(-3.2,2);await walk(0,4);
  await directed('clerk','legal');await checkpoint('clerk-legal');await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true',{},{timeout:15000});const first=await saveNow(),s=shiftState(first);assert.equal(s.decision,'legal');assert(s.memory.clerk.events.some(e=>e.action==='legal'));await checkScene('legal');quick=await greet('clerk');assert.match(quick.line,/запомнил/i);await shot('decision-reaction');
 }
 else {await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true',{},{timeout:15000});assert.equal(shiftState(await saveNow()).decision,'legal');}
 await walk(-3.2,2);await walk(-3.2,-2);await walk(0,-6);await walk(0,-10);await walk(-4,-13.3);if(await p.locator('body').getAttribute('data-shift-target')!=='ration')await face(-4,-15);await simple('ration','ration');await checkpoint('ration');await checkScene('ration');await p.waitForFunction(mode=>document.body.dataset.shiftRationMode===mode,outcome+'_paid',{},{timeout:10000});await p.waitForFunction(mode=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/shift_ration_'+mode+'.mdl'),outcome+'_paid',{},{timeout:15000});await shot('ration-consequence');
 await walk(0,-23.2);if(await p.locator('body').getAttribute('data-shift-target')!=='exit')await face(0,-25);await simple('exit','exit');await checkpoint('exit');await p.waitForFunction(outcome=>document.body.dataset.shiftIvoState===(outcome==='witness'?'admitted':'waiting'),outcome,{timeout:90000});const finished=await saveNow(),state=shiftState(finished);assert(state.finished);assert.equal(state.decision,outcome);assert.deepEqual(finished.history.slice(0,seed.history.length),seed.history);assert.deepEqual(finished.history.slice(seed.history.length).map(e=>e.action),outcome==='witness'?['witness','ration','exit']:legalEarly?['service-access','record-signal','print-counter-copy','legal','ration','exit']:['ration','exit']);const prior=state.memory;
 await writeFile(out+'/gameplay-before-restore.json',JSON.stringify({status:'segment-gameplay-finished-reload-pending',scope:'normal import of unmodified genuine prior save, native new actions',outcome,viewport,provenance,seed,save:finished,memory:prior,quick,projection:state.projection,scenes,errors,external,sockets},null,2));
 await p.reload();await startNative();await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftGateNative==='true',{},{timeout:120000});await p.waitForFunction(outcome=>document.body.dataset.shiftRationMode===outcome+'_paid'&&document.body.dataset.shiftSceneState!=='playing',outcome,{timeout:120000});const restored=await p.evaluate(()=>({save:JSON.parse(localStorage.getItem('hive.shift-vii.slot.v1.2')).save,rationMode:document.body.dataset.shiftRationMode,sceneState:document.body.dataset.shiftSceneState??null,gate:document.body.dataset.shiftGateNative}));assert.deepEqual(restored.save,finished);assert.deepEqual(shiftState(restored.save).memory,prior);assert.equal(restored.rationMode,outcome+'_paid');assert.equal(restored.gate,'true');assert(nativeRequests.length>=2&&nativeRequests.every(r=>r.status===200));assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);await writeFile(out+'/report.json',JSON.stringify({status:'pass-segment',scope:'normal import of genuine prior observed checkpoint without history edits; actual remaining native actions and save reload; not single uninterrupted fresh run',outcome,viewport,provenance,seed,save:finished,newActions:finished.history.slice(seed.history.length),bspSha,nativeRequests,nativeMotion,memory:prior,quick,projection:state.projection,scenes,restored:{rationMode:restored.rationMode,sceneState:restored.sceneState,gate:restored.gate},errors,external,sockets},null,2));await shot('restored-consequence').catch(()=>{});
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),scope:'targeted actual segment',provenance,viewport,errors,external,pose:await pose().catch(()=>null),snapshot:await snapshot().catch(()=>[]),save:await saveNow().catch(()=>null),pointerLocked:await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')).catch(()=>null),target:await p.locator('body').getAttribute('data-shift-quick-target',{timeout:3000}).catch(()=>null),log:((await p.locator('#log').textContent({timeout:3000}).catch(()=>''))||'').slice(-50000)},null,2));throw e;}finally{await b.close();}
