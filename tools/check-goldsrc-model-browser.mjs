import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const location=process.env.ATELIER_URL??'http://127.0.0.1:8765/index.html';
const artifacts=process.env.ATELIER_WASM_ARTIFACTS??'wasm-lab/test-results/rigged-model';
await mkdir(artifacts,{recursive:true});
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const ctx=await browser.newContext({viewport:{width:1150,height:1000}});
const results=[];
try{
 for(const head of ['human','robot']){
  const p=await ctx.newPage();
  await p.goto(location);await p.waitForSelector('body[data-ready="true"]',{timeout:60000});
  const exported=await p.evaluate(async head=>{
   const {CharacterScene}=await import('/src/scene.mjs');
   const {initialState,applyOutfit}=await import('/src/state.mjs');
   const {encodeGoldSrcModel}=await import('/wasm-lab/runtime/model-export.js');
   const {saveAppearance}=await import('/src/goldsrc/transfer.mjs');
   const mount=document.createElement('div');mount.style.cssText='width:640px;height:480px';document.body.append(mount);
   const scene=new CharacterScene(mount,()=>{});
   const state={...initialState(),head,hairstyle:'short01',skin:'#eed7c1',hair:'#d08a4c',tattoo:'bolt',tattooPlace:'face',height:head==='robot'?184:170,robotShape:'angular',robotEyes:'visor',robotEars:'antennas'};
   if(head==='robot')applyOutfit(state,'casual');
   await scene.load(state);
   const snap=scene.exportGoldSrcSnapshot();const res=await encodeGoldSrcModel(snap);
   await saveAppearance({...res,state:snap.state});scene.dispose();mount.remove();
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',res.bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
   return {head,hash,stats:res.stats,size:res.bytes.length};
  },head);
  console.log('EXPORTED',exported);assert.ok(exported.stats.bones>10);assert.ok(exported.stats.sequences>=2);await p.close();
  const lab=await ctx.newPage();const logs=[];lab.on('console',m=>logs.push(m.text()));lab.on('pageerror',e=>logs.push('ERROR: '+e.message));
  await lab.goto(new URL('/wasm-lab/',location).href);
  await lab.locator('#advanced summary').click();await lab.locator('#animation').selectOption(head==='human'?'walk':'idle');
  await lab.locator('#demo').focus();await lab.keyboard.press('Enter');
  await lab.waitForFunction(()=>window.atelierLabError||document.body.dataset.running==='true',{},{timeout:90000});
  const error=await lab.evaluate(()=>window.atelierLabError);assert.equal(error,undefined);
  assert.equal(await lab.locator('body').getAttribute('data-appearance'),'custom');
  assert.equal(await lab.locator('body').getAttribute('data-animation'),head==='human'?'walk':'idle');
  assert.match(await lab.locator('#log').textContent(),/client connected at/i);
  await lab.waitForTimeout(2200);
  const canvas=lab.locator('canvas');
  const far=await canvas.screenshot({path:artifacts+'/'+head+'-far.png'});
  await canvas.focus();await lab.keyboard.down('w');await lab.waitForTimeout(320);await lab.keyboard.up('w');await lab.waitForTimeout(850);
  const close=await canvas.screenshot({path:artifacts+'/'+head+'-close.png'});
  assert.notEqual(createHash('sha256').update(far).digest('hex'),createHash('sha256').update(close).digest('hex'));
  await lab.waitForTimeout(530);const motion=await canvas.screenshot({path:artifacts+'/'+head+'-motion.png'});
  assert.notEqual(createHash('sha256').update(close).digest('hex'),createHash('sha256').update(motion).digest('hex'),'animation should change the rendered pose');
  await writeFile(artifacts+'/'+head+'.log',logs.join('\n'));
  results.push(exported);await lab.close();
 }
 assert.notEqual(results[0].hash,results[1].hash);
 console.log('PASS: two rigged Atelier appearances load and animate in Xash3D WASM');
 await writeFile(artifacts+'/results.json',JSON.stringify(results,null,2));
}finally{await ctx.close();await browser.close();}
