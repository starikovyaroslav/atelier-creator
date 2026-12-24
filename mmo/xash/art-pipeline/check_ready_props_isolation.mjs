// Native same-camera isolation, debug only. No UI mock, no artifact editing.
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL,out=process.env.HIVE_ARRIVAL_ARTIFACTS;
await mkdir(out,{recursive:true});
const variants=(process.env.HIVE_PROP_PROBES||'all,none,ph_hanging,ph_gate').split(',');
const reports=[];
for(const probe of variants){
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
 const p=await b.newPage({viewport:{width:1280,height:720}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));await p.route('**/*',r=>new URL(r.request().url()).origin===new URL(base).origin?r.continue():r.abort());
 try{
  await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=0&quality=.75&debug=1&readyProps=1&reconstruction=1&shadowProbe=0'+(probe==='all'||probe.startsWith('shader-')?'':'&propProbe='+probe)+(probe==='shader-no-normal'?'&normals=0':probe==='shader-no-materials'?'&materials=0':''),base).href);
  await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:120000});
  await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'));await p.waitForTimeout(500);
  const pose=await p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));await p.screenshot({path:out+'/'+probe+'.png',timeout:60000});
  const log=await p.locator('#log').textContent();
  reports.push({probe,pose,count:await p.locator('body').getAttribute('data-shift-ready-props-count'),shadow:log.match(/r_shadows[^\n]*/g)?.slice(-3),loaded:log.match(/HIVE_ACTOR_LOADED models\/hive\/ph_[a-z]+\.mdl/g),errors});
  await writeFile(out+'/report.json',JSON.stringify(reports,null,2));console.log('native',probe,pose,reports.at(-1).shadow);
 }catch(e){reports.push({probe,error:String(e),errors});await writeFile(out+'/report.json',JSON.stringify(reports,null,2));}finally{await b.close();}
}
