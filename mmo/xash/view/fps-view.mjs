// Shared camera/input math. Distances in campaign metres, engine coordinates in
// GoldSrc units. Kept free of DOM so sign, FOV and sight rules are testable.
export const SCALE=36;
const DEG=180/Math.PI;
export const clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
export const normalizeYaw=angle=>Math.atan2(Math.sin(angle),Math.cos(angle));
export function lookDelta(yaw,pitch,dx,dy,sensitivity=1,invert=false){
 return {yaw:normalizeYaw(yaw-dx*.0028*sensitivity),pitch:clamp(pitch+dy*.0028*sensitivity*(invert?-1:1),-Math.PI*.475,Math.PI*.475)};
}
export function eyeHeight(player){
 const height=Number.isFinite(player.appearance?.height)?clamp(player.appearance.height/100,1.2,2.5):1.68;
 return player.pose==='kneel'?height*.66:height*.91;
}
export function firstPersonView(player,yaw,pitch){
 const origin=[player.x*SCALE,-player.z*SCALE,(player.y+eyeHeight(player))*SCALE];
 return [...origin,pitch*DEG,normalizeYaw(Math.atan2(-Math.cos(yaw),Math.sin(yaw)))*DEG];
}
export function movementAxes(yaw,forward,strafe){
 const x=Math.sin(yaw),z=Math.cos(yaw),dx=x*forward-z*strafe,dz=z*forward+x*strafe;
 const norm=Math.max(1,Math.hypot(dx,dz));return [dx/norm,dz/norm];
}
// Reject interaction through current canonical solid rects, above another level,
// or behind the player. Vertical lab will replace these with full BSP traces.
export function contextualTarget(player,yaw,pitch,targets,obstacles){
 const eye=[player.x,player.y+eyeHeight(player),player.z],f=[Math.sin(yaw)*Math.cos(pitch),-Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)];
 return targets.flatMap(target=>{
  const point=[target.x,target.y??1.25,target.z],delta=point.map((v,i)=>v-eye[i]),distance=Math.hypot(...delta);
  if(Math.hypot(delta[0],delta[2])>target.range-.05||Math.abs(player.y-(target.floor??0))>.3||distance<.05)return [];
  const dot=delta.reduce((s,v,i)=>s+v*f[i],0)/distance;
  if(dot<.72)return [];
  for(let t=.05;t<.97;t+=.05){
   const [x,y,z]=eye.map((v,i)=>v+delta[i]*t);
   if(obstacles.some(([bx,bz,w,d,h])=>Math.abs(x-bx)<w/2&&Math.abs(z-bz)<d/2&&y>=0&&y<h))return [];
  }
  return [{...target,score:dot-distance*.015}];
 }).sort((a,b)=>b.score-a.score)[0]??null;
}
