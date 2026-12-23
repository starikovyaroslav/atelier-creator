import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir} from 'node:fs/promises';
const output='mmo/xash/.build/hosted-test';await mkdir(output,{recursive:true});
const b=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1100,height:720}});
try{
 // This test uses the exact locally verified Uplink bytes as an upstream
 // network fixture. No demo is served by our protected backend.
 await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({path:'mmo/xash/view/runtime/demo.zip',headers:{'access-control-allow-origin':'*'},contentType:'application/zip'}));
 await p.goto('http://127.0.0.1:8775/');await p.waitForURL('**/xash/?online=1');
 await p.locator('#access').fill('wrong');await p.locator('#demo').click();
 await p.waitForFunction(()=>document.querySelector('#error').textContent.includes('Неверный код'));
 assert.equal(await p.locator('#demo').isEnabled(),true);
 await p.locator('#access').fill('local-e2e-only');await p.locator('#demo').click();
 await p.waitForFunction(()=>document.body.dataset.onlinePlayers==='1'||document.querySelector('#error').textContent,{},{timeout:120000});
 assert.equal(await p.locator('#error').textContent(),'');
 assert.equal(await p.locator('body').getAttribute('data-art'),'37');
 await p.waitForFunction(()=>document.querySelector('#log').textContent.includes('HIVE_RENDER_BRIDGE_V1')&&new Set(document.querySelector('#log').textContent.match(/HIVE_ACTOR_LOADED models\/hive\/art_[0-9]+\.mdl/g)||[]).size>=20,{},{timeout:120000});
 await p.waitForTimeout(2000);await p.screenshot({path:output+'/published-origin-simulation.png'});
 console.log('PASS: protected root workflow, wrong code/retry, verified upstream fixture, real native MMO + authored art.');
}finally{await b.close();}
