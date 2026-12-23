import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const out=process.env.HIVE_XASH_ARTIFACTS??'mmo/xash/.build/avatars';
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await browser.newPage({viewport:{width:1100,height:720}});
try{
 await p.goto('http://127.0.0.1:8766/atelier/v10/?game=1&xash=1');
 await p.waitForSelector('body[data-ready="true"]',{timeout:120000});
 // Real current Hive editor: male + felinid + original guard kit.
 await p.locator('[data-parameter="bodyType"][data-value="male"]').click();
 await p.locator('[data-head="felinid"]').click();
 await p.getByRole('tab',{name:'Одежда'}).click();
 await p.locator('[data-parameter="kit"][data-value="guard"]').click();
 await p.locator('#enter-xash').click();await p.waitForURL('**/xash/?avatar=1',{timeout:120000});
 if(process.env.HIVE_TEST_BRIDGE==='1') await p.goto('http://127.0.0.1:8766/xash/?avatar=1&bridge=1');
 const saved=await p.evaluate(async()=>{const {getAppearance}=await import('/atelier/v10/src/goldsrc/transfer.mjs');const a=await getAppearance();return {state:a.state,stats:a.stats}});
 assert.equal(saved.state.head,'felinid');assert.equal(saved.state.bodyType,'male');assert.equal(saved.state.kit,'guard');assert.ok(saved.stats.bones>=18);
 await p.locator('#demo').focus();await p.keyboard.press('Enter');
 await p.waitForFunction(()=>document.body.dataset.running==='true'||document.querySelector('#error').textContent,{},{timeout:90000});
 assert.equal(await p.locator('#error').textContent(),'');assert.equal(await p.locator('body').getAttribute('data-avatar'),'felinid');
 await p.waitForTimeout(2200);await p.locator('canvas').screenshot({path:out+'/felinid-male-guard.png'});
 const log=await p.locator('#log').textContent();if(process.env.HIVE_TEST_BRIDGE==='1'){assert.match(log,/HIVE_RENDER_BRIDGE_V1/);assert.match(log,/HIVE_ACTOR_LOADED models\/hive\/local\.mdl/i);}
 else assert.match(log,/loading models\/player\/hive\/hive\.mdl/i);
 await writeFile(out+'/stats.json',JSON.stringify(saved,null,2));
 console.log('PASS: real Hive editor male, felinid and guard kit → MDL → full viewport Xash map.');
}finally{await browser.close();}
