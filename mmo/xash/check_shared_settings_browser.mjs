// R5.01 same browser context, actual Shift title settings then native
// Arrakis movement/interaction. Does not count as R8 new world acceptance.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import layout from './view/arrakis-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18853/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shared-setting-browser';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],external=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>new URL(r.request().url()).origin===new URL(base).origin?r.continue():(external.push(r.request().url()),r.abort()));
const pose=()=>p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
const targets=Object.fromEntries(layout.interactions.map(t=>[t.id,t.position]));
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});}
async function walkTo(x,y,tol=22){await grab();for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'t':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const k of keys)await p.keyboard.down(k);await p.waitForTimeout(Math.min(420,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const k of keys)await p.keyboard.up(k);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,[px,py],{x,y});}throw Error('route blocked '+JSON.stringify({x,y,actual:await pose()}));}
async function face(id){const [tx,,tz]=targets[id];for(let i=0;i<35;i++){const [x,y,,_,yaw]=await pose(),desired=Math.atan2(-tz*36-y,tx*36-x)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<8)break;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(120,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}await p.waitForFunction(id=>document.body.dataset.arrakisTarget===id,id,{timeout:20000});}
async function use(id,label,answers=[],final=false){
 const [x,,z]=targets[id];await walkTo(x*36,-(z+1.8)*36);await face(id);
 for(let i=0;i<4;i++){await p.keyboard.press('g');if(await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:1800}).then(()=>true,()=>false))break;}
 await p.locator('.arrival-dialog-layer:not([hidden])').waitFor({timeout:30000});
 console.log('interaction',layout.zoneId,id,await pose());await shot(layout.zoneId+'-'+id);
 await p.getByRole('button',{name:label,exact:true}).click();for(const a of answers)await p.getByRole('button',{name:a,exact:true}).click();
 if(!final){await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await grab();}
}
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&presentation=1&quality=0.6',base).href);
 const fixture=JSON.parse(await readFile(process.env.HIVE_NATIVE_FIXTURE,'utf8')).save;
 await p.evaluate(v=>localStorage.setItem('hive.shift-vii.lab.v1',JSON.stringify(v)),fixture);
 await p.getByRole('button',{name:'Настройки',exact:true}).click();const settings=p.getByRole('dialog',{name:'Настройки игры'});await settings.getByText('Переназначить клавиши (со следующего входа)',{exact:true}).click();
 await settings.getByLabel('Клавиша: Вперёд',{exact:true}).selectOption('KeyT');await settings.getByLabel('Клавиша: Действие',{exact:true}).selectOption('KeyG');
 await settings.getByLabel('Высокий контраст текста').check();await settings.getByLabel('Размер текста реплик').selectOption('1.4');await settings.getByRole('button',{name:'Готово'}).click();await shot('shift-settings');
 await p.goto(new URL('/xash/?world=arrakis&quality=0.6',base).href);await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.arrakisReady==='true'&&document.body.dataset.nativePose,{},{timeout:120000});
 await grab();const a=await pose();await p.keyboard.down('w');await p.waitForTimeout(300);await p.keyboard.up('w');const old=await pose();assert(Math.hypot(a[0]-old[0],a[1]-old[1])<5,'old W moved native player');await walkTo(0,-34*36);await walkTo(-13*36,-34*36);const [x,,z]=targets.water;await walkTo(x*36,-(z+1.8)*36);await face('water');assert.match(await p.locator('.fps-use').textContent(),/G ·/);
 await p.keyboard.press('e');await p.waitForTimeout(250);assert.equal(await p.locator('.arrival-dialog-layer:not([hidden])').count(),0,'old E opened a native choice');await use('water','Получить две меры воды');
 assert.equal(await p.locator('body').getAttribute('data-arrakis-water'),'2');assert.equal(await p.locator('body').evaluate(x=>x.classList.contains('story-high-contrast')),true);assert.equal(await p.locator('body').evaluate(x=>x.style.getPropertyValue('--story-subtitle-scale')),'1.4');
 await p.keyboard.press('Escape');await p.getByLabel('Угол обзора').waitFor();await shot('arrakis-shared-settings');assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1'))),fixture);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);await writeFile(out+'/report.json',JSON.stringify({status:'pass',nativeMovementRebind:true,nativeInteractionRebind:true,highContrast:true,largeText:true,shiftFixtureUnchanged:true,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external,sockets,pose:await pose().catch(()=>null),log:(await p.locator('#log').textContent().catch(()=>'' )).slice(-20000)},null,2));throw e;}finally{await b.close();}
