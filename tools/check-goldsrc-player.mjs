import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const output=process.env.ATELIER_WASM_ARTIFACTS??'wasm-lab/test-results/player';
await mkdir(output,{recursive:true});
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const ctx=await browser.newContext({viewport:{width:1250,height:1000}});
if(process.env.ATELIER_HOSTED_TEST_FIXTURES==='1'){
 // Exercise hosted-mode Blob/WASM and hash verification without relying on live network
 // in offline test environments. This is not a live upstream availability check.
 const resources={
  'hl/uplink.zip':'demo.zip',
  'xash3d-fwgs/dist/xash.wasm':'xash.wasm',
  'xash3d-fwgs/dist/filesystem_stdio.wasm':'filesystem_stdio.wasm',
  'xash3d-fwgs/dist/libref_webgl2.wasm':'libref_webgl2.wasm',
  'xash3d-fwgs/dist/libmenu.wasm':'libmenu.wasm',
  'xash3d-fwgs/dist/valve/extras.pk3':'extras.pk3',
  'hlsdk-portable/dist/valve/dlls/hl_emscripten_wasm32.wasm':'hl_emscripten_wasm32.wasm',
  'hlsdk-portable/dist/valve/cl_dlls/client_emscripten_wasm32.wasm':'client_emscripten_wasm32.wasm'
 };
 const prefix='https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/';
 await ctx.route(prefix+'**',async route=>{
  const name=resources[route.request().url().slice(prefix.length)];if(!name)return route.abort();
  await route.fulfill({path:'wasm-lab/runtime/'+name,headers:{'access-control-allow-origin':'*'},contentType:name.endsWith('.wasm')?'application/wasm':'application/octet-stream'});
 });
}
try{
 const p=await ctx.newPage();await p.goto('http://127.0.0.1:8765/index.html');await p.waitForSelector('body[data-ready="true"]',{timeout:60000});
 await p.locator('[data-head="robot"]').click();await p.getByRole('tab',{name:'Лицо',exact:true}).click();
 await p.locator('[data-parameter="robotShape"][data-value="angular"]').click();
 await p.locator('#export-goldsrc').click();await p.waitForFunction(()=>document.querySelector('#status').textContent.includes('Образ GoldSrc сохранён'),{},{timeout:60000});
 const [lab]=await Promise.all([ctx.waitForEvent('page'),p.locator('#open-goldsrc').click()]);
 const logs=[];lab.on('console',m=>logs.push(m.text()));lab.on('pageerror',e=>logs.push('ERROR: '+e.message));
 await lab.waitForLoadState('domcontentloaded');await lab.locator('#advanced summary').click();await lab.locator('#player-mode').check();await lab.locator('#demo').focus();await lab.keyboard.press('Enter');await lab.waitForFunction(()=>window.atelierLabError||document.body.dataset.running==='true',{},{timeout:90000});
 assert.equal(await lab.evaluate(()=>window.atelierLabError),undefined);
 assert.equal(await lab.locator('body').getAttribute('data-player-mode'),'thirdperson');
 await lab.waitForTimeout(3000);const canvas=lab.locator('canvas');
 const first=await canvas.screenshot({path:output+'/player-idle.png'});await canvas.focus();await lab.keyboard.down('w');await lab.waitForTimeout(350);await lab.keyboard.up('w');await lab.waitForTimeout(700);
 const second=await canvas.screenshot({path:output+'/player-move.png'});
 assert.notEqual(createHash('sha256').update(first).digest('hex'),createHash('sha256').update(second).digest('hex'));
 const originalRevision=await lab.locator('body').getAttribute('data-revision');
 await p.bringToFront();await p.locator('[data-head="human"]').click();
 await p.locator('#export-goldsrc').click();await p.waitForFunction(()=>document.querySelector('#status').textContent.includes('Образ GoldSrc сохранён'),{},{timeout:60000});
 await lab.bringToFront();await lab.evaluate(()=>document.exitPointerLock());await lab.locator('#apply-latest').focus();await lab.keyboard.press('Enter');
 await lab.waitForFunction(prev=>document.body.dataset.running==='true'&&document.body.dataset.revision!==prev,originalRevision,{timeout:35000});
 await lab.waitForTimeout(2000);
 await canvas.screenshot({path:output+'/player-refreshed.png'});
 const log=await lab.locator('#log').textContent();assert.match(log,/client connected at/i);assert.match(log,/loading models\/player\/atelier\/atelier\.mdl/i);assert.match(log,/loading models\/player\/atelier000001\/atelier000001\.mdl/i);await writeFile(output+'/console.log',logs.join('\n')+'\n'+log);
 console.log('PASS: third-person avatar startup, W movement and same-instance appearance replacement');
}catch(e){console.log('FAIL',e.message);throw e;}finally{await ctx.close();await browser.close();}
