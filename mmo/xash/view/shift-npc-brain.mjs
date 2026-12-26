// Deterministic local NPC simulation. Authored lanes are exclusive while
// traversed; endpoint capacity is reserved before departure. No teleport on
// schedule changes, a closed gate or a blocked player.
import {SHIFT_EDGES,shiftNode,findShiftPath,sampleShiftSegment} from './shift-vii-navigation.mjs';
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
 setSocial(memory,rationGranted=false,rationAllocation=null,witnessCopyCustody=null){this.memory=memory??{};this.rationGranted=Boolean(rationGranted);this.personalRationShared=rationAllocation?.transferredToIvo===.5;this.witnessCopyReturned=witnessCopyCustody?.returned===1;}
 freeze(id,value=true,look=null){const actor=this.actors.find(a=>a.id===id);if(actor){actor.frozen=value;if(value&&look&&Math.hypot(look.x-actor.position.x,look.z-actor.position.z)>.01){const yaw=face(actor.position,look);if(this.art)actor.lookYaw=yaw;else actor.yaw=yaw;}else if(!value)actor.lookYaw=null;}}
 // The gate-open witness owes a real journey to his ration. A crossing
 // resident may temporarily yield on authored walk lanes, without changing
 // the resident's story, decision, position, or destination permanently.
 target(a){if(a.yield){
  const priority=this.actors.find(b=>b.id===a.yield.priority);
  if(!priority||this.decision!=='witness'||!this.gateOpen||(a.node===a.yield.to&&!a.next&&priority.node!==a.yield.home&&priority.next!==a.yield.home&&dist(priority.position,shiftNode(a.yield.home))>1.8)){a.yield=null;}
  else return{node:a.yield.to,state:'wait-safe'};
 }if(a.id==='clerk'&&this.caseReady)return{node:'clerk',state:'work'};if(a.id==='worker'&&this.decision==='witness'&&this.gateOpen)return{node:'ration',state:this.rationGranted?'served':'admitted'};if(a.id==='worker'&&this.decision==='legal')return this.personalRationShared?{node:'west-personal-wait',state:'helped-but-denied'}:{node:'worker',state:'waiting-denied'};if(a.id==='queue-witness'&&this.gateOpen&&this.decision==='witness'&&this.rationGranted&&this.witnessCopyReturned)return{node:'regulation',state:'inspect'};if(a.id==='guard'&&this.gateOpen)return{node:'guard-post',state:this.memory.guard?.suspicion>0?'watching':'guard-open'};if(a.id==='queue-resident'&&this.memory[a.id]?.events?.some(e=>e.action==='legal'||e.action==='witness'))return{node:'queue',state:this.memory[a.id].trust>0?'relieved':'waiting-denied'};if(a.id==='ration-keeper'&&this.gateOpen)return{node:'ration-desk',state:this.rationGranted?'serve':'work'};const t=this.time%120;return a.spec.plan.filter(x=>x.at<=t).at(-1)??a.spec.plan[0];}
 occupied(id,self){return this.actors.filter(a=>a!==self&&(a.node===id||a.next===id)).length;}
 edgeUsed(from,to,self){return this.actors.some(a=>a!==self&&a.next&&link(a.node,a.next)===link(from,to));}
 // Select an actual free neighboring lane for the lower-priority actor.
 // Retreat only if the existing physical edge opens separation. Preserve
 // interpolation exactly when reversing, and turn before moving backwards.
 requestYield(blocker,priority){
  if(!blocker||blocker.frozen||blocker.yield||blocker.id==='worker'||priority.id!=='worker'||this.decision!=='witness'||!this.gateOpen)return false;
  const home=blocker.node,homePos=shiftNode(home),oldDest=blocker.next;
  if(blocker.next&&this.occupied(home,blocker)>=homePos.capacity)return false;
  const reverse=blocker.next?sampleShiftSegment(blocker.next,home,Math.min(1,1-blocker.u+.04)):blocker.position;
  if(dist(reverse,priority.position)<dist(blocker.position,priority.position)-.015)return false;
  const journey=new Set(findShiftPath(priority.node,'ration',{gateOpen:true})??[priority.node,priority.next]);
  const candidates=SHIFT_EDGES.filter(e=>e.type==='walk'&&(e.from===home||e.to===home)).map(e=>e.from===home?e.to:e.from)
   .filter(id=>id!==oldDest&&id!==priority.node&&id!==priority.next&&!journey.has(id)&&this.occupied(id,blocker)<shiftNode(id).capacity&&!this.edgeUsed(home,id,blocker))
   .filter(id=>dist(sampleShiftSegment(home,id,.08),priority.position)>dist(homePos,priority.position)-.015)
   .sort((a,b)=>dist(shiftNode(b),priority.position)-dist(shiftNode(a),priority.position)||a.localeCompare(b));
  if(!candidates.length)return false;
  blocker.yield={priority:priority.id,home,to:candidates[0]};
  if(blocker.next){const old=blocker.node;blocker.node=blocker.next;blocker.next=old;blocker.u=1-blocker.u;blocker.recordedTurn=null;blocker.yieldTurn=true;}
  blocker.speed=0;blocker.state='wait-safe';
  return true;
 }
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
   if(a.node==='bench-seat'&&!a.next){
    if(desired.state==='rest'){
     if(a.state!=='rest'&&a.state!=='sit-down'){
      // Finish the actual recorded turn before starting the genuine sit clip.
      // No seat duration can elapse while a different native sequence plays.
      if(this.art){this.orient(a,stationYaw['bench-seat'],dt);if(a.recordedTurn||a.turnClip||Math.abs(angleDelta(stationYaw['bench-seat'],a.yaw))>.025){a.state='turning';a.speed=0;continue;}}
      a.state='sit-down';a.transitionAt=this.time;a.transitionUntil=this.time+(this.durations[a.id]?.[16]??.8);
     }
     if(a.state==='sit-down'&&this.time>=a.transitionUntil){a.state='rest';a.transitionAt=null;}
     a.speed=0;continue;
    }
    // If the next schedule begins mid-sit, let the captured entry complete,
    // then use the matched exit, so no instantaneous change of body pose.
    if(a.state==='sit-down'&&this.time<a.transitionUntil){a.speed=0;continue;}
    if(a.state==='rest'||a.state==='sit-down'){a.state='rise';a.transitionAt=this.time;a.transitionUntil=this.time+(this.durations[a.id]?.[15]??.8);}
    if(a.state==='rise'&&this.time<a.transitionUntil){a.speed=0;continue;}
    a.transitionAt=null;
   }
   if(!a.next){
    if(a.node===desired.node){a.state=desired.state;a.speed=0;if(this.art&&Number.isFinite(stationYaw[a.node]))this.orient(a,stationYaw[a.node],dt);continue;}
    const blocked=this.actors.filter(b=>b!==a&&b.node!==a.node&&this.occupied(b.node,a)>=shiftNode(b.node).capacity).map(b=>b.node);
    const route=findShiftPath(a.node,desired.node,{gateOpen:this.gateOpen,blocked});
    const to=route?.[1];if(!to||this.occupied(to,a)>=shiftNode(to).capacity||this.edgeUsed(a.node,to,a)){a.state='wait-safe';a.speed=0;continue;}
    a.next=to;a.u=0;
   }
   if(a.yieldTurn){
    const heading=sampleShiftSegment(a.node,a.next,0).yaw;
    if(a.recordedTurn||Math.abs(angleDelta(heading,a.yaw))>=.18){a.speed=0;a.state='turning';this.orient(a,heading,dt);continue;}
    a.yieldTurn=false;
   }
   if(this.art&&this.turnPolicies[a.id]&&a.u<.0001){
    const heading=sampleShiftSegment(a.node,a.next,0).yaw;
    if(a.recordedTurn||Math.abs(angleDelta(heading,a.yaw))>=.32){a.speed=0;a.state='turning';this.orient(a,heading,dt);continue;}
   }
   a.recordedTurn=null;
   const from=shiftNode(a.node),to=shiftNode(a.next),delta=dt*a.spec.speed/Math.max(.01,dist(from,to)),next=Math.min(1,a.u+delta),p=sampleShiftSegment(a.node,a.next,next);
   const blockedByPlayer=player&&Math.abs(player.y-p.y)<.55&&Math.hypot(player.x-p.x,player.z-p.z)<.7;
   const blockedByActor=this.actors.find(b=>b!==a&&Math.abs(b.position.y-p.y)<.55&&Math.hypot(b.position.x-p.x,b.position.z-p.z)<.55);
   if(blockedByPlayer||blockedByActor){if(!blockedByPlayer&&blockedByActor)this.requestYield(blockedByActor,a);a.state='wait-safe';a.speed=0;continue;}
   a.u=next;a.position={x:p.x,y:p.y,z:p.z};a.yaw=p.yaw;a.state='walk';a.speed=a.spec.speed;
   if(a.u>=1){a.node=a.next;a.next=null;a.u=0;a.position={...to};a.state=desired.node===a.node&&a.node!=='bench-seat'?desired.state:'wait-safe';a.speed=0;}
  }
  return this.snapshot();
 }
 snapshot(){return this.actors.map(a=>({id:a.id,node:a.node,next:a.next,x:a.position.x,y:a.position.y,z:a.position.z,yaw:a.yaw,state:a.state,sequence:a.speed>0?1:['talk','work','inspect','relieved','serve','served'].includes(a.state)?3:0,speed:a.speed,...(a.turnClip?{turn:{...a.turnClip}}:{}),...(a.id==='queue-resident'&&['sit-down','rise'].includes(a.state)&&Number.isFinite(a.transitionAt)&&a.transitionUntil>a.transitionAt?{seatPhase:Math.max(0,Math.min(.999,(this.time-a.transitionAt)/(a.transitionUntil-a.transitionAt)))}:{})}));}
}
