// Adapter for the native local engine movement proof. The engine, not UI or
// an approximate JS rectangle, supplies body center and view height. Keeping
// this separate from CampaignWorld allows a new production map to opt in
// without changing legacy multiplayer/solo state or save format.
import {SCALE,normalizeYaw} from './fps-view.mjs';
const DEG=Math.PI/180;
export function decodeNativePose(line,bounds){
 const m=line.match(/(?:^|\s)HIVE_NATIVE_POSE\s+([^\n]+)/);if(!m)return null;
 const values=m[1].trim().split(/\s+/).map(Number);
 if(values.length!==7||!values.every(Number.isFinite))return null;
 const [ex,ez,ey,pitch,yaw,viewHeight,onGround]=values;
 if(Math.abs(pitch)>90.1||Math.abs(yaw)>720||viewHeight<0||viewHeight>40||![0,1,-1].includes(onGround))return null;
 // SDK's standing hull is 72 units, crouched hull 36. During duck
 // transitions the camera can interpolate; interaction uses stable feet
 // only after final hull/view height settles (normal standing or duck).
 const kneel=viewHeight<20,stable= viewHeight>=26||viewHeight<=14;
 const x=ex/SCALE,z=-ez/SCALE,y=(ey-(kneel?18:36))/SCALE;
 if(!bounds||x<bounds.x[0]-.1||x>bounds.x[1]+.1||z<bounds.z[0]-.1||z>bounds.z[1]+.1||y<bounds.y[0]-.2||y>bounds.y[1]+.2)return null;
 return {x,y:Math.max(bounds.y[0],y),z,eyeY:(ey+viewHeight)/SCALE,yaw:normalizeYaw(Math.atan2(Math.cos(yaw*DEG),-Math.sin(yaw*DEG))),pitch:pitch*DEG,grounded:onGround===1,stable,pose:kneel?'kneel':onGround===1?'idle':'jump'};
}
export function decodeNativeTrace(line){
 const m=line.match(/(?:^|\s)HIVE_LAB_TRACE\s+([^\n]+)/);if(!m)return null;
 const a=m[1].trim().split(/\s+/).map(Number);
 if(a.length!==6||!a.every(Number.isFinite)||a[0]<0||a[0]>1||![0,1].includes(a[2]))return null;
 return {fraction:a[0],entity:a[1],startSolid:a[2]===1,point:{x:a[3]/SCALE,y:a[5]/SCALE,z:-a[4]/SCALE},clear:a[0]>.995&&!a[2]};
}
export class NativeMotionSample {
 constructor(bounds,maxAge=450){this.bounds=bounds;this.maxAge=maxAge;this.sample=null;}
 observeEngineLine(line,now=performance.now()){
  const pose=decodeNativePose(line,this.bounds);if(!pose)return false;
  const previous=this.sample,dt=previous?(now-previous.at)/1000:0;
  if(pose.pose==='idle'&&previous?.pose.grounded&&previous.pose.stable&&dt>=.03&&dt<=.55){
   const speed=Math.hypot(pose.x-previous.pose.x,pose.z-previous.pose.z)/dt;
   // Ignore map resets/teleports and tiny numeric jitter. Presentation only:
   // still require stable native hull and trace for an interaction.
   if(speed>.28&&speed<15)pose.pose=speed>4.5?'run':'walk';
  }
  this.sample={pose,at:now};return true;
 }
 current(now=performance.now()){const s=this.sample;return s&&now>=s.at&&now-s.at<=this.maxAge&&s.pose.stable?{...s.pose}:null;}
 clear(){this.sample=null;}
}
