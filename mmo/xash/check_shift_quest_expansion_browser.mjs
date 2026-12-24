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
const outcome='witness',cinema=process.env.HIVE_SHIFT_CINEMA==='1',scenes=[];let reduceMode=false;const optionalProofs=[],journalChecks=[],archivePoses={};let midResume=null,npcJourney=null;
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
// Physical movement through the exact native stair hull, with bounded world
// coordinate feedback. Never change server pose or inject a saved decision.
async function corridorStep(dx,dy,limit=250){const q=await pose(),a=q[4]*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>4)keys.push(fore>0?'w':'s');if(Math.abs(right)>4)keys.push(right>0?'d':'a');for(const k of keys)await p.keyboard.down(k);try{await p.waitForTimeout(Math.min(limit,Math.max(75,Math.hypot(dx,dy)*3)));}finally{for(const k of keys)await p.keyboard.up(k);}await p.waitForTimeout(100);}
async function stair(up){
 // Approach the literal center of the stair, decelerate and re-sample before
 // entering its hull. Descending off a side edge is not accepted as a stair pass.
 const edge=up?9.4:1.0;
 await walk(-15,edge,10);await p.waitForTimeout(500);
 for(let attempt=0;attempt<24;attempt++){
  await grab();const q=await pose(),dx=-15*36-q[0],dy=-edge*36-q[1];
  if(Math.abs(dx)<15&&Math.abs(dy)<20)break;
  await corridorStep(dx,dy,110);await p.waitForTimeout(250);
  if(attempt===23)throw Error('Could not physically center stair '+JSON.stringify(await pose()));
 }
 await face(-15,up?-2:10);await p.waitForTimeout(300);
 let stagnant=0,steps=[];
 for(let i=0;i<65;i++){
  if(i%5===0)await grab();const q=await pose(),dx=-15*36-q[0];
  steps.push(q);
  if(up?q[2]>135&&q[1]>-60:q[2]<55&&q[1]<-290){
   assert(steps.some(p=>p[2]>65&&p[2]<125),'No intermediate actual stair height');
   assert(steps.some(p=>Math.abs(p[0]+540)<35&&p[1]>-288&&p[1]<-72),'No centered actual stair sample');
   archivePoses[up?'upper':'lower']=q;archivePoses[up?'ascent':'descent']=steps;await shot(up?'archive-stair-upper':'archive-stair-lower');return;
  }
  const dy=up?Math.min(45,Math.max(22,-45-q[1])):-Math.min(45,Math.max(22,q[1]+330));
  await corridorStep(dx,Math.abs(dx)>27?0:dy,135);
  const after=await pose();stagnant=Math.hypot(...after.slice(0,3).map((v,j)=>v-q[j]))<2?stagnant+1:0;
  if(i%5===0)console.log('physical stair',up,i,after,stagnant);
  if(stagnant>6)break;
 }throw Error('Blocked actual archive staircase '+JSON.stringify(await pose()));
}
async function staticTarget(id,x,z,lookX,lookZ){for(let attempt=0;attempt<3;attempt++){await walk(x,z,attempt?9:18);await face(lookX,lookZ);try{await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:3500});return;}catch{console.log('reacquire static target',id,attempt,await pose());await p.waitForTimeout(700);}}throw Error('No actual native target '+id);}
async function sideAction(id,action,moving=false){const before=await saveNow(),old=shiftState(before);if(moving){const btn=p.locator('[data-shift-action="'+action+'"]');let opened=false;for(let attempt=0;attempt<6&&!opened;attempt++){await approach(id,true);if(await p.locator('body').getAttribute('data-shift-target')!==id)continue;await p.keyboard.press('e',{delay:70});try{await btn.waitFor({timeout:8000});opened=true;}catch{if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('Wrong side dialogue');}}assert(opened);await btn.click();}else await openTarget(id,action);const remember=p.locator('[data-side-remember="'+action+'"]');await remember.waitFor();const text=await p.locator('.arrival-dialog-text').textContent();assert(text&&text.length>20);await shot('side-'+action);await remember.click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:8000});const after=await saveNow(),next=shiftState(after);assert.equal(after.history.length,before.history.length+1);assert.equal(after.history.at(-1).action,action);assert.deepEqual(next.facts,old.facts);assert.deepEqual(next.progress,old.progress);assert.equal(next.decision,old.decision);optionalProofs.push({action,text,beforeEvents:old.eventCount,afterEvents:next.eventCount,xp:next.progress.xp,credits:next.progress.credits,facts:next.facts,unchangedFacts:true,unchangedProgress:true,unchangedDecision:true});console.log('optional native story accepted without reward',action);}
async function journalProof(id,expectArchive=false){await grab();const before=await saveNow();await p.keyboard.press('i');const dialog=p.locator('.shift-action-dialog.shift-journal-open');await dialog.waitFor();assert.match(await dialog.locator('.arrival-dialog-title').textContent(),/Личное дело/);const map=dialog.locator('.shift-map-panel');assert(await map.isVisible());const labels=await map.locator('svg text').allTextContents();assert(labels.includes('Вход'));assert(labels.includes('Публичная галерея'));assert.equal(labels.includes('Архив +3 м'),expectArchive);assert(!labels.includes('Служебная галерея'));assert(!labels.includes('Окно пайка'));const fit=await map.locator('svg').evaluate(svg=>({viewBox:[...['x','y','width','height'].map(k=>svg.viewBox.baseVal[k])],pixelWidth:svg.clientWidth,pixelHeight:svg.clientHeight,text:[...svg.querySelectorAll('text')].map(t=>({label:t.textContent,pixelHeight:t.getBoundingClientRect().height}))}));assert(fit.viewBox[2]<30&&fit.viewBox[3]<42);assert(fit.text.every(t=>t.pixelHeight>=9));await map.scrollIntoViewIfNeeded();await shot('journal-'+id);const hints=dialog.locator('.shift-evidence-notes');await hints.locator('summary').click();await hints.getByRole('button',{name:'Показать следующую подсказку'}).click();const hint=await hints.locator('.shift-evidence-status').textContent();assert.match(hint,/Сверьте номер/);assert.deepEqual(await saveNow(),before);await dialog.locator('.arrival-close').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:8000});journalChecks.push({id,labels,fit,hint,historyUnchanged:true});}
async function inspectArchiveObject(id,action,steps,wrong){await grab();await openTarget(id,action);const root=p.locator('.shift-object-workbench');await root.waitFor();await shot(action+'-object');if(wrong){await root.locator('[data-object-field="'+wrong+'"]').click();assert.equal(await root.getAttribute('data-object-step'),'0');}for(const [verb,field] of steps)await root.locator('[data-object-verb="'+verb+'"][data-object-field="'+field+'"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:8000});const save=await saveNow();assert.deepEqual(save.history.at(-1).proof,steps.map(([verb,field])=>({verb,field})));}
try{
 await p.goto(new URL('/xash/?shift-story=1&npc=1&quality=0.6'+(process.env.HIVE_SHIFT_ART==='1'?'&art-pass=1&cast=1':'&materials=0')+(process.env.HIVE_SHIFT_RECONSTRUCTION==='1'?'&readyProps=1&reconstruction=1&reconstructionFx=1':'')+(process.env.HIVE_SHIFT_INDUSTRIAL==='1'?'&industrialProps=1':'')+(process.env.HIVE_SHIFT_SHRINE==='1'?'&shrineArt=1':'')+(process.env.HIVE_SHIFT_GALLERY==='1'?'&galleryArt=1':'')+(cinema?'&cinematic=1':''),base).href);const normalLaunch=await verifyNormalLaunch('Начать смену VII');await p.keyboard.press('Enter');await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:120000});
 await verifyActualCast('initial');await grab();await walk(0,4);await directed('clerk','accept');
 if(process.env.HIVE_SHIFT_REDUCED==='1'){await grab();await p.keyboard.press('Escape');await p.getByText('Уменьшить движение камеры',{exact:true}).locator('..').locator('input').check();await p.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click();reduceMode=true;}
 // The actual public route is not a map-only walk. Read published rules,
 // hear one existing human account, compare real objects and use the upper archive.
 await crossOpening(0,9,-9.6);await staticTarget('public-regulation',-10.3,11.2,-10.3,13);await simple('public-regulation','read-rule');
 await grab();await staticTarget('public-regulation',-10.3,11.2,-10.3,13);await sideAction('public-regulation','registry-deduction');
 await journalProof('public-gallery',false);
 await staticTarget('public-registry',-10.3,5.5,-10.3,3.8);await inspectArchiveObject('public-registry','inspect-seal',[['inspect','number'],['flip','back'],['inspect','stamp'],['inspect','correction'],['return','registry']],'section');
 await walk(-10.3,9);await stair(true);await staticTarget('public-archive',-12,.3,-12,-1);assert((await pose())[2]>125);await inspectArchiveObject('public-archive','archive-copy',[['apply','right'],['take','copy']],'wrong-a');
 await journalProof('archive-deck',true);await stair(false);
 // Reload the actual incomplete case before choosing an ending. No local
 // storage fixture is injected: the previous five events are from real E actions.
 const beforeMid=await saveNow();assert.equal(beforeMid.history.length,5);assert(!shiftState(beforeMid).decision);
 await writeFile(out+'/mixed-before-resume.json',JSON.stringify({status:'actual-incomplete-case',save:beforeMid,archivePoses,optionalProofs,journalChecks},null,2));
 await p.reload();midResume=await verifyNormalLaunch('Продолжить смену VII');await p.keyboard.press('Enter');await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:120000});await verifyActualCast('mid-restored');assert.deepEqual(await saveNow(),beforeMid);await journalProof('resume-confirmed-archive',true);
 // Mix public independent archive evidence with Ivo's actual testimony;
 // show that the optional personal scene adds story without granting facts.
 await walk(0,9);await directed('worker','listen');await sideAction('worker','ivo-home',true);
 await walk(0,9);await walk(0,4);
 // Sample actual native-rendered actor positions while the player completes
 // the gate/ration route. The timer only reads DOM snapshots; it never
 // commands the engine, controls NPCs, or injects quest state.
 await p.evaluate(()=>{window.__mixedNpcJourney=[];window.__mixedNpcTimer=setInterval(()=>{const b=document.body,raw=b.dataset.shiftNpcSnapshot,time=Number(b.dataset.shiftNpcTime);if(!raw||!Number.isFinite(time))return;const actors=JSON.parse(raw).filter(a=>['worker','queue-resident'].includes(a.id));window.__mixedNpcJourney.push({time,actors});},500);});
 await directed('clerk',outcome);await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true',{},{timeout:15000});const firstSave=await saveNow(),s=shiftState(firstSave);assert.equal(s.decision,outcome);assert(s.memory.clerk.events.some(e=>e.action===outcome));await checkScene(outcome,outcome==='legal');const quick=await greet('clerk');assert.match(quick.line,/запомнил/i);await shot('decision-reaction');
 await walk(-3.2,2);await walk(-3.2,-2);await walk(0,-6);await walk(0,-10);await walk(-4,-13.3);await face(-4,-15);await simple('ration','ration');await checkScene('ration',false);await p.waitForFunction(mode=>document.body.dataset.shiftRationMode===mode,outcome+'_paid',{},{timeout:5000});await p.waitForFunction(mode=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/shift_ration_'+mode+'.mdl'),outcome+'_paid',{timeout:15000});await shot('ration-consequence');
 await walk(0,-23.2);await face(0,-25);await simple('exit','exit');
 await p.waitForFunction(outcome=>document.body.dataset.shiftIvoState===(outcome==='witness'?'admitted':'waiting'),outcome,{timeout:90000});const finished=await saveNow(),state=shiftState(finished);assert(state.finished);assert.equal(finished.history.length,10);assert.equal(state.decision,outcome);assert(state.used['archive-copy']&&state.used['registry-deduction']&&state.used['ivo-home']&&state.used.listen);assert(!state.used['worker-copy']&&!state.used['confirm-witness']);const prior=state.memory;
 npcJourney=await p.evaluate(()=>{clearInterval(window.__mixedNpcTimer);return window.__mixedNpcJourney;});
 assert(npcJourney.length>=8,'missing actual native NPC journey samples');
 let maxObservedStepM=0;
 for(let i=1;i<npcJourney.length;i++){const a=npcJourney[i-1],b=npcJourney[i],dt=b.time-a.time;assert(dt>=0);for(const n of b.actors){const old=a.actors.find(x=>x.id===n.id);assert(old);const d=Math.hypot(n.x-old.x,n.y-old.y,n.z-old.z);maxObservedStepM=Math.max(maxObservedStepM,d);assert(d<=dt*1.3+.32,'native actor jump '+n.id+' '+d+' / '+dt);}}
 assert(npcJourney.some(s=>s.actors.some(a=>a.id==='worker'&&a.z<-10)),'worker did not physically enter the ration hall');
 await writeFile(out+'/mixed-native-npc-journey.json',JSON.stringify({status:'observed',frames:npcJourney,maxObservedStepM},null,2));
 await writeFile(out+'/gameplay-before-restore.json',JSON.stringify({status:'gameplay-finished-reload-pending',outcome,viewport,save:finished,memory:prior,quick,projection:state.projection,scenes,castWitness,castCloseups,errors,external,sockets},null,2));

 await p.reload();const normalResume=await verifyNormalLaunch('Продолжить смену VII');await p.keyboard.press('Enter');if(!reduceMode)await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftGateNative==='true',{},{timeout:120000});await verifyActualCast('restored');
 // Read one actual consistent DOM/save snapshot after native gate reopens.
 // Avoid late serial locator polls on a saturated software-render process.
 await p.waitForFunction(({outcome,cinema})=>document.body.dataset.shiftRationMode===outcome+'_paid'&&(!cinema||document.body.dataset.shiftSceneState!=='playing'),{outcome,cinema},{timeout:process.env.HIVE_SLOW_SOFTWARE==='1'?120000:30000});
 const restored=await p.evaluate(()=>({save:JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')),rationMode:document.body.dataset.shiftRationMode,sceneState:document.body.dataset.shiftSceneState??null,gate:document.body.dataset.shiftGateNative}));
 assert.deepEqual(shiftState(restored.save).memory,prior);assert.equal(restored.rationMode,outcome+'_paid');assert.equal(restored.gate,'true');if(cinema)assert.notEqual(restored.sceneState,'playing');
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);await writeFile(out+'/report.json',JSON.stringify({status:'pass',outcome,route:'public-mixed-with-optional-stories-and-mid-resume',viewport,normalLaunch,normalResume,midResume,optionalProofs,journalChecks,archivePoses,save:finished,memory:prior,quick,projection:state.projection,scenes,castWitness,castCloseups,restored:{rationMode:restored.rationMode,sceneState:restored.sceneState,gate:restored.gate},npcJourneySamples:npcJourney.length,errors,external,sockets},null,2));await shot('restored-consequence').catch(()=>{});
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),viewport,errors,external,pose:await pose().catch(()=>null),snapshot:await snapshot().catch(()=>[]),save:await saveNow().catch(()=>null),pointerLocked:await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')).catch(()=>null),target:await p.locator('body').getAttribute('data-shift-quick-target',{timeout:3000}).catch(()=>null),log:((await p.locator('#log').textContent({timeout:3000}).catch(()=>''))||'').slice(-50000)},null,2));throw e;}finally{await b.close();}
