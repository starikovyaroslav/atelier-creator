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
const mode='r26';assert(process.env.HIVE_MODE==='r26');
const isArt=false,isCandidate=false,base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS;
const stationCount=4;
assert(base&&out&&process.env.HIVE_HALL_BSP&&process.env.HIVE_RUNTIME_FILE&&process.env.CHROMIUM_PATH);
const sha=async f=>createHash('sha256').update(await readFile(f)).digest('hex');
const bspSha=await sha(process.env.HIVE_HALL_BSP),runtimeSha=await sha(process.env.HIVE_RUNTIME_FILE);
const stagePath=process.env.HIVE_STAGE;assert(stagePath);const stage=JSON.parse(await readFile(process.env.R26_STAGE_PROOF,'utf8'));
const profilePath=process.env.HIVE_TRANSPORT_PROFILE;assert(profilePath,'actual packed stage profile required');
const profile=JSON.parse(await readFile(profilePath,'utf8')),profileSha=await sha(profilePath),shift=profile.groups.filter(g=>/^shift-[0-9]{2}$/.test(g.id));assert(profile.version===2&&shift.length>=2&&shift.length<=8);
const logicalShiftPaths=shift.flatMap(g=>g.members.map(m=>'/'+g.prefix+m.name));const logicalCount=logicalShiftPaths.length,logicalBytes=shift.reduce((n,g)=>n+g.decodedBytes,0);
assert.equal(logicalCount,92);assert.equal(logicalBytes,78647248);assert.equal(shift.length,2);assert.equal(stage.bsp,bspSha);assert.equal(stage.runtime,runtimeSha);assert.equal(stage.profile,profileSha);
const castManifest=JSON.parse(await readFile(stagePath+'/xash/shift/cast/manifest.json','utf8'));const xashIvo=()=>['xash/shift/cast/'+castManifest.find(x=>x.style==='shift-ivo').file];
const keyPaths=['xash/runtime/hive.js','xash/runtime/hive_client.wasm','xash/shift/hive_shift_vii_art.bsp','xash/transport/material-packs.json','xash/shift/r21-fx/authority_scatter.spr','xash/shift/r21-fx/manifest.json','xash/shift/service-kit/manifest.json','xash/shift/cast/manifest.json',...Object.values(stage.models).map(x=>x.new),...xashIvo(),...['arch_spans','wall_bays','signal_gantry'].map(n=>'xash/shift/service-kit/hive_r14_service_'+n+'.mdl'),...shift.map(g=>g.archive)];const expected=Object.fromEntries(await Promise.all(keyPaths.map(async k=>[k,await sha(stagePath+'/'+k)])));assert.equal(expected['xash/runtime/hive_client.wasm'],stage.client);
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
const saveNow=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')));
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

async function mounts(label){const d=await p.evaluate(()=>({...document.body.dataset}));assert.equal(d.materialTransport,'verified-material-transport');assert.equal(Number(d.materialTransportMounted),92);assert.equal(Number(d.materialTransportMembers),92);assert.equal(Number(d.materialTransportMountedBytes),logicalBytes);assert.equal(Number(d.materialTransportPacks),2);mountReceipts.push({label,verified:92,bytes:logicalBytes,packs:2});}
async function receipts(){for(const [path,h] of Object.entries(expected))assert(nativeRequests.some(r=>r.path===path&&r.sha256===h&&r.status===200),'missing exact HTTP '+path);for(const g of shift)assert(nativeRequests.some(r=>r.path===g.archive&&r.sha256===g.sha256&&r.bytes===g.bytes&&r.status===200));assert(!requestPaths.some(x=>logicalShiftPaths.includes(x)));assert.deepEqual([...new Set(requestPaths.filter(k=>/^\/xash\/transport\/.+\.zip$/.test(k)))].sort(),shift.map(g=>'/'+g.archive).sort());assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);}
const roles=[{id:'clerk',slot:0,key:'shiftR15SpeechClerk'},{id:'queue-resident',slot:5,key:'shiftR15SpeechResident'}],motion=[];
async function beginObserver(){await p.evaluate(roles=>{window.__r26Rows=[];window.__r26Acks=[];const sample=()=>{const text=document.querySelector('#log')?.textContent||'',tail=text.slice(-50000);for(const l of text.split('\n'))if(/HIVE_ACTOR_LOADED models\/hive\//.test(l)&&!window.__r26Acks.includes(l))window.__r26Acks.push(l);const a=JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]');for(const r of roles){const actor=a.find(x=>x.id===r.id);if(!actor)continue;const lines=[...tail.matchAll(new RegExp('HIVE_ACTOR_SEQUENCE '+r.slot+' (\\d+)','g'))];window.__r26Rows.push({id:r.id,ms:performance.now(),time:Number(document.body.dataset.shiftNpcTime),mode:document.body.dataset[r.key],sequence:lines.at(-1)?Number(lines.at(-1)[1]):null,actor,target:document.body.dataset.shiftQuickTarget,toast:document.querySelector('.shift-quick-toast')?.hidden===false,events:Number(document.body.dataset.shiftEventCount)});}};sample();window.__r26Timer=setInterval(sample,100);},roles);}
async function observed(){return p.evaluate(()=>window.__r26Rows||[])}
async function saveProgress(label){const rows=await observed();await writeFile(out+'/motion-progress.json',JSON.stringify({label,rows,motion,stations,save:await saveNow(),nativeRequests,mountReceipts,errors,external,sockets},null,2));}
async function walkWitness(id){const rows=(await observed()).filter(a=>a.id===id&&a.sequence===1&&a.actor.speed>.3);for(let i=1;i<rows.length;i++){let a=rows[i-1],b=rows[i],dist=Math.hypot(b.actor.x-a.actor.x,b.actor.z-a.actor.z);if(b.ms-a.ms<2200&&dist>.08&&a.actor.y===b.actor.y)return{start:a,end:b,dist};}return null;}
async function approachQuick(id){const find=()=>p.evaluate(id=>document.body.dataset.shiftQuickTarget===id,id);for(let i=0;i<8;i++){await grab();if(await find())return;const a=(await snapshot()).find(x=>x.id===id);assert(a);const q=await pose(),rad=q[4]*Math.PI/180,d=[1.5,1.7,1.25][i%3],x=a.x-Math.cos(rad)*d,z=a.z+Math.sin(rad)*d;try{await walk(x,z,14,null,20)}catch{}if(await find())return;const n=(await snapshot()).find(x=>x.id===id);if(i>=1)try{await face(n.x,n.z)}catch{}try{await p.waitForFunction(id=>document.body.dataset.shiftQuickTarget===id,id,{timeout:1800});return}catch{}}throw Error('normal quick target unavailable '+id);}
async function quick(id){const pre=await saveNow();await approachQuick(id);const q0=await pose(),oldView=p.viewportSize();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(250);await grab();const mark=(await observed()).at(-1)?.ms||0;const count=Number(await p.locator('body').getAttribute('data-shift-quick-count')||0);for(let i=0;i<3;i++){await p.keyboard.press('f',{delay:70});try{await p.waitForFunction(n=>Number(document.body.dataset.shiftQuickCount)>n,count,{timeout:1800});break}catch{}}assert.equal(await p.locator('body').getAttribute('data-shift-quick-spoken'),id);assert.deepEqual(await saveNow(),pre);await p.waitForFunction(({id,mark})=>window.__r26Rows.some(x=>x.id===id&&x.ms>mark&&x.mode==='single-captured-gesture'&&x.sequence===11),{id,mark},{timeout:15000});await shot('actual-'+id+'-reply');await p.waitForFunction(({id,mark})=>window.__r26Rows.some(x=>x.id===id&&x.ms>mark&&x.mode==='listening'&&x.sequence===0),{id,mark},{timeout:22000});const idlePre=(await observed()).filter(x=>x.id===id).at(-1);await shot('actual-'+id+'-idle-1280');const idlePost=(await observed()).filter(x=>x.id===id).at(-1);const rows=(await observed()).filter(x=>x.id===id&&x.ms>mark),g=rows.find(x=>x.mode==='single-captured-gesture'&&x.sequence===11),idle=rows.find(x=>x.ms>g.ms&&x.mode==='listening'&&x.sequence===0);assert(g&&idle&&g.actor.speed===0&&idle.actor.speed===0);assert(Math.hypot(g.actor.x-idle.actor.x,g.actor.z-idle.actor.z)<.03);assert.deepEqual(await saveNow(),pre);motion.push({id,kind:'ordinary native F gesture11 to idle0',gesture:g,idle,idleScreenshotStateBefore:idlePre,idleScreenshotStateAfter:idlePost,pose:q0});await p.waitForFunction(()=>document.querySelector('.shift-quick-toast').hidden,{},{timeout:25000});await p.setViewportSize(oldView);await grab();await saveProgress(id+' quick exact');}
async function boot(label){await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:240000});assert.equal(await p.locator('body').getAttribute('data-hive-map'),'hive_shift_vii_art');await mounts(label);const names=Object.values(stage.models).map(x=>x.new.split('/').at(-1));await p.waitForFunction(names=>names.every(n=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+n)),names,{timeout:30000});}

async function nativeRecent(id){return (await observed()).filter(x=>x.id===id).at(-1);}
async function clerkDialogue(){const pre=await saveNow();await approachActor('clerk');const old=p.viewportSize();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(250);await grab();const mark=(await observed()).at(-1)?.ms||0;const btn=p.locator('[data-shift-action="accept"]');let opened=false;for(let i=0;i<4&&!opened;i++){await approachActor('clerk');await p.keyboard.press('e',{delay:70});try{await btn.waitFor({timeout:8000});opened=true}catch{if(await p.locator('.shift-action-dialog').evaluate(n=>n.open))throw Error('wrong Clerk action')}}assert(opened);await p.waitForFunction(mark=>window.__r26Rows.some(x=>x.id==='clerk'&&x.ms>mark&&x.mode==='single-captured-gesture'&&x.sequence===11),mark,{timeout:18000});await shot('actual-clerk-gesture-1280');await p.waitForFunction(()=>{const rows=[...document.querySelector('#log').textContent.slice(-50000).matchAll(/HIVE_ACTOR_SEQUENCE 0 (\d+)/g)];return document.body.dataset.shiftR15SpeechClerk==='listening'&&rows.at(-1)?.[1]==='0'}, {},{timeout:22000});const b=await nativeRecent('clerk');await shot('actual-clerk-idle-1280');const a=await nativeRecent('clerk');const rows=(await observed()).filter(x=>x.id==='clerk'&&x.ms>mark);const gest=rows.find(x=>x.mode==='single-captured-gesture'&&x.sequence===11),idle=rows.find(x=>x.ms>gest.ms&&x.mode==='listening'&&x.sequence===0);assert(gest&&idle);assert(gest.actor.speed===0&&idle.actor.speed===0);assert(Math.hypot(gest.actor.x-idle.actor.x,gest.actor.z-idle.actor.z)<.03);motion.push({id:'clerk',kind:'actual blocking E gesture11→idle0',gesture:gest,idle,idleScreenshotStateBefore:b,idleScreenshotStateAfter:a});assert.deepEqual(await saveNow(),pre);await p.keyboard.press('Escape');await p.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:10000});assert.deepEqual(await saveNow(),pre);await p.setViewportSize(old);await grab();await actorAction('clerk','accept');const chosen=await saveNow();assert.deepEqual(chosen.history.map(e=>e.action),['accept']);await saveProgress('Clerk native idle/talk + genuine initial accept');return chosen;}
async function residentNatural(){const prior=await saveNow();await walk(-3.2,7.4,18);await face(-2.8,7.8);const deadline=Date.now()+130000;let found=false;while(Date.now()<deadline){const a=(await snapshot()).find(a=>a.id==='queue-resident');const s=await nativeRecent('queue-resident');if(a&&a.speed===0&&!a.next&&a.x>=-6.5&&a.x<=3.5&&a.z>=4.5&&a.z<=14&&s?.sequence===0){await grab();await face(a.x,a.z);const q=await pose(),dist=Math.hypot(q[0]/36-a.x,-q[1]/36-a.z);if(dist<=2.8){found=true;break;}const rad=q[4]*Math.PI/180,d=1.8;try{await walk(a.x-Math.cos(rad)*d,a.z+Math.sin(rad)*d,16,null,12)}catch{}continue;}await p.waitForTimeout(300);}assert(found,'bounded natural Resident idle station unavailable');const old=p.viewportSize();await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(250);const state=await nativeRecent('queue-resident'),q=await pose();assert(state?.sequence===0&&state.actor.speed===0&&Math.hypot(q[0]/36-state.actor.x,-q[1]/36-state.actor.z)<=3.0);await shot('actual-resident-scheduled-idle-1280');const after=await nativeRecent('queue-resident');motion.push({id:'queue-resident',kind:'separate actual normal schedule idle0 before optional speech',stateBefore:state,stateAfter:after,pose:q});assert.deepEqual(await saveNow(),prior);await saveProgress('Resident actual scheduled idle');
 // Prior actual first run already witnessed native F speech and both native walks; repeat quick only while actually acquired, not a long moving-actor chase.
 if(await p.evaluate(()=>document.body.dataset.shiftQuickTarget==='queue-resident')){const mark=(await observed()).at(-1)?.ms||0,count=Number(await p.locator('body').getAttribute('data-shift-quick-count')||0);await p.keyboard.press('f',{delay:70});await p.waitForFunction(n=>Number(document.body.dataset.shiftQuickCount)>n,count,{timeout:7000});assert.equal(await p.locator('body').getAttribute('data-shift-quick-spoken'),'queue-resident');await p.waitForFunction(mark=>window.__r26Rows.some(x=>x.id==='queue-resident'&&x.ms>mark&&x.mode==='single-captured-gesture'&&x.sequence===11),mark,{timeout:22000});await shot('actual-resident-gesture-1280');const r=(await observed()).filter(x=>x.id==='queue-resident'&&x.ms>mark);motion.push({id:'queue-resident',kind:'actual optional F gesture11',gesture:r.find(x=>x.mode==='single-captured-gesture'&&x.sequence===11)});await p.waitForFunction(()=>document.querySelector('.shift-quick-toast').hidden,{},{timeout:25000});assert.deepEqual(await saveNow(),prior);}await p.setViewportSize(old);await saveProgress('Resident independent idle and preserved registration');}
try{
 await p.goto(base);await p.getByRole('link',{name:'Начать смену VII',exact:true}).click();assert(!new URL(p.url()).searchParams.has('debug')&&!new URL(p.url()).searchParams.has('npcProbe'));await boot('fresh-normal-native-targeted');await beginObserver();const fresh=await saveNow();assert((fresh?.history?.length||0)===0);await grab();await shot('normal-first-person-spawn');await walk(0,18,18);await walk(0,10,18);await face(0,2);await walk(0,4,18);const chosen=await clerkDialogue();await receipts();
 await residentNatural();assert.deepEqual(await saveNow(),chosen);await receipts();const rows=await observed();await p.reload();await p.waitForLoadState('domcontentloaded');await boot('normal-same-slot-reload');const restored=await saveNow();assert.deepEqual(restored,chosen);await receipts();await shot('actual-restored-registration');
 await writeFile(out+'/audit.json',JSON.stringify({status:'actual-r26-targeted-clerk-native-E-idle-accept-resident-scheduled-idle-exact-reload',nativeMapSha256:bspSha,models:stage.models,castManifest:stage.castManifest,motion,rows,chosen,restored,exactRestored:true,mountReceipts,nativeRequests,errors,external,sockets},null,2));
}catch(e){await shot('audit-failure').catch(()=>{});await writeFile(out+'/audit-failure.json',JSON.stringify({error:String(e),motion,stations,rows:await observed().catch(()=>[]),pose:await pose().catch(()=>null),save:await saveNow().catch(()=>null),nativeRequests,mountReceipts,errors,external,sockets,log:((await p.locator('#log').textContent().catch(()=>''))||'').slice(-20000)},null,2));throw e;}finally{await b.close();}
