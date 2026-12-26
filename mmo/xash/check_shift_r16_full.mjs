// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {shiftState} from './view/shift-vii-domain.mjs';import {chromium} from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';import {mkdir,writeFile,readFile} from 'node:fs/promises';import {createHash} from 'node:crypto';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18838/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-npc-ending-browser';await mkdir(out,{recursive:true});
// QA-only viewport controls. Game assets, mechanics, original BSP and
// art-quality screenshot fixtures are unchanged; engine quality stays .6.
const viewport={width:Number(process.env.HIVE_TEST_WIDTH||720),height:Number(process.env.HIVE_TEST_HEIGHT||480)};
assert(Number.isInteger(viewport.width)&&Number.isInteger(viewport.height)&&viewport.width>=540&&viewport.height>=400);
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const bspSha=createHash('sha256').update(await readFile(process.env.HIVE_HALL_BSP)).digest('hex');
assert.equal(bspSha,'5f5adacdf02de710e69715978cb7160fd1800d841a316ccb8923a40571c215a5');
const nativeRequests=[],requestWork=[];p.on('response',r=>{if(/hive_shift_vii_art\.bsp$|R14_WALL.*\.tga$|service-kit\/.+|cast\/manifest\.json$|a_(?:8802dd3c9df9934582a4|2177b603a38f20f9e72f)\.mdl$|hero\/manifest\.json$|shift_hero_(clerk|archive)\.mdl$|runtime\/hive\.js$/.test(new URL(r.url()).pathname))requestWork.push(r.body().then(x=>nativeRequests.push({path:new URL(r.url()).pathname,status:r.status(),size:x.length,sha256:createHash('sha256').update(x).digest('hex')})));});
const nativeMotion=[];
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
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
const speechWitness=[],gaitWitness=[],reopens=new Set();const castCloseups=[],attemptedCloseups=new Set();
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
async function startSpeechObserver(id){
 const slot={clerk:0,worker:1,engineer:3}[id],key={clerk:'shiftR15SpeechClerk',worker:'shiftR15SpeechWorker',engineer:'shiftR15SpeechRem'}[id];
 await p.evaluate(({slot,key,id})=>{
  if(window.__r15Observer)clearInterval(window.__r15Observer);
  window.__r15Observed=[];
  const sample=()=>{const tail=document.querySelector('#log').textContent.slice(-50000),lines=[...tail.matchAll(new RegExp('HIVE_ACTOR_SEQUENCE '+slot+' (\\d+)','g'))],a=JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===id);if(a)window.__r15Observed.push({ms:performance.now(),mode:document.body.dataset[key],sequence:lines.at(-1)?Number(lines.at(-1)[1]):null,actor:a});};
  sample();window.__r15Observer=setInterval(sample,90);
 },{slot,key,id});
}
async function actualSpeech(id,action,label){
 const slot={clerk:0,worker:1,engineer:3}[id],key={clerk:'shiftR15SpeechClerk',worker:'shiftR15SpeechWorker',engineer:'shiftR15SpeechRem'}[id];
 // Start observer before native E; candidate clip duration ~2s can elapse
 // while slow software screenshots complete. Actual telemetry rather than
 // a late polling guess records every natural DOM/native state transition.
 const opening=(await p.evaluate(()=>window.__r15Observed)).at(-1);
 try{
  await p.waitForFunction(({key,slot})=>{const rows=[...document.querySelector('#log').textContent.slice(-50000).matchAll(new RegExp('HIVE_ACTOR_SEQUENCE '+slot+' (\\d+)','g'))];return document.body.dataset[key]==='single-captured-gesture'&&rows.at(-1)?.[1]==='11';},{key,slot},{timeout:3500});
  await shot('r16-'+id+'-'+label+'-gesture');
 }catch(e){console.log('short gesture screenshot missed readback, inspect observed sequence',id,label,String(e));}
 await p.waitForFunction(({key})=>document.body.dataset[key]==='listening',{key},{timeout:18000});await p.waitForFunction(({slot})=>{const rows=[...document.querySelector('#log').textContent.slice(-50000).matchAll(new RegExp('HIVE_ACTOR_SEQUENCE '+slot+' (\\d+)','g'))];return rows.at(-1)?.[1]==='0';},{slot},{timeout:8000});
 const observed=await p.evaluate(()=>{clearInterval(window.__r15Observer);return window.__r15Observed});const begin=observed.find(x=>x.mode==='single-captured-gesture'&&x.sequence===11),settled=observed.reverse().find(x=>x.mode==='listening'&&x.sequence===0);observed.reverse();
 assert(begin&&settled,JSON.stringify(observed.map(x=>[x.ms,x.mode,x.sequence]).slice(-100)));assert(begin.actor.speed===0&&settled.actor.speed===0&&Math.hypot(begin.actor.x-settled.actor.x,begin.actor.z-settled.actor.z)<.02);
 const old=p.viewportSize();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(300);await shot('r16-'+id+'-'+label+'-quiet-1280');await p.setViewportSize(old);await p.waitForTimeout(200);
 speechWitness.push({id,action,label,opening,begin,settled,samples:observed.map(x=>({ms:x.ms,mode:x.mode,sequence:x.sequence,actor:x.actor}))});
 await writeFile(out+'/r16-speech-progress.json',JSON.stringify({speechWitness,gaitWitness},null,2));
}
async function actualGait(id='clerk'){
 // Native normal schedule only: wait at a real plaza station until current
 // registrar walks, then measure successive actual actor positions.
 await grab();const f=()=>p.evaluate(id=>JSON.parse(document.body.dataset.shiftNpcSnapshot).find(a=>a.id===id),id);let a;
 const deadline=Date.now()+105000;
 while(Date.now()<deadline){a=await f();if(a?.speed>.3){const start=a;await p.waitForTimeout(500);const end=await f();const d=Math.hypot(end.x-start.x,end.z-start.z);if(d>.10&&end.speed>.3){await face((start.x+end.x)/2,(start.z+end.z)/2);const log=await p.locator('#log').textContent();assert(log.includes('HIVE_ACTOR_SEQUENCE '+({clerk:0,worker:1}[id])+' 1'));await shot('r16-'+id+'-natural-walk');const old=p.viewportSize();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(200);await shot('r16-'+id+'-natural-walk-wide');await p.setViewportSize(old);gaitWitness.push({id,start,end,d,nativeWalk:true});return;}}await p.waitForTimeout(400);}
 throw Error('Registrar natural scheduled walk not observed in normal route');
}
async function directed(id,action,skip=false){
 // An NPC may begin another scheduled movement between acquisition and E.
 // Reacquire the live target rather than blindly pressing E at stale coordinates.
 let before,opened=false;const btn=p.locator('[data-shift-action="'+action+'"]');
 for(let i=0;i<6&&!opened;i++){
  await approach(id,true);before=await pose();if((id==='clerk'&&action==='accept')||(id==='engineer'&&action==='service-access')||(id==='worker'&&action==='listen'))await startSpeechObserver(id);await p.keyboard.press('e',{delay:70});
  try{await btn.waitFor({timeout:process.env.HIVE_SLOW_SOFTWARE==='1'?8000:2000});opened=true;}catch{
   if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('Wrong dialogue/action for '+id+' / '+action);
  }
 }
 assert(opened,'Could not open live dialogue '+id+' / '+action);await p.waitForFunction(mode=>document.body.dataset.shiftDialogueFocus===(mode?'false':'true'),reduceMode,{timeout:6000});assert.equal(await p.locator('body').getAttribute('data-shift-dialogue-scene'),'shift-dialogue-'+id);const during=await pose();assert(Math.hypot(before[0]-during[0],before[1]-during[1],before[2]-during[2])<12);
 if((id==='clerk'&&action==='accept')||(id==='engineer'&&action==='service-access')||(id==='worker'&&action==='listen')){
  await actualSpeech(id,action,reopens.has(id)?'reopen':'first');
  if(id==='clerk'&&!reopens.has(id)){const save=await saveNow();reopens.add(id);await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog').open,{},{timeout:8000});assert.deepEqual(await saveNow(),save);return directed(id,action,skip);}
 }
 await shot('dialogue-'+id+'-'+action);await recordUi('dialogue-'+id+'-'+action);
 if(skip&&!reduceMode){await p.locator('[data-dialogue-skip]').click();await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='false',{},{timeout:6000});assert(await p.locator('.shift-action-dialog').evaluate(n=>n.open));}
 if(id==='engineer'){for(let i=0;i<10&&!await p.evaluate(action=>document.activeElement?.dataset.shiftAction===action,action);i++)await p.keyboard.press('Tab');assert(await p.evaluate(action=>document.activeElement?.dataset.shiftAction===action,action));await p.keyboard.press('Enter');}else await p.locator('[data-shift-action="'+action+'"]').click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:6000});await p.waitForFunction(()=>document.body.dataset.shiftDialogueFocus==='false',{},{timeout:6000});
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

const outcome='witness',cinema=true,scenes=[];let reduceMode=false;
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
const saveNow=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));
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
const stations=[],uiViews=[],started=Date.now();
async function recordUi(label){
 const q=await p.evaluate(()=>{const d=document.querySelector('.shift-action-dialog'),hud=document.querySelector('.arrival-hud'),a=d?.getBoundingClientRect(),h=hud?.getBoundingClientRect();return{viewport:[innerWidth,innerHeight],dialog:a?[a.left,a.top,a.right,a.bottom]:null,hud:h?[h.left,h.top,h.right,h.bottom]:null,dialogHeight:d?.scrollHeight,actorHud:document.querySelector('.shift-action-dialog .arrival-dialog-title')?.textContent,focused:document.activeElement?.textContent};});uiViews.push({label,actualPose:await pose(),...q});
}
async function responsive(label){
 const old=p.viewportSize();for(const [width,height] of [[720,480],[1280,720],[560,480],[390,720]]){
 await p.setViewportSize({width,height});await p.waitForTimeout(350);
 const q=await p.evaluate(()=>{const d=document.querySelector('.shift-action-dialog'),r=d.getBoundingClientRect(),c=d.querySelector('.arrival-close').getBoundingClientRect(),t=d.querySelector('.arrival-dialog-title').getBoundingClientRect(),scroll=d.querySelector('.shift-r14-scroll');return{rect:[r.left,r.top,r.right,r.bottom],close:[c.left,c.top,c.right,c.bottom],title:[t.left,t.top,t.right,t.bottom],scroll:[scroll.clientHeight,scroll.scrollHeight],hud:getComputedStyle(document.querySelector('.arrival-hud')).visibility,cls:d.className};});
 for(const [x,y,r,b] of [q.rect,q.close,q.title])assert(x>=-1&&y>=-1&&r<=width+1&&b<=height+1,JSON.stringify({width,height,q}));
 assert(q.scroll[0]>20);if(label.includes('panel'))assert.equal(q.hud,'hidden');uiViews.push({label:label+'-'+width,viewport:[width,height],...q});
 await shot(label+'-'+width);
 }
 await p.setViewportSize(old);await p.waitForTimeout(300);
 const currentFocus=()=>p.evaluate(()=>({dialog:document.querySelector('.shift-action-dialog').contains(document.activeElement),text:document.activeElement?.textContent?.slice(0,90),name:document.activeElement?.tagName}));
 const seen=[],reverse=[];for(let i=0;i<12;i++){await p.keyboard.press('Tab');seen.push(await currentFocus());}
 for(let i=0;i<12;i++){await p.keyboard.press('Shift+Tab');reverse.push(await currentFocus());}
 assert(seen.every(q=>q.dialog)&&reverse.every(q=>q.dialog),JSON.stringify({seen,reverse}));assert(seen.some(q=>q.text==='Закрыть'));assert(reverse.some(q=>q.text==='Закрыть'));assert(new Set(seen.map(q=>q.text)).size>=3);assert.deepEqual(reverse.slice(0,3).map(q=>q.text),seen.slice(-4,-1).map(q=>q.text).reverse());uiViews.push({label:label+'-keyboard',seen,reverse});
}
async function station(label,x,z,tx,tz){
 await walk(x,z);await face(tx,tz);const q=await pose(),raw=await saveNow();await shot(label);stations.push({label,pose:q,lookAt:[tx,tz],events:raw?.history?.length??0,elapsedMs:Date.now()-started});await writeFile(out+'/audit-progress.json',JSON.stringify({stations,uiViews},null,2));
}
try{
 await p.goto(base);await p.getByRole('link',{name:'Начать смену VII',exact:true}).click();
 assert(!new URL(p.url()).searchParams.has('debug')&&!new URL(p.url()).searchParams.has('npcProbe'));
 await shot('normal-start-screen');await p.evaluate(()=>{window.__r16NativeAcks=[];const log=document.querySelector('#log');const scan=()=>{for(const l of log.textContent.split('\n'))if(/HIVE_ACTOR_LOADED models\/hive\//.test(l)&&!window.__r16NativeAcks.includes(l))window.__r16NativeAcks.push(l);};scan();new MutationObserver(scan).observe(log,{subtree:true,childList:true,characterData:true});});await p.locator('#demo').click();
 // Natural first-time introduction, not mocked or skipped.
 await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:180000});
 const initialLoadMs=Date.now()-started;const nativeInitialLog=(await p.locator('#log').textContent()).split('\n').filter(x=>/R14_WALL|hive_r14_service|material.*normal|texture.*normal/i.test(x));assert.equal(await p.locator('body').getAttribute('data-hive-map'),'hive_shift_vii_art');await grab();await shot('normal-first-person-spawn');stations.push({label:'normal-first-person-spawn',pose:await pose(),elapsedMs:initialLoadMs,events:(await saveNow())?.history?.length??0});
 await station('entry-to-plaza',0,18,0,2);await station('plaza-wide-registration',0,10,0,2);await walk(0,5.2);await actualGait('clerk');await walk(-2,8);await actualGait('worker');await walk(0,4);await directed('clerk','accept');
 await station('plaza-right-junction',0,9.4,11.5,9.4);await crossOpening(0,9.4,11.5);await station('service-gallery-long-axis',11.5,9.4,14,-3.9);await p.waitForFunction(()=>window.__r16NativeAcks.some(l=>l.includes('HIVE_ACTOR_LOADED models/hive/a_8802dd3c9df9934582a4.mdl'))&&window.__r16NativeAcks.some(l=>l.includes('HIVE_ACTOR_LOADED models/hive/a_2177b603a38f20f9e72f.mdl'))&&window.__r16NativeAcks.some(l=>l.includes('HIVE_ACTOR_LOADED models/hive/shift_hero_clerk.mdl'))&&document.body.dataset.shiftR14KitCount==='3'&&document.body.dataset.shiftR14Lighting==='service'&&['arch_spans','wall_bays','signal_gantry'].every(n=>window.__r16NativeAcks.some(l=>l.includes('HIVE_ACTOR_LOADED models/hive/hive_r14_service_'+n+'.mdl'))),{},{timeout:15000});await directed('engineer','service-access');
 await station('service-gallery-mid',11.5,3,14,-3.9);await grab();const ground=await pose(),jump=[],lightStates=[];await p.keyboard.down('Space');for(let i=0;i<8;i++){await p.waitForTimeout(95);const native=await p.evaluate(()=>({pose:document.body.dataset.nativePose.split(',').map(Number),lighting:document.body.dataset.shiftR14Lighting}));jump.push(native.pose);lightStates.push(native.lighting);}await p.keyboard.up('Space');await p.waitForTimeout(1250);const landed=await pose();assert(Math.max(...jump.map(q=>q[2]))>ground[2]+10&&Math.abs(landed[2]-ground[2])<3);assert(lightStates.every(x=>x==='service'),JSON.stringify(lightStates));await p.keyboard.down('ControlLeft');await p.waitForTimeout(1350);const duck=await pose();await p.keyboard.up('ControlLeft');await p.waitForTimeout(1350);const rise=await pose();assert(duck[5]<ground[5]-8&&Math.abs(rise[5]-ground[5])<3);nativeMotion.push({kind:'actual-service-jump-crouch',ground,jump,lightStates,landed,duck,rise});await walk(11.5,-3.9);await walk(14,-3);await face(14,-3.9);await openTarget('service-panel','record-signal');
 await shot('actual-panel-controls-before');await recordUi('actual-panel-controls-before');const beforeWrong=await saveNow();
 await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog').open,{},{timeout:8000});assert.deepEqual(await saveNow(),beforeWrong);await grab();await face(14,-3.9);await openTarget('service-panel','record-signal');await p.locator('[data-panel-channel="A"]').click();await p.locator('[data-panel-multiplier="1"]').click();await p.locator('[data-panel-confirm]').click();assert(await p.locator('.shift-action-dialog').evaluate(n=>n.open));assert.deepEqual(await saveNow(),beforeWrong);await shot('actual-panel-wrong-setting');
 async function byKeyboard(selector){for(let i=0;i<12&&!await p.evaluate(s=>document.activeElement?.matches(s),selector);i++)await p.keyboard.press('Tab');assert(await p.evaluate(s=>document.activeElement?.matches(s),selector));await p.keyboard.press('Enter');}
 await byKeyboard('[data-panel-channel="B"]');await byKeyboard('[data-panel-multiplier="2"]');await byKeyboard('[data-panel-confirm]');await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:10000});
 await p.waitForFunction(()=>document.body.dataset.shiftPanelMode==='matched'&&document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/shift_panel_matched.mdl'),{},{timeout:15000});assert.equal((await saveNow()).history.length,beforeWrong.history.length+1);await grab();await shot('actual-panel-matched-in-world');await face(14,-3.9);await objectAction('service-panel','print-counter-copy',[['inspect','number'],['take','copy']],false);
 await Promise.all(requestWork);const expectedUI=JSON.parse(await readFile(process.env.R16_STAGE_PROOF,'utf8')).changed;for(const [path,sha] of Object.entries(expectedUI))assert(nativeRequests.some(r=>r.path==='/'+path&&r.sha256===sha&&r.status===200),'missing exact receipt '+path);await writeFile(out+'/ui-gate.json',JSON.stringify({status:'actual-r16-speech-gait-service-panel-pass',uiViews,stations,nativeRequests,speechWitness,gaitWitness,nativeMotion,save:await saveNow(),errors,external,sockets},null,2));await station('service-return',11.5,0,7.2,-3.5);await crossOpening(9,-3.5,0);assert.equal(await p.locator('body').getAttribute('data-shift-r14-lighting'),'original');
 await walk(0,9);await directed('worker','listen');await objectAction('worker','worker-copy',[['inspect','number'],['flip','back'],['inspect','stamp'],['take','copy']]);
 await walk(-3.8,9);await crossOpening(-3.8,9,-8.8);
 await walk(-10.3,11.2);await face(-10.3,13);await simple('public-regulation','read-rule');await grab();await walk(-10.3,9);await walk(-10.3,5.5);await face(-10.3,3.8);await objectAction('public-registry','inspect-seal',[['inspect','number'],['flip','back'],['inspect','stamp'],['inspect','correction'],['return','registry']],false);
 await walk(-10.3,9);await walk(-15,9,8);await p.waitForTimeout(350);await face(-15,0.8);await p.waitForTimeout(250);
 await p.keyboard.down('w');try{await p.waitForFunction(()=>{const q=document.body.dataset.nativePose?.split(',').map(Number);return q&&q[2]>135&&q[1]>-60;},{},{timeout:18000});}finally{await p.keyboard.up('w');}
 await p.waitForTimeout(250);assert((await pose())[2]>125);await walk(-12,0.3,12);assert((await pose())[2]>125);await face(-12,-1);
 await p.waitForFunction(()=>window.__r16NativeAcks.some(l=>l.includes('HIVE_ACTOR_LOADED models/hive/shift_hero_archive.mdl')),{},{timeout:12000});await shot('r16-restored-archive-actual');await writeFile(out+'/native-ack-archive.json',JSON.stringify(await p.evaluate(()=>window.__r16NativeAcks),null,2));
 await objectAction('public-archive','archive-copy',[['apply','right'],['take','copy']],false);await grab();await walk(-15,.9,10);await face(-15,8.9);await p.keyboard.down('w');try{await p.waitForFunction(()=>{const q=document.body.dataset.nativePose?.split(',').map(Number);return q&&q[2]<50&&q[1]<-285;},{},{timeout:18000});}finally{await p.keyboard.up('w');}
 await walk(-10.3,9,12);await crossOpening(-10.3,9,0);await walk(0,4);await directed('clerk','witness');await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true',{},{timeout:15000});await checkScene('witness',false);await grab();await shot('actual-consequence-gate');
 await walk(-3.2,2);await walk(-3.2,-2);await walk(0,-6);await walk(0,-10);await walk(-4,-13.3);if(await p.locator('body').getAttribute('data-shift-target')!=='ration')await face(-4,-15);await simple('ration','ration');await checkScene('ration',false);await p.waitForFunction(()=>document.body.dataset.shiftRationMode==='witness_paid',{},{timeout:15000});await grab();await shot('ration-paid');
 await walk(0,-23.2);if(await p.locator('body').getAttribute('data-shift-target')!=='exit')await face(0,-25);await simple('exit','exit');await shot('finished');await p.waitForFunction(()=>document.body.dataset.shiftIvoState==='admitted',{},{timeout:90000});const stored=await saveNow(),state=shiftState(stored);assert(state.finished&&state.decision==='witness');assert((await p.locator('#log').textContent()).includes('HIVE_ACTOR_SEQUENCE 0 13'));
 await writeFile(out+'/before-reload.json',JSON.stringify(stored,null,2));await p.reload();await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftGateNative==='true'&&document.body.dataset.shiftRationMode==='witness_paid',{},{timeout:180000});const restored=await saveNow();assert.deepEqual(restored,stored);await shot('restored');
 await Promise.all(requestWork);const expected=JSON.parse(await readFile(process.env.R16_STAGE_PROOF,'utf8')).changed;for(const [path,sha] of Object.entries(expected))assert(nativeRequests.some(r=>r.path==='/'+path&&r.sha256===sha&&r.status===200),'missing exact receipt '+path);assert(nativeRequests.some(r=>r.status===200&&r.sha256===bspSha));assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/audit.json',JSON.stringify({status:'actual-r16-normal-entry-service-public-witness-and-exact-restore',initialLoadMs,elapsedMs:Date.now()-started,routeOnly:true,normalUrl:p.url(),nativeMapSha256:bspSha,nativeRequests,nativeMotion,nativeInitialLog,stations,uiViews,scenes,speechWitness,gaitWitness,log:(await p.locator('#log').textContent()).slice(-55000),save:stored,errors,external,sockets},null,2));
}catch(e){await shot('audit-failure').catch(()=>{});await writeFile(out+'/audit-failure.json',JSON.stringify({error:String(e),stations,uiViews,speechObserved:await p.evaluate(()=>window.__r15Observed??[]).catch(()=>[]),speechWitness,gaitWitness,pose:await pose().catch(()=>null),save:await saveNow().catch(()=>null),errors,external,sockets,log:((await p.locator('#log').textContent().catch(()=>''))||'').slice(-20000)},null,2));throw e;}finally{await b.close();}
