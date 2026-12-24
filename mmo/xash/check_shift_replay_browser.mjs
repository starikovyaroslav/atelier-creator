// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {shiftState} from './view/shift-vii-domain.mjs';import {chromium} from '@playwright/test';import {mkdir,writeFile,readFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-npc-ending-browser';await mkdir(out,{recursive:true});
// QA-only viewport controls. Game assets, mechanics, original BSP and
// art-quality screenshot fixtures are unchanged; engine quality stays .6.
const viewport={width:Number(process.env.HIVE_TEST_WIDTH||720),height:Number(process.env.HIVE_TEST_HEIGHT||480)};
assert(Number.isInteger(viewport.width)&&Number.isInteger(viewport.height)&&viewport.width>=540&&viewport.height>=400);
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
async function grab(){
 const state=await p.evaluate(()=>({locked:document.pointerLockElement===document.querySelector('canvas'),dialog:document.querySelector('.shift-action-dialog')?.open,title:document.querySelector('.shift-action-dialog .arrival-dialog-title')?.textContent}));
 if(state.dialog&&state.title==='Пауза'){console.log('recover actual pause/pointer capture');await p.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click({timeout:10000});await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:10000});}
 else if(state.dialog)throw Error('Unexpected non-pause dialogue during movement: '+state.title);
 else if(state.locked)return;
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
}
async function walk(x,z,tol=18,approachActor=null){await grab();const xx=x*36,yy=-z*36;for(let i=0;i<100;i++){if(i%4===0)await grab();const [px,py,pz,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;
 // Use the existing approach range, not a fictional position. Physical
 // collisions can stop us before a computed stand point, yet within real
 // interaction range; directed() still must acquire native shiftTarget.
 if(approachActor){const actor=(await snapshot()).find(a=>a.id===approachActor);if(actor&&Math.abs(pz/36-1-actor.y)<.55&&Math.hypot(px/36-actor.x,-py/36-actor.z)<=2.2)return;}const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,await pose(),{x,z});}throw Error('Blocked route '+JSON.stringify({x,z,actual:await pose()}));}
async function visit(id,x,y,z){await walk(x,z);const q=await pose();assert(Math.abs(q[2]-(y*36+36))<18,id+' wrong deck '+q[2]);visits.push({id,position:q});console.log('visit',id,q);await shot(id);}
async function face(x,z){for(let i=0;i<36;i++){const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<7)return;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(130,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}throw Error('could not face target');}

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
 for(let i=0;i<10;i++){
   await grab();const a=(await snapshot()).find(x=>x.id===id);assert(a);const q=await pose(),px=q[0]/36,pz=-q[1]/36,dx=px-a.x,dz=pz-a.z,d=Math.hypot(dx,dz);
   if(d>2.2){const n=Math.max(.01,d);await walk(a.x+dx/n*1.35,a.z+dz/n*1.35,12,id);}
   const now=(await snapshot()).find(x=>x.id===id);await face(now.x,now.z);
   try{await p.waitForFunction(({id,actionMode})=>document.body.dataset[actionMode?'shiftTarget':'shiftQuickTarget']===id,{id,actionMode},{timeout:1600});if(actionMode)await captureCastCloseup(id);return;}catch{}
 }
 throw Error('Cannot approach moving '+id);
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
 await walk(x,z,9);await p.waitForTimeout(300);
 const dir=toX>x?1:-1,desired=dir>0?0:180;
 const reached=q=>dir*(q[0]/36-toX)>=-.4;
 for(let attempt=0;attempt<3;attempt++){
  await grab();let q=await pose();if(reached(q))return;
  // Recenter physically along the wall before each fresh attempt. No
  // relocation: ordinary WASD on the current hull with measured pose.
  if(Math.abs(-q[1]/36-z)>.20)await walk(q[0]/36,z,9);
  for(let i=0;i<38;i++){
   if(i%6===0)await grab();q=await pose();const d=((desired-q[4]+540)%360)-180;
   if(Math.abs(d)<4.5)break;const k=d>0?'ArrowLeft':'ArrowRight';
   await p.keyboard.down(k);await p.waitForTimeout(Math.min(110,Math.max(30,Math.abs(d)*2.1)));await p.keyboard.up(k);await p.waitForTimeout(125);
  }
  q=await pose();const angle=Math.abs(((desired-q[4]+540)%360)-180);
  console.log('native crossing alignment',{attempt,x,z,toX,pose:q,angle});
  // A bounded 10deg residual is workable only with lateral feedback;
  // grossly wrong yaw must not be sent forward into a wall.
  if(angle>12)continue;
  let stagnant=0;
  for(let i=0;i<55;i++){
   await grab();const before=await pose();if(reached(before)){await p.waitForTimeout(150);return;}
   const dx=dir*Math.min(Math.abs(toX*36-before[0]),43.2),dy=(-z*36-before[1]),a=before[4]*Math.PI/180;
   const fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a);
   const keys=[fore>=0?'w':'s'];if(Math.abs(right)>12)keys.push(right>0?'d':'a');
   for(const k of keys)await p.keyboard.down(k);await p.waitForTimeout(170);for(const k of keys)await p.keyboard.up(k);await p.waitForTimeout(120);
   const after=await pose();if(reached(after)){await p.waitForTimeout(150);return;}
   if(Math.hypot(after[0]-before[0],after[1]-before[1])<2)stagnant++;else stagnant=0;
   if(i%10===9)console.log('native crossing progress',{attempt,i,pose:after,stagnant});
   if(stagnant>=5||Math.abs(-after[1]/36-z)>.45)break;
  }
 }
 throw Error('Blocked actual opening '+JSON.stringify({x,z,toX,actual:await pose(),actors:await snapshot()}));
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
  // The actual actor schedule may advance while a close-up and native
  // proximity check finish. Reacquire the live target at its physical
  // position, like directed(), rather than waiting on a stale location.
  const btn=p.locator('[data-shift-action="'+action+'"]');let opened=false;
  for(let attempt=0;attempt<6&&!opened;attempt++){
   await approach(id,true);
   const live=await p.locator('body').getAttribute('data-shift-target');
   if(live!==id){console.log('reacquire moving object target',{id,attempt,live,pose:await pose()});continue;}
   await p.keyboard.press('e',{delay:70});
   try{await btn.waitFor({timeout:process.env.HIVE_SLOW_SOFTWARE==='1'?8000:2000});opened=true;}catch{
    if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('Wrong object dialogue/action for '+id+' / '+action);
    console.log('moving object target no longer in reach',{id,attempt,pose:await pose()});
   }
  }
  assert(opened,'Could not open live object dialogue '+id+' / '+action);await btn.click();
 }else{await grab();await openTarget(id,action);}
 for(const [verb,field] of steps)await p.locator('[data-object-verb="'+verb+'"][data-object-field="'+field+'"]').click();
 await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});
}
async function simple(id,action){await openTarget(id,action);await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});}
const saveNow=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));
async function verifyNormalLaunch(cta){await p.waitForFunction(()=>document.body.dataset.launchUiReady==='true',{},{timeout:20000});const observed=await p.evaluate(()=>({title:document.title,header:document.querySelector('header .mode').textContent,cta:document.querySelector('#demo').textContent,focus:document.activeElement?.id,logHidden:document.querySelector('.bottom details').hidden,legend:document.querySelector('.shift-launch-keys')?.textContent}));assert.equal(observed.title,'УЛЕЙ · Смена VII');assert.equal(observed.header,'СЕКТОР VII · РАСПРЕДЕЛЕНИЕ');assert.equal(observed.cta,cta);assert.equal(observed.focus,'demo');assert.equal(observed.logHidden,true);assert.match(observed.legend,/V · камера/);return observed;}
async function checkScene(kind,skip=false){
 if(!cinema)return;
 if(reduceMode){await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&document.body.dataset.shiftSceneState==='reduced',kind,{timeout:10000});assert.equal(await p.locator('.shift-consequence-overlay').evaluate(n=>n.open),false);const save=await saveNow();await p.waitForTimeout(500);assert.deepEqual(await saveNow(),save);scenes.push({kind,mode:'reduced',events:save.history.length});return;}
 await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&document.body.dataset.shiftSceneState==='playing',kind,{timeout:10000});
 const before=await pose(),save=await saveNow();await shot('scene-'+kind+'-start');
 await p.keyboard.down('w');await p.waitForTimeout(180);await p.keyboard.up('w');
 if(skip){await p.locator('[data-shift-scene-skip]').click();}
 else{await p.waitForFunction(()=>Number(document.body.dataset.shiftSceneBeat)>=1,{},{timeout:7000});await shot('scene-'+kind+'-second');}
 await p.waitForFunction(mode=>document.body.dataset.shiftSceneState===mode,skip?'skipped':'complete',{timeout:12000});
 const after=await pose();assert(Math.hypot(...before.slice(0,3).map((v,i)=>v-after[i]))<2,'scene moved native hull');
 assert.deepEqual(await saveNow(),save,'scene modified story ledger');scenes.push({kind,mode:skip?'skipped':'complete',before,after,events:save.history.length});
}
const oldReceipt=JSON.parse(await readFile(new URL('./art-pipeline/quest-expansion/shift-quest-expansion-witness-route.proof.json',import.meta.url),'utf8'));
const original=oldReceipt.save,originalRaw=JSON.stringify(original);assert(shiftState(original).finished&&shiftState(original).decision==='witness');
const key='hive.shift-vii.lab.v1',prefix='hive.shift-vii.backup.';
const rawSave=()=>p.evaluate(key=>localStorage.getItem(key),key);
const archives=()=>p.evaluate(prefix=>Object.keys(localStorage).filter(k=>k.startsWith(prefix)).map(k=>({key:k,raw:localStorage.getItem(k)})),prefix);
const replay={source:'Exact accepted V24 native witness receipt, loaded as an existing-save test fixture; subsequent actions are real UI/native keyboard.',archiveBefore:null,replayStart:null,skillLesson:null,restored:null};
async function startNormal(){await p.locator('#demo').click();await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:120000});}
async function menu(){await grab();await p.keyboard.press('Escape');const pause=p.locator('.shift-action-dialog');await pause.waitFor();assert.equal(await pause.locator('.arrival-dialog-title').textContent(),'Пауза');const link=pause.getByRole('button',{name:'Вернуться к стартовому экрану',exact:true});await Promise.all([p.waitForNavigation({waitUntil:'domcontentloaded',timeout:45000}),link.click()]);await p.waitForFunction(()=>document.body.dataset.launchUiReady==='true',{},{timeout:20000});}
async function staticTarget(id,x,z,lookX,lookZ){for(let i=0;i<3;i++){await walk(x,z,i?9:18);await face(lookX,lookZ);try{await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:3500});return;}catch{console.log('real target reapproach',id,i,await pose());}}throw Error('Missing native target '+id);}
try{
 // This is an actual historical V24 save from successful native gameplay;
 // fixture initialization is exactly once in an isolated test context only.
 await p.addInitScript(({key,originalRaw})=>{if(!sessionStorage.getItem('qa-replay-fixture-installed')){localStorage.setItem(key,originalRaw);sessionStorage.setItem('qa-replay-fixture-installed','yes');}},{key,originalRaw});
 await p.goto(new URL('/xash/?shift-story=1&npc=1&quality=0.6&art-pass=1&cast=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1&cinematic=1',base).href);
 replay.existingLaunch=await verifyNormalLaunch('Продолжить смену VII');assert.match(await p.locator('.shift-replay-summary').textContent(),/Смена завершена.*дело Иво подтверждено/);assert(await p.locator('.shift-replay-summary').isVisible());await shot('completed-existing-launch');assert.equal(await rawSave(),originalRaw);assert.deepEqual(await archives(),[]);
 const newGame=p.getByRole('button',{name:'Новая смена',exact:true}),dialog=p.locator('.shift-replay-dialog');
 await newGame.click();assert(await dialog.isVisible());assert.match(await dialog.textContent(),/сохранено в архиве/);await shot('new-confirm');await dialog.getByRole('button',{name:'Отмена',exact:true}).click();
 assert.equal(await rawSave(),originalRaw);assert.deepEqual(await archives(),[]);
 await newGame.click();await dialog.getByRole('button',{name:'Сохранить прежнюю и начать новую',exact:true}).click();
 assert.equal(await rawSave(),originalRaw);const bank=await archives();assert.equal(bank.length,1);assert.equal(bank[0].raw,originalRaw);replay.archiveBefore=bank;
 assert.equal(await p.locator('#demo').textContent(),'Начать новую смену');assert.match(await p.locator('.shift-replay-summary').textContent(),/сохранена в архиве/);
 const origin=p.locator('#shift-origin');assert.equal(await origin.inputValue(),'mechanic');await shot('default-specialization');
 await origin.selectOption('courier');assert.match(await p.locator('#shift-origin-detail').textContent(),/Умеете говорить/);await shot('courier-replay-start');
 await startNormal();await verifyActualCast('fresh-replay');assert.equal(await rawSave(),originalRaw,'fresh launch overwrote active bytes before actual action');
 await grab();await walk(0,4);await directed('clerk','accept');let save=await saveNow();assert.equal(save.origin,'courier');assert.deepEqual(save.history.map(e=>e.action),['accept']);assert.equal(shiftState(save).persona.levels.communication,2);assert.equal(bank[0].raw,(await archives())[0].raw);
 replay.replayStart={save,archiveUnchanged:true};
 await walk(0,9);await directed('worker','listen');await objectAction('worker','skill-trust-copy',[['inspect','number'],['take','copy']]);save=await saveNow();assert.deepEqual(save.history.map(e=>e.action),['accept','listen','skill-trust-copy']);assert(shiftState(save).facts.includes('workerCopy'));
 await walk(-3.8,9);await crossOpening(-3.8,9,-8.8);await objectAction('queue-witness','confirm-witness',[['inspect','number'],['inspect','witness'],['take','copy']]);
 await grab();await staticTarget('public-regulation',-10.3,11.2,-10.3,13);await simple('public-regulation','read-rule');
 save=await saveNow();const before=shiftState(save);assert.equal(before.progress.xp,25);assert.equal(before.persona.levels.technique,1);assert.equal(before.persona.levels.communication,2);
 await grab();await p.keyboard.press('i');const journal=p.locator('.shift-action-dialog.shift-journal-open');await journal.waitFor();assert.match(await journal.locator('.shift-persona-section h3').textContent(),/Курьер.*1/);const train=journal.locator('[data-shift-train="technique"]');assert(await train.isEnabled());await train.scrollIntoViewIfNeeded();await shot('earned-skill-point');await train.click();await p.waitForFunction(()=>document.querySelector('.shift-persona-section h3')?.textContent.includes('0'),{},{timeout:7000});
 const afterSave=await saveNow(),after=shiftState(afterSave);assert.equal(after.persona.levels.technique,2);assert.deepEqual(after.progress,before.progress);assert.equal(afterSave.history.at(-1).type,'train');assert.equal(afterSave.history.at(-1).skill,'technique');const confirmSkill=journal.locator('.shift-training-confirmed');assert.match(await confirmSkill.textContent(),/Техника 2\/3.*Осталось очков: 0/);assert(await confirmSkill.isVisible());assert(await confirmSkill.evaluate(n=>{const r=n.getBoundingClientRect(),d=n.closest('dialog').getBoundingClientRect();return r.top>=d.top&&r.bottom<=d.bottom;}));assert(await journal.locator('.shift-skill-row:focus').count()===1);await shot('earned-skill-trained');await journal.locator('.arrival-close').click();
 replay.skillLesson={origin:afterSave.origin,prior:save,trained:afterSave,xp:after.progress.xp,credits:after.progress.credits};
 const replayRaw=await rawSave();await menu();replay.incompleteLaunch=await verifyNormalLaunch('Продолжить смену VII');assert.match(await p.locator('.shift-replay-summary').textContent(),/Смена сохранена.*Курьер/);assert.equal(await rawSave(),replayRaw);
 const archive=p.getByRole('button',{name:'Архив сохранений',exact:true});await archive.click();const row=dialog.locator('.shift-slot-list .arrival-option').filter({hasText:'Завершена'});assert.equal(await row.count(),1);await shot('archive-list');await row.click();await shot('restore-confirm');await dialog.getByRole('button',{name:'Отмена',exact:true}).click();assert.equal(await rawSave(),replayRaw);assert.equal((await archives()).length,1);
 await archive.click();await dialog.locator('.shift-slot-list .arrival-option').filter({hasText:'Завершена'}).click();await dialog.getByRole('button',{name:'Восстановить смену',exact:true}).click();assert.equal(await rawSave(),originalRaw);
 const bankAfter=await archives();assert.equal(bankAfter.length,2);assert(bankAfter.some(x=>x.raw===originalRaw)&&bankAfter.some(x=>x.raw===replayRaw));replay.archiveAfter=bankAfter;
 replay.restoredLaunch=await verifyNormalLaunch('Продолжить смену VII');await shot('restored-launch');
 await writeFile(out+'/replay-before-native-restore.json',JSON.stringify({status:'ui-restore-completed-native-pending',replay},null,2));
 await startNormal();await verifyActualCast('restored-existing');await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true'&&document.body.dataset.shiftRationMode==='witness_paid',{},{timeout:120000});assert.equal(await rawSave(),originalRaw);
 assert.equal(await p.locator('body').getAttribute('data-shift-intro'),'resumed');
 await grab();const priorPose=await pose();await p.keyboard.down('w');await p.waitForTimeout(420);await p.keyboard.up('w');await p.waitForTimeout(250);const moved=await pose();assert(Math.hypot(moved[0]-priorPose[0],moved[1]-priorPose[1])>9);
 await p.keyboard.press('v');await p.waitForFunction(()=>document.body.dataset.cameraMode==='third'&&document.body.dataset.nativeCamera,{},{timeout:15000});await shot('restored-third-camera');await p.keyboard.press('v');await p.waitForFunction(()=>document.body.dataset.cameraMode==='first',{},{timeout:10000});
 replay.restored={save:await saveNow(),mode:await p.locator('body').getAttribute('data-shift-ration-mode'),gate:await p.locator('body').getAttribute('data-shift-gate-native'),camera:await p.locator('body').getAttribute('data-native-camera'),priorPose,moved};
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);await writeFile(out+'/report.json',JSON.stringify({status:'pass',scope:'Existing real V24 save fixture, actual V25 ordinary UI restart/cancel/archive, new physical replay and earned skill action, actual restore and native camera. Not a complete route test.',replay,castWitness,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),replay,errors,external,active:await rawSave().catch(()=>null),archives:await archives().catch(()=>[]),pose:await pose().catch(()=>null),target:await p.locator('body').getAttribute('data-shift-target',{timeout:3000}).catch(()=>null),log:((await p.locator('#log').textContent({timeout:3000}).catch(()=>''))||'').slice(-40000)},null,2));throw e;}finally{await b.close();}
