// R22 actual normal service route gate. This is static QA source, run only with
// exclusive renderer permission. No debug flags, no camera setter, no save
// injection, no story-state writes. All locomotion through native key input.
// HIVE_MODE=art-base/art-candidate uses 1280x720 matched views;
// HIVE_MODE=full uses 720x480 efficient service panel/copy quest proof.
import assert from 'node:assert/strict';
import {shiftState} from '../hive-r23/work-v2/source/mmo/xash/view/shift-vii-domain.mjs';
import {chromium} from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const mode='share';assert(process.env.HIVE_MODE==='share');
const isArt=false,isCandidate=false,base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS;
const stationCount=4;
assert(base&&out&&process.env.HIVE_HALL_BSP&&process.env.HIVE_RUNTIME_FILE&&process.env.CHROMIUM_PATH);
const sha=async f=>createHash('sha256').update(await readFile(f)).digest('hex');
const bspSha=await sha(process.env.HIVE_HALL_BSP),runtimeSha=await sha(process.env.HIVE_RUNTIME_FILE);
const stagePath=process.env.HIVE_STAGE;assert(stagePath);const stage=JSON.parse(await readFile(process.env.R23_STAGE_PROOF,'utf8'));
const profilePath=process.env.HIVE_TRANSPORT_PROFILE;assert(profilePath,'actual packed stage profile required');
const profile=JSON.parse(await readFile(profilePath,'utf8')),profileSha=await sha(profilePath),shift=profile.groups.filter(g=>/^shift-[0-9]{2}$/.test(g.id));assert(profile.version===2&&shift.length>=2&&shift.length<=8);
const logicalShiftPaths=shift.flatMap(g=>g.members.map(m=>'/'+g.prefix+m.name));const logicalCount=logicalShiftPaths.length,logicalBytes=shift.reduce((n,g)=>n+g.decodedBytes,0);
assert.equal(logicalCount,92);assert.equal(logicalBytes,78647248);assert.equal(shift.length,2);assert.equal(stage.bsp,bspSha);assert.equal(stage.runtime,runtimeSha);assert.equal(stage.profile,profileSha);
const keyPaths=['xash/runtime/hive.js','xash/runtime/hive_client.wasm','xash/shift/hive_shift_vii_art.bsp','xash/transport/material-packs.json','xash/shift/r21-fx/authority_scatter.spr','xash/shift/r21-fx/manifest.json','xash/shift/service-kit/manifest.json','xash/shift/cast/manifest.json',stage.newIvo,...['arch_spans','wall_bays','signal_gantry'].map(n=>'xash/shift/service-kit/hive_r14_service_'+n+'.mdl'),...shift.map(g=>g.archive)];const expected=Object.fromEntries(await Promise.all(keyPaths.map(async k=>[k,await sha(stagePath+'/'+k)])));assert.equal(expected['xash/runtime/hive_client.wasm'],stage.client);
const mountReceipts=[],requestPaths=[];
const rootRefs=null;
if(rootRefs)assert(rootRefs.length===stationCount);
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:720,height:480}}),errors=[],external=[],stations=[],nativeMotion=[],nativeRequests=[],requestWork=[],responses=[],scenes=[];
let sockets=0;const started=Date.now();
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);p.on('request',r=>requestPaths.push(new URL(r.url()).pathname));
// Exact HTTP receipts captured before forwarding response bytes; avoids DevTools inspector cache eviction.
await p.route('**/*',async r=>{const url=r.request().url(),u=new URL(url),path=u.pathname.replace(/^\//,'');if(u.origin!==new URL(base).origin){external.push(url);return r.abort();}if(Object.hasOwn(expected,path)||/^xash\/shift\/hero\/(?:manifest\.json|shift_hero_(?:archive|clerk)\.mdl)$/.test(path)||/^xash\/shift\/cast\/manifest\.json$/.test(path)){const response=await r.fetch();const data=await response.body();nativeRequests.push({path,status:response.status(),bytes:data.length,sha256:createHash('sha256').update(data).digest('hex')});return r.fulfill({response,body:data});}return r.continue();});
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));
const saveNow=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.slot.v1.2'))?.save??null);
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
const snapshot=()=>p.evaluate(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'));
async function writeProgress(){await writeFile(out+'/stations.json',JSON.stringify(stations,null,2));await writeFile(out+'/motion-progress.json',JSON.stringify(nativeMotion,null,2));}
async function grab(){
 const state=await p.evaluate(()=>({locked:document.pointerLockElement===document.querySelector('canvas'),dialog:document.querySelector('.shift-action-dialog')?.open,title:document.querySelector('.shift-action-dialog .arrival-dialog-title')?.textContent}));
 if(state.dialog&&state.title==='Пауза'){await p.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click({timeout:10000});await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:10000});}
 else if(state.dialog)throw Error('Unexpected modal '+state.title);else if(state.locked)return;
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
}
async function walk(x,z,tol=12,approachActor=null,maxSteps=90){
 await grab();const xx=x*36,yy=-z*36;
 for(let i=0;i<maxSteps;i++){if(i%4===0)await grab();const [px,py,pz,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;
  if(approachActor){const actor=(await snapshot()).find(a=>a.id===approachActor);if(actor&&Math.abs(pz/36-1-actor.y)<.55&&Math.hypot(px/36-actor.x,-py/36-actor.z)<=2.2)return;}
  const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];
  if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');
  for(const key of keys)await p.keyboard.down(key);try{await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));}finally{for(const key of keys)await p.keyboard.up(key);}await p.waitForTimeout(130);
  if(i%20===19)console.log('native walk',i,await pose(),{x,z});
 }throw Error('Blocked native route '+JSON.stringify({x,z,actual:await pose()}));
}
async function faceYaw(desired){
 for(let i=0;i<24;i++){const q=await pose(),delta=((desired-q[4]+540)%360)-180;if(Math.abs(delta)<12)return;
  const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.press(key,{delay:Math.abs(delta)<20?6:Math.min(100,Math.abs(delta))});await p.waitForTimeout(200);}
 throw Error('native yaw match failed '+JSON.stringify({desired,pose:await pose()}));
}
async function face(x,z){const q=await pose();return faceYaw(Math.atan2(-z*36-q[1],x*36-q[0])*180/Math.PI);}
async function crossOpening(x,z,toX){
 await walk(x,z,10);const dir=toX>x?1:-1;let stagnant=0;
 for(let i=0;i<60;i++){if(i%5===0)await grab();const before=await pose();if(dir*(before[0]/36-toX)>=-.35){await p.waitForTimeout(120);nativeMotion.push({kind:'actual-opening',x,z,toX,pose:await pose()});return;}
  const dx=dir*Math.min(65,Math.abs((toX+dir*.55)*36-before[0])),dy=-z*36-before[1],a=before[4]*Math.PI/180,advance=Math.abs(dy)>18?0:dx,fore=advance*Math.cos(a)+dy*Math.sin(a),right=advance*Math.sin(a)-dy*Math.cos(a),keys=[];
  if(Math.abs(fore)>4)keys.push(fore>0?'w':'s');if(Math.abs(right)>4)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);
  try{await p.waitForTimeout(Math.min(250,Math.max(75,Math.hypot(advance,dy)*3)));}finally{for(const key of keys)await p.keyboard.up(key);}
  await p.waitForTimeout(100);const after=await pose();stagnant=Math.hypot(after[0]-before[0],after[1]-before[1])<2?stagnant+1:0;if(i%5===0)console.log('native opening',i,after,stagnant);if(stagnant>7)break;
 }throw Error('blocked actual opening '+JSON.stringify({x,z,toX,pose:await pose()}));
}
async function station(label,x,z,tx,tz,deck){
 const ref=rootRefs?.find(a=>a.label===label);if(rootRefs)assert(ref,label);
 if(ref){await walk(ref.pose[0]/36,-ref.pose[1]/36,10);await faceYaw(ref.pose[4]);}
 else {await walk(x,z,10);await face(tx,tz);}
 await p.waitForTimeout(220);const oldView=p.viewportSize(),preResizePose=await pose();if(isArt){await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(400);}
 const q=await pose(),raw=await saveNow();if(isArt)assert(Math.hypot(q[0]-preResizePose[0],q[1]-preResizePose[1],q[2]-preResizePose[2])<3,'viewport change moved player');assert(Math.abs(q[2]-(deck*36+36))<14,'wrong deck '+label+' '+q[2]);
 const delta=ref?{positionU:Math.hypot(q[0]-ref.pose[0],q[1]-ref.pose[1],q[2]-ref.pose[2]),yawDeg:Math.abs(((q[4]-ref.pose[4]+540)%360)-180),pitchDeg:Math.abs(q[3]-ref.pose[3])}:null;
 if(ref)assert(delta.positionU<12.5&&delta.yawDeg<15&&delta.pitchDeg<2,JSON.stringify({label,delta,q,ref}));
 if(isArt)assert((raw?.history?.length??0)===0);
 await shot(label);if(isArt){assert.deepEqual(p.viewportSize(),{width:1280,height:720});await p.setViewportSize(oldView);await p.waitForTimeout(160);}stations.push({label,pose:q,lookAt:[tx,tz],events:raw?.history?.length??0,gameTime:Number(await p.locator('body').getAttribute('data-shift-npc-time')),delta,lookSource:'ordinary eye-level native keyboard only'});await writeProgress();console.log('actual station',label,q);
}
async function jumpCrouch(label){
 await grab();const prior=await saveNow(),ground=await pose(),jump=[];
 await p.keyboard.down('Space');try{for(let i=0;i<8;i++){await p.waitForTimeout(95);jump.push(await pose());}}finally{await p.keyboard.up('Space');}
 await p.waitForTimeout(1250);const landed=await pose();assert(Math.max(...jump.map(q=>q[2]))>ground[2]+10&&Math.abs(landed[2]-ground[2])<3);
 await p.keyboard.down('ControlLeft');try{await p.waitForTimeout(1350);}finally{const duck=await pose();await p.keyboard.up('ControlLeft');await p.waitForTimeout(1350);const rise=await pose();assert(duck[5]<ground[5]-8&&Math.abs(rise[5]-ground[5])<3);assert.deepEqual(await saveNow(),prior);nativeMotion.push({kind:label,ground,jump,landed,duck,rise});await writeProgress();}
}
async function approachActor(id){
 const find=()=>p.evaluate(id=>document.body.dataset.shiftTarget===id,id);
 for(let i=0;i<10;i++){await grab();if(await find())return;const a=(await snapshot()).find(x=>x.id===id);assert(a);const q=await pose(),rad=q[4]*Math.PI/180,d=[1.35,1.7,1.15][i%3],x=a.x-Math.cos(rad)*d,z=a.z+Math.sin(rad)*d;
  try{await walk(x,z,12,null,24);}catch(e){console.log('actual actor reapproach blocked',String(e));}
  if(await find())return;const now=(await snapshot()).find(a=>a.id===id);assert(now);if(i>=2){try{await face(now.x,now.z);}catch{}}
  try{await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:2000});return;}catch{}
 }throw Error('Cannot approach actual moving '+id);
}
async function actorAction(id,action){
 const before=await saveNow(),btn=p.locator('[data-shift-action="'+action+'"]');let opened=false;
 for(let i=0;i<6&&!opened;i++){await approachActor(id);await p.keyboard.press('e',{delay:70});try{await btn.waitFor({timeout:8000});opened=true;}catch{if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('Wrong actual actor dialogue '+id);}}
 assert(opened);await shot('dialogue-'+id+'-'+action);await btn.click();await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open&&document.body.dataset.shiftDialogueFocus==='false',{},{timeout:10000});await verifyEvent(id,action,before);
}
async function openTarget(id,action){
 await grab();await p.waitForFunction(id=>document.body.dataset.shiftTarget===id,id,{timeout:10000});
 for(let i=0;i<4;i++){await p.keyboard.press('e',{delay:70});if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))break;await p.waitForTimeout(120);}
 await p.locator('[data-shift-action="'+action+'"]').click({timeout:8000});
}
async function verifyEvent(id,action,before){
 const prior=before?.history??[],now=await saveNow();assert.deepEqual(now.history.slice(0,prior.length),prior);
 assert.equal(now.history.length,prior.length+1);const last=now.history.at(-1);assert.equal(last.target,id);assert.equal(last.action,action);assert(last.observation&&last.observation.player,'native observation absent');shiftState(now);console.log('actual event',id,action,now.history.length);
 await writeFile(out+'/ledger-progress.json',JSON.stringify(now,null,2));return now;
}
async function simple(id,action){const before=await saveNow();await openTarget(id,action);await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:8000});return verifyEvent(id,action,before);}
async function objectAction(id,action,steps){
 const before=await saveNow();await openTarget(id,action);await shot(action+'-object');
 for(const [verb,field] of steps)await p.locator('[data-object-verb="'+verb+'"][data-object-field="'+field+'"]').click();
 await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:8000});return verifyEvent(id,action,before);
}
async function scene(kind){
 await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&['playing','complete'].includes(document.body.dataset.shiftSceneState),kind,{timeout:18000});
 const before=await pose(),save=await saveNow();await p.waitForFunction(kind=>document.body.dataset.shiftSceneId==='shift-consequence-'+kind&&document.body.dataset.shiftSceneState==='complete',kind,{timeout:25000});const after=await pose();assert(Math.hypot(...before.slice(0,3).map((v,i)=>v-after[i]))<2);assert.deepEqual(await saveNow(),save);scenes.push({kind,before,after,events:save.history.length});
}
async function serviceEnter(){await walk(0,9.4,12);await crossOpening(0,9.4,11.5);}
async function serviceArt(){await station('01-service-long-axis',11.5,9.4,14,-3.9,0);await walk(11.5,3,12);await station('02-service-equipment',11.5,3,17.9,1.0,0);await station('03-service-opposite',12.2,0,7.3,.5,0);await walk(11.5,-3.9,12);await station('04-service-terminal',14,-3,14,-7.4,0);}
async function servicePhysics(){await grab();const before=await saveNow(),ground=await pose(),jump=[],lightStates=[];await p.waitForFunction(()=>document.body.dataset.shiftR14Lighting==='service',{},{timeout:10000});await p.keyboard.down('Space');try{for(let i=0;i<8;i++){await p.waitForTimeout(95);const q=await p.evaluate(()=>({pose:document.body.dataset.nativePose.split(',').map(Number),lighting:document.body.dataset.shiftR14Lighting}));jump.push(q.pose);lightStates.push(q.lighting)}}finally{await p.keyboard.up('Space')};await p.waitForTimeout(1250);const landed=await pose();assert(Math.max(...jump.map(q=>q[2]))>ground[2]+10&&Math.abs(landed[2]-ground[2])<3);assert(lightStates.every(x=>x==='service'),JSON.stringify(lightStates));await p.keyboard.down('ControlLeft');await p.waitForTimeout(1350);const duck=await pose();await p.keyboard.up('ControlLeft');await p.waitForTimeout(1350);const rise=await pose();assert(duck[5]<ground[5]-8&&Math.abs(rise[5]-ground[5])<3);assert.deepEqual(await saveNow(),before);nativeMotion.push({kind:'actual-service-jump-crouch',ground,jump,landed,duck,rise,lightStates});await writeProgress();}
async function verifyPackedMount(stageName){
 const body=await p.evaluate(()=>({...document.body.dataset}));
 assert.equal(body.materialTransport,'verified-material-transport');assert.equal(Number(body.materialTransportMounted),logicalCount);assert.equal(Number(body.materialTransportMembers),logicalCount);assert.equal(Number(body.materialTransportMountedBytes),logicalBytes);assert.equal(Number(body.materialTransportPacks),shift.length);
 mountReceipts.push({stage:stageName,mounted:Number(body.materialTransportMounted),verified:Number(body.materialTransportMembers),bytes:Number(body.materialTransportMountedBytes),packs:Number(body.materialTransportPacks),expected:logicalCount});
}
async function receipts(){
 await Promise.all(requestWork);for(const [path,h] of Object.entries(expected))assert(nativeRequests.some(r=>r.path===path&&r.sha256===h&&r.status===200),'missing exact HTTP receipt '+path);
 for(const g of shift)assert(nativeRequests.some(r=>r.path===g.archive&&r.sha256===g.sha256&&r.bytes===g.bytes&&r.status===200),'missing exact physical Shift shard receipt '+g.archive);
 assert(!requestPaths.some(x=>logicalShiftPaths.includes(x)),'removed loose TGA was requested over HTTP');
 assert.deepEqual([...new Set(requestPaths.filter(k=>/^\/xash\/transport\/.+\.zip$/.test(k)))].sort(),shift.map(g=>'/'+g.archive).sort());
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
}
// Actual prior save imported through visible slot UI, then player-controlled movement.
const share='share-personal-ration',keep='keep-personal-ration',actualAction=mode==='share'?share:keep;
const proofRows=[];
async function importVisible(file){
 const raw=await readFile(file),seed=JSON.parse(raw).save;assert(!shiftState(seed).finished);
 await p.goto(base);await p.getByRole('link',{name:'Начать смену VII',exact:true}).click();
 const url=new URL(p.url());url.searchParams.set('presentation','1');url.searchParams.set('slots','1');url.searchParams.set('slot','2');assert(!url.searchParams.has('debug')&&!url.searchParams.has('npcProbe'));await p.goto(url.href);
 await p.getByRole('button',{name:'Сохранения · слот 2',exact:true}).click();const dlg=p.getByRole('dialog',{name:'Слоты сохранений'});await dlg.getByRole('button',{name:'Слот 2 · Пусто',exact:true}).waitFor();await dlg.locator('input[type=file]').setInputFiles(file);await dlg.getByRole('button',{name:'Подтвердить действие',exact:true}).waitFor();await Promise.all([p.waitForEvent('framenavigated',{predicate:f=>f===p.mainFrame(),timeout:30000}),dlg.getByRole('button',{name:'Подтвердить действие',exact:true}).click()]);await p.waitForLoadState('domcontentloaded');await p.locator('#demo').waitFor();assert.deepEqual(await saveNow(),seed);await shot('actual-visible-save-import');return {seed,sha:createHash('sha256').update(raw).digest('hex')};
}
async function boot(name,expectedSave){
 await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:240000});await verifyPackedMount(name);assert.deepEqual(await saveNow(),expectedSave);
 assert.equal(await p.locator('body').getAttribute('data-hive-map'),'hive_shift_vii_art');
 await p.waitForFunction(f=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+f),stage.newIvo.split('/').at(-1),{timeout:30000});await p.waitForFunction(()=>document.body.dataset.shiftR14KitCount==='3'&&document.body.dataset.shiftR19RecordsCount==='3'&&document.body.dataset.authorityScatter==='verified-native',{},{timeout:30000});
}
async function enterRation(){
 await walk(-3.2,2);await walk(-3.2,-2);await walk(0,-6);await walk(0,-10);await walk(-4,-13.3);
}
async function returnPlaza(){
 await walk(0,-10);await walk(0,-6);await walk(-3.2,-2);await walk(-3.2,2);await walk(-3.2,7.5);await walk(-3.6,9.2);await face(-4.8,9);
}
async function openChoice(){
 for(let i=0;i<4;i++){await approachActor('worker');await p.keyboard.press('e',{delay:70});if(await p.locator('[data-shift-action="'+share+'"]').count())break;}
 await p.locator('[data-shift-action="'+share+'"]').waitFor({timeout:10000});await p.locator('[data-shift-action="'+keep+'"]').waitFor({timeout:10000});
 assert(await p.locator('.shift-action-dialog').evaluate(n=>n.open));
}
async function startObserve(){
 await p.evaluate(()=>{
  if(window.__r23Timer)clearInterval(window.__r23Timer);window.__r23Rows=[];
  const sample=()=>{const tail=document.querySelector('#log').textContent.slice(-50000),lines=[...tail.matchAll(/HIVE_ACTOR_SEQUENCE 1 (\d+)/g)],a=JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]').find(x=>x.id==='worker');if(a)window.__r23Rows.push({ms:performance.now(),mode:document.body.dataset.shiftR15SpeechWorker,sequence:lines.at(-1)?Number(lines.at(-1)[1]):null,actor:a,toast:document.querySelector('.shift-quick-toast')?.hidden===false?document.querySelector('.shift-quick-toast').textContent:null,events:Number(document.body.dataset.shiftEventCount)});};
  sample();window.__r23Timer=setInterval(sample,90);
 });
}
async function collectObserve(){return p.evaluate(()=>{clearInterval(window.__r23Timer);return window.__r23Rows;});}
async function choose(){
 const before=await saveNow();await openChoice();await shot('actual-legal-personal-ration-dialogue');
 assert.deepEqual(await saveNow(),before);await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:10000});assert.deepEqual(await saveNow(),before);
 await openChoice();await startObserve();await p.locator('[data-shift-action="'+actualAction+'"]').click();
 await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open&&document.querySelector('.shift-quick-toast')?.hidden===false,{},{timeout:15000});
 const after=await verifyEvent('worker',actualAction,before);assert(after.history.at(-1).observation.gateOpen&&after.history.at(-1).observation.witnesses.some(x=>x.id==='worker'));
 const s=shiftState(after),prior=shiftState(before);assert.deepEqual(s.progress,prior.progress);assert.deepEqual(s.projection,prior.projection);assert.deepEqual(s.facts,prior.facts);assert.deepEqual(s.items,prior.items);assert.deepEqual(s.rationAllocation,{issued:1,retained:mode==='share'?.5:1,transferredToIvo:mode==='share'?.5:0});
 await p.waitForFunction(()=>window.__r23Rows.some(x=>x.sequence===11&&x.mode==='single-captured-gesture'&&x.toast),{},{timeout:22000});
 await shot('actual-ivo-immediate-reply');await p.waitForFunction(()=>window.__r23Rows.some(x=>x.sequence===0&&x.mode==='listening'&&x.toast),{},{timeout:22000});
 await p.waitForFunction(()=>document.querySelector('.shift-quick-toast').hidden,{},{timeout:30000});
 if(mode==='share'){
  // Step clear of the optional lane and keep native view on Ivo.
  await grab();const q=await pose();if(Math.hypot(q[0]/36+4,-q[1]/36-11.4)<1.3)await walk(-2.2,10.5);
  await p.waitForFunction(()=>window.__r23Rows.some(x=>x.actor.state==='walk'&&x.sequence===1&&x.actor.speed>.3),{},{timeout:30000});
  await p.waitForFunction(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot).some(a=>a.id==='worker'&&a.node==='west-personal-wait'&&a.state==='helped-but-denied'&&!a.next),{},{timeout:45000});
  await face(-4,11.4);await shot('actual-ivo-walked-to-side');
 }else{
  await p.waitForFunction(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot).some(a=>a.id==='worker'&&a.node==='worker'&&a.state==='waiting-denied'&&!a.next),{},{timeout:30000});await shot('actual-ivo-remains-in-queue');
 }
 const rows=await collectObserve(),at=rows.findIndex(x=>x.toast&&x.events===after.history.length);assert(at>=0);
 const post=rows.slice(at),gesture=post.find(x=>x.sequence===11&&x.mode==='single-captured-gesture'),quiet=post.find(x=>x.ms>gesture?.ms&&x.sequence===0&&x.mode==='listening');assert(gesture&&quiet);
 if(mode==='share'){const walkRows=post.filter(x=>x.sequence===1&&x.actor.speed>.3);assert(walkRows.length>=2);assert(post.some(x=>x.actor.node==='west-personal-wait'&&x.actor.state==='helped-but-denied'));assert(walkRows.every(x=>x.actor.y===0));}
 else assert(!post.some(x=>x.actor.node==='west-personal-wait'||x.actor.state==='helped-but-denied'));
 assert.deepEqual(await saveNow(),after);await writeFile(out+'/actual-consequence-observer.json',JSON.stringify({mode,rows,gesture,quiet,allocation:s.rationAllocation},null,2));
 await grab();await p.keyboard.press('i',{delay:70});const journal=p.locator('.shift-action-dialog');await journal.locator('.arrival-dialog-text').waitFor();assert((await journal.textContent()).includes(mode==='share'?'половина передана Иво':'весь сохранён у вас'));await shot('actual-journal-allocation');await p.keyboard.press('Escape');assert.deepEqual(await saveNow(),after);return after;
}
try{
 const imported=await importVisible(process.env.R23_IMPORT);const seed=imported.seed;
 assert.deepEqual(seed.history.map(e=>e.action),['accept','service-access','record-signal','print-counter-copy','legal','ration']);assert.equal(imported.sha,JSON.parse(await readFile(process.env.R23_IMPORT_PROOF)).importSha256);
 await boot('normal-import-native-FS',seed);await grab();await shot('normal-first-person-spawn');
 await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true'&&document.body.dataset.shiftRationMode==='legal_paid',{},{timeout:20000});await walk(0,12);await walk(-2.5,11.5);await face(-4.8,9);
 await p.waitForFunction(()=>{const a=JSON.parse(document.body.dataset.shiftNpcSnapshot).find(x=>x.id==='worker'),q=[...document.querySelector('#log').textContent.slice(-50000).matchAll(/HIVE_ACTOR_SEQUENCE 1 (\d+)/g)];return a.node==='worker'&&a.state==='waiting-denied'&&a.speed===0&&q.at(-1)?.[1]==='0';},{},{timeout:20000});
 const fullPose=await pose(),fullView=p.viewportSize();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(300);await shot('actual-ivo-idle-full-body-1280');await p.setViewportSize(fullView);const fullAfter=await pose();assert(Math.hypot(...fullPose.slice(0,3).map((v,i)=>v-fullAfter[i]))<3);nativeMotion.push({kind:'ordinary-native-idle-full-body',pose:fullPose,actor:(await snapshot()).find(x=>x.id==='worker'),nativeSequence:0});
 await walk(-3.6,9.2);await face(-4.8,9);await approachActor('worker');await face(-4.8,9);await p.waitForTimeout(200);
 const oldView=p.viewportSize();const idlePose=await pose();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(300);await shot('actual-ivo-idle-1280');await p.setViewportSize(oldView);const idleAfter=await pose();assert(Math.hypot(...idlePose.slice(0,3).map((x,i)=>x-idleAfter[i]))<3);nativeMotion.push({kind:'ordinary-ivo-idle-1280',pose:idleAfter});await grab();
 const chosen=await choose();await receipts();
 await p.reload();await boot('normal-reloaded-native-FS',chosen);await p.waitForFunction(()=>document.body.dataset.shiftGateNative==='true'&&document.body.dataset.shiftRationMode==='legal_paid',{},{timeout:20000});
 if(mode==='share')await p.waitForFunction(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot).some(a=>a.id==='worker'&&a.node==='west-personal-wait'&&a.state==='helped-but-denied'&&!a.next),{},{timeout:30000});
 else await p.waitForFunction(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot).some(a=>a.id==='worker'&&a.node==='worker'&&a.state==='waiting-denied'&&!a.next),{},{timeout:30000});
 const restored=await saveNow();assert.deepEqual(restored,chosen);nativeMotion.push({kind:'normal-reload-native-Ivo-side',actor:(await snapshot()).find(x=>x.id==='worker')});await grab();await shot('actual-normal-restored-spawn');
 await p.keyboard.press('i',{delay:70});await p.locator('.shift-action-dialog .arrival-dialog-text').waitFor();assert((await p.locator('.shift-action-dialog .arrival-dialog-text').textContent()).includes('половина передана Иво'));await shot('actual-restored-journal');await p.keyboard.press('Escape');assert.deepEqual(await saveNow(),chosen);
 const final=await saveNow();assert.deepEqual(final,restored);await receipts();
 await writeFile(out+'/audit.json',JSON.stringify({status:'actual-r25-exact-Ivo-relaxed-idle-talk-walk-share-reload',importedSha:imported.sha,importedHistory:seed.history,chosen,restored,final,allocation:shiftState(final).rationAllocation,model:stage.newIvo,modelSha:stage.newIvoSha,castManifestSha:stage.castManifest,nativeMotion,nativeRequests,mountReceipts,scenes,errors,external,sockets,normalUrl:p.url(),nativeMapSha256:bspSha},null,2));
}catch(e){await shot('audit-failure').catch(()=>{});await writeFile(out+'/audit-failure.json',JSON.stringify({error:String(e),mode,nativeMotion,nativeRequests,mountReceipts,pose:await pose().catch(()=>null),save:await saveNow().catch(()=>null),errors,external,sockets,log:((await p.locator('#log').textContent().catch(()=>''))||'').slice(-20000),actor:await snapshot().catch(()=>null),observer:await p.evaluate(()=>window.__r23Rows||[]).catch(()=>[])},null,2));throw e;}finally{await b.close();}
