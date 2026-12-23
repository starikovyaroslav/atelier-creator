// Integration test of the user-facing static game, no game-state writes or test teleport.
// The legally obtained pinned upstream demo is provided as an external fixture only.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {TARGETS,SEAL_CASE,CARGO_CASES,REPAIR_CASE} from './view/campaign-content.mjs';
const fixture=await readFile(process.env.HIVE_UPLINK_FIXTURE);
assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await browser.newPage({viewport:{width:720,height:480}}),errors=[];let sockets=0;
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18766/';
const out=process.env.HIVE_CAMPAIGN_ARTIFACTS||'mmo/xash/.build/rpg-e2e';await mkdir(out,{recursive:true});
const startUrl=new URL('/xash/?solo=1&campaign=1&debug=1',base).href;
p.on('websocket',()=>sockets++);p.on('pageerror',e=>errors.push(e.message));p.on('dialog',async d=>{errors.push(d.message());await d.dismiss();});
await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
const stage=()=>p.locator('body').getAttribute('data-campaign-stage');
const position=async()=>p.evaluate(()=>({x:Number(document.body.dataset.campaignX),z:Number(document.body.dataset.campaignZ),pose:document.body.dataset.campaignPose}));
async function ready(expected){await p.waitForFunction(v=>document.body.dataset.campaignStage===v&&document.body.dataset.campaignX!=null,expected,{timeout:120000});assert.equal(await p.locator('#error').textContent(),'');await p.locator('canvas').focus();}
async function axis(key,target,tolerance=.8){
 for(let n=0;n<18;n++){
  const pos=await position();const delta=target-pos[key];if(Math.abs(delta)<=tolerance)return;
  const dir=Math.sign(delta),input=key==='x'?(dir>0?'d':'a'):(dir>0?'s':'w');
  await p.locator('canvas').focus();await p.keyboard.down(input);
  try{
   if(Math.abs(delta)>2)await p.waitForFunction(({key,target,dir})=>(target-Number(document.body.dataset[key==='x'?'campaignX':'campaignZ']))*dir<1.3,{key,target,dir},{timeout:90000});
   else await p.waitForTimeout(220);
  }finally{await p.keyboard.up(input);}
  await p.waitForFunction(()=>document.body.dataset.campaignPose==='idle',{},{timeout:15000});
 }
 throw Error('axis blocked '+key+' '+target+' '+JSON.stringify(await position()));
}
async function walk(id){
 const t=TARGETS[id];const me=await position();
 if(Math.hypot(me.x-t.x,me.z-t.z)>t.range-.55){await p.keyboard.down('Shift');try{await axis('x',0);await axis('z',t.z);await axis('x',t.x);}finally{await p.keyboard.up('Shift');}}
 await p.locator('.quest-action.in-range').waitFor({timeout:30000});await p.locator('canvas').focus();
}
async function interact(id){await walk(id);await p.keyboard.press('f');}
async function single(id,label,wrong){
 await interact(id);await p.locator('.camp-modal:not([hidden])').waitFor({timeout:20000});
 if(wrong){await p.getByRole('button',{name:new RegExp(wrong)}).click();assert.ok(await p.locator('.camp-feedback').isVisible());}
 await p.getByRole('button',{name:new RegExp(label)}).click();await p.locator('.camp-modal').waitFor({state:'hidden',timeout:20000});
}
const results=[],metrics={};const titheChoice=process.env.HIVE_TITHE_CHOICE||'mercy',reportChoice=process.env.HIVE_REPORT_CHOICE||'truth';
const expectedCredits=titheChoice==='mercy'?275:295;
const expectedEnding=reportChoice==='truth'?(titheChoice==='report'?'Правда и порядок':'Голос жителей'):(titheChoice==='mercy'?'Тихая солидарность':'Порядок сектора');
async function frameMetrics(){const frames=await p.evaluate(()=>new Promise(resolve=>{const values=[];let last=performance.now();function frame(t){values.push(t-last);last=t;if(values.length>=42)resolve(values.slice(2));else requestAnimationFrame(frame);}requestAnimationFrame(frame);}));
 const sorted=[...frames].sort((a,b)=>a-b),avg=frames.reduce((a,b)=>a+b,0)/frames.length;return {fps:1000/avg,p50ms:sorted[Math.floor(sorted.length*.5)],p95ms:sorted[Math.floor(sorted.length*.95)]};}
async function check(expected){await p.waitForFunction(v=>document.body.dataset.campaignStage===v&&document.body.dataset.campaignX!=null,expected,{timeout:30000});results.push(expected);console.log('PASS stage',expected,JSON.stringify(await position()));}
try{
 await p.goto(base);await p.waitForURL(/\/xash\/\?solo=1&campaign=1/);await p.goto(startUrl);await p.locator('#settings-menu').click();await p.locator('.camp-menu-settings select').selectOption('0.6');await p.locator('#settings-menu').click();
 let t0=Date.now();await p.locator('#demo').click();await ready('arrival');metrics.launchMs=Date.now()-t0;console.log('Launch ms',metrics.launchMs);
 assert.equal(await p.locator('body').getAttribute('data-art'),'37');assert.equal(await p.locator('body').getAttribute('data-hive-map'),'hive_sector_07_rpg');metrics.start=await frameMetrics();
 await p.locator('#canvas').focus();await p.keyboard.press('r');await p.locator('.npc-panel').waitFor({timeout:30000});assert.match(await p.locator('.npc-name').textContent(),/Префект/);if(process.env.HIVE_EXPECT_GESTURE==='1'){await p.waitForFunction(()=>/HIVE_ACTOR_SEQUENCE \d+ 3/.test(document.querySelector('#log').textContent),{},{timeout:20000});}await p.keyboard.press('r');await p.locator('canvas').focus();
 await interact('arrival');await check('seal');
 await single('seal','VII–17 / действительна','VII–17 / отозвана');await check('permit-report');
 await interact('permit-report');await check('tithe-order');assert.equal(await p.locator('body').getAttribute('data-campaign-permit'),'true');
 await p.keyboard.press('i');await p.locator('.camp-item').filter({hasText:'Пропуск VII'}).waitFor();await p.keyboard.press('Escape');await p.locator('.camp-modal').waitFor({state:'hidden'});
 await p.keyboard.press('m');await p.locator('.camp-map-panel svg').waitFor();await p.keyboard.press('Escape');await p.locator('.camp-modal').waitFor({state:'hidden'});
 await p.screenshot({path:out+'/01-permit.png'});
 // A real reload and Continue from the control point.
 await p.reload();await p.locator('#continue-game').click();await ready('tithe-order');console.log('CHECKPOINT restored');
 await interact('tithe-order');await check('cargo');
 await single('cargo-east','Б-04 / фильтры / сегодня');await check('cargo');
 await single('cargo-west','А-17 / провизия / цела');await check('tithe-decision');
 await single('tithe-decision',({mercy:'Оставить часть провизии жителям',report:'Доложить о нарушении',bargain:'Договориться о возврате'})[titheChoice]);await check('vox-order');
 await interact('vox-order');await check('diagnose');
 await interact('diagnose');await check('fuse');
 await interact('fuse');await check('repair');
 await interact('repair');await p.locator('.camp-modal:not([hidden])').waitFor();
 for(const s of ['Питание','Аварийный сброс','Вокс'])await p.getByRole('button',{name:s,exact:true}).click();
 await p.getByRole('button',{name:'Проверить контур'}).click();assert.ok(await p.locator('.camp-feedback').isVisible());
 await p.getByRole('button',{name:'Сбросить цепь'}).click();
 for(const s of ['Питание','Стабилизация','Вокс'])await p.getByRole('button',{name:s,exact:true}).click();
 await p.getByRole('button',{name:'Проверить контур'}).click();await check('signal');
 assert.equal(await p.locator('body').getAttribute('data-campaign-power'),'true');
 metrics.powered=await frameMetrics();await p.screenshot({path:out+'/02-powered.png'});
 await interact('signal');await check('final-report');
 await interact('final-report');await p.getByRole('button',{name:reportChoice==='truth'?/Рассказать, что происходило/:/Передать официальный отчёт/}).click();await check('complete');
 await p.getByText(expectedEnding,{exact:true}).waitFor();assert.ok((await p.locator('.camp-dialog').textContent()).includes(expectedCredits+' кр. · 145 XP'));await p.screenshot({path:out+'/03-ending.png'});
 assert.equal(sockets,0);assert.deepEqual(errors,[]);assert.match(await p.locator('#log').textContent(),/HIVE_ATMOSPHERE power=1/);assert.match(await p.locator('#log').textContent(),/HIVE_ACTOR_LOADED models\/hive\/rpg_generator_on.mdl/);
 await writeFile(out+'/result.json',JSON.stringify({results,credits:expectedCredits,xp:145,titheChoice,reportChoice,expectedEnding,metrics,sockets,errors,art:37,completed:true},null,2));console.log('PASS: full real WASM campaign from menu through final, reload, all puzzles, two deliveries and zero WebSockets');
}catch(e){console.error('FAIL',e.message,'stage',await stage().catch(()=>null),'pos',await position().catch(()=>null),'errors',errors);await p.screenshot({path:out+'/failure.png'}).catch(()=>{});await writeFile(out+'/partial.json',JSON.stringify({results,errors},null,2));throw e;}
finally{await browser.close();}
