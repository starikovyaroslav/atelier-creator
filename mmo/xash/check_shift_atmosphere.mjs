// Desktop comparison from the authored spawn. Use real movement and the live cast.
import assert from 'node:assert/strict';
import {chromium} from '@playwright/test';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';

const base = new URL(process.env.HIVE_SOLO_URL);
const out = process.env.HIVE_ARRIVAL_ARTIFACTS;
await mkdir(out, {recursive:true});
const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH,
  args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const direct = process.env.HIVE_INTAKE_DIRECT==='1';
const viewport = process.env.HIVE_INTAKE_WIDTH ? {width:Number(process.env.HIVE_INTAKE_WIDTH),height:Number(process.env.HIVE_INTAKE_HEIGHT)} : direct ? {width:960,height:540} : {width:1152, height:648};
const page = await browser.newPage({viewport});
page.setDefaultTimeout(220000);
const errors = [], frames = {}, screenshots = {}, requests=[];
let map=null,accepted=false,pointerRecoveries=0,renderWarnings=0,query='',routeComplete=false,loadedCast=[],renderWarningMessages=[];
const hash=async p=>createHash('sha256').update(await readFile(p)).digest('hex');
const bspSha=process.env.HIVE_INTAKE_BSP ? await hash(process.env.HIVE_INTAKE_BSP) : null;
const castManifestSha=process.env.HIVE_CAST_MANIFEST ? await hash(process.env.HIVE_CAST_MANIFEST) : null;
const expectedCast=process.env.HIVE_CAST_MANIFEST?JSON.parse(await readFile(process.env.HIVE_CAST_MANIFEST,'utf8')).filter(x=>x.style!=='default').map(x=>({file:x.file,marker:x.style+':'+x.stride+';'})):null;
page.on('response',r=>{const path=new URL(r.url()).pathname;if(path.endsWith('/hive_shift_vii_art.bsp')||path.includes('/shift/cast/'))requests.push({path,status:r.status(),size:r.headers()['content-length']||null});});
page.on('console',m=>{if(/GL_INVALID_(OPERATION|VALUE|ENUM)|CONTEXT_LOST_WEBGL/.test(m.text())){renderWarnings++;if(renderWarningMessages.length<10)renderWarningMessages.push(m.text());}});
page.on('pageerror', e => errors.push(e.message));
page.on('websocket', () => errors.push('unexpected socket'));
await page.route('**/*', route => {
  const url = new URL(route.request().url());
  if(url.origin === base.origin) return route.continue();
  errors.push(url.href);
  return route.abort();
});
const pose = () => page.evaluate(() => document.body.dataset.nativePose.split(',').map(Number));
async function checkpoint(status) {
  const proof={status,map,query,viewport,bspSha,castManifestSha,loadedCast,requests,frames,screenshots,errors,renderWarnings,renderWarningMessages,pointerRecoveries,routeComplete,accepted};
  await writeFile(out+'/frames.json',JSON.stringify(proof,null,2)+'\n');
}
async function grab() {
  const state=await page.evaluate(()=>({locked:document.pointerLockElement===document.querySelector('canvas'),dialog:document.querySelector('.shift-action-dialog')?.open,title:document.querySelector('.shift-action-dialog .arrival-dialog-title')?.textContent}));
  if(state.dialog && state.title==='Пауза') {
    pointerRecoveries++;
    await page.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click({timeout:15000});
    await page.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open,{},{timeout:20000});
  } else if(state.dialog) throw Error('Unexpected non-pause dialogue: '+state.title);
  else if(state.locked) return;
  await page.locator('.fps-capture').click({timeout:30000});
  await page.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:30000});
}
async function record(id, target) {
  await page.waitForTimeout(500);
  const position = await pose();
  console.log(id, position);
  frames[id] = position;
  assert(Math.abs(position[0]) < 3 && Math.abs(position[1]+36*target) < 20);
  assert(Math.abs(position[2]-36) < 2 && Math.abs(position[4]-90) < 1);
  await page.screenshot({path:out+'/'+id+'.png',timeout:60000});
  screenshots[id]=createHash('sha256').update(await readFile(out+'/'+id+'.png')).digest('hex');
  await checkpoint('partial-native-checkpoint');
}
async function advance(id, target) {
  // Move with real keyboard input. Stop within the native coordinate
  // tolerance, reacquire genuine pointer capture if it was lost.
  for(let i=0;i<34;i++) {
    await grab();
    const delta=-(await pose())[1]-target*36;
    if(Math.abs(delta)<12) break;
    await page.keyboard.press(delta>0?'w':'s', {delay:Math.round(Math.max(45,Math.min(800,Math.abs(delta)*2.8)))});
    await page.waitForTimeout(275);
  }
  await record(id,target);
}
try {
  const url = new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality=.6&debug=1&readyProps=1&reconstruction=1&reconstructionFx=1&industrialProps=1&shrineArt=1&galleryArt=1',base);
  query=url.search;
  await page.goto(url.href);
  await page.locator('#demo').click();
  await Promise.race([page.locator('.shift-intro-overlay .arrival-skip').click({timeout:220000}), page.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true')]);
  await page.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true',{},{timeout:220000});
  map = await page.locator('body').getAttribute('data-hive-map');
  assert.equal(map,'hive_shift_vii_art');
  if(expectedCast) {
    await page.waitForFunction(rows=>rows.every(x=>document.querySelector('#log').textContent.includes('HIVE_ACTOR_LOADED models/hive/'+x.file)&&(document.body.dataset.shiftWeightedCast||'').includes(x.marker)),expectedCast,{timeout:45000});
    loadedCast=expectedCast.map(x=>x.file);
  }
  await grab();
  if (!direct) {
    await record('entry',24);
    await advance('crossing',15);
    if(process.env.HIVE_INTAKE_MINIMAL!=='1') await advance('queue',9);
  } else {
    frames.entry=await pose();
    assert(Math.abs(frames.entry[1]+864)<2);
  }
  await advance('counter',3.6);
  assert.equal(await page.locator('body').getAttribute('data-shift-gallery-count'),'6');
  assert(requests.some(r=>r.path.endsWith('/hive_shift_vii_art.bsp')&&r.status===200));
  routeComplete=true;
  await checkpoint('native-route-to-counter-pass');
  if (process.env.HIVE_INTAKE_FRAMES_ONLY!=='1') await takeSlip();
  assert.deepEqual(errors,[]);
  assert.equal(renderWarnings,0,'WebGL warning in native capture');
  await checkpoint(process.env.HIVE_INTAKE_FRAMES_ONLY==='1'?'native-route-to-counter-pass':'native-intake-action-pass');
} catch(error) {
  console.error(error,errors);
  errors.push(String(error));
  await checkpoint(accepted?'native-action-pass-renderer-check-failed':routeComplete?'native-route-pass-action-failed':'failed-native-attempt');
  await page.screenshot({path:out+'/failure.png',timeout:45000}).catch(()=>{});
  throw error;
} finally {
  await browser.close();
}

async function face(x,z) {
  for(let i=0;i<32;i++) {
    const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;
    if(Math.abs(delta)<7)return;
    const key=delta>0?'ArrowLeft':'ArrowRight';
    await page.keyboard.press(key,{delay:Math.min(130,Math.max(30,Math.abs(delta)*2.5))});
    await page.waitForTimeout(150);
  }
  throw Error('Could not face native registrar');
}
function clerk(){return page.evaluate(()=>JSON.parse(document.body.dataset.shiftNpcSnapshot||'[]').find(a=>a.id==='clerk'));}
async function acquireClerk() {
  for(let i=0;i<14;i++) {
    await grab();
    const a=await clerk();assert(a,'Missing actual scheduled registrar');
    const [px,py,pz]=await pose(),dx=a.x-px/36,dz=a.z+py/36;
    await face(a.x,a.z);
    if(Math.hypot(dx,dz)>2.15 && Math.abs(pz/36-1-a.y)<.55) {
      await page.keyboard.press('w',{delay:Math.min(380,Math.max(80,(Math.hypot(dx,dz)-1.5)*85))});
      await page.waitForTimeout(170);
    }
    try{await page.waitForFunction(()=>document.body.dataset.shiftTarget==='clerk',null,{timeout:1800});return;}catch{}
  }
  throw Error('Could not reach actual registrar interaction target');
}
async function takeSlip() {
  // Reacquire the live actor before the real use trace + actual action.
  const accept=page.locator('[data-shift-action="accept"]');
  for(let i=0;i<4 && !await accept.isVisible();i++) {
    await acquireClerk();
    await page.keyboard.press('e',{delay:100});
    await accept.waitFor({timeout:9000}).catch(()=>{});
    if(await page.locator('.shift-action-dialog').evaluate(n=>n.open)&&!await accept.isVisible())throw Error('Wrong dialogue');
  }
  assert(await accept.isVisible(),'No validated interaction with the registrar');
  await page.screenshot({path:out+'/dialogue.png',timeout:60000});
  await accept.click();
  await page.waitForFunction(()=>!document.querySelector('.shift-action-dialog')?.open);
  accepted=await page.evaluate(()=>JSON.parse(localStorage.getItem('hive.shift-vii.lab.v1')).history.some(e=>e.action==='accept' && e.target==='clerk'));
  assert(accepted);
  assert.deepEqual(errors,[]);
  screenshots.dialogue=await hash(out+'/dialogue.png');
  await checkpoint('native-action-accepted');
}
