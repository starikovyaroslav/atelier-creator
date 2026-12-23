// Original procedural environmental audio; no third-party sound recordings.
export function createCampaignAudio(settings){
 let ctx,master,hum,hgain,noise,lowpass,noiseGain,bed,timer,lastStep=0,previousPower=false,district='market';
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
 function tone(freq=300,duration=.15,level=.12,end=freq*.75){
  if(!active())return;const now=ctx.currentTime,o=ctx.createOscillator(),g=ctx.createGain();o.type='triangle';o.frequency.setValueAtTime(freq,now);o.frequency.exponentialRampToValueAtTime(Math.max(20,end),now+duration);g.gain.setValueAtTime(level,now);g.gain.exponentialRampToValueAtTime(.001,now+duration);o.connect(g).connect(master);o.start();o.stop(now+duration+.01);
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
 function notify(kind){if(kind==='success')tone(380,.22,.18,710);else if(kind==='failure')tone(175,.18,.12,95);else tone(240,.08,.10,320);}
 function arrivalCue(end=false){
  if(!active())return;
  if(end){tone(76,.65,.30,35);tone(210,.32,.13,108);return;}
  tone(48,2.8,.24,84);tone(93,1.9,.10,49);
 }
 function dispose(){clearInterval(timer);try{ctx?.close();}catch{/* optional */}}
 return {init,apply,state,notify,arrivalCue,dispose};
}
