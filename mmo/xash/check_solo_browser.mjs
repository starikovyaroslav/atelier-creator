import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const fixture=await readFile(process.env.HIVE_UPLINK_FIXTURE);
assert.equal(createHash('sha256').update(fixture).digest('hex'),'3ac735117a99b9a17d3d3a133b86a9f7b48b5ca82ff96ad6f7f764fa327d1088');
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await browser.newPage({viewport:{width:720,height:480}}),errors=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
p.on('dialog',async d=>{errors.push(d.message());await d.dismiss();});
await p.route('https://raw.githubusercontent.com/x8BitRain/webXash/c8ad29e278d18572d24f56aebd51259423180962/hl/uplink.zip',r=>r.fulfill({body:fixture,contentType:'application/zip',headers:{'access-control-allow-origin':'*'}}));
try {
 await p.goto(process.env.HIVE_SOLO_URL||'http://127.0.0.1:4173/');await p.getByRole('button',{name:'Играть',exact:true}).click();
 await p.locator('#questHud').waitFor({state:'visible',timeout:120000});
 assert.equal(await p.locator('#error').textContent(),'');assert.equal(await p.locator('body').getAttribute('data-art'),'37');
 await p.locator('canvas').focus();
 await p.locator('.npc-trigger').waitFor({timeout:30000});await p.keyboard.press('r');await p.locator('.npc-panel').waitFor({timeout:20000});
 assert.match(await p.locator('.npc-name').textContent(),/Префект/);
 await p.keyboard.press('r');await p.locator('canvas').focus();
 await p.keyboard.down('w');try{await p.locator('.quest-action.in-range').waitFor({timeout:45000});}finally{await p.keyboard.up('w');}
 await p.keyboard.press('f');
 await p.waitForFunction(()=>document.querySelector('.quest-detail').textContent.includes('Просканируйте'));
 await p.keyboard.press('j');assert.ok(await p.locator('.quest-journal').isVisible());
 await p.keyboard.press('j');
 assert.equal(await p.locator('#online-chat').isVisible(),false);assert.equal(sockets,0);assert.deepEqual(errors,[]);
 if(process.env.HIVE_SOLO_SCREENSHOT)await p.screenshot({path:process.env.HIVE_SOLO_SCREENSHOT});
 console.log('PASS: real Xash3D, 37 art instances, walking, first quest step, journal, NPC dialogue, zero WebSockets');
}catch(e){console.error('Browser test failed:',e.message,errors,await p.locator('#error').textContent().catch(()=>''));if(process.env.HIVE_SOLO_SCREENSHOT)await p.screenshot({path:process.env.HIVE_SOLO_SCREENSHOT}).catch(()=>{});throw e;}
finally{await browser.close();}
