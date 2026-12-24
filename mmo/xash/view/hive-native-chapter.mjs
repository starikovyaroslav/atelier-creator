// Native interaction bridge for later Hive zones. State changes require
// recent grounded hull data, aimed target and current non-occluded engine
// trace. The UI is a projection; it cannot choose a target or award loot.
import {NativeMotionSample} from './native-motion.mjs';
import {validateZone,interactionPositions} from './zone-contract.mjs';
import {availableActions,campaignAppend,campaignState,writeHiveCampaign} from './hive-campaign-state.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
const hiveDomain={train:true,state:campaignState,options:availableActions,all:state=>HIVE_CHAPTER_INDEX[state.chapter].actions,append:campaignAppend,write:writeHiveCampaign};
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);

export class NativeHiveChapter{
 constructor(layout,save,{emit=()=>{},storage=null,domain=hiveDomain}={}){
  this.layout=validateZone(layout);this.save=save;this.domain=domain;this.state=domain.state(save);
  if(this.state.chapter!==layout.zoneId)throw Error('Save is not on this zone');
  this.emit=emit;this.storage=storage;this.motion=new NativeMotionSample(layout.bounds);
  this.positions=interactionPositions(layout);if(domain.all(this.state).some(a=>!this.positions[a.target]))throw Error('Missing physical campaign target');this.pending=null;this.modal=null;this.paused=false;this.seq=0;
 }
 targets(){
  const available=this.domain.options(this.state),ids=[...new Set(available.map(a=>a.target))];
  return ids.map(id=>({id,...this.positions[id],eye:1.35,range:2.8,description:available.find(a=>a.target===id).label})).filter(t=>Number.isFinite(t.x));
 }
 candidate(now=performance.now()){
  if(this.paused||this.modal)return null;
  const pose=this.motion.current(now);if(!pose?.grounded)return null;
  const eye=[pose.x,pose.eyeY,pose.z],front=[Math.sin(pose.yaw)*Math.cos(pose.pitch),-Math.sin(pose.pitch),Math.cos(pose.yaw)*Math.cos(pose.pitch)];
  return this.targets().flatMap(t=>{
   if(Math.abs(t.y-pose.y)>.35||distance(t,pose)>t.range)return[];
   const delta=[t.x-eye[0],t.y+t.eye-eye[1],t.z-eye[2]],len=Math.hypot(...delta);
   const aim=delta.reduce((n,v,i)=>n+v*front[i],0)/Math.max(.01,len);
   return aim>=.63?[{...t,score:aim-len*.025}]:[];
  }).sort((a,b)=>b.score-a.score)[0]??null;
 }
 request(now=performance.now()){
  if(this.pending&&now-this.pending.at<500)return null;
  const t=this.candidate(now),pose=this.motion.current(now);if(!t||!pose)return null;
  const token=String(++this.seq%99_999_999);this.pending={token,at:now,target:t,anchor:pose};
  return{token,coordinates:[t.x*36,-t.z*36,(t.y+t.eye)*36]};
 }
 observe(line,now=performance.now()){
  if(this.motion.observeEngineLine(line,now)){
   const pose=this.motion.current(now);if(this.modal&&pose&&distance(pose,this.modal.anchor)>.65)this.close();
   return true;
  }
  const m=line.match(/(?:^|\s)HIVE_NATIVE_TRACE\s+(\d+)\s+([\d.]+)\s+(-?\d+)\s+(0|1)\s*$/);
  if(!m||!this.pending)return false;
  const [,token,fraction,,solid]=m,req=this.pending;this.pending=null;
  const pose=this.motion.current(now),target=this.candidate(now);
  if(token!==req.token||!pose||!target||target.id!==req.target.id||now<req.at||now-req.at>500||distance(pose,req.anchor)>.4||Number(fraction)<.995||solid==='1')return false;
  this.modal={target:target.id,anchor:pose};
  this.emit({type:'chapter-modal',target:target.id,options:this.domain.options(this.state,target.id).map(a=>({id:a.id,label:a.label}))});return true;
 }
 answer(action){
  if(this.paused||!this.modal)return false;
  const prev=this.state.chapter;
  return this.#commit({type:'choice',chapter:prev,target:this.modal.target,action});
 }
 train(skill){if(!this.paused||this.modal||!this.domain.train)return false;const next=this.domain.append(this.save,{type:'train',skill});if(!next)return false;if(this.storage&&!this.domain.write(this.storage,next)){this.emit({type:'chapter-error',message:'Сохранение недоступно'});return false;}this.save=next;this.state=this.domain.state(next);this.emit({type:'chapter-training',state:this.state});return true;}
 completeScene(id,mode){if(!this.domain.scene)return false;return this.#commit({type:'scene-complete',id,mode});}
 #commit(event){
  const prev=this.state.chapter,next=this.domain.append(this.save,event);if(!next)return false;
  // Commit the durable save before any zone transition. On storage failure
  // remain in this interaction and do not award twice or move to next.
  if(this.storage&&!this.domain.write(this.storage,next)){this.emit({type:'chapter-error',message:'Сохранение недоступно. Повторите попытку.'});return false;}
  this.save=next;this.state=this.domain.state(next);this.close();
  this.emit({type:'chapter-state',state:this.state,transition:prev!==this.state.chapter?this.state.chapter:null});return true;
 }
 close(){this.modal=null;this.pending=null;this.emit({type:'chapter-modal',target:null,options:[]});}
 pause(value){this.paused=Boolean(value);this.pending=null;}
}
