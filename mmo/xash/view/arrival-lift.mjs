// The authored lift is a native world brush. This adapter accepts only
// measured local-server transform/velocity samples, never a JS motion clock.
import layout from './atrium-layout.json' with {type:'json'};
const L=layout.lift,S=layout.unitsPerMeter;
const START=L.startFloor*S,DOCK=L.dockFloor*S,TRAVEL=START-DOCK;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
export const LIFT_TRAVEL=TRAVEL;
export class ArrivalLiftMotion{
 constructor(){this.latest=null;this.count=0;this.movingObserved=false;this.started=false;}
 observe(line,now=performance.now()){
  if(line.includes('HIVE_ARRIVAL_LIFT_START_NATIVE')){this.started=true;return true;}
  const m=line.match(/HIVE_ARRIVAL_LIFT_NATIVE\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)/);
  if(!m)return false;
  const [origin,velocity,min]=m.slice(1).map(Number),bottom=min+1; // engine brush bounds expanded by one unit
  if(![origin,velocity,bottom,now].every(Number.isFinite)||bottom<DOCK-4||bottom>START+4||Math.abs(velocity)>L.speed+4)return false;
  if(this.latest&&now<this.latest.at)return false;
  if(velocity<-.5||this.latest&&bottom<this.latest.bottom-2)this.movingObserved=true;
  this.latest={origin,velocity,bottom,at:now};this.count++;return true;
 }
 get landed(){return !!this.latest&&Math.abs(this.latest.bottom-DOCK)<=4&&Math.abs(this.latest.velocity)<.5;}
 get status(){return this.landed?'landed':!this.latest?'waiting-native':this.movingObserved?'moving':'waiting-start';}
 get delta(){return this.latest?clamp(START-this.latest.bottom,0,TRAVEL):0;}
 camera(now=performance.now()){
  if(!this.latest)return null;
  // Interpolation/extrapolation bounded to 100ms of measured velocity.
  // Never simulate a trajectory past an unobserved destination.
  const {bottom,velocity,at}=this.latest,dt=clamp((now-at)/1000,0,.1);
  const measured=clamp(bottom+velocity*dt,DOCK,START);
  const eye=measured+L.floorThickness*S+64;
  return [-360,-L.cameraZ*S,eye,0,90];
 }
 dockCamera(t){
  const u=clamp(t,0,1),e=u*u*(3-2*u);
  return [-360,-(L.cameraZ+(layout.spawn[2]-L.cameraZ)*e)*S,
    (DOCK+L.floorThickness*S+64)*(1-e)+(DOCK+64)*e,0,90];
 }
 telemetry(){return{status:this.status,delta:this.delta,count:this.count,movingObserved:this.movingObserved,started:this.started};}
}
