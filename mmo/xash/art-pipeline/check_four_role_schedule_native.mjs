// Real four-role native Xash schedule witness. All models and their exact
// weighted metadata are verified; no NPC teleport, animation injection,
// simulated game clock or bypassed gameplay gate.
import {chromium} from '@playwright/test';import assert from 'node:assert/strict';import {mkdir,writeFile,readFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS;
const manifest=JSON.parse(await readFile(process.env.HIVE_CAST_MANIFEST,'utf8'));
const roleSlots={worker:{slot:'1',style:'shift-ivo'},engineer:{slot:'3',style:'shift-rem'},guard:{slot:'4',style:'shift-guard'},'ration-keeper':{slot:'6',style:'shift-ration'}};
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],offsite=[];let sockets=0;
p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
await p.route('**/*',r=>{if(new URL(r.request().url()).origin===new URL(base).origin)return r.continue();offsite.push(r.request().url());return r.abort()});
const report={status:'in-progress',errors,offsite,crash:false,roles:roleSlots,loaded:[],history:{},console:[]};p.on('crash',()=>{report.crash=true});
p.on('console',m=>{report.console.push(m.text().slice(0,1000));if(report.console.length>80)report.console.shift()});
const summarize=rows=>{
 const result={};
 for(const [role,config] of Object.entries(roleSlots)){
  const samples=rows[role]||[],motion=samples.filter(x=>x.actor.speed>0&&x.native.sequence===1&&x.native.submitted),turns=samples.filter(x=>x.actor.turn&&x.actor.speed===0&&x.native.sequence===13&&x.native.submitted);
  const groups=new Map();
  for(const x of turns){const key=x.actor.node+':'+x.actor.next+':'+x.actor.turn.direction;const group=groups.get(key)||[];if(group.length&&x.time-group.at(-1).time>3)group.splice(0);group.push(x);groups.set(key,group);}
  const best=[...groups.values()].sort((a,b)=>b.length-a.length)[0]||[],phase=best.map(x=>x.actor.turn.phase);
  const driftM=best.length?Math.max(...best.map(x=>Math.hypot(x.actor.x-best[0].actor.x,x.actor.z-best[0].actor.z))):null;
  const phaseSpan=best.length?Math.max(...phase)-Math.min(...phase):0;
  const yawSpan=best.length?Math.max(...best.map(x=>Math.abs(Math.atan2(Math.sin(x.actor.yaw-best[0].actor.yaw),Math.cos(x.actor.yaw-best[0].actor.yaw))))):0;
  const walkSpanM=motion.length?Math.max(...motion.map(x=>Math.hypot(x.actor.x-motion[0].actor.x,x.actor.z-motion[0].actor.z))):0;
  result[role]={style:config.style,motionSamples:motion.length,turnSamples:turns.length,stationaryTurnSamples:best.length,phaseSpan,yawSpan,driftM,walkSpanM,pass:motion.length>=3&&walkSpanM>.25&&best.length>=3&&phaseSpan>.25&&yawSpan>.2&&driftM<.011};
 }
 return result;
};
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.6&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1',base).href);
 await p.locator('#demo').click();await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);
 await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 const expected=manifest.filter(m=>m.style!=='default').map(m=>({file:m.file,marker:m.style+':'+m.stride+';'}));
 await p.waitForFunction(entries=>entries.every(m=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+m.file)&&(document.body.dataset.shiftWeightedCast||'').includes(m.marker)),expected,{timeout:30000});
 report.loaded=expected;report.weighted=await p.locator('body').getAttribute('data-shift-weighted-cast');
 await p.waitForFunction(()=>document.body.dataset.shiftGalleryCount==='6'&&['ph_toolchest','ph_commode'].every(id=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl')),{},{timeout:30000});report.gallery={count:6,loaded:['ph_toolchest','ph_commode']};
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
 await p.evaluate(slots=>{window.__fourWitness={};let last=-1;const sample=()=>{try{const b=document.body,time=Number(b.dataset.shiftNpcTime),actors=JSON.parse(b.dataset.shiftNpcSnapshot||'[]'),native=JSON.parse(b.dataset.shiftNpcNative||'{}');if(time!==last){last=time;for(const [id,v] of Object.entries(slots)){const a=actors.find(x=>x.id===id),n=native[v.slot];if(a&&n){const rows=window.__fourWitness[id]??=[];if(rows.length<4000)rows.push({time,actor:a,native:n});}}}}catch{}requestAnimationFrame(sample);};requestAnimationFrame(sample);},roleSlots);
 const started=Date.now();
 for(let i=0;i<60&&Date.now()-started<290000;i++){
  await p.waitForTimeout(5000);
  report.history=await p.evaluate(()=>window.__fourWitness);report.summary=summarize(report.history);
  report.time=Math.max(...Object.values(report.history).map(a=>a.at(-1)?.time||0));await writeFile(out+'/partial.json',JSON.stringify(report,null,2));
  console.log('actual schedule',report.time,JSON.stringify(report.summary));
  if(Object.values(report.summary).every(x=>x.pass))break;
 }
 assert(Object.values(report.summary||{}).length===4&&Object.values(report.summary).every(x=>x.pass),JSON.stringify(report.summary));
 assert.deepEqual(errors,[]);assert.deepEqual(offsite,[]);assert.equal(sockets,0);assert.equal(report.crash,false);
 // Save proof before final screenshot so evidence survives screenshot-only failure.
 report.status='pass';await writeFile(out+'/report.json',JSON.stringify(report,null,2));
 await p.screenshot({path:out+'/actual-fixture-frame.png',timeout:30000}).catch(()=>{});
}catch(e){report.status='failed';report.error=String(e);await writeFile(out+'/failure.json',JSON.stringify(report,null,2));await p.screenshot({path:out+'/failure.png',timeout:5000}).catch(()=>{});throw e;}finally{await b.close()}
