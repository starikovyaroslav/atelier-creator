// Native gallery visual proof. Start from an independently verified entity-only
// BSP fixture, then inspect actual pointer-locked viewport and loaded models.
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS;
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],external=[],requests=[];
p.on('pageerror',e=>errors.push(e.message));
p.on('response',r=>{if(r.url().includes('/shift/gallery/'))requests.push({path:new URL(r.url()).pathname,status:r.status()});});
await p.route('**/*',r=>{if(new URL(r.request().url()).origin===new URL(base).origin)return r.continue();external.push(r.request().url());return r.abort();});
const report={errors,external,requests,scope:'Entity-only spawn fixture, actual native canvas; not a release or whole-route test'};
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=0&quality=.75&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1',base).href);
 await p.locator('#demo').click();
 await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);
 await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftGalleryCount==='6'&&['ph_toolchest','ph_commode'].every(id=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl')),{},{timeout:120000});
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
 await p.waitForTimeout(750);
 const pose=await p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));report.pose=pose;assert(pose.every(Number.isFinite));assert(Math.hypot(pose[0]/36-9.6,pose[1]/36+5.1)<1.2,'fixture spawn not used');
 await p.screenshot({path:out+'/service-gallery.png',timeout:60000});
 assert.equal(requests.filter(r=>r.status===200&&r.path.endsWith('.mdl')).length,2);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 report.status='pass';await writeFile(out+'/report.json',JSON.stringify(report,null,2));
}catch(e){await p.screenshot({path:out+'/failure.png',timeout:15000}).catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({...report,error:String(e)},null,2));throw e;}finally{await b.close();}
