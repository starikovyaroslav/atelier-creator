// Full production-atrium story proof in real Xash3D WASM. Native keyboard
// locomotion and world pose samples; no DOM teleport or reward-state writes.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {ARRIVAL_TARGETS as T} from './view/arrival-content.mjs';
const standalone=process.env.HIVE_STANDALONE==='1',external=[],skillRoute=process.env.HIVE_SKILL_ROUTE;
const skillOrigin={technique:'mechanic',communication:'courier',observation:'scavenger',protocol:'clerk'};
const fixture=standalone?null:await readFile(process.env.HIVE_UPLINK_FIXTURE);
if(fixture)assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const approach=process.env.HIVE_ARRIVAL_APPROACH||'legal';const rationRequired=process.env.HIVE_RATION_REQUIRED!=='0';
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18771/';
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/arrival-'+approach;
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await browser.newPage({viewport:{width:720,height:480}}),errors=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
if(standalone)await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
else await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
const pose=async()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const stage=()=>p.locator('body').getAttribute('data-arrival-stage');
async function ready(expected){
 await p.waitForFunction(v=>document.body.dataset.arrivalReady==='true'&&document.body.dataset.arrivalStage===v&&document.body.dataset.nativePose,expected,{timeout:120000});
 assert.equal(await p.locator('#error').textContent(),'');assert.equal(await p.locator('body').getAttribute('data-arrival-actors'),'9');
 await grab();
}
async function grab(){
 if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
}
async function walkTo(x,y,tolerance=24){
 await grab();
 for(let i=0;i<100;i++){
  const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;
  if(Math.hypot(dx,dy)<tolerance)return;
  if(i%20===19)console.log('WALK_PROGRESS',i,[px,py],{x,y});
  const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a);
  const keys=[];if(Math.abs(fore)>tolerance*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tolerance*.45)keys.push(right>0?'d':'a');
  for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(420,Math.max(75,Math.hypot(dx,dy)*1.5)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);
 }
 throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));
}
async function face(id){
 const t=T[id];
 for(let i=0;i<30;i++){
  const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-t.z*36-y,t.x*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;
  if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);
 }
 await p.waitForFunction(id=>document.body.dataset.arrivalTarget===id,id,{timeout:15000});
}
async function talk(id,button){
 const t=T[id];await walkTo(t.x*36,-(t.z+1.7)*36,18);await face(id);
 // Software renderer/input may miss a short key event under frame stalls.
 const dialog=p.locator('.arrival-dialog-layer:not([hidden])');
 for(let attempt=0;attempt<4;attempt++){await p.keyboard.press('e',{delay:65});if(await dialog.waitFor({timeout:1800}).then(()=>true,()=>false))break;}
 await dialog.waitFor({timeout:30000});
 console.log('INTERACTION',id,await p.locator('.arrival-dialog-title').textContent(),await pose());
 if(button){const before=await pose();await p.getByRole('button',{name:new RegExp(button)}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();await p.waitForTimeout(250);const after=await pose();const d=(a,b)=>Math.abs(((a-b+540)%360)-180);assert(d(before[3],after[3])<1.2&&d(before[4],after[4])<1.2,'dialog recapture drift');}
}
try{
 await p.goto(new URL('/xash/?atrium=1&story=1&quality=0.6&debug=1'+(standalone?'':'&standalone=0'),base).href);if(skillRoute){await p.locator('#arrival-origin').selectOption(skillOrigin[skillRoute]);await p.screenshot({path:out+'/background.png'});}await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.arrivalIntro==='playing',{},{timeout:120000});if(approach==='witness'&&await p.locator('.arrival-skip').isVisible())await p.locator('.arrival-skip').click({force:true,timeout:8000}).catch(async e=>{if(await p.locator('body').getAttribute('data-arrival-intro')!=='complete')throw e;});await ready('arrival');assert.equal(await p.locator('body').getAttribute('data-arrival-intro'),'complete');
 if(skillRoute&&skillRoute!=='technique'&&process.env.HIVE_SKILL_EVIDENCE_ONLY==='1'){
  await talk('clerk','Получить временный наряд');
  if(skillRoute==='communication')await talk('worker','Попросить Иво о копии наряда');
  if(skillRoute==='protocol')await talk('clerk','Запросить заверенную копию реестра');
  if(skillRoute==='observation'){
   await talk('terminal',null);await p.getByRole('button',{name:/Осмотреть следы на восковой печати/}).click();
   await p.getByRole('button',{name:'Вчерашняя отозванная печать'}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/дату/);
   await p.getByRole('button',{name:'Сегодняшний наряд VII–17'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();
  }
  const a=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.arrival.v1'))),key={communication:'trust-copy',observation:'observe-seal',protocol:'protocol-copy'}[skillRoute];
  assert.equal(a.version,4);assert.equal(a.player.persona.origin,skillOrigin[skillRoute]);assert.equal(a.progress.skillUses[key],true);assert.equal(a.progress.items.sealEvidence,1);assert.equal(a.progress.items.auditReceipt,undefined);
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
  await p.screenshot({path:out+'/evidence.png',timeout:60000});await writeFile(out+'/report.json',JSON.stringify({skillRoute,origin:a.player.persona.origin,skillUses:a.progress.skillUses,items:a.progress.items,external,errors,sockets},null,2));
  console.log('PASS native skill evidence',skillRoute);await browser.close();process.exit(0);
 }
 const introResult=await p.locator('body').getAttribute('data-arrival-intro-result');
 if(approach==='legal'){
  assert.equal(introResult,'landed','cinematic must wait for actual native docking');
  assert(Number(await p.locator('body').getAttribute('data-arrival-lift-camera-samples'))>2);
 }else assert(['skipped','landed'].includes(introResult));
 await p.waitForFunction(()=>document.body.dataset.arrivalLiftStatus==='landed'&&document.body.dataset.arrivalLiftStarted==='true'&&document.body.dataset.arrivalLiftMoving==='true',{},{timeout:30000});
 const liftDelta=Number(await p.locator('body').getAttribute('data-arrival-lift-delta'));assert(Math.abs(liftDelta-162)<=4);
 console.log('NATIVE_LIFT',introResult,liftDelta,await p.locator('body').getAttribute('data-arrival-lift-samples'));
await p.waitForFunction(()=>/HIVE_ACTOR_LOADED models\/hive/.test(document.querySelector('#log').textContent),{},{timeout:30000});
 await p.waitForFunction(()=>{const a=document.body.dataset.atriumFx?.split(',').map(Number);return document.body.dataset.atriumSteamModel==='1'&&a&&a[0]===1&&a[1]>0&&a[1]<=18&&a[3]<=4;},{},{timeout:30000});
 if(process.env.HIVE_DECOR_REQUIRED!=='0')await p.waitForFunction(()=>document.body.dataset.atriumDecorCount==='10'&&['atrium_banner','atrium_lantern','atrium_carriage'].every(id=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl')),{},{timeout:30000});
 await p.waitForFunction(count=>document.body.dataset.atriumHeroCount===count&&/HIVE_ACTOR_LOADED models\/hive\/atrium_archive_console.mdl/.test(document.querySelector('#log').textContent)&&/HIVE_ACTOR_LOADED models\/hive\/atrium_service_sign.mdl/.test(document.querySelector('#log').textContent),rationRequired?'3':'2',{timeout:30000});

 await p.waitForFunction(()=>/HIVE_NORMAL_LOADED[^\n]*AT_COOL_normal/i.test(document.querySelector('#log').textContent)&&document.querySelector('#log').textContent.includes('HIVE_NORMAL_SHADER_ACTIVE'),{},{timeout:20000});
 const firstCargo=Number(await p.locator('body').getAttribute('data-arrival-cargo-x'));
 await p.waitForFunction(x=>Math.abs(Number(document.body.dataset.arrivalCargoX)-x)>.12,firstCargo,{timeout:15000});
 await p.waitForFunction(()=>/HIVE_ACTOR_SEQUENCE 6 1/.test(document.querySelector('#log').textContent),{},{timeout:20000});
 if(process.env.HIVE_ACTOR_CLOCK_REQUIRED==='1'){
  await p.waitForFunction(()=>new Set([...document.querySelector('#log').textContent.matchAll(/HIVE_ACTOR_CLOCK 6 1 ([0-9.]+)/g)].map(m=>Math.floor(+m[1]/64))).size>=3,{},{timeout:20000});
  console.log('NATIVE_WALK_PHASES',await p.evaluate(()=>[...document.querySelector('#log').textContent.matchAll(/HIVE_ACTOR_CLOCK 6 1 ([0-9.]+)/g)].map(m=>+m[1])));
 }
 await p.screenshot({path:out+'/arrival-entry.png',timeout:60000});
 const angleDelta=(a,b)=>Math.abs(((a-b+540)%360)-180);
 const beforeJournal=await pose();
 await p.keyboard.press('i');await p.locator('.arrival-journal:not([hidden])').waitFor();
 assert.equal(await p.locator('.arrival-map-drawing').getAttribute('data-map-level'),'landing');
 const playerMark=p.locator('[data-map-player]');
 assert(Math.abs(Number(await playerMark.getAttribute('data-native-x'))-beforeJournal[0]/36)<.12);
 assert(Math.abs(Number(await playerMark.getAttribute('data-native-z'))+beforeJournal[1]/36)<.12);
 assert.equal(await p.locator('[data-map-target="clerk"]').count(),1);
 // UI mouse travel is deliberate while unlocked; no camera/pose mutation.
 await p.mouse.move(12,19,{steps:5});await p.mouse.move(680,460,{steps:8});
 await p.getByRole('tab',{name:/Сервисный/}).click();
 assert.equal(await p.locator('.arrival-map-drawing').getAttribute('data-map-level'),'service');
 assert.equal(await p.locator('[data-map-player]').count(),0);
 await p.keyboard.press('ArrowLeft');
 assert.equal(await p.locator('.arrival-map-drawing').getAttribute('data-map-level'),'landing');
 await p.keyboard.press('Tab');assert(await p.evaluate(()=>document.activeElement?.closest('.arrival-dialog')!==null));
 await p.keyboard.press('Tab');assert(await p.evaluate(()=>document.activeElement?.closest('.arrival-dialog')!==null));
 await p.screenshot({path:out+'/journal-map.png',timeout:60000});
 await p.keyboard.press('Escape');await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();
 await p.waitForTimeout(300);
 const afterJournal=await pose();
 assert(angleDelta(afterJournal[4],beforeJournal[4])<1.2&&angleDelta(afterJournal[3],beforeJournal[3])<1.2,'native look drift '+JSON.stringify({beforeJournal,afterJournal}));
 assert(Math.hypot(afterJournal[0]-beforeJournal[0],afterJournal[1]-beforeJournal[1],afterJournal[2]-beforeJournal[2])<2);
 let lookSource='CDP';
 await p.mouse.move(400,240,{steps:5});await p.waitForTimeout(400);
 if(angleDelta((await pose())[4],afterJournal[4])<.5){
  lookSource='synthetic relative mouse event (headless fallback)';
  await p.evaluate(()=>{const e=new MouseEvent('mousemove',{bubbles:true,clientX:400,clientY:240,movementX:35,movementY:0});document.querySelector('canvas').dispatchEvent(e);});await p.waitForTimeout(400);
 }
 assert(angleDelta((await pose())[4],afterJournal[4])>.5,'locked native mouse stopped responding');
 console.log('JOURNAL_LOOK',beforeJournal,afterJournal,lookSource);

 const beforePause=await pose();await p.keyboard.press('Escape');
 await p.locator('.arrival-pause:not([hidden])').waitFor({timeout:20000});
 await p.getByLabel('Без звука').check();assert.equal(await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.campaign.settings.v1')).muted),true);
 await p.getByLabel('Без звука').uncheck();
 await p.getByLabel('Пар, пыль и декоративный свет').uncheck();assert.equal(await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.campaign.settings.v1')).atriumEffects),false);
 await p.waitForFunction(()=>document.body.dataset.atriumFx?.split(',')[0]==='0',{},{timeout:20000});
 await p.getByLabel('Пар, пыль и декоративный свет').check();await p.waitForFunction(()=>{const a=document.body.dataset.atriumFx?.split(',').map(Number);return a&&a[0]===1&&a[1]>0;},{},{timeout:20000});
 await p.getByRole('button',{name:'Вернуться в игру'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();await p.waitForTimeout(250);const afterPause=await pose();assert(angleDelta(afterPause[4],beforePause[4])<1.2&&angleDelta(afterPause[3],beforePause[3])<1.2,'pause caused look drift');
 // Align
 // with the corridor by actual keyboard look, not by writing view state.
 for(let i=0;i<30;i++){
  const yaw=(await pose())[4],delta=((90-yaw+540)%360)-180;if(Math.abs(delta)<2)break;
  const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(85,Math.max(20,Math.abs(delta)*2)));await p.keyboard.up(key);await p.waitForTimeout(140);
 }
 // Opening a menu while holding a movement key must release the native
 // button state, and releasing it over a focused menu must not stick.
 await p.keyboard.down('w');await p.waitForTimeout(170);await p.keyboard.press('i');await p.locator('.arrival-journal:not([hidden])').waitFor();
 await p.keyboard.up('w');await p.waitForTimeout(300);const stopped=await pose();await p.waitForTimeout(350);const still=await pose();
 assert(Math.hypot(still[0]-stopped[0],still[1]-stopped[1])<2,'native locomotion leaked into journal');
 await p.keyboard.press('Escape');await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();
 const resumeFrom=await pose();await p.keyboard.down('w');await p.waitForTimeout(250);await p.keyboard.up('w');await p.waitForTimeout(250);const resumeTo=await pose();
 assert(Math.hypot(resumeTo[0]-resumeFrom[0],resumeTo[1]-resumeFrom[1])>5,'movement key stuck after journal');
 console.log('ARRIVAL_READY',await pose());
 await talk('clerk','Получить временный наряд');assert.equal(await stage(),'investigate');
 const stored=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.arrival.v1')));
 if(skillRoute==='communication')await talk('worker','Попросить Иво о копии наряда');
 else if(skillRoute==='protocol')await talk('clerk','Запросить заверенную копию реестра');
 else if(skillRoute==='observation'){
  await talk('terminal',null);await p.getByRole('button',{name:/Осмотреть следы на восковой печати/}).click();
  await p.getByRole('button',{name:'Вчерашняя отозванная печать'}).click();
  assert.match(await p.locator('.arrival-feedback').textContent(),/дату/);
  await p.getByRole('button',{name:'Сегодняшний наряд VII–17'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();
 }else if(approach==='legal'){await alignYaw(90);await walkTo(-360,-257,14);await talk('terminal','VII–17 / действительна');}else await talk('worker','Записать свидетельство');
 // Before either choice, audit the independent upper service node.
 await talk('clerk',null);assert(await p.getByRole('button',{name:approach==='legal'?'Предъявить подтверждённую печать':'Подтвердить сбой вместе с Иво'}).isDisabled());await p.getByRole('button',{name:'Закрыть'}).click();await grab();
 async function alignYaw(degrees){
  for(let i=0;i<30;i++){const yaw=(await pose())[4],delta=((degrees-yaw+540)%360)-180;if(Math.abs(delta)<2)return;
   const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(85,Math.max(20,Math.abs(delta)*2)));await p.keyboard.up(key);await p.waitForTimeout(140);}
 }
 async function crossOpening(fromX,toX){
  // The railing and posts form a narrow physical throat. Approach its
  // centre then move along only one axis; diagonal key pulses can overshoot
  // at low software frame rates and trap the hull in a rail corner.
  await walkTo(fromX,-324,11);await alignYaw(0);
  const initial=await pose();assert(Math.abs(initial[1]+324)<15,'center queue opening '+JSON.stringify(initial));
  const forward=toX>fromX,key=forward?'w':'s',threshold=forward?toX-10:toX+10;
  console.log('OPENING_START',initial,{toX});
  await p.keyboard.down(key);try{await p.waitForFunction(({forward,threshold})=>{const a=document.body.dataset.labPose.split(',').map(Number);return forward?a[0]>=threshold:a[0]<=threshold;},{forward,threshold},{timeout:25000});}finally{await p.keyboard.up(key);}
  await p.waitForTimeout(140);const end=await pose();assert(Math.abs(end[1]+324)<26,'queue throat lateral drift '+JSON.stringify(end));console.log('OPENING_END',end);
 }
 // Walk through the actual signed queue-side opening rather than
 // backtracking to spawn; the collision/bridge are native BSP.
 await alignYaw(90);await walkTo(-360,-324,20);await alignYaw(0);
 await p.screenshot({path:out+'/service-sign.png',timeout:60000});
 await crossOpening(-360,-202);await walkTo(432,-324,20);await walkTo(432,-180,12);await alignYaw(90);
 await p.keyboard.down('w');try{await p.waitForFunction(()=>+document.body.dataset.labPose.split(',')[2]>298,{},{timeout:45000});}finally{await p.keyboard.up('w');}
 await p.waitForTimeout(200);assert.ok(Math.abs((await pose())[2]-306)<8);await talk('engineer','Проверю архив');assert.equal(await stage(),'investigate');assert.equal(await p.locator('body').getAttribute('data-arrival-audit-ready'),'false');
 // Use the physical console from its front, with an actual native line
 // trace. The mechanic cannot grant the receipt himself.
 await walkTo(432,216,12);await face('archive');await p.keyboard.press('e');
 await p.locator('.arrival-archive:not([hidden])').waitFor({timeout:30000});
 assert.equal(await p.locator('.arrival-archive-table tbody tr').count(),3);
 if(skillRoute==='technique'){
  await p.getByRole('button',{name:/Включить самопроверку узла/}).click();
  await p.getByRole('button',{name:'Реестр 06:14'}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Сопоставьте/);
  await p.getByRole('button',{name:'Локальный счётчик 06:03'}).click();
  await p.getByRole('button',{name:'Прибытие рабочего'}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Сопоставьте/);
  await p.screenshot({path:out+'/archive-ledger.png',timeout:60000});
  await p.getByRole('button',{name:'Передача в реестр'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});
  assert.equal((await stored()).progress.skillUses['tech-audit'],true);
 }else{
 assert.match(await p.locator('.arrival-archive-status').textContent(),/1\/3/);
 await p.getByRole('button',{name:'06:14 · Приём пакета'}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/прибытие/);
 await p.getByRole('button',{name:'06:03 · Отметка счётчика'}).click();assert.match(await p.locator('.arrival-archive-status').textContent(),/2\/3/);
 await p.getByRole('button',{name:'Опоздание',exact:true}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/06:05/);
 await p.getByRole('button',{name:'Вовремя · до 06:05'}).click();assert.match(await p.locator('.arrival-archive-status').textContent(),/3\/3/);
 assert.equal(await p.locator('body').getAttribute('data-arrival-audit-ready'),'false');
 await p.screenshot({path:out+'/archive-ledger.png',timeout:60000});
 await p.getByRole('button',{name:'Задержка передачи · 11 минут'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});
 }
 assert.equal(await p.locator('body').getAttribute('data-arrival-audit-ready'),'true');
 await p.waitForFunction(()=>document.body.dataset.arrivalAudioSources==='5',{},{timeout:20000});
 await p.screenshot({path:out+'/upper-audit.png',timeout:60000});
 await grab();await p.keyboard.press('i');await p.locator('.arrival-journal:not([hidden])').waitFor();
 assert.equal(await p.locator('.arrival-map-drawing').getAttribute('data-map-level'),'service');
 assert(Math.abs(Number(await p.locator('[data-map-player]').getAttribute('data-native-y'))-7.5)<.2);
 await p.getByRole('tab',{name:/Посадочный/}).click();assert.equal(await p.locator('[data-map-target="clerk"]').count(),1);
 await p.screenshot({path:out+'/upper-journal.png',timeout:60000});
 await p.keyboard.press('Escape');await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});
 await grab();await alignYaw(0);await p.screenshot({path:out+'/archive-console.png',timeout:60000});
 // The hero model is not a walk-through overlay: the authored BSP
 // pedestal actually stops the standing hull at the cabinet front.
 await walkTo(432,216,12);await alignYaw(0);const heroBefore=await pose();
 await p.keyboard.down('w');await p.waitForTimeout(1400);await p.keyboard.up('w');await p.waitForTimeout(180);
 const heroAfter=await pose();assert(heroAfter[0]>heroBefore[0]+8&&heroAfter[0]<14.15*36-7,'cabinet foundation '+JSON.stringify({heroBefore,heroAfter}));
 assert(Math.abs(heroAfter[2]-306)<8);console.log('HERO_COLLISION',heroBefore,heroAfter);
 await walkTo(432,216,14);await alignYaw(90);

 // Come back using the same native stair and route (no teleport).
 await grab();await alignYaw(90);
 // Centre the standing hull on the narrow stair before descending. Using
 // simultaneous lateral/forward keys on the tread edge can pin the hull
 // against a riser; the player should walk straight down the stairs.
 await walkTo(432,150,9);await walkTo(432,83,9);await alignYaw(90);
 console.log('DESCENT_START',await pose());
 await p.keyboard.down('s');try{await p.waitForFunction(()=>{const a=document.body.dataset.labPose.split(',').map(Number);return a[1]<-169&&a[2]<205;},{},{timeout:45000});}finally{await p.keyboard.up('s');}
 await p.waitForTimeout(200);assert.ok(Math.abs((await pose())[2]-198)<8);
 console.log('DESCENT_DONE',await pose());await walkTo(432,-180,20);
 await walkTo(432,-324,20);await crossOpening(-202,-360);
 await talk('clerk',approach==='legal'?'Предъявить подтверждённую печать':'Подтвердить сбой вместе с Иво');
 await p.waitForFunction(()=>document.body.dataset.arrivalStage==='permit'&&document.body.dataset.arrivalGateNative==='true',{},{timeout:30000});
 assert.equal(await p.locator('body').getAttribute('data-arrival-decision'),approach);
 if(skillRoute==='technique'){
  await p.keyboard.press('i');await p.locator('.arrival-persona summary').click();
  assert.match(await p.locator('.arrival-persona summary').textContent(),/1 очк/);
  await p.getByRole('button',{name:'Улучшить Коммуникация'}).click();
  const a=await stored();assert.equal(a.player.persona.levels.communication,2);assert.equal(await p.locator('body').getAttribute('data-arrival-skill-points'),'0');
  await p.screenshot({path:out+'/trained.png',timeout:60000});
  await p.keyboard.press('Escape');await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();
 }
 if(approach==='witness'){
  await p.waitForFunction(()=>{const z=Number(document.body.dataset.arrivalWorkerZ);return z<10.4&&z>-6.3&&document.body.dataset.arrivalWorkerGesture==='1';},{},{timeout:15000});
  const first=Number(await p.locator('body').getAttribute('data-arrival-worker-z'));console.log('WITNESS_WALK_START',first);
  await p.waitForFunction(z=>Number(document.body.dataset.arrivalWorkerZ)<z-.5,first,{timeout:15000});
  await p.waitForFunction(()=>/HIVE_ACTOR_SEQUENCE 1 1/.test(document.querySelector('#log').textContent),{},{timeout:15000});
 }else assert.equal(Number(await p.locator('body').getAttribute('data-arrival-worker-z')),T.worker.z);
 await p.screenshot({path:out+'/permit.png',timeout:60000});await grab();
 if(rationRequired){
  const before=await pose();await p.keyboard.press('p');
  await p.waitForFunction(()=>document.body.dataset.arrivalPermitModel==='1'&&document.body.dataset.arrivalPermitRender==='1',{},{timeout:20000});
  await p.screenshot({path:out+'/permit-in-hand.png',timeout:60000});
  const after=await pose();assert(Math.hypot(after[0]-before[0],after[1]-before[1],after[2]-before[2])<3,'permit animation cannot move player');
  await p.waitForFunction(()=>document.body.dataset.arrivalPermitRender==='0',{},{timeout:20000});
 }
 // Walk native geometry through the previously closed gate; do not set origin.
 await walkTo(-360,-100,18);await walkTo(-360,115,20);
 if(rationRequired){
  await p.waitForFunction(id=>document.body.dataset.arrivalRationModel===id&&document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl'),approach==='witness'?'atrium_ration_yes':'atrium_ration_no',{timeout:30000});
  assert.equal(await p.locator('body').getAttribute('data-arrival-ration-ready'),'false');
  await walkTo(-360,210,15);await walkTo(-406,288,14);await face('ration');
  await p.screenshot({path:out+'/ration-counter.png',timeout:60000});
  for(let i=0;i<5;i++){await face('ration');await p.keyboard.press('e');if(await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:1800}).then(()=>true,()=>false))break;}await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
  assert.match(await p.locator('.arrival-dialog-title').textContent(),/ПАЁК VII/);
  assert.match(await p.locator('.arrival-archive-table').textContent(),approach==='witness'?/паёк выдан/:/паёк удержан/);
  await p.getByRole('button',{name:/Чужой наряд/}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Получатель/);
  await p.getByRole('button',{name:/Мой наряд/}).click();
  await p.getByRole('button',{name:approach==='witness'?'Подписать: паёк Иво удержан':'Подписать: паёк Иво выдан'}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Сверьте/);
  await p.screenshot({path:out+'/ration-ledger.png',timeout:60000});
  await p.getByRole('button',{name:approach==='witness'?'Подписать: паёк Иво выдан':'Подписать: паёк Иво удержан'}).click();
  await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});assert.equal(await p.locator('body').getAttribute('data-arrival-ration-ready'),'true');await grab();
  // Native solid counter footing: player cannot walk through the model.
  await walkTo(-406,288,14);await alignYaw(180);const pre=await pose();await p.keyboard.down('w');await p.waitForTimeout(1100);await p.keyboard.up('w');await p.waitForTimeout(150);const post=await pose();
  assert(post[0]<pre[0]-5&&post[0]>-452,'solid ration foundation '+JSON.stringify({pre,post}));console.log('RATION_COLLISION',pre,post);
  await walkTo(-360,205,20);
 }
 await talk('exit',null);if(approach==='witness'){await p.waitForFunction(()=>document.body.dataset.arrivalWorkerArrived==='true'&&document.body.dataset.arrivalWorkerGesture==='3',{},{timeout:30000});assert.equal(Number(await p.locator('body').getAttribute('data-arrival-worker-z')),-6.4);console.log('WITNESS_WALK_FINISH',await p.locator('body').getAttribute('data-arrival-worker-z'));}await p.getByRole('button',{name:'Продолжить'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});assert.equal(await stage(),'complete');
 await p.screenshot({path:out+'/complete.png',timeout:60000});
 await p.reload();await p.locator('#arrival-continue').click();await ready('complete');assert.equal(await p.locator('body').getAttribute('data-arrival-intro'),'skipped-continue');await p.waitForFunction(()=>document.body.dataset.arrivalLiftStatus==='landed'&&document.body.dataset.arrivalLiftMoving==='true',{},{timeout:30000});await p.waitForFunction(()=>document.body.dataset.arrivalGateNative==='true');
 assert.equal(await p.locator('body').getAttribute('data-arrival-decision'),approach);if(rationRequired)assert.equal(await p.locator('body').getAttribute('data-arrival-ration-ready'),'true');assert.equal(Number(await p.locator('body').getAttribute('data-arrival-worker-z')),approach==='witness'?-6.4:T.worker.z);assert.equal(sockets,0);assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 if(standalone){assert.equal(await p.locator('body').getAttribute('data-bootstrap'),'original');assert.match(await p.locator('#log').textContent(),/HIVE_ORIGINAL_BOOTSTRAP_NATIVE/);}
 await writeFile(out+'/report.json',JSON.stringify({approach,standalone,external,skillRoute:skillRoute??null,stage:await stage(),nativeGate:true,ambientWalk:true,pauseSettings:true,nativeLift:true,liftDelta,introResult,upperAudit:true,archiveLedger:true,witnessWalk:approach==='witness',audioSources:5,nativeAtmosphere:true,rationLedger:rationRequired,nativePermit:rationRequired,heroProps:true,heroCollision:true,queueOpening:true,noStuckMovement:true,journalMap:true,noUnlockedLookDrift:true,lookSource,errors,sockets},null,2));console.log('PASS ARRIVAL',approach);
}catch(e){await p.screenshot({path:out+'/failed.png',timeout:60000});const info=await p.evaluate(()=>({body:{...document.body.dataset},error:document.querySelector('#error')?.textContent,log:document.querySelector('#log')?.textContent?.slice(-4000)}));console.log(info);await writeFile(out+'/failed.json',JSON.stringify(info,null,2));throw e;}finally{await browser.close();}
