// QA-only native scheduled movement proof near the actual NPC. This
// controls only the starting viewpoint, not pose/animation/character state.
import {chromium} from '@playwright/test';import assert from 'node:assert/strict';import {mkdir,writeFile,readFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS,role=process.env.HIVE_ROLE,slot=String(process.env.HIVE_ROLE_SLOT),model=process.env.HIVE_CAST_MODEL;
await mkdir(out,{recursive:true});const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],offsite=[];p.on('pageerror',e=>errors.push(e.message));await p.route('**/*',r=>{if(new URL(r.request().url()).origin===new URL(base).origin)return r.continue();offsite.push(r.request().url());return r.abort()});
const snap=()=>p.evaluate(()=>({pose:document.body.dataset.nativePose,time:Number(document.body.dataset.shiftNpcTime),actors:JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]'),native:JSON.parse(document.body.dataset.shiftNpcNative||'{}')}));
const report={role,slot,model,errors,offsite,frames:[],console:[],crash:false};p.on('crash',()=>{report.crash=true});p.on('console',m=>{report.console.push(m.text().slice(0,1000));if(report.console.length>80)report.console.shift()});
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.75&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1'+(process.env.HIVE_INDUSTRIAL_PROPS==='1'?'&industrialProps=1':'')+(process.env.HIVE_SHRINE_ART==='1'?'&shrineArt=1':'')+(process.env.HIVE_GALLERY_ART==='1'?'&galleryArt=1':''),base).href);
 await p.locator('#demo').click();await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 await p.waitForFunction(m=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+m+'.mdl'),model,{timeout:30000});
 if(process.env.HIVE_GALLERY_ART==='1'){
  await p.waitForFunction(()=>document.body.dataset.shiftGalleryCount==='6'&&['ph_toolchest','ph_commode'].every(id=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl')),{},{timeout:30000});
  report.gallery={count:Number(await p.locator('body').getAttribute('data-shift-gallery-count')),loaded:['ph_toolchest','ph_commode']};
 }
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
 // Observe real runtime brain and native submissions without advancing time,
 // teleporting NPC, overriding sequence or injecting a special animation.
 await p.evaluate(({role,slot})=>{
  window.__motionWitness=[];
  const sample=()=>{
   try{
    const body=document.body,a=JSON.parse(body.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),native=JSON.parse(body.dataset.shiftNpcNative||'{}')[slot],q=(body.dataset.nativePose||'').split(',').map(Number),time=Number(body.dataset.shiftNpcTime);
    if(a&&native&&q.length>=3&&window.__motionWitness.length<12000){
     const old=window.__motionWitness.at(-1);
     if(old?.time!==time)window.__motionWitness.push({time,actor:a,native,pose:body.dataset.nativePose,distance:Math.hypot(a.x-q[0]/36,a.z+q[1]/36)});
    }
   }catch{}
   requestAnimationFrame(sample);
  };requestAnimationFrame(sample);
 },{role,slot});
 // Engineer moves from workplace to service panel on its authored schedule.
 await p.waitForFunction(({slot,role})=>{
  const b=document.body,a=JSON.parse(b.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),n=JSON.parse(b.dataset.shiftNpcNative||'{}')[slot],q=(b.dataset.nativePose||'').split(',').map(Number);
  return a?.speed>0&&n?.submitted&&n.sequence===1&&Math.hypot(a.x-q[0]/36,a.z+q[1]/36)<3.35;
 },{role,slot},{timeout:240000});
 for(let i=0;i<3;i++){
  const frame=await snap();report.frames.push(frame);
  await p.screenshot({path:out+'/frame-'+i+'.png',timeout:60000});console.log(role,frame.time,frame.pose,JSON.stringify(frame.native[slot]));
  if(i<2)await p.waitForTimeout(300);
 }
 const samples=await p.evaluate(()=>window.__motionWitness);
 report.motion=samples.filter(x=>x.actor.speed>0&&x.native.submitted&&x.native.sequence===1&&x.distance<4);
 report.turns=samples.filter(x=>x.native.sequence===13&&x.native.submitted);
 assert(report.motion.length>=3,'no actual close submitted walking samples');
 const span=Math.max(...report.motion.map(a=>Math.hypot(a.actor.x-report.motion[0].actor.x,a.actor.z-report.motion[0].actor.z)));
 assert(span>.25,'native walking samples did not cover distance');
 report.walkSpanM=span;report.positions=report.frames.map(f=>{const actor=f.actors.find(x=>x.id===role),q=f.pose.split(',').map(Number);return Math.hypot(actor.x-q[0]/36,actor.z+q[1]/36)});
 assert.deepEqual(errors,[]);assert.deepEqual(offsite,[]);
 report.status='pass';report.positions=positions;await writeFile(out+'/report.json',JSON.stringify(report,null,2));
}catch(e){await p.screenshot({path:out+'/failure.png',timeout:10000}).catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({...report,error:String(e),log:((await p.locator('#log').textContent({timeout:3000}).catch(()=>''))||'').slice(-30000)},null,2));throw e;}finally{await b.close()}
