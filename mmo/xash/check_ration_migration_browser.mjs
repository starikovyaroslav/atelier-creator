// Isolated compatibility smoke: inject a real-format v2 admitted save
// ONLY into a fresh test browser context; no runtime reward writes. Native
// movement, trace and v3 migration/receipt must still happen in engine.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
import {ARRIVAL_TARGETS as T} from './view/arrival-content.mjs';
const standalone=process.env.HIVE_STANDALONE==='1',external=[],expectedVersion=Number(process.env.HIVE_EXPECT_SAVE_VERSION||4);
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18790/';
const fixture=standalone?null:await readFile(process.env.HIVE_UPLINK_FIXTURE);
if(fixture)assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const approach=process.env.HIVE_ARRIVAL_APPROACH||'witness';
assert(['legal','witness'].includes(approach));
const witness=approach==='witness',credits=witness?40:50;
const save={worldId:'hive',zoneId:'atrium-vii',version:2,player:{name:'Пилигрим',appearance:CAMPAIGN_DEFAULT},progress:{stage:'permit',items:{permit:1,auditReceipt:1,[witness?'testimony':'sealEvidence']:1},reputation:{authority:witness?0:2,residents:witness?2:0},awards:{permit:true},decision:approach,credits,xp:25,checkpoint:'checkpoint',completed:false,legacyPermit:false}};
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:960,height:600}}),errors=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/ration-migration-'+approach;
await mkdir(out,{recursive:true});
if(standalone)await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
else await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
await p.addInitScript(s=>{if(!localStorage.getItem('hive.arrival.v1'))localStorage.setItem('hive.arrival.v1',JSON.stringify(s));},save);
const pose=()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const data=k=>p.locator('body').getAttribute('data-'+k);
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
const stored=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('hive.arrival.v1')));
async function grab(){
 if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});
}
async function align(degrees){
 for(let i=0;i<35;i++){
  const yaw=(await pose())[4],delta=((degrees-yaw+540)%360)-180;if(Math.abs(delta)<3)return;
  const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(85,Math.max(20,Math.abs(delta)*2)));await p.keyboard.up(key);await p.waitForTimeout(140);
 }
 throw Error('align failed '+JSON.stringify(await pose()));
}
async function walkTo(x,y,tol=22){
 await grab();
 for(let i=0;i<100;i++){
  const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;if(Math.hypot(dx,dy)<tol)return;
  const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a);
  const keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');
  for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(350,Math.max(70,Math.hypot(dx,dy)*1.3)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);
 }
 throw Error('walk blocked '+JSON.stringify({x,y,actual:await pose()}));
}
async function face(id){
 const t=T[id],[x,y]=await pose();await align(Math.atan2(-t.z*36-y,t.x*36-x)*180/Math.PI);
 await p.waitForFunction(v=>document.body.dataset.arrivalTarget===v,id,{timeout:20000});
}
try{
 await p.goto(new URL('/xash/?atrium=1&story=1&quality=0.6'+(process.env.HIVE_DEFAULT_LAUNCH==='1'?'':'&debug=1')+(standalone?'':'&standalone=0'),base).href);
 await p.locator('#arrival-continue').click();await p.waitForFunction(()=>document.body.dataset.arrivalReady==='true'&&document.body.dataset.arrivalGateNative==='true'&&document.body.dataset.arrivalStage==='permit'&&document.body.dataset.arrivalLiftStatus==='landed',{},{timeout:120000});
 assert.equal((await stored()).version,expectedVersion);assert.equal((await stored()).progress.credits,credits);assert.equal((await stored()).progress.legacyRation,false);assert.equal(await data('arrival-ration-ready'),'false');
 assert.equal(await data('arrival-ration-model'),witness?'atrium_ration_yes':'atrium_ration_no');
 await grab();const before=await pose();await shot('permit-before');await p.keyboard.press('p');
 await p.waitForFunction(()=>document.body.dataset.arrivalPermitModel==='1'&&document.body.dataset.arrivalPermitRender==='1',{},{timeout:25000});await shot('permit-in-hand');
 const after=await pose();assert(Math.hypot(after[0]-before[0],after[1]-before[1],after[2]-before[2])<3);
 await p.waitForFunction(()=>document.body.dataset.arrivalPermitRender==='0',{},{timeout:20000});await shot('permit-after');
 // Traverse only through the real gate. Directly approach the wall-side counter.
 await walkTo(-360,-110,18);await walkTo(-360,115,22);await walkTo(-360,210,18);await walkTo(-406,288,14);await face('ration');
 await shot('ration-counter');for(let i=0;i<5;i++){await face('ration');await p.keyboard.press('e');if(await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:1800}).then(()=>true,()=>false))break;}await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
 assert.match(await p.locator('.arrival-archive-table').textContent(),witness?/паёк выдан/:/паёк удержан/);
 await p.getByRole('button',{name:/Чужой наряд/}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Получатель/);
 await p.getByRole('button',{name:/Мой наряд/}).click();await p.getByRole('button',{name:witness?'Подписать: паёк Иво удержан':'Подписать: паёк Иво выдан'}).click();assert.match(await p.locator('.arrival-feedback').textContent(),/Сверьте/);await shot('ration-ledger');
 await p.getByRole('button',{name:witness?'Подписать: паёк Иво выдан':'Подписать: паёк Иво удержан'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});assert.equal(await data('arrival-ration-ready'),'true');assert.equal((await stored()).progress.credits,credits);
 await grab();await walkTo(-406,288,14);await align(180);const pre=await pose();await p.keyboard.down('w');await p.waitForTimeout(1100);await p.keyboard.up('w');await p.waitForTimeout(150);const post=await pose();assert(post[0]<pre[0]-5&&post[0]>-452,'solid ration foundation '+JSON.stringify({pre,post}));console.log('RATION_COLLISION',pre,post);
 await walkTo(-360,205,20);await walkTo(-360,126,18);await face('exit');await p.keyboard.press('e');await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});await p.getByRole('button',{name:'Продолжить'}).click();await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});assert.equal(await data('arrival-stage'),'complete');
 const earned=await stored();assert.equal(earned.progress.items.rationReceipt,1);assert.equal(earned.progress.credits,credits);assert.equal(earned.progress.completed,true);
 await p.reload();await p.locator('#arrival-continue').click();await p.waitForFunction(()=>document.body.dataset.arrivalReady==='true'&&document.body.dataset.arrivalStage==='complete',{},{timeout:120000});
 assert.equal((await stored()).progress.credits,credits);assert.equal(await data('arrival-ration-ready'),'true');assert.deepEqual(errors,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({approach,migratedFrom:2,version:expectedVersion,standalone,external,credits,permitNative:true,rationTrace:true,rationCollision:true,complete:true,errors,sockets},null,2));console.log('PASS ration migration native',approach);
}catch(e){await shot('failed');const info=await p.evaluate(()=>({body:{...document.body.dataset},error:document.querySelector('#error')?.textContent,log:document.querySelector('#log')?.textContent?.slice(-4000)}));await writeFile(out+'/failed.json',JSON.stringify(info,null,2));console.log(info);throw e;}finally{await b.close()}
