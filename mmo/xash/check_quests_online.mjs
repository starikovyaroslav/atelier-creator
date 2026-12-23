import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const out=process.env.HIVE_XASH_ARTIFACTS??'mmo/xash/.build/quest-run';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:640,height:480}});let id,me,quest;const passed=[];
p.on('websocket',socket=>socket.on('framereceived',e=>{try{const d=JSON.parse(e.payload);if(d.type==='welcome')id=d.id;if(d.type==='state')me=d.players.find(v=>v.id===id);if(d.type==='quest')quest=d;}catch{}}));
const wait=async(pred,timeout=15000)=>{const end=Date.now()+timeout;while(Date.now()<end){if(pred())return;await new Promise(r=>setTimeout(r,50));}throw Error('Timeout at '+JSON.stringify({me,quest:quest?.target}));};
async function rest(){await wait(()=>me?.pose==='idle',15000);await p.waitForTimeout(150);}
async function axis(axis,target,tolerance=1.0){
 for(let attempt=0;attempt<15;attempt++){
  await rest();const delta=target-me[axis];if(Math.abs(delta)<=tolerance)return;
  const dir=Math.sign(delta),key=axis==='x'?(dir>0?'d':'a'):(dir>0?'s':'w');
  await p.keyboard.down(key);try{
    if(Math.abs(delta)<3){await new Promise(r=>setTimeout(r,Math.max(100,Math.min(300,(Math.abs(delta)-tolerance*.5)/7*1000))));}
    else await wait(()=>(target-me[axis])*dir<=1.6,40000);
  }finally{await p.keyboard.up(key);}
 }
 throw Error('Could not reach axis '+axis+'='+target+' from '+JSON.stringify(me));
}
try{
 await p.goto('http://127.0.0.1:8766/xash/?online=1');await p.locator('#demo').focus();await p.keyboard.press('Enter');
 await p.waitForFunction(()=>document.body.dataset.onlinePlayers==='1'||document.querySelector('#error').textContent,{},{timeout:120000});assert.equal(await p.locator('#error').textContent(),'');
 await wait(()=>me&&quest,30000);await p.locator('canvas').focus();
 await p.keyboard.press('Space');await wait(()=>me.pose==='jump');await wait(()=>me.pose==='idle');
 await p.keyboard.press('k');await wait(()=>me.pose==='kneel');await p.keyboard.press('k');await wait(()=>me.pose==='idle');
 await p.keyboard.down('Shift');await p.keyboard.down('w');await wait(()=>me.pose==='run');await p.keyboard.up('w');await p.keyboard.up('Shift');await rest();
 // Original world guarantees the central axis is traversable. Move to the axis,
 // then travel north/south and finally to the objective's lateral coordinate.
 for(let i=0;i<12;i++){
   const target=quest.target;assert.ok(target,'missing target at '+i);
   await rest();
   if(Math.hypot(me.x-target.x,me.z-target.z)>target.range-.6){
     await p.keyboard.down('Shift');try{await axis('x',0);await axis('z',target.z);await axis('x',target.x);}finally{await p.keyboard.up('Shift');}
   }
   await rest();console.log('AT',target.id,me.x,me.z,'distance',Math.hypot(me.x-target.x,me.z-target.z));
   await p.locator('.quest-action.in-range').waitFor({timeout:15000});await p.locator('canvas').focus();await p.keyboard.press('f');
   await wait(()=>quest?.target?.id!==target.id,15000);assert.equal(quest.ok,true);
   passed.push({target:target.id,name:target.name,credits:quest.credits,xp:quest.xp});console.log('PASS STEP',target.id,target.name,quest.credits,quest.xp);
 }
 assert.equal(quest.completed,3);assert.equal(quest.credits,295);assert.equal(quest.xp,145);assert.equal(quest.target,null);
 await p.screenshot({path:out+'/complete.png'});await writeFile(out+'/result.json',JSON.stringify(passed,null,2));console.log('PASS: all original quest stages via keyboard in Xash, correct total; run, jump, kneel.');
}catch(error){console.log('FAIL',error.message);await p.screenshot({path:out+'/failure.png'}).catch(()=>{});await writeFile(out+'/partial.json',JSON.stringify(passed,null,2));throw error;}
finally{await b.close();}
