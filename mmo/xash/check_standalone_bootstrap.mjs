// Never load external game data during this probe.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18797/';
const out=process.env.HIVE_BOOTSTRAP_ARTIFACTS||'mmo/xash/.build/standalone-probe';
await mkdir(out,{recursive:true});
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const page=await browser.newPage({viewport:{width:720,height:480}}),external=[],errors=[];
await page.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
page.on('pageerror',e=>errors.push(e.message));
try{
 await page.goto(new URL('/xash/?atrium=1&story=1&quality=0.6&debug=1',base).href);
 await page.locator('#demo').click();
 for(let i=0;i<45;i++){
  const snap=await page.evaluate(()=>({data:{...document.body.dataset},error:document.querySelector('#error').textContent,log:document.querySelector('#log').textContent}));
  await writeFile(out+'/latest.json',JSON.stringify({...snap,external,errors},null,2));
  if(snap.data.arrivalReady==='true'||snap.error||snap.log.includes('Sys_Error')||errors.length)break;
  await page.waitForTimeout(2000);
 }
 const body=await page.evaluate(()=>({data:{...document.body.dataset},error:document.querySelector('#error').textContent,log:document.querySelector('#log').textContent}));
 await page.screenshot({path:out+'/boot.png'});await writeFile(out+'/report.json',JSON.stringify({...body,external,errors},null,2));console.log(body.log.slice(-8000));
 assert.equal(body.error,'');assert.equal(body.data.bootstrap,'original');assert.equal(body.data.arrivalReady,'true');assert.match(body.log,/HIVE_ORIGINAL_BOOTSTRAP_NATIVE/);
 assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
 console.log('PASS original data boot, zero external requests');
}catch(e){const body=await page.evaluate(()=>({data:{...document.body.dataset},error:document.querySelector('#error')?.textContent,log:document.querySelector('#log')?.textContent}));await writeFile(out+'/report.json',JSON.stringify({...body,external,errors},null,2));console.log(body.log?.slice(-8000));throw e;}
finally{await browser.close();}
