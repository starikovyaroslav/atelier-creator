// Common local RPG progression operations. No rendering, input or storage.
export const clampReputation=(n)=>Math.max(-10,Math.min(10,n));
export function giveItem(progress,id){progress.items[id]=1;}
export function removeItem(progress,id){delete progress.items[id];}
export function changeReputation(progress,authority,residents){
 const r=progress.reputation;r.authority=clampReputation(r.authority+authority);r.residents=clampReputation(r.residents+residents);
}
export function awardOnce(progress,id,{credits=0,xp=0,authority=0,residents=0}={}){
 if(!progress.awards)progress.awards={};
 if(progress.awards[id])return false;
 progress.awards[id]=true;progress.credits+=credits;progress.xp+=xp;changeReputation(progress,authority,residents);return true;
}
