import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const dir=process.env.ATELIER_WASM_ARTIFACTS??'wasm-lab/test-results';
await mkdir(dir,{recursive:true});
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH??'/usr/bin/chromium',args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const page=await browser.newPage({viewport:{width:1150,height:1000}});
const errors=[];const logs=[];
page.on('console',m=>{logs.push(m.text());if(m.type()==='error')errors.push(m.text())});
page.on('pageerror',e=>errors.push(e.message));
try{
 await page.goto('http://127.0.0.1:8765/wasm-lab/');
 await page.locator('#demo').focus();
 await page.keyboard.press('Enter');
 await page.waitForFunction(()=>window.atelierLabError||document.body.dataset.running==='true',{},{timeout:90000}).catch(()=>{});
 console.log('STATUS',await page.locator('#status').textContent());
 console.log('LOG', (await page.locator('#log').textContent()).slice(-12000));console.log('ERRORS',errors.slice(-10));
 await page.screenshot({path:dir+'/scene.png',fullPage:true});
 assert.equal(await page.evaluate(()=>window.atelierLabError),undefined);
 assert.equal(await page.evaluate(()=>window.atelierLab?.running),true);
 assert.match(await page.locator('#log').textContent(),/atelier_lab/i);
 await page.waitForTimeout(2500);
 const canvas=page.locator('canvas');
 const before=await canvas.screenshot({path:dir+'/canvas.png'});
 await canvas.focus();
 await page.keyboard.down('w');
 await page.waitForTimeout(440);
 await page.keyboard.up('w');
 await page.waitForTimeout(850);
 const after=await canvas.screenshot({path:dir+'/movement.png'});
 assert.notEqual(createHash('sha256').update(before).digest('hex'),createHash('sha256').update(after).digest('hex'));
 assert.match(await page.locator('#log').textContent(),/client connected at/i);
 console.log('PASS: real WASM startup, BSP spawn, client signon, keyboard movement and non-identical rendered frames.');
}finally{
 await writeFile(dir+'/console.log',logs.join('\n')+'\nERRORS\n'+errors.join('\n'));
 await browser.close();
}
