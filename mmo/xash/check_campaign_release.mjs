// Exact final static build: desktop warmup, mobile coarse-pointer, and legacy baseline.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const fixture=await readFile(process.env.HIVE_UPLINK_FIXTURE);
assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18766/';
const legacy=process.env.HIVE_BASELINE_URL||'http://127.0.0.1:18767/';
const out=process.env.HIVE_CAMPAIGN_ARTIFACTS||'mmo/xash/.build/rpg-final-smoke';await mkdir(out,{recursive:true});
const results={};
async function make(opts){
 const p=await browser.newPage(opts),errors=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);p.on('dialog',async d=>{errors.push(d.message());await d.dismiss();});
 await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
 return {p,check:()=>{assert.deepEqual(errors,[]);assert.equal(sockets,0);}};
}
async function metrics(p){
 const values=await p.evaluate(()=>new Promise(resolve=>{let last=performance.now(),count=0;const frames=[];function next(t){if(count++>1)frames.push(t-last);last=t;if(count>=42)resolve(frames);else requestAnimationFrame(next);}requestAnimationFrame(next);}));
 const s=[...values].sort((a,b)=>a-b),avg=values.reduce((a,b)=>a+b,0)/values.length;return {fps:1000/avg,p50ms:s[Math.floor(s.length*.5)],p95ms:s[Math.floor(s.length*.95)]};
}
try{
 // Same 432x288 physical rendering resolution for baseline and new low mode.
 const old=await make({viewport:{width:432,height:288}});let t=Date.now();
 await old.p.goto(new URL('/xash/?solo=1',legacy).href);await old.p.locator('#demo').click();await old.p.locator('#questHud').waitFor({timeout:120000});
 results.baseline={launchMs:Date.now()-t,initial:await metrics(old.p)};
 await old.p.waitForFunction(()=>Number(document.body.dataset.onlineActors)>=4,{},{timeout:60000});
 results.baseline.warm=await metrics(old.p);console.log('Baseline',JSON.stringify(results.baseline));await writeFile(out+'/results.json',JSON.stringify(results,null,2));old.check();await old.p.close();
 const desktop=await make({viewport:{width:720,height:480}}),p=desktop.p;
 await p.goto(base);await p.waitForURL(/solo=1&campaign=1/);await p.goto(new URL('/xash/?solo=1&campaign=1&debug=1',base).href);
 await p.locator('#settings-menu').click();await p.locator('.camp-menu-settings select').selectOption('0.6');await p.locator('#settings-menu').click();
 await p.screenshot({path:out+'/menu.png'});t=Date.now();await p.locator('#demo').click();
 await p.waitForFunction(()=>document.body.dataset.campaignStage==='arrival'&&document.body.dataset.campaignX!=null,{},{timeout:120000});
 results.campaign={launchMs:Date.now()-t,initial:await metrics(p)};
 await p.waitForFunction(()=>Number(document.body.dataset.bakedAvatars)>=5,{},{timeout:60000});
 results.campaign.warm=await metrics(p);results.campaign.baked=Number(await p.locator('body').getAttribute('data-baked-avatars'));results.campaign.audio=await p.locator('body').getAttribute('data-campaign-audio');console.log('Campaign',JSON.stringify(results.campaign));await writeFile(out+'/results.json',JSON.stringify(results,null,2));
 await p.locator('canvas').focus();await p.keyboard.press('j');await p.locator('.quest-journal').waitFor({state:'visible'});await p.keyboard.press('Escape');await p.locator('.quest-journal').waitFor({state:'hidden'});
 assert.equal(await p.locator('.camp-modal').isVisible(),false);
 await p.keyboard.press('m');await p.locator('.camp-map-panel svg').waitFor();await p.keyboard.press('Escape');
 await p.locator('.camp-modal').waitFor({state:'hidden'});await p.screenshot({path:out+'/desktop.png'});await p.getByRole('link',{name:'Персонаж',exact:true}).click();
 await p.waitForURL(/atelier\/v10\/\?game=1&solo=1&campaign=1/);await p.locator('#enter-world:enabled').waitFor({timeout:120000});
 await p.locator('#enter-world').click();await p.waitForURL(/appearanceEdited=1/);assert.equal(await p.locator('#continue-game').isEnabled(),true);await p.locator('#demo').click();assert.equal(await p.locator('#demo').textContent(),'Начать заново');results.campaign.editorRoundtrip=true;results.campaign.resetConfirmation=true;desktop.check();await p.close();
 const mobile=await make({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true}),m=mobile.p;
 await m.goto(new URL('/xash/?solo=1&campaign=1&debug=1',base).href);
 await m.locator('#settings-menu').tap();await m.locator('.camp-menu-settings select').selectOption('0.6');await m.locator('#settings-menu').tap();await m.locator('#demo').tap();
 await m.waitForFunction(()=>document.body.dataset.campaignStage==='arrival'&&document.body.dataset.campaignX!=null,{},{timeout:120000});
 await m.locator('.touch-controls').waitFor({state:'visible'});
 assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 async function tap(locator){await locator.waitFor({state:'visible'});const box=await locator.boundingBox();assert.ok(box);const point={x:box.x+box.width/2,y:box.y+box.height/2};assert.equal(await locator.evaluate((node,p)=>node.contains(document.elementFromPoint(p.x,p.y)),point),true);await m.touchscreen.tap(point.x,point.y);}
 await tap(m.getByRole('button',{name:'Карта',exact:true}));await m.locator('.camp-map-panel svg').waitFor();
 await tap(m.locator('.camp-modal .camp-close'));
 await tap(m.getByRole('button',{name:'Инвентарь',exact:true}));await m.getByRole('dialog').waitFor();
 await tap(m.locator('.camp-modal .camp-close'));
 await m.locator('.touch-controls button[data-key=KeyW]').waitFor();const target=await m.locator('.touch-controls button[data-key=KeyW]').boundingBox();
 const touchPoint={x:target.x+target.width/2,y:target.y+target.height/2};assert.equal(await m.locator('.touch-controls button[data-key=KeyW]').evaluate((node,p)=>node.contains(document.elementFromPoint(p.x,p.y)),touchPoint),true);
 const cdp=await m.context().newCDPSession(m);await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[touchPoint]});
 try{await m.locator('.quest-action.in-range').waitFor({timeout:30000});}finally{await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});}
 await tap(m.locator('.quest-action'));await m.waitForFunction(()=>document.body.dataset.campaignStage==='seal',{},{timeout:30000});
 await m.screenshot({path:out+'/mobile.png'});results.mobile={viewport:'390x844 coarse-pointer Chromium emulation',stage:'seal',baked:Number(await m.locator('body').getAttribute('data-baked-avatars')),audio:await m.locator('body').getAttribute('data-campaign-audio')};mobile.check();await m.close();
 await writeFile(out+'/results.json',JSON.stringify(results,null,2));console.log('PASS final static release smoke',JSON.stringify(results));
}finally{await browser.close();}
