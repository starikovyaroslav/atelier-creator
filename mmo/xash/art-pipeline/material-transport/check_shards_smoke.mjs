import assert from 'node:assert/strict';import {chromium} from '/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';import {readFile,writeFile,mkdir} from 'node:fs/promises';import {createHash} from 'node:crypto';
const root=process.env.HIVE_URL,out=process.env.HIVE_OUT,stage=process.env.HIVE_STAGE,profile=JSON.parse(await readFile(stage+'/xash/transport/material-packs.json','utf8'));await mkdir(out,{recursive:true});
const expected=new Map(profile.groups.flatMap(g=>g.members.map(m=>['/'+g.prefix+m.name,m]))),groups=new Map(profile.groups.map(g=>[g.id,g]));
const shift=['AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_GLASS','AT_FABRIC','AT_LIGHT','AT_COOL','AT_RIB','AT_ARCHIVE','AT_SERVICE','AT_MARK','AT_GRATE','AT_IRON','AT_MARBLE','AT_MOSAIC','AT_MEDIEVAL','R14_WALL','R17_SEAT','R17_BENCH','R17_QUEUE','R17_BRASS','R18_MASON','R18_VAULT','R18_GRATE','R18_FLOOR','R18_STEEL','R18_IRON','R18_RIB','R18_BRASS','R18_LANCET_A','R18_LANCET_B','R18_LANCET_C'];
const atrium=['AT_STONE','AT_STEEL','AT_PAINT','AT_BRASS','AT_FLOOR','AT_RAIL','AT_GLASS','AT_FABRIC','AT_LIGHT','AT_COOL'],arrakis=['AR_SAND','AR_FLOOR','AR_ROCK','AR_PLASTER','AR_COPPER','AR_DARK'],lab=['LAB_METAL','LAB_CONCRETE','LAB_PAINT','LAB_CLOTH','LAB_GLASS','LAB_SIGNAL'];
function paths(id,names,normals=true){const g=groups.get(id==='shift'?'shift-01':id);return names.flatMap(n=>((['AT_LIGHT','AT_COOL','LAB_SIGNAL'].includes(n)?['','_normal','_luma']:['','_normal']).filter(s=>normals||s!=='_normal')).map(s=>'/'+g.prefix+n+s+'.tga'));}
const scenarios=[
 {id:'shift-normal',link:'Начать смену VII',need:paths('shift',shift),packs:['shift-01','shift-02'],ready:'shiftStoryReady',move:true},
 {id:'shift-integrity-pack',link:'Начать смену VII',query:{integrity:'1',pack:'1'},need:paths('shift',shift),packs:['shift-01','shift-02'],ready:'shiftStoryReady',move:false},
 {id:'atrium-story',link:'Начать или продолжить историю',need:paths('atrium',atrium),packs:['atrium'],ready:'arrivalReady',move:true},
 {id:'arrakis-normal',link:'Начать или продолжить экспедицию',need:[...paths('arrakis',arrakis),...groups.get('sky').members.map(m=>'/'+groups.get('sky').prefix+m.name)],packs:['arrakis','sky'],ready:'arrakisReady',move:true},
 {id:'lab-normal-retry',link:'Лаборатория материалов',need:paths('lab',lab),packs:['lab'],ready:'labReady',fault:'lab',move:false},
 {id:'lab-normals-off',link:'Лаборатория материалов',query:{normals:'0'},need:paths('lab',lab,false),packs:['lab'],ready:'labReady',move:false},
 {id:'lab-materials-off',link:'Лаборатория материалов',query:{materials:'0',normals:'0'},need:[],packs:[],ready:'labReady',move:false}
];
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const results=[];const mode=process.env.HIVE_MODE;let current=null;
const digest=x=>createHash('sha256').update(x).digest('hex');
try{
 for(const s of scenarios.filter(x=>x.id.startsWith('shift-')&&(!mode||mode.split(',').includes(x.id)))){
  const p=await b.newPage({viewport:{width:720,height:480}});const errors=[],external=[],requests=[],receipts=[],pending=[];let sockets=0,faults=0;const started=Date.now();current=s.id;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);
  await p.route('**/*',async r=>{const u=new URL(r.request().url());if(u.origin!==new URL(root).origin){external.push(u.href);return r.abort();}requests.push(u.pathname);if(s.fault&&u.pathname==='/'+groups.get(s.fault).archive&&faults===0){faults++;return r.fulfill({status:503,body:'intentional transient transport smoke fault'});}if(u.pathname.startsWith('/xash/transport/')){const response=await r.fetch();const x=await response.body();if(response.status()===200)receipts.push({path:u.pathname,sha256:digest(x),bytes:x.length,status:response.status()});return r.fulfill({response,body:x});}return r.continue();});
  try{
   await p.goto(root);if(s.id.startsWith('lab-'))await p.getByText('Инструменты разработчика',{exact:true}).click();const link=p.getByRole('link',{name:s.link,exact:true});await link.waitFor();
   if(s.query){const u=new URL(await link.getAttribute('href'),root);for(const [k,v] of Object.entries(s.query))u.searchParams.set(k,v);await p.goto(u.href);}else await link.click();
   await p.locator('#demo').click();await p.waitForFunction(key=>document.body.dataset[key]==='true',s.ready,{timeout:180000});const readyMs=Date.now()-started;
   if(s.id==='atrium-story')await p.waitForFunction(()=>document.body.dataset.arrivalIntro==='complete',{},{timeout:120000});
   if(s.move)await p.waitForFunction(()=>document.body.dataset.nativePose,{},{timeout:30000});
   const body=await p.evaluate(()=>({...document.body.dataset}));const n=Number(body.materialTransportMounted||0),nbytes=Number(body.materialTransportMountedBytes||0),npacks=Number(body.materialTransportPacks||0),members=Number(body.materialTransportMembers||0),want=s.need.reduce((sum,p)=>{assert(expected.has(p),p);return sum+expected.get(p).bytes;},0);
   assert.equal(body.materialTransport,'verified-material-transport');assert.equal(n,s.need.length,JSON.stringify({id:s.id,body,want:s.need.length}));assert.equal(members,n);assert.equal(nbytes,want);assert.equal(npacks,s.packs.length);
   if(s.query?.integrity==='1')assert.equal(body.integrityGate,'ready');
   let motion=null;
   if(s.move){
    if(!await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});
    const before=await p.locator('body').getAttribute('data-native-pose');await p.keyboard.down('w');await p.waitForTimeout(650);await p.keyboard.up('w');await p.waitForTimeout(450);const after=await p.locator('body').getAttribute('data-native-pose');const A=before.split(',').map(Number),Z=after.split(',').map(Number);assert(Math.hypot(A[0]-Z[0],A[1]-Z[1])>2,'ordinary route W did not move: '+s.id);motion={before:A,after:Z};
   }
   await p.screenshot({path:out+'/'+s.id+'.png',timeout:60000});await Promise.all(pending);
   const needArchives=s.packs.map(x=>'/'+groups.get(x).archive).sort(),actualArchives=receipts.filter(r=>r.path.endsWith('.zip')).map(r=>r.path).sort();assert.deepEqual(actualArchives,needArchives);const profileSha=digest(await readFile(stage+'/xash/transport/material-packs.json'));assert(receipts.some(r=>r.path==='/xash/transport/material-packs.json'&&r.sha256===profileSha));
   for(const a of s.packs){const g=groups.get(a);assert(receipts.some(r=>r.path==='/'+g.archive&&r.sha256===g.sha256&&r.bytes===g.bytes));}
   assert(!requests.some(r=>expected.has(r)),'removed logical TGA HTTP fetch occurred');assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);if(s.fault){assert.equal(faults,1);assert.equal(requests.filter(r=>r==='/'+groups.get(s.fault).archive).length,2);}
   const row={id:s.id,status:'PASS',readyMs,normalUrl:p.url(),mountedMembers:n,mountedBytes:nbytes,verifiedMembers:members,packs:npacks,motion,receipts,requests:requests.length,faults,errors,external,sockets};results.push(row);console.log(JSON.stringify(row));await writeFile(out+'/progress.json',JSON.stringify(results,null,2));
  }catch(e){await p.screenshot({path:out+'/'+s.id+'-failure.png',timeout:60000}).catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({id:s.id,error:String(e),results,body:await p.evaluate(()=>({...document.body.dataset})).catch(()=>null),requests,receipts,errors,external,sockets,log:(await p.locator('#log').textContent().catch(()=>''))?.slice(-40000)},null,2));throw e;}finally{await p.close();}
 }
 await writeFile(out+'/audit.json',JSON.stringify({status:'actual-normal-world-material-transport-and-alternate-mode-smoke-pass',results},null,2));
}catch(e){console.log('HOLD',current,String(e));throw e;}finally{await b.close();}
