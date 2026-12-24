// Playback-only contract. Empty asset manifest means silence; never create
// procedural tones or fetch audio from unverified external URLs.
import manifest from './shift-audio-manifest.json' with {type:'json'};
const kinds=new Set(['ambience','effects','voice']),idPattern=/^[a-z][a-z0-9-]{0,47}$/;
export function validateShiftAudioManifest(data){
 if(data?.version!==1||!Array.isArray(data.assets)||data.assets.length>48)throw Error('Invalid Shift audio inventory');
 const ids=new Set();for(const a of data.assets){
  if(!idPattern.test(a.id)||ids.has(a.id)||!kinds.has(a.category)||!(new RegExp('^'+a.id+'\\.(wav|ogg|mp3)$')).test(a.file)||!Number.isInteger(a.bytes)||a.bytes<1||a.bytes>8*1024*1024||!/^[a-f0-9]{64}$/.test(a.sha256)||!['sound-plugin','owner-provided'].includes(a.provenance))throw Error('Unverified Shift audio asset');
  ids.add(a.id);
 }
 return data.assets;
}
export function createShiftAudio(settings,{inventory=manifest,fetcher=globalThis.fetch}={}){
 const items=validateShiftAudioManifest(inventory),assets=new Map(items.map(a=>[a.id,a]));let ctx=null,master=null,gains={},sources=new Set(),cache=new Map();
 const apply=()=>{if(!ctx)return;master.gain.setTargetAtTime(settings.muted?0:settings.volume,ctx.currentTime,.04);for(const c of kinds)gains[c].gain.setTargetAtTime(settings['audio'+c[0].toUpperCase()+c.slice(1)]??1,ctx.currentTime,.04);};
 const init=async()=>{if(!items.length)return false;if(!ctx){const Audio=globalThis.AudioContext||globalThis.webkitAudioContext;if(!Audio)return false;ctx=new Audio();master=ctx.createGain();master.connect(ctx.destination);for(const c of kinds){gains[c]=ctx.createGain();gains[c].connect(master);}apply();}await ctx.resume();return true;};
 async function load(a){if(cache.has(a.id))return cache.get(a.id);const r=await fetcher('/xash/shift/audio/'+a.file,{credentials:'same-origin'});if(!r.ok)throw Error('Missing authorized Shift audio');const raw=await r.arrayBuffer();if(raw.byteLength!==a.bytes)throw Error('Shift audio size mismatch');const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');if(digest!==a.sha256)throw Error('Shift audio hash mismatch');const buffer=await ctx.decodeAudioData(raw);cache.set(a.id,buffer);return buffer;}
 async function play(id,{loop=false}={}){const a=assets.get(id);if(!a||!await init())return null;const buffer=await load(a);const source=ctx.createBufferSource();source.buffer=buffer;source.loop=loop&&a.category==='ambience';source.connect(gains[a.category]);sources.add(source);source.onended=()=>{sources.delete(source);source.disconnect();};source.start();return{stop(){try{source.stop();}catch{}sources.delete(source);}};}
 const dispose=()=>{for(const s of sources)try{s.stop();}catch{}sources.clear();ctx?.close();ctx=null;cache.clear();};
 return{available:items.length>0,init,apply,play,dispose};
}
