// Test the real user-facing editor → game path, not a synthetic test harness.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const output=process.env.ATELIER_WASM_ARTIFACTS??'wasm-lab/test-results/game-flow';
await mkdir(output,{recursive:true});
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const ctx=await browser.newContext({viewport:{width:1250,height:1000}});
try {
 const page=await ctx.newPage();await page.goto('http://127.0.0.1:8765/index.html');
 await page.waitForSelector('body[data-ready="true"]',{timeout:60000});
 const height=page.locator('#control-height');await height.evaluate(e=>{e.value=177;e.dispatchEvent(new Event('input',{bubbles:true}));});
 await page.locator('[data-head="robot"]').click();
 // Start with an intentionally missing build chunk; subsequent retry must succeed.
 await page.route('**/model-export.js?*',route=>route.abort());
 await page.locator('#export-goldsrc').click();
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Не удалось'));
 assert.equal(await page.locator('#export-goldsrc').isEnabled(),true);
 await page.unroute('**/model-export.js?*');
 await page.locator('#export-goldsrc').click();
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Образ GoldSrc сохранён'),{},{timeout:60000});
 assert.equal(await page.locator('#open-goldsrc').isVisible(),true);
 const saved=await page.evaluate(async()=>{
  const {getAppearance}=await import('/src/goldsrc/transfer.mjs');const a=await getAppearance();
  return {head:a.state.head,height:a.state.height,stats:a.stats,bytes:a.bytes.length};
 });
 assert.equal(saved.head,'robot');assert.equal(saved.height,177);
 await page.screenshot({path:output+'/editor-export.png'});
 const [lab]=await Promise.all([ctx.waitForEvent('page'),page.locator('#open-goldsrc').click()]);
 await lab.waitForLoadState('domcontentloaded');await lab.locator('#demo').focus();await lab.keyboard.press('Enter');
 await lab.waitForFunction(()=>window.atelierLabError||document.body.dataset.running==='true',{},{timeout:90000});
 assert.equal(await lab.evaluate(()=>window.atelierLabError),undefined);
 assert.equal(await lab.locator('body').getAttribute('data-appearance'),'custom');
 await lab.waitForTimeout(2000);await lab.locator('canvas').screenshot({path:output+'/game.png'});
 const oldRevision=await lab.locator('body').getAttribute('data-revision');
 await page.bringToFront();assert.equal(await height.inputValue(),'177');
 assert.equal(await page.locator('[data-head="robot"]').getAttribute('aria-pressed'),'true');
 // Change the appearance while the original game tab is still alive.
 await page.locator('[data-head="human"]').click();await page.locator('#export-goldsrc').click();
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('Образ GoldSrc сохранён'),{},{timeout:60000});
 await lab.bringToFront();await lab.locator('#advanced summary').click();await lab.locator('#animation').selectOption('walk');
 await lab.locator('#apply-latest').click();
 try{await lab.waitForFunction(prev=>document.body.dataset.running==='true'&&document.body.dataset.revision!==prev,oldRevision,{timeout:35000});}catch(e){console.log('REFRESH STATUS',await lab.locator('#status').textContent());console.log('REFRESH LOG',(await lab.locator('#log').textContent()).slice(-10000));await lab.screenshot({path:output+'/refresh-failed.png'});throw e;}
 assert.match(await lab.locator('body').getAttribute('data-map'),/^atelier_u/);
 assert.equal(await lab.locator('body').getAttribute('data-animation'),'walk');
 assert.match(await lab.locator('#appearance').textContent(),/человек/);
 await lab.waitForTimeout(1800);await lab.locator('canvas').screenshot({path:output+'/game-refreshed.png'});
 await lab.close();
 console.log('PASS: editor UI, failed export recovery, handoff, same-instance model/animation refresh, editor preserved');
 await writeFile(output+'/result.json',JSON.stringify(saved,null,2));
}finally{await ctx.close();await browser.close();}
