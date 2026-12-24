// Actual native material proof: use original 3D BSP and measured external
// materials, no generated image and no overlay mockup.
import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';import assert from 'node:assert/strict';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS;await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],requests=[],events=[];
p.on('pageerror',e=>errors.push(e.message));p.on('response',r=>{if(r.url().includes('/shift/materials/'))requests.push({url:new URL(r.url()).pathname,status:r.status()});});p.on('console',msg=>{const t=msg.text();if(/material|HIVE_SHIFT|HIVE_NATIVE_POSE/i.test(t))events.push(t);});
await p.route('**/*',r=>new URL(r.request().url()).origin===new URL(base).origin?r.continue():r.abort());
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc='+ (process.env.HIVE_MOVING_NPCS==='1'?'1&npcProbe=1':'0') +'&quality=.75&debug=1'+(process.env.HIVE_READY_PROPS==='1'?'&readyProps=1':'')+(process.env.HIVE_RECONSTRUCTION==='1'?'&reconstruction=1':'')+(process.env.HIVE_RECONSTRUCTION_FX==='1'?'&reconstructionFx=1':'')+(process.env.HIVE_INDUSTRIAL_PROPS==='1'?'&industrialProps=1':'')+(process.env.HIVE_SHRINE_ART==='1'?'&shrineArt=1':'')+(process.env.HIVE_GALLERY_ART==='1'?'&galleryArt=1':''),base).href);await p.locator('#demo').click();await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000});await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
 if(process.env.HIVE_GALLERY_ART==='1'){
  await p.waitForFunction(()=>document.body.dataset.shiftGalleryCount==='6'&&['ph_toolchest','ph_commode'].every(id=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl')),{},{timeout:30000});
  events.push('Actual gallery: 6 static slots; ph_toolchest and ph_commode loaded by native engine');
 }
 const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));await p.waitForTimeout(300);await p.screenshot({path:out+'/entry.png',timeout:60000});
 // Native keyboard; wait for actual pose before releasing input.
 await p.keyboard.down('w');try{await p.waitForFunction(()=>Number(document.body.dataset.nativePose.split(',')[1])>=-620,{},{timeout:20000});}finally{await p.keyboard.up('w');}
 await p.waitForTimeout(250);await p.screenshot({path:out+'/plaza.png',timeout:60000});const camera=await pose();
 if(process.env.HIVE_RECONSTRUCTION==='1'){
  assert.equal(await p.locator('body').getAttribute('data-shift-lore-count'),process.env.HIVE_EXPECT_LORE_COUNT||(process.env.HIVE_INDUSTRIAL_PROPS==='1'?'11':'14'));
  assert.match(await p.locator('#log').textContent(),/HIVE_ACTOR_LOADED models\/hive\/hive_aquila_large.mdl/);
  await p.keyboard.down('w');try{await p.waitForFunction(()=>Number(document.body.dataset.nativePose.split(',')[1])>=-305,{},{timeout:25000});}finally{await p.keyboard.up('w');}
  await p.waitForTimeout(350);await p.screenshot({path:out+'/shrine-close.png',timeout:60000});
  const shrine=await pose();events.push('Actual shrine camera '+shrine.join(','));
 }
 if(process.env.HIVE_SHRINE_ART==='1')for(const id of ['AT_MARBLE','AT_MOSAIC','AT_MEDIEVAL'])for(const suffix of ['','_normal'])assert(requests.some(r=>r.url.endsWith('/'+id+suffix+'.tga')&&r.status===200),id+suffix);assert(requests.some(r=>r.url.endsWith('/AT_FLOOR_normal.tga')&&r.status===200));assert(requests.some(r=>r.url.endsWith('/AT_STONE.tga')&&r.status===200));if(process.env.HIVE_READY_PROPS==='1'){assert.equal(await p.locator('body').getAttribute('data-shift-ready-props-count'),'14');assert.match(await p.locator('#log').textContent(),/HIVE_ACTOR_LOADED models\/hive\/ph_gate.mdl/);}if(process.env.HIVE_INDUSTRIAL_PROPS==='1'){assert.equal(await p.locator('body').getAttribute('data-shift-industrial-count'),'9');const log=await p.locator('#log').textContent();for(const id of ['ph_saint','ph_cart','ph_barrel'])assert.match(log,new RegExp('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl'));}if(process.env.HIVE_RECONSTRUCTION_FX==='1'){const log=await p.locator('#log').textContent();assert.match(log,/HIVE_RECONSTRUCTION_FX 1/);assert.match(log,/HIVE_RECONSTRUCTION_FOG 1/);
 if(process.env.HIVE_FX_TOGGLE==='1'){
  await p.keyboard.press('Escape');
  const toggle=p.getByLabel('Динамические свет и эффекты');
  await toggle.waitFor({state:'visible',timeout:15000});
  await toggle.uncheck();
  await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_RECONSTRUCTION_FOG 0'),{},{timeout:15000});
  await toggle.check();
  await p.waitForFunction(()=>document.querySelector('#log').textContent.split('HIVE_RECONSTRUCTION_FOG 1').length>=3,{},{timeout:15000});
  events.push('Native effect preference: fog 1 -> 0 -> 1');
  await p.keyboard.press('Escape');
 }
 }assert.deepEqual(errors,[]);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',camera,requests,events,errors,scope:'Actual native BSP and measured companion textures. Visual review separate.'},null,2));
}catch(e){await p.screenshot({path:out+'/failure.png',timeout:10000}).catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,requests,events},null,2));throw e;}finally{await b.close();}
