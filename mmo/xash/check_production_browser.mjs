// Browser regression of the real WASM P1 experiments; no teleport/state writes.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const fixture=await readFile(process.env.HIVE_UPLINK_FIXTURE);
assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const out=process.env.HIVE_P1_ARTIFACTS||'mmo/xash/.build/p1-e2e';await mkdir(out,{recursive:true});
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18766/';
const hash=buf=>createHash('sha256').update(buf).digest('hex');
const reports=[];
async function open(path){
 const page=await browser.newPage({viewport:{width:720,height:480}}),errors=[];let sockets=0;
 page.on('pageerror',e=>errors.push(e.message));page.on('websocket',()=>sockets++);
 await page.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
 await page.goto(new URL(path,base).href);
 return {page,errors,socketCount:()=>sockets};
}
const shot=async(page,name)=>page.screenshot({path:out+'/'+name+'.png'});
const fpsMode=process.env.HIVE_P1_MODE||'all';
async function fpsTest(){
 const {page:p,errors,socketCount}=await open('/xash/?solo=1&campaign=1&fps=1&debug=1');
 try{
  await p.locator('#settings-menu').click();await p.locator('.camp-menu-settings select').selectOption('0.6');await p.locator('#settings-menu').click();
  await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.fpsReady==='true'&&document.body.dataset.fpsView,{},{timeout:120000});
  assert.equal(await p.locator('#error').textContent(),'');const before=await p.locator('body').getAttribute('data-fps-view');assert.equal(await p.locator('body').getAttribute('data-fps-self-hidden'),'true');
  console.log('FPS launch state',await p.evaluate(()=>({locked:document.pointerLockElement?.id,hidden:document.querySelector('.fps-capture').hidden,modal:!!document.querySelector('.camp-modal:not([hidden]),.npc-panel:not([hidden]),.quest-journal:not([hidden])'),visibility:document.visibilityState})));
  if(!await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))await p.locator('.fps-capture').click();
  await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
  if(await p.locator('body').getAttribute('data-fps-target')==='prefect'){
   await p.keyboard.press('e');await p.locator('.npc-panel:not([hidden])').waitFor();assert.match(await p.locator('.npc-name').textContent(),/Префект/);
   await p.waitForFunction(()=>document.pointerLockElement===null);await p.locator('.npc-close').click();await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
  }else throw Error('Initial context target not prefect');
  await p.mouse.move(410,235,{steps:5});await p.mouse.move(455,205,{steps:5});await p.waitForTimeout(500);
  let after=await p.locator('body').getAttribute('data-fps-view');
  let mouseSource='trusted CDP mouse movement';
  if(after===before){
   // Headless Chromium emits movementX/Y=0 with CDP absolute moves under lock.
   // Exercise the actual listener with explicit movement deltas, without
   // modifying its state or pretending to verify physical desktop input.
   mouseSource='synthetic relative event under real lock (hardware mouse unverified)';
   await p.evaluate(()=>window.dispatchEvent(new MouseEvent('mousemove',{movementX:45,movementY:24,bubbles:true})));
   await p.waitForFunction(v=>document.body.dataset.fpsView!==v,before,{timeout:15000});after=await p.locator('body').getAttribute('data-fps-view');
  }
  assert.notEqual(after,before);console.log('FPS relative mouse source',mouseSource);
  const pos0=Number(await p.locator('body').getAttribute('data-campaign-z'));const x0=Number(await p.locator('body').getAttribute('data-campaign-x'));
  await p.keyboard.down('w');try{await p.waitForFunction(({x,z})=>Math.hypot(+document.body.dataset.campaignX-x,+document.body.dataset.campaignZ-z)>.5,{x:x0,z:pos0},{timeout:30000});}finally{await p.keyboard.up('w');}
  await p.keyboard.press('i');await p.locator('.camp-modal:not([hidden])').waitFor();await p.waitForFunction(()=>!document.pointerLockElement);
  const stopped=await p.locator('body').getAttribute('data-campaign-z');await p.keyboard.down('w');await p.waitForTimeout(400);await p.keyboard.up('w');assert.equal(await p.locator('body').getAttribute('data-campaign-z'),stopped);
  await p.keyboard.press('Escape');await p.locator('.camp-modal').waitFor({state:'hidden'});await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
  await shot(p,'fps-context');assert.equal(socketCount(),0);assert.deepEqual(errors,[]);reports.push({part:'fps',before,after,mouseSource,errors,websockets:socketCount()});console.log('PASS first-person pointer lock, real keyboard move, modal releases, recapture',before,after);
 }catch(e){await shot(p,'fps-failed');console.log('FPS failed state',await p.evaluate(()=>({locked:document.pointerLockElement?.id,hidden:document.querySelector('.fps-capture')?.hidden,visibility:document.visibilityState,body:{...document.body.dataset},log:document.querySelector('#log').textContent.slice(-3000)})));throw e;}finally{await p.close();}
}
async function labTest(materials='1',walk=true){
 const {page:p,errors,socketCount}=await open('/xash/?lab=1&materials='+materials+'&debug=1');
 try{
  await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.labReady==='true'&&document.body.dataset.labPose,{},{timeout:120000});
  assert.equal(await p.locator('#error').textContent(),'');assert.equal(await p.locator('body').getAttribute('data-hive-map'),'hive_material_lab');
  const pose=async()=>await p.evaluate(()=>document.body.dataset.labPose.split(',').map(Number));
  const start=await pose();console.log('LAB start',start);
  await p.locator('canvas').click({position:{x:360,y:240}});await p.waitForTimeout(300);console.log('LAB after capture',await p.evaluate(()=>({locked:document.pointerLockElement?.id,focus:document.activeElement?.id,pose:document.body.dataset.labPose})));
  const initial=await shot(p,'lab-'+materials+'-start');
  // Native movement uses the original engine collision, not a JavaScript teleport.
  const hold=async(key,condition,timeout=30000)=>{await p.keyboard.down(key);try{await p.waitForFunction(condition,{}, {timeout});}finally{await p.keyboard.up(key);}await p.waitForTimeout(250);};
  if(walk){
    await hold('d',()=>+document.body.dataset.labPose.split(',')[0]>145);console.log('LAB strafe',await pose());
    await hold('w',()=>+document.body.dataset.labPose.split(',')[2]>135);
    const upper=await pose();console.log('LAB up',upper);assert.ok(upper[2]>135);
    await hold('w',()=>+document.body.dataset.labPose.split(',')[1]>70);
    await shot(p,'lab-upper');await p.keyboard.press('l');
    await p.waitForFunction(()=>document.body.dataset.labLight==='1');
    await shot(p,'lab-upper-light');
    await hold('s',()=>+document.body.dataset.labPose.split(',')[2]<52);
    const lower=await pose();console.log('LAB down',lower);assert.ok(lower[2]<52);
    // Reaching the same X/Y footprint below the deck is an actual lower floor.
    async function walkTo(x,y,tolerance=19){
      for(let i=0;i<50;i++){
       const [px,py,,_,yaw]=await pose(),dx=x-px,dy=y-py;
       if(Math.hypot(dx,dy)<tolerance)return;
       const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a);
       const keys=[];if(Math.abs(fore)>tolerance*.5)keys.push(fore>0?'w':'s');if(Math.abs(right)>tolerance*.5)keys.push(right>0?'d':'a');
       for(const key of keys)await p.keyboard.down(key);
       await p.waitForTimeout(Math.min(260,Math.max(100,Math.hypot(dx,dy)*1.5)));
       for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(160);
      }
      throw Error('Walk target not reached '+JSON.stringify({x,y,actual:await pose()}));
    }
    await walkTo(0,108);const beneath=await pose();assert.ok(beneath[2]<52);
    await walkTo(0,-135);await walkTo(-252,-135);await walkTo(-252,-48);
    for(let i=0;i<20;i++){
      const yaw=(await pose())[4],delta=((90-yaw+540)%360)-180;if(Math.abs(delta)<7)break;
      const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(110,Math.max(35,Math.abs(delta)*2)));await p.keyboard.up(key);await p.waitForTimeout(180);
    }
    await p.keyboard.down('w');await p.waitForTimeout(800);await p.keyboard.up('w');await p.waitForTimeout(200);const blocked=await pose();assert.ok(blocked[1]<0,'closed door blocked route '+blocked);
    await p.keyboard.press('e');await p.waitForTimeout(1600);
    await hold('w',()=>+document.body.dataset.labPose.split(',')[1]>25,15000);
    const through=await pose();await shot(p,'lab-door');assert.ok(through[1]>25);console.log('LAB door',blocked,through);
    reports.push({part:'lab-movement',start,upper,lower,beneath,blocked,through});
  }
  const log=await p.locator('#log').textContent();const matched=log.split('\n').filter(l=>/hive_material_lab\.bsp:LAB_/.test(l));
  if(materials==='1'){assert.equal(matched.filter(l=>/:LAB_[A-Z]+ tex replacement.*OK/.test(l)).length,6);assert.ok(matched.some(l=>/:LAB_SIGNAL_luma tex replacement.*OK/.test(l)));}
  reports.push({part:'lab-'+materials,initial:hash(initial),matched:matched.slice(0,40),errors,websockets:socketCount()});await writeFile(out+'/lab-'+materials+'.log',log);assert.deepEqual(errors,[]);assert.equal(socketCount(),0);
 }catch(e){await shot(p,'lab-failed');console.log('LAB failed',await p.evaluate(()=>({locked:document.pointerLockElement?.id,focus:document.activeElement?.id,pose:document.body.dataset.labPose,log:document.querySelector('#log').textContent.slice(-3000)})));throw e;}finally{await p.close();}
}
async function normalTest(enabled){
 const {page:p,errors,socketCount}=await open('/xash/?lab=1&materials=1&materialview=1&normals='+(enabled?'1':'0')+'&debug=1');
 try{
  await p.locator('#demo').click();await p.waitForFunction(()=>document.body.dataset.labReady==='true'&&document.body.dataset.labPose,{},{timeout:120000});
  if(enabled){await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_NORMAL_SHADER_ACTIVE'),{},{timeout:30000});}
  await p.waitForTimeout(700);await shot(p,enabled?'normal-left':'flat-left');
  await p.locator('canvas').focus();await p.keyboard.press('l');await p.waitForFunction(()=>document.body.dataset.labLight==='1');await p.waitForTimeout(700);
  await shot(p,enabled?'normal-right':'flat-right');
  const log=await p.locator('#log').textContent(),loaded=log.split('\n').filter(l=>l.includes('HIVE_NORMAL_LOADED'));await writeFile(out+'/'+(enabled?'normal':'flat')+'.log',log);
  assert.equal(loaded.length,enabled?6:0);if(enabled)assert.match(log,/HIVE_NORMAL_SHADER_ACTIVE/);else assert.doesNotMatch(log,/HIVE_NORMAL_SHADER_ACTIVE/);
  assert.deepEqual(errors,[]);assert.equal(socketCount(),0);reports.push({part:'normal-ab',enabled,loaded,errors});
 }catch(e){await shot(p,'normal-failed');console.log('Normal lab failure '+(await p.locator('#log').textContent()).slice(-5000));throw e;}finally{await p.close();}
}
try{if(fpsMode==='all'||fpsMode==='fps')await fpsTest();if(fpsMode==='all'||fpsMode==='lab'){await labTest('1',true);await labTest('0',false);}if(fpsMode==='renderer')await labTest('1',false);if(fpsMode==='normals'){await normalTest(false);await normalTest(true);}console.log(JSON.stringify(reports,null,2));await writeFile(out+'/report-'+fpsMode+'.json',JSON.stringify(reports,null,2));}finally{await browser.close();}
