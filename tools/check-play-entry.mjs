// One-click handoff without relying on a browser popup. Checks the rendered
// controls and automatic third-person mode, with a real WASM run.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir} from 'node:fs/promises';
const output=process.env.ATELIER_WASM_ARTIFACTS??'wasm-lab/test-results/play-entry';
await mkdir(output,{recursive:true});
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const ctx=await browser.newContext({viewport:{width:1200,height:800}});
try{
 const page=await ctx.newPage();await page.goto('http://127.0.0.1:8765/index.html');
 await page.waitForSelector('body[data-ready="true"]',{timeout:60000});
 const play=page.getByRole('button',{name:'Играть',exact:true});assert.equal(await play.isVisible(),true);
 const box=await play.boundingBox();assert.ok(box.y<100&&box.y+box.height<800);
 await page.locator('[data-head="robot"]').click();
 await page.locator('#control-height').evaluate(el=>{el.value=178;el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));});
 // Failure stays in editor and lets the user retry the very same button.
 await page.route('**/model-export.js?*',route=>route.abort());await play.click();
 await page.waitForFunction(()=>document.querySelector('#play-feedback').textContent.includes('Не удалось'));
 assert.equal(await play.isEnabled(),true);await page.unroute('**/model-export.js?*');
 await page.screenshot({path:output+'/editor.png'});
 await play.click();await page.waitForURL('**/wasm-lab/?play=1',{timeout:60000});
 assert.equal(ctx.pages().length,1);assert.equal(await page.locator('#player-mode').isChecked(),true);
 const start=page.getByRole('button',{name:'Начать игру',exact:true});
 assert.equal(await start.isVisible(),true);await page.screenshot({path:output+'/launch.png'});
 await start.click();await page.waitForFunction(()=>document.body.dataset.running==='true'||window.atelierLabError,{},{timeout:90000});
 assert.equal(await page.evaluate(()=>window.atelierLabError),undefined);
 assert.equal(await page.locator('body').getAttribute('data-player-mode'),'thirdperson');
 assert.equal(await page.locator('#launch-panel').isVisible(),false);
 await page.waitForTimeout(2000);await page.screenshot({path:output+'/playing.png'});
 await page.evaluate(()=>document.exitPointerLock());
 const back=page.getByRole('link',{name:'К персонажу'});await back.focus();await page.keyboard.press('Enter');
 await page.waitForURL('**/index.html');await page.waitForSelector('body[data-ready="true"]',{timeout:60000});
 assert.equal(await page.locator('[data-head="robot"]').getAttribute('aria-pressed'),'true');
 assert.equal(await page.locator('#control-height').inputValue(),'178');assert.equal(await page.locator('#undo').isEnabled(),true);
 console.log('PASS: visible Play, export failure recovery, same-tab startup, default avatar, return restores character and undo');
}finally{await ctx.close();await browser.close();}
