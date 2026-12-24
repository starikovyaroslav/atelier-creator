// Desktop-size smoke, real native first-person renderer, no injected story
// progression. Headless SwiftShader is explicitly not an RTX hardware test.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18807/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/desktop-release';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],external=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
try{
 await p.goto(base);await p.getByRole('link',{name:'Начать или продолжить историю'}).waitFor();await p.getByRole('link',{name:'Начать или продолжить экспедицию'}).waitFor();await shot('world-selector');
 await p.getByRole('link',{name:'Начать или продолжить историю'}).click();await p.locator('#fullscreen').click();await p.waitForFunction(()=>Boolean(document.fullscreenElement),{},{timeout:15000});await p.locator('#demo').click();
 await p.waitForFunction(()=>document.body.dataset.arrivalIntro==='playing',{},{timeout:120000});await shot('intro');await p.locator('.arrival-skip').click({force:true,timeout:8000}).catch(async e=>{if(await p.locator('body').getAttribute('data-arrival-intro')!=='complete')throw e;});
 await p.waitForFunction(()=>document.body.dataset.arrivalReady==='true'&&document.body.dataset.nativePose&&document.body.dataset.arrivalLiftStatus==='landed',{},{timeout:120000});
 assert.equal(await p.locator('#fullscreen').textContent(),'Выйти из полного экрана');
 if(!await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:20000});
 const before=await p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));await p.keyboard.down('w');await p.waitForTimeout(400);await p.keyboard.up('w');await p.waitForTimeout(250);
 const after=await p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));assert(Math.hypot(after[0]-before[0],after[1]-before[1])>5);
 await shot('first-person-desktop');
 // Native start yaw faces the checkpoint; take an actual close first-person
 // resident frame before opening any dialogue, with a bounded key hold.
 await p.keyboard.down('w');try{await p.waitForFunction(()=>{const a=document.body.dataset.labPose.split(',').map(Number);return a[1]>=-175;},{},{timeout:45000});}finally{await p.keyboard.up('w');}
 await p.waitForTimeout(300);await p.waitForFunction(()=>document.body.dataset.arrivalTarget==='clerk',{},{timeout:10000});await shot('resident-closeup');
 await p.keyboard.press('i');await p.locator('.arrival-journal:not([hidden])').waitFor();await shot('journal-desktop');await p.keyboard.press('Escape');await p.locator('.arrival-dialog-layer').waitFor({state:'hidden'});await p.keyboard.press('Escape');await p.locator('.arrival-pause:not([hidden])').waitFor();if(await p.evaluate(()=>Boolean(document.fullscreenElement)))await p.locator('.arrival-pause').getByRole('button',{name:'Выйти из полного экрана',exact:true}).click();await p.waitForFunction(()=>!document.fullscreenElement,{},{timeout:15000});
 const rendering=await p.evaluate(()=>({canvas:[document.querySelector('canvas').width,document.querySelector('canvas').height],screen:[innerWidth,innerHeight],native:document.body.dataset.enginePerf,bootstrap:document.body.dataset.bootstrap}));
 assert.equal(rendering.bootstrap,'original');assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',rendering,movement:Math.hypot(after[0]-before[0],after[1]-before[1]),fullscreen:true,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failed.json',JSON.stringify({error:String(e),errors,external,sockets,body:await p.evaluate(()=>({...document.body.dataset})).catch(()=>null)},null,2));throw e;}finally{await b.close();}
