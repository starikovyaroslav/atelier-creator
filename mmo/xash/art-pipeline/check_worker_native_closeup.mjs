// Isolated native QA spawn at 2.1m from Ivo in unchanged actual map geometry.
// Record the actual WASM canvas, not Blender or a visual mock. No production
// map or player movement contract is changed by the isolated spawn fixture.
import {chromium} from '@playwright/test';import assert from 'node:assert/strict';import {mkdir,writeFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS,model=process.env.HIVE_CAST_MODEL;
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const ctx=await b.newContext({viewport:{width:1280,height:720},recordVideo:{dir:out,size:{width:1280,height:720}}}),p=await ctx.newPage(),errors=[],events=[];
p.on('console',x=>{const t=x.text();if(/HIVE_ACTOR_(LOADED|SEQUENCE|CLOCK)|HIVE_NPC_RENDER 1 |HIVE_NATIVE_POSE/.test(t)){events.push(t);console.log(t);}});
p.on('pageerror',e=>errors.push(e.message));
await p.route('**/*',r=>new URL(r.request().url()).origin===new URL(base).origin?r.continue():r.abort());
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.6&debug=1',base).href);
 await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 await p.waitForFunction(m=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+m+'.mdl'),model,{timeout:30000});
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
 const snap=()=>p.evaluate(()=>({pose:document.body.dataset.nativePose,time:document.body.dataset.shiftNpcTime,actors:JSON.parse(document.body.dataset.shiftNpcNative||'{}')}));
 const initial=await snap();console.log('initial',JSON.stringify(initial));await p.screenshot({path:out+'/native-closeup.png',timeout:60000});
 // Capture actual schedule movement rather than injected pose/handmade clip.
 const frames=[initial];
 if(process.env.HIVE_CHECK_TURN==='1'){
  await p.waitForFunction(()=>{const s=JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]').find(x=>x.id==='worker');return !!s?.turn&&JSON.parse(document.body.dataset.shiftNpcNative||'{}')['1']?.sequence===13;},{},{timeout:120000});
  frames.push(await snap());await p.screenshot({path:out+'/turn.png',timeout:60000});
  await p.waitForFunction(()=>JSON.parse(document.body.dataset.shiftNpcNative||'{}')['1']?.sequence===1,{},{timeout:30000});
  frames.push(await snap());await p.screenshot({path:out+'/walk.png',timeout:60000});
 }
 for(let i=0;i<5;i++){await p.waitForTimeout(3000);frames.push(await snap());await p.screenshot({path:out+'/native-'+(i+1)+'.png',timeout:40000});}
 assert(events.some(t=>t.includes('HIVE_ACTOR_LOADED models/hive/'+model+'.mdl')));assert(events.some(t=>/HIVE_NPC_RENDER 1 .* 1$/.test(t)));assert.deepEqual(errors,[]);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',model,frames,errors,events,scope:'native QA-only spawn; no appearance claim until human review'},null,2));
}catch(e){await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,events},null,2));throw e;}finally{await ctx.close();await b.close();}
