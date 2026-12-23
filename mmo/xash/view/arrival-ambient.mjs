// Fixed, authored native-actor choreography. These paths are presentation,
// not quest targets or collision authorities. Metres, seconds, same world as
// the BSP. Narrative actors never wander away from their interaction point.
const tau=2*Math.PI;
const wrap=(t,period)=>((t%period)+period)%period;
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));

function shuttle(s,a,b,seconds,pause){
 const loop=2*(seconds+pause),t=wrap(s,loop);
 const forward=t<seconds+pause,leg=forward?t:t-seconds-pause;
 const u=clamp(leg/seconds,0,1),f=forward?u:1-u;
 const moving=leg<seconds;
 return {x:a[0]+(b[0]-a[0])*f,z:a[1]+(b[1]-a[1])*f,
  yaw:face((b[0]-a[0])*(forward?1:-1),(b[1]-a[1])*(forward?1:-1)),sequence:moving?1:0};
}

export function ambientActor(id,base,seconds,{talking=false,player=null,workerAdmitted=false}={}){
 const [x,y,z,yaw]=base;
 const t=Number.isFinite(seconds)?Math.max(0,seconds):0;
 let pose={x,y,z,yaw,sequence:0};
 if(id==='worker'&&workerAdmitted)pose={...pose,x:-10,z:-6.4};
 if(id==='cargo')pose={...pose,...shuttle(t,[1.5,-9],[4.5,-9],4.5,2.4)};
 if(id==='upper')pose={...pose,...shuttle(t+2,[12.8,-9],[12.8,-13.6],6.5,2)};
 // Waiting residents look toward the kiosk or one another, then settle.
 const phase={queue1:1,queue2:4.7,queue3:8.1,guard:11.2}[id];
 if(phase!==undefined){
  const cycle=wrap(t+phase,13);
  pose.yaw=yaw+.36*Math.sin((t+phase)*tau/13);
  if(cycle>7.5&&cycle<9.0)pose.sequence=3;
 }
 if(talking){
  pose.sequence=3;
  if(player&&Number.isFinite(player.x)&&Number.isFinite(player.z))
   pose.yaw=face(player.x-pose.x,player.z-pose.z);
 }
 return pose;
}
