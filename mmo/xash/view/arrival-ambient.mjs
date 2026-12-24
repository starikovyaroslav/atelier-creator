// Fixed, authored native-actor choreography. These paths are presentation,
// not quest targets or collision authorities. Metres, seconds, same world as
// the BSP. Narrative actors never wander away from their interaction point.
const tau=2*Math.PI;
const wrap=(t,period)=>((t%period)+period)%period;
const face=(dx,dz)=>Math.atan2(-dz,dx)+Math.PI;
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
// The movement distance and animation clock use the same stride contract.
export const WALK_STRIDE_METRES=.80;
export function actorAnimation(id,pose,seconds,previous){
 const changed=!previous||previous.sequence!==pose.sequence;
 const dt=changed?0:clamp(seconds-previous.seconds,0,.35);
 const seed=Array.from(id).reduce((v,c)=>(v*31+c.charCodeAt(0))>>>0,0)%97/97;
 const rate=pose.sequence===1?(pose.speed??0)/(pose.stride??WALK_STRIDE_METRES):Number.isFinite(pose.sequenceDuration)&&pose.sequenceDuration>0?1/pose.sequenceDuration:.5;
 const phase=changed?(pose.sequence===0?seed:0):wrap(previous.phase+dt*rate,1);
 return {sequence:pose.sequence,seconds,phase,rate};
}

function shuttle(s,a,b,seconds,pause){
 const loop=2*(seconds+pause),t=wrap(s,loop);
 const forward=t<seconds+pause,leg=forward?t:t-seconds-pause;
 const u=clamp(leg/seconds,0,1),f=forward?u:1-u;
 const moving=leg<seconds;
 return {x:a[0]+(b[0]-a[0])*f,z:a[1]+(b[1]-a[1])*f,
  yaw:face((b[0]-a[0])*(forward?1:-1),(b[1]-a[1])*(forward?1:-1)),sequence:moving?1:0,speed:moving?Math.hypot(b[0]-a[0],b[1]-a[1])/seconds:0};
}

// The witness walks a physically authored clear lane, around the clerk
// and through the gate only after the native server acknowledges opening.
// The first second allows the vertical brush to clear the actor's head.
const WORKER_WAYPOINTS=Object.freeze([[-10.9,10.5],[-11.75,9.5],[-11.75,4.0],[-11.75,2.4],[-10,1.3],[-10,-6.4]]);
const WORKER_SPEED=1.18;
export function workerRoute(seconds){
 let remaining=Math.max(0,seconds-1)*WORKER_SPEED;
 for(let i=1;i<WORKER_WAYPOINTS.length;i++){
  const a=WORKER_WAYPOINTS[i-1],b=WORKER_WAYPOINTS[i],dx=b[0]-a[0],dz=b[1]-a[1],length=Math.hypot(dx,dz);
  if(remaining<length){const u=remaining/length;return{x:a[0]+u*dx,z:a[1]+u*dz,yaw:face(dx,dz),sequence:seconds>1?1:0,speed:seconds>1?WORKER_SPEED:0,arrived:false};}
  remaining-=length;
 }
 return{x:-10,z:-6.4,yaw:Math.PI,sequence:0,speed:0,arrived:true};
}

export function ambientActor(id,base,seconds,{talking=false,player=null,workerAdmitted=false,workerTravel=0}={}){
 const [x,y,z,yaw]=base;
 const t=Number.isFinite(seconds)?Math.max(0,seconds):0;
 let pose={x,y,z,yaw,sequence:0};
 if(id==='worker'&&workerAdmitted)pose={...pose,...workerRoute(workerTravel)};
 if(id==='cargo')pose={...pose,...shuttle(t,[1.5,-9],[4.5,-9],4.5,2.4)};
 if(id==='upper')pose={...pose,...shuttle(t+2,[12.8,-9],[12.8,-13.6],6.5,2)};
 // Waiting residents look toward the kiosk or one another, then settle.
 const phase={queue1:1,queue2:4.7,queue3:8.1,guard:11.2}[id];
 if(phase!==undefined){
  const cycle=wrap(t+phase,13);
  pose.yaw=yaw+.36*Math.sin((t+phase)*tau/13);
  if(cycle>7.5&&cycle<9.0)pose.sequence=3;
 }
 if(talking&&!(id==='worker'&&workerAdmitted&&!pose.arrived)){
  pose.sequence=3;
  if(player&&Number.isFinite(player.x)&&Number.isFinite(player.z))
   pose.yaw=face(player.x-pose.x,player.z-pose.z);
 }
 return pose;
}
