// Fresh ordinary root → Arrakis entry, real movement/trace and six interactions.
// No injected route or game state; sentinel checks independent Hive save.
import assert from 'node:assert/strict';
import {chromium} from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
import {freshPersona} from './view/rpg-persona.mjs';
import layout from './view/arrakis-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18801/';
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/tithe-browser';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:Number(process.env.HIVE_TEST_WIDTH||720),height:Number(process.env.HIVE_TEST_HEIGHT||480)}}),errors=[],external=[],resources=[],visits=[];let sockets=0;
p.on('response',r=>{if(/\/worlds\/arrakis\/basin\/(arrakis_basin\.bsp|worm\/.*\.mdl)$/.test(new URL(r.url()).pathname))resources.push({url:new URL(r.url()).pathname,status:r.status(),size:r.headers()['content-length']});});
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
await p.addInitScript(()=>{if(localStorage.getItem('hive.production.v1')===null)localStorage.setItem('hive.production.v1','test-sentinel-do-not-touch');});
const pose=()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
const targets=Object.fromEntries(layout.interactions.map(t=>[t.id,t.position]));
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});}
async function walkTo(x,y,tol=22){await grab();for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const k of keys)await p.keyboard.down(k);await p.waitForTimeout(Math.min(420,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const k of keys)await p.keyboard.up(k);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,[px,py],{x,y});}throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));}
async function face(id){const [tx,,tz]=targets[id];for(let i=0;i<35;i++){const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-tz*36-y,tx*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}await p.waitForFunction(id=>document.body.dataset.arrakisTarget===id,id,{timeout:20000});}
async function artView(name,x,z){
 if(process.env.ARRAKIS_ART_R3!=='1')return;await grab();for(let i=0;i<60;i++){const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<10){await shot('art-'+name);console.log('ART',name,await pose());return;}const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(110,Math.max(20,Math.abs(delta)*1.8)));await p.keyboard.up(key);await p.waitForTimeout(150);}throw Error('art face failed '+name);
}
async function use(id,label,answers=[],final=false){
 const [x,,z]=targets[id];await walkTo(x*36,-(z+1.8)*36);await face(id);
 for(let i=0;i<4;i++){await p.keyboard.press('e');if(await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:1800}).then(()=>true,()=>false))break;}
 await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
 console.log('interaction',layout.zoneId,id,await pose());await shot(layout.zoneId+'-'+id);
 const before=await p.evaluate(()=>JSON.parse(localStorage.getItem('atelier.arrakis.v1')));await p.getByRole('button',{name:label,exact:true}).click();const after=await p.evaluate(()=>JSON.parse(localStorage.getItem('atelier.arrakis.v1')));assert.equal(after.history.length,before.history.length+1);visits.push({id,label,pose:await pose(),action:after.history.at(-1)});await writeFile(out+'/progress.json',JSON.stringify({visits,save:after},null,2));console.log('ACTUAL',id,after.history.length,await pose());for(const a of answers)await p.getByRole('button',{name:a,exact:true}).click();
 if(!final){await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();}
}
try{
 await p.goto(base);await p.getByRole('link',{name:'Начать или продолжить экспедицию',exact:true}).click();
 await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.arrakisReady==='true'&&document.body.dataset.nativePose,{},{timeout:120000});
 assert.equal(await p.locator('body').getAttribute('data-bootstrap'),'original');assert.equal(await p.locator('body').getAttribute('data-hive-map'),'arrakis_basin');await grab();await shot('arrakis-entry');console.log('ARRAKIS_READY',await pose());
 if(process.env.ARRAKIS_QA==='1'){
  await p.keyboard.press('Escape');if(process.env.ARRAKIS_SKIP==='1')await p.getByLabel('Уменьшить движение камеры').check();const fov=p.getByLabel('Угол обзора');await fov.waitFor();const old=Number(await fov.inputValue());await fov.focus();await p.keyboard.press('ArrowRight');assert.equal(Number(await fov.inputValue()),old+1);await p.keyboard.press('ArrowLeft');assert.equal(Number(await fov.inputValue()),old);
  await shot('arrakis-settings');await p.getByRole('button',{name:'Продолжить',exact:true}).click();await grab();
  await p.keyboard.press('i');await p.locator('.chapter-map svg').waitFor();assert.equal(await p.locator('[data-native-player=true]').count(),1);await shot('arrakis-map');await p.keyboard.press('Escape');await grab();
 }
 await walkTo(0,-34*36);await walkTo(-13*36,-34*36);await artView('water-pavilion',-13,26);await use('water','Получить две меры воды');
 await walkTo(-13*36,-36*34);await walkTo(-5*36,-36*34);await walkTo(13*36,-36*34);await use('guide','Выслушать проводника');
 await walkTo(0,-36*19);await walkTo(-18*36,-36*17);await artView('shade-pavilion',-18,8);
 await use('shelter',process.env.ARRAKIS_SKIP==='1'?'Выбрать прямой переход, потратив меру воды':'Идти по камню и выбрать тень');
 await walkTo(-18*36,-15*36);await walkTo(0,-15*36);await walkTo(0,0);await use('lookout','Наблюдать Шай-Хулуда с каменного уступа',[],true);
 await p.waitForFunction(()=>document.body.dataset.arrakisScene==='playing',{},{timeout:20000});
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/arrakis_worm_head.mdl'),{},{timeout:20000});
 if(process.env.ARRAKIS_SKIP==='1'){await p.waitForFunction(()=>Number(document.body.dataset.arrakisSceneMs)>2600,{},{timeout:20000});assert.equal(await p.locator('.arrakis-air').count(),0);await shot('reduced-motion');await p.locator('.arrival-skip').click();}else{await p.waitForFunction(()=>Number(document.body.dataset.arrakisSceneMs)>=4600,{},{timeout:20000});await shot('shai-hulud-front');console.log('CREST_FRAME',await p.locator('body').getAttribute('data-arrakis-scene-ms'));await p.waitForFunction(()=>Number(document.body.dataset.arrakisSceneMs)>=7600,{},{timeout:20000});await shot('shai-hulud-crest');await p.waitForFunction(()=>Number(document.body.dataset.arrakisSceneMs)>=10800,{},{timeout:20000});await shot('shai-hulud-dive');}
 await p.waitForFunction(()=>['complete','skip'].includes(document.body.dataset.arrakisScene),{},{timeout:35000});assert(Number(await p.locator('body').getAttribute('data-arrakis-camera-samples'))>1);
 const sceneProof=await p.evaluate(()=>({segments:Number(document.body.dataset.arrakisWormSegments),samples:Number(document.body.dataset.arrakisCameraSamples),dust:document.querySelector('#log').textContent.includes('HIVE_ARRAKIS_DUST'),perf:document.body.dataset.enginePerf,canvas:[document.querySelector('canvas').width,document.querySelector('canvas').height]}));
 assert(sceneProof.segments>=3 || process.env.ARRAKIS_SKIP==='1');sceneProof.airMax=Number(await p.locator('body').getAttribute('data-arrakis-air-max'));assert.equal(await p.locator('.arrakis-air').count(),0,'effect layer must be removed');if(process.env.ARRAKIS_SKIP==='1'){assert.equal(sceneProof.airMax,0);}else{assert(sceneProof.dust,'native dust emission');assert(sceneProof.airMax>0,'world projected contact dust');}

 await grab();await walkTo(18*36,36*2);await artView('condenser-pavilion',18,-12);await use('station',process.env.ARRAKIS_SKIP==='1'?'Оставить резерв экспедиции':'Передать резерв общине');
 assert.equal(await p.locator('body').getAttribute('data-arrakis-water'),'1');
 await walkTo(18*36,36*6);await walkTo(0,36*6);await walkTo(0,36*16);await walkTo(-30*36,36*16);await artView('monumental-exit',-30,-26);await use('exit','Покинуть котловину',[],true);await p.getByRole('heading',{name:'Экспедиция завершена'}).waitFor();
 const stored=await p.evaluate(()=>JSON.parse(localStorage.getItem('atelier.arrakis.v1')));assert.equal(stored.history.at(-1).action,'finish');assert.equal(await p.evaluate(()=>localStorage.getItem('hive.production.v1')),'test-sentinel-do-not-touch');
 await p.reload();await p.locator('#arrakis-continue').click();await p.waitForFunction(()=>document.body.dataset.arrakisReady==='true',{},{timeout:120000});await p.getByRole('heading',{name:'Экспедиция завершена'}).waitFor();assert.equal(await p.locator('body').getAttribute('data-arrakis-water'),'1');
 if(process.env.ARRAKIS_QA==='1'){
  await p.reload();await p.locator('#demo').click();assert.equal(await p.locator('#demo').textContent(),'Заменить сохранение Арракиса');assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('atelier.arrakis.v1')).history),stored.history);
  await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.arrakisReady==='true',{},{timeout:120000});assert.equal(await p.locator('body').getAttribute('data-arrakis-water'),'0');assert.equal(await p.evaluate(()=>JSON.parse(localStorage.getItem('atelier.arrakis.v1')).history.length),0);assert.equal(await p.evaluate(()=>localStorage.getItem('hive.production.v1')),'test-sentinel-do-not-touch');
 }
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 assert.equal(visits.length,6);assert(resources.some(r=>r.url.endsWith('arrakis_basin.bsp')&&r.status===200&&Number(r.size)===Number(process.env.ARRAKIS_EXPECT_BSP_BYTES)));assert(resources.some(r=>r.url.endsWith('arrakis_worm_head.mdl')&&r.status===200&&Number(r.size)===542124));assert(resources.some(r=>r.url.endsWith('arrakis_worm_body.mdl')&&r.status===200&&Number(r.size)===194728));await writeFile(out+'/report.json',JSON.stringify({status:'pass',history:stored.history,visits,sceneProof,resources,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failed.json',JSON.stringify({error:String(e),errors,external,sockets,visits,resources,pose:await pose().catch(()=>null),log:(await p.locator('#log').textContent().catch(()=>'' )).slice(-12000)},null,2));throw e;}finally{await b.close();}
