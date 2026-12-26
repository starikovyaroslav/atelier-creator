// Reuse the tested Tithe side placement principle. The cinematic camera
// gently centers the real speaker; keep panel right, away from left HUD.
// Without player-approved focus, place the panel opposite real speaker.
export function shiftConversationSide(player,actor,{focused=false}={}){
 if(focused)return 'right';
 if(!player||!actor||![player.x,player.z,player.yaw,actor.x,actor.z].every(Number.isFinite))return 'right';
 const dx=actor.x-player.x,dz=actor.z-player.z,d=Math.hypot(dx,dz);
 if(d<.05)return 'right';
 const lateral=(-Math.cos(player.yaw)*dx+Math.sin(player.yaw)*dz)/d;
 return lateral>.12?'left':'right';
}
