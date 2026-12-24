// Deterministic local NPC simulation. Authored lanes are exclusive while
// traversed; endpoint capacity is reserved before departure. No teleport on
// schedule changes, a closed gate or a blocked player.
import {shiftNode,findShiftPath,sampleShiftSegment} from './shift-vii-navigation.mjs';
import {advanceRecordedTurn,angleDelta} from './shift-turn-motion.mjs';
const schedule=(...entries)=>entries.map(([at,node,state])=>({at,node,state}));
export const SHIFT_NPCS=Object.freeze([
 {id:'clerk',start:'clerk',speed:.95,plan:schedule([0,'clerk','work'],[30,'queue','inspect'],[43,'clerk','work'],[90,'desk-west','wait'],[104,'clerk','work'])},
 {id:'worker',start:'worker',speed:1.15,plan:schedule([0,'worker','wait'],[22,'queue','talk'],[45,'worker','wait'],[78,'plaza','rest'],[100,'worker','wait'])},
 {id:'queue-witness',start:'west-wait',speed:1.1,plan:schedule([0,'west-wait','wait'],[18,'regulation','inspect'],[38,'west-wait','wait'],[62,'registry','inspect'],[89,'west-wait','talk'])},
 {id:'engineer',start:'engineer',speed:1.25,plan:schedule([0,'engineer','work'],[14,'panel','inspect'],[37,'engineer','work'],[70,'east-wait','wait'],[98,'engineer','work'])},
 {id:'guard',start:'guard-post',speed:1.3,plan:schedule([0,'guard-post','guard'],[28,'south','patrol'],[46,'gate-in','guard'],[73,'guard-post','guard'],[102,'south','patrol'])},
 {id:'queue-resident',start:'queue',speed:1.08,plan:schedule([0,'queue','wait'],[16,'plaza','walk'],[32,'queue','talk'],[58,'west-wait','wait'],[85,'queue','rest'])},
 {id:'ration-keeper',start:'ration-desk',speed:.93,plan:schedule([0,'ration-desk','work'],[40,'ration','inspect'],[60,'ration-desk','work'],[90,'exit','patrol'],[110,'ration-desk','work'])}
]);
export const SHIFT_ART_NPCS=Object.freeze(SHIFT_NPCS.map(s=>s.id==='queue-resident'?{...s,plan:s.plan.map(p=>p.state==='rest'?{...p,node:'bench-seat'}:p)}:s));
// Art-only stationary headings in authored brain convention: native render
// uses +Y model forward correction. Station gaze follows architecture,
// while a conversation eases toward the visitor without sliding the hull.
const stationYaw={clerk:Math.PI/2,worker:Math.PI*.65,queue:Math.PI*1.4,'west-wait':Math.PI*.3,engineer:Math.PI*1.5,'guard-post':Math.PI/2,'ration-desk':Math.PI*1.5,'bench-seat':Math.PI,regulation:0,registry:0,panel:Math.PI};
const face=(from,to)=>Math.atan2(-(to.z-from.z),to.x-from.x)+Math.PI;
const approachYaw=(current,target,dt)=>current+Math.max(-dt*2.4,Math.min(dt*2.4,Math.atan2(Math.sin(target-current),Math.cos(target-current))));
const link=(a,b)=>[a,b].sort().join(':');
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
export class ShiftNpcBrain{
 constructor(specs=SHIFT_NPCS,{turnPolicies={},durations={}}={}){this.turnPolicies=turnPolicies??{};this.durations=durations??{};this.art=specs===SHIFT_ART_NPCS;this.time=0;this.gateOpen=false;this.decision=null;this.memory={};this.rationGranted=false;this.caseReady=false;this.actors=specs.map(s=>({spec:s,id:s.id,node:s.start,next:null,u:0,state:'wait',frozen:false,yaw:this.art?(stationYaw[s.start]??0):0,speed:0,position:{...shiftNode(s.start)}}));}
 orient(a,target,dt){return advanceRecordedTurn(a,target,dt,this.art?this.turnPolicies[a.id]:null);}
 setDecision(decision,gateOpen){this.decision=['legal','witness'].includes(decision)?decision:null;this.gateOpen=Boolean(gateOpen);}
 setCaseReady(value){this.caseReady=!!value;}
 setSocial(memory,rationGranted=false){this.memory=memory??{};this.rationGranted=Boolean(rationGranted);}
 freeze(id,value=true,look=null){const actor=this.actors.find(a=>a.id===id);if(actor){actor.frozen=value;if(value&&look&&Math.hypot(look.x-actor.position.x,look.z-actor.position.z)>.01){const yaw=face(actor.position,look);if(this.art)actor.lookYaw=yaw;else actor.yaw=yaw;}else if(!value)actor.lookYaw=null;}}
 target(a){if(a.id==='clerk'&&this.caseReady)return{node:'clerk',state:'work'};if(a.id==='worker'&&this.decision==='witness'&&this.gateOpen)return{node:'ration',state:this.rationGranted?'served':'admitted'};if(a.id==='worker'&&this.decision==='legal')return{node:'worker',state:'waiting-denied'};if(a.id==='guard'&&this.gateOpen)return{node:'guard-post',state:this.memory.guard?.suspicion>0?'watching':'guard-open'};if(a.id==='queue-resident'&&this.memory[a.id]?.events?.some(e=>e.action==='legal'||e.action==='witness'))return{node:'queue',state:this.memory[a.id].trust>0?'relieved':'waiting-denied'};if(a.id==='ration-keeper'&&this.gateOpen)return{node:'ration-desk',state:this.rationGranted?'serve':'work'};const t=this.time%120;return a.spec.plan.filter(x=>x.at<=t).at(-1)??a.spec.plan[0];}
 occupied(id,self){return this.actors.filter(a=>a!==self&&(a.node===id||a.next===id)).length;}
 edgeUsed(from,to,self){return this.actors.some(a=>a!==self&&a.next&&link(a.node,a.next)===link(from,to));}
 tick(dt,{paused=false,player=null}={}){
  if(paused||!Number.isFinite(dt)||dt<=0)return this.snapshot();
  dt=Math.min(.25,dt);this.time+=dt;
  for(const a of this.actors){
   a.turnClip=null;
   if(a.frozen){a.state='talk';a.speed=0;if(this.art&&Number.isFinite(a.lookYaw))this.orient(a,a.lookYaw,dt);continue;}
   const desired=this.target(a);
   // When the evidence is complete, the registrar returns to the physical
   // desk instead of making the player chase a scheduled queue inspection.
   // Reverse only the already-reserved same-floor edge, preserving the
   // actual interpolated position and all separation checks.
   if(a.id==='clerk'&&this.caseReady&&a.next&&shiftNode(a.node).y===shiftNode(a.next).y){
    const from=shiftNode(a.node),to=shiftNode(a.next),desk=shiftNode('clerk');
    const towardFrom=dist(from,desk)+a.u*dist(from,to),towardTo=dist(to,desk)+(1-a.u)*dist(from,to);
    if(towardFrom+.05<towardTo){const old=a.node;a.node=a.next;a.next=old;a.u=1-a.u;}
   }
   if(a.node==='bench-seat'&&!a.next){if(desired.state==='rest'){if(a.state!=='rest'&&a.state!=='sit-down'){a.state='sit-down';a.transitionUntil=this.time+(this.durations[a.id]?.[16]??.8);}if(a.state==='sit-down'&&this.time>=a.transitionUntil)a.state='rest';if(this.art)this.orient(a,stationYaw['bench-seat'],dt);a.speed=0;continue;}if(a.state==='rest'||a.state==='sit-down'){a.state='rise';a.transitionUntil=this.time+(this.durations[a.id]?.[15]??.8);}if(a.state==='rise'&&this.time<a.transitionUntil){a.speed=0;continue;}}
   if(!a.next){
    if(a.node===desired.node){a.state=desired.state;a.speed=0;if(this.art&&Number.isFinite(stationYaw[a.node]))this.orient(a,stationYaw[a.node],dt);continue;}
    const blocked=this.actors.filter(b=>b!==a&&b.node!==a.node&&this.occupied(b.node,a)>=shiftNode(b.node).capacity).map(b=>b.node);
    const route=findShiftPath(a.node,desired.node,{gateOpen:this.gateOpen,blocked});
    const to=route?.[1];if(!to||this.occupied(to,a)>=shiftNode(to).capacity||this.edgeUsed(a.node,to,a)){a.state='wait-safe';a.speed=0;continue;}
    a.next=to;a.u=0;
   }
   if(this.art&&this.turnPolicies[a.id]&&a.u<.0001){
    const heading=sampleShiftSegment(a.node,a.next,0).yaw;
    if(a.recordedTurn||Math.abs(angleDelta(heading,a.yaw))>=.32){a.speed=0;a.state='turning';this.orient(a,heading,dt);continue;}
   }
   a.recordedTurn=null;
   const from=shiftNode(a.node),to=shiftNode(a.next),delta=dt*a.spec.speed/Math.max(.01,dist(from,to)),next=Math.min(1,a.u+delta),p=sampleShiftSegment(a.node,a.next,next);
   const blockedByPlayer=player&&Math.abs(player.y-p.y)<.55&&Math.hypot(player.x-p.x,player.z-p.z)<.7;
   const blockedByActor=this.actors.some(b=>b!==a&&Math.abs(b.position.y-p.y)<.55&&Math.hypot(b.position.x-p.x,b.position.z-p.z)<.55);
   if(blockedByPlayer||blockedByActor){a.state='wait-safe';a.speed=0;continue;}
   a.u=next;a.position={x:p.x,y:p.y,z:p.z};a.yaw=p.yaw;a.state='walk';a.speed=a.spec.speed;
   if(a.u>=1){a.node=a.next;a.next=null;a.u=0;a.position={...to};a.state=desired.node===a.node&&a.node!=='bench-seat'?desired.state:'wait-safe';a.speed=0;}
  }
  return this.snapshot();
 }
 snapshot(){return this.actors.map(a=>({id:a.id,node:a.node,next:a.next,x:a.position.x,y:a.position.y,z:a.position.z,yaw:a.yaw,state:a.state,sequence:a.speed>0?1:['talk','work','inspect','relieved','serve','served'].includes(a.state)?3:0,speed:a.speed,...(a.turnClip?{turn:{...a.turnClip}}:{})}));}
}
