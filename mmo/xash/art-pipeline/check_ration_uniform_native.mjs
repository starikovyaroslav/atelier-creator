// Actual native weighted cast gait+turn witness on an isolated QA spawn.
// Uses real schedule and no teleport, animation injection or clock override.
import {chromium} from '@playwright/test';import assert from 'node:assert/strict';import {mkdir,writeFile,readFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS,role=process.env.HIVE_ROLE,slot=String(process.env.HIVE_ROLE_SLOT),model=process.env.HIVE_CAST_MODEL,style=process.env.HIVE_CAST_STYLE,stride=process.env.HIVE_CAST_STRIDE??'1.32';
await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[],offsite=[];let sockets=0;p.on('websocket',()=>sockets++);
p.on('pageerror',e=>errors.push(e.message));await p.route('**/*',r=>{if(new URL(r.request().url()).origin===new URL(base).origin)return r.continue();offsite.push(r.request().url());return r.abort()});
const report={status:'in-progress',role,slot,model,style,errors,offsite,frames:[],console:[],crash:false};p.on('crash',()=>{report.crash=true});
p.on('console',m=>{report.console.push(m.text().slice(0,1000));if(report.console.length>80)report.console.shift()});
const snap=()=>p.evaluate(({role,slot})=>{const b=document.body,a=JSON.parse(b.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),native=JSON.parse(b.dataset.shiftNpcNative||'{}')[slot],q=(b.dataset.nativePose||'').split(',').map(Number);return {time:Number(b.dataset.shiftNpcTime),actor:a,native,pose:b.dataset.nativePose,distance:Math.hypot(a.x-q[0]/36,a.z+q[1]/36),weighted:b.dataset.shiftWeightedCast}}, {role,slot});
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.75&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1',base).href);
 await p.locator('#demo').click();await Promise.race([p.locator('.shift-intro-overlay .arrival-skip').click({timeout:120000}).catch(()=>null),p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000})]);
 await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 await p.waitForFunction(m=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+m+'.mdl'),model,{timeout:30000});
 await p.waitForFunction(({style,stride})=>(document.body.dataset.shiftWeightedCast||'').includes(style+':'+stride+';'),{style,stride},{timeout:30000});
 if(process.env.HIVE_SECONDARY_MODEL){await p.waitForFunction(m=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+m+'.mdl'),process.env.HIVE_SECONDARY_MODEL,{timeout:30000});await p.waitForFunction(style=>(document.body.dataset.shiftWeightedCast||'').includes(style+':1.32;'),process.env.HIVE_SECONDARY_STYLE,{timeout:30000});report.secondary={model:process.env.HIVE_SECONDARY_MODEL,style:process.env.HIVE_SECONDARY_STYLE};}
 const manifest=JSON.parse(await readFile(process.env.HIVE_CAST_MANIFEST,'utf8'));const expected=manifest.filter(x=>x.style!=='default').map(x=>({file:x.file,marker:x.style+':'+x.stride+';'}));await p.waitForFunction(rows=>rows.every(x=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+x.file)&&(document.body.dataset.shiftWeightedCast||'').includes(x.marker)),expected,{timeout:30000});report.loaded=expected;
 report.weighted=await p.locator('body').getAttribute('data-shift-weighted-cast');
 await p.waitForFunction(()=>document.body.dataset.shiftGalleryCount==='6'&&['ph_toolchest','ph_commode'].every(id=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+id+'.mdl')),{},{timeout:30000});
 report.gallery={count:6,loaded:['ph_toolchest','ph_commode']};
 await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));
 await p.evaluate(({role,slot})=>{window.__motionWitness=[];const sample=()=>{try{const b=document.body,a=JSON.parse(b.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),native=JSON.parse(b.dataset.shiftNpcNative||'{}')[slot],q=(b.dataset.nativePose||'').split(',').map(Number),time=Number(b.dataset.shiftNpcTime);if(a&&native&&q.length>=3&&window.__motionWitness.length<12000&&window.__motionWitness.at(-1)?.time!==time)window.__motionWitness.push({time,actor:a,native,pose:b.dataset.nativePose,distance:Math.hypot(a.x-q[0]/36,a.z+q[1]/36)});}catch{}requestAnimationFrame(sample);};requestAnimationFrame(sample);},{role,slot});
 // This role must be actually submitted at its scheduled counter work,
 // not just loaded or a still posed by an external renderer.
 await p.waitForFunction(({role,slot})=>{const b=document.body,a=JSON.parse(b.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),n=JSON.parse(b.dataset.shiftNpcNative||'{}')[slot];return a?.state==='work'&&n?.submitted&&n.sequence===11;},{role,slot},{timeout:30000});
 const work=await snap();assert(work.distance<3.4);report.frames.push(work);await writeFile(out+'/partial.json',JSON.stringify(report,null,2));await p.screenshot({path:out+'/work-native.png',timeout:60000});console.log('work',JSON.stringify(work));
 // Existing actor schedule genuinely stops to turn before reserved traversal.
 await p.waitForFunction(({role,slot})=>{const b=document.body,a=JSON.parse(b.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),n=JSON.parse(b.dataset.shiftNpcNative||'{}')[slot],q=(b.dataset.nativePose||'').split(',').map(Number);return a?.turn&&a.speed===0&&n?.submitted&&n.sequence===13&&a.turn.phase>.15&&a.turn.phase<.85&&Math.hypot(a.x-q[0]/36,a.z+q[1]/36)<4.0;},{role,slot},{timeout:240000});
 const turning=await snap();report.frames.push(turning);await writeFile(out+'/partial.json',JSON.stringify(report,null,2));await p.screenshot({path:out+'/turn-native.png',timeout:60000});console.log('turn',JSON.stringify(turning));
 await p.waitForFunction(({role,slot})=>{const b=document.body,a=JSON.parse(b.dataset.shiftNpcSnapshot||'[]').find(x=>x.id===role),n=JSON.parse(b.dataset.shiftNpcNative||'{}')[slot],q=(b.dataset.nativePose||'').split(',').map(Number);return a?.speed>0&&n?.submitted&&n.sequence===1&&Math.hypot(a.x-q[0]/36,a.z+q[1]/36)<4;},{role,slot},{timeout:180000});
 const walking=await snap();report.frames.push(walking);await writeFile(out+'/partial.json',JSON.stringify(report,null,2));await p.screenshot({path:out+'/walk-native.png',timeout:60000});console.log('walk',JSON.stringify(walking));
 const samples=await p.evaluate(()=>window.__motionWitness);
 report.turns=samples.filter(x=>x.actor.turn&&x.actor.speed===0&&x.native.sequence===13&&x.native.submitted&&x.distance<4.5);
 report.motion=samples.filter(x=>x.actor.speed>0&&x.native.submitted&&x.native.sequence===1&&x.distance<4.5);
 const near=report.turns.filter(x=>x.actor.node===turning.actor.node&&x.actor.next===turning.actor.next&&Math.abs(x.time-turning.time)<3);
 assert(near.length>=3,'fewer than three actual native turn submissions');
 const phase=near.map(x=>x.actor.turn.phase);report.phaseSpan=Math.max(...phase)-Math.min(...phase);
 report.yawSpan=Math.max(...near.map(x=>Math.abs(Math.atan2(Math.sin(x.actor.yaw-near[0].actor.yaw),Math.cos(x.actor.yaw-near[0].actor.yaw)))));
 report.stationaryDriftM=Math.max(...near.map(x=>Math.hypot(x.actor.x-near[0].actor.x,x.actor.z-near[0].actor.z)));
 assert(report.phaseSpan>.25&&report.yawSpan>.2&&report.stationaryDriftM<.011,JSON.stringify({phaseSpan:report.phaseSpan,yawSpan:report.yawSpan,driftM:report.stationaryDriftM}));
 assert(report.motion.length>=3,'no actual native stride samples');
 report.walkSpanM=Math.max(...report.motion.map(x=>Math.hypot(x.actor.x-report.motion[0].actor.x,x.actor.z-report.motion[0].actor.z)));
 assert(report.walkSpanM>.25);assert.deepEqual(errors,[]);assert.deepEqual(offsite,[]);assert.equal(report.crash,false);assert.equal(sockets,0);report.sockets=sockets;
 report.status='pass';await writeFile(out+'/report.json',JSON.stringify(report,null,2));
}catch(e){report.status='failed';report.sockets=sockets;await p.screenshot({path:out+'/failure.png',timeout:10000}).catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({...report,error:String(e),log:((await p.locator('#log').textContent({timeout:3000}).catch(()=>''))||'').slice(-30000)},null,2));throw e;}finally{await b.close()}
