import {advanceRecordedTurn,angleDelta} from './shift-turn-motion.mjs';
const PI=Math.PI, SPEED=.92, EPS=1e-8;
const face=(dx,dz)=>Math.atan2(-dz,dx)+PI;
const idlePhase=(a,seq)=>((a.age+a.seed)/a.policy.durations[seq])%1;
const phase13=a=>Math.min(.9999,Math.max(0,a.turnClip.phase));
const roles={
 'shift-resident':{min:-14,max:-11,initial:.56,rest:.54,sign:1},
 'tithe-worker':{min:9,max:12,initial:2.28,rest:.72,sign:-1},
 'tithe-watchman':{min:9,max:12,initial:1.53,rest:.86,sign:1}
};
function pose(a,seq,phase,rate=0,mode=a.mode){return {id:a.id,slot:a.slot,x:a.x,y:a.y,z:a.z,yaw:a.yaw,seq,phase:Math.min(.999999,Math.max(0,phase)),rate,mode,stride:a.policy.stride,metres:a.metres,legProgress:a.progress??0};}
const sample=(values,u)=>{const q=Math.min(1,Math.max(0,u))*(values.length-1),i=Math.floor(q),j=Math.min(i+1,values.length-1);return values[i]+(values[j]-values[i])*(q-i);};
function advance(a,d){const end=a.dir>0?a.lane.max:a.lane.min;const moved=Math.min(Math.max(0,d),Math.abs(end-a.x));a.x+=a.dir*moved;a.metres+=moved;a.progress+=moved;if(Math.abs(a.x-end)<EPS)a.x=end;}
function startTransition(a,seq,mode){a.seq=seq;a.mode=mode;a.clock=0;a.distance=0;}
function startWalk(a){a.mode='walk';a.clock=0;a.distance=0;}
function startBrake(a){startTransition(a,a.walkPhase>.25?5:7,'brake');}
function startTurn(a){a.mode='quarter';a.clock=0;a.turnStart=a.yaw;}
function patrol(a,dt,player){
 const lane=a.lane,dx=player?player.x-a.x:Infinity,dz=player?player.z-a.z:Infinity;
 const margin=a.waiting?1.57:1.28;
 // Reserve the entire next half-step and brake before a nearby stationary player.
 a.waiting=Math.hypot(dx,dz)<margin||(a.dir*dx>0&&a.dir*dx<(a.waiting?2.45:2.20)&&Math.abs(dz)<.86);
 const hold=seq=>pose(a,seq,0,0,a.mode==='quarter-pending'?'yield-turn':'yield');
 if(a.mode==='rest'){
  if(a.waiting)return hold(0);a.clock+=dt;if(a.clock<a.rest)return pose(a,0,idlePhase(a,0));
  a.stopPending=false;a.walkPhase=a.nextLaunch===6?.5:0;startTransition(a,a.nextLaunch,'launch');return pose(a,a.seq,0);
 }
 if(a.mode==='launch'||a.mode==='brake'){
  if(a.waiting)a.stopPending=true;
  const mode=a.mode,seq=a.seq,clip=a.policy.profiles[seq],duration=a.policy.durations[seq];
  a.clock=Math.min(duration,a.clock+dt);const u=a.clock/duration,d=sample(clip.distance,u);advance(a,d-a.distance);a.distance=d;
  const p=pose(a,seq,u);
  if(u>=1){
   if(mode==='launch'){
    if(a.stopPending||3-a.progress<=.25+EPS)startBrake(a);else startWalk(a);
   }else{
    // Each stop is at the authored neutral contact position (half-metre grid).
    a.nextLaunch=seq===5?6:4;a.clock=0;a.rest=lane.rest;
    if(3-a.progress<=EPS){a.x=a.dir>0?lane.max:lane.min;a.progress=3;a.mode='landing';a.quarters=0;}
    else{a.mode='rest';a.stopPending=false;}
   }
  }return p;
 }
 if(a.mode==='walk'){
  if(a.waiting)a.stopPending=true;
  const d=Math.min(.5-a.distance,SPEED*dt);a.distance+=d;advance(a,d);
  const u=(a.walkPhase+a.distance)%1;
  const endpoint=.5-a.distance<=EPS;
  const shouldBrake=endpoint&&(a.stopPending||3-a.progress<=.25+EPS);
  const p=pose(a,1,u,shouldBrake?0:Math.min(SPEED,Math.max(0,.5-a.distance)/.15||SPEED));
  if(endpoint){a.walkPhase=(a.walkPhase+.5)%1;if(shouldBrake)startBrake(a);else startWalk(a);}
  return p;
 }
 if(a.mode==='landing'){
  if(a.waiting)return hold(0);a.clock+=dt;if(a.clock<lane.rest)return pose(a,0,idlePhase(a,0));
  startTurn(a);return pose(a,13,lane.sign<0?.999999:0);
 }
 if(a.mode==='quarter-pending'){
  if(a.waiting)return hold(0);startTurn(a);return pose(a,13,lane.sign<0?.999999:0);
 }
 if(a.mode==='quarter'){
  const clip=a.policy.profiles[13],duration=a.policy.durations[13];a.clock=Math.min(duration,a.clock+dt);const u=a.clock/duration;
  const heading=lane.sign>0?sample(clip.heading,u):90-sample(clip.heading,1-u);
  a.yaw=a.turnStart+lane.sign*heading*PI/180;
  const p=pose(a,13,lane.sign<0?1-u:u);
  if(u>=1){
   if(++a.quarters===1)a.mode='quarter-pending';else{a.dir*=-1;a.progress=0;a.mode='rest';a.clock=0;a.rest=lane.rest;}
  }
  return p;
 }
 throw Error('Неверное состояние движения');
}
function focus(a,dt,player,talking){
 const dx=player?player.x-a.x:0,dz=player?player.z-a.z:0,range=Math.hypot(dx,dz);
 const near=range>.25 && range<(a.close?4.45:3.65);
 if(talking&&!a.speaking)a.gesture=0;
 if(near&&!a.close)a.listen=0;
 a.close=near;a.speaking=talking;
 const target=near?face(dx,dz):a.home;
 const angle=angleDelta(target,a.yaw);
 if(a.recordedTurn||Math.abs(angle)>.34){
  const goal=a.recordedTurn?a.recordedTurn.from+a.recordedTurn.delta:a.yaw+Math.sign(angle)*Math.min(PI/2,Math.abs(angle));
  if(advanceRecordedTurn(a,goal,dt,a.policy.turn)){
   a.mode='focus';return pose(a,13,phase13(a));
  }
 }
 if(Math.abs(angle)>.065)a.yaw+=Math.sign(angle)*Math.min(Math.abs(angle),dt*.84);
 if(talking&&a.id==='ivo'&&a.gesture<a.policy.durations[3]){
  a.mode='speak';const p=pose(a,3,a.gesture/a.policy.durations[3]);a.gesture+=dt;return p;
 }
 if((near||talking)&&a.listen<a.policy.durations[12]){
  a.mode='listen';const p=pose(a,12,a.listen/a.policy.durations[12]);a.listen+=dt;return p;
 }
 a.mode='idle';return pose(a,0,idlePhase(a,0));
}
export function createMotion37({id,slot,x,y,z,yaw,style,policy}){
 const lane=roles[style],home=lane?PI:yaw;
 const a={id,slot,x,y,z,yaw:home,home,policy,lane,seed:.37+slot*.59,age:0,metres:0,dir:1,rest:lane?.initial,clock:0,mode:lane?'rest':'idle',gesture:0,listen:0,progress:0,nextLaunch:4,walkPhase:0,stopPending:false};
 let last=null,prior=null;
 function tick(now,{paused=false,player=null,talking=false}={}){
  if(!Number.isFinite(now)||now<0)throw Error('Некорректное время кадра');
  if(player&&(!Number.isFinite(player.x)||!Number.isFinite(player.z)))throw Error('Некорректная позиция наблюдателя');
  // RAF stamps are frame-start times; an immediate draw(performance.now()) may
  // already have submitted a later stamp. Keep the prior contact/phase and
  // clock, rather than throw, rewind, or advance using the stale callback.
  if(last!==null&&now<last&&prior)return {...prior,rate:0,staleFrame:true,clockAt:last};
  const gap=last===null?0:now-last;last=now;
  if(prior&&(paused||gap>350||gap===0)){if(paused)last=null;return {...prior,rate:0};}
  const dt=Math.min(gap,160)/1000;a.age+=dt;
  prior=lane?patrol(a,dt,player):focus(a,dt,player,talking);return prior;
 }
 tick.freeze=()=>{last=null;};return tick;
}
