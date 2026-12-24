import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18837/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-intro-browser';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:960,height:540}}),errors=[],external=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:30000}),pose=()=>p.evaluate(()=>document.body.dataset.nativePose?.split(',').map(Number)),log=()=>p.locator('#log').textContent();
const start=async()=>{await p.goto(new URL('/xash/?shift-intro=1&debug=1&quality=0.6',base).href);await p.locator('#demo').click();};
const finished=async()=>{await p.waitForFunction(()=>document.body.dataset.shiftGreyboxReady==='true'&&document.body.dataset.nativePose,{},{timeout:60000});return {pose:await pose(),outcome:await p.locator('body').getAttribute('data-shift-intro'),goal:await p.locator('body').getAttribute('data-shift-intro-goal')};};
try{
 await start();await p.waitForFunction(()=>document.body.dataset.shiftIntro==='playing',{},{timeout:120000});
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/a_'),{},{timeout:15000});await shot('plaza');
 await p.waitForFunction(()=>document.querySelector('.arrival-intro-caption')?.textContent.includes('Иво:'),{},{timeout:15000});await shot('witness');
 await p.waitForFunction(()=>/HIVE_ACTOR_SEQUENCE 1 1/.test(document.querySelector('#log').textContent),{},{timeout:15000});await shot('walking');
 const full=await finished();assert.equal(full.outcome,'complete');assert.match(full.goal,/регистратору/);assert.equal(await p.locator('body').getAttribute('data-shift-intro-actors'),'7');const fullLog=await log();assert(new Set(fullLog.match(/HIVE_ACTOR_LOADED models\/hive\/a_[a-f0-9]+\.mdl/g)).size>=5);assert.match(fullLog,/HIVE_ACTOR_SEQUENCE 1 1/);await shot('after');console.log('full',full);
 await start();await p.locator('.arrival-skip').waitFor({timeout:120000});
 const hit=await p.locator('.arrival-skip').evaluate(n=>{const r=n.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {hit:h?.className,locked:!!document.pointerLockElement,modal:n.closest('dialog')?.open};});
 console.log('skip hit',hit);assert.equal(hit.hit,'arrival-skip');assert.equal(hit.locked,false);await p.locator('.arrival-skip').click({timeout:5000});const skip=await finished();assert.equal(skip.outcome,'skipped');assert.equal(skip.goal,full.goal);assert(Math.hypot(skip.pose[0]-full.pose[0],skip.pose[1]-full.pose[1])<1);console.log('skip',skip);
 await p.evaluate(()=>localStorage.setItem('hive.campaign.settings.v1',JSON.stringify({reduceMotion:true})));await start();const reduced=await finished();assert.equal(reduced.outcome,'reduced');assert.equal(reduced.goal,full.goal);assert(Math.hypot(reduced.pose[0]-full.pose[0],reduced.pose[1]-full.pose[1])<1);console.log('reduced',reduced);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',full,skip,reduced,errors,external,sockets},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external,log:await log().catch(()=>''),pose:await pose().catch(()=>null)},null,2));throw e;}finally{await b.close();}
