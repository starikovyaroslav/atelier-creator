import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const out=process.env.HIVE_XASH_ARTIFACTS??'mmo/xash/.build/online';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const contextA=await b.newContext({viewport:{width:640,height:480}}),contextB=await b.newContext({viewport:{width:640,height:480}});
const a=await contextA.newPage(),c=await contextB.newPage(),states=[null,null],ids=[],errors=[];
function watch(page,i){
 page.on('pageerror',e=>errors.push(e.message));page.on('websocket',socket=>socket.on('framereceived',frame=>{try{const packet=JSON.parse(frame.payload);if(packet.type==='welcome')ids[i]=packet.id;if(packet.type==='state')states[i]=packet;}catch{}}));
}
watch(a,0);watch(c,1);
const wait=async(pred,timeout=90000)=>{const end=Date.now()+timeout;while(Date.now()<end){if(pred())return;await new Promise(r=>setTimeout(r,100));}throw Error('timeout');};
try{
 for(const [page,name,appearance] of [[a,'Xash A',{head:'human',bodyType:'male',kit:'guard'}],[c,'Xash B',{head:'felinid',bodyType:'female',kit:'merchant'}]]){
  await page.addInitScript(state=>sessionStorage.setItem('hive.appearance.v1',JSON.stringify(state)),appearance);
  await page.goto('http://127.0.0.1:8766/xash/?online=1');
  await page.locator('#name').fill(name);await page.locator('#demo').focus();await page.keyboard.press('Enter');
  await page.waitForFunction(()=>document.body.dataset.onlinePlayers||document.querySelector('#error').textContent,{},{timeout:120000});
  assert.equal(await page.locator('#error').textContent(),'');
  console.log('JOIN',name);
 }
 await a.waitForFunction(()=>document.body.dataset.onlinePlayers==='2',{},{timeout:90000});await c.waitForFunction(()=>document.body.dataset.onlinePlayers==='2',{},{timeout:90000});
 const actorLog=async page=>(await page.locator('#log').textContent()).split('\n').filter(l=>l.includes('HIVE_ACTOR_LOADED models/hive/a_'));
 for(const page of [a,c]){
  const names=await page.evaluate(async()=>{
    const {gameAppearance}=await import('/atelier/v10/src/state.mjs');
    const inputs=[{head:'human',bodyType:'male',kit:'guard'},{head:'felinid',bodyType:'female',kit:'merchant'}];
    return await Promise.all(inputs.map(async state=>'models/hive/a_'+Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(gameAppearance(state))))),x=>x.toString(16).padStart(2,'0')).join('').slice(0,20)+'.mdl'));
  });
  await page.waitForFunction(names=>names.every(n=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED '+n)),names,{timeout:120000});
  assert.match(await page.locator('#log').textContent(),/HIVE_RENDER_BRIDGE_V1/);
 }
 const start=states[0].players.find(p=>p.id===ids[1]).z;
 await c.bringToFront();await c.locator('canvas').focus();await c.keyboard.down('w');await c.waitForTimeout(800);await c.keyboard.up('w');
 await wait(()=>states[0]?.players.some(p=>p.id===ids[1]&&p.z<start-.15));
 await a.bringToFront();await a.locator('canvas').focus();await a.keyboard.down('w');await a.waitForTimeout(700);await a.keyboard.up('w');
 await a.locator('.quest-action.in-range').waitFor({timeout:30000});await a.locator('.quest-action').click();
 await a.waitForFunction(()=>document.querySelector('.quest-distance').textContent.includes('Терминал допуска'),{},{timeout:15000});
 await a.locator('canvas').focus();await a.keyboard.press('KeyR');await a.locator('.npc-panel').waitFor({state:'visible',timeout:15000});
 await a.keyboard.press('Escape');await a.evaluate(()=>document.exitPointerLock());await a.locator('#chat-text').fill('Связь через WASM');await a.locator('#chat-text').press('Enter');await c.locator('#chat-messages').getByText('Связь через WASM',{exact:false}).waitFor({timeout:15000});
 await a.screenshot({path:out+'/client-a.png'});await c.screenshot({path:out+'/client-b.png'});
 console.log('LOAD LOGS',await actorLog(a),await actorLog(c));
 await c.close();await a.waitForFunction(()=>document.body.dataset.onlinePlayers==='1',{},{timeout:30000});
 assert.deepEqual(errors,[]);
 console.log('PASS: two native Xash clients, original server, remote movement, first quest, NPC, chat, disconnect.');
}catch(error){console.log('FAIL',error.message);for(const [page,name] of [[a,'a'],[c,'b']]){if(!page.isClosed()){await writeFile(out+'/'+name+'.log',await page.locator('#log').textContent().catch(()=>''));await page.screenshot({path:out+'/'+name+'-failure.png'}).catch(()=>{});}}throw error;}
finally{await b.close();}
