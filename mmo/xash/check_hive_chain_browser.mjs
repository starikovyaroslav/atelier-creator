// Test fixture seeds a previously completed Arrival only. All Tithe
// movement, traces and decisions are obtained through the running engine.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {CAMPAIGN_DEFAULT} from './view/campaign-content.mjs';
import {freshPersona} from './view/rpg-persona.mjs';
import titheLayout from './view/tithe-layout.json' with {type:'json'};
import voxLayout from './view/vox-layout.json' with {type:'json'};
import verdictLayout from './view/verdict-layout.json' with {type:'json'};
import epilogueLayout from './view/epilogue-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18801/';
const out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/tithe-browser';
await mkdir(out,{recursive:true});
const fixture={version:4,worldId:'hive',zoneId:'atrium-vii',player:{name:'Пилигрим',appearance:CAMPAIGN_DEFAULT,persona:freshPersona('clerk')},progress:{stage:'complete',items:{permit:1,testimony:1,auditReceipt:1,rationReceipt:1},awards:{permit:true},credits:40,xp:25,reputation:{authority:0,residents:2},decision:'witness',checkpoint:'service-passage',completed:true,legacyPermit:false,legacyRation:false,skillUses:{}}};
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:720,height:480}}),errors=[],external=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
await p.addInitScript(s=>{if(!localStorage.getItem('hive.arrival.v1'))localStorage.setItem('hive.arrival.v1',JSON.stringify(s));},fixture);
const pose=()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
let targets,layout;
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});}
async function walkTo(x,y,tol=22){await grab();for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const k of keys)await p.keyboard.down(k);await p.waitForTimeout(Math.min(420,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const k of keys)await p.keyboard.up(k);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,[px,py],{x,y});}throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));}
async function face(id){const [tx,,tz]=targets[id];for(let i=0;i<35;i++){const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-tz*36-y,tx*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}await p.waitForFunction(id=>document.body.dataset.chapterTarget===id,id,{timeout:20000});}
async function use(id,label,answers=[],final=false){
 const [x,,z]=targets[id];await walkTo(x*36,-(z+1.8)*36);await face(id);
 for(let i=0;i<4;i++){await p.keyboard.press('e');if(await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:1800}).then(()=>true,()=>false))break;}
 await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
 console.log('interaction',layout.zoneId,id,await pose());await shot(layout.zoneId+'-'+id);
 await p.getByRole('button',{name:label,exact:true}).click();for(const a of answers)await p.getByRole('button',{name:a,exact:true}).click();
 if(!final){await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();}const saved=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.production.v1')));await writeFile(out+'/checkpoint.json',JSON.stringify(saved,null,2));
}
async function start(map,fromTransition=false,resuming=false){
 layout=map;targets=Object.fromEntries(layout.interactions.map(t=>[t.id,t.position]));
 if(fromTransition){await p.getByRole('button',{name:'Следующая глава'}).click();await p.waitForURL('**/xash/?chapter='+map.zoneId);}
 else{await p.goto(new URL('/xash/?chapter='+map.zoneId,base).href);}
 await p.locator('#demo').click();
 if(process.env.HIVE_FULL_CHAIN==='1'&&!resuming){
  await p.waitForFunction(()=>document.body.dataset.chapterIntro==='playing',{},{timeout:120000});await shot(map.zoneId+'-intro');
  if(map.zoneId==='vox')await p.locator('.arrival-skip').click();
 }
 await p.waitForFunction(m=>document.body.dataset.chapterReady==='true'&&document.body.dataset.nativePose&&document.body.dataset.hiveMap===m,map.map,{timeout:120000});
 assert.equal(await p.locator('body').getAttribute('data-bootstrap'),'original');if(process.env.HIVE_FULL_CHAIN==='1'){assert.equal(await p.locator('body').getAttribute('data-chapter-intro'),resuming?'resume':map.zoneId==='vox'?'skipped':'complete');assert(Math.abs((await pose())[2]-36)<3);}await grab();if(process.env.HIVE_LIGHTS_REQUIRED==='1')await p.waitForFunction(()=>/HIVE_CHAPTER_LIGHTS [1-4]/.test(document.querySelector('#log').textContent)&&document.querySelector('#log').textContent.includes('HIVE_NORMAL_SHADER_ACTIVE'),{},{timeout:25000});await shot(map.zoneId+'-entry');console.log('READY',map.zoneId,await pose());
}
try{
 // Only previously tested Tithe history is seeded; all later maps execute
 // real engine movement, native trace, challenge input and save transition.
 const resumePath=process.env.HIVE_RESUME_CHECKPOINT;
 if(resumePath){
  const checkpoint=JSON.parse(await readFile(resumePath,'utf8'));assert.equal(checkpoint.history.at(-1).action,'repair-vox');
  await p.addInitScript(s=>{if(!localStorage.getItem('hive.production.v1'))localStorage.setItem('hive.production.v1',JSON.stringify(s));},checkpoint);
  await start(voxLayout,false,true);
 }else if(process.env.HIVE_FULL_CHAIN==='1'){
  await p.goto(new URL('/xash/?atrium=1&story=1',base).href);await p.locator('#hive-campaign-continue').click();await p.waitForURL('**/xash/?chapter=tithe');
  await start(titheLayout);
  await p.keyboard.press('Escape');await p.getByText('Чувствительность мыши',{exact:true}).waitFor();await shot('desktop-settings');await p.getByRole('button',{name:'Продолжить',exact:true}).click();await grab();
  await use('mara','Взять накладную');
  await use('cargo-west','Сверить А-17: провизия, пломба цела',['Провизия, пломба цела']);
  await walkTo(0,-9*36);await walkTo(12*36,-9*36);
  await use('cargo-east','Сверить Б-04: фильтры, сегодня',['Фильтры, сегодняшняя дата']);
  await walkTo(0,2*36);if(process.env.HIVE_LATER_SKILLS==='1')await use('ledger','Знание порядков · Сверить двойную запись',['Сохранить оригинал и подписать корректировку']);await use('ledger','Доложить официально');
  await p.keyboard.press('i');await p.locator('.chapter-map svg').waitFor();if(process.env.HIVE_LATER_SKILLS==='1'){await p.locator('.arrival-persona summary').click();await p.getByRole('button',{name:'Улучшить Наблюдательность'}).click();assert(await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.production.v1')).history.some(e=>e.type==='train'&&e.skill==='observation')));}await shot('tithe-native-map');await p.keyboard.press('Escape');await grab();
  await walkTo(4*36,8*36);await walkTo(4*36,18*36);
  await use('freight-lift','Перейти к вокс-узлу',[],true);await start(voxLayout,true);
 }else{
  const report=JSON.parse(await readFile(process.env.HIVE_TITHE_REPORT,'utf8'));assert.equal(report.status,'pass');
  await p.addInitScript(s=>{if(!localStorage.getItem('hive.production.v1'))localStorage.setItem('hive.production.v1',JSON.stringify(s));},{version:1,worldId:'hive',prologue:fixture,history:report.history});
  await start(voxLayout);
 }
 if(!resumePath){await use('sigma','Взять журнал узла');
 await use('diagnostic','Проверить цепь сигнала',['Цепь питания']);
 await walkTo(-10*36,-18*36);await walkTo(10*36,-18*36);
 await use('reserve','Получить резервный модуль');
 // Filter is optional: exercise the branch omitting it.
 await walkTo(10*36,-18*36);await walkTo(-12*36,-18*36);
 await use('distribution','Восстановить питание, стабилизацию и вокс',['Подать питание','Проверить стабилизацию','Запустить вокс-связь']);
 await walkTo(-12*36,0);await walkTo(0,0);}
 else await walkTo(0,0);
 await walkTo(0,4*36,12);await walkTo(0,13*36,14);
 assert(Math.abs((await pose())[2]-144)<10,'native Vox upper deck');
 await use('relay','Проверить контрольный ответ',['VII-24']);
 await walkTo(0,13*36,14);await walkTo(0,4*36,14);assert(Math.abs((await pose())[2]-36)<10,'native Vox lower deck');
 await use('report',process.env.HIVE_FULL_CHAIN==='1'?'Передать официальный доклад':'Дополнить доклад показаниями');
 await walkTo(16*36,4*36);await walkTo(16*36,14*36);
 await use('freight-lift','Войти в зал распределения',[],true);
 await start(verdictLayout,true);
 await use('docket','Изучить последствия трёх решений');
 await walkTo(0,-18*36);await walkTo(-11*36,-18*36);await walkTo(-11*36,-3*36);await use('raven','Выслушать префекта');
 await walkTo(-11*36,-3*36);await walkTo(-11*36,2*36);await walkTo(11*36,2*36);await walkTo(11*36,-3*36);await use('ivo','Выслушать жителей');
 await use('allocation','Сверить остаток провизии',['34']);if(process.env.HIVE_LATER_SKILLS==='1')await use('allocation','Наблюдательность · Перепроверить скрытый резерв',['34']);
 await walkTo(0,4*36);await use('council',process.env.HIVE_FULL_CHAIN==='1'?'Передать контроль жителям':'Подписать прозрачный компромисс');
 await walkTo(4*36,11*36);await walkTo(4*36,19*36);await use('threshold','Посмотреть, что изменилось',[],true);
 await start(epilogueLayout,true);
 await use('square','Осмотреть изменившийся район');
 await walkTo(-12*36,-12*36);await use('ivo','Поговорить с Иво');
 await walkTo(-10*36,8*36);await walkTo(0,8*36);await use('vista','Завершить историю',[],true);
 await p.getByRole('heading',{name:'История завершена'}).waitFor();
 const stored=await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.production.v1')));
 assert.equal(stored.history.at(-1).action,'finish');assert(!stored.history.some(e=>e.action==='take-filter'));if(process.env.HIVE_FULL_CHAIN==='1'){assert(stored.history.some(e=>e.action==='tithe-report'));assert(!stored.history.some(e=>e.action==='hear-sari'));assert(stored.history.some(e=>e.action==='verdict-residents'));}
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 const performance=await p.evaluate(()=>({native:document.body.dataset.enginePerf,canvas:[document.querySelector('canvas').width,document.querySelector('canvas').height]}));
 await p.reload();await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.chapterReady==='true',{},{timeout:120000});await p.getByRole('heading',{name:'История завершена'}).waitFor();assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.production.v1')).history),stored.history);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',resumedFromNativeCheckpoint:Boolean(resumePath),history:stored.history,performance,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failed.json',JSON.stringify({error:String(e),errors,external,sockets,pose:await pose().catch(()=>null),log:(await p.locator('#log').textContent().catch(()=>'' )).slice(-12000)},null,2));throw e;}finally{await b.close();}
