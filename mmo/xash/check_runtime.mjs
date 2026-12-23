import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const out=process.env.HIVE_XASH_ARTIFACTS??'mmo/xash/.build/test';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1150,height:720}});
try{
 await p.goto('http://127.0.0.1:8766/xash/');
 await p.getByRole('button',{name:'Запустить карту'}).focus();await p.keyboard.press('Enter');
 await p.waitForFunction(()=>document.body.dataset.running==='true'||document.querySelector('#error').textContent,{},{timeout:90000});
 assert.equal(await p.locator('#error').textContent(),'');
 assert.equal(await p.locator('body').getAttribute('data-running'),'true');
 const log=await p.locator('#log').textContent();assert.match(log,/Spawn Server: hive_sector_07/i);assert.match(log,/client connected at/i);
 await p.waitForTimeout(1800);
 const canvas=p.locator('canvas');const box=await canvas.boundingBox();
 assert.equal(box.width,1150);assert.equal(box.height,720);
 const first=await canvas.screenshot({path:out+'/spawn.png'});await canvas.focus();
 await p.keyboard.down('w');await p.waitForTimeout(650);await p.keyboard.up('w');await p.waitForTimeout(500);
 const second=await canvas.screenshot({path:out+'/move.png'});
 assert.notEqual(createHash('sha256').update(first).digest('hex'),createHash('sha256').update(second).digest('hex'));
 await writeFile(out+'/console.log',await p.locator('#log').textContent());
 console.log('PASS: real Hive BSP in Xash3D, full viewport, client signon and movement.');
}finally{await b.close();}
