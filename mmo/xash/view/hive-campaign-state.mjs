// Event-sourced main Hive state. The scene adapter chooses a target using
// native traces; this reducer is pure and cannot move the player. Every
// save replays the immutable story actions to derive items, rewards, and
// decisions, rejecting duplicate or out-of-order history.
import {readArrivalSave} from './arrival-chapter.mjs';
import {HIVE_CHAPTER_INDEX,validateHiveChapters} from './hive-chapter-data.mjs';
import {giveItem,removeItem,awardOnce} from './campaign-progress.mjs';
import {trainSkill,canUseSkill} from './rpg-persona.mjs';
export const HIVE_CAMPAIGN_KEY='hive.production.v1';
const copy=x=>JSON.parse(JSON.stringify(x));
validateHiveChapters();
const matches=(p,k)=>Object.hasOwn(p,k);
function validatePrologue(a){
 if(!a||a.worldId!=='hive'||a.zoneId!=='atrium-vii'||a.version!==4||a.progress?.stage!=='complete')return false;
 const s={getItem:()=>JSON.stringify(a)};
 return readArrivalSave(s).status==='ready';
}
export function campaignFromArrival(arrival){
 if(!validatePrologue(arrival))throw Error('Arrival must be completed before the next chapter');
 // Preserve actual v4 earned state, not a new empty starting profile.
 return {version:1,worldId:'hive',prologue:copy(arrival),history:[]};
}
export function campaignState(save){
 if(save?.version!==1||save.worldId!=='hive'||!validatePrologue(save.prologue)||!Array.isArray(save.history)||save.history.length>200)throw Error('Invalid campaign save');
 const a=save.prologue,progress=copy(a.progress),player=copy(a.player);
 const st={worldId:'hive',chapter:'tithe',player,progress,used:{},decisions:{arrival:progress.decision},finished:false};
 for(const e of save.history)if(!apply(st,e))throw Error('Invalid campaign history: '+String(e?.action??e?.skill));
 return st;
}
export function availableActions(state,target=null){
 if(state.finished)return [];
 const chapter=HIVE_CHAPTER_INDEX[state.chapter];
 return chapter.actions.filter(a=>(!target||target===a.target)&&!state.used[a.id]&&(!a.skill||canUseSkill(state.player.persona,a.skill))&&a.requires.every(r=>state.used[r])&&(!a.choice||!matches(state.decisions,a.choice))&&(!a.requiresChoice||matches(state.decisions,a.requiresChoice)));
}
function apply(state,e){
 if(!e||state.finished)return false;
 if(e.type==='train'){
  const next=trainSkill(state.player.persona,e.skill,state.progress.xp);
  if(!next)return false;state.player.persona=next;return true;
 }
 if(e.type!=='choice'||e.chapter!==state.chapter)return false;
 const action=availableActions(state,e.target).find(a=>a.id===e.action);
 if(!action)return false;
 if(action.consume&&!state.progress.items[action.consume])return false;
 state.used[action.id]=true;
 if(action.consume)removeItem(state.progress,action.consume);
 if(action.item)giveItem(state.progress,action.item);
 if(action.choice)state.decisions[action.choice]=action.result;if(action.award)awardOnce(state.progress,action.id,action.award);
 if(action.next)state.chapter=action.next;
 if(action.finish)state.finished=true;
 return true;
}
export function campaignAppend(save,event){
 const st=campaignState(save);
 if(!apply(st,event))return null;
 const candidate={...save,history:[...save.history,copy(event)]};
 campaignState(candidate);return candidate;
}
export function readHiveCampaign(storage){
 try{const raw=storage?.getItem(HIVE_CAMPAIGN_KEY);if(!raw)return {status:'empty'};const save=JSON.parse(raw);return{status:'ready',save,state:campaignState(save)};}catch{return{status:'invalid'};}
}
export function writeHiveCampaign(storage,save){
 try{campaignState(save);storage.setItem(HIVE_CAMPAIGN_KEY,JSON.stringify(save));return true;}catch{return false;}
}
