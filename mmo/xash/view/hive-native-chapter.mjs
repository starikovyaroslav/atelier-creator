// Native interaction bridge for later Hive zones. State changes require
// recent grounded hull data, aimed target and current non-occluded engine
// trace. The UI is a projection; it cannot choose a target or award loot.
import {NativeInteraction,nativeDistance as distance} from './native-interaction.mjs';
import {validateZone,interactionPositions} from './zone-contract.mjs';
import {availableActions,campaignAppend,campaignState,writeHiveCampaign} from './hive-campaign-state.mjs';
import {HIVE_CHAPTER_INDEX} from './hive-chapter-data.mjs';
const hiveDomain={train:true,state:campaignState,options:availableActions,all:state=>HIVE_CHAPTER_INDEX[state.chapter].actions,append:campaignAppend,write:writeHiveCampaign};

export class NativeHiveChapter{
 constructor(layout,save,{emit=()=>{},storage=null,domain=hiveDomain,presentation=null}={}){
  this.layout=validateZone(layout);this.save=save;this.domain=domain;this.state=domain.state(save);
  if(this.state.chapter!==layout.zoneId)throw Error('Save is not on this zone');
  this.emit=emit;this.storage=storage;this.presentation=presentation;this.interaction=new NativeInteraction(layout.bounds);this.motion=this.interaction.motion;
  this.positions=interactionPositions(layout);if(domain.all(this.state).some(a=>!this.positions[a.target]))throw Error('Missing physical campaign target');this.modal=null;this.paused=false;
 }
 targets(){
  const available=this.domain.options(this.state),ids=[...new Set(available.map(a=>a.target))];
  return ids.map(id=>({id,...this.positions[id],eye:1.35,range:2.8,description:available.find(a=>a.target===id).label})).filter(t=>Number.isFinite(t.x));
 }
 // Optional presentation targets do not enter the journal/action list and
 // can never override an aimed available action, write or grant progress.
 interactionTargets(now=performance.now()){
  const actions=this.targets();if(!this.presentation||this.interaction.candidate(actions,now))return actions;
  const active=new Set(actions.map(t=>t.id)),extra=this.presentation(this.state);
  return actions.concat(extra.filter(t=>this.positions[t.id]&&!active.has(t.id)).map(t=>({id:t.id,...this.positions[t.id],eye:1.35,range:2.8,description:t.description,presentation:true})));
 }
 get pending(){return this.interaction.pending;}
 candidate(now=performance.now()){return this.paused||this.modal?null:this.interaction.candidate(this.interactionTargets(now),now);}
 request(now=performance.now()){return this.paused||this.modal?null:this.interaction.request(this.interactionTargets(now),now);}
 observe(line,now=performance.now()){
  if(this.interaction.observePose(line,now)){
   const pose=this.motion.current(now);if(this.modal&&pose&&distance(pose,this.modal.anchor)>.65)this.close();return true;
  }
  const proof=this.interaction.resolve(line,this.paused||this.modal?[]:this.interactionTargets(now),now);if(proof.status!=='accepted')return false;
  const {target,pose}=proof;this.modal={target:target.id,anchor:pose,...(target.presentation?{presentation:true}:{})};
  this.emit({type:'chapter-modal',target:target.id,options:target.presentation?[]:this.domain.options(this.state,target.id).map(a=>({id:a.id,label:a.label})),...(target.presentation?{presentation:true}:{})});return true;
 }
 answer(action,proof,observation){
  if(this.paused||!this.modal||this.modal.presentation)return false;
  const prev=this.state.chapter;
  return this.#commit({type:'choice',chapter:prev,target:this.modal.target,action,...(proof!==undefined?{proof}: {}),...(observation!==undefined?{observation}:{})});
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
 close(){this.modal=null;this.interaction.cancel();this.emit({type:'chapter-modal',target:null,options:[]});}
 pause(value){this.paused=Boolean(value);this.interaction.cancel();}
}
