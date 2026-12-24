// Real Xash3D traversal via the public stair into archive upper deck.
// This is an art fixture, not a complete quest route or a release test.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';

const base=new URL(process.env.HIVE_SOLO_URL);
const out=process.env.HIVE_ARRIVAL_ARTIFACTS;
const hash=async p=>createHash('sha256').update(await readFile(p)).digest('hex');
const bspSha=await hash(process.env.HIVE_INTAKE_BSP);
const castManifestSha=await hash(process.env.HIVE_CAST_MANIFEST);
const expectedCast=JSON.parse(await readFile(process.env.HIVE_CAST_MANIFEST,'utf8')).filter(x=>x.style!=='default').map(x=>({file:x.file,marker:x.style+':'+x.stride+';'}));
await mkdir(out,{recursive:true});
const viewport={width:Number(process.env.HIVE_INTAKE_WIDTH||1152),height:Number(process.env.HIVE_INTAKE_HEIGHT||648)};
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const page=await browser.newPage({viewport});
page.setDefaultTimeout(45000);
const errors=[],external=[],warnings=[],requests=[],frames={},screenshots={},vfx={};let sockets=0,renderWarnings=0,loadedCast=[],nativeMap=null,query='',pointerRecoveries=0;
page.on('pageerror',e=>errors.push(e.message));page.on('websocket',()=>sockets++);
page.on('console',m=>{if(/GL_INVALID_(OPERATION|VALUE|ENUM)|CONTEXT_LOST_WEBGL/.test(m.text())){renderWarnings++;if(warnings.length<20)warnings.push(m.text());}});
page.on('response',r=>{const path=new URL(r.url()).pathname;if(path.endsWith('/hive_shift_vii_art.bsp')||path.includes('/shift/cast/'))requests.push({path,status:r.status(),size:r.headers()['content-length']||null});});
await page.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===base.origin)return r.continue();external.push(url);return r.abort();});
const pose=()=>page.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));
async function checkpoint(status, failure=null){
  await writeFile(out+'/frames.json',JSON.stringify({status,failure,nativeMap,bspSha,castManifestSha,loadedCast,query,viewport,requests,frames,screenshots,vfx,errors,external,sockets,renderWarnings,warnings,pointerRecoveries},null,2)+'\n');
}
async function grab(){
  const state=await page.evaluate(()=>({locked:document.pointerLockElement===document.querySelector('canvas'),dialog:document.querySelector('.shift-action-dialog')?.open,title:document.querySelector('.shift-action-dialog .arrival-dialog-title')?.textContent}));
  if(state.dialog&&state.title==='Пауза'){pointerRecoveries++;await page.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click({timeout:15000});await page.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:20000});}
  else if(state.dialog)throw Error('Unexpected non-pause dialogue: '+state.title);
  else if(state.locked)return;
  await page.locator('.fps-capture').click({timeout:30000});await page.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:30000});
}
async function walk(x,z,tol=18){
  await grab();const xx=x*36,yy=-z*36;
  for(let i=0;i<100;i++){
    if(i%4===0)await grab();
    const [px,py,pz,_,yaw]=await pose(),dx=xx-px,dy=yy-py;
    if(Math.hypot(dx,dy)<tol)return;
    const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];
    if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');
    for(const key of keys)await page.keyboard.down(key);
    try{await page.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));}finally{for(const key of keys)await page.keyboard.up(key);}
    await page.waitForTimeout(130);
    if(i%20===19)console.log('walk',i,await pose(),{x,z});
  }
  throw Error('Blocked actual native movement '+JSON.stringify({x,z,actual:await pose()}));
}
async function face(x,z,maxError=7){
  for(let i=0;i<50;i++){
    const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;
    if(Math.abs(delta)<maxError)return;
    const key=delta>0?'ArrowLeft':'ArrowRight';
    await page.keyboard.down(key);try{await page.waitForTimeout(Math.min(130,Math.max(15,Math.abs(delta)*2.5)));}finally{await page.keyboard.up(key);}
    await page.waitForTimeout(130);
  }
  throw Error('Cannot face authored native target '+JSON.stringify({x,z,actual:await pose()}));
}
async function faceExact(deg,tol=2.5){
  for(let i=0;i<60;i++){
    const yaw=(await pose())[4],delta=((deg-yaw+540)%360)-180;
    if(Math.abs(delta)<tol){await page.waitForTimeout(220);if(Math.abs(((deg-(await pose())[4]+540)%360)-180)<tol)return;continue;}
    const key=delta>0?'ArrowLeft':'ArrowRight';await page.keyboard.down(key);
    try{await page.waitForTimeout(Math.min(105,Math.max(10,Math.abs(delta)*2.3)));}finally{await page.keyboard.up(key);}
    await page.waitForTimeout(170);
  }
  throw Error('Cannot align exact stable native yaw '+deg);
}
// Closed-loop keyboard movement in world coordinates; no console, teleport,
// engine override or direct native pose setters. Avoid extreme sensitivity to
// ArrowLeft/ArrowRight repeat timing under slow software WebGL.
async function corridorStep(dx,dy,limit=250){
  const q=await pose(),a=q[4]*Math.PI/180;
  const fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a);
  const keys=[];
  if(Math.abs(fore)>4)keys.push(fore>0?'w':'s');
  if(Math.abs(right)>4)keys.push(right>0?'d':'a');
  for(const key of keys)await page.keyboard.down(key);
  try{await page.waitForTimeout(Math.min(limit,Math.max(75,Math.hypot(dx,dy)*3)));}finally{for(const key of keys)await page.keyboard.up(key);}
  await page.waitForTimeout(100);
}
async function crossLeft(){
  await walk(0,9,10);
  let stagnant=0;
  for(let i=0;i<60;i++){
    if(i%5===0)await grab();
    const before=await pose();
    if(before[0]<=-9.60*36){frames.leftOpening=before;console.log('left-opening',before);await checkpoint('native-left-opening');return;}
    const dx=-Math.min(65,Math.abs(-10.10*36-before[0])),dy=-9*36-before[1];
    // Center before advancing if near original jamb.
    await corridorStep(Math.abs(dy)>18?0:dx,dy);
    const after=await pose();
    stagnant=Math.hypot(after[0]-before[0],after[1]-before[1])<2?stagnant+1:0;
    if(i%5===0)console.log('left-cross progress',i,after,stagnant);
    if(stagnant>6)break;
  }
  throw Error('Blocked actual west opening '+JSON.stringify(await pose()));
}
async function climbStair(){
  await walk(-15,9.4,10);await page.waitForTimeout(250);
  const start=await pose();frames.stairFoot=start;console.log('stair-foot',start);await checkpoint('native-stair-foot');
  let stagnant=0;
  for(let i=0;i<65;i++){
    if(i%5===0)await grab();
    const before=await pose(),dx=-15*36-before[0];
    if(before[2]>135&&before[1]>-60){frames.stairTop=before;console.log('upper-stair',before);await page.screenshot({path:out+'/stair-top.png',timeout:45000});screenshots['stair-top']=await hash(out+'/stair-top.png');await checkpoint('native-upper-stair');return;}
    // Stair is straight at x=-15m, ascent in +Y; advance a bounded
    // distance while correcting lateral displacement each pulse.
    await corridorStep(dx,Math.abs(dx)>24?0:Math.min(56,Math.max(30,-45-before[1])));
    const after=await pose();
    stagnant=Math.hypot(after[0]-before[0],after[1]-before[1],after[2]-before[2])<2?stagnant+1:0;
    if(i%4===0)console.log('stair-progress',i,after,stagnant);
    if(stagnant>6)break;
  }
  throw Error('Blocked actual upper stair '+JSON.stringify(await pose()));
}
async function telemetry(){
  return page.evaluate(()=>{const log=document.querySelector('#log')?.textContent||'';return {puffs:[...log.matchAll(/HIVE_SHIFT_FX (\d+) (\d+)/g)].slice(-4).map(m=>[+m[1],+m[2]]),shafts:[...log.matchAll(/HIVE_SHIFT_SHAFTS (\d+)/g)].slice(-4).map(m=>+m[1]),fog:[...log.matchAll(/HIVE_RECONSTRUCTION_FOG (\d+)/g)].slice(-3).map(m=>+m[1])};});
}
async function record(id,x,z,lookX,lookZ){
  await walk(x,z);await face(lookX,lookZ);await page.waitForTimeout(700);
  const q=await pose();assert(Math.hypot(q[0]/36-x,-q[1]/36-z)<.7);assert(Math.abs(q[2]-144)<3,'native player did not stay on 3 m archive deck');
  frames[id]=q;vfx[id]=await telemetry();console.log(id,q,vfx[id]);
  await page.screenshot({path:out+'/'+id+'.png',timeout:60000});screenshots[id]=await hash(out+'/'+id+'.png');
  await checkpoint('partial-native-checkpoint');
}
try{
  const url=new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.6&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1',base);query=url.search;
  await page.goto(url.href);await page.locator('#demo').click();
  await Promise.race([page.locator('.shift-intro-overlay .arrival-skip').click({timeout:150000}).catch(()=>null),page.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:150000})]);
  await page.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcSnapshot,{},{timeout:150000});
  nativeMap=await page.locator('body').getAttribute('data-hive-map');assert.equal(nativeMap,'hive_shift_vii_art');
  await page.waitForFunction(rows=>rows.every(x=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+x.file)&&(document.body.dataset.shiftWeightedCast||'').includes(x.marker)),expectedCast,{timeout:45000});loadedCast=expectedCast.map(x=>x.file);
  await grab();const start=await pose();assert(Math.abs(start[0])<2&&Math.abs(start[1]+864)<2);frames.spawn=start;await checkpoint('native-start');
  await crossLeft();await climbStair();
  await record('archive-wide',-12,.3,-12.3,-6.94);
  await record('archive-records',-12.8,-1.7,-12.3,-6.94);
  await record('archive-cabinet',-14.0,-.25,-16.8,-.5);
  assert(requests.some(r=>r.path.endsWith('/hive_shift_vii_art.bsp')&&r.status===200));
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
  await checkpoint(renderWarnings?'native-visual-route-pass-renderer-warning':'native-visual-route-pass');
  console.log('HIVE_ARCHIVE_NATIVE_VISUAL_OK',Object.keys(screenshots),renderWarnings);
}catch(e){console.error(e);try{frames.failurePose=await pose();}catch{}await checkpoint('native-attempt-failed',String(e));await page.screenshot({path:out+'/failure.png',timeout:45000}).catch(()=>{});throw e;}
finally{await browser.close();}
