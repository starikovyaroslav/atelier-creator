import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18849/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-integrity-browser';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const requested=process.env.HIVE_NETWORK_MODE||'local',profiles=[{name:'local',mbps:-1,latency:0},{name:'50Mbps',mbps:50,latency:35},{name:'10Mbps',mbps:10,latency:60}].filter(a=>requested==='all'||a.name===requested),reports=[];
try{
 for(const profile of profiles){
  const context=await b.newContext({viewport:{width:1280,height:720}}),page=await context.newPage(),cdp=await context.newCDPSession(page);await cdp.send('Network.enable');
  if(profile.mbps>0)await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:profile.latency,downloadThroughput:profile.mbps*1e6/8,uploadThroughput:profile.mbps*1e6/8});
  const errors=[],external=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{const u=new URL(r.url());if(u.origin!==new URL(base).origin)external.push(r.url());requests.push(u.pathname);});
  const url=new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&presentation=1&integrity=1&quality=0.6&debug=1'+(process.env.HIVE_PACK==='1'?'&pack=1':''),base).href;
  for(const mode of ['cold','warm']){
   requests.length=0;await page.goto(url);await page.locator('#demo').click();await page.locator('.arrival-skip').click({timeout:210000});await page.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.loadPhase==='ready',{},{timeout:210000});
   const d=await page.evaluate(()=>({loadMs:Number(document.body.dataset.loadMs),integrity:JSON.parse(document.body.dataset.integrityStats),timings:JSON.parse(document.body.dataset.loadTimings||'[]'),transport:document.body.dataset.materialTransport,resources:performance.getEntriesByType('resource').map(e=>({name:new URL(e.name).pathname,transfer:e.transferSize,encoded:e.encodedBodySize})),canvas:[document.querySelector('canvas').width,document.querySelector('canvas').height]}));
   assert(d.loadMs>0&&d.integrity.requests>0);if(process.env.HIVE_PACK==='1'){assert.equal(d.transport,'verified-pack');assert.equal(d.integrity.verifiedUnpacked,34);assert(!requests.some(p=>p.endsWith('.tga')&&p.includes('/shift/materials/')),'duplicate texture transfer');}assert(!requests.some(p=>p.includes('/worlds/arrakis/')),'unrelated world fetched');reports.push({profile:profile.name,mode,...d,requestCount:requests.length,transfer:d.resources.reduce((a,e)=>a+e.transfer,0)});
   await page.screenshot({path:out+'/'+profile.name+'-'+mode+'.png'});assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  }
  // Simulated event tests the recovery UI; actual GPU reset remains manual.
  const old=await page.evaluate(()=>localStorage.getItem('hive.shift-vii.lab.v1'));await page.locator('canvas').evaluate(c=>c.dispatchEvent(new Event('webglcontextlost',{cancelable:true})));assert.match(await page.locator('#demo').textContent(),/Восстановить/);assert.equal(await page.evaluate(()=>localStorage.getItem('hive.shift-vii.lab.v1')),old);await context.close();
 }
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',reports,note:'Software headless, local server with CDP network shaping; context loss event simulated, not actual GPU reset.'},null,2));
}catch(e){await writeFile(out+'/failure.json',JSON.stringify({error:String(e),reports},null,2));throw e;}finally{await b.close();}
