// Local authoritative campaign adapter. All persistent changes happen here, not in the HUD.
import {SoloWorld,SoloSocket} from './solo.mjs';
import data from './solo-data.json' with {type:'json'};
import rpgLayout from './rpg-layout.json' with {type:'json'};
import {ITEM,CHAPTERS,TARGETS,STAGES,SEAL_CASE,CARGO_CASES,TITHE_CHOICES,REPAIR_CASE,FINAL_CHOICES,chapterIndex,validateCampaignContent} from './campaign-content.mjs';
export const SAVE_KEY='hive.campaign.v1';
export const SAVE_VERSION=1;
const KEYS=Object.keys(ITEM),NPCS=data.npcs;
const safeStorage=()=>{try{return globalThis.localStorage||null;}catch{return null;}};
const blank=()=>({index:0,items:{},reputation:{authority:0,residents:0},decisions:{},events:{},flags:{cargoWest:false,cargoEast:false,power:false,signal:false},credits:0,xp:0});
const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
const bool=v=>typeof v==='boolean';
const decision=(value,allowed)=>value==null||allowed.includes(value);
function validProgress(v){
 if(!v||!Number.isInteger(v.index)||v.index<0||v.index>STAGES.length||!v.items||!v.reputation||!v.decisions||!v.flags)return false;
 if(Object.entries(v.items).some(([k,n])=>!KEYS.includes(k)||!Number.isInteger(n)||n<1||n>1))return false;
 if(!['authority','residents'].every(k=>Number.isInteger(v.reputation[k])&&Math.abs(v.reputation[k])<=10))return false;
 if(!['cargoWest','cargoEast','power','signal'].every(k=>bool(v.flags[k])))return false;
 if(v.events&&Object.entries(v.events).some(([key,value])=>!['ledger','market','worker'].includes(key)||value!==true))return false;
 if(!decision(v.decisions.tithe,TITHE_CHOICES.map(x=>x.id))||!decision(v.decisions.report,FINAL_CHOICES.map(x=>x.id)))return false;
 if(!Number.isInteger(v.credits)||v.credits<0||v.credits>1000||!Number.isInteger(v.xp)||v.xp<0||v.xp>1000)return false;
 // Stage dependencies are deliberately redundant checks against a corrupted save.
 if(v.index>=3&&!v.items.permit)return false;
 if(v.index>=5&&!(v.flags.cargoWest&&v.flags.cargoEast))return false;
 if(v.index>=6&&!v.decisions.tithe)return false;
 if(v.index>=8&&!v.items.maintenance)return false;
 if(v.index>=9&&!v.items.filter)return false;
 if(v.index>=10&&!v.flags.power)return false;
 if(v.index>=11&&(!v.flags.signal||!v.items.signal))return false;
 if(v.index>=12&&!v.decisions.report)return false;
 return true;
}
export function readCampaignSave(storage=safeStorage()){
 try{
  const raw=storage?.getItem(SAVE_KEY);if(!raw)return {status:'empty'};
  const save=JSON.parse(raw);
  if(save.version!==SAVE_VERSION||!validProgress(save.progress)||!save.player||typeof save.player.name!=='string'||save.player.name.length>22||
    ![save.player.x,save.player.z,save.player.yaw].every(Number.isFinite)||Math.max(Math.abs(save.player.x),Math.abs(save.player.z))>43||
    !save.player.appearance||typeof save.player.appearance!=='object')return {status:'invalid'};
  return {status:'ready',save};
 }catch{return {status:'invalid'};}
}
export function writeCampaignSave(storage,player,progress){
 try{if(!storage)return false;const save={version:SAVE_VERSION,updatedAt:Date.now(),player:Object.fromEntries(['name','color','appearance','x','z','yaw'].map(k=>[k,player[k]])),progress};storage.setItem(SAVE_KEY,JSON.stringify(save));return true;}catch{return false;}
}
export function eraseCampaignSave(storage=safeStorage()){try{storage?.removeItem(SAVE_KEY);return true;}catch{return false;}}
const copy=x=>JSON.parse(JSON.stringify(x));
const dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
const ending=p=>p.decisions.report==='truth'?(p.decisions.tithe==='report'?'Правда и порядок':'Голос жителей'):(p.decisions.tithe==='mercy'?'Тихая солидарность':'Порядок сектора');
const extras=[
 {id:'crowd-worker',name:'Рабочий смены',role:'Мануфакториум',style:'worker',x:-3,z:-25,yaw:0,background:true,route:[[-3,-25],[-3,-33],[-3,-25]],phase:0},
 {id:'crowd-guard',name:'Патруль VII',role:'Охрана',style:'guard',x:3,z:-10,yaw:0,background:true,route:[[3,-10],[3,-17],[3,-10]],phase:2},
 {id:'crowd-market',name:'Жительница рынка',role:'Гражданка',style:'merchant',x:-3,z:14,yaw:0,background:true,route:[[-3,14],[-3,20],[-3,14]],phase:5}
];
export class CampaignWorld extends SoloWorld{
 constructor(emit,{storage=safeStorage()}={}){super(emit);this.storage=storage;this.progress=blank();this.modal=null;this.lastTarget=null;this.elapsed=0;this.lastRosterAt=-20;this.lastWarning=-20;this.saveStatus='idle';this.paused=false;validateCampaignContent();}
 join(options){
  this.player=this.createPlayer(options);this.player.appearance??={head:'human',height:168};this.progress=blank();
  const loaded=readCampaignSave(this.storage);
  if(options.resume){
   if(loaded.status!=='ready'){this.emit({type:'denied',message:'Сохранение недоступно. Начните новую игру.'});this.player=null;return;}
   const {player,progress}=loaded.save;this.progress=copy(progress);this.progress.events??={};if(this.stage==='seal'&&!this.progress.items.entrySlip)this.item('entrySlip');
   Object.assign(this.player,player,options.applyAppearance?{appearance:options.appearance}:{},{id:'solo',y:0,vy:0,move:[0,0],pose:'idle',kneeling:false,running:false,jumpPending:false});
   if(!this.canOccupy(this.player.x,this.player.z))Object.assign(this.player,{x:0,z:8,y:0});
  }
  this.emit({type:'welcome',id:'solo',tick:.05});
  this.emit(this.snapshot(options.resume?'С возвращением в Сектор VII.':'Смена начинается. Префект ждёт вас.'));
  this.emitRoster();this.state();this.save();this.emitCampaign();
 }
 get stage(){return STAGES[this.progress.index]??null;}
 target(){
  if(this.stage==='cargo'){
   const list=[];
   if(!this.progress.flags.cargoWest)list.push(TARGETS['cargo-west']);
   if(!this.progress.flags.cargoEast)list.push(TARGETS['cargo-east']);
   return list.sort((a,b)=>dist(this.player,a)-dist(this.player,b))[0]??null;
  }
  return TARGETS[this.stage]??null;
 }
 snapshot(message='',ok=true){
  const p=this.progress,q=chapterIndex(this.stage),target=this.target(),completed=q<0?CHAPTERS.length:q;
  return {type:'quest',ok,message,credits:p.credits,xp:p.xp,completed,total:CHAPTERS.length,target,
   journal:CHAPTERS.map((c,i)=>({title:c.title,description:c.description,credits:c.credits,xp:c.xp,status:i<completed?'done':i===completed?'active':'locked',
    steps:c.stages.map(id=>({detail:id==='cargo'?'Сверьте обе поставки: западную и восточную (в любом порядке).':TARGETS[id].detail,status:STAGES.indexOf(id)<p.index?'done':STAGES.indexOf(id)===p.index?'active':'pending'}))}))};
 }
 emitCampaign(message=''){
  const p=this.progress;
  this.emit({type:'campaign',stage:this.stage,chapter:Math.max(0,chapterIndex(this.stage)),completed:this.stage===null,items:Object.entries(p.items).map(([id,quantity])=>({id,quantity,...ITEM[id]})),reputation:{...p.reputation},decisions:{...p.decisions},events:{...p.events},flags:{...p.flags,permit:Boolean(p.items.permit),filter:Boolean(p.items.filter)},credits:p.credits,xp:p.xp,ending:this.stage===null?ending(p):null,saveStatus:this.saveStatus,message,
   objectives:this.stage==='cargo'?[!p.flags.cargoWest&&TARGETS['cargo-west'],!p.flags.cargoEast&&TARGETS['cargo-east']].filter(Boolean):this.target()?[this.target()]:[]});
 }
 emitRoster(){
  const roster=Object.entries(NPCS).map(([id,{name,role,x,z,yaw,style}])=>({id,name,role,x,z,yaw,style}));
  for(const n of extras){
   const t=(this.elapsed+n.phase)%16,leg=t<6?0:t<8?-1:t<14?1:-2,from=n.route[leg===0||leg===-2?0:1],to=n.route[leg===0?1:2],ratio=leg===0?t/6:leg===1?(t-8)/6:0;
   roster.push({...n,x:from[0]+(to[0]-from[0])*ratio,z:from[1]+(to[1]-from[1])*ratio,yaw:leg===0||leg===1?Math.atan2(to[0]-from[0],to[1]-from[1]):0,pose:leg>=0?'walk':'idle'});
  }
  this.emit({type:'npcs',range:data.npcRange,npcs:roster});
 }
 save(){this.saveStatus=writeCampaignSave(this.storage,this.player,this.progress)?'saved':'unavailable';}
 item(id){this.progress.items[id]=1;}
 remove(id){delete this.progress.items[id];}
 rep(a,b){const r=this.progress.reputation;r.authority=clamp(r.authority+a,-10,10);r.residents=clamp(r.residents+b,-10,10);}
 advance(message){
  this.progress.index++;this.modal=null;this.lastTarget=this.target()?.id??null;this.emit({type:'campaign-modal',open:false});this.save();
  this.emit(this.snapshot(message));this.emitCampaign(message);return this.snapshot(message);
 }
 error(message){const q=this.snapshot(message,false);this.emit(q);return q;}
 openModal(target,kind,content){
  this.player.move=[0,0];this.player.running=false;this.modal={target:target.id,kind};
  const {correct,...visible}=content;this.emit({type:'campaign-modal',open:true,target:target.id,kind,...visible});return this.snapshot();
 }
 validTarget(id){
  const t=TARGETS[id];if(!t||!this.player||this.player.y>.3||dist(t,this.player)>t.range)return null;
  if(this.stage==='cargo'){
   if(id==='cargo-west'&&!this.progress.flags.cargoWest||id==='cargo-east'&&!this.progress.flags.cargoEast)return t;
   return null;
  }
  return id===this.stage?t:null;
 }
 quest(id){
  const t=this.validTarget(id);if(!t)return this.error('Цель уже завершена или находится слишком далеко. Подойдите ближе.');
  const p=this.progress;
  switch(id){
   case 'arrival':this.item('entrySlip');return this.advance('ПРЕФЕКТ: Найдите действительную печать на терминале у ворот VII.');
   case 'seal':return this.openModal(t,'single',SEAL_CASE);
   case 'permit-report':this.remove('entrySlip');this.item('permit');p.credits+=50;p.xp+=25;this.rep(1,0);return this.advance('Допуск подтверждён. Северный проход теперь открыт. +50 кр. · +25 XP');
   case 'tithe-order':this.item('invoice');return this.advance('Получен наряд. Две поставки нужно сверить на рынке.');
   case 'cargo-west':case 'cargo-east':return this.openModal(t,'single',CARGO_CASES[id]);
   case 'tithe-decision':return this.openModal(t,'choice',{title:'Судьба десятины',text:'Мара объяснила: часть пайков нужна семьям рабочих. Как поступить с найденными грузами?',options:TITHE_CHOICES});
   case 'vox-order':return this.advance('ПРЕФЕКТ: Восстановите связь. Сигма-17 ждёт в мануфакториуме.');
   case 'diagnose':this.item('maintenance');return this.advance('СИГМА-17: Запасной модуль на транзитном ярусе. Схема контура внесена в журнал.');
   case 'fuse':this.item('fuse');this.item('filter');return this.advance('Получены модуль и фильтр М-7. Отправляйтесь к панели распределения.');
   case 'repair':if(!p.items.fuse||!p.items.maintenance)return this.error('Нужны модуль и журнал обслуживания.');return this.openModal(t,'sequence',REPAIR_CASE);
   case 'signal':if(!p.flags.power)return this.error('Сначала восстановите линию.');p.flags.signal=true;this.item('signal');return this.advance('Контрольный сигнал принят. Вернитесь к префекту.');
   case 'final-report':return this.openModal(t,'choice',{title:'Итоговый отчёт',text:'Сектор вновь работает. Префект требует краткого отчёта. Что следует оставить в официальном журнале?',options:FINAL_CHOICES});
   default:return this.error('Неизвестное поручение.');
  }
 }
 answer(value){
  const modal=this.modal,t=modal&&this.validTarget(modal.target);
  if(!t)return this.error('Действие больше недоступно.');
  const p=this.progress,id=t.id;
  const feedback=message=>this.emit({type:'campaign-feedback',message});
  if(modal.kind==='single'){
   const puzzle=id==='seal'?SEAL_CASE:CARGO_CASES[id];
   if(value!==puzzle.correct){feedback('Не совпадает с записью. Проверьте номер, тип и статус. Можно попробовать снова.');return false;}
   if(id==='seal')return this.advance('Печать VII–17 подтверждена. Передайте код ответа префекту.');
   const flag=id==='cargo-west'?'cargoWest':'cargoEast';p.flags[flag]=true;this.item(flag);
   if(p.flags.cargoWest&&p.flags.cargoEast)return this.advance('Обе поставки подтверждены. Решите, как поступить с десятиной.');
   this.modal=null;this.emit({type:'campaign-modal',open:false});this.save();this.emit(this.snapshot('Груз подтверждён. Проверьте вторую поставку.'));this.emitCampaign();return true;
  }
  if(id==='repair'){
   if(!Array.isArray(value)||JSON.stringify(value)!==JSON.stringify(REPAIR_CASE.correct)){feedback('Сигнал не проходит. Сверьте последовательность с журналом Сигмы.');return false;}
   this.remove('fuse');p.flags.power=true;return this.advance('Питание восстановлено. Свет и вокс-машины возвращаются к работе.');
  }
  if(id==='tithe-decision'){
   if(!TITHE_CHOICES.some(x=>x.id===value)||!p.flags.cargoWest||!p.flags.cargoEast)return false;
   p.decisions.tithe=value;this.remove('cargoWest');this.remove('cargoEast');
   if(value==='report'){this.rep(2,-2);p.credits+=95;}else if(value==='bargain'){this.rep(1,1);p.credits+=95;}else{this.rep(-1,3);p.credits+=75;}
   p.xp+=45;return this.advance(value==='mercy'?'Часть провизии осталась жителям. +75 кр. · +45 XP':'Десятина учтена. +95 кр. · +45 XP');
  }
  if(id==='final-report'){
   if(!FINAL_CHOICES.some(x=>x.id===value)||!p.flags.signal)return false;
   p.decisions.report=value;p.credits+=150;p.xp+=75;this.rep(value==='official'?2:0,value==='truth'?2:0);
   return this.advance('ЭПИЛОГ · '+ending(p)+'. Сектор стабилизирован. +150 кр. · +75 XP');
  }
  return false;
 }
 dialogue(id,choice){
  const n=typeof id==='string'&&Object.hasOwn(NPCS,id)?NPCS[id]:null,p=this.progress;
  if(!n)return {type:'npc-dialogue',ok:false,message:'Это рабочий текущей смены. Ключевые жители отмечены именами.'};
  if(this.player.y>.3||dist(this.player,n)>data.npcRange)return {type:'npc-dialogue',ok:false,message:'Подойдите ближе.'};
  const origin=this.player.appearance?.head;
  const greeting=id==='merchant'&&p.decisions.tithe==='mercy'?'Мара: Спасибо. Сегодня наши дети получат рационы.':id==='merchant'&&p.decisions.tithe==='report'?'Мара: Теперь за каждой накладной следит стражник. Уходи, если пришёл просто посмотреть.':id==='worker'&&p.flags.power?'Иво: Слышишь этот гул? Наконец смена снова получает связь.':id==='guard'&&p.items.permit?'Допуск подтверждён. Проходи, гражданин.':n.greeting;
  const choices={...n.choices,task:['Что мне делать сейчас?',this.target()?.detail??'Связь восстановлена. Сектор свободен для исследования.']};
  if(id==='guard')choices.seal=['Как сверять печать?',SEAL_CASE.hint];
  if(id==='guard'&&['seal','permit-report'].includes(this.stage)&&!p.events.ledger)choices.ledger=['Сообщить о старой записи','Стражник пометил отозванную печать. Другие новички теперь не будут путаться.'];
  if(id==='merchant'&&p.decisions.tithe&&p.decisions.tithe!=='report'&&!p.events.market)choices.market=['Сообщить, что отчёт принят','Мара передаст новости соседям. Теперь они знают, что поставка не потеряна.'];
  if(id==='worker'&&p.flags.power&&!p.events.worker)choices.worker=['Передать рабочему копию подтверждения','Иво: Теперь у нас есть доказательство, что смена восстановила связь.'];
  if(id==='merchant')choices.cargo=['Что с западным грузом?',CARGO_CASES['cargo-west'].hint];
  if(id==='felinid')choices.cargo=['Что с восточным грузом?',CARGO_CASES['cargo-east'].hint];
  if(id==='enginseer')choices.chain=['Что про вокс-цепь?',REPAIR_CASE.hint];
  if(id==='prefect')choices.quests=['О поручениях',this.target()?.detail??'Сектор стабилизирован.'];
  if(choice!=null&&!Object.hasOwn(choices,choice))return {type:'npc-dialogue',ok:false,message:'Такого вопроса нет.'};
  let message=choice==null?greeting:choices[choice][1];
  if(choice!=null&&['ledger','market','worker'].includes(choice)&&!p.events[choice]&&((id==='guard'&&choice==='ledger')||(id==='merchant'&&choice==='market')||(id==='worker'&&choice==='worker'&&p.flags.power))){
    p.events[choice]=true;this.rep(choice==='ledger'?1:0,choice==='ledger'?0:1);this.save();this.emitCampaign('Побочное событие завершено. '+message);
  }
  if(id==='prefect'&&choice==null&&p.reputation.authority>=3)message='Ваши отчёты приняты, гражданин. '+message;
  if(id==='worker'&&choice==null&&p.reputation.residents>=3)message='Ты тот, кто помог рынку. Мы это помним. '+message;
  if(choice==null&&id==='felinid'&&origin==='felinid')message='Ты из наших. Следи за хвостом рядом с цеховыми дверями. '+message;
  if(choice==null&&id==='enginseer'&&origin==='robot')message='Синтетический путник. Бинарное приветствие. '+message;
  return {type:'npc-dialogue',ok:true,id,name:n.name,role:n.role,message,choices:Object.entries(choices).map(([id,[label]])=>({id,label}))};
 }
 canOccupy(x,z){
  if(!super.canOccupy(x,z)||rpgLayout.colliders.some(([bx,bz,w,d])=>Math.abs(x-bx)<=w/2+.45&&Math.abs(z-bz)<=d/2+.45))return false;
  const p=this.progress;
  if(!p.items.permit&&z<-19)return false;
  if(!p.items.filter&&Math.abs(x)<4&&z<-32)return false;
  return true;
 }
 receive(d){
  if(!d||typeof d!=='object')return;
  if(d.type==='join'&&!this.player){this.join(d);return;}
  if(!this.player)return;
  if(d.type==='quest'){if(!this.modal&&!this.paused)this.quest(d.target);return;}
  if(d.type==='campaign-answer'){this.answer(d.answer);return;}
  if(d.type==='campaign-close'){this.modal=null;this.emit({type:'campaign-modal',open:false});return;}
  if(d.type==='campaign-pause'){this.paused=d.paused===true;this.player.move=[0,0];return;}
  if(d.type==='save'){this.save();this.emitCampaign(this.saveStatus==='saved'?'Игра сохранена.':'Не удалось записать сохранение.');return;}
  if(d.type==='npc'){if(!this.modal&&!this.paused)this.emit(this.dialogue(d.id,d.choice));return;}
  if(this.modal||this.paused){this.player.move=[0,0];return;}
  super.receive(d);
 }
 tick(dt=.05){
  if(!this.player)return;
  this.elapsed+=dt;
  if(this.modal||this.paused)this.player.move=[0,0];
  const [dx,dz]=this.player.move;
  if(this.elapsed-this.lastWarning>3&&dz<0&&(!this.progress.items.permit&&this.player.z<-18||!this.progress.items.filter&&Math.abs(this.player.x)<4&&this.player.z<-31)){
   this.lastWarning=this.elapsed;this.emit({type:'campaign-notice',message:!this.progress.items.permit?'Северный проход закрыт: требуется пропуск VII.':'Предупреждение: зона запылена. Требуется фильтр М-7.'});
  }
  super.tick(dt);
  if(this.stage==='cargo'&&this.target()?.id!==this.lastTarget){this.lastTarget=this.target()?.id;this.emit(this.snapshot());}
  if(this.elapsed-this.lastRosterAt>=.25){this.lastRosterAt=this.elapsed;this.emitRoster();}
 }
}
export class CampaignSocket extends SoloSocket {static World=CampaignWorld;}
