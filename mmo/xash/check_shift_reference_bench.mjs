// R1.03 physical blockout acceptance. No story rewards or teleport: traverse
// actual native BSP before implementing the new domain graph. Lab-only E gate.
import assert from 'node:assert/strict';import {chromium} from '@playwright/test';import {mkdir,writeFile} from 'node:fs/promises';import layout from './view/shift-vii-layout.json' with {type:'json'};
const base=process.env.HIVE_SOLO_URL||'http://127.0.0.1:18847/',out=process.env.HIVE_ARRIVAL_ARTIFACTS||'mmo/xash/.build/shift-art-browser';await mkdir(out,{recursive:true});
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport:{width:Number(process.env.HIVE_WIDTH||1920),height:Number(process.env.HIVE_HEIGHT||1080)}}),errors=[],external=[],visits=[];let sockets=0;p.on('pageerror',e=>errors.push(e.message));p.on('websocket',()=>sockets++);await p.route('**/*',r=>{const url=r.request().url();if(new URL(url).origin===new URL(base).origin)return r.continue();external.push(url);return r.abort();});
const pose=()=>p.evaluate(()=>document.body.dataset.nativePose.split(',').map(Number));const shot=n=>p.screenshot({path:out+'/'+n+'.png',timeout:60000});
async function grab(){if(await p.evaluate(()=>document.pointerLockElement===document.querySelector('canvas')))return;await p.locator('.fps-capture').click();await p.waitForFunction(()=>document.pointerLockElement===document.querySelector('canvas'),{},{timeout:15000});}
async function walk(x,z,tol=18){await grab();const xx=x*36,yy=-z*36;for(let i=0;i<100;i++){const [px,py,,_,yaw]=await pose(),dx=xx-px,dy=yy-py;if(Math.hypot(dx,dy)<tol)return;const a=yaw*Math.PI/180,fore=dx*Math.cos(a)+dy*Math.sin(a),right=dx*Math.sin(a)-dy*Math.cos(a),keys=[];if(Math.abs(fore)>tol*.45)keys.push(fore>0?'w':'s');if(Math.abs(right)>tol*.45)keys.push(right>0?'d':'a');for(const key of keys)await p.keyboard.down(key);await p.waitForTimeout(Math.min(460,Math.max(65,Math.hypot(dx,dy)*1.6)));for(const key of keys)await p.keyboard.up(key);await p.waitForTimeout(130);if(i%20===19)console.log('walk',i,await pose(),{x,z});}throw Error('Blocked route '+JSON.stringify({x,z,actual:await pose()}));}
async function visit(id,x,y,z){await walk(x,z);const q=await pose();assert(Math.abs(q[2]-(y*36+36))<18,id+' wrong deck '+q[2]);visits.push({id,position:q});console.log('visit',id,q);await shot(id);}
async function face(x,z){for(let i=0;i<36;i++){const [px,py,,_,yaw]=await pose(),desired=Math.atan2(-z*36-py,x*36-px)*180/Math.PI,delta=((desired-yaw+540)%360)-180;if(Math.abs(delta)<7)return;const key=delta>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(key);await p.waitForTimeout(Math.min(130,Math.max(30,Math.abs(delta)*2.5)));await p.keyboard.up(key);await p.waitForTimeout(150);}throw Error('could not face target');}


async function faceExact(deg){for(let i=0;i<60;i++){const yaw=(await pose())[4],d=((deg-yaw+540)%360)-180;if(Math.abs(d)<2.5)return;const k=d>0?'ArrowLeft':'ArrowRight';await p.keyboard.down(k);await p.waitForTimeout(Math.min(110,Math.max(10,Math.abs(d)*2.4)));await p.keyboard.up(k);await p.waitForTimeout(125);}throw Error('could not align native yaw '+deg);}
async function cross(x,z,toX){await walk(x,z,8);await p.waitForTimeout(250);await faceExact(toX>x?0:180);await p.keyboard.down('w');try{await p.waitForFunction(({x,toX})=>{const q=Number(document.body.dataset.nativePose.split(',')[0])/36;return toX>x?q>=toX-.4:q<=toX+.4;},{x,toX},{timeout:16000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(200);}
async function stepStair(up){await faceExact(up?90:270);await p.keyboard.down('w');try{await p.waitForFunction(up=>{const q=document.body.dataset.nativePose.split(',').map(Number);return up?q[2]>135&&q[1]>-60:q[2]<55&&q[1]<-290;},up,{timeout:16000});}finally{await p.keyboard.up('w');}await p.waitForTimeout(250);}


const rows=[];
async function measure(name){
 const before=await pose();const m=await p.evaluate(async()=>{const samples=[],start=performance.now();let prev=start;return new Promise(resolve=>{const f=t=>{samples.push(t-prev);prev=t;if(t-start>=20000){samples.shift();const sorted=[...samples].sort((a,b)=>a-b);resolve({frames:samples.length,seconds:(t-start)/1000,mean:samples.reduce((a,b)=>a+b,0)/samples.length,p95:sorted[Math.min(sorted.length-1,Math.floor(sorted.length*.95))],max:sorted.at(-1),heap:performance.memory?.usedJSHeapSize??null,canvas:[document.querySelector('canvas').width,document.querySelector('canvas').height]});}else requestAnimationFrame(f);};requestAnimationFrame(f);});});
 const after=await pose();assert(Math.hypot(...before.slice(0,3).map((v,i)=>v-after[i]))<2);rows.push({name,pose:before,...m});await shot(name);
}
try{
 await p.goto(new URL('/xash/?shift-story=1&art-pass=1&cast=1&npc=1&npcProbe=1&quality='+String(process.env.HIVE_QUALITY||1)+'&debug=1',base).href);
 const renderer=await p.evaluate(()=>{const c=document.createElement('canvas'),g=c.getContext('webgl2');if(!g)return null;const e=g.getExtension('WEBGL_debug_renderer_info'),info={renderer:e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER),vendor:e?g.getParameter(e.UNMASKED_VENDOR_WEBGL):g.getParameter(g.VENDOR)};g.getExtension('WEBGL_lose_context')?.loseContext();return info;});
 await p.locator('#demo').click();await p.locator('.arrival-skip').click({timeout:120000});await p.waitForFunction(()=>document.body.dataset.shiftStoryReady==='true'&&document.body.dataset.shiftNpcNative,{},{timeout:120000});
 await grab();await walk(0,15,8);await faceExact(90);await p.waitForTimeout(500);
 await measure('high-effects');
 await p.keyboard.press('Escape');const check=p.getByText('Динамические свет и эффекты',{exact:true}).locator('..').locator('input');await check.uncheck();await p.locator('.shift-action-dialog').getByRole('button',{name:'Закрыть',exact:true}).click();await grab();await measure('low-effects');
 assert(Math.hypot(...rows[0].pose.slice(0,3).map((v,i)=>v-rows[1].pose[i]))<2);
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);assert.equal(sockets,0);
 const software=renderer?.renderer&&/swiftshader|llvmpipe|software/i.test(renderer.renderer);
 await writeFile(out+'/report.json',JSON.stringify({status:'pass',renderer,software:!!software,rows,errors,external,sockets,note:'Software renderer is not a desktop GPU gate. Same camera and fixed resolution; opt-in effects compare subjective visual quality separately.'},null,2));
}catch(e){await shot('failure').catch(()=>{});await writeFile(out+'/failure.json',JSON.stringify({error:String(e),errors,external,rows},null,2));throw e;}finally{await b.close();}
