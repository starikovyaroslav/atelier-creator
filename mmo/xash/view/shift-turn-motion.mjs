// A measured CMU quarter-turn, its actual source angular progression and
// the existing native heading controller. No handcrafted gait curves.
export function angleDelta(target,from){return Math.atan2(Math.sin(target-from),Math.cos(target-from));}
function sample(sequence,u){
 const x=Math.max(0,Math.min(1,u))*(sequence.length-1),i=Math.floor(x),j=Math.min(i+1,sequence.length-1);
 return ((1-(x-i))*sequence[i]+(x-i)*sequence[j])/sequence.at(-1);
}
export function advanceRecordedTurn(actor,target,dt,motion){
 if(!motion){actor.yaw+=Math.max(-dt*2.4,Math.min(dt*2.4,angleDelta(target,actor.yaw)));actor.turnClip=null;return false;}
 let turn=actor.recordedTurn;
 const delta=angleDelta(target,actor.yaw);
 if(!turn){
  if(Math.abs(delta)<.32){actor.yaw+=Math.max(-dt*2.4,Math.min(dt*2.4,delta));actor.turnClip=null;return false;}
  // Use the measured clip duration at its captured turn angle. Smaller
  // turns consume the same actual planted-step trajectory more quickly.
  const duration=Math.max(.55,Math.min(2.6,motion.duration*Math.abs(delta)/(motion.heading.at(-1)*Math.PI/180)));
  turn=actor.recordedTurn={from:actor.yaw,delta,duration,elapsed:0};
 }
 turn.elapsed=Math.min(turn.duration,turn.elapsed+dt);
 const u=turn.elapsed/turn.duration,right=turn.delta<0;
 // The reverse real clip provides the opposite turn direction without
 // synthesizing a new gait. Exact source heading is separate from root
 // animation: using both would double rotate the character.
 const h=right?1-sample(motion.heading,1-u):sample(motion.heading,u);
 actor.yaw=turn.from+turn.delta*Math.max(0,Math.min(1,h));
 actor.turnClip={phase:right?1-u:u,direction:right?-1:1};
 if(u>=1){actor.yaw=turn.from+turn.delta;actor.recordedTurn=null;}
 return true;
}
