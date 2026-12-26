// A real conversation uses one actual captured interact clip (native ABI11,
// neutral endpoints) then quiet native idle. This is presentation only;
// actor state/trace/social state remain owned by ShiftNpcBrain.
const roles=new Set(['clerk','engineer','worker','queue-resident']);
export class ShiftSpeechPresentation{
 constructor(){this.active=null;}
 reset(id){if(this.active?.id===id)this.active=null;}
 cue(actor,target,now,durations={}){
  if(!roles.has(actor.id))return null;
  if(actor.state!=='talk'||target!==actor.id){if(this.active?.id===actor.id)this.active=null;return actor.state==='talk'?{speechSequence:0,mode:'pending'}:null;}
  if(this.active?.id!==actor.id)this.active={id:actor.id,start:null,done:false};
  const cue=this.active;
  if(actor.turn||actor.speed>0){return {speechSequence:0,mode:'waiting-turn'};}
  if(cue.done)return{speechSequence:0,mode:'listening'};
  if(cue.start===null)cue.start=now;
  const duration=Number(durations[11]);
  if(!Number.isFinite(duration)||duration<.2||duration>10){cue.done=true;return{speechSequence:0,mode:'listening'};}
  const phase=(now-cue.start)/(duration*1000);
  if(phase>=1){cue.done=true;return{speechSequence:0,mode:'listening'};}
  return {speechSequence:11,speechPhase:Math.max(0,Math.min(.999,phase)),mode:'single-captured-gesture'};
 }
}
// Horizontal room membership remains steady across ordinary native jumps
// (standing centre, jump apex and crouch are all below 2.5m local floor).
export function shiftServiceLightingAt(position,zone){
 if(!position||!zone||![position.x,position.y,position.z].every(Number.isFinite))return false;
 return position.x>=zone.x[0]&&position.x<=zone.x[1]&&position.z>=zone.z[0]&&position.z<=zone.z[1]&&position.y>=-.8&&position.y<=2.5;
}
