// Entry-point failure cases and orientation change, separate from full quest runs.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const fixture=await readFile(process.env.HIVE_UPLINK_FIXTURE);
assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const url=new URL('/xash/?solo=1&campaign=1&debug=1',process.env.HIVE_SOLO_URL||'http://127.0.0.1:18766/').href;
const upstream='https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip';
const b=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
try{
 let p=await b.newPage({viewport:{width:720,height:480}});
 await p.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...args){return type==='webgl2'?null:original.call(this,type,...args);};});
 await p.goto(url);await p.locator('#demo').click();await p.locator('#error').waitFor({state:'visible'});
 assert.match(await p.locator('#error').textContent(),/WebGL 2 недоступен/);assert.equal(await p.locator('#demo').isEnabled(),true);await p.close();
 p=await b.newPage({viewport:{width:720,height:480}});await p.route(upstream,r=>r.abort('failed'));await p.goto(url);await p.locator('#demo').click();await p.locator('#error').waitFor({state:'visible'});
 assert.equal(await p.locator('#archive-recovery').isVisible(),true);assert.equal(await p.locator('#demo').isEnabled(),true);await p.close();
 p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
 await p.route(upstream,r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
 await p.goto(url);await p.locator('#demo').tap();await p.waitForFunction(()=>document.body.dataset.campaignStage==='arrival'&&document.body.dataset.campaignX!=null,{},{timeout:120000});
 for(const [width,height] of [[844,390],[390,844]]){
   await p.setViewportSize({width,height});await p.waitForFunction(v=>innerWidth===v[0]&&innerHeight===v[1],[width,height],{timeout:15000});
   assert.equal(await p.locator('body').getAttribute('data-campaign-stage'),'arrival');assert.ok(await p.locator('.touch-controls').isVisible());
   const card=await p.locator('.camp-tools').boundingBox();assert.ok(card.x>=0&&card.x+card.width<=width+1);
 }
 console.log('PASS WebGL unsupported, failed demo recovery, mobile landscape/portrait without progression loss');
}finally{await b.close();}
