// QA-only native map start position near the actual scheduled NPC. This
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
 for(let i=0;i<3;i++){await p.waitForTimeout(1200);const frame=await snap();report.frames.push(frame);await p.screenshot({path:out+'/frame-'+i+'.png',timeout:60000});console.log(role,frame.pose,JSON.stringify(frame.native[slot]));}
 const positions=report.frames.map(f=>{const actor=f.actors.find(x=>x.id===role),q=f.pose.split(',').map(Number);return Math.hypot(actor.x-q[0]/36,actor.z+q[1]/36)});
 assert(positions.some(d=>d<3.4),'fixture did not witness actor from nearby');assert(report.frames.some(f=>f.native[slot]?.submitted));assert.deepEqual(errors,[]);assert.deepEqual(offsite,[]);
 report.status='pass';report.positions=positions;await writeFile(out+'/report.json',JSON.stringify(report,null,2));
}catch(e){await p.screenshot({path:out+'/failure.png',timeout:10000}).catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({...report,error:String(e),log:((await p.locator('#log').textContent({timeout:3000}).catch(()=>''))||'').slice(-30000)},null,2));throw e;}finally{await b.close()}
