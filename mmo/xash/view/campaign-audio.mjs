// Original procedural environmental audio; no third-party sound recordings.
export const ARRIVAL_SOUND_SOURCES=Object.freeze([
 {id:'lift',x:-10,z:24,y:4.5,f:62,level:.25,type:'hum'},
 {id:'cargo',x:2,z:-9,y:0,f:38,level:.23,type:'hum'},
 {id:'registry',x:-9,z:4.8,y:4.5,f:182,level:.10,type:'hum'},
 {id:'archive',x:14.8,z:-6.1,y:7.5,f:126,level:.16,type:'relay'},
 {id:'exhaust',x:12.8,z:-13.6,y:7.5,f:820,level:.16,type:'vent'}
]);
export function arrivalSpatial(source,listener){
 const dx=source.x-listener.x,dz=source.z-listener.z,dy=source.y-listener.y;
 const distance=Math.hypot(dx,dz,dy*1.5);
 return {gain:source.level/(1+distance*distance*.16),pan:Math.max(-1,Math.min(1,(-dx*Math.cos(listener.yaw)+dz*Math.sin(listener.yaw))/Math.max(1,Math.hypot(dx,dz))))};
}
export function createCampaignAudio(settings){
 let ctx,master,hum,hgain,noise,lowpass,noiseGain,bed,timer,lastStep=0,previousPower=false,district='market',arrivalSources;
 const active=()=>ctx&&ctx.state==='running';
 function init(){
  if(ctx){ctx.resume().catch(()=>{});return;}
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
  try{
   ctx=new AC();const syncState=()=>{if(new URLSearchParams(location.search).get('debug')==='1')document.body.dataset.campaignAudio=ctx.state;};ctx.onstatechange=syncState;syncState();master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);
   hum=ctx.createOscillator();hum.type='sine';hum.frequency.value=52;hgain=ctx.createGain();hgain.gain.value=.12;hum.connect(hgain).connect(master);hum.start();
   bed=ctx.createBuffer(1,ctx.sampleRate*3,ctx.sampleRate);const samples=bed.getChannelData(0);
   let n=0;for(let i=0;i<samples.length;i++){n=(n+(Math.random()*2-1)*.04)*.98;samples[i]=n;}
   noise=ctx.createBufferSource();noise.buffer=bed;noise.loop=true;lowpass=ctx.createBiquadFilter();lowpass.type='lowpass';lowpass.frequency.value=340;noiseGain=ctx.createGain();noiseGain.gain.value=.38;noise.connect(lowpass).connect(noiseGain).connect(master);noise.start();
   apply();ctx.resume().catch(()=>{});
  }catch(e){console.warn('Ambient audio unavailable',e?.message);}
 }
 function apply(){if(!ctx||!master)return;master.gain.setTargetAtTime(settings.muted?0:settings.volume*.35,ctx.currentTime,.08);}
 function tone(freq=300,duration=.15,level=.12,end=freq*.75,delay=0){
  if(!active())return;const now=ctx.currentTime+delay,o=ctx.createOscillator(),g=ctx.createGain();o.type='triangle';o.frequency.setValueAtTime(freq,now);o.frequency.exponentialRampToValueAtTime(Math.max(20,end),now+duration);g.gain.setValueAtTime(level,now);g.gain.exponentialRampToValueAtTime(.001,now+duration);o.connect(g).connect(master);o.start(now);o.stop(now+duration+.01);
 }
 function footstep(z,run){
  if(!active()||!bed)return;const now=ctx.currentTime,b=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),g=ctx.createGain();b.buffer=bed;filter.type='bandpass';filter.frequency.value=z<-21?260: z<18?130:190;filter.Q.value=.7;g.gain.setValueAtTime(run?.3:.2,now);g.gain.exponentialRampToValueAtTime(.001,now+.13);b.connect(filter).connect(g).connect(master);b.start(now,Math.random()*2,.15);
 }
 function state(p,flags){
  if(!active()||!p)return;const d=p.z<-21?'factory':p.z<-7?'gate':p.z<18?'market':'transit';
  if(d!==district){district=d;const f={factory:35,gate:47,market:56,transit:42}[d];hum.frequency.setTargetAtTime(f+(flags?.power&&d==='factory'?20:0),ctx.currentTime,.7);lowpass.frequency.setTargetAtTime(d==='factory'?580:300,ctx.currentTime,.8);noiseGain.gain.setTargetAtTime(d==='factory'?.6:.35,ctx.currentTime,.8);}
  if(flags?.power&&!previousPower){tone(110,.8,.32,420);hum.frequency.setTargetAtTime(64,ctx.currentTime,1);previousPower=true;}
  if(['walk','run'].includes(p.pose)&&performance.now()-lastStep>(p.pose==='run'?260:440)){lastStep=performance.now();footstep(p.z,p.pose==='run');}
 }
 // Positional, original loop layers for the atrium. Pan and attenuation
 // are derived from the native listener pose, not a screen overlay or timer.
 function arrivalState(p,flags){
  state(p,flags);if(!active()||!p||!bed)return;
  if(!arrivalSources){
   arrivalSources=ARRIVAL_SOUND_SOURCES.map(s=>{
    const g=ctx.createGain(),pan=ctx.createStereoPanner?.();g.gain.value=0;
    if(s.type==='vent'){
     const n=ctx.createBufferSource(),filter=ctx.createBiquadFilter();n.buffer=bed;n.loop=true;filter.type='bandpass';filter.frequency.value=s.f;filter.Q.value=.55;
     n.connect(filter).connect(g);n.start();
    }else{
     const o=ctx.createOscillator();o.type=s.type==='relay'?'triangle':'sine';o.frequency.value=s.f;o.connect(g);o.start();
     if(s.type==='relay'){
      const relay=ctx.createOscillator(),depth=ctx.createGain();relay.type='sine';relay.frequency.value=1.6;depth.gain.value=5;relay.connect(depth).connect(o.frequency);relay.start();
     }
    }
    if(pan)g.connect(pan).connect(master);else g.connect(master);
    return{...s,g,pan};
   });
   if(new URLSearchParams(location.search).get('debug')==='1')document.body.dataset.arrivalAudioSources=String(arrivalSources.length);
  }
  for(const s of arrivalSources){
   const {gain,pan}=arrivalSpatial(s,p);
   s.g.gain.setTargetAtTime(gain,ctx.currentTime,.25);
   s.pan?.pan.setTargetAtTime(pan,ctx.currentTime,.2);
  }
 }
 function notify(kind){
  if(kind==='success')tone(380,.22,.18,710);
  else if(kind==='failure')tone(175,.18,.12,95);
  else if(kind==='archive'){tone(620,.075,.09,470);tone(910,.08,.08,590,.09);}
  else if(kind==='archiveSigned'){tone(330,.12,.12,440);tone(495,.18,.13,660,.14);tone(660,.25,.12,560,.30);}
  else if(kind==='gate'){tone(57,.65,.26,35);tone(150,.12,.13,68,.70);}
  else tone(240,.08,.10,320);
 }
 function arrivalCue(end=false){
  if(!active())return;
  if(end){tone(76,.65,.30,35);tone(210,.32,.13,108);tone(480,.12,.09,330,.35);return;}
  tone(48,2.8,.24,84);tone(93,1.9,.10,49);tone(120,.35,.08,60,.32);
 }
 function dispose(){clearInterval(timer);try{ctx?.close();}catch{/* optional */}}
 return {init,apply,state,arrivalState,notify,arrivalCue,dispose};
}
