// Original non-musical Vox-only sound bed. No native calls, state writes, render loop or external audio.
import inventory from './vox-r52-audio-manifest.json' with {type:'json'};
const VOX_AUDIO_PREFIX='/xash/worlds/hive/vox/r52-audio/';
const VOX_AUDIO_IDS=['air-bed','machine-fault','machine-healthy','footstep-1','footstep-2','footstep-3'];
const VOX_AUDIO_MAX=1258291;
const voxAudioClip=x=>Number.isFinite(x)?Math.max(0,Math.min(1,x)):0;
export function validateVoxR52Inventory(data){
 if(data?.version!==1||data.provenance!=='original-procedural-source'||!(/^[a-f0-9]{64}$/).test(data.sourceSHA)||!Array.isArray(data.assets)||data.assets.length!==6)throw Error('Invalid original Vox audio inventory');
 let bytes=0;const ids=new Set();
 for(const a of data.assets){
  const step=a?.id?.startsWith('footstep-');
  if(!VOX_AUDIO_IDS.includes(a?.id)||ids.has(a.id)||a.file!==a.id+'.wav'||a.category!==(step?'effects':'ambience')||a.provenance!=='original-procedural-source'||!(/^[a-f0-9]{64}$/).test(a.sha256)||a.sampleRate!==22050||a.channels!==1||a.bitDepth!==16||!Number.isInteger(a.frames)||a.frames<1||(step?a.frames>3969:a.frames!==176400)||a.bytes!==44+2*a.frames||Math.abs(a.seconds-a.frames/22050)>1e-8)throw Error('Invalid original Vox audio asset');
  ids.add(a.id);bytes+=a.bytes;
 }
 if(bytes>VOX_AUDIO_MAX)throw Error('Vox audio exceeds budget');
 return data.assets;
}
export function voxR52Spatial(p){
 if(!p||![p.x,p.y,p.z,p.yaw].every(Number.isFinite))return{gain:0,pan:0};
 const dx=-12-p.x,dz=-7.4-p.z,dy=.8-p.y,d=Math.hypot(dx,dz,dy*1.5);
 return {gain:.85/(1+d*d*.065),pan:Math.max(-1,Math.min(1,(-dx*Math.cos(p.yaw)+dz*Math.sin(p.yaw))/Math.max(1,Math.hypot(dx,dz))))};
}
export function voxR52StepState(){return{last:null,carry:0,lastStep:-Infinity};}
// Independent per-context accepted source-start caps; never reset with stride state.
export function voxR52SourceDue(lastWall,lastAudio,wall,audio){return Number.isFinite(wall)&&wall>=0&&Number.isFinite(audio)&&audio>=0&&(lastWall===-Infinity||wall-lastWall>=250)&&(lastAudio===-Infinity||audio-lastAudio>=.25);}
export function voxR52Step(s,p,now){
 if(!p||!p.stable||!p.grounded||!['walk','run','idle'].includes(p.pose)||![p.x,p.y,p.z,now].every(Number.isFinite)){s.last=null;s.carry=0;return false;}
 const old=s.last;s.last={x:p.x,y:p.y,z:p.z,at:now,pose:p.pose};
 if(!old||p.pose==='idle'){s.carry=0;return false;}
 const dt=(now-old.at)/1000,d=Math.hypot(p.x-old.x,p.z-old.z),speed=d/dt;
 if(dt<.03||dt>.45||Math.abs(p.y-old.y)>.5||speed<.28||speed>=15){s.carry=0;return false;}
 const stride=p.pose==='run'?1.1:.76;s.carry=Math.min(stride,s.carry+d);
 if(s.carry+1e-9<stride||now-s.lastStep<250)return false;s.carry=0;s.lastStep=now;return true;
}
async function voxR52Bytes(fetcher,a,signal){
 const r=await fetcher(VOX_AUDIO_PREFIX+a.file,{credentials:'same-origin',redirect:'error',signal});
 if(!r.ok||!r.body?.getReader)throw Error('Vox audio unavailable');const header=r.headers?.get('content-length');if(header!==null&&header!==undefined&&Number(header)!==a.bytes)throw Error('Vox audio length mismatch');
 const reader=r.body.getReader(),raw=new Uint8Array(a.bytes);let n=0,complete=false;
 try{for(;;){const {done,value}=await reader.read();if(done){complete=true;break;}if(!(value instanceof Uint8Array)||n+value.length>raw.length)throw Error('Vox audio length mismatch');raw.set(value,n);n+=value.length;}}finally{if(!complete||n!==raw.length)await reader.cancel().catch(()=>{});}
 if(n!==raw.length)throw Error('Vox audio length mismatch');
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),x=>x.toString(16).padStart(2,'0')).join('');if(hash!==a.sha256)throw Error('Vox audio SHA mismatch');
 const d=new DataView(raw.buffer),str=(o,k)=>String.fromCharCode(...raw.subarray(o,o+k));if(str(0,4)!=='RIFF'||d.getUint32(4,true)!==raw.length-8||str(8,8)!=='WAVEfmt '||d.getUint32(16,true)!==16||d.getUint16(20,true)!==1||d.getUint16(22,true)!==1||d.getUint32(24,true)!==22050||d.getUint32(28,true)!==44100||d.getUint16(32,true)!==2||d.getUint16(34,true)!==16||str(36,4)!=='data'||d.getUint32(40,true)!==a.frames*2)throw Error('Vox audio PCM metadata mismatch');
 return raw.buffer;
}
export function createVoxR52Audio(settings,{assets=inventory,Audio=globalThis.AudioContext||globalThis.webkitAudioContext,fetcher=globalThis.fetch,status=()=>{},schedule=globalThis.setTimeout,unschedule=globalThis.clearTimeout}={}){
 let records;try{records=validateVoxR52Inventory(assets);}catch(e){try{status('unavailable');}catch{}return Object.freeze({authorize(){},gate(){},apply(){},tick(){},pause(){},dispose(){},available:false});}
 let ctx=null,master=null,amb=null,fx=null,station=null,pan=null,nodes=null,buffers=null,load=null,controller=null,timer=null,epoch=0,armed=false,active=false,disposed=false,failed=false,readyRunning=false,resumeTask=null,step=voxR52StepState(),footIndex=0,voices=new Set(),cache=new Map(),lastState=null,lastSourceWall=-Infinity,lastSourceAudio=-Infinity;
 const available=typeof Audio==='function'&&typeof fetcher==='function';const enabled=()=>!settings.muted&&voxAudioClip(settings.volume)>0&&(voxAudioClip(settings.audioAmbience)>0||voxAudioClip(settings.audioEffects)>0);
 let lastStatus=null;const notify=s=>{if(lastStatus===s)return;lastStatus=s;try{status(s);}catch{}};
 const set=(param,value,time=.06,eps=.005)=>{if(!ctx||!param)return;const old=cache.get(param);if(old!==undefined&&Math.abs(old-value)<=eps)return;cache.set(param,value);const at=ctx.currentTime;if(typeof param.cancelAndHoldAtTime==='function')param.cancelAndHoldAtTime(at);else{const held=param.value;param.cancelScheduledValues(at);param.setValueAtTime(held,at);}param.setTargetAtTime(value,at,time);};
 function cancelTimer(){if(timer!==null){unschedule(timer);timer=null;}}
 function stopVoices(immediate=false){for(const v of [...voices]){try{if(!immediate&&ctx?.state==='running'){set(v.gain.gain,0,.006,0);v.source.stop(ctx.currentTime+.035);}else{v.source.stop();v.source.disconnect();v.gain.disconnect();voices.delete(v);}}catch{try{v.source.disconnect();v.gain.disconnect();}catch{}voices.delete(v);}}}
 function stopLoops(){if(!nodes)return;for(const x of nodes){try{x.source.stop();}catch{}try{x.source.disconnect();x.gain.disconnect();}catch{}}nodes=null;cache.clear();}
 function silence(reason='paused'){
  if(disposed)return;armed=false;active=false;readyRunning=false;epoch++;step=voxR52StepState();cancelTimer();controller?.abort();controller=null;load=null;
  stopVoices();if(ctx&&master){set(master.gain,0,.012,0);const e=epoch;timer=schedule(()=>{timer=null;if(epoch===e&&!active&&!disposed&&ctx?.state==='running')ctx.suspend().catch(()=>{});},70);}
  notify(reason);
 }
 function failure(){if(disposed||failed)return;failed=true;armed=false;active=false;readyRunning=false;epoch++;cancelTimer();controller?.abort();controller=null;load=null;try{if(master)master.gain.value=0;}catch{}stopVoices(true);stopLoops();buffers=null;if(ctx){try{ctx.close().catch(()=>{});}catch{}ctx=null;}notify('unavailable');}
 function init(){
  if(ctx)return true;
  try{ctx=new Audio();if(!Number.isFinite(ctx.sampleRate)||ctx.sampleRate<8000||ctx.sampleRate>96000)throw Error('Unsupported Vox audio sample rate');
   master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);amb=ctx.createGain();fx=ctx.createGain();amb.connect(master);fx.connect(master);
   station=ctx.createGain();station.gain.value=0;if(ctx.createStereoPanner){pan=ctx.createStereoPanner();station.connect(pan).connect(amb);}else station.connect(amb);return true;
  }catch{failure();return false;}
 }
 function authorize(trusted){
  if(!trusted||disposed||failed||!available||!enabled())return false;
  cancelTimer();if(!init())return false;armed=true;readyRunning=false;const e=++epoch;
  // Actual trusted capture gesture; resume immediately in user activation, but master stays muted until real lock and ready.
  try{resumeTask=Promise.resolve(ctx.resume()).then(()=>{if(e!==epoch||disposed||failed)return;readyRunning=ctx.state==='running';if(!readyRunning)failure();}).catch(()=>{if(e===epoch&&!disposed)failure();});}catch{failure();return false;}
  return true;
 }
 function gate(allowed){
  if(disposed||failed)return;
  if(!allowed){if(active)silence();return;}
  if(!active&&armed&&enabled()){armed=false;active=true;notify('loading');}
 }
 function apply(s=settings){
  settings=s;if(disposed||failed)return;if(!enabled()){silence('muted');return;}
  if(ctx){set(amb.gain,voxAudioClip(settings.audioAmbience));set(fx.gain,voxAudioClip(settings.audioEffects));if(active&&nodes&&readyRunning)set(master.gain,.55*voxAudioClip(settings.volume));}
 }
 async function loadAll(e){
  const c=new AbortController();controller=c;const out=new Map();let total=0;
  try{for(const a of records){
   if(e!==epoch||disposed||!active)return;
   const raw=await voxR52Bytes(fetcher,a,c.signal);if(e!==epoch||disposed||!active)return;
   const decoded=await ctx.decodeAudioData(raw);if(e!==epoch||disposed||!active)return;
   if(decoded.numberOfChannels!==1||decoded.sampleRate!==ctx.sampleRate||Math.abs(decoded.length-a.frames/22050*ctx.sampleRate)>2||!Number.isFinite(decoded.duration))throw Error('Invalid decoded Vox audio');
   total+=decoded.length*4;if(total>10*1024*1024)throw Error('Vox audio decoded budget exceeded');out.set(a.id,decoded);
  }if(e===epoch&&active&&!disposed)buffers=out;
  }catch{if(e===epoch&&!disposed&&!c.signal.aborted)failure();}
  finally{if(controller===c)controller=null;if(e===epoch)load=null;}
 }
 function startLoops(repaired){
  if(nodes||!buffers||!ctx||ctx.state!=='running')return;
  try{nodes=[];
   for(const [id,target,g] of [['air-bed',amb,.65],['machine-fault',station,repaired?0:1],['machine-healthy',station,repaired?1:0]]){
    const source=ctx.createBufferSource(),gain=ctx.createGain();source.buffer=buffers.get(id);source.loop=true;gain.gain.value=g;source.connect(gain).connect(target);nodes.push({id,source,gain});}
   const at=ctx.currentTime+.015;for(const x of nodes)x.source.start(at);lastState=repaired;cache.clear();notify('active');
  }catch{failure();}
 }
 function playStep(){
  if(voices.size>=2||!buffers||ctx.state!=='running'||voxAudioClip(settings.audioEffects)<=0||!voxR52SourceDue(lastSourceWall,lastSourceAudio,performance.now(),ctx.currentTime))return;
  try{const source=ctx.createBufferSource(),gain=ctx.createGain();source.buffer=buffers.get('footstep-'+(footIndex%3+1));gain.gain.value=.65;source.connect(gain).connect(fx);
   const wall=performance.now(),at=ctx.currentTime;if(ctx.state!=='running'||!voxR52SourceDue(lastSourceWall,lastSourceAudio,wall,at)){source.disconnect();gain.disconnect();return;}
   const v={source,gain};voices.add(v);source.onended=()=>{voices.delete(v);try{source.disconnect();gain.disconnect();}catch{}};source.start(at);lastSourceAudio=at;const after=performance.now();lastSourceWall=Number.isFinite(after)&&after>=wall?after:Infinity;footIndex++;}
  catch{failure();}
 }
 function tick(p,state,now,allowed){
  if(disposed||failed)return;
  if(!allowed||!enabled()){if(active)silence(enabled()?'paused':'muted');return;}
  gate(true);if(!active||!readyRunning||!ctx||ctx.state!=='running')return;
  // A stale native pose never drives spatial sound or footsteps. Keep silent until valid sample resumes without re-arming.
  if(!p||!p.stable||![p.x,p.y,p.z,p.yaw].every(Number.isFinite)){step=voxR52StepState();stopVoices();set(master.gain,0,.025,0);return;}
  if(!buffers){if(!load){const e=epoch;load=loadAll(e);}return;}
  const repaired=state?.used?.['repair-vox']===true;startLoops(repaired);if(!nodes||failed)return;notify('active');
  set(amb.gain,voxAudioClip(settings.audioAmbience));set(fx.gain,voxAudioClip(settings.audioEffects));const pos=voxR52Spatial(p);set(station.gain,pos.gain,.12);if(pan)set(pan.pan,pos.pan,.12);
  if(lastState!==repaired){set(nodes[1].gain.gain,repaired?0:1,.35,0);set(nodes[2].gain.gain,repaired?1:0,.35,0);lastState=repaired;}
  set(master.gain,.55*voxAudioClip(settings.volume),.045);if(voxR52Step(step,p,now))playStep();
 }
 function dispose(){if(disposed)return;try{silence('disposed');}catch{}disposed=true;epoch++;cancelTimer();stopVoices(true);stopLoops();buffers=null;cache.clear();if(ctx){try{ctx.close().catch(()=>{});}catch{}ctx=null;}notify('disposed');}
 const safe=fn=>(...args)=>{try{return fn(...args);}catch{failure();return false;}};return Object.freeze({available,authorize:safe(authorize),gate:safe(gate),apply:safe(apply),tick:safe(tick),pause:safe(()=>silence()),dispose:safe(dispose)});
}
