// Shared progression contract for non-combat world skills. World-specific
// decisions use these gates; XP is earned only by authoritative quest actions.
export const SKILLS=Object.freeze([
 Object.freeze({id:'technique',label:'Техника',description:'Диагностика машин и альтернативный ремонт'}),
 Object.freeze({id:'communication',label:'Коммуникация',description:'Доверие, переговоры и сотрудничество'}),
 Object.freeze({id:'observation',label:'Наблюдательность',description:'Детали, следы и незаметные записи'}),
 Object.freeze({id:'protocol',label:'Знание порядков',description:'Регламенты, доступ и правила фракций'})
]);
export const ORIGINS=Object.freeze([
 Object.freeze({id:'mechanic',name:'Мастер смены',skill:'technique',detail:'Работали с машинами. Привыкли проверять систему руками.'}),
 Object.freeze({id:'courier',name:'Курьер',skill:'communication',detail:'Носили сообщения между ярусами. Умеете говорить с людьми.'}),
 Object.freeze({id:'scavenger',name:'Сборщик',skill:'observation',detail:'Искали полезное в нижних галереях. Замечаете то, мимо чего проходят другие.'}),
 Object.freeze({id:'clerk',name:'Учётчик',skill:'protocol',detail:'Переписывали ведомости. Знаете, как устроен порядок допуска.'})
]);
export const DEFAULT_ORIGIN='mechanic';
export const XP_PER_POINT=25,MAX_SKILL=3;
const ids=SKILLS.map(s=>s.id);
const originFor=id=>ORIGINS.find(o=>o.id===id);
const int=(n,min,max)=>Number.isSafeInteger(n)&&n>=min&&n<=max;
function initial(originId){
 const origin=originFor(originId);
 if(!origin)throw Error('Unknown background');
 return Object.fromEntries(ids.map(id=>[id,id===origin.skill?2:1]));
}
export function freshPersona(origin=DEFAULT_ORIGIN){
 return {origin,levels:initial(origin)};
}
export function validatePersona(persona,xp){
 if(!persona||!originFor(persona.origin)||!persona.levels||!int(xp,0,1e7))return false;
 if(Object.keys(persona).length!==2||Object.keys(persona.levels).length!==ids.length)return false;
 const start=initial(persona.origin);
 if(ids.some(id=>!int(persona.levels[id],start[id],MAX_SKILL)))return false;
 const spent=ids.reduce((a,id)=>a+persona.levels[id]-start[id],0);
 return spent<=Math.floor(xp/XP_PER_POINT);
}
export function skillPoints(persona,xp){
 if(!validatePersona(persona,xp))return 0;
 const start=initial(persona.origin);
 return Math.floor(xp/XP_PER_POINT)-ids.reduce((a,id)=>a+persona.levels[id]-start[id],0);
}
export function canUseSkill(persona,skill,minimum=2){
 return ids.includes(skill)&&int(persona?.levels?.[skill],minimum,MAX_SKILL);
}
export function trainSkill(persona,skill,xp){
 if(!ids.includes(skill)||!validatePersona(persona,xp)||skillPoints(persona,xp)<1||persona.levels[skill]>=MAX_SKILL)return null;
 return {origin:persona.origin,levels:{...persona.levels,[skill]:persona.levels[skill]+1}};
}
export function personaSnapshot(persona,xp){
 const origin=originFor(persona.origin);
 return {origin:origin.id,originName:origin.name,points:skillPoints(persona,xp),skills:SKILLS.map(s=>({...s,level:persona.levels[s.id],canTrain:skillPoints(persona,xp)>0&&persona.levels[s.id]<MAX_SKILL}))};
}
